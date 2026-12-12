# 0001. Build on Django 6.1, upgrade to 6.2 LTS when it ships

- **Status:** Accepted
- **Date:** 2026-12-12

## Context
The site is security-first: login, MFA, sessions, permissions, and private data. The biggest risk on a project like this is building authentication and session handling by hand. My strongest language is Python, and my testing tools (pytest, Playwright) are Python.

Options considered: Django; FastAPI with a separate frontend; Next.js (TypeScript).

## Decision
Use **Django**. Its authentication, Argon2 password hashing, CSRF protection, session security, migrations, and admin are mature and well reviewed. Django 6.x adds built-in Content Security Policy support and deny-by-default `LoginRequiredMiddleware`, which this design relies on. MFA and passkeys come from django-allauth (v0.2), not custom code.

Use **Django 6.1** (current release). Upgrade to **Django 6.2 LTS** when it is released (planned April 2027), tracked as a ticket in the v1.0 milestone. 6.1 receives security fixes until about December 2027, so there is time.

## Consequences
- Easier: secure defaults, server-rendered pages (small attack surface, little JavaScript), tests in pytest-django and Playwright.
- Harder: very interactive UI would need extra work (htmx is the likely choice if needed).
- Cost: one framework upgrade in 2027, which Dependabot and the test suite make routine.
