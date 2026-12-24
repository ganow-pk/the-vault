"""Who sees what (#15), in PK's layout.

Top: USERS down the side, VAULTS across the top. A tick lets that person see the vault's
door. Below: click a person's name to open their box sections, one per vault they can see,
with a Permission tick for each box. A box opens only when its vault AND the box are ticked.

Owner-only. Everyone else gets 404, so the page doesn't reveal it exists. A change takes
effect on the person's next request, because every page asks vaults/access.py afresh.
"""

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Prefetch
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from vaults.access import require_owner
from vaults.models import BoxAccess, Vault, VaultAccess, VaultBox


def _people():
    """Everyone who isn't an owner. Owners see everything, so ticks mean nothing for them."""
    return list(get_user_model().objects.filter(is_superuser=False).order_by("username"))


def _pick(raw, people_ids):
    """A person's id from the page, or None if it's missing, junk, or not a listed person."""
    raw = raw or ""
    return int(raw) if raw.isdigit() and int(raw) in people_ids else None


def _pairs(values, left_ids, right_ids):
    """Turn posted "<person id>:<thing id>" values into pairs, dropping junk and forgeries."""
    pairs = set()
    for value in values:
        left, _, right = value.partition(":")
        if left.isdigit() and right.isdigit():
            pair = (int(left), int(right))
            if pair[0] in left_ids and pair[1] in right_ids:
                pairs.add(pair)
    return pairs


def _grid_url(person_id):
    url = reverse("manage:grid")
    return f"{url}?user={person_id}" if person_id else url


@require_http_methods(["GET", "POST"])
def grid(request):
    require_owner(request.user)
    people = _people()
    people_ids = {p.pk for p in people}
    vault_ticks = set(
        VaultAccess.objects.filter(user_id__in=people_ids).values_list("user_id", "vault_id")
    )

    if request.method == "POST":
        return _save(request, people_ids, vault_ticks)

    selected = _pick(request.GET.get("user"), people_ids)
    vaults = list(
        Vault.objects.prefetch_related(
            Prefetch("entries", queryset=VaultBox.objects.select_related("box"))
        )
    )
    rows = [
        {
            "person": person,
            "selected": person.pk == selected,
            "cells": [
                {
                    "vault": vault,
                    "value": f"{person.pk}:{vault.pk}",
                    "checked": (person.pk, vault.pk) in vault_ticks,
                }
                for vault in vaults
            ],
        }
        for person in people
    ]
    person = next((p for p in people if p.pk == selected), None)
    sections = []
    if person:
        box_ticks = set(BoxAccess.objects.filter(user=person).values_list("entry_id", flat=True))
        sections = [
            {
                "vault": vault,
                "rows": [
                    {
                        "entry": entry,
                        "value": f"{person.pk}:{entry.pk}",
                        "checked": entry.pk in box_ticks,
                    }
                    for entry in vault.entries.all()
                ],
            }
            for vault in vaults
            if (person.pk, vault.pk) in vault_ticks
        ]
    return render(
        request,
        "vaults/manage_grid.html",
        {"people": people, "vaults": vaults, "rows": rows, "person": person, "sections": sections},
    )


def _save(request, people_ids, vault_ticks):
    """Vault ticks are saved for everyone on the page. Box ticks are saved only for the
    person whose box sections were open, and only inside vaults they can still see."""
    vault_ids = set(Vault.objects.values_list("id", flat=True))
    wanted_vaults = _pairs(request.POST.getlist("vault"), people_ids, vault_ids)
    vaults_opened, vaults_closed = wanted_vaults - vault_ticks, vault_ticks - wanted_vaults
    boxes_opened, boxes_closed = 0, 0
    shown = _pick(request.POST.get("user"), people_ids)

    with transaction.atomic():
        for user_id, vault_id in vaults_closed:
            VaultAccess.objects.filter(user_id=user_id, vault_id=vault_id).delete()
            removed, _ = BoxAccess.objects.filter(
                user_id=user_id, entry__vault_id=vault_id
            ).delete()
            boxes_closed += removed
        for user_id, vault_id in sorted(vaults_opened):
            VaultAccess.objects.create(user_id=user_id, vault_id=vault_id, granted_by=request.user)

        if shown is not None:
            # Only the sections that were on the page, for vaults that are still ticked.
            kept = {v for u, v in vault_ticks & wanted_vaults if u == shown}
            entry_ids = set(VaultBox.objects.filter(vault_id__in=kept).values_list("id", flat=True))
            current = set(
                BoxAccess.objects.filter(user_id=shown, entry_id__in=entry_ids).values_list(
                    "entry_id", flat=True
                )
            )
            wanted = {e for _, e in _pairs(request.POST.getlist("box"), {shown}, entry_ids)}
            BoxAccess.objects.filter(user_id=shown, entry_id__in=current - wanted).delete()
            for entry_id in sorted(wanted - current):
                BoxAccess.objects.create(user_id=shown, entry_id=entry_id, granted_by=request.user)
            boxes_opened, boxes_closed = len(wanted - current), boxes_closed + len(current - wanted)

    messages.success(
        request,
        f"Saved. Vaults: {len(vaults_opened)} opened, {len(vaults_closed)} closed. "
        f"Boxes: {boxes_opened} opened, {boxes_closed} closed.",
    )
    # Clicking a name saves too, then opens that person's boxes.
    next_person = _pick(request.POST.get("open"), people_ids) or shown
    return redirect(_grid_url(next_person))  # a redirect, so a refresh can't re-submit
