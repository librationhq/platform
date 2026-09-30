# door 4716: sentence-level diff of two commit messages (read-only).
import subprocess, sys, re, difflib
W, A, B = sys.argv[1], sys.argv[2], sys.argv[3]
def msg(c): return subprocess.run(["git", "-C", W, "log", "-1", "--format=%B", c], capture_output=True, check=True).stdout.decode()
def sents(t):
    out = []
    for para in t.split("\n\n"):
        if para.startswith("- `") or "\n- `" in para:  # manifest rows: keep per line
            out += para.split("\n")
        else:
            out += [s for s in re.split(r"(?<=[.;])\s+(?=[A-Z#(\"])", para.replace("\n", " ")) if s]
    return out
a, b = sents(msg(A)), sents(msg(B))
print("sentences: %s=%d %s=%d" % (A[:8], len(a), B[:8], len(b)))
sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == "equal": continue
    print("== %s" % op)
    for s in a[i1:i2]: print("  - " + s)
    for s in b[j1:j2]: print("  + " + s)
