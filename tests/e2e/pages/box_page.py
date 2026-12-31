"""Page object for one box's page (/vaults/<vault slug>/<box slug>/), #15 and #53.

A sensitive box (#53) shows a locked page first: "Send me a code", then a code box and
"Open the box". The same finders work on both, because the page keeps the box's name.
"""

import re

from playwright.sync_api import Page


class BoxPage:
    """One box's page: its name, its kind, when it opens, and the link back to its vault.
    For a sensitive box: the buttons and the code box on its locked page."""

    def __init__(self, page: Page):
        self.page = page
        self.name = page.get_by_test_id("box-name")
        self.kind = page.get_by_test_id("box-kind")
        self.coming_in = page.get_by_test_id("coming-in")
        self.back_link = page.get_by_role("link", name=re.compile("^←"))

        # --- #53: the locked page of a sensitive box (PK fills in the right side) ---------
        # Each one: the line codegen recorded, then the blank. Codegen wrote the long way,
        # page.locator("[data-test=\"...\"]"); the short way is page.get_by_test_id("...").

        # Recorded: page.locator("[data-test=\"send-code\"]")
        self.send_code_button = page.get_by_test_id("send-code")

        # Recorded: page.locator("[data-test=\"code-input\"]")
        # (Its label on screen is "Code from your email": get_by_label works too.)
        self.code_input = page.get_by_test_id("code-input")

        # Recorded: page.locator("[data-test=\"open-box\"]")
        self.open_box_button = page.get_by_test_id("open-box")

        # Not recorded. The message line at the top of the page ("We sent a code…",
        # "That code isn't right…", "Box opened."). Its data-test is "message", the same
        # one your Who sees what page object uses.
        self.message = page.get_by_test_id("message")

        # Not recorded (it appears only when the box is locked). The sentence on the page
        # "This box is locked after 3 wrong codes. Try again after <time>."
        # Its data-test is "box-lock-message".
        self.lock_message = page.get_by_test_id("box-lock-message")

    def open(self, vault_slug: str, box_slug: str):
        """Go to the box's page."""
        self.page.goto(f"/vaults/{vault_slug}/{box_slug}/")
        return self

    def go_back(self):
        """Click the ← link back to the vault."""
        self.back_link.click()

    # --- #53: what a person does on the locked page (PK fills in each body) ----------------

    def send_code(self):
        """Press Send me a code."""
        # One line: click the finder you made above for the Send me a code button.
        self.send_code_button.click()

    def enter_code(self, code: str):
        """Type a code into the code box and press Open the box."""
        # Two lines: fill the code box with `code`, then click Open the box.
        # Recorded: page.locator("[data-test=\"code-input\"]").fill("000000")
        self.code_input.fill(code)
        self.open_box_button.click()
