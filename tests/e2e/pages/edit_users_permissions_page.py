"""Page object for the owner's "Who sees what" page (/manage/access/), #15.

Every checkbox is found by its label, which names the person and the vault or box:
  vault tick:  "<username> may see the <vault name> vault"
  box tick:    "<username> may open <box name> in <vault name>"
"""

from playwright.sync_api import Locator, Page


class EditUsersPermissionsPage:
    """The owner's "Who sees what" page: USERS down the side, VAULTS across the top,
    and the clicked person's BOXES below."""

    def __init__(self, page: Page):
        self.page = page
        self.users_heading = page.get_by_role("columnheader", name="USERS")
        self.vaults_heading = page.get_by_role("columnheader", name="VAULTS")
        self.save_button = page.get_by_test_id("save-access")
        self.message = page.get_by_test_id("message")
        self.box_section_names = page.get_by_test_id("box-section-name")

    def open(self):
        """Go to the Who sees what page."""
        self.page.goto("/manage/access/")
        return self

    def vault_tick(self, username: str, vault_name: str) -> Locator:
        """The checkbox that lets <username> see <vault_name> (find it; don't click it)."""
        return self.page.get_by_role("checkbox", name=f"{username} may see the {vault_name} vault")

    def box_tick(self, username: str, box_name: str, vault_name: str) -> Locator:
        """The checkbox that lets <username> open <box_name> in <vault_name>."""
        return self.page.get_by_role(
            "checkbox", name=f"{username} may open {box_name} in {vault_name}"
        )

    def open_boxes_for(self, username: str):
        """Click the person's name (this also saves) to open their BOXES sections."""
        self.page.get_by_role("button", name=username).click()

    def save(self):
        """Click Save."""
        self.save_button.click()
