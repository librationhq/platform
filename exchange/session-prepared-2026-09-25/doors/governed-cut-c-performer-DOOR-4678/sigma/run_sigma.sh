#!/bin/bash
# Door 4678: σ runs in the SCRATCH worktree only (never the maker's). One σ at a time:
# apply -> the witness -> E* (journey 1, the living loop) -> restore -> prove clean.
S="$1"; WT="$S/wt"; OUT="$S/sigma"
: > "$OUT/summary.txt"
H=packages.spine.tests.test_governed_handoff
R=packages.spine.tests.test_governed_handoff_races
declare -a NAMES=(w16a w11 w29 w8 w13)
declare -a TESTS=(
 "$R.GovernedHandoffCutCAuthorityChange.test_C_W16a_invalid_authority_between_intent_and_fence_calls_nothing_then_cancels"
 "$R.GovernedHandoffCutCConcurrency.test_C_W11_two_workers_dispatch_one_episode_once"
 "$H.GovernedHandoffCutCPagingAndStarvation.test_C_W29_twenty_absorbing_episodes_do_not_starve_a_new_one"
 "$R.GovernedHandoffCutCProcessDeath.test_C_W8_death_after_the_fake_committed_is_recovered_by_lookup_never_by_accept"
 "$H.GovernedHandoffCutCOrganBoundaries.test_C_W13_the_performer_refuses_a_connection_outside_its_contract")
for i in 0 1 2 3 4; do
  n=${NAMES[$i]}; t=${TESTS[$i]}
  git -C "$WT" diff --quiet || { echo "$n: tree not clean before apply" >> "$OUT/summary.txt"; exit 2; }
  python3 -B "$OUT/apply.py" "$S" "$n" >> "$OUT/summary.txt" 2>&1 || { echo "$n: apply failed" >> "$OUT/summary.txt"; exit 3; }
  git -C "$WT" diff > "$OUT/applied_$n.diff"
  for pair in "witness:$t" "j1:packages.spine.tests.test_journey_1_member_reports" "loop:packages.spine.tests.test_living_loop"; do
    tag=${pair%%:*}; tid=${pair#*:}
    t0=$(date +%s)
    env -C "$WT" SPINE_TEST_WORKER=4678 python3 -B -m unittest -v "$tid" > "$OUT/${n}_${tag}.log" 2>&1
    rc=$?; t1=$(date +%s)
    ran=$(grep -E '^Ran [0-9]+ tests? in' "$OUT/${n}_${tag}.log" | tail -1)
    res=$(grep -E '^(OK|FAILED)' "$OUT/${n}_${tag}.log" | tail -1)
    echo "$n $tag rc=$rc wall=$((t1-t0))s | $ran | $res" >> "$OUT/summary.txt"
  done
  git -C "$WT" checkout -- packages/spine/triage/handoff.py
  git -C "$WT" diff --quiet; echo "$n restored: diff --quiet exit=$?" >> "$OUT/summary.txt"
done
echo DONE >> "$OUT/summary.txt"
