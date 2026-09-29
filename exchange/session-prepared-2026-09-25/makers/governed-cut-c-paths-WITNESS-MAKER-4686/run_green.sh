*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

#!/bin/zsh
# Maker 4686's whole-module runs (scratch; never committed): sequential, one
# container (worker 4686), from WT's root; each line carries rc, wall and the
# summary lines.
WT=~/Work/.libration-platform-worktrees/gh-cut-c-paths-4686
G=/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4686/green
mkdir -p $G
for m in test_governed_handoff_races test_governed_handoff test_living_loop test_journey_1_member_reports \
         test_suite_integrity test_archmap test_tenancy_guard; do
  s=$(date +%s)
  env -C $WT SPINE_TEST_WORKER=4686 python3 -B -m unittest -v packages.spine.tests.$m > $G/$m.log 2>&1
  rc=$?
  echo "$m rc=$rc wall=$(( $(date +%s) - s ))s | $(grep -E '^Ran |^OK|^FAILED' $G/$m.log | tr '\n' ' ')" >> $G/summary.txt
done
s=$(date +%s)
env -C $WT python3 -B tools/archmap.py --check > $G/archmap_check.log 2>&1
rc=$?
echo "archmap --check rc=$rc wall=$(( $(date +%s) - s ))s | $(cat $G/archmap_check.log | tr '\n' ' ')" >> $G/summary.txt
echo DONE >> $G/summary.txt
