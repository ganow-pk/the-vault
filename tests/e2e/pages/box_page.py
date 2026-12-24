"""Page object for one box's page (/vaults/<vault slug>/<box slug>/), #15."""

import re

from playwright.sync_api import Page


class BoxPage:
    """One box's page: its name, its kind, when it opens, and the link back to its vault."""

    def __init__(self, page: Page):
        self.page = page
        self.name = page.get_by_test_id("box-name")
        self.kind = page.get_by_test_id("box-kind")
        self.coming_in = page.get_by_test_id("coming-in")
        self.back_link = page.get_by_role("link", name=re.compile("^←"))

    def open(self, vault_slug: str, box_slug: str):
        """Go to the box's page."""
        self.page.goto(f"/vaults/{vault_slug}/{box_slug}/")
        return self

    def go_back(self):
        """Click the ← link back to the vault."""
        self.back_link.click()
