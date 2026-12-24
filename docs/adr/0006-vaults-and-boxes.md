# 0006. Vaults and boxes, opened box by box

- **Status:** Accepted
- **Date:** 2026-12-14
- **Ticket:** #13
- **Supersedes:** the *per-vault read-only guest* part of [ADR 0002](0002-invite-only-deny-by-default.md). Deny by default and invite-only still stand.

## Context
The decision log approved on 2026-12-12 merged two ideas: a **vault** is a door (made-up examples: Family, Office), and inside it are **boxes**, one content area per subject (e.g. Recipes, Garden, Secrets). The same box can belong to several doors (Family's and Office's can both hold Recipes), and its content must be one thing, not copies. The owner decides who sees what. Some boxes are **sensitive** and will ask for an emailed code on every visit (#53).

## Decision
- **Box:** a subject, with a *kind* (tickets, portfolio, projects, cooking, collection) that decides what its page shows, and a *sensitive* flag.
- **Vault:** a door holding an ordered **list** of boxes (`VaultBox`); one box can be in many vaults.
- **BoxAccess:** the owner's **tick**, meaning this person may open this box *in this vault*.
  - **Updated 2026-12-16 (#15): two ticks.** A **VaultAccess** tick lets a person see the vault's door; a BoxAccess tick opens one box inside it. A box opens only when **both** are ticked. A vault ticked with no boxes shows an empty door. Unticking a vault removes that person's box ticks in it. (Before this, a door appeared once any box in it was ticked.)
  - **A box added to a vault later stays hidden until it's ticked.**
  - A tick in one vault doesn't open the same box through another vault.
- **The owner** (a superuser) sees every vault and box.
- **One scoped helper** (`vaults/access.py`) answers "what may this person see?" for every page. Anything hidden raises **404, the same response as something that doesn't exist**, so nobody can tell a hidden vault or box is there.
- **The real starting list is private:** `vault-dev-planning/seed/vaults.json`, loaded with `manage.py load_vaults`. The command is safe to re-run, never deletes anything, and never touches ticks. This public repo only contains made-up test data.

## Consequences
- **Easier:** invisible really means invisible, and there's one place to audit. Tests prove hidden and missing look identical, and a mutation check (everyone sees everything) makes 7 tests fail.
- **Harder:** sharing takes a vault tick plus one tick per box. #15's "Who sees what" page (USERS down the side, VAULTS across the top, then the clicked person's BOXES) makes ticking and revoking quick.
- **Sensitive boxes:** the flag exists now, but the emailed-code gate arrives in #53. Until then, a box page shows only a placeholder, never content.
- **Later:** access requests from logged-in people (#56), and the authorization test matrix over every view and role (#16).
