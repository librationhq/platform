#!/bin/bash
# Door 4678: after the GREEN runner writes DONE, run RED, then σ, then the drives — sequentially, one container.
S="$1"
until grep -q '^DONE$' "$S/green/summary.txt" 2>/dev/null; do sleep 10; done
"$S/red/run_red.sh" "$S"
"$S/sigma/run_sigma.sh" "$S"
"$S/drive/run_drive.sh" "$S"
echo "CHAIN DONE $(date '+%H:%M:%S')"
