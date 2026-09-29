# DOOR 4674 scratch: key-level diff of the two module dicts, base vs HEAD.
import ast, sys
def d(path, name):
    t = ast.parse(open(path, encoding="utf-8").read())
    for s in t.body:
        if isinstance(s, ast.Assign) and any(isinstance(x, ast.Name) and x.id == name for x in s.targets):
            return {ast.literal_eval(k): ast.dump(v) for k, v in zip(s.value.keys, s.value.values)}
for name in ("HUMAN_ACTOR_SITES", "_HUMAN_ACT_PAYLOADS"):
    b, h = d(sys.argv[1], name), d(sys.argv[2], name)
    print(name, "added:", sorted(set(h) - set(b)), "removed:", sorted(set(b) - set(h)),
          "changed:", sorted(k for k in b if k in h and b[k] != h[k]))
