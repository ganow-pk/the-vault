# 0008. Email through Resend, over SMTP, with Django's MAILERS

- **Status:** Accepted
- **Date:** 2026-12-24
- **Ticket:** #54

## Context
Sensitive-box codes (#53) and invites need real email from pkganow.com. It has to reach the inbox, and it must not be easy to fake: a forged "here is your code" email is an attack on its own. The site sends a few emails a day (one code per visit to a sensitive box, plus invites later).

Three services were compared (prices checked 2026-12-24):

| Service | Free plan | Why not / why |
|---|---|---|
| **Resend** | 3,000 a month, 100 a day | Covers this site many times over; simple DNS setup |
| Postmark | 100 a month | Best-known for delivery, but 100 a month can go in one afternoon of testing |
| Amazon SES | no free sending | Cheapest at volume, but heavy AWS setup and a "sandbox" to leave first |

Django 6.1 also replaced the `EMAIL_*` settings with **MAILERS** (named mailers, like `DATABASES`); the old settings stop working in Django 2028.

## Decision
- **Resend** sends the mail, from **no-reply@mail.pkganow.com**. The `mail.` subdomain carries Resend's SPF and DKIM records, so pkganow.com's own reputation stays separate. **DMARC on pkganow.com is `p=reject`** (subdomains inherit it), so inbox providers refuse mail that fakes the domain.
- Django talks to Resend over **SMTP** with its built-in backend: no new package, and changing service later is a settings change. Port 465, encrypted from the first byte.
- Configured with **MAILERS** from the start. `default` is everything the site sends: real SMTP when DEBUG is off, the terminal (console) on a developer's Mac. `resend` is always real SMTP and is used only by `manage.py send_test_email`.
- The password is a **sending-only** Resend API key, read from the `EMAIL_HOST_PASSWORD` environment variable (`.env` locally, the host's secret store in production). `scripts/set_secret.sh` saves it to `.env` without showing it.
- **Tests never send for real:** every mailer is Django's in-memory outbox, and no key is kept.

## Consequences
- **Easier:** a forged pkganow.com email is refused; switching service is a settings change; tests can read codes from the outbox.
- **Harder:** the free plan **refuses** mail past 100 a day rather than queueing it, so a flood of code requests could stop codes for the rest of the day. Code requests will be rate-limited (#53), and the site must show a clear "couldn't send your code" message instead of failing silently.
- **Accepted risk:** the key lets anyone who has it send as the site. It can only send (not read or delete), it lives only in `.env` (mode 600) or a secret store, and it's replaced in Resend if it's ever exposed.
- `manage.py check --deploy` fails (`vault.E002`) if a real-sending mailer has no key, so a deploy can't go out unable to send codes.
