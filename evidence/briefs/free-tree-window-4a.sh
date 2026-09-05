#!/usr/bin/env bash
# THE FREE-TREE WINDOW for arc 4a's records landing. Usage: PR=<n> SHA=<7hex> bash free-tree-window-4a.sh   (DRY=<dir> to run against copies)
set -euo pipefail
S="/private/tmp/claude-501/-Users-deepankerseth-Downloads-O1-A-Docs/867fb47a-6af1-4091-a5bc-23ad94775163/scratchpad"
: "${PR:?PR required}"; : "${SHA:?SHA required}"
if [ -n "${DRY:-}" ]; then D="$DRY"; else
  D="/Users/deepankerseth/Work/Libration AI Platform"; cd "$D"
  [ "$(git branch --show-current)" = main ] || { echo "REFUSE: not on main"; exit 1; }
  [ -z "$(git status --porcelain)" ] || { echo "REFUSE: tree dirty"; exit 1; }
  [ "$(gh pr list --state open --json number -q length)" = 0 ] || { echo "REFUSE: a PR is open"; exit 1; }
  [ "$(git rev-parse --short HEAD)" = "$SHA" ] || { echo "REFUSE: HEAD $(git rev-parse --short HEAD) != $SHA"; exit 1; }
fi
test -f "$S/banner-arc4a.md" || { echo "REFUSE: banner-arc4a.md missing"; exit 1; }
test -f "$S/F-010-entry.md" || { echo "REFUSE: F-010-entry.md missing"; exit 1; }
sed -i '' "s/__PR__/$PR/g; s/__SHA__/$SHA/g" "$S/banner-arc4a.md" "$S/land-msg-arc4a-ledger.txt"
grep -q '__PR__\|__SHA__' "$S/banner-arc4a.md" "$S/land-msg-arc4a-ledger.txt" && { echo "REFUSE: placeholder left"; exit 1; }
python3 - "$S" "$D" <<'PY'
import sys
S, D = sys.argv[1], sys.argv[2]
p = f"{D}/fix_plan.md"; s = open(p, encoding="utf-8").read()
anchor = "## Now (top unchecked item = next pass's work)\n\n"; assert s.count(anchor) == 1, "Now anchor"
assert "ARC 3b OF THE BACK HALF LANDED" in s.split(anchor, 1)[1][:700], "the 3b banner must sit directly below the anchor"
banner = open(f"{S}/banner-arc4a.md", encoding="utf-8").read().rstrip("\n") + "\n\n"
assert banner.startswith("> **⟢ 2026-09-02 · ARC 4a"), "banner head"
open(p, "w", encoding="utf-8").write(s.replace(anchor, anchor + banner, 1))
print("banner inserted above the 3b banner")
PY
python3 "$S/window-4a-records-edits.py" "$D" "$S/F-010-entry.md"
echo "=== read-back ==="
if [ -z "${DRY:-}" ]; then
  echo "  fix_plan: $(git diff --numstat fix_plan.md | awk '{print "+"$1" -"$2}') (removed must be 0)   4a banner: $(git diff fix_plan.md | grep -c '^+.*ARC 4a OF THE BACK HALF')   3b below: $(grep -c 'ARC 3b OF THE BACK HALF LANDED' fix_plan.md)"
  echo "  FORKS.md: $(git diff --numstat FORKS.md | awk '{print "+"$1" -"$2}') (removed must be 1: the header)   F-010 sections: $(grep -c '^## F-010 ·' FORKS.md)   header: $(grep -c '^\*\*Open forks: 4 (' FORKS.md)"
  echo "  INVENTORY: $(git diff --numstat FORK_INVENTORY.md | awk '{print "+"$1" -"$2}') (expect +1 -1)   F-010 clause on the Batch-2 line beside F-009: $(grep -c 'F-009 (added 2026-09-02.*F-010 (added 2026-09-02' FORK_INVENTORY.md)"
  echo "  residue: $(git status --porcelain | wc -l | tr -d ' ') files (expect 3)"
  echo "READY — gate with: nohup scripts/land.sh $S/land-msg-arc4a-ledger.txt > $S/land-capture-arc4a-ledger.txt 2>&1"
else
  echo "  (dry) F-010 sections: $(grep -c '^## F-010 ·' "$D/FORKS.md")  header4: $(grep -c '^\*\*Open forks: 4 (' "$D/FORKS.md")  inventory beside F-009: $(grep -c 'F-009 (added 2026-09-02.*F-010 (added 2026-09-02' "$D/FORK_INVENTORY.md")  banner above 3b: $(awk '/^## Now \(top unchecked/{f=1;next} f&&/ARC 4a OF THE BACK HALF/{print "yes";exit}' "$D/fix_plan.md")"
fi
