from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils import formats, timezone
from django.views.decorators.http import require_GET, require_POST

from vaults import codes
from vaults.access import get_entry_or_404, get_vault_or_404, visible_entries

# Which release brings each kind of box to life (ROADMAP.md).
COMING_IN = {
    "tickets": "v0.4",
    "portfolio": "v0.5",
    "projects": "v0.7",
    "cooking": "v0.8",
    "collection": "a later release",
}

# What the person sees for each code result (#53). {time} is when a wait or lock ends.
MESSAGES = {
    "sent": "We sent a code to your email. It works once, for 5 minutes.",
    "unlocked": "Box opened.",
    "wrong": "That code isn't right. {left} left before this box locks for 30 minutes.",
    "locked": "This box is locked after 3 wrong codes. Try again after {time}.",
    "too-soon": "You can ask for another code after {time}.",
    "no-code": "That code has run out. Send yourself a new one.",
    "send-failed": "We couldn't send your code. Please try again later.",
    "no-email": "Your account has no email address, so we can't send a code. Ask the owner.",
}


def clock_time(when) -> str:
    return formats.time_format(timezone.localtime(when), "g:i A")


@require_GET
def vault_detail(request, vault_slug):
    vault = get_vault_or_404(request.user, vault_slug)
    entries = visible_entries(request.user, vault)
    return render(request, "vaults/vault_detail.html", {"vault": vault, "entries": entries})


@require_GET
def box_detail(request, vault_slug, box_slug):
    entry = get_entry_or_404(request.user, vault_slug, box_slug)
    box = entry.box
    if not codes.is_open(request, box):
        until = codes.locked_until(request.user, box)
        return render(
            request,
            "vaults/box_locked.html",
            {
                "vault": entry.vault,
                "box": box,
                "locked_until": clock_time(until) if until else None,
                "has_live_code": codes.has_live_code(request.user, box),
            },
        )
    return render(
        request,
        "vaults/box_detail.html",
        {"vault": entry.vault, "box": box, "coming_in": COMING_IN[box.kind]},
    )


def _say(request, result, box):
    text = MESSAGES.get(result.reason)
    if text is None:
        return
    text = text.format(
        time=clock_time(result.until) if result.until else "",
        left=_tries(codes.tries_left(request.user, box)),
    )
    (messages.success if result.ok else messages.error)(request, text)


def _tries(n):
    return f"{n} try" if n == 1 else f"{n} tries"


@require_POST
def send_code(request, vault_slug, box_slug):
    entry = get_entry_or_404(request.user, vault_slug, box_slug)
    _say(request, codes.send_code(request.user, entry.box), entry.box)
    return redirect("vaults:box", vault_slug, box_slug)


@require_POST
def check_code(request, vault_slug, box_slug):
    entry = get_entry_or_404(request.user, vault_slug, box_slug)
    _say(request, codes.check_code(request, entry.box, request.POST.get("code", "")), entry.box)
    return redirect("vaults:box", vault_slug, box_slug)
