"""Anyone who already has a box ticked gets a vault tick for that box's vault, so nobody
loses access when the two-tick rule (vault, then box) starts."""

from django.db import migrations


def give_vault_ticks(apps, schema_editor):
    BoxAccess = apps.get_model("vaults", "BoxAccess")
    VaultAccess = apps.get_model("vaults", "VaultAccess")
    rows = BoxAccess.objects.values_list("user_id", "entry__vault_id", "granted_by_id")
    for user_id, vault_id, granted_by_id in rows:
        VaultAccess.objects.get_or_create(
            user_id=user_id, vault_id=vault_id, defaults={"granted_by_id": granted_by_id}
        )


class Migration(migrations.Migration):
    dependencies = [("vaults", "0002_vault_access")]

    operations = [migrations.RunPython(give_vault_ticks, migrations.RunPython.noop)]
