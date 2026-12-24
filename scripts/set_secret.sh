#!/usr/bin/env bash
# Put a secret into .env without it showing on screen or in your shell history.
#
#   scripts/set_secret.sh EMAIL_HOST_PASSWORD
#
# It asks for the value with typing hidden, replaces any old line for that name,
# and makes .env readable by you only. It never prints the value.
set -euo pipefail
cd "$(dirname "$0")/.."
ENV_FILE="${ENV_FILE:-.env}"
name="${1:?usage: scripts/set_secret.sh NAME}"
[[ "$name" =~ ^[A-Z][A-Z0-9_]*$ ]] || { echo "NAME must look like EMAIL_HOST_PASSWORD" >&2; exit 2; }
git check-ignore -q "$ENV_FILE" || { echo "$ENV_FILE is not ignored by git: stopping, nothing written" >&2; exit 1; }
read -rsp "Paste the value for $name (it won't show), then press Enter: " value
echo
[ -n "$value" ] || { echo "Nothing pasted: $ENV_FILE unchanged" >&2; exit 1; }
touch "$ENV_FILE"
chmod 600 "$ENV_FILE"
tmp="$(mktemp "$ENV_FILE.XXXXXX")"
chmod 600 "$tmp"
grep -v "^$name=" "$ENV_FILE" > "$tmp" || true
printf '%s=%s\n' "$name" "$value" >> "$tmp"
mv "$tmp" "$ENV_FILE"
echo "Saved $name in $ENV_FILE (${#value} characters). $ENV_FILE is now readable by you only."
