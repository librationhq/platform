*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

import ast, subprocess, sys
WT = "~/Work/.libration-platform-worktrees/gh-replay-format-4660"
def src(rev, path):
    return subprocess.run(["git", "-C", WT, "show", f"{rev}:{path}"], capture_output=True, text=True, check=True).stdout
def funcs(tree):
    out = {}
    def walk(node, prefix):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q = prefix + ch.name
                if not isinstance(ch, ast.ClassDef):
                    assert q not in out, q
                    out[q] = ast.dump(ch, include_attributes=False)
                walk(ch, q + ".")
    walk(tree, "")
    return out
def strip_doc(tree):
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)) and n.body \
           and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str):
            n.body[0].value.value = "<doc>"
    return tree
for path in sys.argv[1:]:
    a, b = ast.parse(src("ce911f40", path)), ast.parse(src("HEAD", path))
    fa, fb = funcs(a), funcs(b)
    added = sorted(set(fb) - set(fa)); removed = sorted(set(fa) - set(fb))
    changed = sorted(k for k in set(fa) & set(fb) if fa[k] != fb[k])
    print(path, "functions base", len(fa), "head", len(fb))
    print("  added:", added); print("  removed:", removed); print("  changed (incl. docstring):", changed)
    # module with the added functions removed, docstrings masked
    sa, sb = strip_doc(ast.parse(src("ce911f40", path))), strip_doc(ast.parse(src("HEAD", path)))
    for n in ast.walk(sb):
        if isinstance(n, ast.ClassDef):
            n.body = [x for x in n.body if not (isinstance(x, ast.FunctionDef) and x.name in [q.split(".")[-1] for q in added])]
    print("  whole-module AST equal after masking docstrings and dropping added:", ast.dump(sa) == ast.dump(sb))
