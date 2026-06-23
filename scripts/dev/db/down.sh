#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$PROJECT_ROOT"

docker compose -f docker-compose.yaml down

echo ""
echo "Dev infrastructure stopped."
echo "PostgreSQL data preserved in local/db/data/"
