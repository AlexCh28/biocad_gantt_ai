#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
FRONTEND_DIR="$PROJECT_ROOT/app/frontend"
PIDFILE="$FRONTEND_DIR/.run/frontend.pid"
PORT=5173

stop_by_pid() {
  local pid="$1"
  if kill -0 "$pid" 2>/dev/null; then
    kill "$pid" 2>/dev/null || true
    for _ in $(seq 1 10); do
      if ! kill -0 "$pid" 2>/dev/null; then
        return 0
      fi
      sleep 0.5
    done
    kill -9 "$pid" 2>/dev/null || true
  fi
}

stopped=false

if [[ -f "$PIDFILE" ]]; then
  pid="$(cat "$PIDFILE")"
  stop_by_pid "$pid"
  rm -f "$PIDFILE"
  stopped=true
fi

if command -v fuser >/dev/null 2>&1; then
  if fuser "${PORT}/tcp" >/dev/null 2>&1; then
    fuser -k "${PORT}/tcp" >/dev/null 2>&1 || true
    stopped=true
  fi
fi

if [[ "$stopped" == true ]]; then
  echo "Frontend stopped."
else
  echo "Frontend is not running."
fi
