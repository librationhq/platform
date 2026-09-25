#!/bin/bash
# The sixth records landing of 2026-09-24: a fresh cut from CURRENT origin/main carrying only the hand's record files.
# Run after the last product landing of the evening has merged. Prints what it did; opens no pull request by itself (the caller does).
set -e
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad
MAIN="/Users/deepankerseth/Work/Libration AI Platform"; C=/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923
W=/Users/deepankerseth/Work/.libration-platform-worktrees/land-records-6
git -C "$MAIN" fetch -q origin; git -C "$MAIN" worktree add -q -b claude/land-records-6-2026-09-24 "$W" origin/main; cd "$W"; B=$(git rev-parse --short HEAD); echo "base $B"
# 1. append-only records: main's copy must be a byte-prefix of the branch's/scratchpad's
prefix() { local f="$1" src="$2"; if git cat-file -e origin/main:"$f" 2>/dev/null; then local m; m=$(git show origin/main:"$f" | wc -c | tr -d ' '); [ "$(git show origin/main:"$f" | shasum | cut -c1-8)" = "$(head -c "$m" "$src" | shasum | cut -c1-8)" ] || { echo "NOT A PREFIX: $f — stop"; exit 3; }; fi; cp "$src" "$f"; echo "  appended: $f"; }
prefix exchange/RULINGS_2026-09-24.md "$C/exchange/RULINGS_2026-09-24.md"
prefix exchange/DOCKET-2026-09-24.md "$C/exchange/DOCKET-2026-09-24.md"
prefix evidence/NEXT_FREE.md "$C/evidence/NEXT_FREE.md"
mkdir -p exchange/digests; prefix exchange/digests/cost-ledger-2026-09-24.md "$S/cost-ledger-2026-09-24.md"
# 2. CHECKER_CHANGES: main's copy + the branch's §2 entry and note (main's §1 moved; the branch's §1 is older)
{ git show origin/main:exchange/CHECKER_CHANGES.md; printf '\n'; awk '/^## 2 · /{f=1} f' "$C/exchange/CHECKER_CHANGES.md"; } > exchange/CHECKER_CHANGES.md; echo "  rebuilt: exchange/CHECKER_CHANGES.md (main's + §2)"
# 3. new records: the doctrine, the two enacting packages (the branch's versions), the extractor, the door reports not on main
cp "$C/exchange/TESTING_DOCTRINE.md" exchange/; mkdir -p exchange/enacting-testing-doctrine-2026-09-24 && cp "$C"/exchange/enacting-testing-doctrine-2026-09-24/* exchange/enacting-testing-doctrine-2026-09-24/
for f in README.md COMMIT-MESSAGE-DRAFT.txt VISION-DECLARATION-DRAFT.md ACT-10-SECTION22.md apply_drafts.py apply_section22.py reseat_pins.py vault-mirror.py; do [ -f "$C/exchange/enacting-2026-09-24/$f" ] && cp "$C/exchange/enacting-2026-09-24/$f" exchange/enacting-2026-09-24/$f; done
cp "$S/door-account.sh" exchange/door-account.sh; chmod +x exchange/door-account.sh
mkdir -p evidence/doors/founder-enactment-2026-09-24 evidence/doors/records-5-2026-09-24
cp "$S/doors/founder-enactment-DOOR-4492.md" evidence/doors/founder-enactment-2026-09-24/DOOR-4492.md
cp "$S/doors/founder-enactment-b-DOOR-4502.md" evidence/doors/founder-enactment-2026-09-24/DOOR-4502.md
cp "$S/doors/records-5-DOOR-4497.md" evidence/doors/records-5-2026-09-24/DOOR-4497.md
echo "  new: TESTING_DOCTRINE.md, enacting-testing-doctrine-2026-09-24/, enacting-2026-09-24/ (cured), door-account.sh, DOOR-4492, DOOR-4502, DOOR-4497"
git status --short | wc -l | tr -d ' '
