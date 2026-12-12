# Where we left off

**Last updated:** 2026-12-12 · **develop:** `0.2.0.dev0` · **Latest release:** [v0.1.0](https://github.com/ganow-pk/the-vault/releases/tag/v0.1.0)

Read this first at the start of every session; update it before the session ends (see [Session checklist](#session-checklist)). GitHub Issues and Milestones are the source of truth for *what*; this file is the source of truth for *where we are* and *how we work*.

## Now
- **Doing first:** hotfix **v0.1.1, dark theme** ([#41](https://github.com/ganow-pk/the-vault/issues/41), release [#42](https://github.com/ganow-pk/the-vault/issues/42)). Branch `hotfix/dark-theme` from `main`. Claude writes the CSS; **PK writes the e2e colour check**.
- **Then:** v0.2: roadmap docs (#43) → **#9 login throttling** → the **Tickets vault** (#44–#48) → release v0.2.0 (#49)
- **Waiting on PK:** merge the session-log PR (it closes #40) before the hotfix starts

## Milestones ([all](https://github.com/ganow-pk/the-vault/milestones))
Re-cut on 2026-12-12 so version numbers follow build order.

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
1. **#41 Dark theme (hotfix)**: black background, white text, 125% size on every page. Then **#42** cuts v0.1.1: signed tag, release, back-merge (PK's first merge conflict: keep develop at 0.2.0.dev0).
2. **#43 Roadmap docs** for the new milestone numbers.
3. **#9 Login throttling** (P1): django-axes, 5 failures in 15 min per username+IP locks for 30 min. PK writes the boundary-value browser tests.
4. **Tickets vault**, a Jira-style kanban with lanes **Backlog | Planning | In progress | Ready for review | QA | Release ready | Done**:
   #44 board with seven lanes → #45 create/edit → #46 move + history (no-JS fallback) → #47 drag-and-drop → #48 PK's e2e tests.
   Decided: own tickets (no GitHub sync), free movement with every move logged, drag-and-drop with a no-JS fallback.
5. **#49 Release v0.2.0**.

**Ideas (not ticketed yet):** WIP limits per lane, labels and filters, Jira-style horizontal swimlanes, importing GitHub issues into the board, read-only guest access to a board (with v0.4 invites).

## Done log
- **2026-12-12:** Repo created, public. Plan: 33 tickets, 7 milestones, ROADMAP, threat model, ADRs 0001–0003. Walking skeleton + CI gates (#34). Branch protection and GitHub security features (#3). SSH commit signing on PK's Mac (#35). Playwright e2e harness + **PK's smoke tests** (#36); `e2e` made a required check. **Released v0.1.0:** release PR #37, signed tag, GitHub Release, back-merge #38, bump to 0.2.0.dev0 #39. Milestone v0.1 closed. Then: session log (#40); milestones re-cut for a **dark-theme hotfix (v0.1.1)** and the **Tickets vault** (kanban, in v0.2); tickets #41–#49 filed.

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
