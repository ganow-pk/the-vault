# 0009. Sensitive boxes: an emailed code on every visit

- **Status:** Accepted
- **Date:** 2026-12-30
- **Ticket:** #53

## Context
Some boxes (the Tickets board, from v0.4) hold work that a stolen login session alone must not open. Logging in is the first lock; a sensitive box needs a second one, every visit, even for the owner. Email is the only channel for now (ADR 0008), and the free email plan refuses mail past 100 a day, so the feature must not burn through it or be usable to flood someone's inbox (threat model T-20, T-24).

## Decision
- **Asked for, not pushed.** A sensitive box opens locked with a "Send me a code" button. Opening or refreshing never sends email (browsers preload and people refresh).
- **The code:** 6 digits from `secrets`, single use, 5 minutes. Stored only as an HMAC keyed with the site's secret key and tied to the person and the box, so a database copy alone can't be reversed by trying all million codes, and a code fits only one box. A new code replaces the old one.
- **Requests:** at most one every 60 seconds and 5 an hour per person, counted before sending, so a failing mail service can't be hammered either. If the service refuses, the code is deleted and the page says "We couldn't send your code. Please try again later."
- **Wrong tries:** 3 lock that box for that person for 30 minutes, the same rule as login. They count **across codes**: a new code doesn't reset them, or "send me a code" would be an endless supply of guesses.
- **Open for:** until 30 minutes without activity in the box, 8 hours at most, and always ends at logout. The unlock lives in the server-side login session, and the session gets a new key when a box opens.
- **One box, every door:** the code unlocks the box itself, wherever it's opened, and only that box. Everything is keyed on the box (not "the box in this vault"), so a later "separate boxes" change needs nothing new here.
- **Records:** every event (sent, wrong, right, locked, closed, refused) goes to the app log with who and which box, never the code. The audit log (#11, v0.6) takes them over.
- One module, `vaults/codes.py`, holds every rule.

## Consequences
- A sensitive box costs one email per visit. With 5 an hour per person the daily cap holds for a site this size; if it doesn't, the page says so instead of failing silently.
- Someone with the session **and** the mailbox can still get in: email is the weaker second factor. Passkeys or an authenticator app for sensitive boxes can come with v0.6's MFA work.
- People need an email address on their account; without one the page says to ask the owner.
- Tests move a fake clock instead of waiting; every rule was broken once on purpose and caught by a test.
