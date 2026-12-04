#!/usr/bin/env bash
# Create a temporary database, restore a backup into it, and check it.
# Usage: DB_USER=... DB_HOST=... ./scripts/verify_restore.sh FILE
set -euo pipefail

: "${DB_USER:?Set DB_USER}"
: "${DB_HOST:?Set DB_HOST}"
: "${DB_PORT:=5432}"
FILE="${1:?Usage: verify_restore.sh FILE}"
TEMP_DB="agentopsyn_restore_check_$$"
export PGPASSWORD="${DB_PASSWORD:-}"

cleanup() {
  dropdb --host="$DB_HOST" --port="$DB_PORT" --username="$DB_USER" \
    --if-exists "$TEMP_DB" >/dev/null 2>&1 || true
}
trap cleanup EXIT

createdb --host="$DB_HOST" --port="$DB_PORT" --username="$DB_USER" "$TEMP_DB"
DB_NAME="$TEMP_DB" RESTORE_ALLOW=yes DB_USER="$DB_USER" DB_HOST="$DB_HOST" \
  DB_PORT="$DB_PORT" DB_PASSWORD="${DB_PASSWORD:-}" \
  "$(dirname "$0")/restore.sh" "$FILE"

TABLES=$(psql --host="$DB_HOST" --port="$DB_PORT" --username="$DB_USER" \
  --dbname="$TEMP_DB" --tuples-only --no-align \
  --command="SELECT count(*) FROM information_schema.tables WHERE table_schema='public';")
if [ "${TABLES:-0}" -lt 10 ]; then
  echo "Only $TABLES tables were restored; expected the full schema." >&2
  exit 1
fi

if [ -n "${AUDIT_ANCHOR_DIR:-}" ]; then
  MANAGE_DIR=""
  if [ -f "$(dirname "$0")/../backend/manage.py" ]; then
    MANAGE_DIR="$(cd "$(dirname "$0")/../backend" && pwd)"
  elif [ -f /app/manage.py ]; then
    MANAGE_DIR=/app
  fi
  if [ -n "$MANAGE_DIR" ]; then
    (
      cd "$MANAGE_DIR"
      DB_NAME="$TEMP_DB" DB_USER="$DB_USER" DB_HOST="$DB_HOST" \
        DB_PORT="$DB_PORT" DB_PASSWORD="${DB_PASSWORD:-}" \
        python manage.py verify_audit
    )
  else
    echo "Skipping the anchor check: manage.py was not found." >&2
  fi
fi
echo "Restore check passed: $TABLES tables in $TEMP_DB."
