#!/usr/bin/env python3
"""A cure unit's ledger row, applied by the hand at the landing: ONE named state move (old -> new) on ONE row, the maker's proposed 8-cell row (the last proposal of that id in its report) with any door placeholder filled by the landed door path; the base row's witness and evidence citations are never dropped (union); the description is the maker's proposal with the hand's history clause prepended (the prior state and the door that measured it) so the cured claim is never read beside its negation; the landed door path added to evidence. Refuses if the row is absent (the landing that adds it must go first), if the old state is not the expected one, or if any other row is proposed. Usage: ledger-move.py <worktree> <maker report> <row id> <old state> <new state> <landed door path> "<history clause>". Regenerates the counts; exits with the module's status."""
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); REPORT=pathlib.Path(sys.argv[2]); RID=sys.argv[3]; OLD=sys.argv[4]; NEW=sys.argv[5]; DOOR=sys.argv[6]; HISTORY=sys.argv[7]
p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines()
def _union(base, prop):
    items=[x.strip() for x in base.split(";") if x.strip() and x.strip()!="n/a" and x.strip()!="—"]
    for x in [y.strip() for y in prop.split(";") if y.strip() and y.strip()!="n/a" and y.strip()!="—"]:
        if x not in items: items.append(x)
    return "; ".join(items) if items else (prop.strip() or base.strip())
proposed={}
for l in REPORT.read_text(encoding="utf-8").splitlines():
    if l.startswith("| J-") or l.startswith("| R-") or l.startswith("| G-") or l.startswith("| L-") or l.startswith("| AC-"):
        c=[x.strip() for x in l.strip().strip("|").split("|")]
        if len(c)==8 and c[7] in ("GREEN","AMBER","RED","WAITS-FOUNDER"): proposed[c[0]]=c
assert set(proposed)=={RID}, ("exactly one row must be proposed", sorted(proposed))
new=[re.sub(r"<[^>]*door[^>]*>", DOOR, x) for x in proposed[RID]]
hits=[i for i,l in enumerate(rows) if l.startswith(f"| {RID} |")]
assert len(hits)==1, (RID, "the row must already exist on main (the landing that adds it goes first)", hits)
i=hits[0]; old=[x.strip() for x in rows[i].strip().strip("|").split("|")]
assert old[7]==OLD, (RID, "old state", old[7], "expected", OLD); assert new[7]==NEW, (RID, "new state proposed", new[7], "expected", NEW)
new[2]=HISTORY.strip().rstrip(".")+". "+new[2].strip()
# the door's named corrections of the proposal (door 4564 A6): the sentence "no door has run the witness" dropped now that one has; the maker's sha re-pointed at the sha that reaches main (argv[8] = "old:new" pairs separated by "|")
for pair in (sys.argv[8].split("|") if len(sys.argv)>8 and sys.argv[8] else []):
    a,b=pair.split(":",1); assert a in new[2], (a, "not in the proposed text"); new[2]=new[2].replace(a,b)
new[2]=re.sub(r"\s*;\s*;", ";", new[2]).replace("  "," ").replace(" ,", ",")
new[3]=_union(old[3], new[3]); new[4]=_union(old[4], new[4]); new[6]=_union(old[6], new[6])
if DOOR not in new[6]: new[6]=(new[6]+"; "+DOOR) if new[6] and new[6] not in ("n/a","—","") else DOOR
rows[i]="| "+" | ".join(new)+" |"
p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print(f"  state move applied: {RID} {OLD} -> {NEW} (the hand's history clause prepended; evidence: {DOOR}); counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
