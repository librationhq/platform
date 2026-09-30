import subprocess, sys, re, json, hashlib, os
W, IDX = sys.argv[1], sys.argv[2]
BASE, PH = "a53fc6a8c467dd510fa77d1684bdf1631350be12", "d5093afc"
env = dict(os.environ, GIT_INDEX_FILE=IDX)
def g(*a, inp=None, e=None): return subprocess.run(["git", "-C", W, *a], capture_output=True, input=inp, env=e)
def out(*a): return g(*a).stdout.decode()
C = out("rev-list", "--reverse", BASE + ".." + PH).split(); pos = {56 + i: c for i, c in enumerate(C)}
def show(r, p): return g("show", r + ":" + p).stdout
for p in ("tools/stranger_ceremony.py", "tools/STRANGER_STAGE2.md", "packages/spine/tests/test_stranger_ceremony.py", "tools/stranger_namespace.py", "tools/STRANGER_NAMESPACE.md", "packages/spine/tests/test_stranger_namespace.py", "packages/spine/tests/test_delivery_receipt_matrix.py", "packages/spine/tests/delivery_receipt_model.py"):
    b = show(PH, p); print("%-58s lines=%d def_test=%d sha256/12=%s" % (p, b.count(b"\n"), len(re.findall(rb"^\s*def test_", b, re.M)), hashlib.sha256(b).hexdigest()[:12]))
def ns(a, b, *paths):
    rows = [l.split("\t") for l in out("diff", "--numstat", a, b, "--", *paths).splitlines()]
    return len(rows), sum(int(r[0]) for r in rows), sum(int(r[1]) for r in rows)
print("#56-#58 numstat (paths,+,-):", ns(pos[55] if 55 in pos else BASE, pos[58]) if False else ns(BASE, pos[58]))
print("#59-#61 numstat:", ns(pos[58], pos[61]), " #62-#64:", ns(pos[61], pos[64]), " send.py:", ns(pos[61], pos[64], "packages/spine/notify/send.py"))
for n in range(56, 65): print("  #%d %s %s" % (n, pos[n][:8], out("diff", "--numstat", pos[n] + "^", pos[n]).replace("\n", " | ")[:200]))
bound = json.loads(show(BASE, "tools/stranger_sources.json"))["files"]
changed = out("diff", "--name-only", "66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1", "25b48aef2bdf9ff39e5f97ef9dab211c354ff136").split()
print("ruling 123: changed", len(changed), "bound", len(bound), "intersection", sorted(set(changed) & (set(bound) | {"tools/stranger_sources.json"})))
for name, seq in (("E15 #58,#57,#56", [58, 57, 56]), ("E16 #61,#60,#59", [61, 60, 59]), ("unit25 #64,#63,#62", [64, 63, 62]), ("#58 alone", [58])):
    g("read-tree", PH, e=env); stop = None
    for n in seq:
        r = g("apply", "--cached", "-R", inp=g("diff", "--binary", pos[n] + "^", pos[n], "--", ".", ":(exclude)ARCHITECTURE_MAP.md").stdout, e=env)
        if r.returncode: stop = (n, r.stderr.decode().strip()[:120]); break
    tree = g("write-tree", e=env).stdout.decode().strip()
    print("revert", name, "->", "applies cleanly" if not stop else "STOPS %s" % (stop,), "| equals b0208d8b's ceremony files:" if name == "#58 alone" else "", 
          all(g("rev-parse", tree + ":" + p).stdout == g("rev-parse", "b0208d8b:" + p).stdout for p in ("tools/stranger_ceremony.py", "tools/STRANGER_STAGE2.md", "packages/spine/tests/test_stranger_ceremony.py")) if name == "#58 alone" else "")
os.remove(IDX)
