"""The ONE place that answers "what may this person see?" (ADR 0006, T-06).

Rules:
- The owner (a superuser) sees every vault and every box.
- Anyone else sees a vault only if at least one box in it is ticked for them, and inside
  it only their ticked boxes.
- Anything a person may not see raises Http404, exactly like something that doesn't
  exist, so nobody can tell a hidden vault or box is there.
"""

from django.db.models import QuerySet
from django.http import Http404

from vaults.models import Vault, VaultBox


def is_owner(user) -> bool:
    return bool(user.is_authenticated and user.is_superuser)


def require_owner(user) -> None:
    """Owner-only pages answer everyone else with 404, so they don't reveal they exist."""
    if not is_owner(user):
        raise Http404("Not found.")


def visible_vaults(user) -> QuerySet[Vault]:
    if is_owner(user):
        return Vault.objects.all()
    if not user.is_authenticated:
        return Vault.objects.none()
    return Vault.objects.filter(entries__access__user=user).distinct()


def visible_entries(user, vault: Vault) -> QuerySet[VaultBox]:
    entries = VaultBox.objects.filter(vault=vault).select_related("box")
    if is_owner(user):
        return entries
    if not user.is_authenticated:
        return entries.none()
    return entries.filter(access__user=user)


def get_vault_or_404(user, vault_slug: str) -> Vault:
    vault = visible_vaults(user).filter(slug=vault_slug).first()
    if vault is None:
        raise Http404("No such vault.")
    return vault


def get_entry_or_404(user, vault_slug: str, box_slug: str) -> VaultBox:
    vault = get_vault_or_404(user, vault_slug)
    entry = visible_entries(user, vault).filter(box__slug=box_slug).first()
    if entry is None:
        raise Http404("No such box.")
    return entry
