# door 4716, L2 item 2: doored-bytes manifest for #306. Read-only.
import subprocess, re, sys, json
WT, INV = sys.argv[1], sys.argv[2]
BASE, PH, HEAD = "afa45e80d2417333176538d06afd7c9348f62e93", "8b1996495ad7d25970cd037a87fcb54bebb2627a", "403aa7bb62f216f4212c0c666f9f0141a197476a"
def g(*a, ok=(0,)):
    r = subprocess.run(["git", "-C", WT, *a], capture_output=True)
    if r.returncode not in ok: raise SystemExit("git %s rc=%d" % (a, r.returncode))
    return r
def out(*a): return g(*a).stdout.decode()
def blob(rev, p):
    r = g("rev-parse", "%s:%s" % (rev, p), ok=(0, 128)); return r.stdout.decode().strip() if r.returncode == 0 else None
def hunks(c, p):
    d = g("diff", "--no-color", "--no-renames", c + "^", c, "--", p).stdout
    return [l for l in d.split(b"\n") if l[:1] in (b"+", b"-") and not l.startswith(b"+++") and not l.startswith(b"---")]
units = json.load(open(INV))["units"][20:22]
for u in units: print("unit", u["unit"], "tip", u["source_tip"][:8], "picks", [p[:8] for p in u["picks"]], {k: v for k, v in u.items() if k not in ("unit", "source_tip", "picks")})
picks = [(u["unit"], p) for u in units for p in u["picks"]]
carried = out("rev-list", "--reverse", BASE + ".." + PH).split()
print("picks", len(picks), "carried", len(carried))
for (u, p), c in zip(picks, carried):
    xs = re.findall(r"cherry picked from commit ([0-9a-f]{40})", out("log", "-1", "--format=%B", c))
    print("  pair", u, p[:8], c[:8], "x-lines", [x[:8] for x in xs], "hunks equal (all paths):", all(hunks(p, f) == hunks(c, f) for f in out("diff", "--name-only", p + "^", p).split()))
files = out("diff", "--name-only", "--no-renames", BASE, PH).split()
mainmoved = out("diff", "--name-only", "66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1", BASE).split()
touch = {}
for (u, p), c in zip(picks, carried):
    for f in out("diff", "--name-only", "--no-renames", p + "^", p).split(): touch.setdefault(f, []).append((u, p, c))
rows = {}
for f in files:
    if f == "ARCHITECTURE_MAP.md": rows[f] = ("generated", touch[f][-1][1][:8]); continue
    u, p, c = touch[f][-1]; bp, bh = blob(p, f), blob(PH, f)
    rows[f] = ("identical" if bp == bh else ("main" if f in mainmoved else "OTHER"), p[:8], bp[:12], bh[:12])
for f, r in rows.items(): print("  ", f, r)
from collections import Counter
print("classes:", Counter(r[0] for r in rows.values()), "sum", len(rows))
msg = out("log", "-1", "--format=%B", HEAD)
mrows = re.findall(r"^- `([^`]+)` — (.*)$", msg, re.M)
bad = []
for f, rest in mrows:
    m = re.search(r"maker commit `([0-9a-f]{8})`", rest); b = re.findall(r"blob `([0-9a-f]{12})`", rest) + re.findall(r"`([0-9a-f]{12})` at the landing head", rest)
    r = rows.get(f)
    if not r or m.group(1) != r[1]: bad.append((f, "maker"))
    if r and r[0] == "identical" and not (r[2] in rest and r[3] in rest and "(identical)" in rest): bad.append((f, "blob/class"))
print("message manifest rows", len(mrows), "mismatches", bad)
print("web tree cut/main/head:", [out("rev-parse", r + ":web").strip()[:8] for r in ("66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1", BASE, HEAD)])
