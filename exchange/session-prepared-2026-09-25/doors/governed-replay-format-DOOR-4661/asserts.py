*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

import ast, subprocess, sys
WT = "~/Work/.libration-platform-worktrees/gh-replay-format-4660"
def src(rev, path):
    return subprocess.run(["git", "-C", WT, "show", f"{rev}:{path}"], capture_output=True, text=True, check=True).stdout
def counts(tree):
    out = {}
    for cls in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
        for f in cls.body:
            if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.name.startswith("test"):
                a = sum(1 for c in ast.walk(f) if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)
                        and isinstance(c.func.value, ast.Name) and c.func.value.id in ("self", "case")
                        and (c.func.attr.startswith("assert") or c.func.attr == "fail"))
                sk = sum(1 for c in ast.walk(f) if isinstance(c, ast.Attribute) and "skip" in c.attr.lower()) \
                   + sum(1 for d in f.decorator_list for c in ast.walk(d) if isinstance(c, (ast.Name, ast.Attribute)) and "skip" in getattr(c, "attr", getattr(c, "id", "")).lower())
                out[cls.name + "." + f.name] = (a, sk, len(f.decorator_list))
    return out
for path in sys.argv[1:]:
    a, b = counts(ast.parse(src("ce911f40", path))), counts(ast.parse(src("HEAD", path)))
    print(path, "test methods base", len(a), "head", len(b),
          "| total assert/fail calls base", sum(v[0] for v in a.values()), "head", sum(v[0] for v in b.values()),
          "| skip refs base", sum(v[1] for v in a.values()), "head", sum(v[1] for v in b.values()),
          "| decorators base", sum(v[2] for v in a.values()), "head", sum(v[2] for v in b.values()))
    diff = {k: (a.get(k), b.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k)}
    for k, v in sorted(diff.items()):
        print("  differs:", k, "base", v[0], "head", v[1])
