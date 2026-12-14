#!/usr/bin/env bash
# Installed as /usr/local/sbin/carnaval-backup, owned by root.
set -euo pipefail
umask 077
exec 9>/run/carnaval-backup.lock
flock -w 600 9
backup_dir=$(mktemp -d /srv/backups/carnaval/backup-$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX)
runuser -u postgres -- pg_dump --format=custom boletas_db > "$backup_dir/database.dump"
tar -czf "$backup_dir/media.tar.gz" -C /srv/carnaval-data media
cp /srv/carnaval-data/.env "$backup_dir/environment.env"
runuser -u deploy -- git -C /srv/carnavalBarranquilla rev-parse HEAD > "$backup_dir/commit.txt"
touch "$backup_dir/COMPLETE"
echo "Backup completed: $backup_dir"
