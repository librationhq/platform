# door 4716: simulate each register entry's revert order on a THROWAWAY index file (never the worktree's index). Read-only for the tree.
import subprocess, sys, os
W, IDX = sys.argv[1], sys.argv[2]
BASE, PH = "6192c2f387c141a850ca3008d9726615b879fdcc", "e94eab45ff480e524376188650a68f1fc332e17a"
env = dict(os.environ, GIT_INDEX_FILE=IDX)
def g(*a, inp=None): return subprocess.run(["git", "-C", W, *a], capture_output=True, input=inp, env=env)
C = g("rev-list", "--reverse", BASE + ".." + PH).stdout.decode().split()
pos = {i + 1 if i < 51 else 53: c for i, c in enumerate(C)}
plans = {"E9 #23,#15,#14,#13": [23, 15, 14, 13], "E11 #37..#30": list(range(37, 29, -1)), "E12 #49..#45": [49, 48, 47, 46, 45], "E13 #53": [53], "E10 #51,#50,#40,#39,#29..#24": [51, 50, 40, 39, 29, 28, 27, 26, 25, 24]}
for name, seq in plans.items():
    g("read-tree", PH)
    res = []
    for n in seq:
        d = g("diff", "--binary", pos[n] + "^", pos[n], "--", ".", ":(exclude)ARCHITECTURE_MAP.md").stdout
        r = g("apply", "--cached", "-R", "--3way", inp=d) if False else g("apply", "--cached", "-R", inp=d)
        res.append((n, r.returncode, r.stderr.decode().strip().splitlines()[:1]))
        if r.returncode: break
    ok = all(x[1] == 0 for x in res)
    print(name, "(map excluded):", "applies cleanly" if ok else "STOPS", [x for x in res if x[1]])
os.remove(IDX)
