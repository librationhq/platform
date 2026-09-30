#!/bin/bash
# door 4719: W1p on one reverted tree — apply the maker's diff uncommitted, cmp, run, restore, prove clean.
S=/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4719
MD=/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/makers/governed-E27-cure-MAKER-4717/scratch-4717
T=$1
WT="$S/wt"
{
echo "HEAD $(git -C "$WT" rev-parse HEAD) pre porcelain $(git -C "$WT" status --porcelain | wc -l | tr -d ' ')"
git -C "$WT" apply "$MD/w1p_$T.diff"; echo "apply exit=$?"
git -C "$WT" diff > "$S/w1p_$T.applied.diff"
cmp "$S/w1p_$T.applied.diff" "$MD/w1p_$T.diff"; echo "cmp exit=$?"
git -C "$WT" diff --numstat
SPINE_TEST_WORKER=4719 python3 -B "$S/e27_w1p_evidence_4719.py" "$T" "$WT" 2>&1; echo "run exit=$?"
git -C "$WT" checkout -- db/migrations/0127_governed_emergency_handoff.sql packages/spine/triage/handoff.py
echo "restored: porcelain lines $(git -C "$WT" status --porcelain | wc -l | tr -d ' ')"
git -C "$WT" diff --quiet; echo "git diff --quiet exit=$?"
} > "$S/w1p_$T.log" 2>&1
