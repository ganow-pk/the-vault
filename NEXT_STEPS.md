# Where we left off

**Last updated:** 2026-12-16 · **develop:** `0.3.0.dev0` · **Latest release:** [v0.2.0](https://github.com/ganow-pk/the-vault/releases/tag/v0.2.0)

> **Plan approved 2026-12-12.** vault-dev = **The Vault** at **pkganow.com**, **Django on Supabase** (Supabase hosts the database and file storage; ADR 0004). A person's **vault** (their door) holds **boxes** (one per subject); access is granted box by box; **sensitive boxes** (like Work tickets) ask for an emailed code on every visit. The decision log lives in a private planning repo, outside this public repo.

Read this first at the start of every session; update it before the session ends (see [Session checklist](#session-checklist)). GitHub Issues and Milestones are the source of truth for *what*; this file is the source of truth for *where we are* and *how we work*.

## Now
- **Milestone:** v0.3 Vaults, boxes and emailed codes. v0.2.0 is released.
- **Ticket names (new 2026-12-16):** every issue title starts with a VAU key, e.g. `VAU-015 - ...` (see [How we work](#how-we-work)). **Next regular ticket: VAU-059.** GitHub `#numbers` still work in links and `Closes #N`.
- **Done: #13 (VAU-013) Vaults and boxes** (PR #72). On Supabase, one time, with PK: the vault tables migrated (14 tables, **RLS on every one**), the private seed list loaded (no ticks yet, so nobody sees anything), and PK's owner login created.
- **In progress: #53 (VAU-046) Sensitive-box codes** on `feature/53-sensitive-box-codes`. Decided with PK 2026-12-30 (ADR 0009): a "Send me a code" button (the owner is asked too), 6 digits, once, 5 minutes, stored as a keyed hash; 1 request a minute and 5 an hour; 3 wrong tries (counted across codes) lock the box for 30 minutes; open until 30 minutes idle, 8 hours at most, or logout; one code opens the box in every vault it sits in. Claude built the plumbing and 38 unit tests (each rule broken once on purpose). **Next: PK's browser tests** (codes print in the runserver terminal on PK's Mac; e2e reads them from the test outbox). New tables `vaults_boxcode`, `vaults_boxcoderequest`, `vaults_boxlock` (migration 0004): **`migrate` on Supabase after merge**.
  - **Later (after v1.0):** "separate boxes", one per vault, each with its own key. Planned privately with PK; to be filed as an epic.
- **Done: #54 (VAU-047) Email from pkganow.com** (PR #86, merged 2026-12-24). Resend (ADR 0008) over SMTP with Django 6.1's MAILERS; sending as no-reply@mail.pkganow.com. DNS at Porkbun: DKIM, two SPF CNAMEs, DMARC `p=reject`, and the parking wildcard removed. PK sent a real test email: it landed in the inbox, and **SPF, DKIM and DMARC all PASS** (Gmail read `p=REJECT sp=REJECT`). Tests never send; `check --deploy` fails without a key (`vault.E002`); threat model T-22 to T-24. New: `manage.py send_test_email <address>`, `scripts/set_secret.sh <NAME>`.
- **Done: #15 (VAU-015) Who sees what** (PR #83, merged 2026-12-24). The page follows **PK's layout**: USERS down the side, VAULTS across the top (a vault tick), and below, the clicked person's BOXES with a Permission tick each. A box opens only when its vault and the box are both ticked (new table `VaultAccess`). Owner-only (404 for everyone else), threat model T-21, 43 unit tests, and **PK's 3 browser tests** (page objects + tests from PK's own recording, each broken once on purpose; one break found a gap, which PK closed). On Supabase: `migrate` run by PK (vaults 0002 + 0003): **15 tables, RLS on every one**, 0 grants to anon/authenticated, no ticks yet.
  - PK's permission matrix (six roles, one untouchable Super Admin) is recorded in #78 for the epic meeting.
  - **Later:** VAU-056 (#79), a phone layout for this page (each user's vaults listed underneath them).
- **User Permissions epic: VAU-055 (#73)** with five tickets (#74–#78: copy a box to another vault, manage another person's access, the "(shared)" label, SFW/NSFW ratings, the permission-model ADR). **Collecting only.** Permission ideas that come up get triaged ("fix now, or an enhancement?"), and enhancements become tickets in the epic. PK holds an epic meeting before anything in it is built.
- **Practice setup on PK's Mac:** the local `db.sqlite3` has an owner login, a `practice` login, the made-up Test vault, the real vault list, and made-up people (`test-friend`, `test-mom`, `test-teen`, `test-child`, all with passwords PK set). **Use `scripts/practice.sh <command>`** (e.g. `scripts/practice.sh runserver`, `scripts/practice.sh changepassword test-mom`): it always uses the practice database and prints which file it's using. No `export` line needed. (Long pasted lines kept getting split; a cut-off `export` once pointed Django at an empty in-memory database.)
- **How PK learns best:** show the page → record with codegen → manual test case → draft → page object → test. Do each page twice for repetition. Vocabulary reference: `.venv/bin/python scripts/pw_vocab.py [word]`.
- **On Supabase (project `vault-dev`, region `us-east-2`, East US / Ohio):** Data API **off**; Django logs in as **`vault_app`** (least privilege); 14 tables, **RLS on every one**, 0 privileges for the public roles; private Storage bucket `vault-uploads`.
- **On PK's Mac:** PostgreSQL 17 (Homebrew) for the tests; `.env` holds `DATABASE_URL` (vault_app) and `DJANGO_TEST_DATABASE_URL` (local). The `postgres` admin password lives only in Apple Passwords.
- **PK to-do:** copy the recovery codes (Supabase, GitHub, Porkbun) to the encrypted USB.

## Milestones ([all](https://github.com/ganow-pk/the-vault/milestones))
Re-cut 2026-12-12 to the approved build order.

| Milestone | Tickets |
|---|---|
| v0.1 Foundation | ✅ Released **v0.1.0** on 2026-12-12 (#1–#6) |
| v0.1.1 Hotfix: dark theme | ✅ Released **v0.1.1** on 2026-12-14 (#41, #42) |
| v0.2 Move to Supabase | ✅ Released **v0.2.0** on 2026-12-14 (#40, #43, #49, #51, #52, #65) |
| v0.3 Vaults, boxes and emailed codes | #13 vaults + boxes (done), #15 per-box access (done), #53 sensitive-box codes, #54 email from pkganow.com (done), #16 access test matrix, #57 release |
| v0.4 Tickets box | #44 board with seven lanes, #45 create/edit, #46 move + history, #47 drag-and-drop, #48 PK's e2e tests, #58 release |
| v0.5 Portfolio vault | #25 case studies, #26 documents, #14 invites, #59 release |
| v0.6 Login security and access requests | #9 3-try lockout, #55 Remember this device, #7 MFA, #8 passkeys, #10 reset, #11 audit log, #12 error pages, #56 access requests |
| v0.7 Projects box (Workshop) | #17–#20 |
| v0.8 Cooking box | #21–#24 |
| v1.0 Launch | #27 app host, #28 deploys, #29 ZAP, #30 backups, #31 monitoring, #32 hardening, #33 Django 6.2 LTS |

## Next up (in order)
1. **The rest of v0.3:** sensitive-box codes (#53, in progress), the access test matrix (#16), and release v0.3.0 (#57) from docs/RELEASE_CHECKLIST.md.
2. **User Permissions epic meeting** (VAU-055, #73), when PK chooses: answer the open questions, write acceptance criteria, set the order and milestones.
3. **v0.4 Tickets box** (#44–#48), then **v0.5 Portfolio vault** (#25, #26, #14). Then v0.6 login security, v0.7 Projects box, v0.8 Cooking box, v1.0 launch.

**Heads-up:** the first real recruiter invite (v0.5) needs the site to be **live**, which needs the app host and deploys (#27, #28) and the login-security work (v0.6). Either invite after v1.0, or pull a small "go live" step forward after v0.5. To decide when we get there.

**Ideas (not ticketed yet):** WIP limits per lane, labels and filters, Jira-style horizontal swimlanes, importing GitHub issues into the board, read-only guest access to a board (with v0.4 invites).

## Done log
- **2026-12-30:** **#53 decided** with PK (8 questions, ADR 0009) and built: code tables, `vaults/codes.py`, the locked-box page, 38 unit tests; 170 unit + 17 e2e green.
- **2026-12-24 (end):** **Dependabot cleanup:** ruff 0.17.8 merged (#82). The two CodeQL bumps (#80, #81) each moved only half of the CodeQL action, so CodeQL failed; replaced by VAU-058 (#87, PR #88): both steps pinned to v4.39.7 together and grouped in Dependabot so they always move as a pair. Lesson: on a Dependabot PR use `@dependabot rebase` or Update branch, never both.
- **2026-12-24 (later):** **#54 email:** PK approved Resend; created the account (2FA), verified mail.pkganow.com, added four DNS records at Porkbun record by record, set DMARC to reject, and removed the parking wildcard. The key went into `.env` with hidden input (`scripts/set_secret.sh`). Built on Django 6.1 MAILERS after spotting the old `EMAIL_*` settings are deprecated. PK's real test email passed SPF, DKIM and DMARC.
- **2026-12-24:** **#15 merged** (PR #83, squash). Over 12-17 to 12-24 PK filled in the page objects and wrote the 3 browser tests for Who sees what, broke each once (wrong login, Save skipped, wrong box, extra box, a teen made an owner), and closed the one gap the breaks found. New blanks layout that worked for PK: the left side of each `=` written, PK fills only the right side. CI green (118 unit, 17 e2e). PK ran `migrate` on Supabase: 15 tables, RLS on all, nothing granted to the public roles.
- **2026-12-16:** **#13 merged** (PR #72). Supabase set up for vaults: migrated (14 tables, RLS on all), the private seed list loaded, PK's owner login created. Started **#15 Who sees what** (Claude's first version; PK recorded it with codegen and found two design improvements: a vault renamed, and a redesign of the page, which PK is drawing). Real vault names in the public docs replaced with made-up ones. **Ticket names:** all 54 issues renamed `VAU-001` … `VAU-054` in creation order. Filed the **User Permissions epic** (VAU-055, #73) with five sub-issue tickets (#74–#78) and new labels (`type: epic/story/task/subtask`, `area: permissions`).
- **2026-12-14:** Merged the session log (#50) and ADR 0004 (#60); learned "Update branch" (a PR falls behind when another merges first). **Released v0.1.1** (dark-theme hotfix): PK's colour test (with a URL guard against false passes), hotfix PR #61 into `main`, signed tag, release page. **PK's first merge conflict**, resolved by hand in the back-merge (#62); the local gate caught a stray blank line before CI did. **Supabase connected and locked down** (#52): session pooler over SSL, Data API off, `vault_app` login created with `create_app_role` (SCRAM-hashed locally), tables migrated with RLS on every one, private bucket created; tests fenced off from the real database; local PostgreSQL 17 for tests. Lesson: a check script once printed part of a password that broke URL parsing. The password was reset, and checks now print nothing unless the string parses. Merged #63 (CI's own Postgres gave the same result as local: 47 passed, 95.13%); #43 roadmap docs PR opened. Roadmap docs merged (#64). Release checklist added (#65/#66). **Released v0.2.0** (PK, from the checklist in #49): release PR #67, the signed tag on `fa80533`, release page, back-merge #68, bump to 0.3.0.dev0 #69; all 11 commits verified. Traps hit and fixed: the release page was created before the tag push, so GitHub made an unsigned tag on develop (replaced with PK's signed tag; page recreated); the merge needed a second confirm click; PR titles picked up the description (tidied). Checklist fixes ticketed (#70). Then (2026-12-14/16): checklist fixes merged (#71); started **v0.3 with #13**: decided box access is a tick per box and the real seed list stays private; built vaults and boxes. PK fixed IntelliJ (the project interpreter was Python 3.9 → `.venv`, and IntelliJ's Power Save Mode had switched off suggestions), learned a new way in (manual test → codegen → draft → page object → test), and wrote the vault page tests.
- **2026-12-12:** Repo created, public. Plan: 33 tickets, 7 milestones, ROADMAP, threat model, ADRs 0001–0003. Walking skeleton + CI gates (#34). Branch protection and GitHub security features (#3). SSH commit signing on PK's Mac (#35). Playwright e2e harness + **PK's smoke tests** (#36); `e2e` made a required check. **Released v0.1.0:** release PR #37, signed tag, GitHub Release, back-merge #38, bump to 0.2.0.dev0 #39. Milestone v0.1 closed. Then: session log (#40); milestones re-cut for a **dark-theme hotfix (v0.1.1)** and the **Tickets vault** (kanban, in v0.2); tickets #41–#49 filed. Then **decision merge**: PK chose Supabase, the name vault-dev and the domain pkganow.com, the vault (a person's door) + box (subject) model, Tickets → Portfolio first, invite requests after login, 3 tries → 30-min lockout, 7-day trusted sessions, work tickets as an emailed-code sensitive box, and pure black/white for now. PK reviewed and **approved** it the same day: Django on Supabase; the site name is The Vault; per-box access with emailed codes only for sensitive boxes; move to Supabase before the Tickets box; a "Remember this device" checkbox. The decision log moved to a private planning repo; ADR 0004 written (#60); paused tickets edited in place, new tickets #51–#59, milestones re-cut.

## How we work
- **Every change** follows [docs/SDLC.md](docs/SDLC.md): ticket → `feature/<n>-<slug>` → PR with `Closes #n` and a CHANGELOG line → all required checks green → **PK reviews and merges**. Squash into `develop`; merge commits for releases and back-merges ([docs/RELEASING.md](docs/RELEASING.md)).
- **Claude builds the plumbing; PK writes the tests that show QA skill** (page objects, browser tests, boundary cases), with step-by-step walkthroughs written in plain English.
- **Break it once:** every new test is broken on purpose and seen to fail before it counts.
- **Nothing is committed, pushed, merged, or posted** without PK's go-ahead.
- **WIP limit:** at most 2 tickets in progress.
- **Ticket names:** every issue title starts with a VAU key. Regular: `VAU-### - <title>`, numbered in creation order. Epic: `VAU-###-Epic - <Area> - <title>`. In an epic: `VAU-<epic>-<seq>-<Type> - <Area> - <title>`, filed as a sub-issue with a `type:` label. The issue templates start the title as `VAU-### - `, so replace `###` with the next number. Branches and `Closes #N` keep using the GitHub number.
- **Permissions triage:** a permission idea that comes up mid-work gets one question: fix now, or an enhancement? Enhancements become tickets in the User Permissions epic (#73).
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
