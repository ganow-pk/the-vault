# Security policy

## Reporting a vulnerability
Please **do not open a public issue.** Report it privately through GitHub:
**Security → Report a vulnerability** ([direct link](https://github.com/ganow-pk/the-vault/security/advisories/new)).

Include what you found, how to reproduce it, and the impact you expect. I aim to acknowledge reports within 3 days and to share a fix plan within 14 days. Please give me reasonable time to fix an issue before you disclose it publicly. Testing must not access other people's data or degrade the service.

## Supported versions
Only the latest release receives security fixes.

## How this project handles security
- **Design:** a living [threat model](docs/THREAT_MODEL.md). Every threat has a mitigation, a test or control that verifies it, and a status.
- **Access:** invite-only, deny by default, MFA for the owner (v0.2), per-vault read-only guests (v0.3).
- **Code:** every change goes through a PR with CodeQL, Bandit, ruff security rules, tests, and Django's deployment checklist ([docs/SDLC.md](docs/SDLC.md)).
- **Supply chain:** hash-locked dependencies, pip-audit, Dependabot, dependency review on every PR, GitHub Actions pinned to commit SHAs.
- **Secrets:** never in the repository. GitHub secret scanning with push protection is on.
