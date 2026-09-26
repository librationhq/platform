import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines(); done=[]
def row(id_):
    i=[k for k,l in enumerate(rows) if l.startswith(f"| {id_} |")]; assert len(i)==1, (id_, i); return i[0]
def cells(i): return [x.strip() for x in rows[i].strip().strip("|").split("|")]
def put(i,c): rows[i]="| "+" | ".join(c)+" |"
# P4's law, one header line after the figures law (the co-founder account's proposal P4, accepted by the hand 2026-09-26)
k=[i for i,l in enumerate(rows) if l.startswith("- **Figures are copied from the measurement record, never summarised.**")]; assert len(k)==1, k
rows.insert(k[0]+1, "- **A capability cell never restates a date, a count or a run that a cited record carries; it names the record.** (Added 2026-09-26, records part 11, on the co-founder account's proposal P4 — accepted by the hand under ruling 33; enforced at consolidation once §3's mode exists. The first cures: AC-6, L-S2, G-J4-d.)"); done.append("the prose law (P4) added to the header")
i=row("AC-6"); c=cells(i); old="There has been no graded run since 2026-08-29 (evals/records/the-47-split-2026-08-28.json, 28 of 59)."; assert c[2].count(old)==1, c[2][:200]
c[2]=c[2].replace(old,"The last graded run is the one evals/records/the-47-split-2026-08-28.json records (its ran_at, cases_run and passed are the record's, not restated here).") ; put(i,c); done.append("AC-6 names the record")
i=row("L-S2"); c=cells(i); old="The last real-provider record is 2026-08-29 (evals/records/the-47-split-2026-08-28.json, 28 of 59)"; assert c[2].count(old)==1, c[2][:300]
c[2]=c[2].replace(old,"The last real-provider run is the one evals/records/the-47-split-2026-08-28.json records (its ran_at, cases_run and passed are the record's, not restated here)"); put(i,c); done.append("L-S2 names the record")
i=row("G-J4-d"); c=cells(i); old="Was RED at journey 4's landing (maker 4547's probe, re-derived by door 4553 on the real worker: beat's organ isolation caught the world failure, so run_forever never reconnected)."; assert c[2].count(old)==1, c[2][:300]
c[2]=c[2].replace(old,"Was RED at journey 4's landing; the probe and its re-derivation on the real worker are door 4553's record (evidence/doors/m4-j4-2026-09-25/DOOR-4553.md)."); put(i,c); done.append("G-J4-d's history clause names the record")
i=row("G-A14-f"); c=cells(i); old="records door 4578's A21 read the attribution against main at a70a262a, before #263"; assert c[2].count(old)==1, c[2][:400]
c[2]=c[2].replace(old,"records door 4578's A21 read the attribution against the tree at #261's tip a70a262a, before #263 (records door 4604 A13, A19)"); put(i,c); done.append("G-A14-f: '#261's tip' (4604 A19)")
p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  part 11 ledger step: "+"; ".join(done)+"; no state move; counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-12:]))
sys.exit(r.returncode)
