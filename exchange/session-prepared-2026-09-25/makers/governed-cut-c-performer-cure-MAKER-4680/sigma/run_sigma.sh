*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

#!/bin/bash
# Maker 4680's σ runner: apply one σ in the scratch worktree, run its witnesses and the E* pair, restore.
S=/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4680
SW=$S/wt
OUT=$S/sigma
M=packages.spine.tests.test_governed_handoff_races.GovernedHandoffCutCPerformerCure
: > $OUT/summary.txt
run() {  # name label args...
  local name=$1 label=$2; shift 2
  local start=$(date +%s)
  env -C "$SW" SPINE_TEST_WORKER=4680 python3 -B -m unittest -v "$@" > "$OUT/$name.$label.log" 2>&1
  local rc=$?
  echo "$name $label rc=$rc wall=$(( $(date +%s) - start ))s | $(grep -E '^Ran ' "$OUT/$name.$label.log" | tail -1) | $(grep -E '^(OK|FAILED)' "$OUT/$name.$label.log" | tail -1)" >> $OUT/summary.txt
}
sigma() {  # name, then -k patterns
  local name=$1; shift
  env -C "$SW" python3 -B $OUT/apply.py $name >> $OUT/summary.txt
  echo "$name hunks=$(git -C "$SW" diff -U0 | grep -c '^@@')" >> $OUT/summary.txt
  run $name witness $M "$@"
  run $name journey1 packages.spine.tests.test_journey_1_member_reports
  run $name living packages.spine.tests.test_living_loop
  git -C "$SW" checkout -q -- packages
  git -C "$SW" diff --quiet; echo "$name restored diff_rc=$?" >> $OUT/summary.txt
}
sigma R1 -k test_E_W1_ -k test_E_W2_
sigma R2 -k test_E_W1b_ -k test_E_W3_ -k test_E_W5_
sigma R3 -k test_E_W5_
sigma R4 -k test_E_W4_ -k test_E_W1b_
sigma R5 -k test_E_W6_
sigma R5x -k test_E_W6b_
sigma R6a -k test_E_W7_
sigma R6b -k test_E_W7b_
run restored witness $M
echo DONE >> $OUT/summary.txt
