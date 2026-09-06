#!/usr/bin/env bash
# THE FREE-TREE WINDOW for ARC 5b's records landing. Usage: PR=<n> SHA=<7hex> bash free-tree-window-arc5b.sh   (DRY=<dir> to run against copies)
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
for f in banner-arc5b.md banner-rulings.md land-msg-arc5b-ledger.txt; do test -f "$S/$f" || { echo "REFUSE: $f missing"; exit 1; }; done
if [ -n "${DRY:-}" ]; then B="$D"; cp "$S/banner-arc5b.md" "$S/banner-rulings.md" "$S/land-msg-arc5b-ledger.txt" "$B/"; else B="$S"; fi
sed -i '' "s/__PR__/$PR/g; s/__SHA__/$SHA/g" "$B/banner-arc5b.md" "$B/banner-rulings.md" "$B/land-msg-arc5b-ledger.txt"
grep -q '__PR__\|__SHA__' "$B/banner-arc5b.md" "$B/banner-rulings.md" "$B/land-msg-arc5b-ledger.txt" && { echo "REFUSE: placeholder left"; exit 1; }
python3 - "$B" "$D" <<'PY'
import sys
S, D = sys.argv[1], sys.argv[2]
p = f"{D}/fix_plan.md"; s = open(p, encoding="utf-8").read()
anchor = "## Now (top unchecked item = next pass's work)\n\n"; assert s.count(anchor) == 1, "Now anchor"
assert "ARC 5 OF THE BACK HALF LANDED" in s.split(anchor, 1)[1][:700], "the ARC 5 banner must sit directly below the anchor"
b5 = open(f"{S}/banner-arc5b.md", encoding="utf-8").read().rstrip("\n") + "\n\n"
br = open(f"{S}/banner-rulings.md", encoding="utf-8").read().rstrip("\n") + "\n\n"
assert b5.startswith("> **⟢ 2026-09-02 · ARC 5b") and br.startswith("> **⟢ 2026-09-02 · THE FOUNDER'S TWENTY-TWO RULINGS"), "banner heads"
open(p, "w", encoding="utf-8").write(s.replace(anchor, anchor + br + b5, 1))
print("two banners inserted above the ARC 5 banner: the rulings, then ARC 5b")
PY
python3 "$S/window-arc5b-records-edits.py" "$D"
echo "=== read-back ==="
if [ -z "${DRY:-}" ]; then
  echo "  fix_plan: $(git diff --numstat fix_plan.md | awk '{print "+"$1" -"$2}') (removed must be 0)   rulings banner: $(git diff fix_plan.md | grep -c "^+.*THE FOUNDER'S TWENTY-TWO RULINGS")   5b banner: $(git diff fix_plan.md | grep -c '^+.*ARC 5b OF THE BACK HALF')   ARC 5 below: $(grep -c 'ARC 5 OF THE BACK HALF LANDED' fix_plan.md)"
  echo "  FORKS.md: $(git diff --numstat FORKS.md | awk '{print "+"$1" -"$2}') (credits +6 -4; five headings -5 +5; header -1 +1; five ruling blocks)   struck credits: $(grep -c '~~0070/0073~~' FORKS.md)   RULED headings: $(grep -c -- '— RULED 2026-09-02 —' FORKS.md)   rulings: $(grep -c 'Ruling (2026-09-02, the founder, final)' FORKS.md)   OPEN left: $(grep -c -- '— OPEN —' FORKS.md)   header 0/11: $(grep -c '^\*\*Open forks: 0 · Ruled: 11' FORKS.md)"
  echo "  QUESTIONS file: $(git diff --numstat exchange/QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md | awk '{print "+"$1" -"$2}') (removed must be 0)   rulings: $(grep -c 'Ruling (2026-09-02, the founder, final)' exchange/QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md)"
  echo "  the record: $(git diff --numstat exchange/THE_BLIND_INVESTIGATION_2026-09-01.md | awk '{print "+"$1" -"$2}') (removed must be 0)   §9: $(grep -c '^## §9' exchange/THE_BLIND_INVESTIGATION_2026-09-01.md)"
  echo "  INVENTORY: $(git diff --numstat FORK_INVENTORY.md | awk '{print "+"$1" -"$2}') (expect +1 -1)   RULED marks (occurrences, expect 5): $(grep -o 'RULED 2026-09-02: (A)' FORK_INVENTORY.md | wc -l | tr -d ' ')"
  echo "  residue: $(git status --porcelain | wc -l | tr -d ' ') files (expect 5)"
  echo "READY — gate with: nohup scripts/land.sh $S/land-msg-arc5b-ledger.txt > $S/land-capture-arc5b-ledger.txt 2>&1"
else
  echo "  (dry) struck credits: $(grep -c '~~0070/0073~~' "$D/FORKS.md")  RULED headings: $(grep -c -- '— RULED 2026-09-02 —' "$D/FORKS.md")  rulings: $(grep -c 'Ruling (2026-09-02, the founder, final)' "$D/FORKS.md")  OPEN left: $(grep -c -- '— OPEN —' "$D/FORKS.md")  header0/11: $(grep -c '^\*\*Open forks: 0 · Ruled: 11' "$D/FORKS.md")  inventory RULED: $(grep -o 'RULED 2026-09-02: (A)' "$D/FORK_INVENTORY.md" | wc -l | tr -d ' ')  Q rulings: $(grep -c 'Ruling (2026-09-02, the founder, final)' "$D/exchange/QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md")  §9: $(grep -c '^## §9' "$D/exchange/THE_BLIND_INVESTIGATION_2026-09-01.md")  banners above ARC 5: $(awk '/^## Now \(top unchecked/{f=1;next} f&&/THE FOUNDER.S TWENTY-TWO RULINGS/{r=1} f&&r&&/ARC 5b OF THE BACK HALF/{print "rulings then 5b";exit}' "$D/fix_plan.md")"
fi
