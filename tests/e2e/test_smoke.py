from playwright.sync_api import Page, expect

from tests.e2e.conftest import E2E_PASSWORD
from tests.e2e.pages.dashboard_page import DashboardPage
from tests.e2e.pages.landing_page import LandingPage
from tests.e2e.pages.login_page import LoginPage


def test_landing_page_shows_the_login_link(page: Page):
    landing = LandingPage(page).open()
    expect(landing.login_link).to_be_visible()


def test_wrong_password_shows_an_error(page: Page, e2e_user):
    login = LoginPage(page).open()
    login.login(e2e_user.username, "definitely-not-the-password")
    expect(login.error).to_be_visible()


def test_login_lands_on_the_dashboard_with_my_vault(page: Page, e2e_user, e2e_vault, base_url):
    LoginPage(page).open().login(e2e_user.username, E2E_PASSWORD)
    dashboard = DashboardPage(page)
    expect(page).to_have_url(base_url + "/dashboard/")
    expect(dashboard.username).to_have_text(e2e_user.username)
    expect(dashboard.vault_cards).to_have_count(1)
    expect(dashboard.vault_cards).to_contain_text(e2e_vault["vault"].name)


def test_logout_returns_to_the_landing_page(page: Page, e2e_user, base_url):
    LoginPage(page).open().login(e2e_user.username, E2E_PASSWORD)
    DashboardPage(page).log_out()
    expect(page).to_have_url(base_url + "/")
    expect(LandingPage(page).login_link).to_be_visible()
