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
    Returns the user; the password is E2E_PASSWORD. Codes for sensitive boxes (#53) go to
    a made-up address; read them with `emailed_code`.
    """
    return django_user_model.objects.create_user(
        username="e2e-owner", password=E2E_PASSWORD, email="e2e-owner@example.test"
    )


@pytest.fixture
def e2e_vault(e2e_user):
    """A made-up vault for browser tests (#13): e2e_user may see the vault, and two of its
    three boxes are ticked for them.

    Returns a dict with the vault and the three boxes, so tests can build URLs and
    expected names from it:
      e2e_vault["vault"]          Vault "Test vault" (slug "test-vault")
      e2e_vault["ticked"]         [Box "Test recipes", Box "Test tickets" (sensitive)]
      e2e_vault["hidden"]         Box "Test garden": in the vault but NOT ticked
    """
    from vaults.models import Box, BoxAccess, Vault, VaultAccess, VaultBox

    vault = Vault.objects.create(name="Test vault", slug="test-vault")
    VaultAccess.objects.create(user=e2e_user, vault=vault)
    recipes = Box.objects.create(name="Test recipes", slug="test-recipes", kind="cooking")
    tickets = Box.objects.create(
        name="Test tickets", slug="test-tickets", kind="tickets", sensitive=True
    )
    garden = Box.objects.create(name="Test garden", slug="test-garden", kind="collection")
    for position, box in enumerate([recipes, tickets, garden]):
        entry = VaultBox.objects.create(vault=vault, box=box, position=position)
        if box is not garden:
            BoxAccess.objects.create(user=e2e_user, entry=entry)
    return {"vault": vault, "ticked": [recipes, tickets], "hidden": garden}


@pytest.fixture
def emailed_code():
    """Sensitive boxes (#53): call it to get the 6-digit code from the newest email the site
    sent, e.g. `code = emailed_code()`. Tests never send real email: the live server runs in
    this process and puts every email in Django's test outbox, which this reads.
    Fails clearly if nothing was sent.
    """
    import re

    from django.core import mail

    def read() -> str:
        assert mail.outbox, "The site sent no email (did you press 'Send me a code'?)"
        found = re.search(r"Your code is (\d{6})", mail.outbox[-1].body)
        assert found, "The newest email has no code in it"
        return found.group(1)

    return read


@pytest.fixture
def e2e_owner(transactional_db, django_user_model):
    """An owner (superuser) the browser can log in as, for owner-only pages like
    "Who sees what" (#15). Username "e2e-boss"; the password is E2E_PASSWORD."""
    return django_user_model.objects.create_superuser(username="e2e-boss", password=E2E_PASSWORD)


@pytest.fixture
def e2e_teen(transactional_db, django_user_model):
    """A made-up person with NO ticks yet, for the "Who sees what" tests (#15).
    Username "e2e-teen"; the password is E2E_PASSWORD."""
    return django_user_model.objects.create_user(username="e2e-teen", password=E2E_PASSWORD)
