import subprocess, re, sys, json
from collections import Counter
WT, INV = sys.argv[1], sys.argv[2]
BASE, PH, HEAD, CUT = "6efd8538fbca90342e08558a0ba822fe4ace3283", "db62e721", "7cfa8c36c9b576f58dd0ae929e22df08b89251da", "fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56"
def g(*a, ok=(0,)):
    r = subprocess.run(["git", "-C", WT, *a], capture_output=True)
    if r.returncode not in ok: raise SystemExit("git %s rc=%d" % (a, r.returncode))
    return r
def out(*a): return g(*a).stdout.decode()
def blob(r, p):
    x = g("rev-parse", "%s:%s" % (r, p), ok=(0, 128)); return x.stdout.decode().strip() if x.returncode == 0 else None
def hunks(c, p):
    d = g("diff", "--no-color", "--no-renames", c + "^", c, "--", p).stdout
    return [l for l in d.split(b"\n") if l[:1] in (b"+", b"-") and not l.startswith(b"+++") and not l.startswith(b"---")]
units = json.load(open(INV))["units"][30:32]
pick_unit = {p: u["unit"] for u in units for p in u["picks"]}
order = [p for u in units for p in u["picks"]]
carried = out("rev-list", "--reverse", BASE + ".." + out("rev-parse", PH).strip()).split()
pairs, unmapped = [], []
for c in carried:
    xs = re.findall(r"\(cherry picked from commit ([0-9a-f]{40})\)", out("log", "-1", "--format=%B", c))
    p = [x for x in xs if x in pick_unit]
    if p: pairs.append((p[-1], c))
    else: unmapped.append((c[:8], out("diff", "--name-only", c + "^", c).split()))
print("pairs", len(pairs), "of picks", len(order), "unmapped carried:", unmapped)
hm = []
touch = {}
for p, c in pairs:
    for f in out("diff", "--name-only", "--no-renames", p + "^", p).split():
        touch.setdefault(f, []).append((pick_unit[p], p, c))
        if f != "ARCHITECTURE_MAP.md" and hunks(p, f) != hunks(c, f): hm.append((f, p[:8]))
print("per-pick hunk mismatches outside the map:", hm)
files = out("diff", "--name-only", "--no-renames", BASE, out("rev-parse", PH).strip()).split()
mainmoved = out("diff", "--name-only", CUT, BASE).split()
rows = {}
for f in files:
    if f == "ARCHITECTURE_MAP.md": rows[f] = ("generated",); continue
    ts = sorted(touch[f], key=lambda t: order.index(t[1]))
    u, p, c = ts[-1]; bp, bh = blob(p, f), blob(PH, f)
    rows[f] = ("identical" if bp == bh else ("main" if f in mainmoved else "OTHER"), p[:8], bp[:12], bh[:12], len(ts), sorted({t[0][:24] for t in ts}))
for f, r in rows.items(): print("  ", f, r)
print("classes", Counter(r[0] for r in rows.values()), "sum", len(rows))
msg = out("log", "-1", "--format=%B", HEAD)
mrows = re.findall(r"^- `([^`]+)` — (.*)$", msg, re.M)
bad = [f for f, rest in mrows if rows.get(f, ("x",))[0] == "identical" and not (rows[f][2] in rest and rows[f][3] in rest and rows[f][1] in rest)]
print("message rows", len(mrows), "mismatches", bad)
print("web tree cut/main/head:", [out("rev-parse", r + ":web").strip()[:8] for r in (CUT, BASE, HEAD)])
