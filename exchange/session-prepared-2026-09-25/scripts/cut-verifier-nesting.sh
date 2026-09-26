#!/bin/bash
# The verifiers-nesting landing (run when door 4628 is SAFE on 3dc3a528 and no other landing is open): maker 4626's one commit, the two reports, R-S8.tamper's delta by the hand's step (the maker's proposed sentences, witness and evidence unions; no state move), the log line. Cut from CURRENT origin/main by cut-unit.sh. Placeholders (EDIT-ME) are filled from the door's report before the run.
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad
[ "$(grep -c EDIT_ME_ "$0")" -gt 1 ] && { echo "REFUSED: a placeholder remains in $0"; exit 2; }
export REPORTS="$S/makers/verifier-nesting-MAKER-4626.md:evidence/makers/verifier-nesting-2026-09-26/MAKER-4626.md $S/doors/verifier-nesting-DOOR-4628.md:evidence/doors/verifier-nesting-2026-09-26/DOOR-4628.md"
cat > "$S/ledger-verifier-nesting-run.py" <<'PY'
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
ev="evidence/doors/verifier-nesting-2026-09-26/DOOR-4628.md"
i=row("R-S8.tamper"); c=cells(i); assert c[7]=="AMBER", c[7]
old="unless it is a UUID's text (maker 4623; door 4621 A5), in the published and in-tree verifiers alike"; assert c[2].count(old)==1, c[2].count(old)
c[2]=c[2].replace(old,"unless it is a UUID's text (maker 4623; door 4621 A5), and a checkpoint_id by the card_id's rule (maker 4626; door 4624 A2), in the published and in-tree verifiers alike")
sent="A bundle nested more than 100 arrays and objects deep, or past the reading Python's own JSON parser, is one UNUSABLE line (exit 2; in-tree `unusable`) before any layer reads it, never a traceback; an event without `seq`, or with seqs the sort cannot order, is `unusable` in-tree as it is UNUSABLE in the CLI; a `tenant_id`, `literal` or `actor_type` that is not a string, or an `actor_ref` neither a string nor null, is RED [canonical] on one line, however the canonical bytes were derived (it was GREEN), while `seq`'s type is not checked; a missing or non-string `event_id` is named in its card's leaf refusal (maker 4626; door 4624 A1, A4, A5, A6)."
assert sent not in c[2]; c[2]=c[2].rstrip()+" "+sent
c[4]=union(c[4],["tests/test_third_party_verifier.py::TheStandaloneVerifier::test_a_DEEPLY_NESTED_file_is_ONE_UNUSABLE_line_never_a_traceback","tests/test_proof_verify.py::ProofVerify::test_a_DEEPLY_NESTED_bundle_is_ONE_UNUSABLE_line_never_a_raise","tests/test_third_party_verifier.py::TheStandaloneVerifier::test_a_TYPE_the_table_forbids_is_one_line_and_every_id_is_bare_only_as_a_UUID","tests/test_proof_verify.py::ProofVerify::test_a_TYPE_the_table_forbids_is_one_line_and_every_id_is_bare_only_as_a_UUID"])
c[6]=union(c[6],[ev]); put(i,c); done.append("R-S8.tamper: the checkpoint_id clause, the nesting/types sentence, four witnesses, the door's evidence")
p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m2=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m2.start(2)]+out.strip()+"\n"+t[m2.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  "+"; ".join(done)+"; no state move; counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
PY
export LEDGER_FIX="$S/ledger-verifier-nesting-run.py"
bash "$S/cut-unit.sh" verifier-nesting evidence/doors/verifier-nesting-2026-09-26 \
 "landing: a bundle nested past 100 is one UNUSABLE line in both verifiers, the table's string types are enforced, a checkpoint_id is bare only as a UUID (door 4624 A1, A2, A4, A5, A6) — maker 4626; door 4628 SAFE; R-S8.tamper's sentence, witnesses and evidence, no state move; ruling 89's one line" \
 "verifiers: a bundle nested past 100 is one UNUSABLE line, the table's string types are enforced, a checkpoint_id is bare only as a UUID (door 4624's A1, A2, A4, A5, A6)" \
 "Door 4624's A1, A2, A4, A5 and A6 are cured under ruling 89 (green CI; one non-builder review: door 4628, SAFE on 3dc3a528 — EDIT_ME_DOOR_4628). The findings (door 4624, advisory at the time): a value nested deep enough raised in both verifiers with a traceback and no verdict line; the README's clause that no value draws a line of its own was false for a checkpoint_id, which was printed bare whatever text it held; the in-tree verifier raised on three seq shapes (a missing seq, seqs of mixed types, object seqs) that the published CLI calls UNUSABLE; the events table's types were enforced for card_id and event_id only, so a tenant_id, literal or actor_type of the wrong type verified GREEN; and EXPORT_FORMAT's A9 paragraph under-counted main's GREENs. The cure (maker 4626; one commit, seven files, +488/−19 by numstat, the sum of its seven lines): in both verifiers a bundle nested more than 100 arrays and objects deep, or past the reading Python's own JSON parser, is one UNUSABLE line (exit 2; in-tree unusable) before any layer reads it, by one iterative walk with a RecursionError belt in the same words; the in-tree seq sort's KeyError and TypeError become the CLI's UNUSABLE line; a tenant_id, literal or actor_type that is not a string, or an actor_ref neither a string nor null, is RED [canonical] on one line at the layer that reads them; a checkpoint_id is printed bare only as a UUID's text and as its repr otherwise; a missing or non-string event_id is named in its card's leaf refusal in the existing form; the header, EXPORT_FORMAT.md (dated paragraphs; the A9 count corrected in dated form) and the README state the rules. Witnesses, red first on main's verifier bytes then green: two new tests in each of the in-tree and standalone modules (deep nesting at depths 100, 101, 12,000 and 200,000; fifteen typed cases), the CLI as a subprocess asserting exact stdout, exit code and empty stderr; eleven one-hunk sabotages each caught by a named witness; both modules green in one process (45 tests); the fourteen reader modules green (201 tests, run before the maker's last text edits, the one EXPORT_FORMAT-reading test re-run green after them); the standalone run on a real export byte-identical to main's. Disclosed by the maker: seq's integer type is not enforced, because an integer rule would refuse #292's string-seq witnesses at CANONICAL first — EXPORT_FORMAT names the exception; on a parser RecursionError the in-tree read_export returns a stand-in nested past the cap so that the walk refuses it; whether an E* test already refuses each sabotage (S2) was not run; CI's 3.12 was not run here (the DB-free depth probe ran under 3.12.14); Python 3.10/3.11 not measured; the producer's depth measured on the fixture's export only (5). Ledger: R-S8.tamper gains the checkpoint_id clause, the nesting-and-types sentence, four witnesses and the door's evidence; AMBER unchanged. Cost: maker 4626 434,774 tokens (harness), 142 tool uses, 40 min 35 s; door 4628 EDIT_ME_DOOR_4628_COST." \
 "unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md" \
 3dc3a5283ca0be13fbf3dfd7bee9c157ff52fcf3
