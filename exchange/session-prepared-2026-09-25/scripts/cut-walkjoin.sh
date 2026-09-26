#!/bin/bash
# The walk-join/truncation landing (run when door 4607 is SAFE on b9c6381a and no other landing is open): maker 4595's one commit, the door's and the maker's reports; R-S8.truncation gains the witness and the door's evidence by the hand's step (no state move).
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad
[ "$(grep -c EDIT_ME_ "$0")" -gt 1 ] && { echo "REFUSED: a placeholder remains in $0"; exit 2; }
export REPORTS="$S/doors/walkjoin-truncation-DOOR-4607.md:evidence/doors/walkjoin-truncation-2026-09-26/DOOR-4607.md $S/makers/walkjoin-truncation-MAKER-4595.md:evidence/makers/walkjoin-truncation-2026-09-26/MAKER-4595.md"
cat > "$S/ledger-walkjoin-run.py" <<'PY'
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines()
i=[k for k,l in enumerate(rows) if l.startswith("| R-S8.truncation |")]; assert len(i)==1; i=i[0]; c=[x.strip() for x in rows[i].strip().strip("|").split("|")]
old="A pinned head that is not reached is refused as truncation, in both verifiers"; assert c[2].count(old)==1, c[2][:300]
c[2]=c[2].replace(old, old+", in the same words, which name the field that missed — a dropped tail (the last seq short of the pin) or a row hash at the pinned seq that is not the pinned one — the head, or an earlier event with the chain re-derived after it, was rewritten (maker 4595, door 4607; door 4549 A4)")
c[4]="; ".join([x.strip() for x in c[4].split(";") if x.strip()]+["tests/test_third_party_verifier.py::TheStandaloneVerifier::test_a_MISSED_head_is_SAID_as_what_was_COMPARED_in_both_verifiers"])
c[6]="; ".join([x.strip() for x in c[6].split(";") if x.strip()]+["evidence/doors/walkjoin-truncation-2026-09-26/DOOR-4607.md"])
rows[i]="| "+" | ".join(c)+" |"; p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  R-S8.truncation: one clause, one witness, the door's evidence; no state move; counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
PY
export LEDGER_FIX="$S/ledger-walkjoin-run.py"
bash "$S/cut-unit.sh" walkjoin-truncation evidence/doors/walkjoin-truncation-2026-09-26 \
 "landing: test_walk_join stops its container (door 4549) and the verifiers' head words say which field missed (door 4549 A4); maker 4595; door 4607 SAFE on b9c6381a and confirmed on b66c96e7; R-S8.truncation gains one clause and one witness, no state move; ruling 89's one line" \
 "fix: the head check says which field missed, in both verifiers; test_walk_join stops its container" \
 "Two small owed units land under ruling 89 (green CI; one non-builder review: door 4607, SAFE on b9c6381a — its A2, A3 and A5 are met by the maker's second commit b66c96e7, confirmed by the door (the 72-case grid the same in both verifiers; the non-integer pin refused in the in-tree verifier as on main; the container count 0); its A9 (the published verifier's function, called directly with a non-integer pin the command line cannot produce, still raises where main refused) and A4 (other verdicts print the raw seq) are recorded as owed). (1) packages/spine/tests/test_walk_join.py (+1): tearDownClass stops the container start_db opened, which door 4549 found left behind; the maker measured one container named for its worker before, none after. (2) The head check's refusal words in the published verifier (verifier/verify_libration_export.py, +20/−6 then +3/−2) and the in-tree one (packages/spine/proof/verify.py, +19/−6 then +6/−5): door 4549's capture read 'the chain head is seq 44, not the pinned head seq 44 — a trailing card may have been deleted after export' for a rewritten head — a seq unequal to itself, a deletion blamed. The words now name the field that missed: a dropped tail (the last seq short of the pin) or a row hash at the pinned seq that is not the pinned one (the head, or an earlier event with the chain re-derived after it, was rewritten — door 4607 A2), the same words in both verifiers; the in-tree verifier keeps refusing a non-int pin seq as main did (door 4607 A3); test_third_party_verifier's own container is stopped too (door 4607 A5); what is refused is unchanged — the maker: 'both verifiers refuse exactly as before'. The witness (packages/spine/tests/test_third_party_verifier.py, +73/−1 then +17/−6) asserts both verifiers' words per case, red first on the base's bytes ('FAILED (failures=4)'), green on the tip; test_third_party_verifier, test_proof_verify and journey 5 in one process 'Ran 37 tests' OK. Cost in the register." \
 "unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md" \
 b9c6381a2bf04e3bf4c46e67990fe56b18e37d44 b66c96e7ddf11fd00faf23a9b84f0250f041642a
