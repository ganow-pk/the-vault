"""Vaults and boxes (ADR 0006).

- A **Box** is one subject (Cooking, Work tickets, ...). Its *kind* decides what the page shows.
- A **Vault** is a door (e.g. Family, Office) holding a *list* of boxes: one box can sit in
  many vaults, and editing it once updates it everywhere.
- **BoxAccess** is the owner's tick: this person may open this box *in this vault*.
  A person's vault door appears once at least one box in it is ticked for them.

Never query these models directly in views; go through vaults/access.py, so every page
asks the same question ("what may this person see?") the same way.
"""

from django.conf import settings
from django.db import models


class Box(models.Model):
    class Kind(models.TextChoices):
        TICKETS = "tickets", "Tickets (kanban board)"
        PORTFOLIO = "portfolio", "Portfolio"
        PROJECTS = "projects", "Projects"
        COOKING = "cooking", "Cooking"
        COLLECTION = "collection", "Collection"

    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=80, unique=True)
    kind = models.CharField(max_length=20, choices=Kind.choices)
    sensitive = models.BooleanField(
        default=False, help_text="Sensitive boxes ask for an emailed code on every visit."
    )
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "boxes"

    def __str__(self):
        return self.name


class Vault(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=80, unique=True)
    description = models.TextField(blank=True)
    boxes = models.ManyToManyField(Box, through="VaultBox", related_name="vaults")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class VaultBox(models.Model):
    """One box's place in one vault's list."""

    vault = models.ForeignKey(Vault, on_delete=models.CASCADE, related_name="entries")
    box = models.ForeignKey(Box, on_delete=models.CASCADE, related_name="entries")
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "box__name"]
        constraints = [
            models.UniqueConstraint(fields=["vault", "box"], name="unique_box_per_vault")
        ]
        verbose_name = "box in vault"
        verbose_name_plural = "boxes in vaults"

    def __str__(self):
        return f"{self.vault} › {self.box}"


class BoxAccess(models.Model):
    """The owner's tick: `user` may open `entry.box` inside `entry.vault`."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="box_access"
    )
    entry = models.ForeignKey(VaultBox, on_delete=models.CASCADE, related_name="access")
    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )
    granted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "entry"], name="one_tick_per_person_per_box")
        ]
        verbose_name = "box access"
        verbose_name_plural = "box access"

    def __str__(self):
        return f"{self.user} → {self.entry}"


class VaultAccess(models.Model):
    """The first tick: `user` may see the `vault` door. Each box inside needs its own tick
    (BoxAccess), and a box opens only when both are ticked."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="vault_access"
    )
    vault = models.ForeignKey(Vault, on_delete=models.CASCADE, related_name="access")
    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )
    granted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "vault"], name="one_vault_tick_per_person")
        ]
        verbose_name = "vault access"
        verbose_name_plural = "vault access"

    def __str__(self):
        return f"{self.user} → {self.vault}"


# --- Sensitive-box codes (#53, threat model T-20/T-24) ---------------------------------
# Keyed on the Box itself, not on "the box in this vault": one code unlocks the box wherever
# it's opened (decision A, 2026-12-30), and the planned "separate boxes" change needs no
# change here. The rules live in vaults/codes.py.


class BoxCode(models.Model):
    """The one live emailed code for one person and one sensitive box.

    Only a keyed hash of the code is stored. A new code replaces the old one (one row per
    person per box), and a used or expired code is deleted.
    """

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    box = models.ForeignKey(Box, on_delete=models.CASCADE, related_name="+")
    code_hash = models.CharField(max_length=128)
    expires_at = models.DateTimeField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "box"], name="one_live_code_per_person_per_box")
        ]

    def __str__(self):
        return f"code for {self.user} → {self.box}"


class BoxCodeRequest(models.Model):
    """One "Send me a code" press, kept for the rate limit (never holds the code)."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    box = models.ForeignKey(Box, on_delete=models.CASCADE, related_name="+")
    requested_at = models.DateTimeField(db_index=True)

    def __str__(self):
        return f"{self.user} asked for {self.box} at {self.requested_at:%Y-%m-%d %H:%M}"


class BoxLock(models.Model):
    """Wrong tries for one person and one sensitive box. They count across codes (a new code
    doesn't reset them); the 3rd locks the box for that person for 30 minutes."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    box = models.ForeignKey(Box, on_delete=models.CASCADE, related_name="+")
    wrong_tries = models.PositiveSmallIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "box"], name="one_lock_per_person_per_box")
        ]

    def __str__(self):
        return f"{self.user} → {self.box}: {self.wrong_tries} wrong"
