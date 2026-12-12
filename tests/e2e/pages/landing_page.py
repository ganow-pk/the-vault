from playwright.sync_api import Page


class LandingPage:
    """The public front page (/)."""

    def __init__(self, page: Page):
        self.page = page
        self.login_link = page.get_by_test_id("login-link")

    def open(self):
        self.page.goto("/")
        return self

    def click_login(self):
        self.login_link.click()
