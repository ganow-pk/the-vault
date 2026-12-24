# The Vault

Private, invite-only Django site with vaults for my portfolio, recipes, and projects, built to show a secure SDLC end to end. Django 6.1 on Supabase (PostgreSQL + Storage, ADR 0004), Python 3.13, pytest.

Shared HQ rules apply here too. This file holds only what is specific to this repo.

## Start and end of every session
- **Start:** read `NEXT_STEPS.md` (where we are, what's next, how PK and Claude work together) and run `git switch develop && git pull`. Then check open PRs with `gh pr list`.
- **End:** update `NEXT_STEPS.md` (Now, Next up, Done log) in the current ticket's PR, or push it to the ticket branch. Work that lives only on the laptop can get lost.
- **Keep the record in sync, everywhere, together.** When something changes, update all of these in the same session:
  1. `NEXT_STEPS.md` here (progress)
  2. `../vault-dev-planning/DECISIONS.md` (private repo: decisions and as-built setup facts; commit and push it)
  3. the GitHub issues and milestones (the work)
  4. Claude's memory notes (a pointer to the above)

  If they disagree, the repos win.
- PK is relearning Playwright and git flow. Explain in plain, step-by-step English, let PK write the tests, and have every new test broken on purpose once.
- When PK types a bare command (e.g. `git pull`), run exactly that command and explain the result.

## Run it
```bash
source .venv/bin/activate
cp .env.example .env                 # first time only; then generate a DJANGO_SECRET_KEY into it
brew services start postgresql@17    # local Postgres for the TESTS (DJANGO_TEST_DATABASE_URL in .env)
python manage.py migrate
python manage.py runserver
scripts/e2e.sh                       # Playwright browser tests (tests/e2e) against a live server
scripts/check.sh                     # every CI gate, locally: ruff, pytest+coverage, e2e, bandit, pip-audit
```

Practice database (PK's local playground, never Supabase): `scripts/practice.sh <manage.py command>`, e.g. `scripts/practice.sh runserver`.

Secrets go into `.env` with `scripts/set_secret.sh <NAME>` (hidden input; never paste a secret into chat or a command line). Email (ADR 0008): `manage.py send_test_email <address>` sends one real email; everything else on a developer's Mac prints to the terminal.

## Layout
```
config/         settings (env-driven, safe defaults), urls, version (__init__.py)
accounts/       custom User model (vaults, boxes and box access arrive in v0.3; invites in v0.5)
core/           landing, dashboard, healthz; db_security.py (RLS hook + check), create_app_role command
templates/      server-rendered pages (no inline JS/CSS: the CSP forbids it)
tests/          pytest-django; settings in config/settings_test.py
tests/e2e/      Playwright: conftest.py = harness (PK owns pages/ and test_smoke.py)
requirements/   *.in (edit these) -> *.txt (hash-locked by scripts/lock.sh)
docs/           SDLC, RELEASING, THREAT_MODEL, ADRs, AI guardrails
```

## Repo-specific rules
- Every change follows docs/SDLC.md: issue -> `feature/<issue>-<slug>` branch -> PR with `Closes #N` and a CHANGELOG line. Never commit to `develop` or `main` directly.
- Nothing is committed, pushed, merged, or posted without PK's explicit go-ahead.
- **Ticket names:** every GitHub issue title starts with a VAU key (issues only, not PRs).
  - Regular ticket: `VAU-### - <title>`, numbered in creation order. Next number: `gh issue list --state all -L 300 --json title --jq '[.[].title | capture("^VAU-(?<n>[0-9]{3})").n | tonumber] | max + 1'`
  - Epic: `VAU-###-Epic - <Area> - <title>`, label `type: epic`.
  - In an epic: `VAU-<epic>-<seq>-<Type> - <Area> - <title>` (e.g. `VAU-055-001-Story - Permissions - ...`), created as a sub-issue (`gh issue create --parent <epic #>`) with a `type:` label (story, task, bug, subtask) and the epic's `area:` label.
  - Branches and `Closes #N` keep using the GitHub number.
- **Permissions triage:** when anything permission-related comes up, ask PK "fix now, or an enhancement?" An enhancement becomes a ticket under the User Permissions epic (VAU-055, #73). Nothing in that epic is built before PK's epic meeting.
- Never loosen a security test, header, or check to make something pass. New public views go on the allowlist in `tests/test_access_control.py` only with a reason, and `docs/THREAT_MODEL.md` is updated in the same PR.
- **Database:** `DATABASE_URL` (Supabase, as `vault_app`) holds a password. Never print it; check it only through parsed, redacted fields. Tests must never use it (`config/settings_test.py`). Every table gets RLS (`check --database default` must stay clean).
- New dependencies: add to `requirements/*.in`, run `scripts/lock.sh`, explain why in the PR.
- No inline `<script>` or `style=""` in templates. Scripts need the CSP nonce (`{{ csp_nonce }}`); styles go in `static/css/`.
