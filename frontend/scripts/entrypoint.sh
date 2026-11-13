#!/bin/sh
set -eu

LOCKFILE_HASH_PATH=node_modules/.package-lock.hash
CURRENT_HASH="$(cksum package-lock.json | awk '{print $1" "$2}')"

if [ ! -x node_modules/.bin/vite ] || [ ! -f "$LOCKFILE_HASH_PATH" ] || [ "$(cat "$LOCKFILE_HASH_PATH")" != "$CURRENT_HASH" ]; then
  npm ci
  printf '%s\n' "$CURRENT_HASH" > "$LOCKFILE_HASH_PATH"
fi

exec npm run dev -- --host 0.0.0.0 --port 5173
