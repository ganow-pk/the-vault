# Releasing

Flow: `feature/*` --PR--> `develop` --> `release/vX.Y` --PR--> `main` --> signed tag `vX.Y.Z` + GitHub Release --> merge `main` back into `develop` --> bump `develop` to the next `.dev0`.
`hotfix/*` branches PR straight into `main` and get a patch version.

## Checklist
> **Doing a release?** Work from [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md): every command ready to copy, what to expect, which button to press, and a box to tick for each step. Before each release it's filled in and put into the release ticket, so you tick the boxes on GitHub. The list below is the short version.

1. Every ticket in the milestone is closed or moved to the next one, and `develop` is green.
2. Cut the branch: `git switch develop && git pull && git switch -c release/vX.Y`.
3. On the release branch (one commit, "Release vX.Y.Z"):
   - Set the version to `X.Y.Z` (drop `.dev0`) in `config/__init__.py` and `pyproject.toml`.
   - In `CHANGELOG.md`, rename `## [Unreleased]` to `## [X.Y.Z] - YYYY-MM-DD`.
   - Run `scripts/check.sh`. `tests/test_versioning.py` fails if the version and the CHANGELOG disagree.
4. Push and open a PR `release/vX.Y` → `main`, listing the milestone's tickets. All required checks must pass.
5. Merge with **Create a merge commit** (not squash, not rebase).
6. Tag the merge commit with a **signed** tag:
   `git switch main && git pull && git tag -s vX.Y.Z -m "vX.Y.Z" && git push origin vX.Y.Z`
7. Create the GitHub Release from the tag, pasting that version's CHANGELOG section as the notes.
8. Open a PR `main` → `develop` and merge it with **Create a merge commit**.
9. On a new branch from `develop`, bump to the next version (`X.(Y+1).0.dev0`), add a fresh `## [Unreleased]` section, and open a PR (label `skip-changelog`).
10. **Close the milestone's tickets by hand** (with a comment linking the release). GitHub only auto-closes issues from PRs into the default branch (`develop`), so `Closes #N` in a PR into `main` does nothing. Learned with #41.
11. Close the milestone and delete the `release/vX.Y` branch.

From v1.0, step 7 also deploys: a published release triggers the production deploy, and the footer shows the new version.

## Hotfix
Branch `hotfix/<slug>` from `main`, fix it with a test, set the patch version (`X.Y.Z+1`) and a CHANGELOG entry, PR into `main` (merge commit), signed tag, Release, then steps 8–9, and **close the ticket by hand** (step 10): a hotfix PR into `main` doesn't auto-close it.

**Back-merge conflicts are expected after a hotfix:** `main` and `develop` both changed the version line (and the CHANGELOG). Resolve on a `backmerge/vX.Y.Z` branch: keep develop's `.dev0` version, and order the CHANGELOG `[Unreleased]`, then the hotfix section, then older releases. Run `scripts/check.sh` before pushing (it caught a stray blank line in v0.1.1).
