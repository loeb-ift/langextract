#!/usr/bin/env bash
set -euo pipefail

# Usage:
#   ./run_tests.sh            # run default test suite (skip analyze)
#   RUN_ANALYZE=1 ./run_tests.sh   # include /analyze integration test
#   ./run_tests.sh --with-analyze  # shorthand to enable analyze

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [[ "${1-}" == "--with-analyze" ]]; then
  export RUN_ANALYZE=1
fi

pytest -q
