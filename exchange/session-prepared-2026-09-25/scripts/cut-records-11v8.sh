#!/bin/bash
# Records part 11 (2026-09-26): the record of the resume's second stretch — the docket and register extended, the held ambiguous-hold unit's door and maker reports as evidence, the ledger's prose law (P4) with its first cures and records door 4604's A19 (ledger-part11.py), and records door 4604's A17/A18 as dated docket lines; the basis names the records door dispatched on the cut. Cut from CURRENT origin/main: the record of the morning stop and the resume — the 2026-09-26 docket and register extended (the register's landed rows kept as the byte-prefix; a completion row appended), the morning handoff and records door 4578's report as new files, the 09:00 digest's dated corrections (door 4578's A22, A23, A26), and the hand's ledger step (ledger-part10.py: G-A14-f's label and attribution, door 4578's A21). Cut from CURRENT origin/main. Every count in the message is generated from the script's own printed lines.
set -eo pipefail
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad; C=/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923; MAIN="/Users/deepankerseth/Work/Libration AI Platform"
suffix=records-11v8; W=/Users/deepankerseth/Work/.libration-platform-worktrees/land-$suffix; BR=claude/land-$suffix-2026-09-26
git -C "$MAIN" fetch -q origin; git -C "$MAIN" worktree add -q -b "$BR" "$W" origin/main; B=$(git -C "$W" rev-parse --short HEAD); echo "base $B"
git -C "$W" cat-file -e origin/main:exchange/HANDOFF-2026-09-26-night.md || { echo "REFUSED: part 9 is not on main"; exit 2; }
: > "$S/copies-$suffix.txt"; NOW=$(TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M IST')
extend() { src="$1"; dst="$2"; mb=$(git -C "$W" show "origin/main:$dst" | wc -c | tr -d ' '); if git -C "$W" show "origin/main:$dst" | cmp -s - <(head -c "$mb" "$src"); then cp "$src" "$W/$dst"; echo "  extended: $dst (+$(( $(wc -c < "$src") - mb )) bytes; main's $mb bytes a byte-prefix)" | tee -a "$S/copies-$suffix.txt"; else echo "REFUSED: main's $dst is not a byte-prefix of the source"; exit 2; fi; }
append_note() { dst="$1"; note="$2"; git -C "$W" show "origin/main:$dst" > "$S/note-src.md"; printf '\n%s\n' "$note" >> "$S/note-src.md"; extend "$S/note-src.md" "$dst"; }
copy() { python3 "$S/copy-report.py" "$1" "$2" "$W" | tee -a "$S/copies-$suffix.txt" || { echo "REFUSED: report copy $2"; exit 2; }; }
extend "$C/exchange/DOCKET-2026-09-26.md" exchange/DOCKET-2026-09-26.md
extend "$S/cost-ledger-2026-09-26.md" exchange/digests/cost-ledger-2026-09-26.md
copy "$S/doors/ambiguous-hold-DOOR-4609.md" evidence/doors/ambiguous-hold-2026-09-26/DOOR-4609.md
copy "$S/makers/ambiguous-hold-MAKER-4597.md" evidence/makers/ambiguous-hold-2026-09-26/MAKER-4597.md
copy "$S/doors/records-10-DOOR-4604.md" evidence/doors/records-part10-2026-09-26/DOOR-4604.md
git -C "$W" add -A evidence exchange
python3 "$S/ledger-part11.py" "$W" > "$S/ledger-$suffix.txt" 2>&1 || { cat "$S/ledger-$suffix.txt"; echo "REFUSED: the ledger step left the module red"; exit 2; }; cat "$S/ledger-$suffix.txt"
git -C "$W" show origin/main:session/HANDOFF_LOG.md > "$W/session/HANDOFF_LOG.md"; printf -- '
## %s — records part 11 of 2026-09-26: the docket and register to the cut, the held ambiguous-hold unit'"'"'s reports and records door 4604'"'"'s report as evidence, the ledger'"'"'s prose law (P4) with its first cures (AC-6, L-S2, G-J4-d) and G-A14-f'"'"'s attribution wording (4604 A19); ruling 89'"'"'s one line — cut from main %s\n' "$NOW" "$B" >> "$W/session/HANDOFF_LOG.md"
git -C "$W" add -A
left=$(git -C "$W" diff --cached | grep -E "^\+" | grep -vE "^\+\+\+" | grep -c "$USER" || true); scanned=$(git -C "$W" diff --cached --name-only | wc -l | tr -d ' '); echo "  guard: the added lines of $scanned staged file(s) scanned for the account name; $left added line(s) carry it"; [ "$left" = "0" ] || { echo "REFUSED: $left added line(s) carry the account name"; git -C "$W" diff --cached | grep -E "^\+" | grep "$USER" | cut -c1-120; exit 2; }
python3 - "$S/copies-$suffix.txt" "$S/ledger-$suffix.txt" "$S/msg-$suffix.txt" "$B" "$scanned" "$NOW" "$W" <<'PY'
import sys, os, subprocess as sp
copies=open(sys.argv[1]).read().splitlines(); ledger=open(sys.argv[2]).read(); base=sys.argv[4]; scanned=sys.argv[5]; now=sys.argv[6]; W=sys.argv[7]
ext=[l.strip() for l in copies if l.strip().startswith("extended:")]; new=[l.strip() for l in copies if l.strip().startswith("new:")]
heads={p: open(os.path.join(W,p),encoding="utf-8").read().splitlines()[:3] for p in [l.split(": ",1)[1].split(" (")[0] for l in new]}
groups={}
for p,ls in heads.items():
    k="cut-account" if any(l.startswith("*Landed copy:") and "build machine" in l for l in ls) else "none"
    groups.setdefault(k,[]).append(p.split("/")[-1])
assert sum(len(v) for v in groups.values())==len(new), ("classification is not a partition", groups, new)
modified=sp.run(["git","-C",W,"diff","--cached","--name-only","--diff-filter=M"],capture_output=True,text=True).stdout.split()
added=sp.run(["git","-C",W,"diff","--cached","--name-only","--diff-filter=A"],capture_output=True,text=True).stdout.split()
nonrec=[p for p in modified+added if p.startswith(("packages/","web/","db/","verifier/","tools/"))]
extpaths=[l.split(": ",1)[1].split(" (")[0] for l in ext]
others=[p for p in modified if p not in extpaths]
step=ledger.split("counts, whole:")[0].strip().replace("part 11 ledger step: ","").rstrip(";")
counts=" · ".join(l.strip() for l in ledger.split("counts, whole:")[1].split("module:")[0].strip().splitlines())
body=f"""records: part 11 of 2026-09-26 — the docket and register to the cut, the held ambiguous-hold unit's reports, the ledger's prose law and its first cures

Records part 11 lands the record of the resume's second stretch of 2026-09-26 (from the third cut of part 10 at 06:20 IST to this cut), cut from main {base}. Files extended under cmp (main's bytes a byte-prefix), from the script's printed lines: {len(ext)} — {"; ".join(ext)}. New files through copy-report.py: {len(new)}, classified by their first three lines at the cut: {len(groups.get("cut-account",[]))} carry this cut's own account-name disclosure ({"; ".join(groups.get("cut-account",[]))}); {len(groups.get("none",[]))} carry no disclosure ({"; ".join(groups.get("none",[])) or "none"}) — the groups partition the {len(new)}. Modified files in the commit beyond the copy step's extensions, from git diff --cached at the generator's run: {"; ".join(others) or "none"}. The cut's guard scanned the added lines of all {scanned} staged files for the build machine's account name and found it in none. The ledger step (ledger-part11.py), its printed line: {step}. The counts after: {counts}. The docket's new lines carry the stretch's dispatches with their times read from the agents' transcripts, the doors' verdicts copied, the forks put to the founder in this stretch (the fourth task reason on migration 0094; the reporter's and the opt-out's member-facing words; D-086 (2); ruling 115's reach over a relayed close; whether a one-hunk σ whose only effect is a return value no production code reads confers signal), the dated corrections records door 4604's A17 and A18 ask, and the dated corrections records door 4614's B1, B2, B3, B4, A2 and A3 ask on the part's earlier cuts, with its A10 adopted (pointers into the docket by line number and label). The held ambiguous-hold unit's door and maker reports land as evidence of the fork; the unit itself is unlanded. The log line is this part's only other change beside the ledger step; no product or test file moves ({len(nonrec)} paths under packages/, web/, db/, verifier/ or tools/).

Landing-Basis: unattended · rulings 89 99 100 110 · the review: records door 4614 (dispatched on the part's third cut and resumed by message on each later cut it reviewed, its report carried by the next records landing) · exchange/RULINGS_2026-09-25.md (records only)
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE
"""
open(sys.argv[3],"w").write(body); print("message generated:", len(body), "bytes")
PY
git -C "$W" add -A && git -C "$W" commit -q -F "$S/msg-$suffix.txt"
python3 "$W/evals/check_landing.py" --base origin/main --head HEAD; rc=$?; [ $rc -eq 0 ] || { echo "REFUSED by the checker (rc=$rc); nothing pushed"; exit $rc; }
if [ -n "$NOPUSH" ]; then echo "NOPUSH: cut and checked at $(git -C "$W" rev-parse --short HEAD) on $BR; nothing pushed"; exit 0; fi
git -C "$W" push -q -u origin "$BR" && echo "pushed $BR tip $(git -C "$W" rev-parse --short HEAD)"
git -C "$W" log -1 --format='%b' | grep -v -E '^(Co-Authored-By|Claude-Session|Landing-Basis):' > "$S/pr-$suffix-body.md"; printf '\n🤖 Generated with [Claude Code](https://claude.com/claude-code)\n\nhttps://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE\n' >> "$S/pr-$suffix-body.md"
gh pr create --repo librationhq/platform --base main --head "$BR" --title "$(git -C "$W" log -1 --format=%s)" --body-file "$S/pr-$suffix-body.md"
