#!/usr/bin/env bash
# Run every engine test suite plus the cross-engine migration tests.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FAILED=0

run_suite () {
  local name="$1" dir="$2" start="${3:-tests}"
  echo "=============================================================="
  echo "  $name"
  echo "=============================================================="
  if ( cd "$dir" && python3 -m unittest discover -s "$start" -v ); then
    echo "PASS: $name"
  else
    echo "FAIL: $name"
    FAILED=$((FAILED + 1))
  fi
  echo
}

run_suite "Vector Studio V1"  "$ROOT/engines/vector_studio_v1"
run_suite "Vector Studio V2"  "$ROOT/engines/vector_studio_v2"
run_suite "Game Art Studio"   "$ROOT/engines/game_art_studio"
run_suite "Migration / integration" "$ROOT" "."

echo "=============================================================="
if [ "$FAILED" -eq 0 ]; then
  echo "ALL SUITES PASSED"
else
  echo "$FAILED SUITE(S) FAILED"
fi
echo "=============================================================="
exit "$FAILED"
