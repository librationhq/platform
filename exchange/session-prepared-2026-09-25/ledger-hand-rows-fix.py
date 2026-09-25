#!/usr/bin/env python3
"""The hand's two ledger rows landed by #230 under the earlier rules, re-stated to satisfy rules 17 and 19 of M-2b (an unbuilt row is RED, never `unsettled:`; a superseding row says `supersedes <id>` in its own words). Run in a landing worktree; regenerates the counts block from the module's own output."""
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text().splitlines()
def find(prefix):
    idx=[i for i,l in enumerate(rows) if l.startswith(prefix)]; assert len(idx)==1,(prefix,idx); return idx[0]
i=find("| L-S4.machine-done |"); c=[x.strip() for x in rows[i].strip().strip("|").split("|")]
c[2]="Machine-`done` stays (ruling 115): a `system_job` may assert `work_done` with itself named as the actor, and the proof records that no human asserted the completion. Not built as promised: the store accepts a machine done today (docket 2026-09-24 line 22) but nothing witnesses that the sealed event names `system_job` or that the proof says no human asserted it — a witness unit is owed"
c[6]="exchange/RULINGS_2026-09-25.md"; c[7]="RED"; rows[i]="| "+" | ".join(c)+" |"
j=find("| G-J1-b2 |"); c=[x.strip() for x in rows[j].strip().strip("|").split("|")]
if "supersedes G-J1-b" not in c[2]: c[2]=c[2]+" — supersedes G-J1-b (ruling 116 answered the question that row waited on)"
rows[j]="| "+" | ".join(c)+" |"; p.write_text("\n".join(rows)+"\n")
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env={**os.environ,"PYTHONPATH":str(W)}).stdout
t=p.read_text(); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):])
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env={**os.environ,"PYTHONPATH":str(W)})
print("  the hand's two rows re-stated; counts:", out.strip().replace("\n"," · ")[:160], "| module:", "OK" if r.returncode==0 else "RED"); sys.exit(r.returncode)
