import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines()
i=[k for k,l in enumerate(rows) if l.startswith("| G-A14-f |")]; assert len(i)==1, i; i=i[0]
old1="§5.1a(iii): the intake surface reads"; assert rows[i].count(old1)==1, rows[i][:120]
rows[i]=rows[i].replace(old1,"§5.1a(iv) — the route docstring's own label reads (iii); in ARCHITECTURE.md §5.1a, (iii) is the `stop_reason: refusal` floor and the open-breaker elevation of the 911 line is (iv) (records door 4578, A21): the intake surface reads")
old2="(measured by the co-founder account, INV-JP-1 §6 item 3, and by maker 4580 at 12c32372)"; assert rows[i].count(old2)==1, rows[i][:400]
rows[i]=rows[i].replace(old2,"(measured by the co-founder account, INV-JP-1 §6 item 3, and by maker 4580 at 12c32372 — evidence/makers/stale-docstrings-2026-09-26/MAKER-4580.md:68, landed with #263; records door 4578's A21 read the attribution against main at a70a262a, before #263 — records door 4604 B1)")
p.write_text("\n".join(rows)+"\n", encoding="utf-8"); done=["G-A14-f: the label §5.1a(iii) → (iv) with the reason, and the attribution given its landed path (records door 4578 A21, records door 4604 B1); no state move"]
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  part 10 ledger step: "+"; ".join(done)+"; counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-12:]))
sys.exit(r.returncode)
