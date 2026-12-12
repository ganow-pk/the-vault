# How work gets done here

Every change follows one traceable path:

```
Issue (ticket) ─▶ feature/<issue>-<slug> branch ─▶ signed commits ─▶ Pull request
   ─▶ CI gates ─▶ review ─▶ merge to develop ─▶ CHANGELOG line ─▶ release/vX.Y
   ─▶ main + signed tag vX.Y.Z ─▶ GitHub Release ─▶ deployed version shown in the app footer
```

Pick any line of code and you can walk back to the PR that added it, the checks that passed, and the ticket that asked for it. Pick any release and you can walk forward to every ticket it contains.

## 1. Plan: the ticket
- Every change starts as an issue, created from a template: **Feature** (user story + acceptance criteria + security considerations), **Bug** (version, steps, expected vs actual, severity) or **Chore** (tech, CI, hardening, docs).
- Labels: `type:` (feature, bug, chore), `area:` (auth, vaults, workshop, kitchen, portfolio, infra, ci), `priority:` (P1–P3), `security` for anything that touches the [threat model](THREAT_MODEL.md).
- Each ticket belongs to a milestone (a release). See [ROADMAP.md](../ROADMAP.md).

**Definition of Ready:** acceptance criteria are testable, security considerations are filled in, and the ticket fits in one PR.

## 2. Build: the branch
- Branch from `develop`: `feature/<issue-number>-<short-slug>` (e.g. `feature/12-login-throttling`), or `bugfix/…` for bugs.
- Write or update the tests with the change. A test should fail without the change.
- Commits are signed (`Verified` on GitHub) and say what and why. Setup: [Commit signing](#commit-signing-one-time-per-machine).
- Run `scripts/check.sh` before pushing. It runs the same gates as CI.

## 3. Verify: the pull request
The PR template asks for: `Closes #<issue>`, how it was verified, the security impact, and a CHANGELOG line.

Required checks before merge:

| Check | What it enforces |
|---|---|
| `lint` | ruff lint + formatting (including its security rule set) |
| `test` | pytest, 90% coverage floor, Django's deploy checklist in production mode, the deny-by-default allowlist, version consistency |
| `e2e` | Playwright smoke tests in Chromium against a live server; a trace is uploaded when a test fails |
| `security-scan` | Bandit (static analysis), pip-audit (known vulnerabilities) |
| `dependency-review` | No new dependency with a known moderate or higher vulnerability |
| `analyze (python)`, `analyze (actions)` | CodeQL security queries on the code and the workflows |
| `linked-issue` | The PR closes a ticket |
| `changelog` | `CHANGELOG.md` updated under Unreleased (or labelled `skip-changelog`) |
| `release-source` | Only `release/*` and `hotfix/*` merge into `main` |

## 4. Review and merge
- I review every PR against its acceptance criteria and the [threat model](THREAT_MODEL.md), including PRs drafted with an AI assistant ([AI_GUARDRAILS.md](AI_GUARDRAILS.md)).
- Feature PRs into `develop`: **squash merge**, so the commit title ends with the PR number (`Add login throttling (#14)`).
- Release and back-merge PRs: **merge commit**, so `main` and `develop` keep a shared history.

**Definition of Done:** acceptance criteria met and tested, all checks green, CHANGELOG updated, docs and threat model updated if behaviour changed, ticket closed by the merge.

## 5. Release
See [RELEASING.md](RELEASING.md). Releases are cut from `develop` on a `release/vX.Y` branch, merged into `main`, and tagged with a signed tag.

## Versioning
- [Semantic Versioning](https://semver.org): `MAJOR.MINOR.PATCH`. Before 1.0, each milestone is a minor release (`0.2.0`), and fixes are patches (`0.2.1`).
- The version lives in `config/__init__.py` and `pyproject.toml`. `tests/test_versioning.py` keeps them, and the CHANGELOG, in step.
- `develop` always carries the **next** version with a `.dev0` suffix (e.g. `0.2.0.dev0`). A release branch drops the suffix.
- Tags are `vX.Y.Z`. Signed-in users see the running version in the footer, so a bug report always names a version.

## Branch protection (GitHub settings)
| Branch | Rules |
|---|---|
| `main` | PR required, all required checks, branch up to date, signed commits, no force-push, no deletion. Only `release/*` and `hotfix/*` (enforced by `release-source`) |
| `develop` (default) | PR required, all required checks, no force-push, no deletion |

Repository security settings: Dependabot alerts and security updates, secret scanning with push protection, private vulnerability reporting, CodeQL.

## Commit signing (one time per machine)
A signature proves a commit or tag was made by me and hasn't been changed since (threat T-15). GitHub shows it as **Verified**. Commits merged on github.com are signed by GitHub automatically; this setup covers commits and tags made locally. It uses an SSH key, with its passphrase kept in the macOS Keychain.

1. **Create a signing key with a passphrase.** Use a separate key from any login key, so either can be replaced alone.
   ```bash
   ssh-keygen -t ed25519 -C "<github-user> git signing" -f ~/.ssh/id_ed25519_signing
   ```
2. **Save the passphrase in Keychain and load the key** (in Terminal, because it prompts):
   ```bash
   ssh-add --apple-use-keychain ~/.ssh/id_ed25519_signing
   ```
   To reload it automatically after a reboot, add this line to `~/.zprofile`: `ssh-add --apple-load-keychain -q 2>/dev/null`
3. **Tell git to sign everything:**
   ```bash
   git config --global gpg.format ssh
   git config --global user.signingkey ~/.ssh/id_ed25519_signing.pub
   git config --global commit.gpgsign true
   git config --global tag.gpgsign true
   git config --global gpg.ssh.allowedSignersFile ~/.ssh/allowed_signers
   printf '%s namespaces="git" %s\n' "$(git config user.email)" "$(cat ~/.ssh/id_ed25519_signing.pub)" > ~/.ssh/allowed_signers
   ```
   The commit email must be a verified email on the GitHub account.
4. **Add the public key to GitHub as a *Signing Key*** (Settings → SSH and GPG keys → New SSH key → Key type: **Signing Key**). Copy it with `pbcopy < ~/.ssh/id_ed25519_signing.pub`. Name it after the device. Never paste the private key (it starts with `-----BEGIN OPENSSH PRIVATE KEY-----`).
5. **Optional: turn on Vigilant mode** (same settings page), so unsigned commits under my name show as *Unverified*.
6. **Check:** `git log --show-signature -1` prints `Good "git" signature`. After pushing, the commit shows **Verified** on GitHub.

**Lost or replaced machine:** delete that device's signing key on GitHub, then repeat these steps on the new machine.
