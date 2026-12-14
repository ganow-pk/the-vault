from playwright.sync_api import Page, expect

from tests.e2e.conftest import E2E_PASSWORD
from tests.e2e.pages.login_page import LoginPage

BLACK = "rgb(0, 0, 0)"
WHITE = "rgb(255, 255, 255)"


def test_login_page_is_dark_and_125_percent(page: Page):
    LoginPage(page).open()
    expect(page.locator("body")).to_have_css("background-color", BLACK)
    expect(page.locator("body")).to_have_css("color", WHITE)
    expect(page.locator("html")).to_have_css("font-size", "20px")


def test_dashboard_is_dark(page: Page, e2e_user, base_url):
    LoginPage(page).open().login(e2e_user.username, E2E_PASSWORD)
    expect(page).to_have_url(base_url + "/dashboard/")
    expect(page.locator("body")).to_have_css("background-color", BLACK)
    expect(page.locator("body")).to_have_css("color", WHITE)
    expect(page.locator("body")).to_have_css("font-size", "20px")
