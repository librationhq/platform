#!/bin/bash
# Records part 12 (2026-09-26): the docket and register to the cut, records door 4614's and investigator 4616's reports as evidence, rulings 119–121 as relayed (exchange/RULINGS_2026-09-26.md, the ruled shape verbatim), no ledger row moves; the basis names the records door dispatched on the part's first cut and resumed by message on each later cut it reviewed. Cut from CURRENT origin/main. Every count in the message is generated from the script's own printed lines.
set -eo pipefail
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad; C=/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923; MAIN="/Users/deepankerseth/Work/Libration AI Platform"
suffix=records-12v4; W=/Users/deepankerseth/Work/.libration-platform-worktrees/land-$suffix; BR=claude/land-$suffix-2026-09-26
git -C "$MAIN" fetch -q origin; git -C "$MAIN" worktree add -q -b "$BR" "$W" origin/main; B=$(git -C "$W" rev-parse --short HEAD); echo "base $B"
git -C "$W" cat-file -e origin/main:exchange/HANDOFF-2026-09-26-night.md || { echo "REFUSED: part 9 is not on main"; exit 2; }
: > "$S/copies-$suffix.txt"; NOW=$(TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M IST')
extend() { src="$1"; dst="$2"; mb=$(git -C "$W" show "origin/main:$dst" | wc -c | tr -d ' '); if git -C "$W" show "origin/main:$dst" | cmp -s - <(head -c "$mb" "$src"); then cp "$src" "$W/$dst"; echo "  extended: $dst (+$(( $(wc -c < "$src") - mb )) bytes; main's $mb bytes a byte-prefix)" | tee -a "$S/copies-$suffix.txt"; else echo "REFUSED: main's $dst is not a byte-prefix of the source"; exit 2; fi; }
append_note() { dst="$1"; note="$2"; git -C "$W" show "origin/main:$dst" > "$S/note-src.md"; printf '\n%s\n' "$note" >> "$S/note-src.md"; extend "$S/note-src.md" "$dst"; }
copy() { python3 "$S/copy-report.py" "$1" "$2" "$W" | tee -a "$S/copies-$suffix.txt" || { echo "REFUSED: report copy $2"; exit 2; }; }
extend "$C/exchange/DOCKET-2026-09-26.md" exchange/DOCKET-2026-09-26.md
extend "$S/cost-ledger-2026-09-26.md" exchange/digests/cost-ledger-2026-09-26.md
copy "$S/doors/records-11-DOOR-4614.md" evidence/doors/records-part11-2026-09-26/DOOR-4614.md
copy "$S/investigations/shard1-283-INV-4616.md" evidence/investigations/shard1-283-2026-09-26/INV-4616.md
cp "$S/rulings-2026-09-26-draft.md" "$W/exchange/RULINGS_2026-09-26.md"; echo "  new (the hand's own text, not a copy): exchange/RULINGS_2026-09-26.md ($(wc -c < "$S/rulings-2026-09-26-draft.md" | tr -d " ") bytes; rulings 119–121 as relayed, the ruled shape verbatim)" | tee -a "$S/copies-$suffix.txt"
git -C "$W" add -A evidence exchange
python3 - "$W" > "$S/ledger-$suffix.txt" 2>&1 <<'PY2'
import sys,subprocess,os,pathlib
W=pathlib.Path(sys.argv[1]); env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  part 12 ledger step: none (no row moves; the ledger untouched); counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED"); sys.exit(r.returncode)
PY2
[ $? -eq 0 ] || { cat "$S/ledger-$suffix.txt"; echo "REFUSED: the ledger module is red"; exit 2; }; cat "$S/ledger-$suffix.txt"
git -C "$W" show origin/main:session/HANDOFF_LOG.md > "$W/session/HANDOFF_LOG.md"; printf -- '
## %s — records part 12 of 2026-09-26: the docket and register to the cut, records door 4614'"'"'s and investigator 4616'"'"'s reports as evidence, rulings 119–121 as relayed (exchange/RULINGS_2026-09-26.md, the ruled shape verbatim); no ledger row moves; ruling 89'"'"'s one line — cut from main %s\n' "$NOW" "$B" >> "$W/session/HANDOFF_LOG.md"
git -C "$W" add -A
left=$(git -C "$W" diff --cached | grep -E "^\+" | grep -vE "^\+\+\+" | grep -c "$USER" || true); scanned=$(git -C "$W" diff --cached --name-only | wc -l | tr -d ' '); echo "  guard: the added lines of $scanned staged file(s) scanned for the account name; $left added line(s) carry it"; [ "$left" = "0" ] || { echo "REFUSED: $left added line(s) carry the account name"; git -C "$W" diff --cached | grep -E "^\+" | grep "$USER" | cut -c1-120; exit 2; }
python3 - "$S/copies-$suffix.txt" "$S/ledger-$suffix.txt" "$S/msg-$suffix.txt" "$B" "$scanned" "$NOW" "$W" <<'PY'
import sys, os, subprocess as sp
copies=open(sys.argv[1]).read().splitlines(); ledger=open(sys.argv[2]).read(); base=sys.argv[4]; scanned=sys.argv[5]; now=sys.argv[6]; W=sys.argv[7]
ext=[l.strip() for l in copies if l.strip().startswith("extended:")]; new=[l.strip() for l in copies if l.strip().startswith("new:")]; own=[l.strip() for l in copies if l.strip().startswith("new (the hand")]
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
import re as _re
_main_docket=sp.run(["git","-C",W,"show","origin/main:exchange/DOCKET-2026-09-26.md"],capture_output=True,text=True).stdout.split("\n")
_tip_docket=open(os.path.join(W,"exchange/DOCKET-2026-09-26.md"),encoding="utf-8").read().split("\n")
_newlines=_tip_docket[len(_main_docket)-1:] if _main_docket[-1]=="" else _tip_docket[len(_main_docket):]
_landings=[f"#{m.group(1)} ({m.group(2).strip()})" for l in _newlines for m in [_re.search(r"\*\*#(\d+) merged — ([^*(]+)", l)] if m]
landings=", ".join(_landings) if _landings else "none"
_verdicts=[f"#{m.group(2)} ({m.group(1)})" for l in _newlines for m in [_re.search(r"\*\*Records door 4625 (SAFE|REFUSED)[^#]*\(#(\d+)", l)] if m]
doorverdicts=", ".join(_verdicts) if _verdicts else "none yet"
others=[p for p in modified if p not in extpaths]
step=ledger.split("counts, whole:")[0].strip().replace("part 12 ledger step: ","").rstrip(";")
counts=" · ".join(l.strip() for l in ledger.split("counts, whole:")[1].split("module:")[0].strip().splitlines())
body=f"""records: part 12 of 2026-09-26 — the docket and register to the cut, records door 4614's and investigator 4616's reports, rulings 119–121 as relayed

Records part 12 lands the record of the resume's third stretch of 2026-09-26 (from records part 11's ninth cut at 11:39 IST to this cut), cut from main {base}. Files extended under cmp (main's bytes a byte-prefix), from the script's printed lines: {len(ext)} — {"; ".join(ext)}. New files through copy-report.py: {len(new)}, classified by their first three lines at the cut: {len(groups.get("cut-account",[]))} carry this cut's own account-name disclosure ({"; ".join(groups.get("cut-account",[]))}); {len(groups.get("none",[]))} carry no disclosure ({"; ".join(groups.get("none",[])) or "none"}) — the groups partition the {len(new)}. One new file that is the hand's own text and not a copy: exchange/RULINGS_2026-09-26.md — rulings 119, 120 and 121 as the co-founder account's session relayed the founder's selections of about 06:14 IST (the claims register's home, who runs the update skill, the ruled shape's home), the relay disclosed in its first paragraph, the ruled shape copied verbatim from the skill's section. Modified files in the commit beyond the copy step's extensions, from git diff --cached at the generator's run: {"; ".join(others) or "none"}. The cut's guard scanned the added lines of all {scanned} staged files for the build machine's account name and found it in none. The ledger step: {step}. The counts after: {counts}. The docket's new lines carry the stretch's landings, read from those lines by the generator as the merges they record — {landings} —, the records door's fourth re-check and its A15 pointer (its earlier re-checks and their corrections landed with part 11), the hand's dated corrections of its own typed figures and pointers by line number and label, and records door 4625's verdicts on this part's earlier cuts, read from those lines by the generator — {doorverdicts} — with the hand's cures of each, the CI door's non-verdicts since the outage, shard 1's red on #283 found by investigator 4616 and cured, bypass door 4571's YES on the deletion batch and the restores it sent to a maker, the founder's §6 selections as relayed with an attribution correction, and two doctrine forks with the hand's recommendations. No product or test file moves ({len(nonrec)} paths under packages/, web/, db/, verifier/ or tools/).

Landing-Basis: unattended · rulings 89 99 100 110 · the review: records door 4625 (dispatched on the part's first cut and resumed by message on each later cut it reviewed, its report carried by the next records landing) · exchange/RULINGS_2026-09-25.md (records only)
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
