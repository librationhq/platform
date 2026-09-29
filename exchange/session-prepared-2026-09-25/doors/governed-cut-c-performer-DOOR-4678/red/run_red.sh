#!/bin/bash
# Door 4678: the RED baseline re-derived at the BASE 9887e5b5 in the SCRATCH worktree
# (checked out detached there, then returned to the reviewed tip), C-W and Walking only.
S="$1"; WT="$S/wt"; OUT="$S/red"
git -C "$WT" diff --quiet || { echo "scratch tree not clean" > "$OUT/summary.txt"; exit 2; }
git -C "$WT" checkout --quiet --detach 9887e5b5f7db25fbf9efd8c1d5be397813971d72
echo "at $(git -C "$WT" rev-parse HEAD)" > "$OUT/summary.txt"
t0=$(date +%s)
env -C "$WT" SPINE_TEST_WORKER=4678 python3 -B -m unittest -v -k test_C_W -k test_cut_b_ready_folded_authority packages.spine.tests.test_governed_handoff > "$OUT/red_handoff.log" 2>&1
echo "handoff rc=$? wall=$(( $(date +%s)-t0 ))s | $(grep -E '^Ran ' $OUT/red_handoff.log) | $(grep -E '^(OK|FAILED)' $OUT/red_handoff.log)" >> "$OUT/summary.txt"
t0=$(date +%s)
env -C "$WT" SPINE_TEST_WORKER=4678 python3 -B -m unittest -v -k test_C_W packages.spine.tests.test_governed_handoff_races > "$OUT/red_races.log" 2>&1
echo "races rc=$? wall=$(( $(date +%s)-t0 ))s | $(grep -E '^Ran ' $OUT/red_races.log) | $(grep -E '^(OK|FAILED)' $OUT/red_races.log)" >> "$OUT/summary.txt"
git -C "$WT" checkout --quiet --detach 419912b4d656bd05387c81cd1ee55fede789f59e
echo "back at $(git -C "$WT" rev-parse HEAD); clean: $(git -C "$WT" status --porcelain | wc -l)" >> "$OUT/summary.txt"
echo DONE >> "$OUT/summary.txt"
