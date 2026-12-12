from playwright.sync_api import Page


class DashboardPage:
    """The signed-in home page (/dashboard/)."""

    def __init__(self, page: Page):
        self.page = page
        self.username = page.get_by_test_id("username")
        self.vault_cards = page.get_by_test_id("vault-card")
        self.logout_button = page.get_by_role("button", name="Log out")

    def log_out(self):
        self.logout_button.click()
