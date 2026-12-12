#!/usr/bin/env bash
# Run the same quality and security gates as CI, locally, before opening a PR.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin

echo "== ruff (lint)";            $PY/ruff check .
echo "== ruff (format)";          $PY/ruff format --check .
echo "== pytest (+ coverage)";    $PY/pytest -q
echo "== e2e (browser)";        scripts/e2e.sh -q
echo "== bandit (SAST)";          $PY/bandit -q -r -c pyproject.toml .
echo "== pip-audit (deps)";       $PY/pip-audit --progress-spinner off
echo "All gates passed."
