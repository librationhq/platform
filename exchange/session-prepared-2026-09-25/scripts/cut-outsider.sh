#!/bin/bash
# The outsider landing (run when door 4611 has confirmed the second commit and no other landing is open): maker 4596's commits, the door's and the maker's reports; J-1.outsider RED → AMBER by the hand's step (the mechanism, two witnesses, the door's evidence); J-1's and J-1.interrupted's sentences the new read contradicts restated (door 4611 A5).
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad
[ "$(grep -c EDIT_ME_ "$0")" -gt 1 ] && { echo "REFUSED: a placeholder remains in $0"; exit 2; }
export REPORTS="$S/doors/outsider-reenters-triage-DOOR-4611.md:evidence/doors/outsider-2026-09-26/DOOR-4611.md $S/makers/outsider-reenters-triage-MAKER-4596.md:evidence/makers/outsider-2026-09-26/MAKER-4596.md"
cat > "$S/ledger-outsider-run.py" <<'PY'
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines(); done=[]
def row(id_):
    i=[k for k,l in enumerate(rows) if l.startswith(f"| {id_} |")]; assert len(i)==1, (id_, i); return i[0]
def cells(i): return [x.strip() for x in rows[i].strip().strip("|").split("|")]
def put(i,c): rows[i]="| "+" | ".join(c)+" |"
i=row("J-1.outsider"); c=cells(i); assert c[7]=="RED", c[7]
c[2]=("Failure path, the outside reporter (ruling 117): a card with no dispatched audience re-enters triage with the reporter told so. Built (maker 4596, door 4611): a named human reopens a `closed_not_campus` card on which no notice was ever dispatched (Guard note G-4's predicate); the terminal organ returns it to `triaged` by the statespec's own `reopen_verdict_error`, through the proof gate, sealed `card.reterminalized{verdict_error}`; the ratification the wrong verdict followed is disowned (`_LIVE_RATIFICATION`), so the card waits `unclaimed` until a named human ratifies afresh. The reporter's read (`GET /api/reports/{report_id}`, no session, keyed by the receipt's id — the open queue's existing posture, door 4611 §4) says the report is back, in the hand's words seated under ruling 100 and put to the founder to strike or amend, and is one flat 404 otherwise. M-4's rehearsal walks it (journey 1's ⑥b). AMBER because the reporter-facing words await the founder's word and no screen links to the read and no SMS or email carries it; once the card leaves triage the read says nothing (the seated reporter's-return rows are another unit); the holds read says `returns_to_triage` for such a card until the return (door 4611 A10; the maker's second commit)")
c[3]="packages.spine.worker::_verdict_errors; packages.spine.worker::_terminal; packages.spine.worker::_ratified_claims; route:GET /api/reports/{report_id}"
c[4]="tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG; tests/test_verification.py::Attestation::test_a_card_RE_ENTERED_by_the_ACT_attests_on_its_FRESH_ratification"
c[6]="; ".join([x.strip() for x in c[6].split(";") if x.strip()]+["evidence/doors/outsider-2026-09-26/DOOR-4611.md"]); c[7]="AMBER"; put(i,c); done.append("J-1.outsider RED → AMBER")
i=row("J-1"); c=cells(i); old="The member cannot follow up: no member route reads a report back."; assert c[2].count(old)==1, c[2][:200]
c[2]=c[2].replace(old,"The member cannot follow up beyond one read: one member route (`GET /api/reports/{report_id}`, J-1.outsider) reads back one state, the verdict-error return, and nothing else (door 4611 A5)."); put(i,c); done.append("J-1 text")
i=row("J-1.interrupted"); c=cells(i)
old1="There is no member session and no status door"; assert c[2].count(old1)==1, c[2][:200]
c[2]=c[2].replace(old1,"There is no member session and no status door beyond J-1.outsider's one narrow read (the verdict-error return)")
old2="finds no route under the member surface `/api/reports` that reads a report back"
if c[2].count(old2)==1: c[2]=c[2].replace(old2,"finds one member read, `GET /api/reports/{report_id}` (J-1.outsider), which answers her report exactly as it answers an id that names no report, so nothing reads it back")
elif c[4].count(old2)==1: c[4]=c[4].replace(old2,"finds one member read, `GET /api/reports/{report_id}` (J-1.outsider), which answers her report exactly as it answers an id that names no report, so nothing reads it back")
else: raise AssertionError("the interrupted row's route sentence not found")
put(i,c); done.append("J-1.interrupted text")
p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  "+"; ".join(done)+"; counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
PY
export LEDGER_FIX="$S/ledger-outsider-run.py"
bash "$S/cut-unit.sh" outsider evidence/doors/outsider-2026-09-26 \
 "landing: J-1.outsider under ruling 117 — a reopened not-campus card with no dispatched audience re-enters triage and its reporter's read says so (RED → AMBER); maker 4596; door 4611 SAFE; J-1 and J-1.interrupted restated; ruling 89's one line" \
 "outsider: a reopened not-campus card with no dispatched audience re-enters triage, and its reporter's read says so (J-1.outsider, ruling 117)" \
 "Ruling 117's outsider re-entry lands under ruling 89 (green CI; one non-builder review: door 4611, SAFE on 437b09c6 — confirmed on 34883744: its A1 and A2 (the proof gate and the prior_terminal clause) witnessed red under its own σ10 and σ11, its A3 (the spec's claims-in-force sentence) and A4 (the attestation read's docstring) made true, its A10 met by the new hold word returns_to_triage; its A5 is carried by this landing's ledger step; its A6 (the words) is put to the founder; its A7–A10 are recorded as read). The performer (packages/spine/worker.py): a card with base reopened_for_correction, prior_terminal closed_not_campus and no notice ever dispatched (Guard note G-4's predicate) is returned to triaged by the statespec's own reopen_verdict_error through the proof gate, sealed card.reterminalized{verdict_error}; a live-ratification predicate makes routing refuse the ratification the wrong verdict followed until a named human ratifies afresh (sealed claim.reratified{supersedes_seq}). The read (packages/spine/api/app.py): GET /api/reports/{report_id}, no session, keyed by the receipt's id, answers 200 with one state and the words only while the card is triaged after a verdict error, and one flat 404 otherwise — door 4611: 'it tells exactly went back to triage and nothing else. This is the open queue's existing posture, which the founder holds; it is not a new leak'. The words a reporter reads are the hand's seating under ruling 100 and are put to the founder to strike or amend (door 4611 A6: 'and that decision was wrong' rests on the machine's reading of a named human's reopen on a no-audience card; two clauses sit close to a promise). Journey 1 walks the leg (⑥b); the docstrings that said the act had no performer are corrected; the map regenerated for the one route. The row moves RED → AMBER by the hand's step; J-1's and J-1.interrupted's sentences the read contradicts are restated (door 4611 A5). Cost in the register." \
 "unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md" \
 437b09c679e2532cc5d839cdb3a51c7e88a9f2cf 348837443ba04b062422c046c6874efbd53406a2
