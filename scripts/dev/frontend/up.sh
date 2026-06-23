#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
FRONTEND_DIR="$PROJECT_ROOT/app/frontend"
PIDFILE="$FRONTEND_DIR/.run/frontend.pid"
LOGFILE="$FRONTEND_DIR/.run/frontend.log"
DEV_URL="http://127.0.0.1:5173"

if ! command -v node >/dev/null 2>&1; then
  echo "Error: node is not installed or not in PATH." >&2
  exit 1
fi

if ! command -v npm >/dev/null 2>&1; then
  echo "Error: npm is not installed or not in PATH." >&2
  exit 1
fi

if [[ -f "$PIDFILE" ]]; then
  pid="$(cat "$PIDFILE")"
  if kill -0 "$pid" 2>/dev/null; then
    echo "Frontend is already running (PID: $pid)."
    echo "URL: http://localhost:5173"
    exit 0
  fi
  rm -f "$PIDFILE"
fi

cd "$FRONTEND_DIR"

if [[ ! -f ".env" ]]; then
  cp .env.example .env
  echo "Created app/frontend/.env from .env.example"
fi

if [[ ! -d "node_modules" ]]; then
  npm install
fi

mkdir -p .run

nohup npm run dev -- --host 127.0.0.1 --port 5173 \
  > "$LOGFILE" 2>&1 &
echo $! > "$PIDFILE"

echo "Waiting for frontend to become ready..."
timeout=15
elapsed=0
while true; do
  if curl -sf "$DEV_URL" >/dev/null 2>&1; then
    break
  fi
  if [[ "$elapsed" -ge "$timeout" ]]; then
    echo "Error: Frontend did not become ready within ${timeout}s." >&2
    echo "Check log: $LOGFILE" >&2
    exit 1
  fi
  sleep 1
  elapsed=$((elapsed + 1))
done

echo ""
echo "Frontend is up."
echo "  URL:  http://localhost:5173"
echo "  PID:  $(cat "$PIDFILE")"
echo "  Log:  $LOGFILE"
