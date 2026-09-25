import json, subprocess, ast, sys
R = "/Users/deepankerseth/Work/Libration AI Platform"; TIP = "96a6c051"
S = "/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad"
DOOR_TREE = {"DOOR-4522.md": "64b004d7", "DOOR-4472.md": "2964a05c", "DOOR-4455.md": "8f831ce3", "DOOR-4464.md": "298078c5",
             "DOOR-4450.md": "5e44bab4", "DOOR-4471.md": "92bed13b", "DOOR-4430.md": "3d713137"}
def src(rev, path):
    p = subprocess.run(["git", "-C", R, "show", f"{rev}:{path}"], capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else None
def fn_src(text, cls, test):
    if text is None: return None
    t = ast.parse(text)
    for n in t.body:
        if isinstance(n, ast.ClassDef) and n.name == cls:
            for f in n.body:
                if isinstance(f, ast.FunctionDef) and f.name == test:
                    return ast.get_source_segment(text, f)
    return None
static = json.load(open(S + "/static.json"))
res = {}
for o in static:
    if o["state"] != "GREEN": continue
    lines = []
    for x in o["wit"]:
        path = f"packages/spine/tests/{x['mod']}.py"
        main_f = fn_src(src(TIP, path), x["cls"], x["test"])
        for e in o["ev"]:
            name = e["path"].split("/")[-1]
            if not e["mods"].get(x["mod"], {}).get("green_line"): continue
            tree = DOOR_TREE.get(name)
            if not tree:
                lines.append(f"{x['test'][:40]}@{name}: tree-not-pinned"); continue
            d = fn_src(src(tree, path), x["cls"], x["test"])
            st = "ABSENT-at-door-tree" if d is None else ("same" if d == main_f else "CHANGED-since")
            lines.append(f"{x['test'][:40]}@{name}:{st}")
    res[o["id"]] = lines
    print(o["id"], "|", "; ".join(lines))
json.dump(res, open(S + "/door_tree.json", "w"), indent=1)
