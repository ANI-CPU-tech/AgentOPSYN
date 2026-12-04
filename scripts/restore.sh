#!/usr/bin/env bash
# Restore a backup into an EMPTY database. This deletes the target's objects.
# Usage: RESTORE_ALLOW=yes DB_NAME=... DB_USER=... DB_HOST=... ./scripts/restore.sh FILE
set -euo pipefail

: "${DB_NAME:?Set DB_NAME}"
: "${DB_USER:?Set DB_USER}"
: "${DB_HOST:?Set DB_HOST}"
: "${DB_PORT:=5432}"
FILE="${1:?Usage: restore.sh FILE}"
if [ "${RESTORE_ALLOW:-}" != "yes" ]; then
  echo "Refusing to restore without RESTORE_ALLOW=yes." >&2
  exit 2
fi
if [ ! -f "$FILE" ]; then
  echo "No such backup: $FILE" >&2
  exit 2
fi

export PGPASSWORD="${DB_PASSWORD:-}"
pg_restore \
  --host="$DB_HOST" \
  --port="$DB_PORT" \
  --username="$DB_USER" \
  --dbname="$DB_NAME" \
  --clean \
  --if-exists \
  --no-owner \
  --no-privileges \
  --exit-on-error \
  "$FILE"
echo "Restored $FILE into $DB_NAME"
