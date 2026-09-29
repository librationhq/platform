*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

#!/bin/bash
# Door 4678: item 4's GREEN runs, sequential, one container (worker 4678), from the reviewed worktree's root.
WT="~/Work/.libration-platform-worktrees/gh-cut-c-performer-cure-4680"
OUT="$1"
: > "$OUT/summary.txt"
for m in test_governed_handoff test_governed_handoff_races test_living_loop test_paging test_journey_1_member_reports \
         test_archmap test_confession test_journey_2_operator_accepts test_journey_3_recipient_guided \
         test_journey_4_maintainer_recovers test_journey_5_verifier_establishes test_process_export \
         test_terminal_organ test_triage_exits test_walked_reach test_worker_seams \
         test_migrations test_tenancy_guard test_suite_integrity test_access_matrix test_assignment_words \
         test_console_lexicon test_console_design test_human_act_actor test_notice_templates; do
  t0=$(date +%s)
  env -C "$WT" SPINE_TEST_WORKER=4678 python3 -B -m unittest -v "packages.spine.tests.$m" > "$OUT/$m.log" 2>&1
  rc=$?
  t1=$(date +%s)
  ran=$(grep -E '^Ran [0-9]+ tests? in' "$OUT/$m.log" | tail -1)
  res=$(grep -E '^(OK|FAILED)' "$OUT/$m.log" | tail -1)
  echo "$m rc=$rc wall=$((t1-t0))s | $ran | $res" >> "$OUT/summary.txt"
done
echo DONE >> "$OUT/summary.txt"
