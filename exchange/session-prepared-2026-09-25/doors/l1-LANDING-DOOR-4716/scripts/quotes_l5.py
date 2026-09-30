import subprocess, re, sys
W, C = sys.argv[1], sys.argv[2]
HEAD, PIN = "7cfa8c36c9b576f58dd0ae929e22df08b89251da", "f61846499777e6cc954b83f56830fec01a9f26fd"
def g(repo, *a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True).stdout.decode("utf-8", "replace")
ev = [p for p in g(W, "diff", "--name-only", "db62e721", HEAD).split() if p.startswith("evidence/")]
corpus = {p: g(W, "show", HEAD + ":" + p) for p in ev}
corpus["STANDING_AUTHORITY"] = g(W, "show", HEAD + ":exchange/STANDING_AUTHORITY.md")
corpus["carried messages"] = g(W, "log", "--format=%B", "6efd8538..db62e721")
for x in ("reviewed-local-integration-r14-oracle.log", "reviewed-local-integration-r14-invocation-result.json"):
    corpus["C:" + x] = g(C, "show", PIN + ":exchange/session-prepared-2026-09-25/" + x)
norm = lambda s: " ".join(s.replace("**", "").replace("`", "").split())
flat = {k: norm(v) for k, v in corpus.items()}
text = g(W, "log", "-1", "--format=%B", HEAD)
qs = re.findall(r'"([^"\n]{8,}?)"', text.replace("\n", " "))
miss = [q for q in qs if not any(norm(q) in v for v in flat.values())]
print("message: %d quotations, %d not verbatim" % (len(qs), len(miss)))
for q in miss: print("   NOT FOUND: " + q[:200])
for key in ("Maker account only; independent source/runtime review remains owed.", "Independent recheck remains owed.", "root maker account", "I authored the earlier design review, not product or witness source.", "No implementation or witness source was authored by this checker.", "CONDITIONAL against the reviewed C3 inconsistent-primitive-output refusal contract.", "narrow inter-stage conservation/aggregate consistency", "The three bounded C3 conditions are closed on exact", "Nothing was skipped, removed, hollowed or changed to make the correction pass.", "I did not author these checkpoint commits."):
    locs = [p.replace("evidence/", "") + ":" + str(i + 1) for p in ev for i, l in enumerate(corpus[p].splitlines()) if key.replace("`", "") in l.replace("`", "").replace("**", "")]
    print("  %-72s %s" % (key[:72], locs))
