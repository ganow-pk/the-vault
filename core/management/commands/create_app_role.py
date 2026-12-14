"""Create (or re-key) Django's own PostgreSQL login on Supabase (ADR 0004, #52).

Run it ONCE while .env still logs in as Supabase's admin role (`postgres`):

    python manage.py create_app_role

It asks for the new password twice without showing it. Only a SCRAM-SHA-256 hash of the
password is sent to the database, so the real password never appears in SQL history,
server logs, or this terminal. Then switch .env to the new role.
"""

import getpass

from django.core.management.base import BaseCommand, CommandError
from django.db import connection

from core.db_security import APP_ROLE_DEFAULT, is_postgres, validate_app_password


class Command(BaseCommand):
    help = "Create or update Django's own least-privilege database role (PostgreSQL only)."

    def add_arguments(self, parser):
        parser.add_argument("--role", default=APP_ROLE_DEFAULT, help="role name to create")

    def handle(self, *args, role, **options):
        if not is_postgres(connection):
            raise CommandError("This command only works on PostgreSQL (set DATABASE_URL).")
        if not role.isidentifier() or role.lower() != role:
            raise CommandError("Role names must be lowercase letters, numbers and _.")

        password = getpass.getpass(f"New password for database role {role!r}: ")
        problems = validate_app_password(password)
        if problems:
            raise CommandError("Password rejected: " + "; ".join(problems) + ".")
        if getpass.getpass("Type it again: ") != password:
            raise CommandError("The two passwords didn't match. Nothing was changed.")

        from psycopg import sql

        connection.ensure_connection()
        pg = connection.connection
        # libpq hashes the password on THIS machine; only the hash goes over the wire.
        verifier = pg.pgconn.encrypt_password(
            password.encode(), role.encode(), b"scram-sha-256"
        ).decode()
        del password

        with connection.cursor() as cursor:
            cursor.execute("select 1 from pg_roles where rolname = %s", [role])
            exists = cursor.fetchone() is not None
            action = (
                "alter role {} with login password {}"
                if exists
                else (
                    "create role {} with login password {} "
                    "nosuperuser nocreatedb nocreaterole noreplication nobypassrls"
                )
            )
            cursor.execute(
                sql.SQL(action).format(sql.Identifier(role), sql.Literal(verifier)).as_string(pg)
            )
            cursor.execute(
                sql.SQL("grant usage, create on schema public to {}")
                .format(sql.Identifier(role))
                .as_string(pg)
            )

        verb = "Updated" if exists else "Created"
        self.stdout.write(
            self.style.SUCCESS(f"{verb} role {role!r} (password stored as a SCRAM hash).")
        )
        self.stdout.write(
            "Next: in .env, change the DATABASE_URL user from 'postgres.<ref>' to "
            f"'{role}.<ref>' and the password to the one you just typed."
        )
