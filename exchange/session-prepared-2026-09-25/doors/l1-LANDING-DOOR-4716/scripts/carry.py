# door 4716, item 1: the carry. Read-only.
import subprocess, re, sys
WT = sys.argv[1]
BASE, PH, HEAD = "6192c2f387c141a850ca3008d9726615b879fdcc", "e94eab45ff480e524376188650a68f1fc332e17a", "1fa2dde9a10c098befbaa2ecd1abc0e25f7d7ca3"
STACKREF = [l.split()[0] for l in open(sys.argv[2]) if l.rstrip().endswith("refs/heads/codex/governed-handoff-root-r3")][0]
def g(*a, inp=None, ok=(0,)):
    r = subprocess.run(["git", "-C", WT, *a], capture_output=True, input=inp)
    if r.returncode not in ok: raise SystemExit("git %s rc=%d %s" % (a, r.returncode, r.stderr))
    return r
def out(*a): return g(*a).stdout.decode()
print("stack remote tip", STACKREF)
print("count base..PH", out("rev-list", "--count", BASE + ".." + PH).strip())
print("count base..HEAD", out("rev-list", "--count", BASE + ".." + HEAD).strip())
print("merges base..HEAD", out("rev-list", "--count", "--merges", BASE + ".." + HEAD).strip())
carried = out("rev-list", "--reverse", BASE + ".." + PH).split()
stack = out("rev-list", "--reverse", "ac26388c7d8173a6d0942dbbfb351a58ace913b3..8e9a12daa1a1e827421a13e04ec698b807828b31").split()
print("stack len", len(stack))
expect = stack[:51] + [stack[52]]
def pid(rev):
    diff = g("show", "--format=", "--no-color", rev).stdout
    r = g("patch-id", "--stable", inp=diff).stdout.decode().split()
    return r[0] if r else None
eq, neq, anc_bad, xmis = 0, [], [], []
for i, c in enumerate(carried):
    msg = out("log", "-1", "--format=%B", c)
    xs = re.findall(r"\(cherry picked from commit ([0-9a-f]{40})\)", msg)
    src = xs[-1] if xs else None
    n = i + 1 if i < 51 else 53
    if src != expect[i]: xmis.append((n, c[:8], src))
    if src is None: continue
    if g("merge-base", "--is-ancestor", src, STACKREF, ok=(0, 1)).returncode != 0: anc_bad.append((n, src[:8]))
    a, b = pid(c), pid(src)
    if a == b and a: eq += 1
    else: neq.append((n, c[:8], src[:8], a, b))
print("carried", len(carried), "x-line mismatches vs stack #1-51,#53:", xmis)
print("x-line sha not ancestor of remote stack ref:", anc_bad)
print("patch-id equal", eq, "unequal", len(neq))
for x in neq: print("  UNEQUAL", x)
for rng in (("0ae8471493caf1601b450aa4cb9a6fc67549a374", PH), (PH, HEAD)):
    r = g("diff", "--quiet", rng[0], rng[1], "--", ".", ":(exclude)exchange", ":(exclude)evidence", ":(exclude)session/HANDOFF_LOG.md", ok=(0, 1))
    print("diff --quiet %s %s rc=%d" % (rng[0][:8], rng[1][:8], r.returncode))
# #52 absent, #54+ absent (by sha identity and by -x line and by patch-id)
allx = set(re.findall(r"cherry picked from commit ([0-9a-f]{40})", out("log", "--format=%B", BASE + ".." + HEAD)))
print("#52 dedb9b23 in x-lines:", any(s.startswith("dedb9b23") for s in allx))
print("#52 dedb9b23 ancestor of HEAD:", g("merge-base", "--is-ancestor", stack[51], HEAD, ok=(0, 1)).returncode == 0)
later = stack[53:]
print("stack #54.. count", len(later))
hits = [s[:8] for s in later if s in allx or g("merge-base", "--is-ancestor", s, HEAD, ok=(0, 1)).returncode == 0]
print("#54 onward named by -x or ancestor:", hits)
carried_pids = {pid(c) for c in carried}
pl = [(i + 54, s[:8]) for i, s in enumerate(later) if pid(s) in carried_pids]
print("#54 onward patch-id equal to a carried commit:", pl)
print("#52 patch-id equal to a carried:", pid(stack[51]) in carried_pids)
