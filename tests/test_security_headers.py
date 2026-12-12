"""Response headers and information disclosure (docs/THREAT_MODEL.md T-03, T-05)."""

import json

import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


@pytest.fixture
def landing(client):
    return client.get(reverse("landing"))


def test_content_security_policy_is_strict(landing):
    csp = landing.headers["Content-Security-Policy"]
    for directive in (
        "default-src 'self'",
        "object-src 'none'",
        "base-uri 'none'",
        "frame-ancestors 'none'",
        "form-action 'self'",
    ):
        assert directive in csp
    assert "unsafe-inline" not in csp
    assert "unsafe-eval" not in csp


def test_page_cannot_be_framed(landing):
    assert landing.headers["X-Frame-Options"] == "DENY"


def test_basic_hardening_headers(landing):
    assert landing.headers["X-Content-Type-Options"] == "nosniff"
    assert landing.headers["Referrer-Policy"] == "same-origin"
    assert landing.headers["Cross-Origin-Opener-Policy"] == "same-origin"


def test_pages_ask_search_engines_not_to_index(landing):
    assert b'<meta name="robots" content="noindex, nofollow">' in landing.content


def test_healthz_reveals_nothing_but_status(client):
    response = client.get(reverse("healthz"))
    assert response.status_code == 200
    assert json.loads(response.content) == {"status": "ok"}
    assert "no-cache" in response.headers["Cache-Control"]


def test_version_is_hidden_from_anonymous_visitors(landing):
    assert b'data-test="app-version"' not in landing.content


def test_version_is_shown_to_signed_in_users(client, user, password):
    from config import __version__

    client.login(username=user.username, password=password)
    page = client.get(reverse("dashboard"))
    assert f'data-test="app-version">v{__version__}<'.encode() in page.content


def test_healthz_only_answers_get(client):
    assert client.post(reverse("healthz")).status_code == 405
