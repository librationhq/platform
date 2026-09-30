#!/bin/sh
# Maker 4721's runner: every test command runs from a tree's root, and the
# root is PROVEN before anything runs (THE_HANDOFF §3.20: never trust the
# working directory). RUN_IN names a σ scratch tree; WT otherwise.
set -eu
WT="/Users/deepankerseth/Work/.libration-platform-worktrees/gh-ride-back-windows-end-4721"
ROOT="${RUN_IN:-$WT}"
cd "$ROOT"
top="$(git rev-parse --show-toplevel)"
if [ "$top" != "$ROOT" ]; then
  echo "runner: refused, the tree is $top, not $ROOT" >&2
  exit 97
fi
export SPINE_TEST_WORKER=4721
exec "$@"
