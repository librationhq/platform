#!/usr/bin/env bash
# THE WINDOW for the handoff CURE: two replaced files into exchange/ + one banner at the top of fix_plan.md's ## Now.
# Usage: SHA=<7hex main> bash free-tree-window-handoff-cure.sh
set -euo pipefail
S="/Users/deepankerseth/Work/libration-campaign"
D="/Users/deepankerseth/Work/Libration AI Platform"; cd "$D"
: "${SHA:?SHA required}"
[ "$(git branch --show-current)" = main ] || { echo "REFUSE: not on main"; exit 1; }
[ "$(git rev-parse --short HEAD)" = "$SHA" ] || { echo "REFUSE: HEAD $(git rev-parse --short HEAD) != $SHA"; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "REFUSE: tree dirty"; exit 1; }
[ "$(gh pr list --state open --json number -q length)" = 0 ] || { echo "REFUSE: a PR is open"; exit 1; }
grep -q '__[A-Z_]*__' "$S/banner-handoff-cure.txt" "$S/land-msg-handoff-cure.txt" && { echo "REFUSE: placeholder left"; exit 1; }
for f in exchange/THE_HANDOFF.md exchange/check_handoff.py; do
  [ -e "$D/$f" ] || { echo "REFUSE: $f should already exist — this is a cure, not a first landing"; exit 1; }
done
for f in "$S/THE_HANDOFF.md" "$S/CODEX_BOOT.md" "$S/check_handoff.py"; do
  [ -s "$f" ] || { echo "REFUSE: source missing or empty: $f"; exit 1; }
done
cp "$S/THE_HANDOFF.md"   "$D/exchange/THE_HANDOFF.md"
cp "$S/check_handoff.py" "$D/exchange/check_handoff.py"
python3 - "$S" "$D" <<'PY'
import sys, textwrap
S, D = sys.argv[1], sys.argv[2]
p = f"{D}/fix_plan.md"; s = open(p, encoding="utf-8").read()
anchor = "## Now (top unchecked item = next pass's work)\n\n"; assert s.count(anchor) == 1, "Now anchor"
assert "THE CAMPAIGN'S BOOT PACKAGE ENTERS THE REPOSITORY" in s.split(anchor, 1)[1][:400], "the LETTER banner must sit directly below the anchor"
t = open(f"{S}/banner-handoff-cure.txt", encoding="utf-8").read().strip()
assert t.startswith("**⟢ 2026-09-05 · THE BOOT PACKAGE'S CHECKER PINNED TO A COMMIT"), "banner head"
b = textwrap.fill(t, width=78, initial_indent="> ", subsequent_indent="> ", break_long_words=False, break_on_hyphens=False) + "\n\n"
open(p, "w", encoding="utf-8").write(s.replace(anchor, anchor + b, 1)); print("banner inserted above the LETTER banner")
PY
echo "=== read-back ==="
echo "  fix_plan: $(git diff --numstat fix_plan.md | awk '{print "+"$1" -"$2}') (removed must be 0)   new: $(git status --porcelain | grep -c '^??')   modified: $(git status --porcelain | grep -c '^ M')"
git status --porcelain
echo "READY — gate with: nohup scripts/land.sh $S/land-msg-handoff-cure.txt > $S/captures/land-capture-handoff-cure-2.txt 2>&1"
