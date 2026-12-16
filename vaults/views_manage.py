"""Who sees what (#15): the owner ticks and un-ticks boxes for each person.

Owner-only. Everyone else gets 404, so the pages don't reveal they exist. A change takes
effect on the person's next request, because every page asks vaults/access.py afresh.
"""

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Count, Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods

from vaults.access import require_owner
from vaults.models import BoxAccess, Vault, VaultBox


def _people():
    """Everyone who isn't an owner. Owners see everything, so ticks mean nothing for them."""
    return get_user_model().objects.filter(is_superuser=False).order_by("username")


@require_GET
def people(request):
    require_owner(request.user)
    rows = _people().annotate(open_boxes=Count("box_access"))
    return render(request, "vaults/manage_people.html", {"people": rows})


@require_http_methods(["GET", "POST"])
def person(request, user_id):
    require_owner(request.user)
    person = get_object_or_404(_people(), pk=user_id)
    ticked = set(BoxAccess.objects.filter(user=person).values_list("entry_id", flat=True))

    if request.method == "POST":
        known = set(VaultBox.objects.values_list("id", flat=True))
        wanted = {int(v) for v in request.POST.getlist("entry") if v.isdigit()} & known
        tick_all = request.POST.get("tick_all", "")
        if tick_all.isdigit():
            wanted |= set(
                VaultBox.objects.filter(vault_id=int(tick_all)).values_list("id", flat=True)
            )
        opened, closed = wanted - ticked, ticked - wanted
        with transaction.atomic():
            BoxAccess.objects.filter(user=person, entry_id__in=closed).delete()
            for entry_id in sorted(opened):
                BoxAccess.objects.create(user=person, entry_id=entry_id, granted_by=request.user)
        messages.success(
            request,
            f"Saved for {person.get_username()}: {len(opened)} opened, {len(closed)} closed.",
        )
        return redirect("manage:person", user_id=person.pk)  # so a refresh can't re-submit

    vaults = Vault.objects.prefetch_related(
        Prefetch("entries", queryset=VaultBox.objects.select_related("box"))
    )
    return render(
        request,
        "vaults/manage_person.html",
        {"person": person, "vaults": vaults, "ticked": ticked},
    )
