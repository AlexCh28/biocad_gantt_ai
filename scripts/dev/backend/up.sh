#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
BACKEND_DIR="$PROJECT_ROOT/app/backend"
PIDFILE="$BACKEND_DIR/.run/backend.pid"
LOGFILE="$BACKEND_DIR/.run/backend.log"
HEALTH_URL="http://127.0.0.1:8000/health"

if ! command -v uv >/dev/null 2>&1; then
  echo "Error: uv is not installed or not in PATH." >&2
  exit 1
fi

if [[ -f "$PIDFILE" ]]; then
  pid="$(cat "$PIDFILE")"
  if kill -0 "$pid" 2>/dev/null; then
    echo "Backend is already running (PID: $pid)."
    echo "URL: http://localhost:8000"
    exit 0
  fi
  rm -f "$PIDFILE"
fi

cd "$BACKEND_DIR"

if [[ ! -f ".env" ]]; then
  cp .env.example .env
  echo "Created app/backend/.env from .env.example"
fi

mkdir -p .run

uv sync

nohup uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 \
  > "$LOGFILE" 2>&1 &
echo $! > "$PIDFILE"

echo "Waiting for backend to become ready..."
timeout=15
elapsed=0
while true; do
  if curl -sf "$HEALTH_URL" >/dev/null 2>&1; then
    break
  fi
  if [[ "$elapsed" -ge "$timeout" ]]; then
    echo "Error: Backend did not become ready within ${timeout}s." >&2
    echo "Check log: $LOGFILE" >&2
    exit 1
  fi
  sleep 1
  elapsed=$((elapsed + 1))
done

echo ""
echo "Backend is up."
echo "  URL:  http://localhost:8000"
echo "  Health: $HEALTH_URL"
echo "  PID:  $(cat "$PIDFILE")"
echo "  Log:  $LOGFILE"
