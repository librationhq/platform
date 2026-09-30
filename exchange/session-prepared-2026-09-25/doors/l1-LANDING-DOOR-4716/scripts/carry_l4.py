import subprocess, re, sys, json
WT, LSR, INV = sys.argv[1], sys.argv[2], sys.argv[3]
BASE, PH, HEAD, CUT, PREV = "f42d6527bc030108d23eadd544ad674e4a12fb11", "367f2b85", "a4eb2209121e8e0f9da5af7632ecf0c56de78ab6", "88f9603a54e100d2bef1a866c34fa8f033d4a50b", "25b48aef2bdf9ff39e5f97ef9dab211c354ff136"
refs = {l.split()[1][11:]: l.split()[0] for l in open(LSR) if l.split()[1].startswith("refs/heads/")}
STACKREF = refs["codex/governed-handoff-root-r3"]
def g(*a, inp=None, ok=(0,)):
    r = subprocess.run(["git", "-C", WT, *a], capture_output=True, input=inp)
    if r.returncode not in ok: raise SystemExit("git %s rc=%d %s" % (a, r.returncode, r.stderr))
    return r
def out(*a): return g(*a).stdout.decode()
def pid(rev):
    r = g("patch-id", "--stable", inp=g("show", "--format=", "--no-color", rev).stdout).stdout.decode().split(); return r[0] if r else None
PH = out("rev-parse", PH).strip()
print("remote main", refs["main"][:8], "main tree", out("rev-parse", BASE + "^{tree}").strip()[:8], "stack ref", STACKREF[:8])
for a, b in ((BASE, PH), (BASE, HEAD)): print("count %s..%s" % (a[:8], b[:8]), out("rev-list", "--count", a + ".." + b).strip())
print("merges", out("rev-list", "--count", "--merges", BASE + ".." + HEAD).strip(), "HEAD^==PH", out("rev-parse", HEAD + "^").strip() == PH)
stack = out("rev-list", "--reverse", "ac26388c7d8173a6d0942dbbfb351a58ace913b3..8e9a12daa1a1e827421a13e04ec698b807828b31").split()
exp = stack[64:78]; print("#78 is cut:", exp[-1] == CUT, "#64 is prev cut:", stack[63] == PREV)
units = json.load(open(INV))["units"][25:30]
allpicks = {p: u["unit"] for u in units for p in u["picks"]}
for u in units: print("  unit", u["unit"], "tip", u["source_tip"][:8], "picks", [p[:8] for p in u["picks"]])
carried = out("rev-list", "--reverse", BASE + ".." + PH).split()
counts, bad = [], []
for i, (c, e) in enumerate(zip(carried, exp)):
    xs = re.findall(r"\(cherry picked from commit ([0-9a-f]{40})\)", out("log", "-1", "--format=%B", c))
    ok = xs and xs[-1] == e and pid(c) == pid(e) and g("merge-base", "--is-ancestor", e, STACKREF, ok=(0, 1)).returncode == 0 and g("merge-base", "--is-ancestor", c, STACKREF, ok=(0, 1)).returncode == 1
    inpick = [x[:8] for x in xs[:-1]]; mapped = [allpicks.get(x, "?")[:22] for x in xs[:-1]]
    counts.append(len(xs)); print("  #%d %s x=%d %s stack=%s earlier=%s units=%s ok=%s" % (65 + i, c[:8], len(xs), "", e[:8], inpick, mapped, ok))
    if not ok: bad.append(c[:8])
print("x-line counts:", counts, "bad", bad)
for a, b in ((CUT, PH), (PH, HEAD)):
    print("diff --quiet %s %s rc=%d" % (a[:8], b[:8], g("diff", "--quiet", a, b, "--", ".", ":(exclude)exchange", ":(exclude)evidence", ":(exclude)session/HANDOFF_LOG.md", ok=(0, 1)).returncode))
allx = set(re.findall(r"cherry picked from commit ([0-9a-f]{40})", out("log", "--format=%B", BASE + ".." + HEAD)))
cp = {pid(c) for c in carried}
later = stack[78:] + out("rev-list", "8e9a12daa1a1e827421a13e04ec698b807828b31.." + STACKREF).split()
print("#79 onward + newer (%d) present:" % len(later), [s[:8] for s in later if s in allx or g("merge-base", "--is-ancestor", s, HEAD, ok=(0, 1)).returncode == 0 or pid(s) in cp])
print("earlier stack re-carried:", [s[:8] for s in stack[:64] if s in allx])
