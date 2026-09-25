#!/bin/bash
# The stop-during-backoff landing (run when door 4588 is SAFE on 8c4182e2 and no other landing is open): maker 4583's two commits (the fix; journey 4's heading), the door's and the maker's reports; the G-J4-d row gains one sentence by the hand's step (no state move).
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad
[ "$(grep -c EDIT_ME_ "$0")" -gt 1 ] && { echo "REFUSED: a placeholder remains in $0"; exit 2; }
export REPORTS="$S/doors/worker-stop-DOOR-4588.md:evidence/doors/worker-stop-2026-09-26/DOOR-4588.md $S/makers/worker-stop-MAKER-4583.md:evidence/makers/worker-stop-2026-09-26/MAKER-4583.md"
cat > "$S/ledger-stop-run.py" <<'PY'
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines()
i=[k for k,l in enumerate(rows) if l.startswith("| G-J4-d |")]; assert len(i)==1; i=i[0]; c=[x.strip() for x in rows[i].strip().strip("|").split("|")]; assert c[7]=="AMBER", c[7]
add="A stop during the reconnect backoff is honoured (door 4564 A1; maker 4583, door 4588): the backoff sleeps in one-second slices and checks the stop between them and before reconnecting, witnessed by StandingWorkerReconnects's third test (SIGTERM with the database down; exit 0 within 10 s)"
assert add not in c[2]; c[2]=c[2].rstrip(".")+". "+add
old="AMBER: the witness is a real worker process whose mark is read back by SQL"; assert c[2].count(old)==1, ("the AMBER clause", c[2][:200]); c[2]=c[2].replace(old,"AMBER: the witnesses are real worker processes whose mark, exit code and log are read back (no §2 artifact)")
c[4]="; ".join([x.strip() for x in c[4].split(";") if x.strip()]+["tests/test_worker_seams.py::StandingWorkerReconnects::test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN"])
c[6]="; ".join([x.strip() for x in c[6].split(";") if x.strip()]+["evidence/doors/worker-stop-2026-09-26/DOOR-4588.md"])
rows[i]="| "+" | ".join(c)+" |"; p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  G-J4-d: one sentence, one witness, the door's evidence; no state move; counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
PY
export LEDGER_FIX="$S/ledger-stop-run.py"
bash "$S/cut-unit.sh" worker-stop evidence/doors/worker-stop-2026-09-26 \
 "landing: a stop during the worker's reconnect backoff is honoured (door 4564 A1) and journey 4's not-walked heading says which legs are walked elsewhere (door 4577 A4); maker 4583; door 4588 SAFE on 8c4182e2; G-J4-d gains one sentence and its AMBER clause names both witnesses, no state move; ruling 89's one line" \
 "fix: a stop during the worker's reconnect backoff is honoured; journey 4's heading" \
 "The stop during the reconnect backoff lands under ruling 89 (green CI; one non-builder review: door 4588, SAFE on 8c4182e2 — its A2 scopes the words below to the exit code, its A3 makes the maker's count a floor, its A4 rewords the row's AMBER clause, its A5 is met by this cut from current main). The finding: door 4564 (on G-J4-d) measured that once the world failure reached run_forever's reconnect, a SIGTERM during the 30-second backoff was honoured only when the database answered — 'still alive 45 s later and exited 0 only once the database came back (59.9 s)'. The cure (packages/spine/worker.py, +13/−1): the backoff sleeps in one-second slices, checks _stop_requested() between slices and again before reconnecting, logs one line and exits 0 as a stop between beats does — the exit code is the same; the mark is not stamped, since no beat runs, and stays at the last completed beat (door 4588 A2); --once is unchanged. The witness (test_worker_seams.py, +65, one test in StandingWorkerReconnects): a real worker process, the shard's database stopped, SIGTERM during the backoff, exit 0 within 10 s and the stop line logged; red on #257's worker ('still alive 10.0 s later'), green on the fix; the maker's driver measured 45.0 s alive before and 0.9 s to exit after, and door 4588 re-derived the red on 4002d60b's bytes ('exit None (None: still alive) 10.0 s later') and the green on the tip, re-drove the maker's sabotage (the exit-on-stop block removed: the stopped worker re-enters _connect with no backoff, at least 31 'reconnecting in' lines in the log's last 2,000 characters — a floor, its A3) and two of its own (the slices blind to the flag; the stop exiting non-zero), each red. The second commit rewords journey 4's docstring heading (one line; no assertion) so it no longer says the tree cannot walk legs that other modules walk. The G-J4-d row gains one sentence and the new witness by the hand's step, and its AMBER clause now says the witnesses are real worker processes whose mark, exit code and log are read back (door 4588 A4); AMBER stays (the module is HEDGED until the hedge lifts). The maker's follow-up by reading — a stop during the normal sleep between beats waits up to the interval — is on the owed list. Cost in the register." \
 "unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md" \
 0ae7ebfd 8c4182e24139e40e3548ac8d05f753559c5bdf6f
