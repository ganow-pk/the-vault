from django.contrib import admin

from vaults.models import Box, BoxAccess, BoxLock, Vault, VaultAccess, VaultBox


class VaultBoxInline(admin.TabularInline):
    model = VaultBox
    extra = 1
    autocomplete_fields = ["box"]


@admin.register(Vault)
class VaultAdmin(admin.ModelAdmin):
    list_display = ["name", "slug"]
    prepopulated_fields = {"slug": ["name"]}
    search_fields = ["name"]
    inlines = [VaultBoxInline]


@admin.register(Box)
class BoxAdmin(admin.ModelAdmin):
    list_display = ["name", "kind", "sensitive"]
    list_filter = ["kind", "sensitive"]
    prepopulated_fields = {"slug": ["name"]}
    search_fields = ["name"]


@admin.register(VaultBox)
class VaultBoxAdmin(admin.ModelAdmin):
    list_display = ["vault", "box", "position"]
    list_filter = ["vault"]
    search_fields = ["vault__name", "box__name"]


@admin.register(BoxAccess)
class BoxAccessAdmin(admin.ModelAdmin):
    """A box tick. The owner normally uses the "Who sees what" page (#15) instead."""

    list_display = ["user", "entry", "granted_by", "granted_at"]
    list_filter = ["entry__vault"]
    autocomplete_fields = ["entry"]
    readonly_fields = ["granted_by", "granted_at"]

    def save_model(self, request, obj, form, change):
        if not change:
            obj.granted_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(VaultAccess)
class VaultAccessAdmin(admin.ModelAdmin):
    """A vault tick. The owner normally uses the "Who sees what" page (#15) instead."""

    list_display = ["user", "vault", "granted_by", "granted_at"]
    list_filter = ["vault"]
    readonly_fields = ["granted_by", "granted_at"]

    def save_model(self, request, obj, form, change):
        if not change:
            obj.granted_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(BoxLock)
class BoxLockAdmin(admin.ModelAdmin):
    """Wrong code tries (#53). The owner can clear a lock here by deleting its row.
    Codes themselves are never shown in the admin, not even their hashes."""

    list_display = ["user", "box", "wrong_tries", "locked_until"]
    readonly_fields = ["user", "box", "wrong_tries", "locked_until"]

    def has_add_permission(self, request):
        return False
