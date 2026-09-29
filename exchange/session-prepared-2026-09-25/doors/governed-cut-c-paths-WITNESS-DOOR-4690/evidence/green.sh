#!/bin/bash
D=/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4690
date
python3 $D/run.py packages.spine.tests.test_governed_handoff_races green/races.log
python3 $D/run.py packages.spine.tests.test_living_loop green/living_loop.log
python3 $D/run.py packages.spine.tests.test_journey_1_member_reports green/journey1.log
python3 $D/run.py packages.spine.tests.test_suite_integrity green/suite_integrity.log
python3 $D/run.py packages.spine.tests.test_archmap green/archmap.log
t0=$(date +%s)
env -C $D/wt python3 -B tools/archmap.py --check > $D/green/archmap_check.log 2>&1
echo "archmap --check rc=$? wall=$(($(date +%s)-t0))s | $(tail -1 $D/green/archmap_check.log)"
date
