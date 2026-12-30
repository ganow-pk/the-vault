"""Sensitive boxes: an emailed code on every visit (#53, threat model T-20 and T-24).

The ONE place for the code rules (decided with PK 2026-12-30):
- Everyone is asked, the owner included. Nothing is emailed until the person presses
  "Send me a code" (opening or refreshing the box never sends email).
- A code is 6 digits, works once, for 5 minutes. Only a keyed hash is stored. A new code
  replaces the old one.
- Code requests: at most one every 60 seconds and 5 an hour, per person.
- 3 wrong codes lock that box for that person for 30 minutes. Wrong tries count across
  codes: a new code doesn't reset them.
- After the right code the box stays open until 30 minutes with no activity in it, 8 hours
  at most, or logout. The unlock lives in the login session, so logging out ends it.
- One code unlocks that one box, wherever it's opened.
- Every event goes to the app log (who, which box, when), never the code itself.
  The audit log (#11) takes these over later.
"""

import logging
import secrets
import smtplib
from dataclasses import dataclass
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.mail import EmailMessage
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac

from vaults.models import Box, BoxCode, BoxCodeRequest, BoxLock

log = logging.getLogger("vaults.codes")

CODE_DIGITS = 6
CODE_LIFETIME = timedelta(minutes=5)
REQUEST_GAP = timedelta(seconds=60)
REQUESTS_PER_HOUR = 5
MAX_WRONG_TRIES = 3
LOCK_TIME = timedelta(minutes=30)
IDLE_LIMIT = timedelta(minutes=30)
OPEN_LIMIT = timedelta(hours=8)

SESSION_KEY = "box_unlocks"  # {"<box id>": {"since": <timestamp>, "seen": <timestamp>}}
HASH_SALT = "vaults.codes.box-code"


def now():
    """The clock, in one place so tests can move it."""
    return timezone.now()


# --- results the views turn into messages ---------------------------------------------------


@dataclass(frozen=True)
class Result:
    ok: bool
    reason: str = ""  # see the MESSAGES in vaults/views.py
    until: object = None  # when a wait or a lock ends, if there is one


SENT = Result(True, "sent")
UNLOCKED = Result(True, "unlocked")


# --- the code itself -------------------------------------------------------------------------


def new_code() -> str:
    return f"{secrets.randbelow(10**CODE_DIGITS):0{CODE_DIGITS}d}"


def hash_code(user, box: Box, code: str) -> str:
    """A keyed hash (HMAC with the site's secret key), tied to this person and this box.

    A plain hash of a 6-digit code could be reversed by trying all million codes; without the
    secret key it can't. Tying it to the person and box means a code for one box never fits
    another.
    """
    return salted_hmac(HASH_SALT, f"{user.pk}:{box.pk}:{code}", algorithm="sha256").hexdigest()


def clean(code: str) -> str:
    """What the person typed, without spaces (people copy "123 456" from email)."""
    return "".join((code or "").split())


# --- locks -----------------------------------------------------------------------------------


def locked_until(user, box: Box):
    """When this box's lock for this person ends, or None if it isn't locked."""
    lock = BoxLock.objects.filter(user=user, box=box).first()
    if lock and lock.locked_until and lock.locked_until > now():
        return lock.locked_until
    return None


def has_live_code(user, box: Box) -> bool:
    return BoxCode.objects.filter(user=user, box=box, expires_at__gt=now()).exists()


# --- sending ---------------------------------------------------------------------------------


def wait_until(user):
    """When this person may ask for another code, or None if they may now."""
    current = now()
    recent = BoxCodeRequest.objects.filter(user=user, requested_at__gt=current - timedelta(hours=1))
    last = recent.order_by("-requested_at").first()
    if last and last.requested_at + REQUEST_GAP > current:
        return last.requested_at + REQUEST_GAP
    if recent.count() >= REQUESTS_PER_HOUR:
        oldest = recent.order_by("requested_at")[recent.count() - REQUESTS_PER_HOUR]
        return oldest.requested_at + timedelta(hours=1)
    return None


def send_code(user, box: Box) -> Result:
    """Email a new code for this box to this person, if the rules allow it."""
    if not box.sensitive:
        return Result(False, "not-sensitive")
    if until := locked_until(user, box):
        return Result(False, "locked", until)
    if not user.email:
        log.warning("box code not sent: no email address user=%s box=%s", user.pk, box.pk)
        return Result(False, "no-email")
    with transaction.atomic():
        # One request at a time per person, so two quick presses can't both get through.
        get_user_model().objects.select_for_update().filter(pk=user.pk).first()
        if until := wait_until(user):
            log.info("box code request refused: too soon user=%s box=%s", user.pk, box.pk)
            return Result(False, "too-soon", until)
        # Counted before sending, so a failing mail service can't be hammered either.
        BoxCodeRequest.objects.create(user=user, box=box, requested_at=now())
        code = new_code()
        BoxCode.objects.update_or_create(
            user=user,
            box=box,
            defaults={"code_hash": hash_code(user, box, code), "expires_at": now() + CODE_LIFETIME},
        )
    try:
        email(user, code)
    except (smtplib.SMTPException, OSError) as exc:
        # The code never arrived, so it must not work. The message names only the error type.
        BoxCode.objects.filter(user=user, box=box).delete()
        log.error("box code not sent: %s user=%s box=%s", type(exc).__name__, user.pk, box.pk)
        return Result(False, "send-failed")
    log.info("box code sent user=%s box=%s", user.pk, box.pk)
    return SENT


def email(user, code: str) -> None:
    """The email. It names no box: the code is the only thing it needs to carry."""
    minutes = int(CODE_LIFETIME.total_seconds() // 60)
    body = (
        f"Your code is {code}\n\n"
        f"It works once, for {minutes} minutes.\n\n"
        "If you didn't ask for a code, someone may know your password: change it, and you "
        "can ignore this email.\n\n"
        "The Vault"
    )
    EmailMessage("Your code for The Vault", body, to=[user.email]).send()


# --- checking --------------------------------------------------------------------------------


def check_code(request, box: Box, typed: str) -> Result:
    """Check the code typed for this box. The right one opens the box in this session."""
    user = request.user
    if not box.sensitive:
        return Result(False, "not-sensitive")
    with transaction.atomic():
        lock, _ = BoxLock.objects.select_for_update().get_or_create(user=user, box=box)
        current = now()
        if lock.locked_until and lock.locked_until > current:
            return Result(False, "locked", lock.locked_until)
        if lock.locked_until:  # an old lock that has run out: start counting again
            lock.locked_until = None
            lock.wrong_tries = 0
        live = BoxCode.objects.select_for_update().filter(user=user, box=box).first()
        if live is None or live.expires_at <= current:
            # Nothing to guess against, so it doesn't count as a wrong try.
            if live:
                live.delete()
            lock.save()
            return Result(False, "no-code")
        if constant_time_compare(live.code_hash, hash_code(user, box, clean(typed))):
            live.delete()  # single use
            lock.wrong_tries = 0
            lock.save()
            unlock(request, box)
            log.info("box code right user=%s box=%s", user.pk, box.pk)
            return UNLOCKED
        lock.wrong_tries += 1
        if lock.wrong_tries >= MAX_WRONG_TRIES:
            lock.locked_until = current + LOCK_TIME
            live.delete()  # a locked box has no live code
            lock.save()
            log.warning(
                "box locked after %s wrong codes user=%s box=%s", lock.wrong_tries, user.pk, box.pk
            )
            return Result(False, "locked", lock.locked_until)
        lock.save()
        log.info(
            "box code wrong (%s of %s) user=%s box=%s",
            lock.wrong_tries,
            MAX_WRONG_TRIES,
            user.pk,
            box.pk,
        )
        return Result(False, "wrong", None)


def tries_left(user, box: Box) -> int:
    lock = BoxLock.objects.filter(user=user, box=box).first()
    if lock is None or (lock.locked_until and lock.locked_until <= now()):
        return MAX_WRONG_TRIES
    return MAX_WRONG_TRIES - lock.wrong_tries


# --- the open box, in the login session -------------------------------------------------------


def unlock(request, box: Box) -> None:
    # A new session key when access goes up, so a key someone saw earlier is worth nothing.
    request.session.cycle_key()
    stamp = now().timestamp()
    unlocks = request.session.get(SESSION_KEY, {})
    unlocks[str(box.pk)] = {"since": stamp, "seen": stamp}
    request.session[SESSION_KEY] = unlocks


def is_open(request, box: Box) -> bool:
    """True if this box is open in this session. Each visit counts as activity."""
    if not box.sensitive:
        return True
    unlocks = request.session.get(SESSION_KEY, {})
    entry = unlocks.get(str(box.pk))
    if not entry:
        return False
    current = now().timestamp()
    idle = current - entry["seen"] > IDLE_LIMIT.total_seconds()
    too_long = current - entry["since"] > OPEN_LIMIT.total_seconds()
    if idle or too_long:
        del unlocks[str(box.pk)]
        request.session[SESSION_KEY] = unlocks
        log.info(
            "box closed (%s) user=%s box=%s",
            "idle" if idle else "8 hours",
            request.user.pk,
            box.pk,
        )
        return False
    entry["seen"] = current
    request.session[SESSION_KEY] = unlocks
    return True
