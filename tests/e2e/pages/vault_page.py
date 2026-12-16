from playwright.sync_api import Page


class VaultPage:
    """One vault's page (/vaults/<slug>/): the boxes this person may open."""

    def __init__(self, page: Page):
        self.page = page
        self.name = page.get_by_test_id("vault-name")
        self.box_cards = page.get_by_test_id("box-card")

    def open(self, vault_slug: str):
        """Open the vault's page"""
        self.page.goto(f"/vaults/{vault_slug}/")
        return self

    def open_box(self, vault_slug: str, box_slug: str):
        """Go straight to a box's address.  Returns the server's answer (.status 200 or 404)."""
        return self.page.goto(f"/vaults/{vault_slug}/{box_slug}/")
