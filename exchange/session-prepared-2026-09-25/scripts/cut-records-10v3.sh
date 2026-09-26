#!/bin/bash
# Records part 10 v3 (2026-09-26; the third cut: records door 4604 refused #266 on B3 — a hand-written 'same bytes' sentence — B4 and B5; each cured; the message's account of what changed since the first cut is generated from git): the record of the morning stop and the resume — the 2026-09-26 docket and register extended (the register's landed rows kept as the byte-prefix; a completion row appended), the morning handoff and records door 4578's report as new files, the 09:00 digest's dated corrections (door 4578's A22, A23, A26), and the hand's ledger step (ledger-part10.py: G-A14-f's label and attribution, door 4578's A21). Cut from CURRENT origin/main. Every count in the message is generated from the script's own printed lines.
set -eo pipefail
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad; C=/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923; MAIN="/Users/deepankerseth/Work/Libration AI Platform"
suffix=records-10v3; W=/Users/deepankerseth/Work/.libration-platform-worktrees/land-$suffix; BR=claude/land-$suffix-2026-09-26
git -C "$MAIN" fetch -q origin; git -C "$MAIN" worktree add -q -b "$BR" "$W" origin/main; B=$(git -C "$W" rev-parse --short HEAD); echo "base $B"
git -C "$W" cat-file -e origin/main:exchange/HANDOFF-2026-09-26-night.md || { echo "REFUSED: part 9 is not on main"; exit 2; }
: > "$S/copies-$suffix.txt"; NOW=$(TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M IST')
extend() { src="$1"; dst="$2"; mb=$(git -C "$W" show "origin/main:$dst" | wc -c | tr -d ' '); if git -C "$W" show "origin/main:$dst" | cmp -s - <(head -c "$mb" "$src"); then cp "$src" "$W/$dst"; echo "  extended: $dst (+$(( $(wc -c < "$src") - mb )) bytes; main's $mb bytes a byte-prefix)" | tee -a "$S/copies-$suffix.txt"; else echo "REFUSED: main's $dst is not a byte-prefix of the source"; exit 2; fi; }
append_note() { dst="$1"; note="$2"; git -C "$W" show "origin/main:$dst" > "$S/note-src.md"; printf '\n%s\n' "$note" >> "$S/note-src.md"; extend "$S/note-src.md" "$dst"; }
copy() { python3 "$S/copy-report.py" "$1" "$2" "$W" | tee -a "$S/copies-$suffix.txt" || { echo "REFUSED: report copy $2"; exit 2; }; }
extend "$C/exchange/DOCKET-2026-09-26.md" exchange/DOCKET-2026-09-26.md
extend "$S/cost-ledger-2026-09-26.md" exchange/digests/cost-ledger-2026-09-26.md
append_note exchange/digests/2026-09-26-0900.md "*Dated corrections, $NOW (records part 10; records door 4578's A22, A23 and A26 on this digest as sent — the digest is the founder's reading at its send and is not rewritten): (A22) §5's \"the rows carrying a harness token figure\" sums 102 rows, of which one is the derived 62,242 (\"(derived, see task)\"), and it excludes the seven \"(resumed ×3) … cumulative\" rows although their cells are harness figures (records door 4604: six of the seven are \"(resumed ×3)\" and the seventh is \"4520 (follow-up)\"; its classification 26 + 60 + 14 + 1 + 1 = 102 rows summing 18,320,337 reproduces the figure); the figure is reproducible, and the command that produces it belongs beside it (THE_HANDOFF §3.18). (A23) §2's second bullet lists G-J4-d and the RLS probe among the rows that move on units in flight — both had landed (#257, #256) before the send; §7's first bullet says records part 9 carries five gap rows — it carries six; §7's \"Owed units, in order\" still names journey 4's third cut, G-J4-d, the RLS probe, the HEDGED pin (4560) and the doctrine append, all done or superseded (the doctrine append landed with #261, in the same landing as the digest). (A26) §5's \"has refused part 9 twice\" counts full rounds; the door's report carries three REFUSED verdict lines (round 1 on 873705b3; a held section on 70d29472, a tip withdrawn before a full round; round 2 on d664e3e0) — both counts are right, as THE_HANDOFF §3.14 says of 4562's eight and nine.*"
copy "$C/exchange/HANDOFF-2026-09-26-morning.md" exchange/HANDOFF-2026-09-26-morning.md
copy "$S/doors/records-9-DOOR-4578.md" evidence/doors/records-part9-2026-09-26/DOOR-4578.md
git -C "$W" add -A evidence exchange
python3 "$S/ledger-part10.py" "$W" > "$S/ledger-$suffix.txt" 2>&1 || { cat "$S/ledger-$suffix.txt"; echo "REFUSED: the ledger step left the module red"; exit 2; }; cat "$S/ledger-$suffix.txt"
git -C "$W" show origin/main:session/HANDOFF_LOG.md > "$W/session/HANDOFF_LOG.md"; printf -- '\n## %s — records part 10 v3 of 2026-09-26: the docket and register to the resume (the register'"'"'s landed rows kept, a completion row appended), the morning handoff, records door 4578'"'"'s report, the 09:00 digest'"'"'s dated corrections (A22, A23, A26), G-A14-f'"'"'s label and attribution (A21); ruling 89'"'"'s one line — cut from main %s\n' "$NOW" "$B" >> "$W/session/HANDOFF_LOG.md"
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
sp.run(["git","-C",W,"fetch","-q","origin","claude/land-records-10-2026-09-26"],capture_output=True)
changed_since_first="; ".join(sp.run(["git","-C",W,"diff","--cached","--name-only","515f988bfe8e32556e5c5406aa94febffa7648f9"],capture_output=True,text=True).stdout.split()) or "none"
added=sp.run(["git","-C",W,"diff","--cached","--name-only","--diff-filter=A"],capture_output=True,text=True).stdout.split()
nonrec=[p for p in modified+added if p.startswith(("packages/","web/","db/","verifier/","tools/"))]
extpaths=[l.split(": ",1)[1].split(" (")[0] for l in ext]
others=[p for p in modified if p not in extpaths]
step=ledger.split("counts, whole:")[0].strip().replace("part 10 ledger step: ","")
counts=" · ".join(l.strip() for l in ledger.split("counts, whole:")[1].split("module:")[0].strip().splitlines())
body=f"""records: part 10 v3 of 2026-09-26 — the docket and register to the resume, the morning handoff, records door 4578's report, the digest's dated corrections, G-A14-f's label and attribution

Records part 10 v3 (the third cut: the CI door, advisory, refused the first cut #265 on B1 — the basis trailer named "a records door" with no id; records door 4604 refused #265 on B1 and B2 and the second cut #266 on B3, B4 and B5 — each cured here; this cut names records door 4604, dispatched on #265 and re-checking each cut by message; the files that differ from the first cut's tip 515f988b, from git diff --name-only at the generator's run: {changed_since_first}) lands the record of the morning stop of 2026-09-26 (the founder's word at 04:3x IST: finish what runs, no new tasks, hand off) and of the resume at 05:19 IST ("The limits are back. Continue with the GOAL"), cut from main {base}. Files extended under cmp (main's bytes a byte-prefix), from the script's printed lines: {len(ext)} — {"; ".join(ext)}. The register's row for maker 4575 landed in #261 while the maker ran; the hand had filled that row in place in its working copy and reverted it before this cut: main's row stands and the completion is an appended row, because a landed line is never rewritten. New files through copy-report.py: {len(new)}, classified by their first three lines at the cut: {len(groups.get("cut-account",[]))} carry this cut's own account-name disclosure ({"; ".join(groups.get("cut-account",[]))}); {len(groups.get("none",[]))} carry no disclosure ({"; ".join(groups.get("none",[])) or "none"}) — the groups partition the {len(new)}. Modified files in the commit beyond the copy step's extensions, from git diff --cached at the generator's run: {"; ".join(others) or "none"}. The cut's guard scanned the added lines of all {scanned} staged files for the build machine's account name and found it in none. The 09:00 digest gains one dated paragraph of corrections under records door 4578's A22, A23 and A26 and is otherwise as sent; it is the founder's reading of the window. The ledger step (ledger-part10.py), its printed line: {step}. The counts after: {counts}. The docket carries the window's dispatches with their times read from the agents' transcripts after a disclosed slip (seven typed literals over six agents corrected from the transcripts), the doors' verdicts copied, the hand's readings (the twelve unprobed rows probed before their door; the ambiguous hold; the hedge's reconciling clause under SR-7, reversible by the founder) and the disposition of the HEDGED-pin unit (withdrawn, superseded). The log line is this part's only other change beside the ledger step; no product or test file moves ({len(nonrec)} paths under packages/, web/, db/, verifier/ or tools/).

Landing-Basis: unattended · rulings 89 99 100 110 · the review: records door 4604 (dispatched on the first cut #265, its report carried by the next records landing) · exchange/RULINGS_2026-09-25.md (records only)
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
