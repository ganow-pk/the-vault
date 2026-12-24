#!/usr/bin/env bash
# Run any manage.py command against the PRACTICE database (db.sqlite3 in this folder),
# never Supabase, from any terminal tab, with no export line to type.
#
#   scripts/practice.sh changepassword test-friend
#   scripts/practice.sh runserver
set -euo pipefail
cd "$(dirname "$0")/.."
export DATABASE_URL="sqlite:///$PWD/db.sqlite3"
echo "Practice database: $PWD/db.sqlite3" >&2
exec .venv/bin/python manage.py "$@"
