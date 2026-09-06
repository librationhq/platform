#!/usr/bin/env bash
# THE WINDOW for the freeze remainder's landing: the maker's UNCOMMITTED change must be EXACTLY the two expected paths; inserts the ⟢ banner above the MANIFEST BINDS banner; the manifest must be untouched.
# Usage: SHA=<7hex main> bash free-tree-window-freeze-remainder.sh
set -euo pipefail
S="/private/tmp/claude-501/-Users-deepankerseth-Downloads-O1-A-Docs/867fb47a-6af1-4091-a5bc-23ad94775163/scratchpad"
D="/Users/deepankerseth/Work/Libration AI Platform"; cd "$D"
: "${SHA:?SHA required}"
EXPECT=$' M crucible/boot.sh\n M packages/spine/tests/test_crucible_boot.py'
[ "$(git branch --show-current)" = main ] || { echo "REFUSE: not on main"; exit 1; }
[ "$(git rev-parse --short HEAD)" = "$SHA" ] || { echo "REFUSE: HEAD $(git rev-parse --short HEAD) != $SHA"; exit 1; }
[ "$(git status --porcelain | sort)" = "$(printf '%s\n' "$EXPECT" | sort)" ] || { echo "REFUSE: dirty set is not the expected one:"; git status --porcelain; exit 1; }
[ -z "$(git diff --stat -- crucible/BOOK_0_MANIFEST.md)" ] || { echo "REFUSE: the manifest was touched"; exit 1; }
grep -q '^CRUCIBLE_TIP="<40-char sha, written at freeze>"$' crucible/boot.sh || { echo "REFUSE: the tip literal is not the placeholder"; exit 1; }
[ "$(shasum -a 256 crucible/boot.sh | cut -c1-16)" = "b2a3a88638617a10" ] || { echo "REFUSE: boot.sh is not the doored round-2 file"; exit 1; }
[ "$(shasum -a 256 packages/spine/tests/test_crucible_boot.py | cut -c1-16)" = "93202d3a53ffb75a" ] || { echo "REFUSE: the test is not the doored round-2 file"; exit 1; }
[ "$(grep -c '    def test_' packages/spine/tests/test_crucible_boot.py)" = 38 ] || { echo "REFUSE: def test_ count is not 38"; exit 1; }
[ "$(gh pr list --state open --json number -q length)" = 0 ] || { echo "REFUSE: a PR is open"; exit 1; }
test -f "$S/banner-freeze-remainder.txt" || { echo "REFUSE: banner missing"; exit 1; }
grep -q '__[A-Z_]*__' "$S/banner-freeze-remainder.txt" "$S/land-msg-freeze-remainder.txt" && { echo "REFUSE: placeholder left"; exit 1; }
python3 - "$S" "$D" <<'PY'
import sys, textwrap
S, D = sys.argv[1], sys.argv[2]
p = f"{D}/fix_plan.md"; s = open(p, encoding="utf-8").read()
anchor = "## Now (top unchecked item = next pass's work)\n\n"; assert s.count(anchor) == 1, "Now anchor"
assert "THE MANIFEST BINDS THE TWO DEPLOY SHEETS" in s.split(anchor, 1)[1][:400], "the MANIFEST BINDS banner must sit directly below the anchor"
t = open(f"{S}/banner-freeze-remainder.txt", encoding="utf-8").read().strip()
assert t.startswith("**⟢ 2026-09-03 · THE FREEZE REMAINDER CLOSED"), "banner head"
b = textwrap.fill(t, width=78, initial_indent="> ", subsequent_indent="> ", break_long_words=False, break_on_hyphens=False) + "\n\n"
open(p, "w", encoding="utf-8").write(s.replace(anchor, anchor + b, 1)); print("banner inserted above the MANIFEST BINDS banner")
PY
echo "=== read-back ==="
echo "  fix_plan: $(git diff --numstat fix_plan.md | awk '{print "+"$1" -"$2}') (removed must be 0)   banner top: $(awk '/^## Now \(top unchecked/{f=1;next} f&&/THE FREEZE REMAINDER CLOSED/{print "yes";exit}' fix_plan.md)   residue: $(git status --porcelain | wc -l | tr -d ' ') (expect 3)"
echo "READY — gate with: nohup scripts/land.sh $S/land-msg-freeze-remainder.txt > $S/land-capture-freeze-remainder.txt 2>&1"
