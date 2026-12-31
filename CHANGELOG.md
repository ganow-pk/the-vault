# Changelog

All notable changes to The Vault are recorded here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html) (see [docs/SDLC.md](docs/SDLC.md#versioning)).
Every PR into `develop` adds a line under **Unreleased**; a CI check enforces it.

## [Unreleased]

### Added
- **Vaults and boxes** (#13, ADR 0006): a vault is a door holding a list of boxes (one per subject; one box can sit in many vaults). The owner ticks each box per person; people see only vaults with a ticked box, and only their ticked boxes. Hidden vaults and boxes answer with the same 404 as missing ones. Managed in the admin for now.
- **Who sees what** (#15): an owner-only page with USERS down the side and VAULTS across the top; a tick lets that person see the vault. Click a name to open their BOXES, one section per vault they can see, with a Permission tick for each box. A box opens only when its vault and the box are both ticked; unticking a vault removes the person's box ticks in it. Changes take effect on the person's next click; everyone else gets Not Found. Owners get a "Who sees what" link in the header, and saving shows a confirmation message.
- **Email** (#54, ADR 0008): the site can send email through Resend as no-reply@mail.pkganow.com (SPF, DKIM, and DMARC set to reject). Real sending in production; printed in the terminal on a developer's Mac; tests never send. `manage.py send_test_email <address>` sends one real test email, and `scripts/set_secret.sh <NAME>` saves a secret to `.env` without showing it. `check --deploy` fails if real sending has no key.
- **Sensitive boxes ask for an emailed code on every visit** (#53, ADR 0009), the owner included. Press "Send me a code"; the 6-digit code works once, for 5 minutes. 3 wrong codes lock the box for 30 minutes. The box stays open until 30 minutes without activity (8 hours at most) or logout. At most one code a minute and 5 an hour, with a clear message if email can't be sent. The owner can clear a lock in the admin.
- `manage.py load_vaults <file>`: loads vaults and boxes from a JSON file (the real list is kept privately). Safe to re-run; never deletes anything or touches ticks.

### Changed
- The dashboard shows your vault doors instead of placeholder cards.

## [0.2.0] - 2026-12-14

### Added
- PostgreSQL support for Supabase (ADR 0004, #52): the psycopg driver; connections to PostgreSQL are encrypted (`sslmode=require`) unless explicitly overridden; `DATABASE_URL` documented in `.env.example`.
- Django's own least-privilege database login (`manage.py create_app_role`, password hashed locally with SCRAM) and Row Level Security switched on for every table after each migration, with `check --database default` failing if any table lacks it (#52).
- The test suite can never touch the real database: test settings ignore `DATABASE_URL`, with tests that prove it. Tests run on PostgreSQL 17: locally (Homebrew) and in CI (a throwaway container).

### Changed
- Dashboard placeholder cards follow the approved plan: Portfolio (coming in v0.5), Cooking (v0.8, was "Kitchen") and Projects (v0.7, was "Workshop") (#43).

## [0.1.1] - 2026-12-14

### Changed
- Dark theme on every page: black background, white text, and everything sized at 125%, so the site is comfortable to read. Links, buttons, muted text, field borders and error
  messages keep WCAG AA contrast on black (#41).

## [0.1.0] - 2026-12-12

### Added
- Walking skeleton: Django 6.1 project with a custom user model, public landing page, login and logout, and a signed-in dashboard with placeholder cards for the Portfolio, Kitchen and Workshop vaults.
- Deny-by-default access: every page needs a login unless it is on the reviewed allowlist in `tests/test_access_control.py`.
- Security baseline: Argon2 password hashing, 12-character minimum passwords, 8-hour sessions that end when the browser closes, a strict Content Security Policy, HTTPS-only cookies and HSTS by default, and a `/healthz` probe that reveals nothing.
- Version shown in the footer to signed-in users only.
- Quality gates, run by `scripts/check.sh` and CI: ruff, pytest with 90% coverage minimum, Django's deploy checklist, Bandit, and pip-audit. Dependencies are locked with hashes.
- Browser smoke tests (Playwright, page objects): the landing page shows the login link, a wrong password shows an error, logging in lands on the dashboard with all three
  vaults, and logging out returns to the landing page. They run in CI as the `e2e` job.
