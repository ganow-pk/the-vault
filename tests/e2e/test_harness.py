"""Harness self-checks: prove the plumbing works before any product test relies on it.

These are not the smoke tests for #5 (those live in their own file); they only show that
Chromium can reach the live server, static files are served, and test data is visible.
"""

from playwright.sync_api import expect

from tests.e2e.conftest import E2E_PASSWORD


def test_browser_reaches_the_live_server(page):
    response = page.goto("/healthz")
    assert response.ok
    assert response.json() == {"status": "ok"}


def test_live_server_serves_static_files(page):
    assert page.goto("/static/css/site.css").ok


def test_get_by_test_id_reads_the_data_test_attribute(page):
    page.goto("/accounts/login/")
    expect(page.get_by_test_id("login-submit")).to_be_visible()


def test_users_created_in_a_test_are_visible_to_the_live_server(page, e2e_user):
    """A login over HTTP (no clicking) must succeed, which only happens if the live
    server's thread can read the user this test just created."""
    page.goto("/accounts/login/")  # sets the CSRF cookie in the browser context
    token = page.locator("input[name=csrfmiddlewaretoken]").get_attribute("value")
    response = page.request.post(
        "/accounts/login/",
        form={
            "username": e2e_user.username,
            "password": E2E_PASSWORD,
            "csrfmiddlewaretoken": token,
        },
        max_redirects=0,
    )
    assert response.status == 302
    assert response.headers["location"] == "/dashboard/"


def test_e2e_vault_fixture_is_visible_to_the_live_server(page, e2e_user, e2e_vault):
    """The made-up vault exists for the server: logged in, the test user gets its page."""
    page.goto("/accounts/login/")
    page.get_by_label("Username").fill(e2e_user.username)
    page.get_by_label("Password").fill(E2E_PASSWORD)
    page.get_by_test_id("login-submit").click()
    response = page.goto(f"/vaults/{e2e_vault['vault'].slug}/")
    assert response.status == 200


def test_e2e_owner_can_open_the_owner_page(page, e2e_owner):
    page.goto("/accounts/login/")
    page.get_by_label("Username").fill(e2e_owner.username)
    page.get_by_label("Password").fill(E2E_PASSWORD)
    page.get_by_test_id("login-submit").click()
    assert page.goto("/manage/access/").status == 200
