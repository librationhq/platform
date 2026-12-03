#!/bin/bash
# ciwatch.sh <minutes> <pr:fullhead> ...  -- prints one line per head when its hosted test jobs finish (GREEN or RED) or its head moves.
set -u
R=librationhq/platform
mins=$1; shift
DONE=" "
left=$#
for ((t = 0; t < mins; t++)); do
  for s in "$@"; do
    p=${s%%:*}; h=${s#*:}
    case "$DONE" in *" $p "*) continue ;; esac
    cur=$(~/agent-identity/as-app gh api repos/$R/pulls/$p --jq .head.sha 2>/dev/null)
    if [ -n "$cur" ] && [ "$cur" != "$h" ]; then echo "#$p HEAD MOVED from ${h:0:8} to ${cur:0:8} ($(date -u +%H:%M))"; DONE="$DONE$p "; left=$((left - 1)); continue; fi
    r=$(~/agent-identity/as-app gh api "repos/$R/commits/$h/check-runs?per_page=100" --jq '[.check_runs[]]|group_by(.name)|map(max_by(.started_at))|[.[]|select(.name|test("^(road|attack|approval|AI code review)")|not)]|"\(length) \([.[]|select(.status!="completed")]|length) \([.[]|select(.name=="checks" and .conclusion=="success")]|length) \([.[]|select(.conclusion=="failure" or .conclusion=="timed_out" or .conclusion=="cancelled")|.name]|join(","))"' 2>/dev/null)
    read -r total pend checks red <<< "$r"
    if [ -n "${red:-}" ]; then echo "#$p ${h:0:8} RED: $red ($(date -u +%H:%M))"; DONE="$DONE$p "; left=$((left - 1))
    elif [ "${pend:-1}" = 0 ] && [ "${checks:-0}" -ge 1 ]; then echo "#$p ${h:0:8} GREEN: all $total non-gate jobs finished, none red ($(date -u +%H:%M))"; DONE="$DONE$p "; left=$((left - 1)); fi
  done
  [ $left -le 0 ] && break
  sleep 60
done
echo "ciwatch ended, $left unresolved ($(date -u +%H:%M))"
