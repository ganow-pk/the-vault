<!--
Release checklist TEMPLATE. Don't tick boxes here: before each release, Claude copies this
into the release ticket with every {{PLACEHOLDER}} filled in, and PK ticks the boxes there.
Placeholders: VERSION (0.2.0), MINOR (0.2), NEXT_DEV (0.3.0.dev0), NEXT_VERSION (0.3.0),
TICKET (release ticket number), TITLE (milestone theme), MILESTONE (full milestone name), DATE.
-->
# Release checklist: v{{VERSION}} ({{TITLE}})

**How to use it:** work top to bottom. Copy **one grey block at a time** into the IntelliJ terminal (in `~/IdeaProjects/the-vault`), compare what you see with **Expect**, then tick the box. If you see something different, **stop and ask**. Nothing here is a race.

**Who does it:** 🧑 you · 🔘 a button on GitHub · 🤖 Claude (or you, if you'd like the practice)

## 0. Before you start
- [ ] 🧑 Every other ticket in **{{MILESTONE}}** is closed ([Milestones](https://github.com/ganow-pk/the-vault/milestones))
- [ ] 🧑 `develop` is green ([Actions, develop](https://github.com/ganow-pk/the-vault/actions?query=branch%3Adevelop))

## 1. Cut the release branch
- [ ] 🧑 Make a branch for this release, starting from the latest `develop`:
  ```
  git switch develop
  git pull
  git switch -c release/v{{MINOR}}
  ```
  **Expect:** `Switched to a new branch 'release/v{{MINOR}}'`

## 2. Stamp the version (3 small edits)
- [ ] 🧑 `config/__init__.py`: change `__version__ = "{{VERSION}}.dev0"` to `__version__ = "{{VERSION}}"`
- [ ] 🧑 `pyproject.toml`: change `version = "{{VERSION}}.dev0"` to `version = "{{VERSION}}"`
- [ ] 🧑 `CHANGELOG.md` (switch to **Editor** mode, not Preview): change `## [Unreleased]` to `## [{{VERSION}}] - {{DATE}}`
- [ ] 🧑 Check that the three edits agree:
  ```
  .venv/bin/pytest tests/test_versioning.py --no-cov -q
  ```
  **Expect:** `4 passed` (if it fails, the three edits don't match yet: read the message)
- [ ] 🧑 Run every gate:
  ```
  scripts/check.sh
  ```
  **Expect:** `All gates passed.`

## 3. Commit and push the release branch
- [ ] 🧑 Save the three files as one signed commit, and send it to GitHub:
  ```
  git add config/__init__.py pyproject.toml CHANGELOG.md
  git commit -m "Release v{{VERSION}}" -m "Refs #{{TICKET}}"
  git push -u origin release/v{{MINOR}}
  ```
  **Expect:** `* [new branch]  release/v{{MINOR}} -> release/v{{MINOR}}`

## 4. Release PR: `release/v{{MINOR}}` → `main`
- [ ] 🔘 On the repo page, a yellow banner says *release/v{{MINOR}} had recent pushes*. Click **Compare & pull request**.
  - Set **base: `main`** (⚠️ not `develop`) ← **compare: `release/v{{MINOR}}`**
  - Title: `Release v{{VERSION}}: {{TITLE}}` · Description: `Refs #{{TICKET}}` plus the milestone's tickets
  - Click **Create pull request**
- [ ] 🧑 Wait for every check to turn ✅. `release-source` is the one that proves this is a release branch.
- [ ] 🔘 Click the **▾ arrow** next to the green button → **Create a merge commit** → **Merge pull request** → **Confirm merge**. (⚠️ Not squash: `main` and `develop` must keep the same history.)

## 5. The signed tag
- [ ] 🧑 Get the merged `main`:
  ```
  git switch main
  git pull
  git log --oneline -1
  ```
  **Expect:** `Merge pull request #… from ganow-pk/release/v{{MINOR}}`
- [ ] 🧑 Tag it, and check your signature:
  ```
  git tag -s v{{VERSION}} -m "v{{VERSION}}: {{TITLE}}"
  git tag -v v{{VERSION}}
  ```
  **Expect:** `Good "git" signature for ganow.pk@outlook.com`
- [ ] 🧑 Send the tag to GitHub:
  ```
  git push origin v{{VERSION}}
  ```
  **Expect:** `* [new tag]  v{{VERSION}} -> v{{VERSION}}`

## 6. The GitHub Release page
- [ ] 🔘 Repo → **Releases** (right-hand side) → **Draft a new release** → **Choose a tag:** `v{{VERSION}}` → Title: `v{{VERSION}}: {{TITLE}}` → paste the `[{{VERSION}}]` section of `CHANGELOG.md` → tick **Set as the latest release** → **Publish release**.
  *(Or ask 🤖, who adds the ticket list and a signature note.)*

## 7. Back-merge `main` → `develop`
- [ ] 🔘 **Pull requests → New pull request** → **base: `develop`** ← **compare: `main`** → **Create pull request**. Title: `Back-merge main into develop after v{{VERSION}}` · Description: `Refs #{{TICKET}}`
  - If GitHub says **"Can't automatically merge"**, that's a conflict: ask 🤖 (or follow "Back-merge conflicts" in docs/RELEASING.md).
- [ ] 🧑 Wait for every check to turn ✅.
- [ ] 🔘 **▾ arrow → Create a merge commit → Merge pull request → Confirm merge**

## 8. Start the next version on `develop`
- [ ] 🧑 Make the bump branch from the merged `develop`:
  ```
  git switch develop
  git pull
  git switch -c feature/{{TICKET}}-bump-{{NEXT_DEV}}
  ```
- [ ] 🧑 `config/__init__.py` and `pyproject.toml`: change `{{VERSION}}` to `{{NEXT_DEV}}`
- [ ] 🧑 `CHANGELOG.md`: directly **above** `## [{{VERSION}}] - {{DATE}}`, add `## [Unreleased]` followed by one empty line
- [ ] 🧑 Check, then run every gate:
  ```
  .venv/bin/pytest tests/test_versioning.py --no-cov -q
  scripts/check.sh
  ```
  **Expect:** `4 passed`, then `All gates passed.`
- [ ] 🧑 Commit and push:
  ```
  git add config/__init__.py pyproject.toml CHANGELOG.md
  git commit -m "Start v{{NEXT_VERSION}} development" -m "Closes #{{TICKET}}"
  git push -u origin feature/{{TICKET}}-bump-{{NEXT_DEV}}
  ```
- [ ] 🔘 **Compare & pull request** → base **`develop`** → label **`skip-changelog`** → **Create pull request**. When it's ✅, click **Squash and merge**. This closes #{{TICKET}} by itself, because it's a PR into `develop`.

## 9. Close out
- [ ] 🤖/🔘 Close by hand any ticket from this milestone that's still open (PRs into `main` never auto-close tickets)
- [ ] 🤖/🔘 **Milestones → {{MILESTONE}} → Close**
- [ ] 🧑 Tidy up your local branches:
  ```
  git switch develop
  git pull
  git branch -D release/v{{MINOR}} feature/{{TICKET}}-bump-{{NEXT_DEV}}
  ```
- [ ] 🤖 Sync the record: `NEXT_STEPS.md`, the `vault-dev-planning/DECISIONS.md` change log, memory

## Which merge button, when
| PR | Into | Button |
|---|---|---|
| Feature, bugfix, docs, version bump | `develop` | **Squash and merge** |
| Release (`release/vX.Y`) | `main` | **▾ Create a merge commit** |
| Hotfix (`hotfix/…`) | `main` | **▾ Create a merge commit** |
| Back-merge (`main` or `backmerge/…`) | `develop` | **▾ Create a merge commit** |
| Any PR that says *"This branch is out-of-date"* | | **Update branch**, then wait for the checks again |

Rebase-merging is switched off, and force-pushing is blocked.

## What you'll see, and what it means
- **"Your branch is up to date with 'origin/…'"** means "up to date with the *last download*". Run `git pull` anyway.
- **"Verified" on a commit or tag:** it was signed with your SSH key (or with GitHub's key, for merges made on github.com).
- **`Closes #N`** only closes a ticket when its PR merges into **`develop`**.
- **A PR is "behind"** after another PR merges first. That's normal: click **Update branch**.
