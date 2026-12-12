# Where we left off

**Last updated:** 2026-12-12 · **develop:** `0.2.0.dev0` · **Latest release:** [v0.1.0](https://github.com/ganow-pk/the-vault/releases/tag/v0.1.0)

> **Plan approved 2026-12-12.** vault-dev = **The Vault** at **pkganow.com**, **Django on Supabase** (Supabase hosts the database and file storage; ADR 0004). A person's **vault** (their door) holds **boxes** (one per subject); access is granted box by box; **sensitive boxes** (like Work tickets) ask for an emailed code on every visit. The decision log lives in a private planning repo, outside this public repo.

Read this first at the start of every session; update it before the session ends (see [Session checklist](#session-checklist)). GitHub Issues and Milestones are the source of truth for *what*; this file is the source of truth for *where we are* and *how we work*.

## Now
- **In progress:** hotfix **v0.1.1, dark theme** ([#41](https://github.com/ganow-pk/the-vault/issues/41), release [#42](https://github.com/ganow-pk/the-vault/issues/42)) on `hotfix/dark-theme`. Claude's CSS and version commit is done (local, `14a6ab7`); **PK writes `tests/e2e/test_theme.py`** next, then the PR into `main`.
- **Open PRs for PK to review:** this session log (closes #40), ADR 0004 (#60, closes #51)
- **Next milestone:** v0.2 Move to Supabase. #52 starts with **PK creating the Supabase account and project**.

## Milestones ([all](https://github.com/ganow-pk/the-vault/milestones))
Re-cut 2026-12-12 to the approved build order.

| Milestone | Tickets |
|---|---|
| v0.1 Foundation | ✅ Released **v0.1.0** on 2026-12-12 (#1–#6) |
| v0.1.1 Hotfix: dark theme | 🔨 #41 dark theme, #42 cut v0.1.1 |
| v0.2 Move to Supabase | #40 session log, #51 ADR 0004, #52 move DB + storage, #43 roadmap docs, #49 release |
| v0.3 Vaults, boxes and emailed codes | #13 vaults + boxes, #15 per-box access, #53 sensitive-box codes, #54 email from pkganow.com, #16 access test matrix, #57 release |
| v0.4 Tickets box | #44 board with seven lanes, #45 create/edit, #46 move + history, #47 drag-and-drop, #48 PK's e2e tests, #58 release |
| v0.5 Portfolio vault | #25 case studies, #26 documents, #14 invites, #59 release |
| v0.6 Login security and access requests | #9 3-try lockout, #55 Remember this device, #7 MFA, #8 passkeys, #10 reset, #11 audit log, #12 error pages, #56 access requests |
| v0.7 Projects box (Workshop) | #17–#20 |
| v0.8 Cooking box | #21–#24 |
| v1.0 Launch | #27 app host, #28 deploys, #29 ZAP, #30 backups, #31 monitoring, #32 hardening, #33 Django 6.2 LTS |

## Next up (in order)
1. **Finish hotfix v0.1.1:** PK's colour test, the PR into `main` (merge commit), a signed tag, the GitHub Release, and the back-merge (PK's first merge conflict: keep develop at 0.2.0.dev0). Tickets #41 and #42.
2. **v0.2 Move to Supabase:** merge ADR 0004 (#60) → **PK creates the Supabase account and project** → #52 (DATABASE_URL over SSL, Data API off, RLS on with no public policies, a private Storage bucket, CI on PostgreSQL) → #43 roadmap docs → release v0.2.0.
3. **v0.3 Vaults, boxes and emailed codes:** the vault + box model (#13), per-box access (#15), email from pkganow.com (#54, PK sets the DNS records), sensitive-box codes (#53), the access test matrix (#16).
4. **v0.4 Tickets box** (#44–#48), then **v0.5 Portfolio vault** (#25, #26, #14).
5. **Then:** login security (v0.6), Projects box (v0.7), Cooking box (v0.8), launch (v1.0).

**Heads-up:** the first real recruiter invite (v0.5) needs the site to be **live**, which needs the app host and deploys (#27, #28) and the login-security work (v0.6). Either invite after v1.0, or pull a small "go live" step forward after v0.5. To decide when we get there.

**Ideas (not ticketed yet):** WIP limits per lane, labels and filters, Jira-style horizontal swimlanes, importing GitHub issues into the board, read-only guest access to a board (with v0.4 invites).

## Done log
- **2026-12-12:** Repo created, public. Plan: 33 tickets, 7 milestones, ROADMAP, threat model, ADRs 0001–0003. Walking skeleton + CI gates (#34). Branch protection and GitHub security features (#3). SSH commit signing on PK's Mac (#35). Playwright e2e harness + **PK's smoke tests** (#36); `e2e` made a required check. **Released v0.1.0:** release PR #37, signed tag, GitHub Release, back-merge #38, bump to 0.2.0.dev0 #39. Milestone v0.1 closed. Then: session log (#40); milestones re-cut for a **dark-theme hotfix (v0.1.1)** and the **Tickets vault** (kanban, in v0.2); tickets #41–#49 filed. Then **decision merge**: PK chose Supabase, the name vault-dev and the domain pkganow.com, the vault (a person's door) + box (subject) model, Tickets → Portfolio first, invite requests after login, 3 tries → 30-min lockout, 7-day trusted sessions, work tickets as an emailed-code sensitive box, and pure black/white for now. PK reviewed and **approved** it the same day: Django on Supabase; the site name is The Vault; per-box access with emailed codes only for sensitive boxes; move to Supabase before the Tickets box; a "Remember this device" checkbox. The decision log moved to a private planning repo; ADR 0004 written (#60); paused tickets edited in place, new tickets #51–#59, milestones re-cut.

## How we work
- **Every change** follows [docs/SDLC.md](docs/SDLC.md): ticket → `feature/<n>-<slug>` → PR with `Closes #n` and a CHANGELOG line → all required checks green → **PK reviews and merges**. Squash into `develop`; merge commits for releases and back-merges ([docs/RELEASING.md](docs/RELEASING.md)).
- **Claude builds the plumbing; PK writes the tests that show QA skill** (page objects, browser tests, boundary cases), with step-by-step walkthroughs written in plain English.
- **Break it once:** every new test is broken on purpose and seen to fail before it counts.
- **Nothing is committed, pushed, merged, or posted** without PK's go-ahead.
- **WIP limit:** at most 2 tickets in progress.
- **Releases:** one per milestone, cut with the checklist in docs/RELEASING.md.

## Session checklist
**Start**
```bash
cd ~/IdeaProjects/the-vault && git switch develop && git pull
gh pr list -R ganow-pk/the-vault        # anything waiting for review?
```
Read **Now** above, then continue the "Working on" ticket.

**End**: update **Now**, **Next up**, and the **Done log** in this file, in the same PR as the ticket being worked on. If the work isn't ready for a PR, commit it to the ticket's branch and push, so nothing lives only on the laptop.

## Handy commands
```bash
scripts/check.sh                          # every CI gate locally
scripts/e2e.sh --headed --slowmo 500      # watch the browser tests
.venv/bin/pytest tests/test_versioning.py --no-cov -q
python manage.py runserver                # local site (log in with your local superuser)
.venv/bin/playwright codegen http://127.0.0.1:8000   # record clicks for locators (server must be running)
```
