import subprocess, re, sys
W, C = sys.argv[1], sys.argv[2]
HEAD, PIN = "403aa7bb62f216f4212c0c666f9f0141a197476a", "bdbf3926754d3deb48fe650cbd2a03431e063da0"
def g(repo, *a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True).stdout.decode("utf-8", "replace")
ev = [p for p in g(W, "diff", "--name-only", "8b199649", HEAD).split() if p.startswith("evidence/")]
corpus = {p: g(W, "show", HEAD + ":" + p) for p in ev}
corpus["STANDING_AUTHORITY"] = g(W, "show", HEAD + ":exchange/STANDING_AUTHORITY.md")
for x in ("reviewed-local-integration-r9-oracle.log", "reviewed-local-integration-r9-closure.json"):
    corpus["C:" + x] = g(C, "show", PIN + ":exchange/session-prepared-2026-09-25/" + x)
norm = lambda s: " ".join(s.replace("**", "").split())
flat = {k: norm(v) for k, v in corpus.items()}
reg = g(W, "show", HEAD + ":exchange/CHECKER_CHANGES.md")[77909:]
for label, text in (("message", g(W, "log", "-1", "--format=%B", HEAD)), ("entry 14", reg)):
    qs = re.findall(r'"([^"\n]{8,}?)"', text.replace("\n", " "))
    miss = [q for q in qs if not any(norm(q) in v for v in flat.values())]
    print("%s: %d quotations, %d not verbatim in the corpus" % (label, len(qs), len(miss)))
    for q in miss: print("   NOT FOUND: " + q[:180])
# where each key independence quote sits
keys = {"independent checker, not this unit's maker": None, "Root did not build the candidate.": None, "I did not build PR52": None, "This signature does not review my own PR51": None, "Root did not build the unit.": None, "I made neither PR51 nor PR52": None, "PR51's ordinary signature is my earlier exact774 source/synthetic review": None, "I previously made the accessibility matrix, so its substantive claims are explicitly excluded from this signature": None}
for k in keys:
    locs = []
    for p in ev:
        for i, l in enumerate(corpus[p].splitlines(), 1):
            if k.replace("**", "") in l.replace("**", ""): locs.append("%s:%d" % (p.replace("evidence/", ""), i))
    print("  %-100s %s" % (k[:100], locs))
