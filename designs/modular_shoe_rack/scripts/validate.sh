#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$0")/.."
if [[ ${1:-} == --stabilizers ]]; then
    shift
    exec python3 -B -m src.stabilizers.runner validate "$@"
fi
exec python3 -B src/runner.py validate "$@"
