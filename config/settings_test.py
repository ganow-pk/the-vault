"""Settings for the test suite: the real settings with test-only environment defaults.

Only values the suite needs are defaulted here; everything else is the production code path.
Production-mode behaviour is tested separately in tests/test_deploy_checks.py.
"""

import os
from pathlib import Path

os.environ.setdefault("DJANGO_SECRET_KEY", "test-suite-only-not-a-real-secret")
os.environ.setdefault("DJANGO_HTTPS", "false")  # the test client speaks plain HTTP
os.environ.setdefault("DJANGO_ALLOWED_HOSTS", "testserver,localhost")

# The test runner CREATES AND DELETES a database on whatever server it's pointed at, so tests
# must never follow DATABASE_URL (from .env or the shell): that's the real Supabase project.
# Tests use DJANGO_TEST_DATABASE_URL (CI: a throwaway Postgres container) or local SQLite.
# Assigned, not setdefault, so it always overrides; tests/test_database_isolation.py checks it.
os.environ["DATABASE_URL"] = os.environ.get(
    "DJANGO_TEST_DATABASE_URL",
    f"sqlite:///{Path(__file__).resolve().parent.parent / 'db.sqlite3'}",
)

from config.settings import *  # noqa: E402,F403
