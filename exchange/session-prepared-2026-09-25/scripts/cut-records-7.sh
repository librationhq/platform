#!/bin/bash
# The seventh records landing (the morning digest of 2026-09-25 and the night's records): a fresh cut from CURRENT origin/main carrying only records.
# Usage: bash cut-records-7.sh [M1_SHA]   — M1_SHA = maker 4527's verified commit to cherry-pick (THE_HANDOFF.md), optional.
# Prints what it did; opens no pull request (the caller does after reading the diff). Every append-only file's main copy must be a byte-prefix of the copy landed.
set -eo pipefail
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad
MAIN="/Users/deepankerseth/Work/Libration AI Platform"; C=/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923
W=/Users/deepankerseth/Work/.libration-platform-worktrees/land-records-7v3
M1="${1:-}"
grep -q "⟦FILL:" "$S/digest-2026-09-25-0900.md" && { echo "REFUSED: the digest still carries a placeholder"; grep -o "⟦FILL:[A-Z0-9_]*⟧" "$S/digest-2026-09-25-0900.md"; exit 2; }
git -C "$MAIN" fetch -q origin; git -C "$MAIN" worktree add -q -b claude/land-records-7v3-2026-09-25 "$W" origin/main; B=$(git -C "$W" rev-parse --short HEAD); echo "base $B"
prefix() { local f="$1" src="$2"; if git -C "$W" cat-file -e origin/main:"$f" 2>/dev/null; then local m; m=$(git -C "$W" show origin/main:"$f" | wc -c | tr -d ' '); [ "$(git -C "$W" show origin/main:"$f" | shasum | cut -c1-8)" = "$(head -c "$m" "$src" | shasum | cut -c1-8)" ] || { echo "REFUSED: $f on main is not a byte-prefix of $src"; exit 2; }; fi; mkdir -p "$W/$(dirname "$f")"; cp "$src" "$W/$f"; echo "  carried: $f ($(wc -l < "$src" | tr -d ' ') lines)"; }
append_main() { local f="$1" add="$2"; git -C "$W" show origin/main:"$f" > "$W/$f"; cat "$add" >> "$W/$f"; echo "  appended to main's $f: $(wc -l < "$add" | tr -d ' ') lines"; }
# 1. append-only records from the evidence branch (prefix-checked against main)
prefix exchange/RULINGS_2026-09-24.md "$C/exchange/RULINGS_2026-09-24.md"
prefix exchange/DOCKET-2026-09-24.md "$C/exchange/DOCKET-2026-09-24.md"
prefix exchange/TESTING_DOCTRINE.md "$C/exchange/TESTING_DOCTRINE.md"
prefix exchange/CHECKER_CHANGES.md "$C/exchange/CHECKER_CHANGES.md"
prefix exchange/digests/cost-ledger-2026-09-24.md "$S/cost-ledger-2026-09-24.md"
# 2. new files of the day
prefix exchange/RULINGS_2026-09-25.md "$C/exchange/RULINGS_2026-09-25.md"
prefix exchange/DOCKET-2026-09-25.md "$C/exchange/DOCKET-2026-09-25.md"
prefix exchange/THE_MEASURING_SYSTEM-2026-09-25.md "$C/exchange/THE_MEASURING_SYSTEM-2026-09-25.md"
prefix exchange/digests/cost-ledger-2026-09-25.md "$S/cost-ledger-2026-09-25.md"
cp "$C/exchange/enacting-testing-doctrine-2026-09-24/apply_pointer.py" "$W/exchange/enacting-testing-doctrine-2026-09-24/apply_pointer.py"; echo "  carried (a prepared script, extended for rulings 106/107 — not an append-only record): apply_pointer.py"
prefix exchange/enacting-testing-doctrine-2026-09-24/README.md "$C/exchange/enacting-testing-doctrine-2026-09-24/README.md"
cp "$C/exchange/enacting-testing-doctrine-2026-09-24/COMMIT-MESSAGE-DRAFT.txt" "$W/exchange/enacting-testing-doctrine-2026-09-24/COMMIT-MESSAGE-DRAFT.txt"; echo "  carried (rewritten proposal, not append-only: the hand's draft of his words): COMMIT-MESSAGE-DRAFT.txt"
# 3. appended to MAIN's copies (the evidence branch's copies are not the source)
append_main exchange/PRESUMED_RULINGS.md "$S/presumed-rulings-append-2026-09-25.md"
append_main fix_plan.md "$S/fixplan-final-banner-2026-09-25.md"
git -C "$W" show origin/main:evidence/NEXT_FREE.md > "$W/evidence/NEXT_FREE.md"; m=$(git -C "$W" show origin/main:evidence/NEXT_FREE.md | wc -c | tr -d ' '); [ "$(git -C "$W" show origin/main:evidence/NEXT_FREE.md | shasum | cut -c1-8)" = "$(head -c "$m" "$C/evidence/NEXT_FREE.md" | shasum | cut -c1-8)" ] || { echo "REFUSED: NEXT_FREE prefix"; exit 2; }; cp "$C/evidence/NEXT_FREE.md" "$W/evidence/NEXT_FREE.md"; cat "$S/nextfree-retirement-2026-09-25.md" >> "$W/evidence/NEXT_FREE.md"; echo "  NEXT_FREE: carried and retired"
# 4. the digest, the investigations, the door reports, the maker reports
mkdir -p "$W/exchange/digests" "$W/exchange/investigations" "$W/evidence/doors/records-6-2026-09-24" "$W/evidence/doors/u11i-reterminalize-2026-09-24" "$W/evidence/makers"
cp "$S/digest-2026-09-25-0900.md" "$W/exchange/digests/2026-09-25-0900.md"; echo "  new: exchange/digests/2026-09-25-0900.md"
for f in "$S"/investigations/*.md; do cp "$f" "$W/exchange/investigations/"; echo "  new: exchange/investigations/$(basename "$f")"; done
for f in "$S"/doors/records-6-DOOR-4515*.md; do cp "$f" "$W/evidence/doors/records-6-2026-09-24/$(basename "$f" | sed 's/^records-6-//')"; echo "  new: evidence/doors/records-6-2026-09-24/$(basename "$f" | sed 's/^records-6-//')"; done
cp "$S/doors/u11i-reterminalize-DOOR-4525.md" "$W/evidence/doors/u11i-reterminalize-2026-09-24/DOOR-4525.md"; echo "  new: evidence/doors/u11i-reterminalize-2026-09-24/DOOR-4525.md (REFUSED; the unit's cure and re-check follow)"
for pair in "p1b-cli-row-continue:4503" "p2c-pathone-strict:4505" "p2d-ca-before-egress:4508" "n1d-beat-report:4509" "w1b-reader-guard:4511" "r1-engine-unit:4513"; do u=${pair%%:*}; id=${pair##*:}; mkdir -p "$W/evidence/makers/$u-2026-09-24"; cp "$S/makers/$u-MAKER-$id.md" "$W/evidence/makers/$u-2026-09-24/MAKER-$id.md"; echo "  new: evidence/makers/$u-2026-09-24/MAKER-$id.md"; done
# 5. M-1's commit (THE_HANDOFF.md), if given and verified
if [ -n "$M1" ]; then git -C "$W" cherry-pick -x "$M1" >/dev/null && echo "  cherry-picked M-1 $M1: $(git -C "$W" show --stat --format= HEAD | tail -1)"; fi
# 4b. the hand's ledger rows for rulings 115–118 (M-2 is on main): the rows, then the counts block regenerated by the test's own __main__, then the module must be green
git -C "$W" add -A; git -C "$W" show origin/main:exchange/CAPABILITY_LEDGER.md > "$W/exchange/CAPABILITY_LEDGER.md"; python3 "$S/apply-ledger-rows.py" "$W" "the seventh records landing"
python3 - "$W" <<'PY2'
import sys, subprocess, pathlib, re
W=pathlib.Path(sys.argv[1]); out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env={**__import__("os").environ,"PYTHONPATH":str(W)}).stdout
p=W/"exchange"/"CAPABILITY_LEDGER.md"; t=p.read_text(); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); assert m
p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):]); print("counts regenerated:", out.strip().replace("\n"," · "))
PY2
env -C "$W" PYTHONPATH="$W" python3 -m unittest packages.spine.tests.test_capability_ledger 2>&1 | tail -1
# 5a. a dated note appended to the three M-3 evidence files landed by #224 that carry the build machine's home path (append-only: the lines stay; the note discloses)
for f in evidence/doors/m3-archmap-2026-09-25/DOOR-4531.md evidence/doors/m3-archmap-2026-09-25/BYPASS-4532.md evidence/makers/m3-archmap-2026-09-25/MAKER-4529.md; do git -C "$W" show origin/main:"$f" > "$W/$f"; n=$(grep -c "/Users/$USER" "$W/$f" || true); printf -- '\n*Note appended %s by the hand (the CI records door of 2026-09-25 on #225, a person-data fact): this landed copy carries the build machine'"'"'s home-directory path on %s line(s); those lines are not rewritten (a landed record is append-only); every NEW file landed by the seventh records landing and after it writes the path as `~` / `<user>`.*\n' "$(TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M IST')" "$n" >> "$W/$f"; echo "  noted: $f ($n)"; done
# 5b. the log line (main's copy + one line from the clock; the sixth landing's form)
git -C "$W" show origin/main:session/HANDOFF_LOG.md > "$W/session/HANDOFF_LOG.md"; printf -- '\n## %s — the seventh records landing of 2026-09-25 (v3; cut from main %s): rulings 100–118, the 09:00 digest, the presumed rulings PR-11…PR-19, the measuring system'"'"'s design, the doctrine'"'"'s §8.6 correction line, the registers (the day'"'"'s with the verdict column; yesterday'"'"'s with the night'"'"'s eight rows), NEXT_FREE retired, fix_plan'"'"'s final banner, the ledger rows for rulings 115–118 (G-J1-b superseded), door 4525'"'"'s report on U11i with its three REFUSED verdicts, the six maker reports of 2026-09-24, the investigations, THE_HANDOFF'"'"'s M-1 (§3.17–3.20, §8.8, §12; maker 4527) with a §12 note, dated notes on the three M-3 evidence files and the pointer package'"'"'s README, the pointer script and draft rewritten for rulings 106/107; the account name written as ~ in every NEW file; records door 4537 REFUSED the first two cuts on records grounds, all cured here; ruling 89'"'"'s one line\n' "$(TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M IST')" "$B" >> "$W/session/HANDOFF_LOG.md"; echo "  log line appended"
# 5c. the parked-packages report's head note; the account name written as ~ / <user> in every new or changed .md (records door 4537, B4); a dated note under THE_HANDOFF §12 (the register snapshot M-1 measured was lost)
python3 - "$W" <<'PY3'
import subprocess, pathlib, os, sys
W=pathlib.Path(sys.argv[1]); user=os.environ["USER"]; forms=[f"/Users/{user}", f"-Users-{user}"]
pp=W/"exchange/investigations/parked-packages-INV-4530.md"
if pp.exists() and not pp.read_text().startswith("*Restored"): pp.write_text("*Restored on 2026-09-25 from the investigator's transcript after the session scratchpad was lost in a reboot: a replay of its Write and Edit calls, 0 misses; nothing was re-emitted.*\n\n"+pp.read_text()); print("  parked report: head note added")
changed=[l[3:].strip() for l in subprocess.run(["git","status","--porcelain"],cwd=W,capture_output=True,text=True).stdout.splitlines()]
files=[]
for c in changed:
    p=W/c
    if p.is_dir(): files+=list(p.rglob("*.md"))
    elif c.endswith(".md"): files.append(p)
def on_main(p):
    return subprocess.run(["git","cat-file","-e",f"origin/main:{p.relative_to(W)}"],cwd=W,capture_output=True).returncode==0
files=[p for p in files if not on_main(p)]  # a landed record is never rewritten (records door 4537, B6); only new files are redacted
n=0
for p in files:
    t=p.read_text(encoding="utf-8", errors="replace"); k=sum(t.count(f) for f in forms)
    if not k: continue
    t=t.replace(f"/Users/{user}","~").replace(f"-Users-{user}","-<user>")
    p.write_text(f"*Landed copy: {k} occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*\n\n"+t, encoding="utf-8"); n+=1
print("  account name redacted in", n, "file(s)")
h=W/"exchange/THE_HANDOFF.md"; t=h.read_text()
t+="\n*Dated note under §12, 2026-09-25 (records door 4537, could-not-verify; the hand): the register snapshot the table above measured (119 lines, sha `26204fb5…`) was lost when the session scratchpad was cleared by a reboot at 07:30 IST; the landed `exchange/digests/cost-ledger-2026-09-24.md` is main's copy plus the eight night rows the transcript replay recovered, and M-1's own awk over it gives doors 16 rows 121,821–487,494, re-checks 3 rows 23,332–79,084, makers 7 rows 148,834–443,229 (two maker rows of the snapshot were not recovered by the replay); the table's figures stand as measured on the snapshot and are not re-derivable from the tree.*\n"
h.write_text(t); print("  THE_HANDOFF §12: the snapshot note appended")
PY3
# 6. person-data pre-scan of every new or changed .md (the class only, never the value), before the checker
cd "$W" && python3 - <<'PY'
import pathlib, importlib.util, subprocess, sys
spec = importlib.util.spec_from_file_location("pii", "packages/spine/pii.py"); pii = importlib.util.module_from_spec(spec); spec.loader.exec_module(pii)
bad = []
for f in subprocess.run(["git","status","--porcelain"],capture_output=True,text=True).stdout.splitlines():
    p = f[3:].strip()
    paths = list(pathlib.Path(p).rglob("*.md")) if p.endswith("/") else ([pathlib.Path(p)] if p.endswith(".md") else [])
    for q in paths:
        if [c for c in (pii.non_fictional_pii(q.read_text(encoding="utf-8", errors="replace").replace("noreply@anthropic.com","")) or [])]: bad.append(str(q))
print("person-data pre-scan:", "clean" if not bad else "REFUSED (class only): " + ", ".join(bad)); sys.exit(2 if bad else 0)
PY
git -C "$W" add -A; bash "$S/describe-landing.sh" "$W" INDEX > "$S/landing-7v3-files.txt" 2>/dev/null || true; echo "  landing description written: $S/landing-7v3-files.txt (categories measured from the bytes; the message is built from it)"
echo "changed/new files: $(git -C "$W" status --porcelain | wc -l | tr -d ' ')"
echo "NEXT: read git -C $W status; commit with the trailers; python3 evals/check_landing.py --base origin/main --head HEAD (gate the push on its exit status); push; PR; the records door."
