#!/bin/bash
# door 4711's runner: run.sh <log> <tree> <unittest args...>
# One container (SPINE_TEST_WORKER=4711); the exit status is unittest's own, never a pipe's.
log=$1; tree=$2; shift 2
echo "TREE=$tree HEAD=$(git -C "$tree" rev-parse HEAD) DIRTY=$(git -C "$tree" status --short | wc -l | tr -d ' ') START=$(date '+%Y-%m-%dT%H:%M:%S%z') ARGS=$*" > "$log"
start=$(date +%s)
env -C "$tree" SPINE_TEST_WORKER=4711 python3 -m unittest -v "$@" >> "$log" 2>&1
rc=$?
end=$(date +%s)
echo "WALL_SECONDS=$((end-start)) EXIT=$rc END=$(date '+%Y-%m-%dT%H:%M:%S%z')" >> "$log"
exit $rc
