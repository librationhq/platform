import subprocess, re, sys, json
WT, LSR, INV = sys.argv[1], sys.argv[2], sys.argv[3]
BASE, PH, HEAD, CUT, PREV = "a53fc6a8c467dd510fa77d1684bdf1631350be12", "d5093afc", "779af58f48c1a4e877e835f5e13aab569a1a99f9", "25b48aef2bdf9ff39e5f97ef9dab211c354ff136", "66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1"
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
print("remote main", refs["main"][:8], "stack ref", STACKREF[:8], "main tree", out("rev-parse", BASE + "^{tree}").strip()[:8])
for a, b in ((BASE, PH), (BASE, HEAD)): print("count %s..%s" % (a[:8], b[:8]), out("rev-list", "--count", a + ".." + b).strip())
print("merges", out("rev-list", "--count", "--merges", BASE + ".." + HEAD).strip(), "HEAD^==PH", out("rev-parse", HEAD + "^").strip() == PH)
stack = out("rev-list", "--reverse", "ac26388c7d8173a6d0942dbbfb351a58ace913b3..8e9a12daa1a1e827421a13e04ec698b807828b31").split()
exp = stack[55:64]; print("stack #56..#64", [s[:8] for s in exp], "#64 is cut:", exp[-1] == CUT, "#55 is prev cut:", stack[54] == PREV)
picks = [p for u in json.load(open(INV))["units"][22:25] for p in u["picks"]]
units = [(u["unit"], u["source_tip"][:8], [p[:8] for p in u["picks"]]) for u in json.load(open(INV))["units"][22:25]]
print("inventory units 23-25:", units)
carried = out("rev-list", "--reverse", BASE + ".." + PH).split()
bad = []
for c, e, p in zip(carried, exp, picks):
    xs = re.findall(r"\(cherry picked from commit ([0-9a-f]{40})\)", out("log", "-1", "--format=%B", c))
    ok = len(xs) >= 2 and xs[-1] == e and xs[-2] == p and pid(c) == pid(e) and g("merge-base", "--is-ancestor", e, STACKREF, ok=(0, 1)).returncode == 0 and g("merge-base", "--is-ancestor", c, STACKREF, ok=(0, 1)).returncode == 1
    print("  %s x=%s stack %s pick %s ok=%s" % (c[:8], [x[:8] for x in xs], e[:8], p[:8], ok))
    if not ok: bad.append(c[:8])
print("carried", len(carried), "bad", bad)
for a, b in ((CUT, PH), (PH, HEAD)):
    print("diff --quiet %s %s rc=%d" % (a[:8], b[:8], g("diff", "--quiet", a, b, "--", ".", ":(exclude)exchange", ":(exclude)evidence", ":(exclude)session/HANDOFF_LOG.md", ok=(0, 1)).returncode))
allx = set(re.findall(r"cherry picked from commit ([0-9a-f]{40})", out("log", "--format=%B", BASE + ".." + HEAD)))
cp = {pid(c) for c in carried}
later = stack[64:] + out("rev-list", "8e9a12daa1a1e827421a13e04ec698b807828b31.." + STACKREF).split()
print("#65 onward + newer (%d) present:" % len(later), [s[:8] for s in later if s in allx or g("merge-base", "--is-ancestor", s, HEAD, ok=(0, 1)).returncode == 0 or pid(s) in cp])
print("earlier stack re-carried:", [s[:8] for s in stack[:55] if s in allx])
