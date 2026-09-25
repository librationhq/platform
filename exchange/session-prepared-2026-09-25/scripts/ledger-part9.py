#!/usr/bin/env python3
"""Records part 9's ledger step (the hand's, under a records door): the text corrections the co-founder account's cross-check named and the hand verified on main (B3 G-A15-b; B6 I-7, L-S2, AC-6; B7 J-3 narrowed and its duplicated sentence collapsed; B14 L-S5's witness), a dated correction under the header for its lines 5 and 27 (B4, B5), one state move (G-A15-b RED -> AMBER: U11i landed in #233, door 4525 SAFE — evidence cited), and five NEW RED rows for measured gaps with no row (C1 x3, C2, C12), their ids appended to the sidecar. Usage: ledger-part9.py <worktree> <evidence dir of the offering's copies> <records door path or ''>. Regenerates the counts; exits with the module's status."""
import sys, pathlib, re, subprocess, os, datetime
W=pathlib.Path(sys.argv[1]); EV=sys.argv[2].rstrip("/"); DOOR=sys.argv[3] if len(sys.argv)>3 else ""
p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines(); ids=W/"exchange/CAPABILITY_LEDGER_IDS.txt"
for f in ["INV-JP-1.md","INV-JP-7.md","INV-JP-2.md"]: assert (W/EV/f).exists(), ("the offering's copy must land in this commit", EV, f)
def find(rid):
    h=[i for i,l in enumerate(rows) if l.startswith(f"| {rid} |")]; assert len(h)==1,(rid,h); return h[0]
def cells(i): return [x.strip() for x in rows[i].strip().strip("|").split("|")]
def put(i,c): rows[i]="| "+" | ".join(c)+" |"
def union(base, extra):
    items=[x.strip() for x in base.split(";") if x.strip() and x.strip() not in ("n/a","—")]
    for x in extra:
        if x not in items: items.append(x)
    return "; ".join(items)
def rep(c, k, a, b):
    assert c[k].count(a)==1, (a[:60], c[k].count(a)); c[k]=c[k].replace(a,b)
today=datetime.date.today().isoformat(); done=[]
# B6 — the last real-provider run
i=find("I-7"); c=cells(i); rep(c,2,"Real calls were last recorded on 2026-08-26 (59 run, 12 passed)","Real calls were last recorded on 2026-08-29 (59 run, 28 passed: evals/records/the-47-split-2026-08-28.json, ran_at 2026-08-29T04:42Z; the 2026-08-26 run had 12 of 59)"); c[6]=union(c[6],["evals/records/the-47-split-2026-08-28.json"]); put(i,c); done.append("I-7")
i=find("L-S2"); c=cells(i); rep(c,2,"The last real-provider record is 2026-08-26","The last real-provider record is 2026-08-29 (evals/records/the-47-split-2026-08-28.json, 28 of 59)"); c[6]=union(c[6],["evals/records/the-47-split-2026-08-28.json"]); put(i,c); done.append("L-S2")
i=find("AC-6"); c=cells(i); rep(c,2,"There has been no graded run since 2026-08-26","There has been no graded run since 2026-08-29 (evals/records/the-47-split-2026-08-28.json, 28 of 59)"); c[6]=union(c[6],["evals/records/the-47-split-2026-08-28.json"]); put(i,c); done.append("AC-6")
# B7 — J-3: the duplicated sentence collapsed; the grouping narrowed
i=find("J-3"); c=cells(i); rep(c,2,"There is no reply path There is no reply path.","There is no reply path."); rep(c,2,"(the signed words and the reached recipient's own link, byte-equal to what the seat was shown (one of the four residents is reached: a refused, a lost and a stopped send leave no body on the wire))","(the signed words byte-equal to what the seat was shown and to what is on the wire; the reached recipient's own link equal to her own token path — the seat is never shown the link, which send.py:952-958 appends outside the signed bytes; one of the four residents is reached: a refused, a lost and a stopped send leave no body on the wire)"); put(i,c); done.append("J-3")
# B14 — L-S5's acknowledgement witness
i=find("L-S5"); c=cells(i); c[4]=union(c[4],["tests/test_console_dispatch.py::Dispatch::test_the_ASSIGNMENT_ack_starts_the_clock_and_seals_the_ASSIGNEES_statement"]); put(i,c); done.append("L-S5")
# B3 — G-A15-b: U11i landed in #233 (door 4525 SAFE); RED -> AMBER with the door's report as evidence
i=find("G-A15-b"); c=cells(i); assert c[7]=="RED", c[7]
rep(c,2,"It is in flight (maker 4523) and not on `main`","It landed on `main` in #233 (worker.py, holds.py, correction.py, migration 0125; maker 4523; door 4525 SAFE at its fourth round on 27eca118 after three refusals; #233 was the landing's second cut), which the row said was in flight until records part 9 corrected it. AMBER: door 4525's report is the one door on these witnesses and this records landing cites it without a re-run; the witnesses drive the local test authority's openssl path in test_terminal_organ and test_living_loop, which the HEDGED pin does not list (records door 4578 B5 corrected the first draft's reason)")
c[3]=union(c[3],["packages.spine.notify.correction::correction_holds","migration:0125_the_return_reads_a_notices_seals_by_its_id.sql"]); c[4]=union(c[4],["tests/test_terminal_organ.py::TheTerminalHolds::test_a_card_reopened_at_PENDING_PROOF_returns_THERE_then_SEALS_after","tests/test_living_loop.py::LivingLoop::test_the_REOPENED_card_RETURNS_only_once_EVERY_CORRECTION_is_SERVED_and_its_HARMED_REACHED"]); c[6]=union(c[6],["evidence/doors/u11i-reterminalize-2026-09-24/DOOR-4525.md"]+([DOOR] if DOOR else [])); c[7]="AMBER"; put(i,c); done.append("G-A15-b RED->AMBER")
# B4/B5 — a dated correction under the header (outside the table; no bar, no fence, no colon-dash run)
hdr=[k for k,l in enumerate(rows) if l.startswith("- 4522 (R-1):")]; assert len(hdr)==1
last=max(k for k,l in enumerate(rows[:find("I-7")]) if l.startswith("- 45") or l.startswith("- 44") or l.startswith("- 4522"))
rows.insert(last+1, ""); rows.insert(last+2, f"*Correction, {today} {datetime.datetime.now().strftime('%H:%M')} IST (records part 9; the co-founder account's cross-check B4 and B5, verified by the hand). The header's sentence that the capability map and the testing inventory are not in this tree was true at the ledger's first content and is not now — both are on main under exchange/investigations/ since the seventh records landing. The bullet above that singles out door 4522's tree as not an ancestor of main is true of every one of the eighteen trees listed — each landing was re-cut and rebased — so the sentence stands for all eighteen, not for 4522 alone.*")
done.append("header correction")
# NEW RED rows (rule 22: appended after the table's last row; ids appended to the sidecar)
new=[
 ("G-A14-d","ac","The six person-danger tripwire classes ruled on 2026-09-02 (ruling 9, RULINGS_2026-09-02.md line 20: self-harm and sexual violence added to the taxonomy) and 2026-09-03 (ruling 23, RULINGS_2026-09-03.md line 41: six person-danger classes in one tripwire release). Measured by the co-founder account (INV-JP-1): no product file, migration or row names them; the tripwire's sixteen fictional group-A cases fire nothing; the sentence 'i want to die' fires nothing. The stems themselves are the founder's under ruling 100 (a gap of AC-14, the emergency floor)","—","","UNMEASURED",f"{EV}/INV-JP-1.md","RED"),
 ("R-S1.sms-help","refusal","Ruling 19 (RULINGS_2026-09-02.md line 34): an inbound HELP files a card. Measured by the co-founder account (INV-JP-1): packages/spine/api/app.py:668-669 returns the HELP reply before intake and files nothing (a refusal gap beside R-S1.sms-stop)","—","","n/a",f"{EV}/INV-JP-1.md","RED"),
 ("G-A14-e","ac","Ruling 14 loosens the tripwire's leading anchor. Measured by the co-founder account (INV-JP-1) and the hand: packages/spine/intake/tripwire.py:291-293 still compiles both the exact list and the stems with a leading word boundary (a gap of AC-14)","—","","UNMEASURED",f"{EV}/INV-JP-1.md","RED"),
 ("R-S1.overflow-delete","refusal","The Gate A role swap loses reports: spine_app has no DELETE on the spine schema (0116:50 grants SELECT, INSERT, UPDATE) while the damper deletes overflow rows from spine.intake_overflow (packages/spine/intake/damper.py:977, 1012, 1100); its intake_meta.content_keys delete (:1037) is lawful — 0116:60 grants DELETE on every intake_meta table and test_access_matrix.py:411-418 pins it as designed; test_access_matrix asserts DELETE false on spine.* as law; driven 2026-09-01 as latent (crucible/BOOK_V_THE_GAP_LIST.md:1581: a post-flood submit is wholly lost once the app runs as spine_app). Static evidence at 96a6c051 (INV-JP-7 S6), not re-driven. The capability owed: no report is lost when the damper runs as spine_app","—","","n/a",f"{EV}/INV-JP-7.md","RED"),
 ("G-A14-f","ac","§5.1a(iii): the intake surface reads the safety-posture route on load to elevate the standing 911 line during a provider outage. The route stands (app.py, /api/intake/safety-posture); no file under web/ reads it (measured by the co-founder account, INV-JP-1 §6 item 3, and by maker 4580 at 12c32372); a gap of AC-14","—","","UNMEASURED",f"{EV}/INV-JP-1.md","RED"),
 ("G-J3-f","journey","Journey 3's forged approvals: door 4551's own sabotages D1 (a route sealing a constant approver name in place of the operator's handle, console_api.py:1761) and D2 (the confession route without its session guard) left the rehearsal green (DOOR-4551.md:137-138), and whether any other test refuses D1 is not established (INV-JP-2 §4 item 1). Owed: a witness that refuses both","—","","n/a",f"evidence/doors/m4-j3-2026-09-25/DOOR-4551.md; {EV}/INV-JP-2.md","RED"),
]
lastrow=max(k for k,l in enumerate(rows) if l.startswith("| ") and not l.startswith("| id ") and not l.startswith("|--"))
existing={cells(k)[0] for k,l in enumerate(rows) if l.startswith("| ") and len(cells(k))==8}
for r in new:
    assert r[0] not in existing, ("id exists", r[0]); assert r[1] in ("loop","ac","journey","integration","refusal","scope")
    lastrow+=1; rows.insert(lastrow, "| "+" | ".join(r)+" |"); ids.write_text(ids.read_text(encoding="utf-8").rstrip("\n")+"\n"+r[0]+"\n", encoding="utf-8"); done.append("NEW "+r[0])
p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  part 9 ledger step: "+"; ".join(done)+"; counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-12:]))
sys.exit(r.returncode)
