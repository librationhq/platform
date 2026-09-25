#!/usr/bin/env python3
"""A journey rehearsal's ledger rows, applied by the hand at the landing: the 8-cell rows the maker proposed verbatim in its report (the last proposal of each id wins), any door-report placeholder filled with the landed door path, the journey's own row gaining that path as evidence; no state move accepted. Usage: ledger-jN.py <worktree> <maker report> <journey row id> <landed door path>. Regenerates the counts; exits with the module's status."""
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); REPORT=pathlib.Path(sys.argv[2]); JID=sys.argv[3]; DOOR=sys.argv[4]; MBASE=sys.argv[5] if len(sys.argv)>5 else None
mbase_rows={}
if MBASE:
    mtext=subprocess.run(["git","-C",str(W),"show",f"{MBASE}:exchange/CAPABILITY_LEDGER.md"],capture_output=True,text=True,check=True).stdout
    for l in mtext.splitlines():
        if l.startswith("| "):
            c=[x.strip() for x in l.strip().strip("|").split("|")]
            if len(c)==8: mbase_rows[c[0]]=c
p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines()
def _union(base, prop):
    # the base row's citations are never dropped by a proposal written against an older base; the proposal's are added after them, in order, without repeats
    items=[x.strip() for x in base.split(";") if x.strip() and x.strip()!="n/a"]
    for x in [y.strip() for y in prop.split(";") if y.strip() and y.strip()!="n/a"]:
        if x not in items: items.append(x)
    return "; ".join(items) if items else (prop.strip() or base.strip())
HEDGE="Every witness drives the published verifier's OpenSSL path, which doors 4506 and 4510 could not verify on CI's OpenSSL 3.0.x"
def _sentences(t):
    import re as _re
    return [x.strip() for x in _re.split(r"(?<=[.!?])\s+(?=[A-Z\"'`(])", t.strip()) if x.strip()]
def _text_union(base, prop, mbase=None):
    # three-way: the sentences the maker ADDED relative to the base it wrote against are appended to today's base cell; nothing of today's cell is removed; a sentence already present is not repeated
    out=base.strip().rstrip(".")
    have=set(_sentences(base)); had=set(_sentences(mbase)) if mbase is not None else set()
    for sent in _sentences(prop):
        if sent in have or sent in had or sent in out: continue
        out=out+". "+sent.rstrip(".") if out else sent.rstrip("."); have.add(sent)
    return out
NARROW={"J-3": [("each recipient's own link, byte-equal to what the seat was shown", "the reached recipient's own link, byte-equal to what the seat was shown (one of the four residents is reached: a refused, a lost and a stopped send leave no body on the wire)")],
 # J-4: the hand's corrections after the CI records door's refusal of #246 (B2, B3, B5) and door 4553's A6 — each names the door that drove it
 "J-4": [("The process names every unconfigured seam at boot, and model outage and restarts are handled.", "The process names the unconfigured seams its boot line lists, and a model outage is handled; a database restart under a standing worker is not (door 4553 drove it: a killed connection and a restarted server, past BACKOFF_SECONDS = 30)."),
         ("names every unconfigured seam at boot and refuses a broken authority", "names three unconfigured seams at boot (anchoring, the wires, understanding; the page lane's on-call contact is not named — door 4553 A6) and refuses a broken authority"),
         ("(maker 4547's probe: beat isolates the world failure, so run_forever never reconnects; not yet re-derived by a door)", "(maker 4547's probe, re-derived by door 4553 on the real worker for a killed connection and a restarted server: beat isolates the world failure, so run_forever never reconnects)")],
 # G-J3-e: the maker's own hedge restored (the CI door's B4; door 4553 A7)
 "G-J3-e": [("the any-hour page arm pages again — measured by maker 4547 on the J-4 rehearsal's campus", "the any-hour page arm would page again — read from paging.py by maker 4547 and door 4553, not driven (0 pages and 0 on-call contacts on the J-4 rehearsal's campus)")]}
proposed={}
for l in REPORT.read_text(encoding="utf-8").splitlines():
    if l.startswith("| J-") or l.startswith("| R-") or l.startswith("| G-"):
        c=[x.strip() for x in l.strip().strip("|").split("|")]
        if len(c)==8 and c[7] in ("GREEN","AMBER","RED","WAITS-FOUNDER") or (len(c)==8 and c[7].startswith(("SCOPE-","SUPERSEDED"))):
            proposed[c[0]]=c
assert JID in proposed, (JID, sorted(proposed))
def find(prefix):
    idx=[i for i,l in enumerate(rows) if l.startswith(prefix)]; assert len(idx)==1,(prefix,idx); return idx[0]
ids=W/"exchange/CAPABILITY_LEDGER_IDS.txt"; added=[]; hedged=[]; corrected=[]
for rid,new in proposed.items():
    hits=[i for i,l in enumerate(rows) if l.startswith(f"| {rid} |")]
    if not hits:
        # a NEW row the maker proposes (a gap the rehearsal measured): appended after the table's last row, its id appended to the sidecar (rule 22: after the pinned prefix), RED only — never a built claim
        assert new[7]=="RED", (rid, "a new row must be RED", new[7])
        last=max(i for i,l in enumerate(rows) if l.startswith("| ") and not l.startswith("| id ") and not l.startswith("|--"))
        newc=[re.sub(r"<[^>]*door[^>]*>", DOOR, x) for x in new]
        for a,b in NARROW.get(rid, []): newc[2]=newc[2].replace(a,b)
        rows.insert(last+1, "| "+" | ".join(newc)+" |"); ids.write_text(ids.read_text(encoding="utf-8").rstrip("\n")+"\n"+rid+"\n", encoding="utf-8"); added.append(rid); continue
    i=hits[0]; old=[x.strip() for x in rows[i].strip().strip("|").split("|")]
    assert new[7]==old[7], (rid, "state move proposed", old[7], new[7])
    new=[re.sub(r"<[^>]*door[^>]*>", DOOR, x) for x in new]
    new[2]=_text_union(old[2], new[2], mbase_rows.get(rid,[None]*8)[2] if rid in mbase_rows else None)
    for a,b in NARROW.get(rid, []):
        if a in new[2]: new[2]=new[2].replace(a,b); corrected.append(rid)
    if rid==JID and new[7]=="AMBER" and "OpenSSL" not in new[2]: new[2]=new[2].rstrip(".")+". "+HEDGE; hedged.append(rid)
    new[4]=_union(old[4], new[4]); new[6]=_union(old[6], new[6])
    new=[re.sub(r"\bW2\b", "tests/test_journey_2_operator_accepts.py::OperatorAccepts::test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT", x) if JID=="J-2" else x for x in new]
    if rid==JID and DOOR not in new[6]: new[6]=(new[6]+"; "+DOOR) if new[6] and new[6]!="n/a" else DOOR
    rows[i]="| "+" | ".join(new)+" |"
p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  rows applied ("+", ".join(sorted(proposed))+(" ; NEW rows: "+", ".join(added) if added else "")+(" ; the hand added the OpenSSL hedge sentence to: "+", ".join(hedged) if hedged else "")+(" ; the hand's named corrections applied to: "+", ".join(sorted(set(corrected))) if corrected else "")+"); counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
