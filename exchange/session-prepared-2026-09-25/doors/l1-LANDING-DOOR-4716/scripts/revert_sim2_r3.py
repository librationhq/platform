import subprocess, sys, os
W, IDX = sys.argv[1], sys.argv[2]
BASE, PH = "6192c2f387c141a850ca3008d9726615b879fdcc", "eabc90be426c173b999ec0ddf53789e325eaca8d"
env = dict(os.environ, GIT_INDEX_FILE=IDX)
def g(*a, inp=None): return subprocess.run(["git", "-C", W, *a], capture_output=True, input=inp, env=env)
C = g("rev-list", "--reverse", BASE + ".." + PH).stdout.decode().split()
pos = {i + 1 if i < 51 else 53: c for i, c in enumerate(C)}
for name, seq in {"with #53 first": [53, 51, 50, 40, 39, 29, 28, 27, 26, 25, 24], "without #50-#51": [40, 39, 29, 28, 27, 26, 25, 24], "#29..#24 alone": [29, 28, 27, 26, 25, 24]}.items():
    g("read-tree", PH); bad = None
    for n in seq:
        r = g("apply", "--cached", "-R", inp=g("diff", "--binary", pos[n] + "^", pos[n], "--", ".", ":(exclude)ARCHITECTURE_MAP.md").stdout)
        if r.returncode: bad = (n, r.stderr.decode().strip().splitlines()[:1]); break
    print(name, "->", "applies cleanly" if not bad else "STOPS at %s" % (bad,))
os.remove(IDX)
