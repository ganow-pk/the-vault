"""The Vault: Django project package."""

# Single source of truth for the app version (SemVer, written PEP 440 style).
# develop always carries the NEXT version with a .devN suffix; a release drops the suffix.
# tests/test_versioning.py keeps this, pyproject.toml and CHANGELOG.md in step.

__version__ = "0.3.0.dev0"
