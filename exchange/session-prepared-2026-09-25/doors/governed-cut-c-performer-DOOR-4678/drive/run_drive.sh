#!/bin/bash
# Door 4678: the scratch drives and the journey-1 observer, from the SCRATCH worktree's root.
S="$1"; WT="$S/wt"; OUT="$S/drive"
git -C "$WT" diff --quiet || { echo "scratch tree not clean" > "$OUT/summary.txt"; exit 2; }
t0=$(date +%s)
env -C "$WT" PYTHONPATH="$WT" SPINE_TEST_WORKER=4678 python3 -B "$OUT/drive_4678.py" > "$OUT/drive.log" 2>&1
echo "drive rc=$? wall=$(( $(date +%s)-t0 ))s" > "$OUT/summary.txt"
t0=$(date +%s)
env -C "$WT" PYTHONPATH="$WT" SPINE_TEST_WORKER=4678 python3 -B "$OUT/j1_watch_4678.py" > "$OUT/j1w.log" 2>&1
echo "j1w rc=$? wall=$(( $(date +%s)-t0 ))s" >> "$OUT/summary.txt"
git -C "$WT" diff --quiet; echo "scratch tree clean after: exit=$?" >> "$OUT/summary.txt"
echo DONE >> "$OUT/summary.txt"
