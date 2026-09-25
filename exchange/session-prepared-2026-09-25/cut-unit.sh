#!/bin/bash
# A unit landing under ruling 89 (or 64): cut from CURRENT origin/main, cherry-pick the maker's commits, regenerate the architecture map if the tree has the generator, add the records, check, push. STOPS before any merge (ruling 114).
# Usage: bash cut-unit.sh <branch-suffix> <evidence-dir> "<log line text>" "<commit subject>" "<commit body>" "<landing-basis>" <sha1> [sha2 ...]
#   doors/makers: copy the report files listed in the env var REPORTS as "src:dst" pairs separated by spaces (dst relative to the worktree).
set -eo pipefail
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad; MAIN="/Users/deepankerseth/Work/Libration AI Platform"
suffix="$1"; evdir="$2"; logtext="$3"; subject="$4"; body="$5"; basis="$6"; shift 6
W=/Users/deepankerseth/Work/.libration-platform-worktrees/land-$suffix; BR=claude/land-$suffix-2026-09-25
git -C "$MAIN" fetch -q origin; git -C "$MAIN" worktree add -q -b "$BR" "$W" origin/main; B=$(git -C "$W" rev-parse --short HEAD); echo "base $B"
if ! git -C "$W" cherry-pick -x "$@" >/dev/null 2>"$S/cherry-pick-$suffix.err"; then echo "REFUSED: the cherry-pick stopped ($(tail -n 1 "$S/cherry-pick-$suffix.err")); the landing is not cut — resolve on the maker's side (a fresh branch off current main), never in a landing"; git -C "$W" cherry-pick --abort 2>/dev/null; exit 2; fi
n=$(git -C "$W" rev-list --count origin/main..HEAD); [ "$n" -eq "$#" ] || { echo "REFUSED: $n commit(s) on the landing branch, $# expected"; exit 2; }
[ -e "$W/.git/CHERRY_PICK_HEAD" ] || [ -e "$(git -C "$W" rev-parse --git-dir)/CHERRY_PICK_HEAD" ] && { echo "REFUSED: a cherry-pick is still in progress"; exit 2; }
for sha in "$@"; do full=$(git -C "$W" rev-parse "$sha"); c=$(git -C "$W" log --format=%B origin/main..HEAD | grep -c "cherry picked from commit $full"); [ "$c" -eq 1 ] || { echo "REFUSED: $sha is named by $c cherry-pick trailer(s) on the landing branch, 1 expected"; exit 2; }; done
echo "cherry-picked $# commit(s): the count matches and every original is named once by its -x trailer; the sequence completed"
if [ -n "$LEDGER_FIX" ]; then python3 "$LEDGER_FIX" "$W" || { echo "REFUSED: the ledger fix left the module red"; exit 2; }; fi
if [ -f "$W/tools/archmap.py" ]; then if ! python3 "$W/tools/archmap.py" --check >/dev/null 2>&1; then python3 "$W/tools/archmap.py" > "$W/ARCHITECTURE_MAP.md"; echo "  architecture map regenerated (the unit changed what it maps)"; fi; fi
mkdir -p "$W/$evdir"; for pair in $REPORTS; do src=${pair%%:*}; dst=${pair##*:}; mkdir -p "$W/$(dirname "$dst")"; case "$dst" in evidence/*) n=$(grep -c "/Users/$USER" "$src" || true); { [ "$n" -gt 0 ] && printf -- '*Landed copy: %s occurrence(s) of the build machine'"'"'s home directory path are written as `~` in this copy (the CI records door of 2026-09-25 read the account name in such a path as person-data by shape); nothing else differs from the report the agent wrote.*\n\n' "$n"; sed "s#/Users/$USER#~#g" "$src"; } > "$W/$dst"; echo "  new: $dst (home paths redacted: $n)";; *) cp "$src" "$W/$dst"; echo "  new: $dst";; esac; done
if [ -n "$REGISTER_ENTRY" ]; then git -C "$W" show origin/main:exchange/CHECKER_CHANGES.md > "$W/exchange/CHECKER_CHANGES.md"; printf "\n" >> "$W/exchange/CHECKER_CHANGES.md"; cat "$REGISTER_ENTRY" >> "$W/exchange/CHECKER_CHANGES.md"; echo "  register entry appended to main's CHECKER_CHANGES.md"; fi
git -C "$W" show origin/main:session/HANDOFF_LOG.md > "$W/session/HANDOFF_LOG.md"; printf -- '\n## %s — %s — cut from main %s\n' "$(TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M IST')" "$logtext" "$B" >> "$W/session/HANDOFF_LOG.md"
git -C "$W" add -A && git -C "$W" commit -q -F - <<MSG
$subject

$body

Landing-Basis: $basis
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc
MSG
python3 "$W/evals/check_landing.py" --base origin/main --head HEAD; rc=$?; [ $rc -eq 0 ] || { echo "REFUSED by the checker (rc=$rc); nothing pushed"; exit $rc; }
git -C "$W" push -q -u origin "$BR" && echo "pushed $BR"
git -C "$W" log --reverse --format='### %s%n%n%b' origin/main..HEAD | grep -v -E '^(Co-Authored-By|Claude-Session|Landing-Basis):' > "$S/pr-$suffix-body.md"; printf '\n🤖 Generated with [Claude Code](https://claude.com/claude-code)\n\nhttps://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc\n' >> "$S/pr-$suffix-body.md"; echo "PR body written from the commits only: $S/pr-$suffix-body.md"
echo "NEXT: gh pr create --body-file $S/pr-$suffix-body.md; CI; merge after green by the hand at the keyboard (ruling 114)."
