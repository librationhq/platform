#!/bin/bash
# door 4719: apply one maker sabotage diff to the scratch tree (uncommitted), cmp, run the seven, restore, prove clean.
S=/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4719
MD=/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/makers/governed-E27-cure-MAKER-4717/scratch-4717
W=$1
WT="$S/wt"
LOG="$S/sigma_$W.log"
: > "$LOG"
echo "HEAD $(git -C "$WT" rev-parse HEAD)" >> "$LOG"
echo "pre porcelain lines $(git -C "$WT" status --porcelain | wc -l | tr -d ' ')" >> "$LOG"
git -C "$WT" apply "$MD/sigma_$W.diff"; echo "apply exit=$?" >> "$LOG"
git -C "$WT" diff > "$S/sigma_$W.applied.diff"
cmp "$S/sigma_$W.applied.diff" "$MD/sigma_$W.diff"; echo "cmp applied vs maker diff exit=$?" >> "$LOG"
env -C "$WT" SPINE_TEST_WORKER=4719 python3 -B -m unittest -v $(cat "$S/seven.txt") >> "$LOG" 2>&1; echo "unittest exit=$?" >> "$LOG"
git -C "$WT" checkout -- db/migrations/0127_governed_emergency_handoff.sql packages/spine/triage/handoff.py
echo "restored: porcelain lines $(git -C "$WT" status --porcelain | wc -l | tr -d ' ')" >> "$LOG"
git -C "$WT" diff --quiet; echo "git diff --quiet exit=$?" >> "$LOG"
