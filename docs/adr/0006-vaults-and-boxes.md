# 0006. Vaults and boxes, opened box by box

- **Status:** Accepted
- **Date:** 2026-12-14
- **Ticket:** #13
- **Supersedes:** the *per-vault read-only guest* part of [ADR 0002](0002-invite-only-deny-by-default.md). Deny by default and invite-only still stand.

## Context
The decision log approved on 2026-12-12 merged two ideas: a **vault** is a person's door (e.g. Mom, Portfolio, Friends, Work), and inside it are **boxes**, one content area per subject (Cooking, Work tickets, Testing portfolio...). The same box can belong to several doors (Mom's and Friends' both hold Cooking), and its content must be one thing, not copies. The owner decides who sees what. Some boxes are **sensitive** and will ask for an emailed code on every visit (#53).

## Decision
- **Box:** a subject, with a *kind* (tickets, portfolio, projects, cooking, collection) that decides what its page shows, and a *sensitive* flag.
- **Vault:** a door holding an ordered **list** of boxes (`VaultBox`); one box can be in many vaults.
- **BoxAccess:** the owner's **tick**, meaning this person may open this box *in this vault*.
  - A person's door appears once at least one box in it is ticked for them, and they see only their ticked boxes.
  - **A box added to a vault later stays hidden until it's ticked.**
  - A tick in one vault doesn't open the same box through another vault.
- **The owner** (a superuser) sees every vault and box.
- **One scoped helper** (`vaults/access.py`) answers "what may this person see?" for every page. Anything hidden raises **404, the same response as something that doesn't exist**, so nobody can tell a hidden vault or box is there.
- **The real starting list is private:** `vault-dev-planning/seed/vaults.json`, loaded with `manage.py load_vaults`. The command is safe to re-run, never deletes anything, and never touches ticks. This public repo only contains made-up test data.

## Consequences
- **Easier:** invisible really means invisible, and there's one place to audit. Tests prove hidden and missing look identical, and a mutation check (everyone sees everything) makes 7 tests fail.
- **Harder:** sharing a vault takes one tick per box. #15 adds an owner page to make ticking and revoking quick.
- **Sensitive boxes:** the flag exists now, but the emailed-code gate arrives in #53. Until then, a box page shows only a placeholder, never content.
- **Later:** access requests from logged-in people (#56), and the authorization test matrix over every view and role (#16).
