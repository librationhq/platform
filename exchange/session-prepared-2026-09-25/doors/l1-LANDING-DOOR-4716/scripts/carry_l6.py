import subprocess, re, sys
WT, LSR = sys.argv[1], sys.argv[2]
BASE, PH, HEAD, CUT = "b18c04203c89c0691a776ba8ec917772dd365236", "7173db44", "f8b8bb871127176b9a8ab710c65276f32eaa9149", "274d9f3497c0aa807a90256524cbdfaccc18d9dc"
refs = {l.split()[1][11:]: l.split()[0] for l in open(LSR) if l.split()[1].startswith("refs/heads/")}
STACK, MARK = refs["codex/governed-handoff-root-r3"], refs["claude/gh-ledger-cutoff-draft-mark-4724"]
def g(*a, inp=None, ok=(0,)):
    r = subprocess.run(["git", "-C", WT, *a], capture_output=True, input=inp)
    if r.returncode not in ok: raise SystemExit("git %s rc=%d %s" % (a, r.returncode, r.stderr))
    return r
def out(*a): return g(*a).stdout.decode()
def pid(rev):
    r = g("patch-id", "--stable", inp=g("show", "--format=", "--no-color", rev).stdout).stdout.decode().split(); return r[0] if r else None
def anc(a, b): return g("merge-base", "--is-ancestor", a, b, ok=(0, 1)).returncode == 0
PH = out("rev-parse", PH).strip()
print("remote main", refs["main"][:8], "main tree", out("rev-parse", BASE + "^{tree}").strip()[:8], "stack", STACK[:8], "mark branch", MARK[:8], "== cut:", MARK.startswith("274d9f34"))
for a, b in ((BASE, PH), (BASE, HEAD)): print("count %s..%s" % (a[:8], b[:8]), out("rev-list", "--count", a + ".." + b).strip())
print("merges", out("rev-list", "--count", "--merges", BASE + ".." + HEAD).strip(), "HEAD^==PH", out("rev-parse", HEAD + "^").strip() == PH)
src_chain = out("rev-list", "--reverse", "fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56.." + CUT).split()
stack = out("rev-list", "--reverse", "ac26388c7d8173a6d0942dbbfb351a58ace913b3..8e9a12daa1a1e827421a13e04ec698b807828b31").split()
print("fe19e2b5..274d9f34:", [s[:8] for s in src_chain], "#85,#86 on stack:", src_chain[0] == stack[84], src_chain[1] == stack[85])
carried = out("rev-list", "--reverse", BASE + ".." + PH).split()
for c, s in zip(carried, src_chain):
    xs = re.findall(r"\(cherry picked from commit ([0-9a-f]{40})\)", out("log", "-1", "--format=%B", c))
    print("  %s x=%s src=%s pid-equal=%s tree-of-src-in-stack=%s on-mark-branch=%s carried-on-stack=%s carried-on-mark=%s" % (c[:8], [x[:8] for x in xs], s[:8], pid(c) == pid(s), anc(s, STACK), anc(s, MARK), anc(c, STACK), anc(c, MARK)))
for a, b in ((CUT, PH), (PH, HEAD)):
    print("diff --quiet %s %s rc=%d" % (a[:8], b[:8], g("diff", "--quiet", a, b, "--", ".", ":(exclude)exchange", ":(exclude)evidence", ":(exclude)session/HANDOFF_LOG.md", ok=(0, 1)).returncode))
print("diff --quiet 173274fc 274d9f34 -- . ':(exclude)web' rc=%d" % g("diff", "--quiet", "173274fc", CUT, "--", ".", ":(exclude)web", ok=(0, 1)).returncode, "| names:", out("diff", "--name-only", "173274fc", CUT).split())
allx = set(re.findall(r"cherry picked from commit ([0-9a-f]{40})", out("log", "--format=%B", BASE + ".." + HEAD)))
cp = {pid(c): c for c in carried}
later = stack[86:] + out("rev-list", "8e9a12daa1a1e827421a13e04ec698b807828b31.." + STACK).split()
hits = [(s[:8], "named" if s in allx else "ancestor" if anc(s, HEAD) else "patch-equal to carried " + cp[pid(s)][:8]) for s in later if s in allx or anc(s, HEAD) or pid(s) in cp]
print("#87 onward + newer (%d):" % len(later), hits)
for h in hits:
    print("   ", h[0], out("log", "-1", "--format=%s", h[0]).strip()[:90])
