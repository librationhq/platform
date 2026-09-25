#!/usr/bin/env python3
"""The hand's rows landed by #230, re-stated under the ledger's law (rules 17 and 19 of M-2b) and its header (:84, a row is never deleted): L-S4.machine-done is RED (an unbuilt row is never `unsettled:`); G-J1-b2's capability says in its own words that it supersedes G-J1-b (rule 19's words half); G-J1-b stays SUPERSEDED→G-J1-b2 as landed, admitted onto the RED successor by the pinned, door-read exception the maker adds for rule 19 (door 4535's first recommendation). Run in a landing worktree; regenerates the counts block from the module's own output; prints the module's output whole; exits with the module's status. v3 — v2 deleted G-J1-b2 and door 4535 refused it (B2)."""
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines()
def find(prefix):
    idx=[i for i,l in enumerate(rows) if l.startswith(prefix)]; assert len(idx)==1,(prefix,idx); return idx[0]
def cells(i): return [x.strip() for x in rows[i].strip().strip("|").split("|")]
i=find("| L-S4.machine-done |"); c=cells(i)
c[2]="Machine-`done` stays (ruling 115): a `system_job` may assert `work_done` with itself named as the actor, and the proof records that no human asserted the completion. Not built as promised: the store accepts a machine done today (docket 2026-09-24 line 22) but nothing witnesses that the sealed event names `system_job` or that the proof says no human asserted it — a witness unit is owed"
c[6]="exchange/RULINGS_2026-09-25.md"; c[7]="RED"; rows[i]="| "+" | ".join(c)+" |"
j=find("| G-J1-b2 |"); c=cells(j)
if "supersedes G-J1-b" not in c[2]: c[2]=c[2]+" — supersedes G-J1-b (ruling 116 answered the question that row waited on; its state stays SUPERSEDED→G-J1-b2 by the ledger's own law, :84)"
rows[j]="| "+" | ".join(c)+" |"
p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  the hand's rows re-stated (L-S4.machine-done RED; G-J1-b2 says it supersedes G-J1-b; no row deleted)\n  counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-6:]))
sys.exit(r.returncode)
