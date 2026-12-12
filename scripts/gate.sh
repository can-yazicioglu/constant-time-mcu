#!/usr/bin/env bash
# Run every check of one phase. Prints PASS or FAIL per check and appends a dated
# entry to docs/verification-log.md. Usage: scripts/gate.sh N
set -u
cd "$(dirname "$0")/.."
PY=python3
if [ -x .venv/bin/python ]; then PY=.venv/bin/python; fi
exec "$PY" -I -B scripts/gate_checks.py "$@"
