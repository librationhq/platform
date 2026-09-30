import subprocess, re, sys
W, C = sys.argv[1], sys.argv[2]
HEAD, P47 = "1305f5325e67720d5364f158fe1dc202df6f1f79", "47cb3ba1104eebc52d07196a63e96e06986dc132"
def g(repo, *a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True).stdout.decode("utf-8", "replace")
ev = [p for p in g(W, "diff", "--name-only", "22509dff", HEAD).split() if p.startswith("evidence/")]
corpus = {p: g(W, "show", HEAD + ":" + p) for p in ev}
corpus["STANDING_AUTHORITY"] = g(W, "show", HEAD + ":exchange/STANDING_AUTHORITY.md")
corpus["C:DOCKET@47cb3ba1"] = g(C, "show", P47 + ":exchange/DOCKET-2026-09-26.md")
corpus["C:PRESUMED@47cb3ba1"] = g(C, "show", P47 + ":exchange/PRESUMED_RULINGS.md")
corpus["C:L2-REPORT@47cb3ba1"] = g(C, "show", P47 + ":exchange/session-prepared-2026-09-25/doors/l1-LANDING-DOOR-4716/L2-REPORT.md")
for x in ("reviewed-local-integration-r9-oracle.log", "reviewed-local-integration-r9-closure.json"):
    corpus["C:" + x] = g(C, "show", "bdbf3926:exchange/session-prepared-2026-09-25/" + x)
norm = lambda s: " ".join(s.replace("**", "").split())
flat = {k: norm(v) for k, v in corpus.items()}
reg = g(W, "show", HEAD + ":exchange/CHECKER_CHANGES.md")[77909:]
for label, text in (("message", g(W, "log", "-1", "--format=%B", HEAD)), ("entry 14", reg)):
    qs = re.findall(r'"([^"\n]{8,}?)"', text.replace("\n", " "))
    miss = []
    for q in qs:
        where = [k for k, v in flat.items() if norm(q) in v]
        if not where: miss.append(q)
    print("%s: %d quotations, %d not verbatim" % (label, len(qs), len(miss)))
    for q in miss: print("   NOT FOUND: " + q[:200])
# door 4704's NO on its own line; carried copy line
cp = corpus["evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-4704-ruling-123.md"].splitlines()
print("4704 copy: 'NO' alone on line(s):", [i + 1 for i, l in enumerate(cp) if l.strip() == "NO"], "preceded by:", [cp[i - 1] for i, l in enumerate(cp) if l.strip() == "NO"], "BLOCKING None:", "**None.**" in "\n".join(cp), "last line:", cp[-1])
