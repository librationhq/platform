#!/bin/bash
# A unit landing under ruling 89 (or 64): cut from CURRENT origin/main, cherry-pick the maker's commits, regenerate the architecture map if the tree has the generator, add the records, check, push. STOPS before any merge (ruling 114).
# Usage: bash cut-unit.sh <branch-suffix> <evidence-dir> "<log line text>" "<commit subject>" "<commit body>" "<landing-basis>" <sha1> [sha2 ...]
#   doors/makers: copy the report files listed in the env var REPORTS as "src:dst" pairs separated by spaces (dst relative to the worktree).
set -eo pipefail
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad; MAIN="/Users/deepankerseth/Work/Libration AI Platform"
suffix="$1"; evdir="$2"; logtext="$3"; subject="$4"; body="$5"; basis="$6"; shift 6
W=/Users/deepankerseth/Work/.libration-platform-worktrees/land-$suffix; BR=claude/land-$suffix-2026-09-25
git -C "$MAIN" fetch -q origin; git -C "$MAIN" worktree add -q -b "$BR" "$W" origin/main; B=$(git -C "$W" rev-parse --short HEAD); echo "base $B"
cp_ok=1; if ! git -C "$W" cherry-pick -x "$@" >/dev/null 2>"$S/cherry-pick-$suffix.err"; then cp_ok=0; while [ -e "$(git -C "$W" rev-parse --git-dir)/CHERRY_PICK_HEAD" ]; do conf=$(git -C "$W" diff --name-only --diff-filter=U); if [ "$conf" = "ARCHITECTURE_MAP.md" ] && [ -f "$W/tools/archmap.py" ]; then python3 "$W/tools/archmap.py" > "$W/ARCHITECTURE_MAP.md" && git -C "$W" add ARCHITECTURE_MAP.md && echo "  a conflict in the generated map alone: regenerated at the landing head and the pick continued" && { GIT_EDITOR=true git -C "$W" cherry-pick --continue >/dev/null 2>"$S/cherry-pick-$suffix.err" && cp_ok=1 || cp_ok=0; }; else break; fi; done; fi
if [ "$cp_ok" -ne 1 ]; then echo "REFUSED: the cherry-pick stopped ($(tail -n 1 "$S/cherry-pick-$suffix.err")); the landing is not cut — resolve on the maker's side (a fresh branch off current main), never in a landing"; git -C "$W" cherry-pick --abort 2>/dev/null; exit 2; fi
n=$(git -C "$W" rev-list --count origin/main..HEAD); [ "$n" -eq "$#" ] || { echo "REFUSED: $n commit(s) on the landing branch, $# expected"; exit 2; }
[ -e "$W/.git/CHERRY_PICK_HEAD" ] || [ -e "$(git -C "$W" rev-parse --git-dir)/CHERRY_PICK_HEAD" ] && { echo "REFUSED: a cherry-pick is still in progress"; exit 2; }
for sha in "$@"; do full=$(git -C "$W" rev-parse "$sha"); c=$(git -C "$W" log --format=%B origin/main..HEAD | grep -c "cherry picked from commit $full"); [ "$c" -eq 1 ] || { echo "REFUSED: $sha is named by $c cherry-pick trailer(s) on the landing branch, 1 expected"; exit 2; }; done
echo "cherry-picked $# commit(s): the count matches and every original is named once by its -x trailer; the sequence completed"
missing=$(git -C "$W" log --format='%h|%(trailers:key=Landing-Basis,valueonly)|%(trailers:key=Co-Authored-By,valueonly)|%(trailers:key=Claude-Session,valueonly)' origin/main..HEAD | awk -F'|' '$2=="" || $3=="" || $4=="" {print $1}'); if [ -n "$missing" ]; then echo "  trailers missing on: $(echo $missing | tr '\n' ' ')— a contiguous trailer block appended to those landing commits (the maker's originals untouched; the -x line kept in the body)"; cat > "$S/trailer-filter-$suffix.sh" <<'EOF'
msg=$(cat); basis="$LB_BASIS"
has() { printf "%s\n" "$msg" | grep -q "^$1:"; }
if has Landing-Basis && has Co-Authored-By && has Claude-Session; then printf "%s\n" "$msg"; exit 0; fi
# strip any lone trailer keys already present (they will be re-emitted contiguously)
body=$(printf "%s\n" "$msg" | grep -v "^Landing-Basis:\|^Co-Authored-By:\|^Claude-Session:" | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}')
lb=$(printf "%s\n" "$msg" | grep "^Landing-Basis:" | head -1); [ -n "$lb" ] || lb="Landing-Basis: $basis"
ca=$(printf "%s\n" "$msg" | grep "^Co-Authored-By:" | head -1); [ -n "$ca" ] || ca="Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
cs=$(printf "%s\n" "$msg" | grep "^Claude-Session:" | head -1); [ -n "$cs" ] || cs="Claude-Session: https://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE"
printf "%s\n\n%s\n%s\n%s\n" "$body" "$lb" "$ca" "$cs"
EOF
LB_BASIS="$basis" FILTER_BRANCH_SQUELCH_WARNING=1 git -C "$W" filter-branch -f --msg-filter "bash $S/trailer-filter-$suffix.sh" origin/main..HEAD >/dev/null 2>&1 || { echo "REFUSED: the trailer pass failed"; exit 2; }; for sha in "$@"; do full=$(git -C "$W" rev-parse "$sha"); c=$(git -C "$W" log --format=%B origin/main..HEAD | grep -c "cherry picked from commit $full"); [ "$c" -eq 1 ] || { echo "REFUSED after the trailer pass: $sha named $c time(s)"; exit 2; }; done; fi
tip=$(git -C "$W" rev-parse "${@: -1}"); : > "$S/blobs-$suffix.txt"; bad=0; moved=0; multi=0; first=$(git -C "$W" rev-parse "$1")
pairs=$(for sha in "$@"; do s=$(git -C "$W" rev-parse "$sha"); git -C "$W" diff --name-only "$s^" "$s" | sed "s|^|$s |"; done)
pickof() { for c in $(git -C "$W" rev-list origin/main..HEAD); do if git -C "$W" log -1 --format=%B "$c" | grep -q "cherry picked from commit $1"; then echo "$c"; return; fi; done; }
hunklines() { git -C "$W" diff "$1^" "$1" -- "$2" | grep -E '^[-+]' | grep -vE '^(\+\+\+|---)'; }
for f in $(printf "%s\n" "$pairs" | awk '{print $2}' | sort -u); do
  s=$(printf "%s\n" "$pairs" | awk -v f="$f" '$2==f{last=$1} END{print last}'); a=$(git -C "$W" rev-parse -q --verify "$s:$f" 2>/dev/null || echo deleted); b=$(git -C "$W" rev-parse -q --verify "HEAD:$f" 2>/dev/null || echo deleted)
  if [ "$f" = "ARCHITECTURE_MAP.md" ]; then printf -- '- `%s` — a generated file: the blob at the maker commit `%s` is not compared; it is regenerated at the landing head and checked byte-equal by tools/archmap.py --check\n' "$f" "${s:0:8}" >> "$S/blobs-$suffix.txt"; continue; fi
  if [ "$a" = "$b" ]; then printf -- '- `%s` — blob `%s` at the maker commit `%s` (the last of the picked commits touching it), `%s` at the landing head (identical)\n' "$f" "${a:0:12}" "${s:0:8}" "${b:0:12}" >> "$S/blobs-$suffix.txt"; continue; fi
  same=1; n=0; for s2 in $(printf "%s\n" "$pairs" | awk -v f="$f" '$2==f{print $1}'); do p=$(pickof "$s2"); [ -n "$p" ] || { same=0; break; }; h1=$(hunklines "$s2" "$f"); h2=$(hunklines "$p" "$f"); if [ -n "$h1" ] && [ "$h1" = "$h2" ]; then n=$((n + $(printf "%s\n" "$h1" | wc -l | tr -d ' '))); else same=0; break; fi; done
  mv=$(git -C "$W" log --format=%h "$first^..origin/main" -- "$f" | tr '\n' ' ' | sed 's/ $//'); np=$(printf "%s\n" "$pairs" | awk -v f="$f" '$2==f' | wc -l | tr -d ' ')
  if [ "$same" = 1 ] && [ -n "$mv" ]; then moved=$((moved+1)); printf -- '- `%s` — blob `%s` at the maker commit `%s` (the last of the picked commits touching it), `%s` at the landing head (DIFFERS by main'"'"'s own movement in this file since the maker'"'"'s base — main'"'"'s commits touching it: %s; the picked hunk lines are byte-identical to the maker'"'"'s, %s lines, compared per picked commit at the cut)\n' "$f" "${a:0:12}" "${s:0:8}" "${b:0:12}" "$mv" "$n" >> "$S/blobs-$suffix.txt"; elif [ "$same" = 1 ] && [ "$np" -ge 2 ]; then multi=$((multi+1)); printf -- '- `%s` — blob `%s` at the maker commit `%s` (the last of the picked commits touching it), `%s` at the landing head (DIFFERS because %s picked commits from separate branches touch this file, so no single maker blob holds all of them; the picked hunk lines are byte-identical to each maker'"'"'s, %s lines in all, compared per picked commit at the cut)\n' "$f" "${a:0:12}" "${s:0:8}" "${b:0:12}" "$np" "$n" >> "$S/blobs-$suffix.txt"; else bad=$((bad+1)); printf -- '- `%s` — blob `%s` at the maker commit `%s` (the last of the picked commits touching it), `%s` at the landing head (DIFFERS)\n' "$f" "${a:0:12}" "${s:0:8}" "${b:0:12}" >> "$S/blobs-$suffix.txt"; fi
done
nc=$(grep -c "(identical)\|(DIFFERS" "$S/blobs-$suffix.txt" || true); ni=$(grep -c "(identical)" "$S/blobs-$suffix.txt" || true); nm=$(grep -c "a generated file" "$S/blobs-$suffix.txt" || true)
[ "$bad" -eq 0 ] || { echo "REFUSED: $bad of $nc compared file blob(s) differ between the maker commit and the landing head and not by main's own movement (a conflict resolution changed bytes) — re-cut on the maker's side"; cat "$S/blobs-$suffix.txt"; exit 2; }
echo "  blob ids identical for $ni of $nc compared files between the picked commits and the landing head; $moved file(s) differ only by main's own movement since the maker's base and $multi file(s) only because several picked commits from separate branches touch them, the picked hunk lines byte-identical to each maker's; $nm generated file(s) regenerated and checked instead"
body="$body"$'\n\n'"The doored bytes are the landed bytes, measured at the cut (git rev-parse <commit>:<path>, the blob id of each file the unit's commits touch, at the last picked commit touching it, the generated map excepted): identical for $ni of $nc compared files between the picked commits and this landing's head; $moved file(s) differ only by main's own movement in the file since the maker's base, and $multi file(s) only because several picked commits from separate branches touch the same file, the picked hunk lines (the + and − lines of git diff <commit>^ <commit> -- <path>) byte-identical to each maker's, compared per picked commit at the cut; $nm generated file(s) not compared — regenerated at the landing head and checked byte-equal by tools/archmap.py --check."$'\n'"$(cat "$S/blobs-$suffix.txt")"
mkdir -p "$W/$evdir"; for pair in $REPORTS; do src=${pair%%:*}; dst=${pair##*:}; python3 "$S/copy-report.py" "$src" "$dst" "$W" || { echo "REFUSED: report copy $dst"; exit 2; }; done; git -C "$W" add -A evidence exchange 2>/dev/null || true
if [ -n "$LEDGER_FIX" ]; then python3 "$LEDGER_FIX" "$W" || { echo "REFUSED: the ledger fix left the module red"; exit 2; }; fi
if [ -f "$W/tools/archmap.py" ]; then if ! python3 "$W/tools/archmap.py" --check >/dev/null 2>&1; then python3 "$W/tools/archmap.py" > "$W/ARCHITECTURE_MAP.md"; echo "  architecture map regenerated (the unit changed what it maps)"; fi; fi
if [ -n "$REGISTER_ENTRY" ]; then landed=$(git -C "$W" log --reverse --format=%h origin/main..HEAD | tr "\n" " " | sed "s/ $//; s/ /, /g"); git -C "$W" show origin/main:exchange/CHECKER_CHANGES.md > "$W/exchange/CHECKER_CHANGES.md"; printf "\n" >> "$W/exchange/CHECKER_CHANGES.md"; sed "s/LANDED_COMMITS_AT_CUT/$landed/g" "$REGISTER_ENTRY" >> "$W/exchange/CHECKER_CHANGES.md"; grep -q LANDED_COMMITS_AT_CUT "$W/exchange/CHECKER_CHANGES.md" && { echo "REFUSED: the register entry's landed-commits token was not filled"; exit 2; }; echo "  register entry appended to main's CHECKER_CHANGES.md (the landed commits named from the cut: $landed)"; fi
git -C "$W" show origin/main:session/HANDOFF_LOG.md > "$W/session/HANDOFF_LOG.md"; printf -- '\n## %s — %s — cut from main %s\n' "$(TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M IST')" "$logtext" "$B" >> "$W/session/HANDOFF_LOG.md"
git -C "$W" add -A && git -C "$W" commit -q -F - <<MSG
$subject

$body

Landing-Basis: $basis
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE
MSG
python3 "$W/evals/check_landing.py" --base origin/main --head HEAD > "$S/check-landing-$suffix.txt" 2>&1; rc=$?; cat "$S/check-landing-$suffix.txt"; [ $rc -eq 0 ] || { echo "REFUSED by the checker (rc=$rc); nothing pushed"; exit $rc; }
summary=$(grep -m1 "^check_landing: ✓" "$S/check-landing-$suffix.txt"); mapline=""; if git -C "$W" diff --name-only origin/main..HEAD | grep -qx ARCHITECTURE_MAP.md; then mapline=$(grep -m1 -oE "[0-9]+ files[^|]*test\*\.py[^|)]*" "$W/ARCHITECTURE_MAP.md" 2>/dev/null | head -1 || true); fi; mapclause=""; [ -n "$mapline" ] && mapclause=" The regenerated map at this base reads: $mapline (a maker commit body that names other counts names them at the maker's own base)."; git -C "$W" commit -q --amend -F - <<MSG
$(git -C "$W" log -1 --format=%B | awk -v add="The landing checker over this cut (evals/check_landing.py --base origin/main --head HEAD): $summary — exit 0 over $(git -C "$W" rev-parse --short origin/main)..$(git -C "$W" rev-parse --short HEAD), the commit as first made; it ran again, exit 0, over the amended commit that carries this sentence, before the push, which was gated on that exit status.$mapclause" 'BEGIN{done=0} /^Landing-Basis:/ && !done {print add; print ""; done=1} {print}')
MSG
python3 "$W/evals/check_landing.py" --base origin/main --head HEAD >/dev/null 2>&1 || { echo "REFUSED: the checker refused the amended message"; exit 2; }
if [ -n "$NOPUSH" ]; then echo "NOPUSH: the landing is cut and checked at $(git -C "$W" rev-parse --short HEAD) on $BR (worktree $W); nothing pushed — push with: git -C \"$W\" push -q -u origin $BR"; exit 0; fi
git -C "$W" push -q -u origin "$BR" && echo "pushed $BR"
git -C "$W" log --reverse --format='### %s%n%n%b' origin/main..HEAD | grep -v -E '^(Co-Authored-By|Claude-Session|Landing-Basis):' > "$S/pr-$suffix-body.md"; printf '\n🤖 Generated with [Claude Code](https://claude.com/claude-code)\n\nhttps://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE\n' >> "$S/pr-$suffix-body.md"; echo "PR body written from the commits only: $S/pr-$suffix-body.md"
echo "NEXT: gh pr create --body-file $S/pr-$suffix-body.md; CI; merge after green by the hand at the keyboard (ruling 114)."
