"""Door 4690 scratch runner: run one unittest target from the scratch worktree
root as worker 4690, save the whole log, print rc, wall time and summary lines."""
import os, pathlib, subprocess, sys, time
D = pathlib.Path(__file__).resolve().parent
WT = D / 'wt'
target, log = sys.argv[1], D / sys.argv[2]
t0 = time.monotonic()
r = subprocess.run([sys.executable, '-B', '-m', 'unittest', '-v', target], cwd=WT, capture_output=True,
                   text=True, env={**os.environ, 'SPINE_TEST_WORKER': '4690'})
out = r.stdout + r.stderr
log.write_text(out)
tail = [l for l in out.splitlines() if l.startswith(('Ran ', 'OK', 'FAILED'))]
bad = [l for l in out.splitlines() if l.startswith(('FAIL:', 'ERROR:'))]
print(f'{sys.argv[2]}: rc={r.returncode} wall={time.monotonic() - t0:.0f}s | ' + ' | '.join(tail)
      + (' || ' + ' || '.join(bad) if bad else ''), flush=True)
