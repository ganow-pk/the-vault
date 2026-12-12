## What and why
<!-- One or two sentences. What changes for the user, and why now? -->

Closes #

## How I verified it
<!-- Commands run, tests added, screenshots for UI changes. "CI is green" alone is not enough. -->
- [ ] `scripts/check.sh` passes locally
- [ ] New or changed behaviour has a test (and the test fails without the change)

## Security impact
<!-- Pick one and explain in a line. See docs/THREAT_MODEL.md. -->
- [ ] None: no change to auth, permissions, data handling, dependencies, or headers
- [ ] Yes: (what changes, which threat it touches, how it is mitigated)

## Checklist
- [ ] `CHANGELOG.md` has a line under **Unreleased** (or the PR is labelled `skip-changelog`)
- [ ] Docs updated if behaviour or process changed
- [ ] No secrets, personal data, or real credentials in code, tests, or screenshots
