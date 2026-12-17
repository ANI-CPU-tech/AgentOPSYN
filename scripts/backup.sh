#!/usr/bin/env bash
# Back up the database and, if configured, the audit anchor files.
# Usage: DB_NAME=... DB_USER=... DB_HOST=... DB_PASSWORD=... ./scripts/backup.sh [directory]
set -euo pipefail

: "${DB_NAME:?Set DB_NAME}"
: "${DB_USER:?Set DB_USER}"
: "${DB_HOST:?Set DB_HOST}"
: "${DB_PORT:=5432}"
OUT_DIR="${1:-backups}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$OUT_DIR"

export PGPASSWORD="${DB_PASSWORD:-}"
FILE="$OUT_DIR/${DB_NAME}-${STAMP}.dump"
pg_dump \
  --host="$DB_HOST" \
  --port="$DB_PORT" \
  --username="$DB_USER" \
  --dbname="$DB_NAME" \
  --format=custom \
  --no-owner \
  --no-privileges \
  --file="$FILE"

if [ -n "${AUDIT_ANCHOR_DIR:-}" ] && [ -d "$AUDIT_ANCHOR_DIR" ]; then
  tar -czf "$OUT_DIR/audit-anchors-${STAMP}.tar.gz" -C "$AUDIT_ANCHOR_DIR" .
fi

# Keep the newest 14 database backups by default.
KEEP="${BACKUP_KEEP:-14}"
# Only this script's own dated files rotate; hand-made dumps are kept. A glob
# with no match makes `ls` fail, which pipefail would turn into an error.
{ ls -1t "$OUT_DIR"/"${DB_NAME}"-2*.dump 2>/dev/null || true; } | tail -n +$((KEEP + 1)) | xargs -r rm -f
{ ls -1t "$OUT_DIR"/audit-anchors-*.tar.gz 2>/dev/null || true; } | tail -n +$((KEEP + 1)) | xargs -r rm -f

echo "Wrote $FILE"
