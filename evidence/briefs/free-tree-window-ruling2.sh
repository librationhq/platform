#!/usr/bin/env bash
# THE WINDOW for ruling ②'s landing: the maker's UNCOMMITTED Book V correction must be the ONLY dirty path; this inserts the ⟢ banner above the drafts banner. Usage: SHA=<7hex main> bash free-tree-window-ruling2.sh
set -euo pipefail
S="/private/tmp/claude-501/-Users-deepankerseth-Downloads-O1-A-Docs/867fb47a-6af1-4091-a5bc-23ad94775163/scratchpad"
D="/Users/deepankerseth/Work/Libration AI Platform"; cd "$D"
: "${SHA:?SHA required}"
[ "$(git branch --show-current)" = main ] || { echo "REFUSE: not on main"; exit 1; }
[ "$(git rev-parse --short HEAD)" = "$SHA" ] || { echo "REFUSE: HEAD $(git rev-parse --short HEAD) != $SHA"; exit 1; }
[ "$(git status --porcelain)" = " M crucible/BOOK_V_THE_GAP_LIST.md" ] || { echo "REFUSE: dirty set is not exactly the maker's Book V change:"; git status --porcelain; exit 1; }
[ "$(gh pr list --state open --json number -q length)" = 0 ] || { echo "REFUSE: a PR is open"; exit 1; }
test -f "$S/banner-ruling2.txt" || { echo "REFUSE: banner-ruling2.txt missing"; exit 1; }
grep -q '__[A-Z_]*__' "$S/banner-ruling2.txt" "$S/land-msg-ruling2.txt" && { echo "REFUSE: placeholder left in the banner or the landing message"; exit 1; }
python3 - "$S" "$D" <<'PY'
import sys, textwrap
S, D = sys.argv[1], sys.argv[2]
p = f"{D}/fix_plan.md"; s = open(p, encoding="utf-8").read()
anchor = "## Now (top unchecked item = next pass's work)\n\n"; assert s.count(anchor) == 1, "Now anchor"
assert "THE DRAFTS FOR HIS RATIFICATION" in s.split(anchor, 1)[1][:400], "the drafts banner must sit directly below the anchor"
t = open(f"{S}/banner-ruling2.txt", encoding="utf-8").read().strip()
assert t.startswith("**⟢ 2026-09-02 · RULING ② CORRECTED"), "banner head"
b = textwrap.fill(t, width=78, initial_indent="> ", subsequent_indent="> ", break_long_words=False, break_on_hyphens=False) + "\n\n"
open(p, "w", encoding="utf-8").write(s.replace(anchor, anchor + b, 1)); print("banner inserted above the drafts banner")
PY
echo "=== read-back ==="
echo "  fix_plan: $(git diff --numstat fix_plan.md | awk '{print "+"$1" -"$2}') (removed must be 0)   banner top: $(awk '/^## Now \(top unchecked/{f=1;next} f&&/RULING ② CORRECTED/{print "yes";exit}' fix_plan.md)   Book V: $(git diff --numstat crucible/BOOK_V_THE_GAP_LIST.md | awk '{print "+"$1" -"$2}')   residue: $(git status --porcelain | wc -l | tr -d ' ') (expect 2)"
echo "READY — gate with: nohup scripts/land.sh $S/land-msg-ruling2.txt > $S/land-capture-ruling2.txt 2>&1"
