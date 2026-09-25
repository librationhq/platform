#!/bin/bash
# Records part 8 (2026-09-25): the day's record — the docket, the register, doctrine §8.8, the two handoff notes, the seven investigation reports of the fan-out's second wave — cut from CURRENT origin/main. Landed files are byte-prefix extensions (checked by cmp: main's bytes are a prefix of the new copy); new files carry the first-line redaction disclosure. STOPS before any merge (ruling 114).
set -eo pipefail
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad; C=/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923; MAIN="/Users/deepankerseth/Work/Libration AI Platform"
suffix=records-8; W=/Users/deepankerseth/Work/.libration-platform-worktrees/land-$suffix; BR=claude/land-$suffix-2026-09-25
git -C "$MAIN" fetch -q origin; git -C "$MAIN" worktree add -q -b "$BR" "$W" origin/main; B=$(git -C "$W" rev-parse --short HEAD); echo "base $B"
ext=0; new=0; refused=0
extend() { # $1 = source path, $2 = path in the tree: main's bytes must be a byte-prefix of the source
  src="$1"; dst="$2"; if git -C "$W" cat-file -e "origin/main:$dst" 2>/dev/null; then mb=$(git -C "$W" show "origin/main:$dst" | wc -c | tr -d ' '); if git -C "$W" show "origin/main:$dst" | cmp -s - <(head -c "$mb" "$src"); then cp "$src" "$W/$dst"; echo "  extended: $dst (+$(( $(wc -c < "$src") - mb )) bytes; main's $mb bytes a byte-prefix, cmp)"; ext=$((ext+1)); else echo "REFUSED: main's $dst is not a byte-prefix of the new copy (a rewrite)"; refused=$((refused+1)); fi; else mkdir -p "$W/$(dirname "$dst")"; cp "$src" "$W/$dst"; echo "  new: $dst"; new=$((new+1)); fi; }
extend "$C/exchange/DOCKET-2026-09-25.md" exchange/DOCKET-2026-09-25.md
extend "$C/exchange/TESTING_DOCTRINE.md" exchange/TESTING_DOCTRINE.md
extend "$S/cost-ledger-2026-09-25.md" exchange/digests/cost-ledger-2026-09-25.md
extend "$C/exchange/HANDOFF-2026-09-25-limit.md" exchange/HANDOFF-2026-09-25-limit.md
extend "$C/exchange/HANDOFF-2026-09-25-evening.md" exchange/HANDOFF-2026-09-25-evening.md
for r in G1-INV-4540 G2a-INV-4541 G2b-INV-4542 G3b-INV-4518 G4a-INV-4543 G6a-INV-4538 G6b-INV-4539; do python3 "$S/copy-report.py" "$S/investigations/dispositions-$r.md" "exchange/investigations/dispositions-$r.md" "$W" || { echo "REFUSED: report copy $r"; exit 2; }; new=$((new+1)); done
[ "$refused" -eq 0 ] || { echo "REFUSED: $refused rewrite(s); nothing committed"; exit 2; }
git -C "$W" show origin/main:session/HANDOFF_LOG.md > "$W/session/HANDOFF_LOG.md"; printf -- '\n## %s — records part 8 of 2026-09-25: the day'"'"'s record — the docket (a byte-prefix extension), the register, doctrine §8.8 (E* gains twenty-three tests), the two handoff notes, the seven investigation reports of the fan-out'"'"'s second wave (G1, G2a, G2b, G3b, G4a, G6a, G6b; the fan-out whole); ruling 89'"'"'s one line — cut from main %s\n' "$(TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M IST')" "$B" >> "$W/session/HANDOFF_LOG.md"
git -C "$W" add -A && git -C "$W" commit -q -F - <<MSG
records: part 8 of 2026-09-25 — the docket, the register, doctrine §8.8, the two handoff notes, the seven second-wave investigation reports

Records part 8 lands the day's record as it stood at the cut: exchange/DOCKET-2026-09-25.md, exchange/TESTING_DOCTRINE.md (§8.8: E* gains twenty-three tests named from investigator 4520's measurements, E* = 195) and exchange/digests/cost-ledger-2026-09-25.md are byte-prefix extensions of main's copies (main's bytes compared as a prefix by cmp at the cut; nothing landed is rewritten); the two handoff notes of the day (the limit stop and the evening stop) and the seven investigation reports of the fan-out's second wave (G1 4540, G2a 4541, G2b 4542, G3b 4518, G4a 4543, G6a 4538, G6b 4539) are new files, each evidence copy disclosing any redaction of the build machine's account name on its first line (records door 4537, B4). With these the fan-out of ruling 99's testing doctrine is whole on main: eleven groups read; the deletion batch is in four makers' hands. The log line is this part's only other change; no product, test or map file moves. Every figure in the docket and the register was copied from the report or the harness that produced it, as each line says; corrections stand as dated lines pointing back, never rewrites.

Landing-Basis: unattended · rulings 89 99 100–118 · exchange/RULINGS_2026-09-25.md (records only)
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE
MSG
python3 "$W/evals/check_landing.py" --base origin/main --head HEAD; rc=$?; [ $rc -eq 0 ] || { echo "REFUSED by the checker (rc=$rc); nothing pushed"; exit $rc; }
git -C "$W" push -q -u origin "$BR" && echo "pushed $BR ($ext extended, $new new)"
git -C "$W" log --reverse --format='### %s%n%n%b' origin/main..HEAD | grep -v -E '^(Co-Authored-By|Claude-Session|Landing-Basis):' > "$S/pr-$suffix-body.md"; printf '\n🤖 Generated with [Claude Code](https://claude.com/claude-code)\n\nhttps://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE\n' >> "$S/pr-$suffix-body.md"; echo "PR body: $S/pr-$suffix-body.md"
