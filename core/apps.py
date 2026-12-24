from django.apps import AppConfig
from django.db.models.signals import post_migrate


class CoreConfig(AppConfig):
    name = "core"

    def ready(self):
        # Importing registers the `check --database` RLS check; the hook enables RLS
        # on new tables right after migrations create them (PostgreSQL only).
        from core import db_security, email_checks  # noqa: F401  (registers checks)

        # No sender filter: Django only sends post_migrate for apps that have models,
        # and this app has none. It runs once per app after all migrations; it's cheap
        # and idempotent (it only touches tables that still lack RLS).
        post_migrate.connect(db_security.enable_rls_after_migrate, dispatch_uid="vault-enable-rls")
