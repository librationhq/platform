import subprocess, re, sys, json
from collections import Counter
WT, INV = sys.argv[1], sys.argv[2]
BASE, HEAD, CUT = "b18c04203c89c0691a776ba8ec917772dd365236", "f8b8bb871127176b9a8ab710c65276f32eaa9149", "274d9f3497c0aa807a90256524cbdfaccc18d9dc"
def g(*a, ok=(0,)):
    r = subprocess.run(["git", "-C", WT, *a], capture_output=True)
    if r.returncode not in ok: raise SystemExit("git %s rc=%d" % (a, r.returncode))
    return r
def out(*a): return g(*a).stdout.decode()
def hunks(c, p):
    d = g("diff", "--no-color", "--no-renames", c + "^", c, "--", p).stdout
    return [l for l in d.split(b"\n") if l[:1] in (b"+", b"-") and not l.startswith(b"+++") and not l.startswith(b"---")]
u = json.load(open(INV))["units"][32]
print("inventory unit 33:", u["unit"], "tip", u["source_tip"][:8], "picks", [p[:8] for p in u["picks"]])
picks = u["picks"] + ["f34565769b66d42cb645b685c4ec9c276128820a", "274d9f3497c0aa807a90256524cbdfaccc18d9dc"]
PH = out("rev-parse", "7173db44").strip()
carried = out("rev-list", "--reverse", BASE + ".." + PH).split()
pairs = []
for c in carried:
    xs = re.findall(r"\(cherry picked from commit ([0-9a-f]{40})\)", out("log", "-1", "--format=%B", c))
    p = [x for x in xs if x in picks]
    pairs.append((p[-1] if p else None, c))
print("pairs:", [(p[:8] if p else None, c[:8]) for p, c in pairs])
touch, hm = {}, []
for p, c in pairs:
    for f in out("diff", "--name-only", p + "^", p).split():
        touch.setdefault(f, []).append(p)
        if hunks(p, f) != hunks(c, f): hm.append((f, p[:8]))
print("per-pick hunk mismatches:", hm)
files = out("diff", "--name-only", BASE, PH).split()
rows = {}
for f in files:
    ts = sorted(touch[f], key=picks.index); p = ts[-1]
    bp, bh = out("rev-parse", "%s:%s" % (p, f)).strip(), out("rev-parse", "%s:%s" % (PH, f)).strip()
    rows[f] = ("identical" if bp == bh else "OTHER", p[:8], bp[:12], bh[:12], len(ts))
    print("  ", f, rows[f])
print("classes", Counter(r[0] for r in rows.values()), "sum", len(rows))
msg = out("log", "-1", "--format=%B", HEAD)
mrows = re.findall(r"^- `([^`]+)` — (.*)$", msg, re.M)
print("message rows", len(mrows), "mismatches", [f for f, rest in mrows if not (rows[f][1] in rest and rows[f][2] in rest and rows[f][3] in rest and "(identical)" in rest)])
print("web tree base/cut/head:", [out("rev-parse", r + ":web").strip()[:8] for r in (BASE, CUT, HEAD)], "map changed by L6:", out("diff", "--name-only", BASE, HEAD, "--", "ARCHITECTURE_MAP.md").strip() or "no")
