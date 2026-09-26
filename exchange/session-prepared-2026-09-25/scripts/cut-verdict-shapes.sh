#!/bin/bash
# The verdict-shapes landing (run when door 4624 is SAFE on 43fe2bcf and no other landing is open): maker 4623's one commit, the two reports, R-S8.tamper's and R-S8.truncation's deltas by the hand's step (the maker's proposed sentences, witness and evidence unions; no state move), the log line. Cut from CURRENT origin/main by cut-unit.sh.
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad
[ "$(grep -c EDIT_ME_ "$0")" -gt 1 ] && { echo "REFUSED: a placeholder remains in $0"; exit 2; }
export REPORTS="$S/makers/verdict-shapes-MAKER-4623.md:evidence/makers/verdict-shapes-2026-09-26/MAKER-4623.md $S/doors/verdict-shapes-DOOR-4624.md:evidence/doors/verdict-shapes-2026-09-26/DOOR-4624.md"
cat > "$S/ledger-verdict-shapes-run.py" <<'PY'
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines(); done=[]
def row(id_):
    i=[k for k,l in enumerate(rows) if l.startswith(f"| {id_} |")]; assert len(i)==1, (id_, i); return i[0]
def cells(i): return [x.strip() for x in rows[i].strip().strip("|").split("|")]
def put(i,c): rows[i]="| "+" | ".join(c)+" |"
def union(cell, items):
    have=[x.strip() for x in cell.split(";") if x.strip()]
    for it in items:
        assert it not in have, it
    return "; ".join(have+items)
ev="evidence/doors/verdict-shapes-2026-09-26/DOOR-4624.md"
i=row("R-S8.tamper"); c=cells(i); assert c[7]=="AMBER", c[7]
old="and a card_id that is not printable one-line text too"; assert c[2].count(old)==1
c[2]=c[2].replace(old,"and a card_id too unless it is a UUID's text (maker 4623; door 4621 A5)")
sent="A field whose shape the layer reading it cannot use — an event missing a canonical-envelope field other than `seq`, a card_id neither a string nor null, an event_id that is not a string — is that layer's one-line refusal (RED [canonical] or RED [merkle], exit 1), never a stack trace, in both verifiers alike (maker 4623; door 4621 A9; door 4624 A3 narrowed the sentence: a missing `seq` is UNUSABLE, and a leaf row of the wrong shape is passed over, not refused)."
assert sent not in c[2]; c[2]=c[2].rstrip()+" "+sent
c[4]=union(c[4],["tests/test_third_party_verifier.py::TheStandaloneVerifier::test_a_WRONG_SHAPE_is_one_line_and_only_a_UUID_card_is_bare","tests/test_proof_verify.py::ProofVerify::test_a_WRONG_SHAPE_is_one_line_and_only_a_UUID_card_is_bare"])
c[6]=union(c[6],[ev]); put(i,c); done.append("R-S8.tamper: the UUID-only bare id, the wrong-shape sentence, two witnesses, the door's evidence")
i=row("R-S8.truncation"); c=cells(i); assert c[7]=="AMBER", c[7]
sent2="A pin the in-tree verifier is handed that is not an integer is printed as its repr in both truncation lines, so a string pin equal to a hostile seq stays one line (maker 4623; door 4621 A8)."
assert sent2 not in c[2]; c[2]=c[2].rstrip()+" "+sent2
c[4]=union(c[4],["tests/test_proof_verify.py::ProofVerify::test_a_PIN_equal_to_a_hostile_seq_is_said_on_one_line"])
c[6]=union(c[6],[ev]); put(i,c); done.append("R-S8.truncation: the pin sentence, one witness, the door's evidence")
p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m2=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m2.start(2)]+out.strip()+"\n"+t[m2.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  "+"; ".join(done)+"; no state move; counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
PY
export LEDGER_FIX="$S/ledger-verdict-shapes-run.py"
bash "$S/cut-unit.sh" verdict-shapes evidence/doors/verdict-shapes-2026-09-26 \
 "landing: a field of the wrong shape is its layer's one-line refusal in both verifiers; a card_id is bare only as a UUID (door 4621 A5, A7, A8, A9) — maker 4623; door 4624 SAFE; R-S8.tamper's and R-S8.truncation's sentences, witnesses and evidence, no state move; ruling 89's one line" \
 "verifiers: a field of the wrong shape is its layer's one-line refusal; a card_id is bare only as a UUID (door 4621's A5, A7, A8, A9)" \
 "Door 4621's A5, A7, A8 and A9 and maker 4617's §10 are cured under ruling 89 (green CI; one non-builder review: door 4624, SAFE on 43fe2bcf — \"BLOCKING: None\"; every verdict path read whole at the tip; its own hostile bundles on main and the tip — a JSON array, object and null card_id, an event without literal and with a list literal, a string pin at the equal-seq branch, a card_id with a space, UUID-shaped ids upper-cased or lengthened — each one line on the tip; the maker's witnesses red on main's verifier bytes and green on the tip; the modules and the oracle's shape green; seven advisories, its A3 narrowing the ledger sentence, its A1/A2/A4/A5/A6 owed as a follow-up: a deeply nested value still raises in both verifiers, the README's universal clause is false for checkpoint_id, the in-tree verifier still raises on three seq shapes the CLI calls UNUSABLE, the events table's types are enforced for card_id and event_id only, and EXPORT_FORMAT's A9 paragraph under-counts main's GREENs). The findings: a JSON array or object as a card_id and an event without its literal crashed both verifiers with a traceback and no verdict line, against the tool's F-1 contract ('ONE verdict line, never a stack-trace'); the in-tree equal-seq truncation line printed the caller's pin raw; the published CLI's header stated the P-2c checkpoint_id rule but not the seq/card_id rule and EXPORT_FORMAT.md lacked it; a printable card_id was printed undelimited, so a card_id holding spaces carried text into its line. The cure (maker 4623; six files, +338/−81 by numstat): in both verifiers a field whose shape the layer reading it cannot use — an event missing a canonical-envelope field, a card_id neither a string nor null, a leaf or event_id that is not a string — is that layer's one-line refusal in the existing layers' words (no new layer), exit 1, never a stack trace; a card_id is printed bare only when it is a UUID's text and as its repr otherwise; the in-tree pin as its repr in both truncation lines; the header, EXPORT_FORMAT.md (dated) and the README state the rule. Witnesses, red first on main's verifier bytes then green: three new tests across the CLI (as a subprocess) and the in-tree verifier, each case exactly one verdict line, red at the named layer, exit 1, no traceback; the standalone run on the fixture export green. Disclosed by the maker: the cure is wider than the two named shapes at the same sites; the coverage line's quoting is left as it was; the cosmetic ''s of door 4621's A6 is not touched. Ledger: R-S8.tamper and R-S8.truncation gain their sentences, witnesses and the door's evidence; AMBER unchanged." \
 "unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md" \
 43fe2bcfe916d193e37ae9574c2e90b7478412cb
