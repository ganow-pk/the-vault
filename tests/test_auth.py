"""Login and logout behaviour (ROADMAP v0.1)."""

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.urls import reverse

pytestmark = pytest.mark.django_db


def _login(client, username, password, next_url=None):
    data = {"username": username, "password": password}
    if next_url:
        data["next"] = next_url
    return client.post(reverse("login"), data)


def test_valid_login_lands_on_dashboard(client, user, password):
    response = _login(client, user.username, password)
    assert response.status_code == 302
    assert response.url == reverse("dashboard")
    page = client.get(reverse("dashboard"))
    assert b'data-test="username">pk<' in page.content


def test_wrong_password_and_unknown_user_get_the_same_message(client, user):
    """The error must not reveal whether the account exists (no user enumeration)."""
    wrong_password = _login(client, user.username, "not-the-password-at-all")
    unknown_user = _login(client, "nobody-here", "not-the-password-at-all")
    assert wrong_password.status_code == unknown_user.status_code == 200
    assert wrong_password.context["form"].non_field_errors() == (
        unknown_user.context["form"].non_field_errors()
    )
    assert "_auth_user_id" not in client.session


def test_login_ignores_a_next_url_on_another_site(client, user, password):
    """Open-redirect check: ?next= may only point back into this site."""
    response = _login(client, user.username, password, next_url="https://evil.example/")
    assert response.status_code == 302
    assert response.url == reverse("dashboard")


def test_signed_in_user_visiting_login_is_sent_to_dashboard(client, user, password):
    client.login(username=user.username, password=password)
    response = client.get(reverse("login"))
    assert response.status_code == 302
    assert response.url == reverse("dashboard")


def test_logout_needs_post(client, user, password):
    client.login(username=user.username, password=password)
    assert client.get(reverse("logout")).status_code == 405
    response = client.post(reverse("logout"))
    assert response.status_code == 302
    assert response.url == reverse("landing")
    assert "_auth_user_id" not in client.session


def test_logout_without_csrf_token_is_rejected(user, password):
    from django.test import Client

    strict = Client(enforce_csrf_checks=True)
    strict.login(username=user.username, password=password)
    assert strict.post(reverse("logout")).status_code == 403


def test_passwords_are_stored_with_argon2(user):
    assert user.password.startswith("argon2$")


@pytest.mark.parametrize(
    "candidate",
    ["short-pw-1", "password1234", "123456789012"],
    ids=["under-12-chars", "common-password", "all-numeric"],
)
def test_weak_passwords_are_rejected(candidate):
    with pytest.raises(ValidationError):
        validate_password(candidate, user=get_user_model()(username="someone"))


def test_session_ends_when_browser_closes(settings):
    assert settings.SESSION_EXPIRE_AT_BROWSER_CLOSE is True
    assert settings.SESSION_COOKIE_AGE <= 60 * 60 * 8
