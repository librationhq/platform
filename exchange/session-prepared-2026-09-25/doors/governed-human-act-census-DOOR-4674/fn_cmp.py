# DOOR 4674 scratch: which functions/assignments differ base vs HEAD (docstrings ignored).
import ast, sys
def strip(n):
    for f in ast.walk(n):
        if isinstance(f, (ast.FunctionDef, ast.ClassDef, ast.Module)) and f.body and isinstance(f.body[0], ast.Expr) and isinstance(f.body[0].value, ast.Constant) and isinstance(f.body[0].value.value, str):
            f.body = f.body[1:] or [ast.Pass()]
    return n
def items(path):
    t = strip(ast.parse(open(path, encoding="utf-8").read()))
    out = {}
    for s in t.body:
        if isinstance(s, ast.ClassDef):
            for m in s.body:
                if isinstance(m, ast.FunctionDef):
                    out["HumanActActor." + m.name] = ast.dump(m)
        elif isinstance(s, ast.Assign):
            out["=" + ",".join(ast.unparse(x) for x in s.targets)] = ast.dump(s)
        elif isinstance(s, (ast.Import, ast.ImportFrom)):
            out["import " + ast.unparse(s)] = ast.dump(s)
    return out
b, h = items(sys.argv[1]), items(sys.argv[2])
for k in sorted(set(b) | set(h)):
    if k not in b: print("ADDED  ", k)
    elif k not in h: print("REMOVED", k)
    elif b[k] != h[k]: print("CHANGED", k)
