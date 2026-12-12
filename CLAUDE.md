# The Vault

Private, invite-only Django site with vaults for my portfolio, recipes, and projects, built to show a secure SDLC end to end. Django 6.1, Python 3.13, pytest.

Shared HQ rules apply here too. This file holds only what is specific to this repo.

## Run it
```bash
source .venv/bin/activate
cp .env.example .env                 # first time only; then generate a DJANGO_SECRET_KEY into it
python manage.py migrate
python manage.py runserver
scripts/e2e.sh                       # Playwright browser tests (tests/e2e) against a live server
scripts/check.sh                     # every CI gate, locally: ruff, pytest+coverage, e2e, bandit, pip-audit
```

## Layout
```
config/         settings (env-driven, safe defaults), urls, version (__init__.py)
accounts/       custom User model (invites and memberships land here in v0.3)
core/           landing, dashboard, healthz
templates/      server-rendered pages (no inline JS/CSS: the CSP forbids it)
tests/          pytest-django; settings in config/settings_test.py
tests/e2e/      Playwright: conftest.py = harness (PK owns pages/ and test_smoke.py)
requirements/   *.in (edit these) -> *.txt (hash-locked by scripts/lock.sh)
docs/           SDLC, RELEASING, THREAT_MODEL, ADRs, AI guardrails
```

## Repo-specific rules
- Every change follows docs/SDLC.md: issue -> `feature/<issue>-<slug>` branch -> PR with `Closes #N` and a CHANGELOG line. Never commit to `develop` or `main` directly.
- Nothing is committed, pushed, merged, or posted without PK's explicit go-ahead.
- Never loosen a security test, header, or check to make something pass. New public views go on the allowlist in `tests/test_access_control.py` only with a reason, and `docs/THREAT_MODEL.md` is updated in the same PR.
- New dependencies: add to `requirements/*.in`, run `scripts/lock.sh`, explain why in the PR.
- No inline `<script>` or `style=""` in templates. Scripts need the CSP nonce (`{{ csp_nonce }}`); styles go in `static/css/`.
