#!/usr/bin/env bash
# Legacy wrapper — canonical deploy is docker compose from repo root.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"
exec docker compose -f docker-compose.yaml up --build -d "$@"
