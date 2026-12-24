"""Send ONE real email through the mail service (Resend), to check delivery (#54).

    python manage.py send_test_email you@example.com

It always sends for real over SMTP, even on a developer's Mac where the site itself only
prints emails in the terminal. It needs EMAIL_HOST_PASSWORD in .env (save it with
`scripts/set_secret.sh EMAIL_HOST_PASSWORD`), and it never prints that password.
"""

import smtplib

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import EmailMessage
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email

from core.email_checks import smtp_mailers_without_a_password

MAILER = "resend"  # settings.MAILERS: always real SMTP, never the console
SUBJECT = "The Vault: test email"
BODY = (
    "This is a test email from The Vault (#54).\n\n"
    "If it arrived, sending works. To check it can't be faked, open the message's\n"
    'headers ("Show original" in Gmail) and look for SPF, DKIM and DMARC: PASS.\n'
)


class Command(BaseCommand):
    help = "Send one real test email over SMTP to the address given."

    def add_arguments(self, parser):
        parser.add_argument("to", help="the address to send the test email to")

    def handle(self, *args, to, **options):
        try:
            validate_email(to)
        except ValidationError:
            raise CommandError(f"{to!r} doesn't look like an email address.") from None
        if smtp_mailers_without_a_password({MAILER: settings.MAILERS[MAILER]}):
            raise CommandError(
                "EMAIL_HOST_PASSWORD is not set, so nothing was sent. "
                "Save it with: scripts/set_secret.sh EMAIL_HOST_PASSWORD"
            )

        message = EmailMessage(SUBJECT, BODY, to=[to])
        try:
            message.send(using=MAILER)
        except (smtplib.SMTPException, OSError) as exc:
            # The error type and SMTP code only: never the server's full reply or settings.
            code = getattr(exc, "smtp_code", "")
            raise CommandError(
                f"Sending failed ({type(exc).__name__} {code}). Check the key and the "
                f"domain in Resend; nothing was sent."
            ) from None
        self.stdout.write(
            self.style.SUCCESS(
                f"Sent a test email from {settings.DEFAULT_FROM_EMAIL} to {to}. "
                "Check the inbox (and the spam folder)."
            )
        )
