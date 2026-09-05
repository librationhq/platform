#!/usr/bin/env bash
# THE FREE-TREE WINDOW for arc 3b's records landing. Usage: PR=<n> SHA=<7hex> bash free-tree-window-3b.sh
set -euo pipefail
S="/private/tmp/claude-501/-Users-deepankerseth-Downloads-O1-A-Docs/867fb47a-6af1-4091-a5bc-23ad94775163/scratchpad"
cd "/Users/deepankerseth/Work/Libration AI Platform"
: "${PR:?PR required}"; : "${SHA:?SHA required}"
[ "$(git branch --show-current)" = main ] || { echo "REFUSE: not on main"; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "REFUSE: tree dirty"; exit 1; }
[ "$(gh pr list --state open --json number -q length)" = 0 ] || { echo "REFUSE: a PR is open"; exit 1; }
[ "$(git rev-parse --short HEAD)" = "$SHA" ] || { echo "REFUSE: HEAD $(git rev-parse --short HEAD) != $SHA"; exit 1; }
test -f "$S/banner-arc3b.md" || { echo "REFUSE: banner-arc3b.md missing"; exit 1; }
sed -i '' "s/__PR__/$PR/g; s/__SHA__/$SHA/g" "$S/banner-arc3b.md" "$S/land-msg-arc3b-ledger.txt"
grep -q '__PR__\|__SHA__' "$S/banner-arc3b.md" "$S/land-msg-arc3b-ledger.txt" && { echo "REFUSE: placeholder left"; exit 1; }
python3 - "$S" <<'PY'
import sys
S=sys.argv[1]
p="fix_plan.md"; s=open(p,encoding="utf-8").read()
anchor="## Now (top unchecked item = next pass's work)\n\n"; assert s.count(anchor)==1, "Now anchor"
assert "ARC 3 OF THE BACK HALF LANDED" in s.split(anchor,1)[1][:700], "the arc-3 banner must sit directly below the anchor"
banner=open(f"{S}/banner-arc3b.md",encoding="utf-8").read().rstrip("\n")+"\n\n"
open(p,"w",encoding="utf-8").write(s.replace(anchor,anchor+banner,1))
print("banner inserted above the arc-3 banner")
PY
python3 "$S/window-3b-records-edits.py" "$(pwd)"
echo "=== read-back ==="
echo "  fix_plan: $(git diff --numstat fix_plan.md | awk '{print "+"$1" -"$2}') (additions only?)   3b banner: $(grep -c 'ARC 3b' fix_plan.md)   arc-3 below: $(grep -c 'ARC 3 OF THE BACK HALF LANDED' fix_plan.md)"
echo "  FORKS.md: $(git diff --numstat FORKS.md | awk '{print "+"$1" -"$2}') (expect +4 -2: the (B) sentence block)   YES sentence in F-009: $(awk '/^## F-009/,0' FORKS.md | grep -c 'bare `YES`')"
echo "  INVENTORY: $(git diff --numstat FORK_INVENTORY.md | awk '{print "+"$1" -"$2}')   F-009 clauses: $(grep -c 'F-009 (added 2026-09-02' FORK_INVENTORY.md) (expect 1, on the Batch-2 line: $(grep -c 'F-007 (added 2026-09-01.*F-009 (added 2026-09-02' FORK_INVENTORY.md))"
echo "  residue: $(git status --porcelain | wc -l | tr -d ' ') files (expect 3)"
echo "READY — gate with: nohup scripts/land.sh $S/land-msg-arc3b-ledger.txt > $S/land-capture-arc3b-ledger.txt 2>&1"
