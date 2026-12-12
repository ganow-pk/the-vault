#!/usr/bin/env bash
# Re-lock dependencies with hashes after editing requirements/*.in
set -euo pipefail
cd "$(dirname "$0")/../requirements"
../.venv/bin/pip-compile -q --generate-hashes --strip-extras --allow-unsafe -o base.txt base.in
../.venv/bin/pip-compile -q --generate-hashes --strip-extras --allow-unsafe -o dev.txt dev.in
echo "Locked. Install with: .venv/bin/pip install --require-hashes -r requirements/base.txt -r requirements/dev.txt"
