#!/usr/bin/env bash
# Collect git diff stats as structured output for auto-commit skill.
# Usage: bash diff_stats.sh [base_ref]
#   base_ref: optional, defaults to HEAD for staged + unstaged changes.
#             Use "staged" to show only staged changes.
#             Use a ref (e.g. "origin/main") to diff against it.

set -euo pipefail

BASE="${1:-}"

if [ "$BASE" = "staged" ]; then
  git diff --cached --numstat
elif [ -n "$BASE" ]; then
  git diff "$BASE" --numstat
else
  # Both staged and unstaged
  git diff --numstat
  git diff --cached --numstat
fi | awk '
NF == 3 {
  added = $1; deleted = $2; file = $3
  if (added == "-") added = 0
  if (deleted == "-") deleted = 0
  lines = added + deleted
  files[file] = lines
  total += lines
}
END {
  printf "TOTAL=%d\n", total
  for (f in files) {
    printf "FILE=%s|LINES=%d\n", f, files[f]
  }
}
'
