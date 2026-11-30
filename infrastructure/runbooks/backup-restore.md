# PostgreSQL backup and restore runbook

The compose stack currently provides the database volume and scripts for operational backup. Schedule the backup script from a host-level scheduler or a managed job; do not run it from the application container.

## Backup

1. Load the production environment without printing it: `set -a; . ./.env; set +a`.
2. Set a restricted backup directory outside the repository: `export BACKUP_DIR=/var/backups/dental-atelier`.
3. Run `sh infrastructure/scripts/backup-postgres.sh`.
4. Encrypt or transfer the dump to the approved backup store. Keep at least one copy in a separate failure domain.
5. Verify the file is readable and record its timestamp. Never place dumps in Git or the public web root.

## Restore

1. Confirm the incident, maintenance window, and target backup with the service owner.
2. Stop writes and keep the web service inaccessible: `docker compose stop web api`.
3. Set `BACKUP_FILE` to the approved dump and run `sh infrastructure/scripts/restore-postgres.sh`.
4. Start `api`, then verify `/health` and the smoke-test endpoints before starting `web`.
5. Record the restore time, source backup, and validation result. Investigate whether Redis data also needs invalidation.

The restore script intentionally requires typing `RESTORE` because it drops and recreates the configured database. Test restores on a non-production environment at least quarterly and before any major migration.
