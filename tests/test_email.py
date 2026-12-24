"""Email (ADR 0008, #54): tests never send for real, mail comes from no-reply, and the
send_test_email command sends one real email only on purpose, without leaking the key.

Production-mode email settings are tested in tests/test_deploy_checks.py.
"""

import smtplib
from io import StringIO
from unittest import mock

import pytest
from django.conf import settings
from django.core.mail import send_mail
from django.core.management import CommandError, call_command
from django.test import override_settings

from core.email_checks import SMTP_BACKEND, check_smtp_has_a_password

LOCMEM = "django.core.mail.backends.locmem.EmailBackend"
FAKE_KEY = "re_fake_key_only_for_tests"
SEND = "django.core.mail.backends.smtp.EmailBackend.send_messages"


def _smtp(password):
    return {
        "BACKEND": SMTP_BACKEND,
        "OPTIONS": {
            "host": "smtp.example.invalid",
            "port": 465,
            "use_ssl": True,
            "username": "resend",
            "password": password,
        },
    }


def _mailers(password):
    """The site's mail stays in the outbox; the "resend" mailer is real SMTP (send patched)."""
    return {"default": {"BACKEND": LOCMEM}, "resend": _smtp(password)}


def test_tests_never_send_real_email_even_with_a_key_in_env():
    assert set(settings.MAILERS) == {"default", "resend"}
    for config in settings.MAILERS.values():
        assert config == {"BACKEND": LOCMEM}  # no SMTP, and no OPTIONS, so no key


def test_site_email_goes_to_the_outbox_from_no_reply(mailoutbox):
    send_mail("Hello", "Body", None, ["pat@example.com"])
    assert len(mailoutbox) == 1
    assert mailoutbox[0].from_email == "The Vault <no-reply@mail.pkganow.com>"
    assert mailoutbox[0].to == ["pat@example.com"]


# --- send_test_email ---------------------------------------------------------


def _run(*args):
    out = StringIO()
    call_command("send_test_email", *args, stdout=out)
    return out.getvalue()


@override_settings(MAILERS=_mailers(FAKE_KEY))
def test_send_test_email_refuses_something_that_is_not_an_address():
    with mock.patch(SEND) as send, pytest.raises(CommandError, match="doesn't look like"):
        _run("not-an-address")
    send.assert_not_called()


@override_settings(MAILERS=_mailers(""))
def test_send_test_email_refuses_without_a_key_and_sends_nothing(mailoutbox):
    with mock.patch(SEND) as send, pytest.raises(CommandError, match="not set"):
        _run("pat@example.com")
    send.assert_not_called()
    assert mailoutbox == []


@override_settings(MAILERS=_mailers(FAKE_KEY))
def test_send_test_email_sends_one_real_email_over_smtp(mailoutbox):
    with mock.patch(SEND, return_value=1) as send:
        output = _run("pat@example.com")
    send.assert_called_once()
    (messages,) = send.call_args.args
    assert len(messages) == 1
    assert messages[0].to == ["pat@example.com"]
    assert messages[0].from_email == "The Vault <no-reply@mail.pkganow.com>"
    assert messages[0].subject == "The Vault: test email"
    assert mailoutbox == []  # it went to SMTP, not the site's usual mailer
    assert "Sent a test email" in output
    assert FAKE_KEY not in output


@override_settings(MAILERS=_mailers(FAKE_KEY))
def test_a_failed_send_names_the_error_but_never_the_key_or_the_reply():
    reply = f"bad key {FAKE_KEY}".encode()
    error = smtplib.SMTPAuthenticationError(535, reply)
    with mock.patch(SEND, side_effect=error), pytest.raises(CommandError) as raised:
        _run("pat@example.com")
    message = str(raised.value)
    assert "SMTPAuthenticationError 535" in message
    assert FAKE_KEY not in message
    assert "bad key" not in message


# --- the deploy check (vault.E002) -------------------------------------------


@override_settings(MAILERS=_mailers(""))
def test_deploy_check_flags_real_sending_without_a_key():
    (error,) = check_smtp_has_a_password()
    assert error.id == "vault.E002"
    assert "resend" in error.msg


@override_settings(MAILERS=_mailers(FAKE_KEY))
def test_deploy_check_is_happy_when_real_sending_has_a_key():
    assert check_smtp_has_a_password() == []


def test_deploy_check_ignores_mailers_that_do_not_send():
    assert check_smtp_has_a_password() == []  # the tests' in-memory outbox
