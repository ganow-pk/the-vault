# The Vault

[![CI](https://github.com/ganow-pk/the-vault/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/ganow-pk/the-vault/actions/workflows/ci.yml)
[![CodeQL](https://github.com/ganow-pk/the-vault/actions/workflows/codeql.yml/badge.svg?branch=develop)](https://github.com/ganow-pk/the-vault/actions/workflows/codeql.yml)

A private, invite-only website with a "vault" for each thing I care about:

- **Portfolio**: my QA work, shareable read-only with people I invite.
- **Kitchen**: recipes, the changes I make, and a log of every time I cook them.
- **Workshop**: my projects, each with a definition of done and a limit on how many can be active at once, so they actually get finished.

It's also a portfolio piece about **how** software should be built: every change is traceable from ticket to PR to automated checks to a signed, versioned release, with security designed in from the first commit.

> **Status:** v0.1.0 released (Foundation). Next up: v0.2 (Secure access). See the [roadmap](ROADMAP.md).

## Where to look

| To see | Look at |
|---|---|
| The plan, milestone by milestone | [ROADMAP.md](ROADMAP.md), [Milestones](../../milestones) |
| Where the work stands right now, and what's next | [NEXT_STEPS.md](NEXT_STEPS.md) |
| Tickets with acceptance criteria and security considerations | [Issues](../../issues), [issue templates](.github/ISSUE_TEMPLATE) |
| The development process: branches, PR gates, Definition of Done, versioning | [docs/SDLC.md](docs/SDLC.md) |
| Every change as a reviewed PR with green checks | [Pull requests](../../pulls?q=is%3Apr) |
| Threats, mitigations, and the test that proves each one | [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) |
| Why it's built this way | [Architecture decision records](docs/adr/) |
| Versions and what changed in each | [CHANGELOG.md](CHANGELOG.md), [Releases](../../releases) |
| Vulnerability reporting and security posture | [SECURITY.md](SECURITY.md) |
| How I use an AI assistant safely | [docs/AI_GUARDRAILS.md](docs/AI_GUARDRAILS.md) |

## Security highlights (v0.1)
- **Deny by default:** every page needs a login. Public pages are an explicit allowlist, and a test fails if anything else becomes public.
- **Safe defaults:** DEBUG off, HTTPS-only cookies, and HSTS unless explicitly turned off. The app refuses to start without a secret key.
- **Strict Content Security Policy** (no inline scripts or styles), clickjacking protection, Argon2 password hashing, 12-character minimum passwords, short sessions.
- **No information leaks:** the health check returns only `{"status": "ok"}`, and the version is shown to signed-in users only.
- **Supply chain:** hash-locked dependencies, pip-audit, Dependabot, dependency review, CodeQL, and GitHub Actions pinned to commit SHAs.

## Run it locally
Requires Python 3.13.
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install --require-hashes -r requirements/base.txt -r requirements/dev.txt
cp .env.example .env
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"   # paste into .env as DJANGO_SECRET_KEY
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver        # http://127.0.0.1:8000
```

Browser (end-to-end) tests need Chromium once: `playwright install chromium`
```bash
scripts/e2e.sh                          # Playwright smoke tests against a live server
scripts/e2e.sh --headed --slowmo 500    # watch them
```

Run every quality and security gate that CI runs (including the browser tests):
```bash
scripts/check.sh
```

## Tech
Django 6.1 · Python 3.13 · pytest + pytest-django · ruff · Bandit · pip-audit · CodeQL · GitHub Actions. PostgreSQL and hosting are decided in v1.0 ([ADR 0004](docs/adr/README.md)).
