#!/bin/bash
S="$1"; WT="$S/recheck/wt"; OUT="$S/recheck"
echo "at $(git -C "$WT" rev-parse HEAD)" > "$OUT/red_summary.txt"
t0=$(date +%s)
env -C "$WT" SPINE_TEST_WORKER=4678 python3 -B -m unittest -v packages.spine.tests.test_governed_handoff_races.GovernedHandoffCutCPerformerCure > "$OUT/red_class.log" 2>&1
echo "class rc=$? wall=$(( $(date +%s)-t0 ))s | $(grep -E '^Ran ' $OUT/red_class.log) | $(grep -E '^(OK|FAILED)' $OUT/red_class.log)" >> "$OUT/red_summary.txt"
echo DONE >> "$OUT/red_summary.txt"
