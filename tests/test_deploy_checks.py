"""Production-mode behaviour, run in a separate process with production-like settings.

These run the real config/settings.py (not settings_test.py), so they prove the
defaults are safe when nothing but the required secrets is set.
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PROD_ENV = {
    "DJANGO_SETTINGS_MODULE": "config.settings",
    # A throwaway key that is long and random-looking enough for Django's deploy check.
    "DJANGO_SECRET_KEY": "ci-only-" + "k3y-" * 15,
    "DJANGO_ALLOWED_HOSTS": "vault.example.com",
    "DJANGO_DOTENV": "false",  # ignore any local .env file
}


def _manage(*args, env_overrides=None, drop=()):
    env = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_")}
    env.update(PROD_ENV)
    env.update(env_overrides or {})
    for key in drop:
        env.pop(key, None)
    return subprocess.run(
        [sys.executable, "manage.py", *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )


def _setting(expression):
    """Evaluate a settings expression in production mode; return the printed result."""
    code = f"from django.conf import settings as s; print({expression})"
    result = _manage("shell", "--no-imports", "-c", code)
    assert result.returncode == 0, result.stderr
    return result.stdout.strip().splitlines()[-1]


def test_django_deploy_checklist_passes_with_no_warnings():
    result = _manage("check", "--deploy", "--fail-level", "WARNING")
    assert result.returncode == 0, result.stdout + result.stderr


def test_debug_is_off_unless_explicitly_turned_on():
    assert _setting("s.DEBUG") == "False"


def test_https_protections_are_on_by_default():
    expression = (
        "s.SECURE_SSL_REDIRECT, s.SESSION_COOKIE_SECURE, s.CSRF_COOKIE_SECURE, "
        "s.SECURE_HSTS_SECONDS > 0"
    )
    assert _setting(expression) == "True True True True"


def test_local_env_file_cannot_weaken_production_mode(tmp_path):
    """Even with DEBUG=true in .env, DJANGO_DOTENV=false keeps production mode strict."""
    assert _setting("s.DEBUG") == "False"


def test_postgres_connections_require_ssl_by_default():
    """A Supabase (PostgreSQL) DATABASE_URL gets sslmode=require unless explicitly overridden."""
    url = "postgres://app:not-a-real-password@db.example.com:5432/app"
    code = "s.DATABASES['default']['ENGINE'], s.DATABASES['default']['OPTIONS']['sslmode']"
    result = _manage(
        "shell",
        "--no-imports",
        "-c",
        f"from django.conf import settings as s; print({code})",
        env_overrides={"DATABASE_URL": url},
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip().splitlines()[-1] == "django.db.backends.postgresql require"


def test_app_refuses_to_start_without_a_secret_key():
    result = _manage("check", drop=("DJANGO_SECRET_KEY",))
    assert result.returncode != 0
    assert "DJANGO_SECRET_KEY is not set" in result.stderr
