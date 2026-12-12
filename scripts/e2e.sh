#!/usr/bin/env bash
# Browser tests (Playwright + Chromium) against a live Django server.
#   scripts/e2e.sh                          headless, the way CI runs it
#   scripts/e2e.sh --headed --slowmo 500    watch the browser
#   scripts/e2e.sh -k login                 only tests matching "login"
# A failed test leaves a trace in test-results/; open it with:
#   .venv/bin/playwright show-trace test-results/<test>/trace.zip
set -euo pipefail
cd "$(dirname "$0")/.."
PYTEST=.venv/bin/pytest
[ -x "$PYTEST" ] || PYTEST=pytest   # CI installs into the runner's Python, not .venv
"$PYTEST" -m e2e --no-cov --browser chromium \
  --tracing retain-on-failure --screenshot only-on-failure "$@"
