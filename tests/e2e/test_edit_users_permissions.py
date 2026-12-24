"""Browser tests for "Who sees what" (#15): the owner ticks who may see a vault and
open its boxes, a person sees only what was ticked, and non-owners can't reach the page.

The made-up data comes from tests/e2e/conftest.py: e2e_owner ("e2e-boss"), e2e_teen
("e2e-teen", no ticks), and e2e_vault ("Test vault" with Test recipes, Test tickets and
Test garden). Everyone's password is E2E_PASSWORD.

Run just these:  scripts/e2e.sh tests/e2e/test_edit_users_permissions.py -v
"""

from playwright.sync_api import Page, expect

from tests.e2e.conftest import E2E_PASSWORD
from tests.e2e.pages.box_page import BoxPage
from tests.e2e.pages.dashboard_page import DashboardPage
from tests.e2e.pages.edit_users_permissions_page import EditUsersPermissionsPage
from tests.e2e.pages.login_page import LoginPage
from tests.e2e.pages.vault_page import VaultPage


def test_owner_ticks_a_vault_and_a_box_for_a_teen(page: Page, e2e_owner, e2e_teen, e2e_vault):
    teen = e2e_teen.username  # "e2e-teen"
    vault_name = e2e_vault["vault"].name  # "Test vault"

    # Precondition: logged in as the owner; e2e-teen has no ticks
    LoginPage(page).open().login(e2e_owner.username, E2E_PASSWORD)

    # Step 1: open Who sees what
    # Expected: USERS and VAULTS headings are visible
    grid = EditUsersPermissionsPage(page).open()
    expect(grid.users_heading).to_be_visible()
    expect(grid.vaults_heading).to_be_visible()

    # Step 2: tick e2e-teen / Test vault
    # Expected: that checkbox is checked
    grid.vault_tick(teen, vault_name).check()
    expect(grid.vault_tick(teen, vault_name)).to_be_checked()

    # Step 3: click the name e2e-teen
    # Expected: message says "Vaults: 1 opened", and one box section "e2e-teen : Test vault"
    grid.open_boxes_for(teen)
    expect(grid.message).to_contain_text("Vaults: 1 opened")
    expect(grid.box_section_names).to_have_text(["e2e-teen : Test vault"])

    # Step 4: tick Test recipes, then Save
    # Expected: message says "Boxes: 1 opened"
    grid.box_tick(teen, "Test recipes", vault_name).check()
    grid.save()
    expect(grid.message).to_contain_text("Boxes: 1 opened")
    expect(grid.box_tick(teen, "Test recipes", vault_name)).to_be_checked()


def test_a_teen_sees_only_what_was_ticked(page: Page, e2e_teen, e2e_vault):
    # Precondition (set straight in the database, so this test doesn't depend on the one
    # above): e2e-teen may see Test vault and open Test recipes only.
    from vaults.models import BoxAccess, VaultAccess, VaultBox

    VaultAccess.objects.create(user=e2e_teen, vault=e2e_vault["vault"])
    recipes = VaultBox.objects.get(vault=e2e_vault["vault"], box__slug="test-recipes")
    BoxAccess.objects.create(user=e2e_teen, entry=recipes)
    LoginPage(page).open().login(e2e_teen.username, E2E_PASSWORD)

    # Step 1: look at the dashboard
    # Expected: exactly 1 vault card, "Test vault"
    dashboard = DashboardPage(page)
    expect(dashboard.vault_cards).to_have_count(1)
    expect(dashboard.vault_cards).to_contain_text(["Test vault"])

    # Step 2: open Test vault
    # Expected: exactly 1 box card, "Test recipes"
    # (Test tickets and Test garden are not shown)
    vault = VaultPage(page).open(e2e_vault["vault"].slug)
    expect(vault.box_cards).to_have_count(1)
    expect(vault.box_cards).to_contain_text(["Test recipes"])

    # Step 3: open Test recipes
    # Expected: name "Test recipes", kind "Cooking", coming-in "This box opens in v0.8."
    box = BoxPage(page).open("test-vault", "test-recipes")
    expect(box.name).to_have_text("Test recipes")
    expect(box.kind).to_contain_text("Cooking")
    expect(box.coming_in).to_contain_text("This box opens in v0.8.")

    # Step 4: click the ← link
    # Expected: back on Test vault
    box.go_back()
    expect(vault.name).to_have_text("Test vault")


def test_a_teen_gets_not_found_on_who_sees_what(page: Page, e2e_teen):
    # Precondition: logged in as e2e-teen (not an owner)
    LoginPage(page).open().login(e2e_teen.username, E2E_PASSWORD)

    # Step 1: type the address /manage/access/
    # Expected: Not Found (status 404)
    response = page.goto("/manage/access/")
    assert response.status == 404

    # Step 2: look at the header
    # Expected: no "Who sees what" link
    expect(page.get_by_test_id("who-sees-what-link")).to_have_count(0)
