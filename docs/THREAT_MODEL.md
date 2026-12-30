# Threat model

A living document, updated in the same PR as any change that adds a new kind of data, a new public page, a new user role, or a new external service. Method: assets → actors → trust boundaries → threats (STRIDE) → mitigations, each with a verification and a status.

## Assets (what's worth protecting)
| Asset | Why it matters |
|---|---|
| Owner account | Full control of every vault, invites, and settings |
| Private content | Recipes, project notes, resume, documents, photos (photos can carry GPS location in their EXIF data) |
| Guest access | Guests should only ever see the vaults they were invited to |
| Invite tokens | Anyone holding a valid token can create an account |
| Secrets | `DJANGO_SECRET_KEY` (signs sessions and tokens), database credentials |
| Audit trail | Evidence of who signed in, who was invited, and what access changed |
| Code and pipeline integrity | What runs in production must be exactly what was reviewed and released |

## Actors
- **Anonymous internet**: bots, scanners, credential stuffers.
- **Curious guest**: a legitimately invited user who tries URLs for vaults they weren't given.
- **Compromised guest**: a guest whose password was reused and leaked elsewhere.
- **Supply chain**: a malicious or vulnerable dependency, or a GitHub Action whose tag is moved.
- **Me, on a bad day**: a misconfiguration, a leaked secret, or an unreviewed AI-drafted change.

## Trust boundaries
Browser ↔ app (HTTPS) · **app ↔ Supabase** (PostgreSQL + Storage, over SSL through the session pooler; ADR 0004) · GitHub ↔ CI runners ↔ hosting (v1.0) · app ↔ email provider (v0.3)

## Threats and mitigations
Status: ✅ in place and tested · 🔜 planned (milestone) · Verification points at the test or control that proves it.

| ID | Threat (STRIDE) | Mitigation | Verification | Status |
|---|---|---|---|---|
| T-01 | Anonymous access to private pages (Elevation of privilege) | Deny by default: `LoginRequiredMiddleware`. Public views are an explicit, reviewed allowlist | `tests/test_access_control.py` fails if any unlisted view is public | ✅ v0.1 |
| T-02 | Credential stuffing / brute force (Spoofing) | 12+ character passwords, common-password check, 3 wrong tries → 30-minute lockout (username + IP), MFA required for the owner | `tests/test_auth.py`; PK's boundary-value lockout tests; MFA tests | ✅ passwords v0.1 · 🔜 lockout/MFA v0.6 |
| T-03 | XSS and clickjacking (Tampering) | Template auto-escaping, strict CSP (no inline scripts or styles, nonces only), `X-Frame-Options: DENY`, `frame-ancestors 'none'` | `tests/test_security_headers.py` | ✅ v0.1 |
| T-04 | Cross-site request forgery (Tampering) | Django CSRF on every POST; logout is POST-only | `test_logout_needs_post`, `test_logout_without_csrf_token_is_rejected` | ✅ v0.1 |
| T-05 | Information disclosure (version, config, stack traces) | DEBUG off by default, `/healthz` returns only status, version shown to signed-in users only, custom error pages | `test_healthz_reveals_nothing_but_status`, `test_version_is_hidden_from_anonymous_visitors`, deploy checks | ✅ v0.1 · 🔜 error pages v0.6 |
| T-06 | A person opens a vault or box they weren't given by changing a URL (IDOR) | Access granted box by box; every query goes through one scoped helper; 404 (not 403) for anything not granted, so its existence isn't confirmed | `tests/test_vaults.py`: hidden == missing (same 404 body), a tick opens a box in one vault only, new boxes hidden until ticked; mutation-checked (everyone-sees-everything fails 7 tests). Next: the authorization matrix over every view and role (#16) | ✅ helper + 404s v0.3 (#13) · 🔜 matrix v0.3 (#16) |
| T-07 | Invite token stolen, guessed, or reused (Spoofing) | Random 256-bit tokens, stored hashed, single use, expire after 72 h, bound to the invited email | Invite tests incl. reuse and expiry | 🔜 v0.5 |
| T-08 | Malicious upload; photo leaks home location (Tampering / Info disclosure) | Allowlisted image types checked by content, size limit, re-encode and strip EXIF, a private Supabase Storage bucket (`vault-uploads`, created in v0.2), served only after a permission check via short-lived signed URLs | Upload tests with crafted files and GPS-tagged photos | 🔜 v0.8 |
| T-09 | Vulnerable or malicious dependency (Supply chain) | Hash-locked requirements, pip-audit, Dependabot, dependency review on PRs, CodeQL, Actions pinned to commit SHAs | CI jobs `security-scan`, `dependency-review`, `CodeQL` | ✅ v0.1 |
| T-10 | Secret committed to the repo (Info disclosure) | Secrets only from environment, `.env` git-ignored, the app refuses to start without a key, GitHub secret scanning + push protection | `test_app_refuses_to_start_without_a_secret_key`; repo settings | ✅ v0.1 |
| T-11 | Session hijacking (Spoofing) | HTTPS-only, HttpOnly, SameSite cookies; HSTS; 8-hour sessions ending at browser close, or 7 days only when "Remember this device" is ticked; new session ID at login | `test_https_protections_are_on_by_default`, `test_session_ends_when_browser_closes` | ✅ v0.1 · 🔜 "Remember this device" v0.6 |
| T-12 | "I didn't do that" (Repudiation) | Audit log of sign-ins, failures, lockouts, MFA and invite events | Audit log tests | 🔜 v0.6 |
| T-13 | Account takeover via password reset (Spoofing) | Time-limited single-use reset tokens, same response whether or not the email exists, MFA still required after reset | Reset tests | 🔜 v0.6 |
| T-14 | Script injection or token theft in CI (Tampering) | Untrusted PR text passed via env vars, `permissions: contents: read` by default, `persist-credentials: false`, CodeQL scans workflows | `.github/workflows/*`, CodeQL `actions` language | ✅ v0.1 |
| T-15 | Unreviewed change reaches production (Tampering) | Protected branches, required checks, PR-only changes linked to a ticket, signed commits and tags, release branches only into `main` | Branch protection, `PR hygiene` workflow, **Verified** badge on every commit ([setup](SDLC.md#commit-signing-one-time-per-machine)) | ✅ v0.1 |
| T-16 | Data loss (Denial of service) | Automated backups and a restore drill on a schedule | Restore drill log | 🔜 v1.0 |
| T-17 | Data read or changed through Supabase's Data API, bypassing Django (Info disclosure / Tampering) | Three locks: the Data API is **off**; Django's own role creates the tables, so Supabase's public roles (`anon`, `authenticated`) get **no privileges**; **RLS on every table** with no policies for those roles | `test_every_table_has_rls_after_migrate`, `check --database default` (vault.E001), verified on Supabase 2026-12-14: 10 tables, RLS on all, 0 grants to public roles | ✅ v0.2 |
| T-18 | Stolen or over-powerful database credentials (Elevation of privilege) | Django logs in as **`vault_app`**: no superuser, no create-role, no bypass-RLS. Its password is hashed locally (SCRAM-SHA-256) by `create_app_role`, so only the hash reaches the server. The `postgres` admin password lives only in the password manager, not in `.env`. SSL required. | `test_create_app_role_stores_only_a_scram_hash_and_least_privilege`, `test_postgres_connections_require_ssl_by_default` | ✅ v0.2 |
| T-19 | Tests wipe or pollute real data (Tampering / Denial of service) | The test runner creates and deletes databases, so test settings **never** follow `DATABASE_URL`; they use local/CI PostgreSQL or SQLite | `tests/test_database_isolation.py` (mutation-checked) | ✅ v0.2 |
| T-20 | A sensitive-box code is intercepted, guessed or replayed (Spoofing) | 6-digit codes from `secrets`, emailed only when the person presses "Send me a code", from no-reply@mail.pkganow.com (SPF/DKIM/DMARC); valid 5 minutes, single use, stored as an HMAC keyed with the site secret and tied to the person and box; a new code replaces the old; 3 wrong tries (counted across codes) lock that box for that person for 30 minutes; at most 1 request a minute and 5 an hour per person; codes only in POST bodies, never in URLs, pages or logs; open until 30 minutes idle, 8 hours at most, or logout; a new session key when a box opens (ADR 0009) | `tests/test_box_codes.py` (38 tests; each rule broken once on purpose and caught) | ✅ v0.3 (#53) |
| T-21 | A person reaches the owner's "Who sees what" page and grants themselves access (Elevation of privilege) | Owner-only (`require_owner`): everyone else gets **404**, so the page doesn't reveal it exists; saving needs the CSRF token; junk or forged ticks (unknown vaults, boxes or people, owners, a box tick for someone other than the person whose boxes are open, a box outside their ticked vaults) are ignored; a box opens only when its vault and the box are both ticked; each tick records who granted it and when; a revoke takes effect on the person's next request | `tests/test_manage_access.py`, mutation-checked (removing the owner lock fails 2 tests). Audit log of grants and revokes: #11 | ✅ v0.3 (#15) · 🔜 audit v0.6 |
| T-22 | Someone sends email pretending to be pkganow.com, e.g. a fake "here is your code" (Spoofing) | Mail sent only through Resend from no-reply@mail.pkganow.com with SPF and DKIM; **DMARC `p=reject`** on pkganow.com (subdomains inherit it), so inbox providers refuse forgeries; the parking wildcard DNS record was removed, so made-up subdomains don't exist (ADR 0008) | DNS records checked at Porkbun's own name servers; a real test email's headers show SPF, DKIM and DMARC: PASS | ✅ v0.3 (#54) |
| T-23 | The sending key leaks, letting someone send as the site (Info disclosure / Spoofing) | Sending-only Resend key; only in `.env` (mode 600, git-ignored) or the host's secret store; saved with hidden input (`scripts/set_secret.sh`); never printed by commands or error messages; tests blank it; replace it in Resend if exposed | `test_a_failed_send_names_the_error_but_never_the_key_or_the_reply`, `test_tests_never_send_real_email_even_with_a_key_in_env`, production-mode tests never inherit the key | ✅ v0.3 (#54) |
| T-24 | Code emails stop arriving: the free plan refuses mail past 100 a day, or real sending is deployed without a key (Denial of service) | `check --deploy` fails without a key (`vault.E002`); code requests limited to 1 a minute and 5 an hour per person, counted even when sending fails; if the service refuses, the code is deleted and the page says "We couldn't send your code. Please try again later." (#53) | `test_deploy_check_fails_when_real_sending_has_no_password`; `test_one_code_a_minute`, `test_five_codes_an_hour`, `test_when_the_email_service_refuses_the_page_says_so` | ✅ v0.3 (#54, #53) |

## Accepted risks and open decisions
- **HSTS preload** (`security.W021` silenced): preloading commits the domain to HTTPS for a long time. Decided at launch, when the domain is final (v1.0).
- **Single owner**: there is no second reviewer. Mitigated by required checks, a PR self-review checklist, and every AI-drafted change being reviewed by me before merge (see [AI_GUARDRAILS.md](AI_GUARDRAILS.md)).
