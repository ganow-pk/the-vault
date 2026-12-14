from django.shortcuts import render
from django.views.decorators.http import require_GET

from vaults.access import get_entry_or_404, get_vault_or_404, visible_entries

# Which release brings each kind of box to life (ROADMAP.md).
COMING_IN = {
    "tickets": "v0.4",
    "portfolio": "v0.5",
    "projects": "v0.7",
    "cooking": "v0.8",
    "collection": "a later release",
}


@require_GET
def vault_detail(request, vault_slug):
    vault = get_vault_or_404(request.user, vault_slug)
    entries = visible_entries(request.user, vault)
    return render(request, "vaults/vault_detail.html", {"vault": vault, "entries": entries})


@require_GET
def box_detail(request, vault_slug, box_slug):
    entry = get_entry_or_404(request.user, vault_slug, box_slug)
    return render(
        request,
        "vaults/box_detail.html",
        {"vault": entry.vault, "box": entry.box, "coming_in": COMING_IN[entry.box.kind]},
    )
