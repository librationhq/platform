import json, re, sys
from collections import Counter, defaultdict
S = "/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad"
sys.path.insert(0, S)
from reasons import R, BNP, PROVEN, INP, NS, SUP
rows = json.load(open(S + "/rows.json")); static = {o["id"]: o for o in json.load(open(S + "/static.json"))}
dtree = json.load(open(S + "/door_tree.json"))
# module results
res = {}
for ln in open(S + "/runs/results.tsv"):
    if ln.startswith("#"): continue
    m, shard, rc, ran, verdict, dt = ln.rstrip("\n").split("\t")
    res[m] = dict(shard=shard, rc=int(rc[3:]), ran=ran, verdict=verdict, dt=dt)
def witness_green(mod, test):
    r = res.get(mod)
    if r is None: return None
    if r["rc"] == 0: return True
    log = open(f"{S}/runs/{mod}.log").read()
    if re.search(r"^(ERROR|FAIL): (setUpClass|setUpModule)", log, re.M): return False
    return not re.search(r"^(ERROR|FAIL): " + re.escape(test) + r" ", log, re.M)
# E* status per GREEN row (from estar recompute)
W = "/Users/deepankerseth/Work/.libration-platform-worktrees/jp-4"
inv = open(W + "/exchange/investigations/testing-inventory-INV-4507.md", encoding="utf-8").read().split("\n")
estar, complete = {}, {}
for ln in inv[378:403]:
    c = ln.split("|"); mod = c[1].strip(); n = int(c[2].strip().split("/")[0])
    names = set(re.findall(r"(test_\w+)", c[3])); estar[mod] = names
    complete[mod] = (len(names) == n and "n.r." not in c[3] and "truncated" not in c[3])
HEDGED_TEST = "test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT"
out_lines, col_of, cross = [], {}, Counter()
green_fail = []
for r in rows:
    rid, st = r["id"], r["state"]
    if st != "GREEN":
        col, why = R[rid]
        # AMBER rows: note a red witness if any
        reds = [x["test"] for x in static[rid]["wit"] if witness_green(x["mod"], x["test"]) is False]
        if reds: why += f"; witness RED here: {reds[0][:30]}"
    else:
        wits = static[rid]["wit"]
        passes = [witness_green(x["mod"], x["test"]) for x in wits]
        hedged = [x for x in wits if x["hedged"]]
        doors = sorted({s.split("@")[1].split(":")[0] for s in dtree[rid]})
        aug = any("tree-not-pinned" in s for s in dtree[rid])
        changed = any("CHANGED" in s or "ABSENT" in s for s in dtree[rid] if HEDGED_TEST[:30] not in s)
        es = ("E*" if any(x["test"] in estar.get(x["mod"], set()) for x in wits if not x["hedged"])
              else "E*?" if any(x["mod"] in estar and not complete[x["mod"]] for x in wits if not x["hedged"])
              else "carve-out, not E*")
        if any(p is None for p in passes):
            col, why = BNP, "witness module not run by JP-4"; cross["not run"] += 1
        elif not all(passes):
            col, why = BNP, "a cited witness is RED in JP-4's run"; cross["witness red"] += 1; green_fail.append(rid)
        elif hedged:
            col, why = BNP, "conservative: cites HEDGED loop-ends witness; unhedged pair passes, DOOR-4522 green"; cross["HEDGED witness cited"] += 1
        elif changed:
            col, why = BNP, "a witness changed since its door's run"; cross["changed since door"] += 1
        else:
            col = PROVEN
            dl = "/".join(d.replace("DOOR-", "").replace(".md", "").replace("-2026-08-24", "").replace("-2026-08-28", "") for d in doors)
            why = f"passes here; door {dl} ran module green{', tree unpinned (Aug record)' if aug else ', def unchanged'}; {es}"
            cross["PROVEN"] += 1
    col_of[rid] = col
    out_lines.append(f"| {rid} | {st.replace('→', '→')} | {col} | {why} |")
json.dump(col_of, open(S + "/columns.json", "w"), indent=1)
open(S + "/table.md", "w").write("| id | state | column | reason |\n|---|---|---|---|\n" + "\n".join(out_lines) + "\n")
tot = Counter(col_of.values())
print("columns:", dict(tot), "sum", sum(tot.values()))
print("GREEN crosswalk:", dict(cross), "green witness failures:", green_fail)
bystate = defaultdict(Counter)
for r in rows: bystate[r["state"].split("→")[0]][col_of[r["id"]]] += 1
for s, c in bystate.items(): print(s, dict(c))
print("max reason words", max(len(l.split("|")[4].split()) for l in out_lines))
