#!/bin/bash
# usage: runwatch.sh <interval> <label>:<run_id> ...  ; one line per run when it completes; exits when all are done (bash 3.2 safe)
R=librationhq/platform; IV=$1; shift
DONE=" "
while :; do
  left=0
  for pair in "$@"; do
    lab=${pair%%:*}; id=${pair#*:}
    case "$DONE" in *" $id "*) continue;; esac
    out=$(~/agent-identity/as-app gh api repos/$R/actions/runs/$id --jq '"\(.name) \(.status) \(.conclusion)"' 2>/dev/null)
    st=$(echo "$out" | awk '{print $(NF-1)}')
    if [ "$st" = "completed" ]; then
      DONE="$DONE$id "
      bad=$(~/agent-identity/as-app gh api "repos/$R/actions/runs/$id/jobs?per_page=100" --jq '[.jobs[]|select(.conclusion!="success" and .conclusion!="skipped")|.name]|join(",")' 2>/dev/null)
      echo "$lab run $id: $out; jobs not green: ${bad:-none} ($(date -u +%H:%M))"
    else left=$((left+1)); fi
  done
  [ $left -eq 0 ] && { echo "runwatch ended"; exit 0; }
  sleep $IV
done
