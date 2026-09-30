import subprocess, re, sys
W, C, REG = sys.argv[1], sys.argv[2], sys.argv[3]
HEAD = "1fa2dde9a10c098befbaa2ecd1abc0e25f7d7ca3"
def g(repo, *a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True).stdout.decode("utf-8", "replace")
ev = [p for p in g(W, "diff", "--name-only", "e94eab45", HEAD).split() if p.startswith("evidence/")]
corpus = {p: g(W, "show", "%s:%s" % (HEAD, p)) for p in ev}
for extra in ("exchange/session-prepared-2026-09-25/stranger-stage1-register-entry-prepared.md", "exchange/session-prepared-2026-09-25/investigations/landing-plan-INV-4705/LANDING-PLAN.md", "exchange/session-prepared-2026-09-25/reviewed-local-integration-r8-oracle.log", "exchange/session-prepared-2026-09-25/web-0ae84714-20260930/web-test.txt", "exchange/session-prepared-2026-09-25/web-0ae84714-20260930/web-build.txt"):
    corpus["C:" + extra] = g(C, "show", "c7aad0fc:" + extra)
corpus["dedb9b23-msg"] = g(W, "log", "-1", "--format=%B", "dedb9b23")
corpus["main:PRESUMED_RULINGS"] = g(W, "show", "6192c2f3:exchange/PRESUMED_RULINGS.md")
flat = {k: " ".join(v.split()) for k, v in corpus.items()}
for label, text in (("register", open(REG).read()), ("message", g(W, "log", "-1", "--format=%B", HEAD))):
    qs = re.findall(r'"([^"\n]{12,})"', text)
    miss = []
    for q in qs:
        qn = " ".join(q.replace("**", "").split())
        where = [k for k, v in flat.items() if qn in v or qn in v.replace("**", "")]
        if not where: miss.append(q)
    print("%s: %d quotations, %d not found verbatim in the corpus" % (label, len(qs), len(miss)))
    for q in miss: print("   NOT FOUND: " + q[:200])
