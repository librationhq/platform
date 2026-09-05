#!/usr/bin/env bash
# THE WINDOW for the letter records landing: copies the staging into the repo on a CLEAN main, amends the manifest's letter row (one line), inserts the ⟢ banner above the FREEZE REMAINDER banner.
# Usage: SHA=<7hex main> bash free-tree-window-letter-records.sh
set -euo pipefail
S="/Users/deepankerseth/Work/libration-campaign"
D="/Users/deepankerseth/Work/Libration AI Platform"; R="$S/records-2026-09-03/staging"; cd "$D"
: "${SHA:?SHA required}"
[ "$(git branch --show-current)" = main ] || { echo "REFUSE: not on main"; exit 1; }
[ "$(git rev-parse --short HEAD)" = "$SHA" ] || { echo "REFUSE: HEAD $(git rev-parse --short HEAD) != $SHA"; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "REFUSE: tree dirty"; exit 1; }
[ "$(gh pr list --state open --json number -q length)" = 0 ] || { echo "REFUSE: a PR is open"; exit 1; }
grep -q '__[A-Z_]*__' "$S/banner-letter-records.txt" "$S/land-msg-letter-records.txt" && { echo "REFUSE: placeholder left"; exit 1; }
[ "$(find "$R" -type f | wc -l | tr -d ' ')" = 32 ] || { echo "REFUSE: staging is not 32 files"; exit 1; }
# every staged path must be NEW in the repo — a cp -R would otherwise overwrite silently (banner door L9)
COLLIDE=0
while IFS= read -r f; do
  if [ -e "$D/$f" ]; then echo "REFUSE: $f already exists in the repo"; COLLIDE=1; fi
done <<< "$(cd "$R" && find . -type f | sed 's|^\./||')"
[ "$COLLIDE" = 0 ] || exit 1
cp -R "$R/crucible/." "$D/crucible/"; cp -R "$R/exchange/." "$D/exchange/"
python3 - "$S" "$D" <<'PY'
import sys, textwrap
S, D = sys.argv[1], sys.argv[2]
p = f"{D}/crucible/BOOK_0_MANIFEST.md"; s = open(p, encoding="utf-8").read()
old = "| `crucible/THE_FOUNDERS_LETTER.md` | ⚠ **not yet written** — comes by INTERVIEW (D-087a):"
assert s.count(old) == 1, "letter row"
new = "| `crucible/THE_FOUNDERS_LETTER.md` | ⚠ ~~not yet written~~ written (marker amended 2026-09-03: entered on his word, ruling 29 — the interview's answers verbatim, assembled and marked) — comes by INTERVIEW (D-087a):"
open(p, "w", encoding="utf-8").write(s.replace(old, new, 1)); print("manifest row amended")
p = f"{D}/fix_plan.md"; s = open(p, encoding="utf-8").read()
anchor = "## Now (top unchecked item = next pass's work)\n\n"; assert s.count(anchor) == 1, "Now anchor"
assert "THE FREEZE REMAINDER CLOSED" in s.split(anchor, 1)[1][:400], "the FREEZE REMAINDER banner must sit directly below the anchor"
t = open(f"{S}/banner-letter-records.txt", encoding="utf-8").read().strip()
assert t.startswith("**⟢ 2026-09-03 · THE FOUNDER'S LETTER ENTERS THE BOOK"), "banner head"
b = textwrap.fill(t, width=78, initial_indent="> ", subsequent_indent="> ", break_long_words=False, break_on_hyphens=False) + "\n\n"
open(p, "w", encoding="utf-8").write(s.replace(anchor, anchor + b, 1)); print("banner inserted above the FREEZE REMAINDER banner")
PY
echo "=== read-back ==="
echo "  fix_plan: $(git diff --numstat fix_plan.md | awk '{print "+"$1" -"$2}') (removed must be 0)   manifest: $(git diff --numstat crucible/BOOK_0_MANIFEST.md | awk '{print "+"$1" -"$2}') (expect +1 -1)   new files: $(git status --porcelain | grep -c '^??')   modified: $(git status --porcelain | grep -c '^ M')   (expect 34 paths in all: 32 new + 2 modified; untracked dirs count as one each)"
git status --porcelain | head -12
echo "READY — gate with: nohup scripts/land.sh $S/land-msg-letter-records.txt > $S/land-capture-letter-records.txt 2>&1"
