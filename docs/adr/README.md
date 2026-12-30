# Architecture decision records

Short records of decisions that are expensive to reverse: what was decided, why, and what it costs.
New ADRs copy [0000-template.md](0000-template.md) and take the next number. An accepted ADR is never edited to change the decision; a new ADR supersedes it.

| ADR | Decision | Status |
|---|---|---|
| [0001](0001-django.md) | Build on Django 6.1, upgrade to 6.2 LTS when it ships | Accepted |
| [0002](0002-invite-only-deny-by-default.md) | Invite-only access, deny by default, per-vault read-only guests | Accepted; partly superseded by 0006 (vaults and boxes) |
| [0003](0003-git-flow-and-semver.md) | Git flow, SemVer, and how PRs are merged | Accepted |
| [0004](0004-django-on-supabase.md) | Django on Supabase: Supabase hosts the database and file storage; Data API off, RLS on | Accepted |
| 0005 | Kanban board for the Tickets box: own tickets, free movement with every move logged, drag-and-drop with a no-JS fallback | Planned (#44) |
| [0006](0006-vaults-and-boxes.md) | Vaults and boxes: a person's door holding boxes, opened box by box; hidden looks like missing (supersedes the per-vault part of 0002) | Accepted |
| 0007 | Where Django runs in production (app host) | Planned (#27) |
| [0008](0008-email-through-resend.md) | Email through Resend over SMTP, from no-reply@mail.pkganow.com with DMARC reject; Django 6.1 MAILERS | Accepted |
| [0009](0009-sensitive-box-codes.md) | Sensitive boxes: an emailed code on every visit, asked for by a button, 3 wrong tries lock the box, open until 30 minutes idle (8 h cap) | Accepted |
