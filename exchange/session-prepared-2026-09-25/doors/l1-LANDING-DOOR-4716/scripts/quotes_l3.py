import subprocess, re, sys
W, C = sys.argv[1], sys.argv[2]
HEAD, PIN = "779af58f48c1a4e877e835f5e13aab569a1a99f9", "4aa97d7cc300493c0707e68c3a91ef2ff55b05d7"
def g(repo, *a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True).stdout.decode("utf-8", "replace")
ev = [p for p in g(W, "diff", "--name-only", "d5093afc", HEAD).split() if p.startswith("evidence/")]
corpus = {p: g(W, "show", HEAD + ":" + p) for p in ev}
corpus["STANDING_AUTHORITY"] = g(W, "show", HEAD + ":exchange/STANDING_AUTHORITY.md")
corpus["carried messages"] = g(W, "log", "--format=%B", "a53fc6a8..d5093afc")
for x in ("reviewed-local-integration-r10-oracle.log", "reviewed-local-integration-r10-closure.json"):
    corpus["C:" + x] = g(C, "show", PIN + ":exchange/session-prepared-2026-09-25/" + x)
norm = lambda s: " ".join(s.replace("**", "").replace("`", "").split())
flat = {k: norm(v) for k, v in corpus.items()}
reg = g(W, "show", HEAD + ":exchange/CHECKER_CHANGES.md")[len(g(W, "show", "a53fc6a8:exchange/CHECKER_CHANGES.md").encode()):] if False else None
main_reg = subprocess.run(["git", "-C", W, "show", "a53fc6a8:exchange/CHECKER_CHANGES.md"], capture_output=True).stdout
head_reg = subprocess.run(["git", "-C", W, "show", HEAD + ":exchange/CHECKER_CHANGES.md"], capture_output=True).stdout
reg = head_reg[len(main_reg):].decode()
for label, text in (("message", g(W, "log", "-1", "--format=%B", HEAD)), ("entries 15-16 + note", reg)):
    qs = re.findall(r'"([^"\n]{8,}?)"', text.replace("\n", " "))
    miss = [q for q in qs if not any(norm(q) in v for v in flat.values())]
    print("%s: %d quotations, %d not verbatim" % (label, len(qs), len(miss)))
    for q in miss: print("   NOT FOUND: " + q[:200])
