"""Settings for the test suite: the real settings with test-only environment defaults.

Only values the suite needs are defaulted here; everything else is the production code path.
Production-mode behaviour is tested separately in tests/test_deploy_checks.py.
"""

import os
from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parent.parent

# Read .env first so the DJANGO_TEST_* lines below can come from it (real env vars still win).
if os.environ.get("DJANGO_DOTENV", "true").lower() not in ("false", "0", "no"):
    environ.Env.read_env(BASE_DIR / ".env")

os.environ.setdefault("DJANGO_SECRET_KEY", "test-suite-only-not-a-real-secret")
os.environ.setdefault("DJANGO_HTTPS", "false")  # the test client speaks plain HTTP
os.environ.setdefault("DJANGO_ALLOWED_HOSTS", "testserver,localhost")

# The test runner CREATES AND DELETES a database on whatever server it's pointed at, so tests
# must never follow DATABASE_URL (from .env or the shell): that's the real Supabase project.
# Tests use DJANGO_TEST_DATABASE_URL (local Postgres on this Mac, or CI's throwaway container),
# or SQLite if that isn't set. Assigned, not setdefault, so it always overrides the real one;
# tests/test_database_isolation.py proves it.
os.environ["DATABASE_URL"] = os.environ.get(
    "DJANGO_TEST_DATABASE_URL", f"sqlite:///{BASE_DIR / 'db.sqlite3'}"
)
# Local and CI test servers have no TLS. Only the test database's SSL mode is relaxed, through
# its own variable, so the real database's "require" can't be weakened by a test setting.
os.environ["DJANGO_DATABASE_SSLMODE"] = os.environ.get("DJANGO_TEST_DATABASE_SSLMODE", "require")

from config.settings import *  # noqa: E402,F403

# Tests never send real email, even though a developer's .env may hold a real sending key:
# every mailer is the in-memory outbox (no OPTIONS, so no key). Django's test runner does the
# same; this makes it true for anything that reads settings outside the runner as well.
# tests/test_email.py proves it.
LOCMEM_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
MAILERS = {alias: {"BACKEND": LOCMEM_BACKEND} for alias in MAILERS}  # noqa: F405
