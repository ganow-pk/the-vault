from playwright.sync_api import Page, expect

from tests.e2e.conftest import E2E_PASSWORD
from tests.e2e.pages.login_page import LoginPage
from tests.e2e.pages.vault_page import VaultPage


def test_my_vault_shows_only_my_ticked_boxes(page: Page, e2e_user, e2e_vault):
    ## Precondition: logged in; Test recipes + Test tickets ticked, Test garden NOT ticked
    LoginPage(page).open().login(e2e_user.username, E2E_PASSWORD)

    # Step 1: open Test vault                   Expected:  heading says "Test vault"
    vault = VaultPage(page).open(e2e_vault["vault"].slug)
    expect(vault.name).to_have_text(e2e_vault["vault"].name)

    # Step 2: look at the boxes          Expected: exactly 2 cards: Test recipes, Test tickets
    expect(vault.box_cards).to_have_count(2)
    expect(vault.box_cards).to_contain_text(["Test recipes"])
    expect(vault.box_cards).to_contain_text(["Test tickets"])

    # Step 3: look for Test garden              Expected: not shown anywhere on the page
    expect(page.get_by_text(e2e_vault["hidden"].name)).to_have_count(0)


def test_a_hidden_box_looks_like_a_missing_page(page: Page, e2e_user, e2e_vault):
    LoginPage(page).open().login(e2e_user.username, E2E_PASSWORD)
    vault = VaultPage(page)
    vault_slug = e2e_vault["vault"].slug

    # Step 4: type the Test garden box address  Expected: Not Found (404)
    hidden = vault.open_box(vault_slug, e2e_vault["hidden"].slug)
    assert hidden.status == 404

    # Step 5: type a made-up box address        Expected: Not found (404) , same as step 4
    missing = vault.open_box(vault_slug, "no-such-box")
    assert missing.status == 404
