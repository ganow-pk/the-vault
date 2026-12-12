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
Browser ↔ app (HTTPS) · app ↔ database · app ↔ file storage (v0.5) · GitHub ↔ CI runners ↔ hosting (v1.0) · app ↔ email provider (v0.2)

## Threats and mitigations
Status: ✅ in place and tested · 🔜 planned (milestone) · Verification points at the test or control that proves it.

| ID | Threat (STRIDE) | Mitigation | Verification | Status |
|---|---|---|---|---|
| T-01 | Anonymous access to private pages (Elevation of privilege) | Deny by default: `LoginRequiredMiddleware`. Public views are an explicit, reviewed allowlist | `tests/test_access_control.py` fails if any unlisted view is public | ✅ v0.1 |
| T-02 | Credential stuffing / brute force (Spoofing) | 12+ character passwords, common-password check, login throttling + lockout, MFA required for the owner | `tests/test_auth.py`; throttling and MFA tests | ✅ passwords v0.1 · 🔜 throttle/MFA v0.2 |
| T-03 | XSS and clickjacking (Tampering) | Template auto-escaping, strict CSP (no inline scripts or styles, nonces only), `X-Frame-Options: DENY`, `frame-ancestors 'none'` | `tests/test_security_headers.py` | ✅ v0.1 |
| T-04 | Cross-site request forgery (Tampering) | Django CSRF on every POST; logout is POST-only | `test_logout_needs_post`, `test_logout_without_csrf_token_is_rejected` | ✅ v0.1 |
| T-05 | Information disclosure (version, config, stack traces) | DEBUG off by default, `/healthz` returns only status, version shown to signed-in users only, custom error pages | `test_healthz_reveals_nothing_but_status`, `test_version_is_hidden_from_anonymous_visitors`, deploy checks | ✅ v0.1 · 🔜 error pages v0.2 |
| T-06 | Guest reads another vault by changing a URL (IDOR) | Object-level permission check on every vault query, scoped querysets | Authorization matrix: every view × anonymous / guest without access / guest with access / owner | 🔜 v0.3 |
| T-07 | Invite token stolen, guessed, or reused (Spoofing) | Random 256-bit tokens, stored hashed, single use, expire after 72 h, bound to the invited email | Invite tests incl. reuse and expiry | 🔜 v0.3 |
| T-08 | Malicious upload; photo leaks home location (Tampering / Info disclosure) | Allowlisted image types checked by content, size limit, re-encode and strip EXIF, private storage, served only after a permission check | Upload tests with crafted files and GPS-tagged photos | 🔜 v0.5 |
| T-09 | Vulnerable or malicious dependency (Supply chain) | Hash-locked requirements, pip-audit, Dependabot, dependency review on PRs, CodeQL, Actions pinned to commit SHAs | CI jobs `security-scan`, `dependency-review`, `CodeQL` | ✅ v0.1 |
| T-10 | Secret committed to the repo (Info disclosure) | Secrets only from environment, `.env` git-ignored, the app refuses to start without a key, GitHub secret scanning + push protection | `test_app_refuses_to_start_without_a_secret_key`; repo settings | ✅ v0.1 |
| T-11 | Session hijacking (Spoofing) | HTTPS-only, HttpOnly, SameSite cookies; HSTS; 8-hour sessions ending at browser close; new session ID at login | `test_https_protections_are_on_by_default`, `test_session_ends_when_browser_closes` | ✅ v0.1 |
| T-12 | "I didn't do that" (Repudiation) | Audit log of sign-ins, failures, lockouts, MFA and invite events | Audit log tests | 🔜 v0.2 |
| T-13 | Account takeover via password reset (Spoofing) | Time-limited single-use reset tokens, same response whether or not the email exists, MFA still required after reset | Reset tests | 🔜 v0.2 |
| T-14 | Script injection or token theft in CI (Tampering) | Untrusted PR text passed via env vars, `permissions: contents: read` by default, `persist-credentials: false`, CodeQL scans workflows | `.github/workflows/*`, CodeQL `actions` language | ✅ v0.1 |
| T-15 | Unreviewed change reaches production (Tampering) | Protected branches, required checks, PR-only changes linked to a ticket, signed commits and tags, release branches only into `main` | Branch protection, `PR hygiene` workflow, **Verified** badge on every commit ([setup](SDLC.md#commit-signing-one-time-per-machine)) | ✅ v0.1 |
| T-16 | Data loss (Denial of service) | Automated backups and a restore drill on a schedule | Restore drill log | 🔜 v1.0 |

## Accepted risks and open decisions
- **HSTS preload** (`security.W021` silenced): preloading commits the domain to HTTPS for a long time. Decided at launch, when the domain is final (v1.0).
- **Single owner**: there is no second reviewer. Mitigated by required checks, a PR self-review checklist, and every AI-drafted change being reviewed by me before merge (see [AI_GUARDRAILS.md](AI_GUARDRAILS.md)).
