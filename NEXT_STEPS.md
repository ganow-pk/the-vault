# Where we left off

**Last updated:** 2026-12-12 · **develop:** `0.2.0.dev0` · **Latest release:** [v0.1.0](https://github.com/ganow-pk/the-vault/releases/tag/v0.1.0)

> **Decisions are under review.** On 2026-12-12 PK merged this repo's plan with the earlier *PKQA Archive* plan. The project is now **vault-dev** at **pkganow.com**, moving to **Supabase**, built **Tickets box → Portfolio vault → the rest**. The decision log is `HQ/DECISIONS.md` (a draft, kept outside this public repo). **Nothing new gets built until PK approves it**, except the dark-theme hotfix already in progress.

Read this first at the start of every session; update it before the session ends (see [Session checklist](#session-checklist)). GitHub Issues and Milestones are the source of truth for *what*; this file is the source of truth for *where we are* and *how we work*.

## Now
- **In progress:** hotfix **v0.1.1, dark theme** ([#41](https://github.com/ganow-pk/the-vault/issues/41), release [#42](https://github.com/ganow-pk/the-vault/issues/42)) on `hotfix/dark-theme`. Claude's CSS and version commit is done (local, `14a6ab7`); **PK writes `tests/e2e/test_theme.py`** next, then the PR into `main`.
- **Then:** **review `HQ/DECISIONS.md`** (7 open questions; the big one is what serves the pages on top of Supabase: keep Django, or a JS front end).
- **Paused until the review:** #9 and #43–#49 (they assume Django, 5-try lockout, Tickets as a vault). They'll be rewritten or replaced afterwards.
- **Waiting on PK:** merge this session-log PR (it closes #40)

## Milestones ([all](https://github.com/ganow-pk/the-vault/milestones))
Re-cut on 2026-12-12 so version numbers follow build order. **They will be re-cut again after the decision review** (Supabase refactor, then the Tickets box, then the Portfolio vault).

| Milestone | Status |
|---|---|
| v0.1 Foundation | ✅ Released **v0.1.0** on 2026-12-12 (#1–#6) |
| v0.1.1 Hotfix: dark theme | 🔨 Next: #41 dark theme, #42 cut v0.1.1 |
| v0.2 Login throttling and Tickets vault | Planned: #40, #43, #9, #44–#48, #49 |
| v0.3 Secure access | Planned: #7 MFA, #8 passkeys, #10 reset, #11 audit log, #12 error pages |
| v0.4 Vaults and invites | Planned (#13–#16) |
| v0.5 Workshop vault | Planned (#17–#20) |
| v0.6 Kitchen vault | Planned (#21–#24) |
| v0.7 Portfolio vault | Planned (#25–#26) |
| v1.0 Launch | Planned (#27–#33) |

## Next up (in order)
1. **Finish hotfix v0.1.1:** PK's colour test, the PR into `main` (merge commit), a signed tag, the GitHub Release, and the back-merge into `develop` (PK's first merge conflict: keep develop at 0.2.0.dev0). Tickets #41 and #42.
2. **Review `HQ/DECISIONS.md`** and answer its open questions.
3. **Platform:** write a new ADR (Supabase, superseding ADR 0001 Django) and the Django → Supabase refactor tickets; re-cut the milestones; rewrite #9 (3 tries → 30-min lockout) and the session settings (7 days on a trusted device).
4. **Tickets box:** the seven-lane kanban (Backlog | Planning | In progress | Ready for review | QA | Release ready | Done) as a **sensitive box behind an emailed code**. Needs email sending from pkganow.com.
5. **Portfolio vault:** Testing portfolio and Projects boxes; first invite to a recruiter.
6. **Then the rest:** login security, invites and access requests (after login), Workshop, Cooking, other collections, launch.

**Ideas (not ticketed yet):** WIP limits per lane, labels and filters, Jira-style horizontal swimlanes, importing GitHub issues into the board, read-only guest access to a board (with v0.4 invites).

## Done log
- **2026-12-12:** Repo created, public. Plan: 33 tickets, 7 milestones, ROADMAP, threat model, ADRs 0001–0003. Walking skeleton + CI gates (#34). Branch protection and GitHub security features (#3). SSH commit signing on PK's Mac (#35). Playwright e2e harness + **PK's smoke tests** (#36); `e2e` made a required check. **Released v0.1.0:** release PR #37, signed tag, GitHub Release, back-merge #38, bump to 0.2.0.dev0 #39. Milestone v0.1 closed. Then: session log (#40); milestones re-cut for a **dark-theme hotfix (v0.1.1)** and the **Tickets vault** (kanban, in v0.2); tickets #41–#49 filed. Then **decision merge**: PK chose Supabase, the name vault-dev and the domain pkganow.com, the vault (a person's door) + box (subject) model, Tickets → Portfolio first, invite requests after login, 3 tries → 30-min lockout, 7-day trusted sessions, work tickets as an emailed-code sensitive box, and pure black/white for now. Recorded in `HQ/DECISIONS.md` (draft) for review.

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
