#!/bin/bash
# The one-line-verdict landing (run when door 4621 is SAFE on a00ee83a and no other landing is open): maker 4617's one commit, the two reports, R-S8.tamper's delta by the hand's step (the maker's proposed sentence, mechanism, witness and evidence unions; no state move), the log line. Cut from CURRENT origin/main by cut-unit.sh.
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad
[ "$(grep -c EDIT_ME_ "$0")" -gt 1 ] && { echo "REFUSED: a placeholder remains in $0"; exit 2; }
export REPORTS="$S/makers/raw-seq-verdicts-MAKER-4617.md:evidence/makers/raw-seq-verdicts-2026-09-26/MAKER-4617.md $S/doors/raw-seq-verdicts-DOOR-4621.md:evidence/doors/raw-seq-verdicts-2026-09-26/DOOR-4621.md"
cat > "$S/ledger-raw-seq-run.py" <<'PY'
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines(); done=[]
def row(id_):
    i=[k for k,l in enumerate(rows) if l.startswith(f"| {id_} |")]; assert len(i)==1, (id_, i); return i[0]
def cells(i): return [x.strip() for x in rows[i].strip().strip("|").split("|")]
def put(i,c): rows[i]="| "+" | ".join(c)+" |"
i=row("R-S8.tamper"); c=cells(i); assert c[7]=="AMBER", c[7]
sent="Each refusal is one verdict line whatever string an event's `seq` or a card's `card_id` holds: the seq is printed as its repr, and a card_id that is not printable one-line text too, in the published and in-tree verifiers alike (maker 4617; door 4607 A4; door 4621)."
assert sent not in c[2]; c[2]=c[2].rstrip()+" "+sent
m="packages.spine.proof.verify::verify_export"; assert m not in c[3]; c[3]="; ".join([x.strip() for x in c[3].split(";") if x.strip()]+[m])
ws=["tests/test_third_party_verifier.py::TheStandaloneVerifier::test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line","tests/test_proof_verify.py::ProofVerify::test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line"]
for w in ws: assert w not in c[4]
c[4]="; ".join([x.strip() for x in c[4].split(";") if x.strip()]+ws)
c[6]="; ".join([x.strip() for x in c[6].split(";") if x.strip()]+["evidence/doors/raw-seq-verdicts-2026-09-26/DOOR-4621.md"]); put(i,c); done.append("R-S8.tamper: the one-line-verdict sentence, mechanism, two witnesses and the door's evidence")
p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m2=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m2.start(2)]+out.strip()+"\n"+t[m2.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  "+"; ".join(done)+"; no state move; counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
PY
export LEDGER_FIX="$S/ledger-raw-seq-run.py"
bash "$S/cut-unit.sh" raw-seq-verdicts evidence/doors/raw-seq-verdicts-2026-09-26 \
 "landing: a hostile seq or card_id stays on one verdict line in both verifiers (door 4607 A4) — maker 4617; door 4621 SAFE; R-S8.tamper's sentence, mechanism, witnesses and evidence, no state move; ruling 89's one line" \
 "verifiers: a hostile seq or card_id stays on one verdict line, in both verifiers (door 4607's A4)" \
 "Door 4607's A4 is cured under ruling 89 (green CI; one non-builder review: door 4621, SAFE on a00ee83a — \"BLOCKING: None\"; every interpolation of a bundle-controlled value read at the tip in both files; its own matrix of 130 hostile bundles over three line breaks and a bare space, through the published CLI and the in-tree verifier, two lines on main and one line with the value's repr on the tip, on Python 3.14 and 3.12; the maker's two witnesses red on main's verifier bytes and green on the tip; the modules green; the oracle's module set and partition equal; nine advisories, the ledger sentence narrowed on its A3 to a string seq or card_id). The finding: a hostile string seq holding a newline that passes the earlier layers made the canonical, chain and coverage verdicts two lines in both verifiers, the second beginning 'GREEN: forged' — a forged verdict to a reader who takes the last line, against the tool's one-line contract (F-1, P-2c). The cure (maker 4617; five files, +200/−22 by numstat): every verdict or failure message of verifier/verify_libration_export.py and packages/spine/proof/verify.py that interpolates a bundle-controlled value prints the seq as its repr and a card_id bare only when it is printable one-line text, repr otherwise, so the line stays one line and the value's bytes are shown; the two verifiers agree in shape; the README states the one-line verdict in five added lines. Witnesses, red first on main's verifier bytes then green: 27 hostile cases over three line breaks (a newline, a carriage return, U+2028) for the canonical, chain and coverage layers by seq and the merkle and timestamp layers by card_id, driven through the published CLI as a subprocess (test_third_party_verifier) and through the in-tree read_export/verify_export (test_proof_verify, beside its existing verify_export refusal tests), each asserting the exit code, the kind of every stdout line and which lines carry the value's repr; the standalone run on the fixture export green. Found outside the unit by the maker and owed: two hostile shapes (a JSON-list card_id; an event without 'literal') crash the CLI with a traceback and no verdict line. Ledger: R-S8.tamper gains the sentence, the in-tree mechanism, the two witnesses and the door's evidence; AMBER stays for the row's own journey-5 reason." \
 "unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md" \
 a00ee83a2d11baaac0c6ebb02f58c40a3bcd11d4
