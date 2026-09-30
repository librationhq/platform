import subprocess, re, sys
W, C = sys.argv[1], sys.argv[2]
HEAD, PIN, P = "f8b8bb871127176b9a8ab710c65276f32eaa9149", "a0f418464887a5147c3e6fd87d102335bfabeb1e", "exchange/session-prepared-2026-09-25/"
def g(repo, *a):
    r = subprocess.run(["git", "-C", repo, *a], capture_output=True)
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else ""
ev = [p for p in g(W, "diff", "--name-only", "7173db44", HEAD).split() if p.startswith("evidence/")]
corpus = {p: g(W, "show", HEAD + ":" + p) for p in ev}
corpus["STANDING_AUTHORITY"] = g(W, "show", HEAD + ":exchange/STANDING_AUTHORITY.md")
corpus["RULINGS_2026-09-30"] = g(W, "show", HEAD + ":exchange/RULINGS_2026-09-30.md")
corpus["carried messages"] = g(W, "log", "--format=%B", "b18c0420..7173db44")
corpus["C:PRESUMED"] = g(C, "show", PIN + ":exchange/PRESUMED_RULINGS.md")
for x in ("reviewed-local-integration-r15-oracle.log", "reviewed-local-integration-r15-invocation-result.json", "web-173274fc-20260930/web-test.txt", "web-173274fc-20260930/web-build.txt", "makers/ledger-cutoff-DRAFT-MARK-MAKER-4724/REPORT.md"):
    corpus["C:" + x] = g(C, "show", PIN + ":" + P + x)
print("empty corpus entries:", [k for k, v in corpus.items() if not v])
norm = lambda s: " ".join(s.replace("**", "").replace("`", "").replace("“", '"').replace("”", '"').split())
flat = {k: norm(v) for k, v in corpus.items()}
text = g(W, "log", "-1", "--format=%B", HEAD)
qs = re.findall(r'"([^"\n]{8,}?)"', text.replace("\n", " "))
miss = [q for q in qs if not any(norm(q) in v for v in flat.values())]
print("message: %d quotations, %d not verbatim" % (len(qs), len(miss)))
for q in miss: print("   NOT FOUND: " + q[:220])
