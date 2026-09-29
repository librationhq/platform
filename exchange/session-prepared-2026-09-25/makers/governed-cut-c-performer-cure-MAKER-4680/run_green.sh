*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

#!/bin/bash
# Maker 4680's sequential module runner: one container (worker 4680), from WT's root.
WT=~/Work/.libration-platform-worktrees/gh-cut-c-performer-cure-4680
OUT=$1; shift
: > "$OUT/summary.txt"
for m in "$@"; do
  start=$(date +%s)
  env -C "$WT" SPINE_TEST_WORKER=4680 python3 -B -m unittest -v "packages.spine.tests.$m" > "$OUT/$m.log" 2>&1
  rc=$?
  wall=$(( $(date +%s) - start ))
  ran=$(grep -E '^Ran [0-9]+ tests? in' "$OUT/$m.log" | tail -1)
  verdict=$(grep -E '^(OK|FAILED)' "$OUT/$m.log" | tail -1)
  echo "$m rc=$rc wall=${wall}s | $ran | $verdict" >> "$OUT/summary.txt"
done
echo DONE >> "$OUT/summary.txt"
