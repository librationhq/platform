*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

#!/bin/bash
# Maker 4677's sequential module runner: one module per process, one container (worker 4677).
WT="~/Work/.libration-platform-worktrees/gh-cut-c-performer-4677"
S="/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4677"
out="$S/$1"; shift
: > "$out/summary.txt"
for m in "$@"; do
  start=$(date +%s)
  env -C "$WT" SPINE_TEST_WORKER=4677 timeout 1750 python3 -B -m unittest -v "packages.spine.tests.$m" > "$out/$m.log" 2>&1
  rc=$?
  end=$(date +%s)
  echo "$m rc=$rc wall=$((end-start))s | $(grep -E '^Ran ' "$out/$m.log" | tail -1) | $(grep -E '^(OK|FAILED)' "$out/$m.log" | tail -1)" >> "$out/summary.txt"
done
echo DONE >> "$out/summary.txt"
