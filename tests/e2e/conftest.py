"""Harness for browser (end-to-end) tests: real Chromium against a real Django server.

pytest-django's `live_server` starts the app on a random local port; Playwright drives
Chromium against it. Run with `scripts/e2e.sh` (add `--headed --slowmo 500` to watch).
Every test in this folder is marked `e2e` automatically, and the fast suite skips them.
"""

import os

import pytest

E2E_PASSWORD = "e2e-only-fake-passphrase-7"  # fake: traces of failed runs are public artifacts


@pytest.hookimpl(tryfirst=True)  # before pytest applies -m, so "-m 'not e2e'" sees the mark
def pytest_collection_modifyitems(config, items):
    for item in items:
        if "/tests/e2e/" in str(item.path):
            item.add_marker(pytest.mark.e2e)


@pytest.fixture(scope="session")
def base_url(live_server):
    """Point Playwright at the live server, so tests can write page.goto("/")."""
    return live_server.url


@pytest.fixture(scope="session", autouse=True)
def _data_test_is_the_test_id(playwright):
    """Templates mark elements with data-test="..."; make page.get_by_test_id() use it."""
    playwright.selectors.set_test_id_attribute("data-test")


@pytest.fixture(scope="session", autouse=True)
def _allow_django_db_calls_next_to_playwright():
    """Playwright's sync API keeps an asyncio loop running in the test thread. Django sees
    it and refuses ORM calls from that thread (SynchronousOnlyOperation), although the test
    code itself is synchronous. Allow it while e2e tests run; the app never sets this.

    Session-scoped and autouse so it is in place before Django's session-level database
    setup and the live server start. Restored afterwards.
    """
    previous = os.environ.get("DJANGO_ALLOW_ASYNC_UNSAFE")
    os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"
    yield
    if previous is None:
        del os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"]
    else:
        os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = previous


@pytest.fixture
def e2e_user(transactional_db, django_user_model):
    """A real account the browser can log in with.

    transactional_db (not db) so the row is committed and the live server's own
    thread can see it. pytest-django also switches to transactional mode by itself
    whenever live_server is in use; naming it here keeps the intent visible.
    Returns the user; the password is E2E_PASSWORD.
    """
    return django_user_model.objects.create_user(username="e2e-owner", password=E2E_PASSWORD)
