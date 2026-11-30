#!/usr/bin/env sh
set -eu

: "${BACKUP_DIR:?set BACKUP_DIR}"
: "${POSTGRES_DB:?set POSTGRES_DB}"
: "${POSTGRES_USER:?set POSTGRES_USER}"

timestamp="$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$BACKUP_DIR"
file="$BACKUP_DIR/${POSTGRES_DB}_${timestamp}.dump"
docker compose exec -T db pg_dump --format=custom --no-owner --no-privileges \
  --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" > "$file"
chmod 600 "$file"
printf 'Created %s\n' "$file"
