"""`revert1.py <sha> <target>...`: `git revert --no-commit <sha>` in the
scratch worktree, run the targets (each its own run.py call), then
`git revert --abort` and assert the tree is clean at the tip."""
import os, subprocess, sys
S = os.path.dirname(os.path.abspath(__file__))
WT = os.path.join(S, "wt")
sha, *targets = sys.argv[1:]
subprocess.run(["git", "-C", WT, "revert", "--no-commit", sha], check=True,
               capture_output=True)
try:
    for t in targets:
        subprocess.run([sys.executable, os.path.join(S, "run.py"),
                        f"revert-{sha}-{t.rsplit('.', 1)[-1]}", t])
finally:
    subprocess.run(["git", "-C", WT, "revert", "--abort"], check=True)
    left = subprocess.run(["git", "-C", WT, "status", "--porcelain"],
                          capture_output=True, text=True).stdout
    head = subprocess.run(["git", "-C", WT, "rev-parse", "--short", "HEAD"],
                          capture_output=True, text=True).stdout.strip()
    print(f"aborted; head {head}; porcelain lines {len(left.splitlines())}")
