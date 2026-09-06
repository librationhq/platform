#!/usr/bin/env bash
# THE WINDOW for the manifest rows records landing: applies window-manifest-rows.py on a CLEAN main, then inserts the ⟢ banner above the FREEZE HARDENED banner.
# Usage: SHA=<7hex main> bash free-tree-window-manifest-rows.sh
set -euo pipefail
S="/private/tmp/claude-501/-Users-deepankerseth-Downloads-O1-A-Docs/867fb47a-6af1-4091-a5bc-23ad94775163/scratchpad"
D="/Users/deepankerseth/Work/Libration AI Platform"; cd "$D"
: "${SHA:?SHA required}"
[ "$(git branch --show-current)" = main ] || { echo "REFUSE: not on main"; exit 1; }
[ "$(git rev-parse --short HEAD)" = "$SHA" ] || { echo "REFUSE: HEAD $(git rev-parse --short HEAD) != $SHA"; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "REFUSE: tree dirty"; exit 1; }
[ "$(gh pr list --state open --json number -q length)" = 0 ] || { echo "REFUSE: a PR is open"; exit 1; }
grep -q '__[A-Z_]*__' "$S/banner-manifest-rows.txt" "$S/land-msg-manifest-rows.txt" && { echo "REFUSE: placeholder left"; exit 1; }
python3 "$S/window-manifest-rows.py" "$D"
python3 - "$S" "$D" <<'PY'
import sys, textwrap
S, D = sys.argv[1], sys.argv[2]
p = f"{D}/fix_plan.md"; s = open(p, encoding="utf-8").read()
anchor = "## Now (top unchecked item = next pass's work)\n\n"; assert s.count(anchor) == 1, "Now anchor"
assert "THE FREEZE HARDENED" in s.split(anchor, 1)[1][:400], "the FREEZE HARDENED banner must sit directly below the anchor"
t = open(f"{S}/banner-manifest-rows.txt", encoding="utf-8").read().strip()
assert t.startswith("**⟢ 2026-09-02 · THE MANIFEST BINDS THE TWO DEPLOY SHEETS"), "banner head"
b = textwrap.fill(t, width=78, initial_indent="> ", subsequent_indent="> ", break_long_words=False, break_on_hyphens=False) + "\n\n"
open(p, "w", encoding="utf-8").write(s.replace(anchor, anchor + b, 1)); print("banner inserted above the FREEZE HARDENED banner")
PY
echo "=== read-back ==="
echo "  fix_plan: $(git diff --numstat fix_plan.md | awk '{print "+"$1" -"$2}') (removed must be 0)   manifest: $(git diff --numstat crucible/BOOK_0_MANIFEST.md | awk '{print "+"$1" -"$2}') (expect +2 -2)   residue: $(git status --porcelain | wc -l | tr -d ' ') (expect 2)"
echo "READY — gate with: nohup scripts/land.sh $S/land-msg-manifest-rows.txt > $S/land-capture-manifest-rows.txt 2>&1"
