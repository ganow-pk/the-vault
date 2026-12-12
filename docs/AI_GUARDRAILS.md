# How AI is used in this project

I build with an AI coding assistant (Claude Code) the way I'd work with a fast junior developer: it drafts, I decide.

## Operating rules
- **The assistant drafts, I approve.** Nothing is committed, pushed, merged, or posted without my explicit go-ahead.
- **Same path as any change.** AI-drafted code goes through a ticket, a branch, a PR, every CI gate, and my review against the acceptance criteria and the [threat model](THREAT_MODEL.md).
- **Security tests are never loosened to make something pass.** If a change needs a new public page, a weaker header, or a silenced check, the PR must say why and update the threat model. The allowlist in `tests/test_access_control.py` is changed by me, on purpose.
- **No secrets or personal data in prompts.** Configuration comes from environment variables, and test data is fake.
- **Verify against the running system**, not the assistant's summary: run the tests, open the page, read the headers.
- **When a rule gets skipped, make it mechanical.** Example: "every PR needs a ticket" is the `linked-issue` check, and "nothing public by accident" is the allowlist test.
