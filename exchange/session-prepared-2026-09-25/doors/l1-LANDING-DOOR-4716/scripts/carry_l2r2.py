# door 4716, L2 item 1: the carry of #306. Read-only.
import subprocess, re, sys
WT, LSR = sys.argv[1], sys.argv[2]
BASE, PH, HEAD, CUT = "afa45e80d2417333176538d06afd7c9348f62e93", "22509dff2d67029460a8d5b8ce4d3331c73a0a13", "1305f5325e67720d5364f158fe1dc202df6f1f79", "66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1"
refs = {l.split()[1][11:]: l.split()[0] for l in open(LSR) if l.split()[1].startswith("refs/heads/")}
STACKREF = refs["codex/governed-handoff-root-r3"]
def g(*a, inp=None, ok=(0,)):
    r = subprocess.run(["git", "-C", WT, *a], capture_output=True, input=inp)
    if r.returncode not in ok: raise SystemExit("git %s rc=%d %s" % (a, r.returncode, r.stderr))
    return r
def out(*a): return g(*a).stdout.decode()
def pid(rev):
    r = g("patch-id", "--stable", inp=g("show", "--format=", "--no-color", rev).stdout).stdout.decode().split()
    return r[0] if r else None
print("main tree", out("rev-parse", BASE + "^{tree}").strip()[:12], "== #305 tree 9acda54d:", out("rev-parse", BASE + "^{tree}").startswith("9acda54d"))
print("remote main", refs["main"][:12], "stack ref", STACKREF[:12])
for a, b in ((BASE, PH), (BASE, HEAD)): print("count %s..%s" % (a[:8], b[:8]), out("rev-list", "--count", a + ".." + b).strip())
print("merges", out("rev-list", "--count", "--merges", BASE + ".." + HEAD).strip(), "HEAD^==PH", out("rev-parse", HEAD + "^").strip() == PH)
stack = out("rev-list", "--reverse", "ac26388c7d8173a6d0942dbbfb351a58ace913b3..8e9a12daa1a1e827421a13e04ec698b807828b31").split()
expect = [stack[53], stack[54]]
print("stack #54 #55:", [s[:8] for s in expect], "#55 is the cut:", stack[54] == CUT)
carried = out("rev-list", "--reverse", BASE + ".." + PH).split()
for c, e in zip(carried, expect):
    xs = re.findall(r"\(cherry picked from commit ([0-9a-f]{40})\)", out("log", "-1", "--format=%B", c))
    print("carried %s last -x %s == stack %s: %s; ancestor of remote stack ref: %s; patch-id equal: %s" % (c[:8], xs[-1][:8] if xs else None, e[:8], xs and xs[-1] == e, g("merge-base", "--is-ancestor", e, STACKREF, ok=(0, 1)).returncode == 0, pid(c) == pid(e)))
for a, b in ((CUT, PH), (PH, HEAD)):
    r = g("diff", "--quiet", a, b, "--", ".", ":(exclude)exchange", ":(exclude)evidence", ":(exclude)session/HANDOFF_LOG.md", ok=(0, 1))
    print("diff --quiet %s %s rc=%d" % (a[:8], b[:8], r.returncode))
allx = set(re.findall(r"cherry picked from commit ([0-9a-f]{40})", out("log", "--format=%B", BASE + ".." + HEAD)))
cp = {pid(c) for c in carried}
later = stack[55:] + out("rev-list", "8e9a12daa1a1e827421a13e04ec698b807828b31.." + STACKREF).split()
print("#56 onward + newer (%d) present:" % len(later), [s[:8] for s in later if s in allx or g("merge-base", "--is-ancestor", s, HEAD, ok=(0, 1)).returncode == 0 or pid(s) in cp])
print("L1 range re-carried?", [s[:8] for s in stack[:53] if s in allx])
b = refs.get("codex/as-recorded-ledger-4650")
print("backup codex/as-recorded-ledger-4650:", b, "== 7ef5c855:", b and b.startswith("7ef5c855"), "patch-id(7ef5c855)==patch-id(66325fbb):", pid("7ef5c855734d926c152624986eb66adfa2ca677c") == pid(CUT), pid(CUT))
print("77475881 is stack #54 itself:", stack[53].startswith("77475881"))
