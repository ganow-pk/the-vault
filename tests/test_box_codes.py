"""Sensitive boxes: an emailed code on every visit (#53, threat model T-20 and T-24).

Made-up test data only. The clock is moved by the `clock` fixture, never by sleeping.
"""

import html
import re
import smtplib
from datetime import timedelta

import pytest
from django.core import mail
from django.urls import reverse
from django.utils import timezone

from vaults import codes
from vaults.models import Box, BoxAccess, BoxCode, BoxCodeRequest, Vault, VaultAccess, VaultBox

pytestmark = pytest.mark.django_db

SENT = "We sent a code to your email"
LOCKED = "This box is locked after 3 wrong codes"
CODE_IN_EMAIL = re.compile(r"Your code is (\d{6})")


class Clock:
    def __init__(self):
        self.time = timezone.now()

    def __call__(self):
        return self.time

    def move(self, **kwargs):
        self.time += timedelta(**kwargs)


@pytest.fixture
def clock(monkeypatch):
    c = Clock()
    monkeypatch.setattr(codes, "now", c)
    return c


@pytest.fixture
def world(django_user_model, password):
    """Family = [Secrets (sensitive), Recipes], Office = [Secrets, Keys (sensitive)].
    Secrets sits in both vaults (one box, two doors). Pat may open everything; Sam (no email)
    may open Secrets in Family; Lee has no ticks. Owner is a superuser."""
    secrets = Box.objects.create(name="Secrets", slug="secrets", kind="tickets", sensitive=True)
    keys = Box.objects.create(name="Keys", slug="keys", kind="tickets", sensitive=True)
    recipes = Box.objects.create(name="Recipes", slug="recipes", kind="cooking")
    family = Vault.objects.create(name="Family", slug="family")
    office = Vault.objects.create(name="Office", slug="office")
    entries = {
        "family-secrets": VaultBox.objects.create(vault=family, box=secrets),
        "family-recipes": VaultBox.objects.create(vault=family, box=recipes),
        "office-secrets": VaultBox.objects.create(vault=office, box=secrets),
        "office-keys": VaultBox.objects.create(vault=office, box=keys),
    }
    make = django_user_model.objects.create_user
    pat = make(username="pat", password=password, email="pat@example.test")
    sam = make(username="sam", password=password)  # no email address
    lee = make(username="lee", password=password, email="lee@example.test")
    owner = django_user_model.objects.create_superuser(
        username="owner", password=password, email="owner@example.test"
    )
    for vault in (family, office):
        VaultAccess.objects.create(user=pat, vault=vault, granted_by=owner)
    for entry in entries.values():
        BoxAccess.objects.create(user=pat, entry=entry, granted_by=owner)
    VaultAccess.objects.create(user=sam, vault=family, granted_by=owner)
    BoxAccess.objects.create(user=sam, entry=entries["family-secrets"], granted_by=owner)
    return {"pat": pat, "sam": sam, "lee": lee, "owner": owner, "secrets": secrets, "keys": keys}


# --- helpers --------------------------------------------------------------------------------


def login(client, user, password):
    assert client.login(username=user.username, password=password)


def box_url(vault="family", box="secrets"):
    return reverse("vaults:box", args=[vault, box])


def visit(client, vault="family", box="secrets"):
    return html.unescape(client.get(box_url(vault, box)).content.decode())


def is_open(client, vault="family", box="secrets"):
    return 'data-test="coming-in"' in visit(client, vault, box)


def send(client, vault="family", box="secrets"):
    url = reverse("vaults:send-code", args=[vault, box])
    return html.unescape(client.post(url, follow=True).content.decode())


def enter(client, code, vault="family", box="secrets"):
    url = reverse("vaults:check-code", args=[vault, box])
    return html.unescape(client.post(url, {"code": code}, follow=True).content.decode())


def last_code():
    return CODE_IN_EMAIL.search(mail.outbox[-1].body).group(1)


def wrong(code):
    return f"{(int(code) + 1) % 1_000_000:06d}"


def send_and_open(client, clock, vault="family", box="secrets"):
    send(client, vault, box)
    enter(client, last_code(), vault, box)


# --- asked on every visit, by a button --------------------------------------------------------


def test_a_sensitive_box_opens_locked_and_sends_nothing_by_itself(client, world, password, clock):
    login(client, world["pat"], password)
    for _ in range(3):  # opening and refreshing never sends email
        page = visit(client)
        assert 'data-test="send-code"' in page
        assert 'data-test="coming-in"' not in page
    assert mail.outbox == []


def test_the_owner_is_asked_too(client, world, password, clock):
    login(client, world["owner"], password)
    assert not is_open(client)


def test_a_normal_box_opens_with_no_code(client, world, password, clock):
    login(client, world["pat"], password)
    assert is_open(client, box="recipes")
    assert mail.outbox == []


def test_send_me_a_code_emails_six_digits_from_no_reply(client, world, password, clock):
    login(client, world["pat"], password)
    page = send(client)
    assert SENT in page
    assert 'data-test="code-input"' in page
    (message,) = mail.outbox
    assert message.to == ["pat@example.test"]
    assert message.from_email == "The Vault <no-reply@mail.pkganow.com>"
    assert CODE_IN_EMAIL.search(message.body)
    assert "Secrets" not in message.body + message.subject  # the email names no box


def test_the_right_code_opens_the_box(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    page = enter(client, last_code())
    assert "Box opened." in page
    assert 'data-test="coming-in"' in page


def test_spaces_in_the_typed_code_are_ignored(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    code = last_code()
    enter(client, f" {code[:3]} {code[3:]} ")
    assert is_open(client)


# --- the code: once, 5 minutes, hashed --------------------------------------------------------


def test_a_code_works_only_once(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    code = last_code()
    enter(client, code)
    client.logout()
    login(client, world["pat"], password)
    page = enter(client, code)
    assert "That code has run out" in page
    assert not is_open(client)


def test_a_code_runs_out_after_5_minutes(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    code = last_code()
    clock.move(minutes=5, seconds=1)
    assert "That code has run out" in enter(client, code)
    assert not is_open(client)


def test_a_code_still_works_just_inside_5_minutes(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    clock.move(minutes=4, seconds=59)
    enter(client, last_code())
    assert is_open(client)


def test_a_run_out_code_is_not_a_wrong_try(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    clock.move(minutes=6)
    for _ in range(3):
        enter(client, "000000")
    assert codes.tries_left(world["pat"], world["secrets"]) == 3


def test_only_a_keyed_hash_of_the_code_is_stored(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    code = last_code()
    stored = BoxCode.objects.get(user=world["pat"], box=world["secrets"]).code_hash
    assert code not in stored
    assert stored == codes.hash_code(world["pat"], world["secrets"], code)
    # the same digits for another box or person hash differently, so a code fits only one box
    assert stored != codes.hash_code(world["pat"], world["keys"], code)
    assert stored != codes.hash_code(world["owner"], world["secrets"], code)


def test_a_new_code_cancels_the_old_one(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    old = last_code()
    clock.move(seconds=61)
    send(client)
    new = last_code()
    if old != new:  # one time in a million they match
        assert "That code isn't right" in enter(client, old)
    enter(client, new)
    assert is_open(client)
    assert BoxCode.objects.count() == 0


# --- how often a code can be asked for ---------------------------------------------------------


def test_one_code_a_minute(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    clock.move(seconds=59)
    assert "You can ask for another code after" in send(client)
    assert len(mail.outbox) == 1
    clock.move(seconds=1)
    assert SENT in send(client)
    assert len(mail.outbox) == 2


def test_the_minute_is_per_person_across_boxes(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    assert "You can ask for another code after" in send(client, "office", "keys")
    assert len(mail.outbox) == 1


def test_five_codes_an_hour(client, world, password, clock):
    login(client, world["pat"], password)
    for _ in range(5):
        assert SENT in send(client)
        clock.move(minutes=2)
    assert "You can ask for another code after" in send(client)
    assert len(mail.outbox) == 5
    clock.move(minutes=50, seconds=1)  # the first request is now over an hour old
    assert SENT in send(client)


def test_another_persons_requests_dont_count_against_me(client, world, password, clock):
    login(client, world["owner"], password)
    send(client)
    client.logout()
    login(client, world["pat"], password)
    assert SENT in send(client)


# --- 3 wrong codes lock the box -----------------------------------------------------------------


def test_three_wrong_codes_lock_the_box_for_30_minutes(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    code = last_code()
    assert "2 tries left" in enter(client, wrong(code))
    assert "1 try left" in enter(client, wrong(code))
    page = enter(client, wrong(code))
    assert LOCKED in page
    assert 'data-test="send-code"' not in page  # no send button while locked
    assert "Try again after" in page
    assert LOCKED in enter(client, code)  # even the right code can't open it now
    assert not is_open(client)


def test_a_locked_box_sends_no_codes(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    for _ in range(3):
        enter(client, wrong(last_code()))
    clock.move(minutes=5)
    assert LOCKED in send(client)
    assert len(mail.outbox) == 1


def test_a_new_code_does_not_reset_the_wrong_tries(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    enter(client, wrong(last_code()))
    enter(client, wrong(last_code()))
    clock.move(seconds=61)
    send(client)
    assert LOCKED in enter(client, wrong(last_code()))


def test_the_lock_ends_after_30_minutes_and_the_tries_start_again(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    for _ in range(3):
        enter(client, wrong(last_code()))
    clock.move(minutes=29, seconds=59)
    assert LOCKED in visit(client)
    clock.move(seconds=2)
    assert SENT in send(client)
    assert "2 tries left" in enter(client, wrong(last_code()))
    enter(client, last_code())
    assert is_open(client)


def test_the_right_code_resets_the_wrong_tries(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    enter(client, wrong(last_code()))
    enter(client, wrong(last_code()))
    enter(client, last_code())
    assert codes.tries_left(world["pat"], world["secrets"]) == 3


def test_a_lock_is_for_one_box_and_one_person(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    for _ in range(3):
        enter(client, wrong(last_code()))
    clock.move(minutes=2)
    assert SENT in send(client, "office", "keys")  # Pat's other box isn't locked
    client.logout()
    login(client, world["owner"], password)
    assert SENT in send(client)  # nor is the same box for someone else


# --- how long a box stays open -----------------------------------------------------------------


def test_the_box_stays_open_while_in_use(client, world, password, clock):
    login(client, world["pat"], password)
    send_and_open(client, clock)
    for _ in range(4):  # 2 hours, a visit every 29 minutes
        clock.move(minutes=29)
        assert is_open(client)


def test_the_box_closes_after_30_minutes_without_activity(client, world, password, clock):
    login(client, world["pat"], password)
    send_and_open(client, clock)
    clock.move(minutes=30, seconds=1)
    assert not is_open(client)
    clock.move(minutes=1)
    assert not is_open(client)  # closed stays closed


def test_the_box_closes_after_8_hours_even_in_use(client, world, password, clock):
    login(client, world["pat"], password)
    send_and_open(client, clock)
    for _ in range(24):  # a visit every 20 minutes, for 8 hours
        clock.move(minutes=20)
        assert is_open(client)
    clock.move(minutes=1)
    assert not is_open(client)


def test_logging_out_closes_the_box(client, world, password, clock):
    login(client, world["pat"], password)
    send_and_open(client, clock)
    client.post(reverse("logout"))
    login(client, world["pat"], password)
    assert not is_open(client)


def test_opening_a_box_gives_the_session_a_new_key(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)
    before = client.session.session_key
    enter(client, last_code())
    assert client.session.session_key != before


# --- one code, one box, every door --------------------------------------------------------------


def test_one_code_opens_the_box_in_every_vault_it_sits_in(client, world, password, clock):
    login(client, world["pat"], password)
    send_and_open(client, clock, "family")
    assert is_open(client, "office", "secrets")


def test_one_code_opens_only_that_box(client, world, password, clock):
    login(client, world["pat"], password)
    send_and_open(client, clock)
    assert not is_open(client, "office", "keys")


def test_a_code_for_one_box_does_not_open_another(client, world, password, clock):
    login(client, world["pat"], password)
    send(client)  # a code for Secrets...
    code = last_code()
    clock.move(seconds=61)
    send(client, "office", "keys")
    enter(client, last_code(), "office", "keys")
    client.logout()
    login(client, world["pat"], password)
    assert "That code" in enter(client, code, "office", "keys")  # ...doesn't open Keys
    assert not is_open(client, "office", "keys")


# --- hidden boxes, POST only, failures ----------------------------------------------------------


def test_someone_without_a_tick_gets_404_and_no_email(client, world, password, clock):
    login(client, world["lee"], password)
    url = reverse("vaults:send-code", args=["family", "secrets"])
    assert client.post(url).status_code == 404
    url = reverse("vaults:check-code", args=["family", "secrets"])
    assert client.post(url, {"code": "123456"}).status_code == 404
    assert mail.outbox == []


def test_codes_are_never_sent_or_checked_by_get(client, world, password, clock):
    login(client, world["pat"], password)
    assert client.get(reverse("vaults:send-code", args=["family", "secrets"])).status_code == 405
    url = reverse("vaults:check-code", args=["family", "secrets"])
    assert client.get(url, {"code": "123456"}).status_code == 405
    assert mail.outbox == []


def test_a_normal_box_never_sends_a_code(client, world, password, clock):
    login(client, world["pat"], password)
    send(client, box="recipes")
    assert mail.outbox == []
    assert BoxCodeRequest.objects.count() == 0


def test_when_the_email_service_refuses_the_page_says_so(
    client, world, password, clock, monkeypatch
):
    def refuse(user, code):
        raise smtplib.SMTPDataError(550, b"daily limit reached")

    monkeypatch.setattr(codes, "email", refuse)
    login(client, world["pat"], password)
    page = send(client)
    assert "We couldn't send your code. Please try again later." in page
    assert 'data-test="code-input"' not in page  # the code that never arrived doesn't work
    assert BoxCode.objects.count() == 0
    assert BoxCodeRequest.objects.count() == 1  # it still counts, so it can't be hammered


def test_no_email_address_says_so(client, world, password, clock):
    login(client, world["sam"], password)
    assert "Your account has no email address" in send(client)
    assert mail.outbox == []


def test_the_log_records_events_but_never_the_code(client, world, password, clock, caplog):
    caplog.set_level("INFO", logger="vaults.codes")
    login(client, world["pat"], password)
    send(client)
    code = last_code()
    enter(client, wrong(code))
    enter(client, code)
    text = caplog.text
    assert "box code sent" in text
    assert "box code wrong" in text
    assert "box code right" in text
    assert code not in text
    assert wrong(code) not in text


def test_the_code_never_appears_on_a_page(client, world, password, clock):
    login(client, world["pat"], password)
    page = send(client)
    code = last_code()
    assert code not in page
    assert code not in visit(client)


def test_typing_a_code_into_a_normal_box_does_nothing(client, world, password, clock):
    login(client, world["pat"], password)
    enter(client, "123456", box="recipes")
    assert codes.SESSION_KEY not in client.session
    assert codes.tries_left(world["pat"], world["secrets"]) == 3
