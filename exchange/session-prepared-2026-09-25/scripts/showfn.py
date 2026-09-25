import ast, sys
W = "/Users/deepankerseth/Work/.libration-platform-worktrees/jp-4/packages/spine/tests/"
for spec in sys.argv[1:]:
    mod, cls, test = spec.replace("tests/", "").split("::")
    path = W + mod
    src = open(path, encoding="utf-8").read()
    t = ast.parse(src)
    for n in t.body:
        if isinstance(n, ast.ClassDef) and n.name == cls:
            for f in n.body:
                if isinstance(f, ast.FunctionDef) and f.name == test:
                    seg = ast.get_source_segment(src, f).splitlines()
                    print(f"===== {mod}:{f.lineno} {test} ({len(seg)} lines)")
                    print("\n".join(seg[:int(sys.argv[0] and 70)]))
