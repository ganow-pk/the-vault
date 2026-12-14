"""Database hardening (ADR 0004, #52): RLS on every table, Django's own login.

The PostgreSQL tests run in CI (a throwaway postgres:17 container); locally, on SQLite,
they're skipped and the SQLite behaviour is tested instead.
"""

from types import SimpleNamespace

import pytest
from django.core.management import CommandError, call_command
from django.db import connection

from core import db_security

postgres_only = pytest.mark.skipif(
    connection.vendor != "postgresql", reason="needs PostgreSQL (runs in CI)"
)

GOOD_PASSWORD = "TestOnlyLettersAndNumbers2026"  # fake; only ever used in the CI container


@pytest.mark.parametrize(
    ("password", "problem"),
    [
        ("Short1", "at least 20 characters"),
        ("Has-Symbols-And-Is-Long-Enough-1", "letters and numbers only"),
        ("ÄccentedLettersAreNotAsciiOkay123", "letters and numbers only"),
    ],
)
def test_weak_or_url_breaking_passwords_are_rejected(password, problem):
    assert any(problem in p for p in db_security.validate_app_password(password))


def test_a_long_letters_and_numbers_password_is_accepted():
    assert db_security.validate_app_password(GOOD_PASSWORD) == []


def test_rls_helpers_do_nothing_on_sqlite(monkeypatch):
    sqlite = SimpleNamespace(vendor="sqlite")
    monkeypatch.setattr(db_security, "connections", {"default": sqlite})
    assert db_security.tables_without_rls(sqlite) == []
    assert db_security.check_every_table_has_rls(databases=["default"]) == []
    db_security.enable_rls_after_migrate(sender=None, using="default")  # no error, no-op


def test_create_app_role_refuses_to_run_on_sqlite(monkeypatch):
    monkeypatch.setattr(connection, "vendor", "sqlite")
    with pytest.raises(CommandError, match="only works on PostgreSQL"):
        call_command("create_app_role")


@postgres_only
@pytest.mark.django_db
def test_every_table_has_rls_after_migrate():
    with connection.cursor() as c:
        c.execute("select count(*) from pg_tables where schemaname = 'public'")
        assert c.fetchone()[0] > 0  # sanity: the migrated tables are there
    assert db_security.tables_without_rls(connection) == []


@postgres_only
@pytest.mark.django_db
def test_the_check_catches_a_table_without_rls_and_migrate_fixes_it():
    with connection.cursor() as c:
        c.execute("create table public.rls_probe (id int)")  # rolled back after the test
    errors = db_security.check_every_table_has_rls(databases=["default"])
    assert [e.id for e in errors] == ["vault.E001"]
    assert "rls_probe" in errors[0].msg
    assert db_security.enable_rls_on_all_tables(connection) == ["rls_probe"]
    assert db_security.check_every_table_has_rls(databases=["default"]) == []


@postgres_only
@pytest.mark.django_db
def test_create_app_role_stores_only_a_scram_hash_and_least_privilege(monkeypatch):
    monkeypatch.setattr("getpass.getpass", lambda prompt="": GOOD_PASSWORD)
    call_command("create_app_role", role="vault_app_test")  # rolled back after the test
    with connection.cursor() as c:
        c.execute(
            "select rolpassword, rolsuper, rolbypassrls, rolcreaterole, rolcanlogin "
            "from pg_authid where rolname = %s",
            ["vault_app_test"],
        )
        stored, superuser, bypass_rls, create_role, can_login = c.fetchone()
        c.execute("select has_schema_privilege('vault_app_test', 'public', 'CREATE')")
        can_create_in_public = c.fetchone()[0]
    assert stored.startswith("SCRAM-SHA-256$")
    assert GOOD_PASSWORD not in stored
    assert (superuser, bypass_rls, create_role, can_login) == (False, False, False, True)
    assert can_create_in_public


@postgres_only
@pytest.mark.django_db
def test_create_app_role_changes_nothing_when_the_passwords_differ(monkeypatch):
    answers = iter([GOOD_PASSWORD, GOOD_PASSWORD + "x"])
    monkeypatch.setattr("getpass.getpass", lambda prompt="": next(answers))
    with pytest.raises(CommandError, match="didn't match"):
        call_command("create_app_role", role="vault_app_test")
    with connection.cursor() as c:
        c.execute("select count(*) from pg_roles where rolname = 'vault_app_test'")
        assert c.fetchone()[0] == 0
