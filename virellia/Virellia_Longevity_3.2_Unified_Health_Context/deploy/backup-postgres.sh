#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p backups
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
docker compose -f docker-compose.vps.yml exec -T db pg_dump -U virellia -d virellia | gzip > "backups/virellia-${stamp}.sql.gz"
# Keep the latest 14 local daily/periodic dumps; copy encrypted backups off-server separately.
find backups -type f -name 'virellia-*.sql.gz' -mtime +14 -delete
