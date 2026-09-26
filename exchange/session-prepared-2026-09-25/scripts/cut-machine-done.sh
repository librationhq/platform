#!/bin/bash
# The machine-done witness landing (run when door 4610 has confirmed the second commit and no other landing is open): maker 4598's commits, the door's and the maker's reports; L-S4.machine-done RED → AMBER by the hand's step with the two witnesses, the mechanism and the door's evidence.
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad
[ "$(grep -c EDIT_ME_ "$0")" -gt 1 ] && { echo "REFUSED: a placeholder remains in $0"; exit 2; }
export REPORTS="$S/doors/machine-done-witness-DOOR-4610.md:evidence/doors/machine-done-2026-09-26/DOOR-4610.md $S/makers/machine-done-witness-MAKER-4598.md:evidence/makers/machine-done-2026-09-26/MAKER-4598.md"
cat > "$S/ledger-machine-done-run.py" <<'PY'
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines()
i=[k for k,l in enumerate(rows) if l.startswith("| L-S4.machine-done |")]; assert len(i)==1; i=i[0]; c=[x.strip() for x in rows[i].strip().strip("|").split("|")]; assert c[7]=="RED", c[7]
old="Not built as promised: the store accepts a machine done today (docket 2026-09-24 line 22) but nothing witnesses that the sealed event names `system_job` or that the proof says no human asserted it — a witness unit is owed"
assert c[2].count(old)==1, c[2][:200]
new=("Built and witnessed (maker 4598, door 4610): the store's close with no `actor_ref` seals `workorder.closed` under `system_job` / `workorder.close` — clause one, which held on main, is now read from the sealed row; that seal's payload carries `human_asserted: false` inside the canonical bytes, so the export a stranger verifies with the published CLI records it — clause two; verifier/EXPORT_FORMAT.md's dated section says how a stranger reads the key and its two absences. The console's close still seals the session's human and carries no such key. No production caller asserts a machine done (the console always passes its human), so the witness drives the store. AMBER because the capability's two clauses rest on a store-entry witness outside E* and the carve-out list (the console close test is named E* by G2a and G4b and guards only the human branch), and that witness's published-CLI run rests on this machine's OpenSSL (door 4610 A1, A2). Ceilings: THEIR close relayed by `record_poll` states nothing about a human — whether ruling 115 reaches a relayed foreign close is the hand's conservative reading (it does not), a fork for the founder; the witness exports through `export_card` + `write_export`, not the console's export route")
c[2]=c[2].replace(old,new)
c[3]="packages.spine.workorder.store::close_work_order"
c[4]="tests/test_workorder.py::WorkOrderTest::test_a_MACHINE_DONE_seals_system_job_and_the_VERIFIED_PROOF_says_NO_HUMAN_asserted_it; tests/test_console_dispatch.py::Dispatch::test_the_CLOSE_route_seals_the_SESSIONS_human_and_refuses_like_its_siblings"
c[6]="; ".join([x.strip() for x in c[6].split(";") if x.strip()]+["evidence/doors/machine-done-2026-09-26/DOOR-4610.md"])
c[7]="AMBER"
rows[i]="| "+" | ".join(c)+" |"; p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  L-S4.machine-done: RED → AMBER; the mechanism, two witnesses and the door's evidence; counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
PY
export LEDGER_FIX="$S/ledger-machine-done-run.py"
bash "$S/cut-unit.sh" machine-done evidence/doors/machine-done-2026-09-26 \
 "landing: ruling 115 witnessed — a machine's done names system_job and its proof says no human asserted it (row L-S4.machine-done RED → AMBER); maker 4598; door 4610 SAFE; ruling 89's one line" \
 "feat: ruling 115 witnessed — a machine's done names system_job, and its proof says no human asserted it" \
 "Ruling 115's two clauses land witnessed under ruling 89 (green CI; one non-builder review: door 4610, SAFE on 360d67a9 — its A3 is met by the maker's second commit 35c02b9f, confirmed by the door (the spec's dated section, the three readings driven, the struck and narrowed positional sentences true, the CLI GREEN); its A1 and A2 correct the maker's 'why AMBER' grounds and are carried in the row's words; its A4 and A5 are report precision). Before (the maker's red run on main): the bundle's close read ('system_job', 'workorder.close', 'done', 'absent') and nothing in the proof stated that no human asserted the completion. The unit (packages/spine/workorder/store.py +17/−5 then +6/−1; tests/test_workorder.py +123/−0 then +79/−23; tests/test_console_dispatch.py +7/−1; verifier/EXPORT_FORMAT.md +52/−5 in the second commit): the machine's close seals system_job as the actor with human_asserted: false inside the payload — inside the canonical bytes, so the export a stranger verifies with the published CLI carries it under the proof (chain, leaf and timestamp); a human's close carries no such key and names the human (the console's seal unchanged, witnessed); verifier/EXPORT_FORMAT.md's dated section tells a stranger how to read the key and its two absences. The witness closes a work order as the machine, exports, verifies GREEN with the published CLI and reads the bundle back; red first on main's bytes at F2. The harness's automated security review flagged a line that was the maker's own plant on disk during one run, never in the committed bytes (the maker read the bytes after the relay; the sha256 equal to its pre-plant copy). The row moves RED → AMBER by the hand's step (the door: AMBER is right — the capability's two clauses rest on a store-entry witness outside E* and the carve-out list). For the founder: whether ruling 115 reaches a foreign party's close relayed by record_poll — the hand's conservative reading is that it does not. Cost in the register." \
 "unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md" \
 360d67a96104163124a9c7a9bf75a66905439187 35c02b9f010b4a0ff8aec4c73e193034857ce976
