# Roadmap

The Vault is a private, invite-only website with one "vault" per thing I care about:

- **Portfolio**: work I'm proud of, shareable read-only with people I invite (e.g. a hiring manager).
- **Kitchen**: recipes, the changes I make, and a log of every time I cook them.
- **Workshop**: my projects, each with a definition of done, a next action and a limit on how many can be active at once, so they actually get **finished**.

The site is also the portfolio piece: every change goes through a ticket, a PR, automated quality and security gates, and a versioned release. See [docs/SDLC.md](docs/SDLC.md).

Each milestone is one minor release (`v0.X.0`). Tickets live in [GitHub Issues](../../issues), grouped by [milestone](../../milestones).

| Release | Theme | What "done" looks like |
|---|---|---|
| **v0.1** | Foundation | Walking skeleton (login, dashboard), CI quality and security gates, branch protection, signed commits, first release cut with the checklist |
| **v0.2** | Secure access | MFA (authenticator app and passkeys), login throttling, password reset, audit log, error pages that reveal nothing |
| **v0.3** | Vaults and invites | Vault records, single-use expiring invites, per-vault read-only guests, an authorization test matrix |
| **v0.4** | Workshop vault | Projects with a definition of done, next action, a WIP limit, stale-project nudges, and a trophy shelf of finished work |
| **v0.5** | Kitchen vault | Recipes, cook log, safe photo uploads (location data stripped), search |
| **v0.6** | Portfolio vault | Case studies, documents shared with guests, downloads logged |
| **v1.0** | Launch | Hosting (ADR), staging and production, PostgreSQL, automated deploys, OWASP ZAP scan, backups with a tested restore, monitoring |

**Why Workshop comes before Kitchen:** it's the vault that helps me finish things, including this site. The Vault becomes the first project tracked in it.

## Working agreements
- **Small slices.** Each ticket fits in one PR and is reviewable in about 15 minutes.
- **Security is part of every ticket**, not a phase at the end. Every feature ticket has a "Security considerations" section, and [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) is updated when a new kind of data or a new public page appears.
- **WIP limit for this repo too:** at most 2 tickets in progress at once.
