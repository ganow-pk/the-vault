"""Load vaults and boxes from a JSON file.

The real list is private (vault-dev-planning/seed/vaults.json, never in this repo):

    python manage.py load_vaults ../vault-dev-planning/seed/vaults.json

Safe to run again: boxes and vaults are matched by name and updated; each vault's list is
put in the file's order. It never deletes anything and never touches box access (ticks).
A box left out of a vault's list stays in the vault and is reported, so you can remove it
in the admin on purpose (removing it also removes everyone's tick for it there).
"""

import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify

from vaults.models import Box, Vault, VaultBox


class Command(BaseCommand):
    help = "Create or update vaults and boxes from a JSON file (the private seed list)."

    def add_arguments(self, parser):
        parser.add_argument("path", help="path to the JSON file")

    def handle(self, *args, path, **options):
        try:
            data = json.loads(Path(path).read_text())
        except (OSError, ValueError) as exc:
            raise CommandError(f"Can't read {path}: {exc}") from exc

        kinds = set(Box.Kind.values)
        counts = {"boxes": 0, "vaults": 0, "entries": 0}
        with transaction.atomic():
            for item in data.get("boxes", []):
                if item.get("kind") not in kinds:
                    raise CommandError(
                        f"Box {item.get('name')!r}: unknown kind {item.get('kind')!r} "
                        f"(use one of {', '.join(sorted(kinds))})."
                    )
                Box.objects.update_or_create(
                    name=item["name"],
                    defaults={
                        "slug": slugify(item["name"]),
                        "kind": item["kind"],
                        "sensitive": bool(item.get("sensitive", False)),
                    },
                )
                counts["boxes"] += 1

            for item in data.get("vaults", []):
                names = item.get("boxes", [])
                boxes = {b.name: b for b in Box.objects.filter(name__in=names)}
                missing = [n for n in names if n not in boxes]
                if missing:
                    raise CommandError(f"Vault {item['name']!r} lists unknown boxes: {missing}")
                vault, _ = Vault.objects.update_or_create(
                    name=item["name"], defaults={"slug": slugify(item["name"])}
                )
                counts["vaults"] += 1
                for position, name in enumerate(names):
                    VaultBox.objects.update_or_create(
                        vault=vault, box=boxes[name], defaults={"position": position}
                    )
                    counts["entries"] += 1
                extra = VaultBox.objects.filter(vault=vault).exclude(box__name__in=names)
                for entry in extra:
                    self.stdout.write(
                        self.style.WARNING(f"Left in place: {entry} (not in the file).")
                    )

        self.stdout.write(
            self.style.SUCCESS(
                f"Loaded {counts['boxes']} boxes, {counts['vaults']} vaults, "
                f"{counts['entries']} box-in-vault entries. Box access (ticks) untouched."
            )
        )
