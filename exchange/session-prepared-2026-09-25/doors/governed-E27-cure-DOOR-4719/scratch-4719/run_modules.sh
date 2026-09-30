#!/bin/bash
# door 4719: whole modules at the tip, then the races module at the base, sequentially, one container (worker 4719).
S=/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4719
WT="$S/wt"
TIP=d1af73206e78f440c362a1262589f118d2d35dd7
BASE=ca85a7dfaf1ba5b64058f19e5306095fda300622
echo "start $(date '+%H:%M:%S') HEAD $(git -C "$WT" rev-parse HEAD) porcelain $(git -C "$WT" status --porcelain | wc -l | tr -d ' ')" > "$S/modules_progress.txt"
for m in test_migrations test_archmap test_tenancy_guard test_suite_integrity test_overlay_release test_journey_1_member_reports test_living_loop test_governed_handoff_races test_governed_handoff; do
  env -C "$WT" SPINE_TEST_WORKER=4719 /usr/bin/time -p python3 -B -m unittest packages.spine.tests.$m > "$S/tip_$m.log" 2>&1
  echo "$m exit=$? $(date '+%H:%M:%S')" >> "$S/modules_progress.txt"
done
env -C "$WT" python3 -B tools/archmap.py --check > "$S/tip_archmap_check.log" 2>&1
echo "archmap --check exit=$? $(date '+%H:%M:%S')" >> "$S/modules_progress.txt"
git -C "$WT" checkout --detach "$BASE" >> "$S/modules_progress.txt" 2>&1
echo "base HEAD $(git -C "$WT" rev-parse HEAD) porcelain $(git -C "$WT" status --porcelain | wc -l | tr -d ' ')" >> "$S/modules_progress.txt"
env -C "$WT" SPINE_TEST_WORKER=4719 /usr/bin/time -p python3 -B -m unittest packages.spine.tests.test_governed_handoff_races > "$S/base_test_governed_handoff_races.log" 2>&1
echo "base races exit=$? $(date '+%H:%M:%S')" >> "$S/modules_progress.txt"
git -C "$WT" checkout --detach "$TIP" >> "$S/modules_progress.txt" 2>&1
echo "back at HEAD $(git -C "$WT" rev-parse HEAD) porcelain $(git -C "$WT" status --porcelain | wc -l | tr -d ' ') end $(date '+%H:%M:%S')" >> "$S/modules_progress.txt"
