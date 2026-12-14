"""The test suite must never touch the real database (Supabase, ADR 0004).

The test runner creates and deletes a database on whatever server it's pointed at, so
config/settings_test.py ignores DATABASE_URL and uses DJANGO_TEST_DATABASE_URL (CI's
throwaway Postgres) or local SQLite. These tests prove that fence holds.
"""

import os
import subprocess
import sys
from pathlib import Path

from django.conf import settings

ROOT = Path(__file__).resolve().parent.parent
FAKE_SUPABASE_URL = "postgres://postgres.abcdef:not-a-real-password@aws-0-us-east-1.pooler.supabase.com:5432/postgres"


def test_this_test_run_is_not_using_supabase():
    db = settings.DATABASES["default"]
    assert "supabase" not in str(db.get("HOST", "")).lower()
    assert "supabase" not in str(db.get("NAME", "")).lower()


def test_database_url_from_the_shell_or_env_file_is_ignored_by_tests():
    """Even with DATABASE_URL pointing at Supabase, test settings choose the test database."""
    env = dict(os.environ)
    env.update(
        {"DATABASE_URL": FAKE_SUPABASE_URL, "DJANGO_SETTINGS_MODULE": "config.settings_test"}
    )
    code = (
        "import django; django.setup(); from django.conf import settings as s; "
        "d = s.DATABASES['default']; print(d['ENGINE'], d.get('HOST', ''))"
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True, timeout=60
    )
    assert result.returncode == 0, result.stderr
    engine_and_host = result.stdout.strip().splitlines()[-1]
    assert "supabase" not in engine_and_host, engine_and_host


def test_without_a_test_database_url_tests_fall_back_to_sqlite_not_database_url():
    env = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_TEST_")}
    env.update(
        {
            "DATABASE_URL": FAKE_SUPABASE_URL,
            "DJANGO_SETTINGS_MODULE": "config.settings_test",
            "DJANGO_DOTENV": "false",  # ignore the local .env's DJANGO_TEST_DATABASE_URL
        }
    )
    code = (
        "import django; django.setup(); from django.conf import settings as s; "
        "print(s.DATABASES['default']['ENGINE'])"
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True, timeout=60
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip().splitlines()[-1] == "django.db.backends.sqlite3"
