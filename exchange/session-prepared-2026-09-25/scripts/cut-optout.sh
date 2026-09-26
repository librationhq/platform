#!/bin/bash
# The opt-out landing (run when door 4612 has confirmed the second commit and no other landing is open): maker 4599's commits, the door's and the maker's reports; G-J1-b2 RED → AMBER by the hand's step (the mechanism, four witnesses, the door's evidence, the ceilings the door named); J-3's stale send.py citation corrected (door 4612 A4).
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad
[ "$(grep -c EDIT_ME_ "$0")" -gt 1 ] && { echo "REFUSED: a placeholder remains in $0"; exit 2; }
export REPORTS="$S/doors/first-email-optout-DOOR-4612.md:evidence/doors/first-email-optout-2026-09-26/DOOR-4612.md $S/makers/first-email-optout-MAKER-4599.md:evidence/makers/first-email-optout-2026-09-26/MAKER-4599.md"
cat > "$S/ledger-optout-run.py" <<'PY'
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines(); done=[]
def row(id_):
    i=[k for k,l in enumerate(rows) if l.startswith(f"| {id_} |")]; assert len(i)==1, (id_, i); return i[0]
def cells(i): return [x.strip() for x in rows[i].strip().strip("|").split("|")]
def put(i,c): rows[i]="| "+" | ".join(c)+" |"
i=row("G-J1-b2"); c=cells(i); assert c[7]=="RED", c[7]
old="Not built: no production route lets a member opt out of email before a first email (ruling 116's own question) and the email body has no opt-out logic (door 4537 A6). Owed: the opt-out link in every first email and the witness that using it withholds email and nothing else — supersedes G-J1-b (ruling 116 answered the question that row waited on)"
assert c[2].count(old)==1, c[2][:300]
c[2]=c[2].replace(old,"Built (maker 4599, door 4612): every email the worker drives carries a per-recipient opt-out link (an HMAC token of the campus's and the email row's ids; no address or person in it; outside the signed bytes as the page link is) on the first email and every later one; its GET confirms and writes nothing (mail scanners fetch links), and its POST records one email suppression for that address in channel_suppressions — the SMS STOP's store and idiom — so routine and elevated email to that address is withheld while urgent and critical still go per the law, and texts and other people are untouched; a forged, used or already-stopped link is refused flat and writes nothing. AMBER because the act (the POST withholds email and nothing else) is witnessed only in isolation and the one E* witness (journey 3) opens the link only (door 4612 A4). Not built: the member's standing surface (ruling 113; SC-standing RED), an email START, List-Unsubscribe with the SES adapter. Ceilings: the link's key is SPINE_SESSION_SECRET — unset or rotated, a genuine link is refused (a dedicated link key with a keyring is the upgrade); two racing POSTs of one link met the flat refusal after the maker's second commit (door 4612 A1); the stop keys on the address's exact bytes (0081's one store, shared with the ESP complaint); a fresh link's holder can tell from the GET whether the address is already stopped (A8). The member-facing words are a hand's draft modelled on the seated SMS STOP reply, put to the founder to seat; fixed opt-out prose riding outside the signed words is his reading of D-086 (2) (A3). Supersedes G-J1-b (ruling 116 answered the question that row waited on)")
c[3]="packages.spine.notify.send::email_stop_token; packages.spine.notify.send::stop_email_by_link; route:GET /stop-email/{token}; route:POST /stop-email/{token}"
c[4]="tests/test_notice_page.py::EmailStopLink::test_a_FIRST_EMAIL_carries_a_WORKING_link_and_so_does_the_NEXT; tests/test_notice_page.py::EmailStopLink::test_the_link_withholds_ROUTINE_EMAIL_to_that_address_and_NOTHING_ELSE; tests/test_notice_page.py::EmailStopLink::test_a_FORGED_or_USED_link_is_REFUSED_flat_and_WRITES_NOTHING; tests/test_journey_3_recipient_guided.py::RecipientGuided::test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them"
c[6]="; ".join([x.strip() for x in c[6].split(";") if x.strip()]+["evidence/doors/first-email-optout-2026-09-26/DOOR-4612.md"]); c[7]="AMBER"; put(i,c); done.append("G-J1-b2 RED → AMBER")
i=row("J-3"); c=cells(i)
if c[2].count("send.py:952-958")==1: c[2]=c[2].replace("send.py:952-958","send.py:957-963 (the comment; the lines moved with maker 4599's unit — door 4612 A4)"); put(i,c); done.append("J-3 citation")
else: done.append("J-3 citation: not found, left")
p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  "+"; ".join(done)+"; counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
PY
export LEDGER_FIX="$S/ledger-optout-run.py"
bash "$S/cut-unit.sh" first-email-optout evidence/doors/first-email-optout-2026-09-26 \
 "landing: ruling 116's clause — every email carries a working opt-out link and using it withholds routine email and nothing else (G-J1-b2 RED → AMBER); maker 4599; door 4612 SAFE; ruling 89's one line" \
 "notify, api: every email carries a working opt-out link; using it withholds email and nothing else (ruling 116; G-J1-b2)" \
 "Ruling 116's clause lands under ruling 89 (green CI; one non-builder review: door 4612, SAFE on 3d0166a0 — EDIT_ME_DOOR_SENTENCES). The unit (packages/spine/notify/send.py +123/−0; api/app.py +93/−2; notify/compose.py +9/−2; tests/test_notice_page.py +282/−1; journeys 3 and 1; the map; then the second commit): an HMAC token of the campus's and the email row's ids, 64 bytes base64url, no address or person in it, appended as a link after the page link on every email the worker drives — first and later; GET /stop-email/{token} confirms and writes nothing (mail scanners fetch links with no human present); POST records one email suppression for that address in channel_suppressions, the SMS STOP's store and idiom, so routine and elevated email is withheld while urgent and critical still go per the law and texts and other people are untouched; a forged, used or already-stopped link is refused flat and writes nothing. Red first on main's bytes: 'FAILED (failures=5)'. Door 4612 drove the token (a byte altered, another email row's token, another tenant's), the acts (the next routine email withheld; an urgent one sent; an SMS and another person's email sent; the second POST and the forged link refused flat with no row), the GET's write of nothing, and the words. Not built, named: the member's standing surface (ruling 113), an email START, List-Unsubscribe with the SES adapter. The row moves RED → AMBER by the hand's step with the door's ceilings in its words; J-3's stale send.py citation corrected. For the founder: the four member-facing texts (a hand's draft modelled on the seated SMS STOP reply) and whether fixed opt-out prose may ride outside the signed words under D-086 (2). Cost in the register." \
 "unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md" \
 3d0166a01cc522292e6b4ba5dcaff1164851c3cc 7c65b4ad134c20d4509b1ede21654669ad7a4fae
