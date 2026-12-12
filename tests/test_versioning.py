"""Versioning rules (docs/SDLC.md#versioning), checked mechanically on every PR."""

import re
import tomllib
from pathlib import Path

from django.core.management import call_command

from config import __version__

ROOT = Path(__file__).resolve().parent.parent
SEMVER_PEP440 = re.compile(r"^\d+\.\d+\.\d+(\.dev\d+)?$")


def test_version_is_semver():
    assert SEMVER_PEP440.match(__version__), __version__


def test_pyproject_and_app_agree_on_the_version():
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text())
    assert pyproject["project"]["version"] == __version__


def test_changelog_is_ready_for_this_version():
    changelog = (ROOT / "CHANGELOG.md").read_text()
    if __version__.split(".dev")[0] != __version__:
        assert "## [Unreleased]" in changelog
    else:
        assert f"## [{__version__}]" in changelog, f"CHANGELOG.md has no section for {__version__}"


def test_no_model_changes_are_missing_a_migration(db):
    call_command("makemigrations", "--check", "--dry-run", verbosity=0)
