#!/bin/bash
# The stop-between-beats landing (run when door 4603 is SAFE on d6008485 and no other landing is open): maker 4592's one commit, the door's and the maker's reports; the G-J4-d row gains one sentence, one witness and the door's evidence by the hand's step (no state move); door 4588's A2 correction as a dated clause in the same row.
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad
[ "$(grep -c EDIT_ME_ "$0")" -gt 1 ] && { echo "REFUSED: a placeholder remains in $0"; exit 2; }
export REPORTS="$S/doors/worker-beat-stop-DOOR-4603.md:evidence/doors/worker-beat-stop-2026-09-26/DOOR-4603.md $S/makers/worker-beat-stop-MAKER-4592.md:evidence/makers/worker-beat-stop-2026-09-26/MAKER-4592.md"
cat > "$S/ledger-beat-stop-run.py" <<'PY'
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines()
i=[k for k,l in enumerate(rows) if l.startswith("| G-J4-d |")]; assert len(i)==1; i=i[0]; c=[x.strip() for x in rows[i].strip().strip("|").split("|")]; assert c[7]=="AMBER", c[7]
add="A stop between beats is honoured too (door 4588 A1; maker 4592, door 4603): both of run_forever's sleeps go through one helper that sleeps in one-second slices and returns within one slice (up to a second) of a stop being asked for, so a SIGTERM in the sleep between beats exits 0 without another beat and the mark stays at the last completed beat, witnessed by StandingWorkerReconnects's fourth test (--interval 20; exit 0 within 5 s; the mark re-read by SQL unchanged; no further beat line); the backoff witness under the slices-blind mutation was measured red by door 4603 (its A7), lifting the maker's could-not-verify. Dated correction, 2026-09-26: the identity that door 4588's A2 scoped to the exit code ('\"Identical to a stop between beats\" holds for the exit code, not for the mark') holds for the mark too after d6008485 — neither path runs a beat after the stop; only the exit line and run_forever's discarded return differ by path"
assert add not in c[2]; c[2]=c[2].rstrip(".")+". "+add
dbl="(no §2 artifact) (no §2 artifact)"
if dbl in c[2]: c[2]=c[2].replace(dbl,"(no §2 artifact)"); fixed="; main's doubled '(no §2 artifact)' (the hand's #264 step) reduced to one"
else: fixed=""
c[4]="; ".join([x.strip() for x in c[4].split(";") if x.strip()]+["tests/test_worker_seams.py::StandingWorkerReconnects::test_a_STOP_BETWEEN_BEATS_EXITS_0_and_the_MARK_STAYS"])
c[6]="; ".join([x.strip() for x in c[6].split(";") if x.strip()]+["evidence/doors/worker-beat-stop-2026-09-26/DOOR-4603.md"])
rows[i]="| "+" | ".join(c)+" |"; p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  G-J4-d: one sentence with the dated A2 correction, one witness, the door's evidence; no state move"+fixed+"; counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
PY
export LEDGER_FIX="$S/ledger-beat-stop-run.py"
bash "$S/cut-unit.sh" worker-beat-stop evidence/doors/worker-beat-stop-2026-09-26 \
 "landing: a stop during the worker's sleep between beats is honoured (door 4588 A1); maker 4592; door 4603 SAFE on d6008485; G-J4-d gains one sentence, one witness and a dated A2 correction, no state move; ruling 89's one line" \
 "fix: a stop between the worker's beats is honoured (door 4588 A1)" \
 "The stop between beats lands under ruling 89 (green CI; one non-builder review: door 4603, SAFE on d6008485 — its A2 and A3 reword the row's sentence and its dated correction as written here; its A4 (a negative --interval is refused at the command line) and A5 (the witness asserts the bound's premise) are met by the maker's second commit 49b1f91d, confirmed by the door; its A7 measures the backoff witness red under the slices-blind mutation; its A8 is met by this cut from current main). The finding: door 4588 read (§6, A1) that a SIGTERM during run_forever's unsliced time.sleep(interval) between beats resumed the sleep for its remainder (PEP 475) and then ran one more beat in which every organ skipped but the mark was stamped — a stop waiting up to the interval (BEAT_SECONDS = 30) and moving the mark once more. The cure (packages/spine/worker.py, +20/−7, then +2 for the argparse guard): one helper sleeps in one-second slices and returns as soon as a stop is requested, used at both of run_forever's sleeps (the sleep between beats and the reconnect backoff of #264), so a stop in either sleep exits 0 with no further beat and the mark at the last completed beat. The witness (packages/spine/tests/test_worker_seams.py, +66/−1, then +29/−3; StandingWorkerReconnects): a real worker process at --interval 20, its first mark read by SQL, SIGTERM during the sleep, exit 0 within 5 s (the maker's driver measured 0.84 s), the mark re-read unchanged, the log's stop line and no second beat line. Red first on the base's bytes: 'exit None (None: still alive) 5.0 s later'; three mutants (a bare sleep at call site 1, slices blind to the stop, no sleep) each red; test_worker_seams and journey 4 in one process 'Ran 18 tests in 127.122s / OK'. Door 4588's A2 is corrected by a dated clause in G-J4-d: 'identical to a stop between beats' now holds for both the exit code and the mark. G-J4-d stays AMBER (the witnesses are real processes, no §2 artifact; a half-open socket is not detected). Cost in the register." \
 "unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md" \
 d6008485f20b453a7c95aea0e739aa7265db455e 49b1f91d2f49c174d2e0cbf0fda825f992bfe099
