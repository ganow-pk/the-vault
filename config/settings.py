"""Settings for The Vault.

Everything that differs between environments comes from environment variables
(or a local, git-ignored .env file). Every default is the SAFE choice: a missing
variable leaves the app locked down (DEBUG off, HTTPS-only cookies), never open.
"""

from pathlib import Path

import environ
from django.core.exceptions import ImproperlyConfigured
from django.utils.csp import CSP

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env()
# A local .env file is read for convenience; real environment variables always win.
# DJANGO_DOTENV=false switches it off (the production-mode tests do, so a developer's
# .env can never change their result).
if env.bool("DJANGO_DOTENV", default=True):
    environ.Env.read_env(BASE_DIR / ".env")

# --- Core -------------------------------------------------------------------
DEBUG = env.bool("DJANGO_DEBUG", default=False)

SECRET_KEY = env.str("DJANGO_SECRET_KEY", default="")
if not SECRET_KEY:
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY is not set. Copy .env.example to .env for local work; "
        "in deployed environments set it as a secret, never in code."
    )

ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=[])

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "core",
    "vaults",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    # Deny by default: every view needs a logged-in user unless it is explicitly
    # marked @login_not_required (see tests/test_access_control.py).
    "django.contrib.auth.middleware.LoginRequiredMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.template.context_processors.csp",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.app_version",
            ],
        },
    },
]

# --- Database ---------------------------------------------------------------
# PostgreSQL on Supabase via DATABASE_URL (ADR 0004); SQLite when it isn't set.
# The URL holds the database password, so it only ever lives in .env or a secret store.
DATABASES = {"default": env.db("DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}")}
if DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql":
    # Encrypted connections only. "require" is the safe default; the only override is
    # CI's throwaway local Postgres container, which has no TLS (DJANGO_DATABASE_SSLMODE).
    DATABASES["default"].setdefault("OPTIONS", {})["sslmode"] = env.str(
        "DJANGO_DATABASE_SSLMODE", default="require"
    )
    DATABASES["default"]["CONN_MAX_AGE"] = 60  # reuse connections briefly
    DATABASES["default"]["CONN_HEALTH_CHECKS"] = True  # drop stale ones before use
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Authentication ---------------------------------------------------------
AUTH_USER_MODEL = "accounts.User"  # custom user model from day one (Django's advice)
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "dashboard"
LOGOUT_REDIRECT_URL = "landing"

# Argon2id first: the current OWASP recommendation. Older hashes are upgraded on login.
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
    "django.contrib.auth.hashers.ScryptPasswordHasher",
]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 12},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# --- Sessions and cookies ---------------------------------------------------
SESSION_COOKIE_AGE = env.int("DJANGO_SESSION_SECONDS", default=60 * 60 * 8)  # 8 hours
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_HTTPONLY = True

# --- HTTPS and security headers --------------------------------------------
# DJANGO_HTTPS defaults to ON. Only local development and the test suite turn it off.
HTTPS = env.bool("DJANGO_HTTPS", default=True)
SECURE_SSL_REDIRECT = HTTPS
SESSION_COOKIE_SECURE = HTTPS
CSRF_COOKIE_SECURE = HTTPS
# Start HSTS small; raise to one year after launch is stable (ROADMAP v1.0).
SECURE_HSTS_SECONDS = env.int("DJANGO_HSTS_SECONDS", default=3600) if HTTPS else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = HTTPS
SECURE_HSTS_PRELOAD = False  # preload is a long-term commitment; decided at launch
if env.bool("DJANGO_BEHIND_TLS_PROXY", default=False):
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
CSRF_TRUSTED_ORIGINS = env.list("DJANGO_CSRF_TRUSTED_ORIGINS", default=[])

SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"

# Content Security Policy (built into Django 6.x). No inline scripts or styles:
# scripts need the per-request nonce, styles come from /static only.
SECURE_CSP = {
    "default-src": [CSP.SELF],
    "script-src": [CSP.SELF, CSP.NONCE],
    "style-src": [CSP.SELF],
    "img-src": [CSP.SELF, "data:"],
    "font-src": [CSP.SELF],
    "connect-src": [CSP.SELF],
    "object-src": [CSP.NONE],
    "base-uri": [CSP.NONE],
    "frame-ancestors": [CSP.NONE],
    "form-action": [CSP.SELF],
}

# Preload is decided at launch (see SECURE_HSTS_PRELOAD above and docs/THREAT_MODEL.md).
SILENCED_SYSTEM_CHECKS = ["security.W021"]

# The admin lives at a configurable path (DJANGO_ADMIN_URL). This is not a security
# control by itself (login + MFA are); it only cuts down automated scanning noise.
ADMIN_URL = env.str("DJANGO_ADMIN_URL", default="admin/")

# --- Email (ADR 0008, #54) ---------------------------------------------------
# Sent by Django over SMTP through Resend, as no-reply@mail.pkganow.com (SPF, DKIM and
# DMARC are set on that domain). Uses Django 6.1's MAILERS (the EMAIL_* settings are
# deprecated). DJANGO_EMAIL picks where the site's own mail goes:
#   smtp     real sending: the default when DEBUG is off (production)
#   console  printed in the terminal: the default when DEBUG is on (a developer's Mac)
# The tests switch every mailer to the in-memory outbox (config/settings_test.py).
RESEND_SMTP = {
    "BACKEND": "django.core.mail.backends.smtp.EmailBackend",
    "OPTIONS": {
        "host": env.str("DJANGO_EMAIL_HOST", default="smtp.resend.com"),
        "port": env.int("DJANGO_EMAIL_PORT", default=465),
        "use_ssl": True,  # implicit TLS on 465: encrypted from the first byte
        "username": "resend",
        # A sending-only Resend API key. It only ever lives in .env or the host's secret
        # store; `manage.py check --deploy` fails when it's missing (core/email_checks.py).
        "password": env.str("EMAIL_HOST_PASSWORD", default=""),
        "timeout": 10,  # seconds: a slow mail service must not hang a page
    },
}
SITE_MAILERS = {
    "smtp": RESEND_SMTP,
    "console": {"BACKEND": "django.core.mail.backends.console.EmailBackend"},
}
EMAIL_MODE = env.str("DJANGO_EMAIL", default="console" if DEBUG else "smtp")
if EMAIL_MODE not in SITE_MAILERS:
    raise ImproperlyConfigured(
        f"DJANGO_EMAIL must be one of: {', '.join(SITE_MAILERS)} (got {EMAIL_MODE!r})."
    )
MAILERS = {
    "default": SITE_MAILERS[EMAIL_MODE],  # everything the site sends (codes, invites)
    "resend": RESEND_SMTP,  # always real: only for `manage.py send_test_email`
}
DEFAULT_FROM_EMAIL = env.str(
    "DJANGO_DEFAULT_FROM_EMAIL", default="The Vault <no-reply@mail.pkganow.com>"
)
SERVER_EMAIL = DEFAULT_FROM_EMAIL

# --- Internationalisation and static files ---------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = env.str("DJANGO_TIME_ZONE", default="America/Denver")
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

# --- Logging ----------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": env.str("DJANGO_LOG_LEVEL", default="INFO")},
}
