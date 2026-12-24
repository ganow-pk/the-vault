"""Deploy-time check for sending email (ADR 0008, #54)."""

from django.conf import settings
from django.core import checks

SMTP_BACKEND = "django.core.mail.backends.smtp.EmailBackend"


def smtp_mailers_without_a_password(mailers) -> list[str]:
    """Names of MAILERS that send for real (SMTP) but have no password."""
    return [
        alias
        for alias, config in mailers.items()
        if config.get("BACKEND", SMTP_BACKEND) == SMTP_BACKEND
        and not config.get("OPTIONS", {}).get("password")
    ]


@checks.register(deploy=True)
def check_smtp_has_a_password(app_configs=None, **kwargs):
    """`manage.py check --deploy` fails if real sending is set up without a password.

    Without it, sensitive-box codes and invites could never be sent. The message names
    the mailers only; it never shows a value.
    """
    missing = smtp_mailers_without_a_password(getattr(settings, "MAILERS", {}))
    if missing:
        return [
            checks.Error(
                f"Email mailers {', '.join(missing)} send for real (SMTP), "
                "but EMAIL_HOST_PASSWORD is not set.",
                hint="Set it in the host's secret store (a sending-only Resend API key).",
                id="vault.E002",
            )
        ]
    return []
