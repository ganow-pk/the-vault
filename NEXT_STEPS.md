# Where we left off

**Last updated:** 2026-12-14 · **develop:** `0.3.0.dev0` · **Latest release:** [v0.2.0](https://github.com/ganow-pk/the-vault/releases/tag/v0.2.0)

> **Plan approved 2026-12-12.** vault-dev = **The Vault** at **pkganow.com**, **Django on Supabase** (Supabase hosts the database and file storage; ADR 0004). A person's **vault** (their door) holds **boxes** (one per subject); access is granted box by box; **sensitive boxes** (like Work tickets) ask for an emailed code on every visit. The decision log lives in a private planning repo, outside this public repo.

Read this first at the start of every session; update it before the session ends (see [Session checklist](#session-checklist)). GitHub Issues and Milestones are the source of truth for *what*; this file is the source of truth for *where we are* and *how we work*.

## Now
- **Milestone:** v0.3 Vaults, boxes and emailed codes. v0.2.0 is released.
- **In progress: #13 Vaults and boxes** on branch `feature/13-vaults-and-boxes` (pushed, no PR yet). **All its code and tests are done:** 73 unit tests + 13 browser tests pass, coverage 97%.
  - Claude: models, the access helper, pages, `load_vaults`, unit tests, ADR 0006, the `e2e_vault` fixture, `scripts/pw_vocab.py` (Playwright vocabulary list).
  - PK: smoke test updated for vault doors; `VaultPage` page object; `tests/e2e/test_vault_page.py`, written from a manual test case (steps as comments), each test broken once.
  - **Resume here:** open the **PR for #13** (Closes #13) → CI green → PK merges (Squash and merge, then Confirm).
  - **Then, on Supabase** (one time, with PK): `migrate` (creates the vault tables; RLS is automatic), `load_vaults ../vault-dev-planning/seed/vaults.json`, and **create PK's owner login on Supabase** (`createsuperuser`; Supabase has no users yet).
- **Practice setup on PK's Mac:** the local `db.sqlite3` has a `practice` login (PK set its password) and the same made-up Test vault as the browser tests. Use it with `export DATABASE_URL="sqlite:///$PWD/db.sqlite3"` in a terminal tab before `runserver`, and `playwright codegen http://127.0.0.1:8000/accounts/login/`.
- **How PK learns best:** manual test case first, then record with codegen, then a draft, then the page object, then the test. Do each page twice for repetition. Vocabulary reference: `.venv/bin/python scripts/pw_vocab.py [word]`.
- **On Supabase (project `vault-dev`, region `us-east-2`, East US / Ohio):** Data API **off**; Django logs in as **`vault_app`** (least privilege); 10 tables migrated, **RLS on every one**, 0 privileges for the public roles; private Storage bucket `vault-uploads`.
- **On PK's Mac:** PostgreSQL 17 (Homebrew) for the tests; `.env` holds `DATABASE_URL` (vault_app) and `DJANGO_TEST_DATABASE_URL` (local). The `postgres` admin password lives only in Apple Passwords.
- **PK to-do:** copy the recovery codes (Supabase, GitHub, Porkbun) to the encrypted USB once it arrives (due 2026-12-15).

## Milestones ([all](https://github.com/ganow-pk/the-vault/milestones))
Re-cut 2026-12-12 to the approved build order.

| Milestone | Tickets |
|---|---|
| v0.1 Foundation | ✅ Released **v0.1.0** on 2026-12-12 (#1–#6) |
| v0.1.1 Hotfix: dark theme | ✅ Released **v0.1.1** on 2026-12-14 (#41, #42) |
| v0.2 Move to Supabase | ✅ Released **v0.2.0** on 2026-12-14 (#40, #43, #49, #51, #52, #65) |
| v0.3 Vaults, boxes and emailed codes | #13 vaults + boxes, #15 per-box access, #53 sensitive-box codes, #54 email from pkganow.com, #16 access test matrix, #57 release |
| v0.4 Tickets box | #44 board with seven lanes, #45 create/edit, #46 move + history, #47 drag-and-drop, #48 PK's e2e tests, #58 release |
| v0.5 Portfolio vault | #25 case studies, #26 documents, #14 invites, #59 release |
| v0.6 Login security and access requests | #9 3-try lockout, #55 Remember this device, #7 MFA, #8 passkeys, #10 reset, #11 audit log, #12 error pages, #56 access requests |
| v0.7 Projects box (Workshop) | #17–#20 |
| v0.8 Cooking box | #21–#24 |
| v1.0 Launch | #27 app host, #28 deploys, #29 ZAP, #30 backups, #31 monitoring, #32 hardening, #33 Django 6.2 LTS |

## Next up (in order)
1. **Merge #70's PR** (checklist fixes: push the tag before the release page, the two-click merge, separate Title/Description, the banner fallback).
2. **v0.3 Vaults, boxes and emailed codes:** start with **#13**, the vault (a person's door) + box model and ADR 0006. Then per-box access (#15), email from pkganow.com (#54: PK creates the email-service account and sets the DNS records at Porkbun), sensitive-box codes (#53), the access test matrix (#16), and release v0.3.0 (#57) from docs/RELEASE_CHECKLIST.md.
3. **v0.4 Tickets box** (#44–#48), then **v0.5 Portfolio vault** (#25, #26, #14). Then v0.6 login security, v0.7 Projects box, v0.8 Cooking box, v1.0 launch.

**Heads-up:** the first real recruiter invite (v0.5) needs the site to be **live**, which needs the app host and deploys (#27, #28) and the login-security work (v0.6). Either invite after v1.0, or pull a small "go live" step forward after v0.5. To decide when we get there.

**Ideas (not ticketed yet):** WIP limits per lane, labels and filters, Jira-style horizontal swimlanes, importing GitHub issues into the board, read-only guest access to a board (with v0.4 invites).

## Done log
- **2026-12-14:** Merged the session log (#50) and ADR 0004 (#60); learned "Update branch" (a PR falls behind when another merges first). **Released v0.1.1** (dark-theme hotfix): PK's colour test (with a URL guard against false passes), hotfix PR #61 into `main`, signed tag, release page. **PK's first merge conflict**, resolved by hand in the back-merge (#62); the local gate caught a stray blank line before CI did. **Supabase connected and locked down** (#52): session pooler over SSL, Data API off, `vault_app` login created with `create_app_role` (SCRAM-hashed locally), tables migrated with RLS on every one, private bucket created; tests fenced off from the real database; local PostgreSQL 17 for tests. Lesson: a check script once printed part of a password that broke URL parsing. The password was reset, and checks now print nothing unless the string parses. Merged #63 (CI's own Postgres gave the same result as local: 47 passed, 95.13%); #43 roadmap docs PR opened. Roadmap docs merged (#64). Release checklist added (#65/#66). **Released v0.2.0** (PK, from the checklist in #49): release PR #67, the signed tag on `fa80533`, release page, back-merge #68, bump to 0.3.0.dev0 #69; all 11 commits verified. Traps hit and fixed: the release page was created before the tag push, so GitHub made an unsigned tag on develop (replaced with PK's signed tag; page recreated); the merge needed a second confirm click; PR titles picked up the description (tidied). Checklist fixes ticketed (#70). Then (2026-12-14/16): checklist fixes merged (#71); started **v0.3 with #13**: decided box access is a tick per box and the real seed list stays private; built vaults and boxes. PK fixed IntelliJ (the project interpreter was Python 3.9 → `.venv`, and IntelliJ's Power Save Mode had switched off suggestions), learned a new way in (manual test → codegen → draft → page object → test), and wrote the vault page tests.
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
