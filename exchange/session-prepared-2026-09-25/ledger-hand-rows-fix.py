#!/usr/bin/env python3
"""The hand's rows landed by #230, re-stated under the ledger's law (rules 17 and 19 of M-2b): an unbuilt row is RED, never `unsettled:`; a row is never superseded onto a RED row (two gaps must not launder each other, door 4536's L3). G-J1-b takes back the owed work its interim successor G-J1-b2 carried (a row the hand added in #230, not one of the map's 67 gaps; folded back, docket 2026-09-25) and is RED; G-J1-b2 is removed. Run in a landing worktree; regenerates the counts block from the module's own output; exits with the module's status."""
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text().splitlines()
def find(prefix):
    idx=[i for i,l in enumerate(rows) if l.startswith(prefix)]; assert len(idx)==1,(prefix,idx); return idx[0]
def cells(i): return [x.strip() for x in rows[i].strip().strip("|").split("|")]
i=find("| L-S4.machine-done |"); c=cells(i)
c[2]="Machine-`done` stays (ruling 115): a `system_job` may assert `work_done` with itself named as the actor, and the proof records that no human asserted the completion. Not built as promised: the store accepts a machine done today (docket 2026-09-24 line 22) but nothing witnesses that the sealed event names `system_job` or that the proof says no human asserted it — a witness unit is owed"
c[6]="exchange/RULINGS_2026-09-25.md"; c[7]="RED"; rows[i]="| "+" | ".join(c)+" |"
j=find("| G-J1-b |"); c=cells(j)
c[2]="Email opt-out is per channel, as today (ruling 116 answered the question this row waited on: \"email opt-out arrives with the first email's own link\"; ruling 102's cross-channel STOP question closes with it). Not built: no production route lets a member opt out of email before a first email and the email body has no opt-out logic (door 4537 A6). Owed: the opt-out link in every first email and the witness that using it withholds email and nothing else. (The hand's interim row G-J1-b2 of #230 carried this and is folded back here — docket 2026-09-25)"
c[6]="exchange/RULINGS_2026-09-25.md"; c[7]="RED"; rows[j]="| "+" | ".join(c)+" |"
k=find("| G-J1-b2 |"); del rows[k]
p.write_text("\n".join(rows)+"\n")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):])
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  the hand's rows re-stated (L-S4.machine-done RED; G-J1-b RED, G-J1-b2 folded back); counts:", out.strip().replace("\n"," · ")[:200], "| module:", "OK" if r.returncode==0 else "RED"); 
if r.returncode: print(r.stderr[-1500:])
sys.exit(r.returncode)
