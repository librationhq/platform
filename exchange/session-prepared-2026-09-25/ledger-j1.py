#!/usr/bin/env python3
"""The J-1 rehearsal's rows, applied by the hand at the landing: the seven rows maker 4544 proposed verbatim in its report (the last proposal of each id wins — the cure section re-proposed four after door 4550's B1), with door 4550's report added to J-1's evidence; the maker proposed no state moves. Regenerates the counts; exits with the module's status."""
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); REPORT=pathlib.Path(sys.argv[2]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines()
DOOR="evidence/doors/m4-j1-2026-09-25/DOOR-4550.md"
def _union(base, prop):
    # the base row's citations are never dropped by a proposal written against an older base; the proposal's are added after them, in order, without repeats
    items=[x.strip() for x in base.split(";") if x.strip() and x.strip()!="n/a"]
    for x in [y.strip() for y in prop.split(";") if y.strip() and y.strip()!="n/a"]:
        if x not in items: items.append(x)
    return "; ".join(items) if items else (prop.strip() or base.strip())
proposed={}
for l in REPORT.read_text(encoding="utf-8").splitlines():
    if l.startswith("| J-1") or l.startswith("| J-all.privacy |"):
        rid=l.split("|")[1].strip(); proposed[rid]=l.rstrip()
assert set(proposed)>={"J-1","J-1.distress","J-1.ambiguity","J-1.interrupted","J-all.privacy","J-1.appeals","J-1.outsider"}, sorted(proposed)
def find(prefix):
    idx=[i for i,l in enumerate(rows) if l.startswith(prefix)]; assert len(idx)==1,(prefix,idx); return idx[0]
for rid,line in proposed.items():
    i=find(f"| {rid} |"); old=[x.strip() for x in rows[i].strip().strip("|").split("|")]; new=[x.strip() for x in line.strip().strip("|").split("|")]
    assert len(new)==8, (rid, len(new)); assert new[7]==old[7], (rid, "state move proposed", old[7], new[7])
    new[6]=new[6].replace("<M-4 J1 door report, at its landed path>", DOOR)
    new[4]=_union(old[4], new[4]); new[6]=_union(old[6], new[6])
    if rid=="J-1" and DOOR not in new[6]: new[6]=new[6]+"; "+DOOR
    if rid=="J-1.appeals": new[2]=new[2].replace("no route the route census classifies offers one", "no served route path names an appeal (door 4550's A19: the module's check is a path-substring test)")
    rows[i]="| "+" | ".join(new)+" |"
p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  J-1 rows applied ("+", ".join(sorted(proposed))+"); counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
