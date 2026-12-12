# Architecture decision records

Short records of decisions that are expensive to reverse: what was decided, why, and what it costs.
New ADRs copy [0000-template.md](0000-template.md) and take the next number. An accepted ADR is never edited to change the decision; a new ADR supersedes it.

| ADR | Decision | Status |
|---|---|---|
| [0001](0001-django.md) | Build on Django 6.1, upgrade to 6.2 LTS when it ships | Accepted |
| [0002](0002-invite-only-deny-by-default.md) | Invite-only access, deny by default, per-vault read-only guests | Accepted |
| [0003](0003-git-flow-and-semver.md) | Git flow, SemVer, and how PRs are merged | Accepted |
| 0004 | Hosting and database for production | Planned for v1.0 |
