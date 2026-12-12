# 0004. Django on Supabase (database and file storage)

- **Status:** Accepted
- **Date:** 2026-12-12
- **Ticket:** #51

## Context
vault-dev (The Vault, pkganow.com) merged two plans on 2026-12-12: this repo (Django, built and released as v0.1.0) and an earlier plan built around Supabase. PK chose Supabase. Supabase offers a managed Postgres database, file storage, its own login service (Auth), and a Data API that lets browsers query the database directly, protected by Row Level Security (RLS).

Something still has to build the pages. Three options were considered:

| Option | Pages and login | Data |
|---|---|---|
| **A. Django on Supabase** | Django (as today) | Supabase Postgres + Storage |
| B. All-in Supabase | A JavaScript front end (e.g. Next.js) using Supabase Auth | Supabase, with RLS as the access control |
| C. Hybrid | Django pages, Supabase Auth login | Supabase |

## Decision
**Option A.** Django keeps building the pages and handling login, permissions and tests. Supabase hosts the Postgres database and file storage. ADR 0001 (Django) still stands; this ADR decides where the data lives.

## Consequences
- **Everything built in v0.1 carries over:** the security baseline, the 41 tests, the CI gates, and the Python/pytest/Playwright skills.
- **Supabase Auth and the Data API are not used, so the Data API is turned off:** one less door into the data.
- **RLS is still enabled on every table**, with no policies for Supabase's public roles (`anon`, `authenticated`). If the Data API were ever switched on by mistake, those roles would see nothing. Django connects with its own database role, over SSL.
- **Login security is built in Django:** emailed codes for sensitive boxes, the 3-try lockout, "Remember this device", MFA and passkeys come from Django add-ons (e.g. django-allauth, django-axes), not Supabase Auth.
- **Uploads go to a private Supabase Storage bucket** and are served only after Django checks access (short-lived signed URLs).
- **Supabase doesn't run Python apps,** so Django still needs an app host (ADR 0007, #27).
- **CI moves from SQLite to PostgreSQL** so tests match production (#52).
- **Option C was rejected:** users would live in two places, and every request would have to check Supabase's tokens.
- **Option B stays possible:** if a JavaScript front end is wanted later, a new ADR supersedes this one; the data stays in Postgres.
