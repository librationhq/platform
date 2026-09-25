#!/bin/bash
# Landing M-3 (the architecture map; instrument under ruling 64): cut from CURRENT origin/main, cherry-pick the maker's five commits, add the records, check, push, open the pull request. STOPS before any merge (ruling 114).
set -eo pipefail
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad; MAIN="/Users/deepankerseth/Work/Libration AI Platform"; W=/Users/deepankerseth/Work/.libration-platform-worktrees/land-m3
grep -q "⟦" "$S/checker-changes-entry-3.md" && { echo "REFUSED: the register entry still carries a placeholder"; exit 2; }
git -C "$MAIN" fetch -q origin; git -C "$MAIN" worktree add -q -b claude/land-m3-archmap-2026-09-25 "$W" origin/main; B=$(git -C "$W" rev-parse --short HEAD); echo "base $B"
git -C "$W" cherry-pick -x ca81aaf6 02e5664c eb58d6f3 1cadb439 450eb1a8 df2dab34 042718c9 >/dev/null && echo "cherry-picked 7 commits"
# the map must be byte-equal at THIS base (main may have moved since the maker's tip)
if ! python3 "$W/tools/archmap.py" --check >/dev/null 2>&1; then python3 "$W/tools/archmap.py" > "$W/ARCHITECTURE_MAP.md"; echo "  map regenerated at base $B (main had moved)"; fi
# the records: the register entry appended to main's copy; the door reports; the maker report; the log line
git -C "$W" show origin/main:exchange/CHECKER_CHANGES.md > "$W/exchange/CHECKER_CHANGES.md"; cat "$S/checker-changes-entry-3.md" >> "$W/exchange/CHECKER_CHANGES.md"
mkdir -p "$W/evidence/doors/m3-archmap-2026-09-25" "$W/evidence/makers/m3-archmap-2026-09-25"
cp "$S/doors/m3-archmap-DOOR-4531.md" "$W/evidence/doors/m3-archmap-2026-09-25/DOOR-4531.md"; cp "$S/doors/m3-archmap-BYPASS-4532.md" "$W/evidence/doors/m3-archmap-2026-09-25/BYPASS-4532.md"; cp "$S/makers/m3-archmap-MAKER-4529.md" "$W/evidence/makers/m3-archmap-2026-09-25/MAKER-4529.md"
git -C "$W" show origin/main:session/HANDOFF_LOG.md > "$W/session/HANDOFF_LOG.md"; printf -- '\n## %s — landing M-3: the architecture map generated from the tree (tools/archmap.py, ARCHITECTURE_MAP.md, test_archmap.py; maker 4529; door 4531 SAFE, bypass door 4532 NO; register entry 3) — cut from main %s; rulings 64 and 89\n' "$(TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M IST')" "$B" >> "$W/session/HANDOFF_LOG.md"
git -C "$W" add -A && git -C "$W" commit -q -F - <<MSG
evidence, exchange: M-3's doors (4531 SAFE, bypass 4532 NO), the maker's report, register entry 3, the log line

The architecture map generated from the tree lands under ruling 64 (one ordinary door, one bypass door, the register entry with its revert path) and ruling 89 (green CI, one non-builder review). THE_MEASURING_SYSTEM §2.5; rulings 107–109 of 2026-09-25.

Landing-Basis: unattended · rulings 64 89 107 108 109 · exchange/RULINGS_2026-09-25.md
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc
MSG
env -C "$W" PYTHONPATH="$W" python3 -m unittest packages.spine.tests.test_archmap 2>&1 | tail -1
python3 "$W/evals/check_landing.py" --base origin/main --head HEAD; rc=$?; [ $rc -eq 0 ] || { echo "REFUSED by the checker (rc=$rc); nothing pushed"; exit $rc; }
git -C "$W" push -q -u origin claude/land-m3-archmap-2026-09-25 && echo "pushed"
echo "NEXT: gh pr create (body = the commit bodies + the review line + the attribution footer); CI; merge after green by the hand at the keyboard (ruling 114)."
