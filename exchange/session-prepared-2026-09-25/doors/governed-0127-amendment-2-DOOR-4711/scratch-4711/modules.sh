#!/bin/bash
# door 4711: the tip's module runs, strictly one after another on container spine-intake-test-pg-4711.
S=/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad
W=$S/4711/wt
[ "$(git -C $W rev-parse HEAD)" = ca85a7dfaf1ba5b64058f19e5306095fda300622 ] || { echo "not at tip"; exit 3; }
git -C $W diff --quiet || { echo "dirty"; exit 3; }
for m in test_governed_handoff_races test_governed_handoff test_migrations test_archmap test_tenant_coherence \
         test_suite_integrity test_tenancy_guard test_paging test_overlay_release test_journey_1_member_reports test_living_loop; do
  $S/4711/run.sh $S/4711/tip_$m.log $W packages.spine.tests.$m
  rc=$?
  echo "$m exit=$rc $(grep -E '^(Ran|OK|FAILED)' $S/4711/tip_$m.log | tr '\n' ' ') $(tail -1 $S/4711/tip_$m.log)" >> $S/4711/modules_summary.txt
done
echo MODULES_DONE >> $S/4711/modules_summary.txt
