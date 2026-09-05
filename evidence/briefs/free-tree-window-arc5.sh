#!/usr/bin/env bash
# THE FREE-TREE WINDOW for ARC 5's records landing. Usage: PR=<n> SHA=<7hex> bash free-tree-window-arc5.sh   (DRY=<dir> to run against copies)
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
test -f "$S/banner-arc5.md" || { echo "REFUSE: banner-arc5.md missing"; exit 1; }
sed -i '' "s/__PR__/$PR/g; s/__SHA__/$SHA/g" "$S/banner-arc5.md" "$S/land-msg-arc5-ledger.txt"
grep -q '__PR__\|__SHA__' "$S/banner-arc5.md" "$S/land-msg-arc5-ledger.txt" && { echo "REFUSE: placeholder left"; exit 1; }
python3 - "$S" "$D" <<'PY'
import sys
S, D = sys.argv[1], sys.argv[2]
p = f"{D}/fix_plan.md"; s = open(p, encoding="utf-8").read()
anchor = "## Now (top unchecked item = next pass's work)\n\n"; assert s.count(anchor) == 1, "Now anchor"
assert "ARC 4a OF THE BACK HALF LANDED" in s.split(anchor, 1)[1][:700], "the 4a banner must sit directly below the anchor"
banner = open(f"{S}/banner-arc5.md", encoding="utf-8").read().rstrip("\n") + "\n\n"
assert banner.startswith("> **⟢ 2026-09-02 · ARC 5"), "banner head"
open(p, "w", encoding="utf-8").write(s.replace(anchor, anchor + banner, 1))
print("banner inserted above the 4a banner")
PY
test -f "$S/F-011-entry.md" || { echo "REFUSE: F-011-entry.md missing"; exit 1; }
python3 "$S/window-arc5-records-edits.py" "$D" "$S/F-011-entry.md"
echo "=== read-back ==="
if [ -z "${DRY:-}" ]; then
  echo "  fix_plan: $(git diff --numstat fix_plan.md | awk '{print "+"$1" -"$2}') (removed must be 0)   ARC 5 banner: $(git diff fix_plan.md | grep -c '^+.*ARC 5 OF THE BACK HALF')   4a below: $(grep -c 'ARC 4a OF THE BACK HALF LANDED' fix_plan.md)"
  echo "  FORKS.md: $(git diff --numstat FORKS.md | awk '{print "+"$1" -"$2}') (expect +55 -3: the (A) span -2+4, the header -1+1, F-011 +50)   struck walk.py: $(grep -c '~~`walk.py`~~' FORKS.md)   F-011 sections: $(grep -c '^## F-011 ·' FORKS.md)   header5: $(grep -c '^\*\*Open forks: 5 (' FORKS.md)"
  echo "  INVENTORY: $(git diff --numstat FORK_INVENTORY.md | awk '{print "+"$1" -"$2}') (expect +1 -1)   struck walk.py: $(grep -c '~~`walk.py`~~' FORK_INVENTORY.md)"
  echo "  residue: $(git status --porcelain | wc -l | tr -d ' ') files (expect 3)"
  echo "READY — gate with: nohup scripts/land.sh $S/land-msg-arc5-ledger.txt > $S/land-capture-arc5-ledger.txt 2>&1"
else
  echo "  (dry) F-011: $(grep -c '^## F-011 ·' "$D/FORKS.md")  header5: $(grep -c '^\*\*Open forks: 5 (' "$D/FORKS.md")  struck in FORKS: $(grep -c '~~`walk.py`~~' "$D/FORKS.md")  struck in INVENTORY: $(grep -c '~~`walk.py`~~' "$D/FORK_INVENTORY.md")  banner above 4a: $(awk '/^## Now \(top unchecked/{f=1;next} f&&/ARC 5 OF THE BACK HALF/{print "yes";exit}' "$D/fix_plan.md")"
fi
