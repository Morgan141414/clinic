#!/usr/bin/env sh
set -eu

: "${BACKUP_FILE:?set BACKUP_FILE to a .dump backup}"
: "${POSTGRES_DB:?set POSTGRES_DB}"
: "${POSTGRES_USER:?set POSTGRES_USER}"

test -f "$BACKUP_FILE"
printf 'Restoring %s into %s. Existing data will be replaced. Type RESTORE to continue: ' "$BACKUP_FILE" "$POSTGRES_DB"
read confirmation
test "$confirmation" = RESTORE
docker compose exec -T db dropdb --if-exists --username="$POSTGRES_USER" "$POSTGRES_DB"
docker compose exec -T db createdb --username="$POSTGRES_USER" "$POSTGRES_DB"
docker compose exec -T db pg_restore --exit-on-error --no-owner --no-privileges \
  --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" < "$BACKUP_FILE"
printf 'Restore completed. Run application smoke checks before reopening traffic.\n'
