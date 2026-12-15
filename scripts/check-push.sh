#!/usr/bin/env bash
# Pre-push gate for yovo-python — mirrors CI pytest (local Python only).
set -euo pipefail
cd "$(dirname "$0")/.."

echo "==> pytest"
if command -v pytest >/dev/null 2>&1; then
  pytest
elif python -m pytest --version >/dev/null 2>&1; then
  python -m pytest
else
  echo "[check:push] pytest not installed. Run: pip install -e \".[dev]\"" >&2
  exit 1
fi

echo
echo "[check:push] OK"
