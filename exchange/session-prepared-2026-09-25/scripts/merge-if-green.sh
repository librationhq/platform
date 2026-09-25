#!/bin/bash
# Merge a pull request only when BOTH required checks are present and pass (the oracle and the deterministic checker); ruling 89 (green CI + one non-builder review, which the hand confirms before calling this) and ruling 114 (a live turn's act). Usage: merge-if-green.sh <pr>
n="$1"; s=$(gh pr checks "$n" --repo librationhq/platform --json name,bucket 2>/dev/null) || { echo "no checks read"; exit 2; }
ok=$(jq -r '[.[] | select(.name=="success-condition (the oracle)" or .name=="the deterministic checker")] | (length==2 and all(.bucket=="pass"))' <<<"$s")
[ "$ok" = "true" ] || { echo "not yet: $(jq -r '[.[] | select(.bucket!="pass") | "\(.name): \(.bucket)"] | join("; ")' <<<"$s")"; exit 1; }
gh pr merge "$n" --repo librationhq/platform --rebase --delete-branch 2>&1 | tail -1
