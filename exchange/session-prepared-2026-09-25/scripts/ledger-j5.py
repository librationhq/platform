#!/usr/bin/env python3
"""The J-5 rehearsal's rows, applied by the hand at the landing (the maker proposed; door 4549 SAFE on 65ed4135): J-5's capability re-stated as the maker wrote it, the module added as a witness to J-5, J-all.privacy, R-S8.tamper and R-S8.truncation, door 4549's report added to J-5's evidence; no state moves (J-5 stays AMBER: the OpenSSL hedge and the as-of question). Regenerates the counts; exits with the module's status."""
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines()
MOD="tests/test_journey_5_verifier_establishes.py::VerifierEstablishes::test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE"
DOOR="evidence/doors/m4-j5-2026-09-25/DOOR-4549.md"
def find(prefix):
    idx=[i for i,l in enumerate(rows) if l.startswith(prefix)]; assert len(idx)==1,(prefix,idx); return idx[0]
def cells(i): return [x.strip() for x in rows[i].strip().strip("|").split("|")]
def put(i,c): rows[i]="| "+" | ".join(c)+" |"
i=find("| J-5 |"); c=cells(i)
c[2]="Verifier, establishing what happened (essential journey 5). A stranger verifies an operator-fetched export with the published CLI in its own process, the CA and the head pinned; the J-5 rehearsal walks a returned card (U11i) to that verdict, reads the return from the bundle alone, establishes every approval on the card under its human's name from the bundle, and the CLI refuses a flipped byte, a rewritten tail event and a planted imprint. The as-of question cannot be asked (AC-9). Every witness drives the published verifier's OpenSSL, which doors 4506 and 4510 could not verify on CI's OpenSSL 3.0.x"
if MOD not in c[4]: c[4]=(c[4]+"; "+MOD) if c[4] else MOD
if DOOR not in c[6]: c[6]=c[6]+"; "+DOOR
put(i,c)
for rid in ("J-all.privacy","R-S8.tamper","R-S8.truncation"):
    j=find(f"| {rid} |"); c=cells(j)
    if MOD not in c[4]: c[4]=(c[4]+"; "+MOD) if c[4] else MOD
    put(j,c)
p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  J-5 rows applied; counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
