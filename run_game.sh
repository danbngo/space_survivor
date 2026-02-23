#!/usr/bin/env bash
set -euo pipefail

if ! command -v python >/dev/null 2>&1; then
  echo "Python is not available on PATH."
  exit 1
fi

python -m pip install -e . >/dev/null
python -m game_engine
