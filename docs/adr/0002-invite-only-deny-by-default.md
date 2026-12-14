# 0002. Invite-only access, deny by default, per-vault read-only guests

- **Status:** Accepted; **partly superseded** by [ADR 0006](0006-vaults-and-boxes.md). Deny by default and invite-only still stand. The *per-vault read-only guest* model is replaced by **vaults (a person's door) holding boxes, granted box by box**, and logged-in people may **request** more access (#56). See the decision log approved on 2026-12-12.
- **Date:** 2026-12-12

## Context
The site holds personal content (recipes, notes, documents, photos). I also want to show parts of it, mainly the Portfolio vault, to people I choose, such as a hiring manager.

Options considered: owner only; owner + invited guests; open sign-up.

## Decision
- **No open sign-up.** Accounts are created only from an invite I send: a single-use, expiring link (v0.3).
- **Guests get read-only access to specific vaults**, granted and revoked per vault. Guests can never edit or invite.
- **Deny by default:** every page needs a login (`LoginRequiredMiddleware`). The only public pages are the landing page, the login page, and a health check, listed with reasons in `tests/test_access_control.py`. The test fails if anything else becomes public.
- Every vault query is scoped to what the user may see, and an authorization matrix test covers every view for every role (v0.3).
- The owner must use MFA (v0.2).

## Consequences
- Easier: a tiny anonymous attack surface; no spam or abuse handling for public sign-ups.
- Harder: guests need an invite before seeing anything, so the landing page has to explain that clearly.
- Risk accepted: a guest's account could be compromised. Guests can only read their invited vaults, and I can revoke access instantly.
