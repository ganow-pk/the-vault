"""Database hardening for Supabase PostgreSQL (ADR 0004).

- Row Level Security (RLS) is enabled on every table in the public schema. Django's own
  role owns its tables, so RLS doesn't get in Django's way; Supabase's public roles
  (anon, authenticated) get no policies, so they see nothing even if the Data API is
  switched back on by mistake.
- Django logs in as its own role (create_app_role), never Supabase's admin role.

Everything here is a no-op on SQLite (local development and most tests).
"""

from django.core import checks
from django.db import connections

APP_ROLE_DEFAULT = "vault_app"
MIN_APP_PASSWORD_LENGTH = 20

TABLES_WITHOUT_RLS_SQL = """
    select c.relname
    from pg_class c join pg_namespace n on n.oid = c.relnamespace
    where n.nspname = 'public' and c.relkind in ('r', 'p') and not c.relrowsecurity
    order by c.relname
"""


def is_postgres(connection) -> bool:
    return connection.vendor == "postgresql"


def tables_without_rls(connection) -> list[str]:
    """Names of public-schema tables that don't have RLS enabled (empty on SQLite)."""
    if not is_postgres(connection):
        return []
    with connection.cursor() as cursor:
        cursor.execute(TABLES_WITHOUT_RLS_SQL)
        return [row[0] for row in cursor.fetchall()]


def enable_rls_on_all_tables(connection) -> list[str]:
    """Turn RLS on for every public table that lacks it. Returns the tables changed."""
    from psycopg import sql

    changed = tables_without_rls(connection)
    with connection.cursor() as cursor:
        for table in changed:
            stmt = sql.SQL("alter table {} enable row level security").format(
                sql.Identifier("public", table)
            )
            cursor.execute(stmt.as_string(connection.connection))
    return changed


def enable_rls_after_migrate(sender, using="default", **kwargs):
    """post_migrate hook: new tables get RLS the moment migrations create them."""
    connection = connections[using]
    if is_postgres(connection):
        enable_rls_on_all_tables(connection)


@checks.register(checks.Tags.database)
def check_every_table_has_rls(app_configs=None, databases=None, **kwargs):
    """`manage.py check --database default` fails if any public table lacks RLS."""
    errors = []
    for alias in databases or []:
        missing = tables_without_rls(connections[alias])
        if missing:
            errors.append(
                checks.Error(
                    f"Row Level Security is off for: {', '.join(missing)}",
                    hint="Run `manage.py migrate` (it enables RLS), or check who owns the table.",
                    id="vault.E001",
                )
            )
    return errors


def validate_app_password(password: str) -> list[str]:
    """Rules for Django's database password. Returns the problems (empty = OK)."""
    problems = []
    if len(password) < MIN_APP_PASSWORD_LENGTH:
        problems.append(f"use at least {MIN_APP_PASSWORD_LENGTH} characters")
    if not password.isalnum() or not password.isascii():
        problems.append("use letters and numbers only (symbols break the connection string)")
    return problems
