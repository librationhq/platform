"""Runner for door 4722: runs `python3 -B -m unittest -v <targets>` with
cwd = the scratch worktree (no shell cd), SPINE_TEST_WORKER=4722, and
writes the log to runs/<name>.log. Prints the tail summary and exit code."""
import os, subprocess, sys, time
S = os.path.dirname(os.path.abspath(__file__))
WT = os.path.join(S, "wt")
name, *targets = sys.argv[1:]
top = subprocess.run(["git", "-C", WT, "rev-parse", "--show-toplevel", "HEAD"],
                     capture_output=True, text=True).stdout.split()
assert os.path.realpath(top[0]) == os.path.realpath(WT), top
env = dict(os.environ, SPINE_TEST_WORKER="4722")
t0 = time.monotonic()
p = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v", *targets],
                   cwd=WT, env=env, capture_output=True, text=True)
wall = time.monotonic() - t0
log = os.path.join(S, "runs", name + ".log")
with open(log, "w") as f:
    f.write(f"# head {top[1]}\n# targets {targets}\n")
    f.write(p.stdout + p.stderr)
    f.write(f"\n# exit {p.returncode} wall {wall:.1f}\n")
lines = (p.stdout + p.stderr).splitlines()
fails = [l for l in lines if l.startswith(("FAIL:", "ERROR:"))]
summary = [l for l in lines if l.startswith(("Ran ", "OK", "FAILED"))]
print(f"head={top[1][:8]} exit={p.returncode} wall={wall:.1f}s", *summary, sep="\n")
for l in fails:
    print(l)
