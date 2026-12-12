# 0003. Git flow, SemVer, and how PRs are merged

- **Status:** Accepted
- **Date:** 2026-12-12

## Context
The repo must show a clear, verifiable SDLC: tickets, PRs, checks, versions, and releases. I already use git flow in my toolshop QA portfolio, so I know it works for me.

## Decision
- Branches: `feature/*` and `bugfix/*` → `develop` (default branch) → `release/vX.Y` → `main`. `hotfix/*` → `main`. Only `release/*` and `hotfix/*` may merge into `main` (a CI check enforces it).
- Feature PRs are **squash-merged**, so `develop` has one commit per ticket with the PR number in its title. Release and back-merge PRs use **merge commits**, so `main` and `develop` share history and don't drift.
- **Semantic Versioning**: `develop` carries the next version with `.dev0`. Releases get signed `vX.Y.Z` tags, a CHANGELOG section, and a GitHub Release.
- **Signed commits and tags**, required on `main`.

## Consequences
- Easier: every release is a reviewable PR, and the history reads as a list of tickets.
- Harder: more steps than trunk-based development. The [release checklist](../RELEASING.md) keeps them honest.
- If deploys become frequent (after v1.0), revisit trunk-based development with feature flags in a new ADR.
