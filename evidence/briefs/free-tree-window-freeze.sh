#!/usr/bin/env bash
# THE WINDOW for the freeze mechanism's landing: the maker's UNCOMMITTED change must be EXACTLY the expected dirty set; this inserts the ⟢ banner above the RULING ② banner.
# Usage: SHA=<7hex main> EXPECT=$'<porcelain line 1>\n<porcelain line 2>' bash free-tree-window-freeze.sh
set -euo pipefail
S="/private/tmp/claude-501/-Users-deepankerseth-Downloads-O1-A-Docs/867fb47a-6af1-4091-a5bc-23ad94775163/scratchpad"
D="/Users/deepankerseth/Work/Libration AI Platform"; cd "$D"
: "${SHA:?SHA required}"; : "${EXPECT:?EXPECT required}"
[ "$(git branch --show-current)" = main ] || { echo "REFUSE: not on main"; exit 1; }
[ "$(git rev-parse --short HEAD)" = "$SHA" ] || { echo "REFUSE: HEAD $(git rev-parse --short HEAD) != $SHA"; exit 1; }
[ "$(git status --porcelain | sort)" = "$(printf '%s\n' "$EXPECT" | sort)" ] || { echo "REFUSE: dirty set is not the expected one:"; git status --porcelain; exit 1; }
python3 - <<'PY2' || { echo "REFUSE: the manifest's §4 fence or §2 tables differ from HEAD (--freeze ran on the real repo, or the bind list was edited)"; exit 1; }
import subprocess
h = subprocess.run(["git","show","HEAD:crucible/BOOK_0_MANIFEST.md"], capture_output=True, text=True, check=True).stdout
t = open("crucible/BOOK_0_MANIFEST.md", encoding="utf-8").read()
def fence4(s):
    i = s.index("## §4"); j = s.index("```", i); k = s.index("```", j + 3); return s[j:k + 3]
def tables2(s):
    i = s.index("## §2"); j = s.index("## §3"); return [l for l in s[i:j].split("\n") if l.startswith("|")]
assert fence4(h) == fence4(t), "§4 fence differs"
assert tables2(h) == tables2(t), "§2 tables differ"
assert "CRUCIBLE_TIP      0000000000000000000000000000000000000000" in t, "the placeholder tip is gone"
PY2
[ "$(gh pr list --state open --json number -q length)" = 0 ] || { echo "REFUSE: a PR is open"; exit 1; }
test -f "$S/banner-freeze.txt" || { echo "REFUSE: banner-freeze.txt missing"; exit 1; }
grep -q '__[A-Z_]*__' "$S/banner-freeze.txt" "$S/land-msg-freeze.txt" && { echo "REFUSE: placeholder left in the banner or the landing message"; exit 1; }
python3 - "$S" "$D" <<'PY'
import sys, textwrap
S, D = sys.argv[1], sys.argv[2]
p = f"{D}/fix_plan.md"; s = open(p, encoding="utf-8").read()
anchor = "## Now (top unchecked item = next pass's work)\n\n"; assert s.count(anchor) == 1, "Now anchor"
assert "RULING ② CORRECTED" in s.split(anchor, 1)[1][:400], "the RULING ② banner must sit directly below the anchor"
t = open(f"{S}/banner-freeze.txt", encoding="utf-8").read().strip()
assert t.startswith("**⟢ 2026-09-02 · THE FREEZE MECHANISM LANDED"), "banner head"
b = textwrap.fill(t, width=78, initial_indent="> ", subsequent_indent="> ", break_long_words=False, break_on_hyphens=False) + "\n\n"
open(p, "w", encoding="utf-8").write(s.replace(anchor, anchor + b, 1)); print("banner inserted above the RULING ② banner")
PY
echo "=== read-back ==="
echo "  fix_plan: $(git diff --numstat fix_plan.md | awk '{print "+"$1" -"$2}') (removed must be 0)   banner top: $(awk '/^## Now \(top unchecked/{f=1;next} f&&/THE FREEZE MECHANISM LANDED/{print "yes";exit}' fix_plan.md)   residue: $(git status --porcelain | wc -l | tr -d ' ') (expect the maker's set + 1)"
echo "READY — gate with: nohup scripts/land.sh $S/land-msg-freeze.txt > $S/land-capture-freeze.txt 2>&1"
