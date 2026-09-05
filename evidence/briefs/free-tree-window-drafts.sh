#!/usr/bin/env bash
# THE FREE-TREE WINDOW for the drafts landing. Usage: bash free-tree-window-drafts.sh   (DRY=<dir> to run against copies)
set -euo pipefail
S="/private/tmp/claude-501/-Users-deepankerseth-Downloads-O1-A-Docs/867fb47a-6af1-4091-a5bc-23ad94775163/scratchpad"
if [ -n "${DRY:-}" ]; then D="$DRY"; else
  D="/Users/deepankerseth/Work/Libration AI Platform"; cd "$D"
  [ "$(git branch --show-current)" = main ] || { echo "REFUSE: not on main"; exit 1; }
  [ -z "$(git status --porcelain)" ] || { echo "REFUSE: tree dirty"; exit 1; }
  [ "$(gh pr list --state open --json number -q length)" = 0 ] || { echo "REFUSE: a PR is open"; exit 1; }
fi
mkdir -p "$D/exchange"
for pair in "seating-drafts-2026-09-02.md:SEATING_DRAFTS_2026-09-02.md" "d02-stems-draft-2026-09-02.md:D02_STEMS_DRAFT_2026-09-02.md" "sealed-workflow-diff-for-his-hand.md:SEALED_WORKFLOW_CHANGE_FOR_HIS_HAND_2026-09-02.md" "rulings-2026-09-02.md:RULINGS_2026-09-02.md" "program-2026-09-02.md:PROGRAM_2026-09-02.md"; do
  src="${pair%%:*}"; dst="${pair##*:}"
  test -f "$S/$src" || { echo "REFUSE: $src missing"; exit 1; }
  [ ! -e "$D/exchange/$dst" ] || { echo "REFUSE: exchange/$dst already exists"; exit 1; }
  cp "$S/$src" "$D/exchange/$dst"
done
python3 - "$S" "$D" <<'PY'
import sys
S, D = sys.argv[1], sys.argv[2]
p = f"{D}/fix_plan.md"; s = open(p, encoding="utf-8").read()
anchor = "## Now (top unchecked item = next pass's work)\n\n"; assert s.count(anchor) == 1, "Now anchor"
assert "THE FOUNDER'S TWENTY-TWO RULINGS" in s.split(anchor, 1)[1][:700], "the rulings banner must sit directly below the anchor"
b = open(f"{S}/banner-drafts.md", encoding="utf-8").read().rstrip("\n") + "\n\n"
assert b.startswith("> **⟢ 2026-09-02 · THE DRAFTS FOR HIS RATIFICATION"), "banner head"
open(p, "w", encoding="utf-8").write(s.replace(anchor, anchor + b, 1)); print("banner inserted above the rulings banner")
PY
echo "=== read-back ==="
if [ -z "${DRY:-}" ]; then
  echo "  fix_plan: $(git diff --numstat fix_plan.md | awk '{print "+"$1" -"$2}') (removed must be 0)   new files: $(git status --porcelain | grep -c '^?? exchange/')   residue: $(git status --porcelain | wc -l | tr -d ' ') (expect 6)"
  echo "READY — gate with: nohup scripts/land.sh $S/land-msg-drafts-ledger.txt > $S/land-capture-drafts.txt 2>&1"
else
  echo "  (dry) new files: $(ls "$D/exchange" | wc -l | tr -d ' ')   banner above rulings: $(awk '/^## Now \(top unchecked/{f=1;next} f&&/THE DRAFTS FOR HIS RATIFICATION/{print "yes";exit}' "$D/fix_plan.md")"
fi
