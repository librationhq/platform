import subprocess, re, sys
W, C = sys.argv[1], sys.argv[2]
HEAD, PIN = "a4eb2209121e8e0f9da5af7632ecf0c56de78ab6", "40dd1131a3507de60a0d9874fb36101b2007c3ef"
def g(repo, *a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True).stdout.decode("utf-8", "replace")
ev = [p for p in g(W, "diff", "--name-only", "367f2b85", HEAD).split() if p.startswith("evidence/")]
corpus = {p: g(W, "show", HEAD + ":" + p) for p in ev}
corpus["STANDING_AUTHORITY"] = g(W, "show", HEAD + ":exchange/STANDING_AUTHORITY.md")
corpus["carried messages"] = g(W, "log", "--format=%B", "f42d6527..367f2b85")
for x in ("reviewed-local-integration-r11-oracle.log", "reviewed-local-integration-r12-oracle.log", "reviewed-local-integration-r13-oracle.log", "reviewed-local-integration-r13-invocation-result.json", "doors/records-pr74-76-DOOR-4645.md"):
    corpus["C:" + x] = g(C, "show", PIN + ":exchange/session-prepared-2026-09-25/" + x)
norm = lambda s: " ".join(s.replace("**", "").replace("`", "").split())
flat = {k: norm(v) for k, v in corpus.items()}
text = g(W, "log", "-1", "--format=%B", HEAD)
qs = re.findall(r'"([^"\n]{8,}?)"', text.replace("\n", " "))
miss = [q for q in qs if not any(norm(q) in v for v in flat.values())]
print("message: %d quotations, %d not verbatim" % (len(qs), len(miss)))
for q in miss: print("   NOT FOUND: " + q[:200])
for key in ("Root is the maker, never its checker.", "Maker account, not an independent verdict.", "This is a maker claim, not independent acceptance.", "Root authored this unit and does not sign its review.", "root authored the fixture and correction", "I wrote neither the product nor its committed witnesses.", "Root authored the correction and new committed witnesses; I authored neither.", "I am the different-hand ordinary reviewer", "I authored the earlier read-only feasibility, but none of this product change or its six witness methods.", "root authored this product and witnesses. I authored neither.", "Root made this composition and the three new source units; I built none of them.", "My earlier accessibility-matrix maker role supplies no substantive signature for that inherited unit"):
    locs = [p.replace("evidence/", "") + ":" + str(i + 1) for p in ev for i, l in enumerate(corpus[p].splitlines()) if key.replace("`", "") in l.replace("`", "").replace("**", "")]
    print("  %-70s %s" % (key[:70], locs))
