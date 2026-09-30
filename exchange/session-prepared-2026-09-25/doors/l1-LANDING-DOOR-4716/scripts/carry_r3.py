# door 4716 re-check, item 1: the carry of #305, against the stack and #303/#304. Read-only.
import subprocess, re, sys
WT, LSR = sys.argv[1], sys.argv[2]
BASE, PH, HEAD = "6192c2f387c141a850ca3008d9726615b879fdcc", "eabc90be426c173b999ec0ddf53789e325eaca8d", "de4f583077cde17db46a2e39defbadff63457f82"
OTHERS = {"#303": "e94eab45ff480e524376188650a68f1fc332e17a", "#304": "e4d79d8a5daa98b217a08db7f770296855620d0c"}
STACKREF = [l.split()[0] for l in open(LSR) if l.rstrip().endswith("refs/heads/codex/governed-handoff-root-r3")][0]
def g(*a, inp=None, ok=(0,)):
    r = subprocess.run(["git", "-C", WT, *a], capture_output=True, input=inp)
    if r.returncode not in ok: raise SystemExit("git %s rc=%d %s" % (a, r.returncode, r.stderr))
    return r
def out(*a): return g(*a).stdout.decode()
def pid(rev):
    r = g("patch-id", "--stable", inp=g("show", "--format=", "--no-color", rev).stdout).stdout.decode().split()
    return r[0] if r else None
print("stack remote tip", STACKREF[:12])
for a, b in ((BASE, PH), (BASE, HEAD)): print("count %s..%s" % (a[:8], b[:8]), out("rev-list", "--count", a + ".." + b).strip())
print("merges", out("rev-list", "--count", "--merges", BASE + ".." + HEAD).strip(), " HEAD^ == PH:", out("rev-parse", HEAD + "^").strip() == PH)
carried = out("rev-list", "--reverse", BASE + ".." + PH).split()
stack = out("rev-list", "--reverse", "ac26388c7d8173a6d0942dbbfb351a58ace913b3..8e9a12daa1a1e827421a13e04ec698b807828b31").split()
expect = stack[:51] + [stack[52]]
xmis, anc_bad, eq, neq = [], [], 0, []
for i, c in enumerate(carried):
    xs = re.findall(r"\(cherry picked from commit ([0-9a-f]{40})\)", out("log", "-1", "--format=%B", c))
    src = xs[-1] if xs else None
    if src != expect[i]: xmis.append((i, c[:8], src))
    if src and g("merge-base", "--is-ancestor", src, STACKREF, ok=(0, 1)).returncode: anc_bad.append(src[:8])
    if src and pid(c) == pid(src): eq += 1
    else: neq.append(c[:8])
print("carried", len(carried), "x mismatches", xmis, "not-ancestor", anc_bad, "patch-id vs stack equal", eq, "unequal", neq)
for name, ph in OTHERS.items():
    oc = out("rev-list", "--reverse", BASE + ".." + ph).split()
    same_tree = sum(1 for a, b in zip(carried, oc) if out("rev-parse", a + "^{tree}") == out("rev-parse", b + "^{tree}"))
    same_pid = sum(1 for a, b in zip(carried, oc) if pid(a) == pid(b))
    print("vs %s (%d commits): same tree %d, same patch-id %d" % (name, len(oc), same_tree, same_pid))
print("product trees:", {n: out("rev-parse", r + "^{tree}").strip()[:12] for n, r in list(OTHERS.items()) + [("#305", PH)]})
for a, b in (("0ae8471493caf1601b450aa4cb9a6fc67549a374", PH), (PH, HEAD)):
    r = g("diff", "--quiet", a, b, "--", ".", ":(exclude)exchange", ":(exclude)evidence", ":(exclude)session/HANDOFF_LOG.md", ok=(0, 1))
    print("diff --quiet %s %s rc=%d" % (a[:8], b[:8], r.returncode))
allx = set(re.findall(r"cherry picked from commit ([0-9a-f]{40})", out("log", "--format=%B", BASE + ".." + HEAD)))
cp = {pid(c) for c in carried}
print("#52 named/ancestor/patch-equal:", stack[51] in allx, g("merge-base", "--is-ancestor", stack[51], HEAD, ok=(0, 1)).returncode == 0, pid(stack[51]) in cp)
later = stack[53:] + out("rev-list", "8e9a12daa1a1e827421a13e04ec698b807828b31.." + STACKREF).split()
print("#54 onward + newer (%d): hits" % len(later), [s[:8] for s in later if s in allx or g("merge-base", "--is-ancestor", s, HEAD, ok=(0, 1)).returncode == 0 or pid(s) in cp])
