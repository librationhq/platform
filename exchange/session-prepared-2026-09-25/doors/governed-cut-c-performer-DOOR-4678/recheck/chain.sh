#!/bin/bash
# Door 4678 re-check: after GREEN, on the scratch worktree at the cured tip: σ, drives, three timed class runs.
S="$1"; WT="$S/recheck/wt"; OUT="$S/recheck"
until grep -q '^DONE$' "$OUT/green/summary.txt" 2>/dev/null; do sleep 10; done
git -C "$WT" checkout --quiet --detach 276fde735d2e0a0aef960a2f956c703a3ca380c2
echo "scratch at $(git -C "$WT" rev-parse HEAD) clean=$(git -C "$WT" status --porcelain | wc -l)" > "$OUT/chain_summary.txt"
"$OUT/sigma/run_sigma.sh" "$S"
git -C "$WT" diff --quiet || { echo "scratch not clean after sigma" >> "$OUT/chain_summary.txt"; exit 2; }
t0=$(date +%s)
env -C "$WT" PYTHONPATH="$WT" SPINE_TEST_WORKER=4678 python3 -B "$S/drive/drive_4678.py" > "$OUT/drive1.log" 2>&1
echo "drive_4678 (unchanged) rc=$? wall=$(( $(date +%s)-t0 ))s | $(grep -E '^Ran ' $OUT/drive1.log) | $(grep -E '^(OK|FAILED)' $OUT/drive1.log)" >> "$OUT/chain_summary.txt"
t0=$(date +%s)
env -C "$WT" PYTHONPATH="$WT" SPINE_TEST_WORKER=4678 python3 -B "$OUT/drive2_4678.py" > "$OUT/drive2.log" 2>&1
echo "drive2_4678 rc=$? wall=$(( $(date +%s)-t0 ))s | $(grep -E '^Ran ' $OUT/drive2.log) | $(grep -E '^(OK|FAILED)' $OUT/drive2.log)" >> "$OUT/chain_summary.txt"
for spec in "run1:0" "run2:0" "run3:10"; do
  tag=${spec%%:*}; b=${spec#*:}
  t0=$(date +%s)
  env -C "$WT" PYTHONPATH="$WT" SPINE_TEST_WORKER=4678 python3 -B "$OUT/measure_4678.py" "$tag" "$b" > "$OUT/measure_$tag.log" 2>&1
  echo "measure $tag burners=$b rc=$? wall=$(( $(date +%s)-t0 ))s | $(grep -E '^Ran ' $OUT/measure_$tag.log) | $(grep -E '^(OK|FAILED)' $OUT/measure_$tag.log)" >> "$OUT/chain_summary.txt"
done
echo "scratch clean after: $(git -C "$WT" status --porcelain | wc -l)" >> "$OUT/chain_summary.txt"
echo DONE >> "$OUT/chain_summary.txt"
