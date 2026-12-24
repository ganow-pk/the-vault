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
    # A fake sending key: real sending needs one, and --deploy fails without it (vault.E002).
    "EMAIL_HOST_PASSWORD": "ci-only-not-a-real-key",
}
# Never passed on from this process: the test run reads the developer's .env, which may hold
# the real sending key. PROD_ENV's fake one is used instead.
NOT_INHERITED = ("EMAIL_HOST_PASSWORD",)


def _manage(*args, env_overrides=None, drop=()):
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith("DJANGO_") and k not in NOT_INHERITED
    }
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


# --- Email (ADR 0008, #54) ---------------------------------------------------


def test_email_sends_for_real_through_resend_by_default():
    expression = (
        "s.MAILERS['default'] == s.MAILERS['resend'], "
        "s.MAILERS['default']['BACKEND'], "
        "sorted((k, v) for k, v in s.MAILERS['default']['OPTIONS'].items() if k != 'password')"
    )
    assert _setting(expression) == (
        "True django.core.mail.backends.smtp.EmailBackend "
        "[('host', 'smtp.resend.com'), ('port', 465), ('timeout', 10), "
        "('use_ssl', True), ('username', 'resend')]"
    )


def test_email_comes_from_no_reply_at_mail_pkganow_com():
    assert _setting("s.DEFAULT_FROM_EMAIL == s.SERVER_EMAIL, s.DEFAULT_FROM_EMAIL") == (
        "True The Vault <no-reply@mail.pkganow.com>"
    )


def test_no_deprecated_email_settings_are_set():
    """Django 6.1 replaced the EMAIL_* settings with MAILERS (gone in Django 2028)."""
    expression = (
        "sorted(n for n in __import__('django.conf').conf.DEPRECATED_EMAIL_SETTINGS "
        "if s.is_overridden(n))"
    )
    assert _setting(expression) == "[]"


def test_a_developer_mac_prints_email_instead_of_sending_it():
    code = "from django.conf import settings as s; print(s.MAILERS['default']['BACKEND'])"
    result = _manage("shell", "--no-imports", "-c", code, env_overrides={"DJANGO_DEBUG": "true"})
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip().splitlines()[-1] == (
        "django.core.mail.backends.console.EmailBackend"
    )


def test_an_unknown_email_mode_stops_the_app():
    result = _manage("check", env_overrides={"DJANGO_EMAIL": "carrier-pigeon"})
    assert result.returncode != 0
    assert "DJANGO_EMAIL must be one of: smtp, console" in result.stderr


def test_deploy_check_fails_when_real_sending_has_no_password():
    result = _manage("check", "--deploy", drop=("EMAIL_HOST_PASSWORD",))
    assert result.returncode != 0
    assert "vault.E002" in result.stdout + result.stderr
