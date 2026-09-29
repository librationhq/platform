#!/bin/bash
# Door 4678 re-check: σ in the SCRATCH worktree only, at the cured tip. apply -> witness -> E* pair -> restore.
S="$1"; WT="$S/recheck/wt"; OUT="$S/recheck/sigma"
: > "$OUT/summary.txt"
R=packages.spine.tests.test_governed_handoff_races.GovernedHandoffCutCPerformerCure
declare -a NAMES=(ew1 ew5 ew6 ew6b ew7)
declare -a TESTS=(
 "$R.test_E_W1_a_campus_flagged_false_before_the_beat_is_refused_before_any_write"
 "$R.test_E_W5_a_held_episode_lock_is_contention_and_the_next_page_is_sent"
 "$R.test_E_W6_a_refused_contact_then_a_seamless_advance_stays_manual"
 "$R.test_E_W6b_restoration_with_no_attempt_still_restores_and_dispatches"
 "$R.test_E_W7_an_unsent_fence_commit_on_an_open_connection_leaves_by_the_world_path")
echo "at $(git -C "$WT" rev-parse HEAD)" >> "$OUT/summary.txt"
for i in 0 1 2 3 4; do
  n=${NAMES[$i]}; t=${TESTS[$i]}
  git -C "$WT" diff --quiet || { echo "$n: tree not clean before apply" >> "$OUT/summary.txt"; exit 2; }
  python3 -B "$OUT/apply.py" "$S" "$n" >> "$OUT/summary.txt" 2>&1 || { echo "$n: apply failed" >> "$OUT/summary.txt"; exit 3; }
  git -C "$WT" diff > "$OUT/sigma_$n.diff"
  echo "$n hunks=$(git -C "$WT" diff -U0 | grep -c '^@@')" >> "$OUT/summary.txt"
  for pair in "witness:$t" "j1:packages.spine.tests.test_journey_1_member_reports" "loop:packages.spine.tests.test_living_loop"; do
    tag=${pair%%:*}; tid=${pair#*:}
    t0=$(date +%s)
    env -C "$WT" SPINE_TEST_WORKER=4678 python3 -B -m unittest -v "$tid" > "$OUT/${n}_${tag}.log" 2>&1
    rc=$?; t1=$(date +%s)
    echo "$n $tag rc=$rc wall=$((t1-t0))s | $(grep -E '^Ran [0-9]+ tests? in' "$OUT/${n}_${tag}.log" | tail -1) | $(grep -E '^(OK|FAILED)' "$OUT/${n}_${tag}.log" | tail -1)" >> "$OUT/summary.txt"
  done
  git -C "$WT" checkout -- packages/spine/triage/handoff.py
  git -C "$WT" diff --quiet; echo "$n restored: diff --quiet exit=$?" >> "$OUT/summary.txt"
done
echo DONE >> "$OUT/summary.txt"
