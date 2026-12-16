"""Playwright vocabulary: every finder and check, with Playwright's own one-line description.

    .venv/bin/python scripts/pw_vocab.py            # finders, checks, and common actions
    .venv/bin/python scripts/pw_vocab.py text       # only lines mentioning "text"
    .venv/bin/python scripts/pw_vocab.py --all      # every action you can do to a thing

The shape of every check:   expect( WHO ).CHECK( VALUE )
  WHO   = page                      (the whole page)        -> page checks
        | page.get_by_...(...)      (one thing on the page) -> thing checks
  CHECK = to_...   (or not_to_..., the opposite)
"""

import re
import sys

from playwright.sync_api import Locator, Page
from playwright.sync_api._generated import LocatorAssertions, PageAssertions

COMMON_ACTIONS = [
    "click",
    "dblclick",
    "fill",
    "clear",
    "press",
    "check",
    "uncheck",
    "select_option",
    "hover",
    "focus",
    "drag_to",
    "text_content",
    "inner_text",
    "get_attribute",
    "count",
]


def summary(cls, name: str) -> str:
    """The first sentence of Playwright's own description, without markdown links."""
    doc = getattr(cls, name).__doc__ or ""
    paragraphs = [p.strip() for p in doc.split("\n\n")]
    text = next((p for p in paragraphs[1:] if p and not p.startswith(("**", "```"))), "")
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", " ".join(text.split()))
    text = text.replace("`", "")
    return (text.split(". ")[0].rstrip(".") + ".") if text else ""


def section(title: str, prefix: str, cls, names, word: str) -> None:
    rows = [(f"{prefix}{n}(...)", summary(cls, n)) for n in names]
    rows = [r for r in rows if word in (r[0] + " " + r[1]).lower()]
    if not rows:
        return
    width = max(len(r[0]) for r in rows) + 2
    print(f"\n{title}\n" + "-" * len(title))
    for call, text in rows:
        print(f"  {call:<{width}}{text}")


def main() -> None:
    args = [a for a in sys.argv[1:] if a != "--all"]
    word = args[0].lower() if args else ""
    show_all = "--all" in sys.argv

    finders = sorted(n for n in dir(Page) if n.startswith("get_by_")) + ["locator"]
    thing_checks = sorted(n for n in dir(LocatorAssertions) if n.startswith("to_"))
    page_checks = sorted(n for n in dir(PageAssertions) if n.startswith("to_"))
    actions = (
        sorted(n for n in dir(Locator) if not n.startswith("_") and callable(getattr(Locator, n)))
        if show_all
        else COMMON_ACTIONS
    )

    print(__doc__.split("\n\n", 2)[2].rstrip())
    section("FINDERS: pick one thing on the page", "page.", Page, finders, word)
    section(
        "CHECKS ON A THING: expect(page.get_by_...(...)).",
        ".",
        LocatorAssertions,
        thing_checks,
        word,
    )
    section("CHECKS ON THE WHOLE PAGE: expect(page).", ".", PageAssertions, page_checks, word)
    section(
        "ACTIONS: do something to a thing  page.get_by_...(...)." + ("  (all)" if show_all else ""),
        ".",
        Locator,
        actions,
        word,
    )
    print(
        "\nEvery check has an opposite: not_to_... (e.g. .not_to_be_visible())."
        "\nFull docs: https://playwright.dev/python/docs/api/class-locatorassertions"
    )


if __name__ == "__main__":
    main()
