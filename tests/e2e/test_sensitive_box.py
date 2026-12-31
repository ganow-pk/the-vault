"""Browser tests for sensitive boxes (#53):
1. a normal box opens with no code;
2. a sensitive box asks for an emailed code,
3. locks after 3 wrong codes,
4. and closes again at logout.

The made-up data comes from tests/e2e/conftest.py: e2e_user ("e2e-owner", has an email
address) may open two boxes in e2e_vault ("Test vault"): Test recipes (normal) and
Test tickets (sensitive). The password is E2E_PASSWORD.
`emailed_code()` gives you the 6-digit code from the newest email the site sent.

Run just these:  scripts/e2e.sh tests/e2e/test_sensitive_box.py -v
"""

from playwright.sync_api import Page, expect

from tests.e2e.conftest import E2E_PASSWORD
from tests.e2e.pages.box_page import BoxPage
from tests.e2e.pages.dashboard_page import DashboardPage
from tests.e2e.pages.landing_page import LandingPage
from tests.e2e.pages.login_page import LoginPage
from tests.e2e.pages.vault_page import VaultPage


# (Test 1)
def test_a_normal_box_opens_with_no_code(page: Page, e2e_user, e2e_vault):
    owner = e2e_user.username  # "e2e-owner"

    # Precondition: logged in as e2e-owner
    LoginPage(page).open().login(owner, E2E_PASSWORD)

    # Step 1: Click on Test vault
    # Expected: Test vault opens and 2 boxes display.
    page.get_by_role("link", name="Test vault").click()
    vault = VaultPage(page)
    expect(vault.box_cards).to_have_count(2)

    # Step 2: Click on Test recipes box
    # Expected: "Test recipes" and "This box opens in v0.8" display,
    # and there is no Send me a code button
    page.get_by_role("link", name="Test recipes").click()
    box = BoxPage(page)
    expect(box.name).to_have_text("Test recipes")
    expect(box.coming_in).to_have_text("This box opens in v0.8.")
    expect(box.send_code_button).to_have_count(0)


# (Test 2)
def test_the_right_code_opens_a_sensitive_box(page: Page, e2e_user, e2e_vault, emailed_code):
    # Precondition: logged in as e2e-owner and in the Test vault
    LoginPage(page).open().login(e2e_user.username, E2E_PASSWORD)
    VaultPage(page).open("test-vault")

    # Step 1: Click on the Test tickets box
    # Expected: The send me a code button is displayed and is clickable.
    page.get_by_role("link", name="Test tickets").click()
    box = BoxPage(page)
    expect(box.send_code_button).to_be_visible()
    expect(box.send_code_button).to_be_enabled()

    # Step 2: Click on the Send me a code button
    # Expected: The security page displays the Code from your email box.
    box.send_code()
    expect(box.code_input).to_be_visible()

    # Step 3: Enter the code and click Open the box
    # Expected: "Box opened." appears at the top of the opened Test tickets box.
    box.enter_code(code=emailed_code())
    expect(box.message).to_have_text("Box opened.")


# (Test 3)
def test_three_wrong_codes_lock_a_sensitive_box(page: Page, e2e_user, e2e_vault, emailed_code):
    # Precondition: logged in as e2e-owner on the "We sent a code to your email" page
    LoginPage(page).open().login(e2e_user.username, E2E_PASSWORD)

    box = BoxPage(page).open(vault_slug="test-vault", box_slug="test-tickets")

    box.send_code()
    expect(box.message).to_contain_text("We sent a code to your email")

    # Step 1: Enter the number 000001 in the Code from your email box, click Open the box button.
    # Expected: The text
    # "That code isn't right. 2 tries left before this box locks for 30 minutes."
    # appears at the top of the page.
    box.enter_code("000001")
    expect(box.message).to_have_text(
        "That code isn't right. 2 tries left before this box locks for 30 minutes."
    )

    # Step 2: Enter the number 000002 in the Code from your email box, click Open the box button.
    # Expected: The text "That code isn't right. 1 try left before this box locks for 30 minutes."
    # appears at the top of the page.
    box.enter_code("000002")
    expect(box.message).to_have_text(
        "That code isn't right. 1 try left before this box locks for 30 minutes."
    )

    # Step 3: Enter the number 000003 in the Code from your email box, click Open the box button.
    # Expected: The text "This box is locked after 3 wrong codes. Try again after <time>."
    # appears at the top of the page and the "Send me a code" button is gone.
    box.enter_code("000003")
    expect(box.lock_message).to_contain_text(
        "This box is locked after 3 wrong codes. Try again after"
    )
    expect(box.send_code_button).to_have_count(0)


# (Test 4)
def test_logging_out_locks_a_sensitive_box_again(page: Page, e2e_user, e2e_vault, emailed_code):
    owner = e2e_user.username  # "e2e-owner"

    # Precondition: logged in as e2e-owner, on the locked Test tickets box
    LoginPage(page).open().login(owner, E2E_PASSWORD)
    box = BoxPage(page).open("test-vault", "test-tickets")

    # Step 1: Send a code, enter it, click Open the box.
    # Expected: Box opened.
    expect(box.send_code_button).to_be_visible()
    expect(box.send_code_button).to_be_enabled()
    box.send_code()
    box.enter_code(code=emailed_code())
    expect(box.message).to_have_text("Box opened.")

    # Step 2: Log out.
    # Expected: The log in Link shows
    # The Log out button is in the header of every page, so the dashboard's finder works here.
    DashboardPage(page).log_out()
    # Logging out lands on the front page.
    landing = LandingPage(page)
    expect(landing.login_link).to_be_visible()

    # Step 3: Log back in.
    # Expected: The "Welcome, e2e-owner" page displays.
    LoginPage(page).open().login(owner, E2E_PASSWORD)
    expect(DashboardPage(page).username).to_have_text(owner)

    # Step 4: Go to Test vault, Test tickets box.
    # Expected: Send me a code is visible and clickable,
    # and "This box opens in v0.4" does not show.
    box = BoxPage(page).open("test-vault", "test-tickets")
    expect(box.send_code_button).to_be_visible()
    expect(box.send_code_button).to_be_enabled()
    expect(box.coming_in).to_have_count(0)
