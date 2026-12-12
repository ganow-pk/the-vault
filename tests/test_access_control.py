"""Deny by default: every page needs a login unless it is on the allowlist below.

The allowlist is the single, reviewed record of what an anonymous visitor can reach.
Adding a public view without adding it here (with a reason) fails this test, so a page
can never become public by accident. Threat model: docs/THREAT_MODEL.md (T-01).
"""

import pytest
from django.urls import URLPattern, URLResolver, get_resolver, reverse

# url name -> why it is safe to expose without a login
PUBLIC_VIEWS = {
    "landing": "front door; static text and a login link, no data",
    "healthz": "host liveness probe; returns only {'status': 'ok'}",
    "login": "must be reachable to log in",
    # Django admin's own login/logout views; every other admin page needs a staff login.
    "admin:login": "admin login form",
    "admin:logout": "admin logout (POST only)",
    "admin:index": "redirects anonymous users to admin:login (checked below)",
    "admin:password_change": "redirects anonymous users to admin:login",
    "admin:password_change_done": "redirects anonymous users to admin:login",
    "admin:jsi18n": "static translation catalogue for admin JS",
    "admin:view_on_site": "redirect helper; target object still checks permissions",
    "admin:app_list": "redirects anonymous users to admin:login",
    "admin:autocomplete": "redirects anonymous users to admin:login",
}


def _walk(patterns, namespace=""):
    for p in patterns:
        if isinstance(p, URLResolver):
            ns = f"{namespace}{p.namespace}:" if p.namespace else namespace
            yield from _walk(p.url_patterns, ns)
        elif isinstance(p, URLPattern):
            yield (f"{namespace}{p.name}" if p.name else None), p.callback


def _public_views():
    found = set()
    for name, callback in _walk(get_resolver().url_patterns):
        view = getattr(callback, "view_class", callback)
        if getattr(callback, "login_required", True) is False or (
            getattr(view, "login_required", True) is False
        ):
            found.add(name or repr(callback))
    return found


def test_only_allowlisted_views_are_public():
    public = _public_views()
    unexpected = public - PUBLIC_VIEWS.keys()
    assert not unexpected, f"Views reachable without login but not allowlisted: {unexpected}"


@pytest.mark.django_db
def test_dashboard_redirects_anonymous_visitor_to_login(client):
    response = client.get(reverse("dashboard"))
    assert response.status_code == 302
    assert response.url == f"{reverse('login')}?next={reverse('dashboard')}"


@pytest.mark.django_db
def test_admin_redirects_anonymous_visitor_to_admin_login(client):
    response = client.get(reverse("admin:index"))
    assert response.status_code == 302
    assert reverse("admin:login") in response.url


@pytest.mark.django_db
def test_admin_refuses_a_signed_in_non_staff_user(client, user, password):
    client.login(username=user.username, password=password)
    response = client.get(reverse("admin:index"))
    assert response.status_code == 302
    assert reverse("admin:login") in response.url


@pytest.mark.django_db
def test_landing_page_is_public_and_shows_login_link(client):
    response = client.get(reverse("landing"))
    assert response.status_code == 200
    assert b'data-test="login-link"' in response.content
