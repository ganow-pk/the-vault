# Roadmap

**The Vault** (short name *vault-dev*, at **pkganow.com**) is a private, invite-only website. Each person I invite gets a **vault**, their own door. Inside it are **boxes**, one per subject:

- **Work tickets** *(sensitive)*: a Jira-style kanban board with seven lanes (Backlog, Planning, In progress, Ready for review, QA, Release ready, Done).
- **Testing portfolio** and **Projects**: my QA work, for recruiters.
- **Projects / Works in progress** (the Workshop): each project has a definition of done, a next action and a limit on how many can be active, so they actually get **finished**.
- **Cooking**: recipes, the changes I make, and a log of every time I cook them.
- **Collections** later: Plants, Yarn, Dogs, Kitties, AI collection, Supplies.

One box can sit in many vaults (for example, a Family vault and an Office vault can both hold Recipes). I grant access **box by box**, and **sensitive** boxes ask for an emailed code on every visit, even after login. The data lives in **Supabase** (PostgreSQL + Storage) and Django builds the pages ([ADR 0004](docs/adr/0004-django-on-supabase.md)).

The site is also the portfolio piece: every change goes through a ticket, a PR, automated quality and security gates, and a signed, versioned release. See [docs/SDLC.md](docs/SDLC.md).

Each milestone is one minor release (`v0.X.0`); urgent fixes ship as hotfixes (`v0.X.Y`). Tickets live in [GitHub Issues](../../issues), grouped by [milestone](../../milestones). Where the work stands right now: [NEXT_STEPS.md](NEXT_STEPS.md).

| Release | Theme | What "done" looks like |
|---|---|---|
| **v0.1** ✅ | Foundation | Walking skeleton (login, dashboard), CI quality and security gates, branch protection, signed commits, the first release |
| **v0.1.1** ✅ | Hotfix: dark theme | Black background, white text and 125% size on every page |
| **v0.2** | Move to Supabase | Django's data on Supabase PostgreSQL: SSL required, Data API off, Django's own least-privilege login, RLS on every table, a private storage bucket, tests on PostgreSQL |
| **v0.3** | Vaults, boxes and emailed codes | The vault (a person's door) + box model, per-box access, emailed codes for sensitive boxes (email from pkganow.com), an authorization test matrix |
| **v0.4** | Tickets box | The seven-lane kanban as a sensitive box: create/edit, move with history, drag-and-drop with a no-JS fallback, PK's e2e tests |
| **v0.5** | Portfolio vault | Case studies and documents for recruiters, plus invites |
| **v0.6** | Login security and access requests | 3 wrong tries → 30-minute lockout, "Remember this device", MFA (authenticator + passkey), password reset, audit log, safe error pages, access requests after login |
| **v0.7** | Projects box (Workshop) | Definition of done, next action, a WIP limit, stale-project nudges, a trophy shelf |
| **v0.8** | Cooking box | Recipes, cook log, safe photo uploads (location data stripped), search |
| **v1.0** | Launch | App host for Django (ADR 0007), staging and production, automated deploys, OWASP ZAP scan, backups with a tested restore, monitoring, live on pkganow.com |

**Why this order:**
- **Supabase first**, so nothing gets built twice.
- **Vaults, boxes and codes next**: every box sits on that foundation.
- **Tickets is the first box**, because it's the one I'll use every day, and as a sensitive box it exercises the emailed code from day one.
- **Then Portfolio**, for recruiters.
- **Heads-up:** a recruiter can only be invited once the site is **live** (app host and deploys, v1.0) with the login security from v0.6 in place. That's either after launch, or with a small "go live" step pulled forward after v0.5. We'll decide when we get there.

## Working agreements
- **Small slices.** Each ticket fits in one PR and is reviewable in about 15 minutes.
- **Security is part of every ticket**, not a phase at the end. Every feature ticket has a "Security considerations" section, and [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) is updated when a new kind of data or a new public page appears.
- **WIP limit for this repo too:** at most 2 tickets in progress at once.
