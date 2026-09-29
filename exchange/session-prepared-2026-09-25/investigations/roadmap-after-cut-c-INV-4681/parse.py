import sys, json, collections, re
path = sys.argv[1]
rows = []
for n, line in enumerate(open(path, encoding="utf-8").read().split("\n"), 1):
    if not line.startswith("| "):
        continue
    cells = [c.strip() for c in line.strip()[1:-1].split("|")]
    if len(cells) < 8:
        continue
    if cells[0] == "id" or set(cells) == {"---"}:
        continue
    rows.append(dict(zip(["id","class","capability","mechanism","witness","floor","evidence","state"], cells[:8]), line=n, ncells=len(cells)))
print("rows", len(rows))
print("ncells != 8:", [r["id"] for r in rows if r["ncells"] != 8])
st = collections.Counter(r["state"] for r in rows)
print("by state", dict(st))
cs = collections.Counter((r["class"], r["state"]) for r in rows)
for k in sorted(cs): print(k, cs[k])
json.dump(rows, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
