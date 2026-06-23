#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$PROJECT_ROOT"

if ! command -v docker >/dev/null 2>&1; then
  echo "Error: docker is not installed or not in PATH." >&2
  exit 1
fi

if ! docker compose version >/dev/null 2>&1; then
  echo "Error: docker compose is not available." >&2
  exit 1
fi

mkdir -p "$PROJECT_ROOT/local/db/data"

if [[ ! -f "$PROJECT_ROOT/local/db/.env" ]]; then
  cp "$PROJECT_ROOT/local/db/.env.example" "$PROJECT_ROOT/local/db/.env"
  echo "Created local/db/.env from .env.example"
fi

docker compose -f docker-compose.yaml up -d postgres

echo "Waiting for PostgreSQL to become healthy..."
timeout=60
elapsed=0
while true; do
  status="$(docker inspect --format='{{.State.Health.Status}}' biocad-gantt-postgres 2>/dev/null || echo "starting")"
  if [[ "$status" == "healthy" ]]; then
    break
  fi
  if [[ "$elapsed" -ge "$timeout" ]]; then
    echo "Error: PostgreSQL did not become healthy within ${timeout}s." >&2
    exit 1
  fi
  sleep 2
  elapsed=$((elapsed + 2))
done

# shellcheck disable=SC1091
source "$PROJECT_ROOT/local/db/.env"

echo ""
echo "PostgreSQL is up and healthy."
echo "Connection parameters:"
echo "  POSTGRES_DB=${POSTGRES_DB}"
echo "  POSTGRES_USER=${POSTGRES_USER}"
echo "  POSTGRES_PASSWORD=${POSTGRES_PASSWORD}"
echo "  POSTGRES_PORT=${POSTGRES_PORT}"
echo "  Host: localhost"
