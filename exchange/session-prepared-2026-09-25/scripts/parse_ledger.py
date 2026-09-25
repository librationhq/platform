# Independent parse of exchange/CAPABILITY_LEDGER.md (not the test's parser).
import re, json, sys
W = "/Users/deepankerseth/Work/.libration-platform-worktrees/jp-4"
lines = open(W + "/exchange/CAPABILITY_LEDGER.md", encoding="utf-8").read().split("\n")
HEADER = "| id | class | capability | mechanism | witness | floor | evidence | state |"
start = lines.index(HEADER)
rows = []
for n in range(start + 2, len(lines)):
    ln = lines[n]
    if not ln.startswith("|"):
        break
    cells = [c.strip() for c in ln.strip()[1:-1].split("|")]
    assert len(cells) == 8, (n + 1, len(cells))
    r = dict(zip(["id", "class", "capability", "mechanism", "witness", "floor", "evidence", "state"], cells))
    r["line"] = n + 1
    r["witnesses"] = [w.strip() for w in r["witness"].split(";") if w.strip()]
    r["evidences"] = [] if r["evidence"].startswith("unsettled:") else [e.strip() for e in r["evidence"].split(";") if e.strip()]
    r["wmods"] = sorted({re.match(r"tests/(test\w*)\.py", w).group(1) for w in r["witnesses"]})
    rows.append(r)
json.dump(rows, open(sys.argv[1], "w"), indent=1)
from collections import Counter
print("rows", len(rows)); print(Counter(r["class"] for r in rows)); print(Counter(r["state"].split("→")[0] for r in rows))
g = sorted({m for r in rows if r["state"] == "GREEN" for m in r["wmods"]})
a = sorted({m for r in rows if r["state"] == "AMBER" for m in r["wmods"]} - set(g))
o = sorted({m for r in rows for m in r["wmods"]} - set(g) - set(a))
print("GREEN-cited modules", len(g), g); print("AMBER-only modules", len(a), a); print("other-cited", o)
open(sys.argv[2], "w").write(" ".join(["test_capability_ledger"] + [m for m in g if m != "test_capability_ledger"] + a))
