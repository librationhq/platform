"""AST equality of each changed .py between two revs, docstrings replaced by
a placeholder (comments are never in an AST); per-class for the witness
file; assert-call counts; SESSIONLESS as a set. Door 4722's own script."""
import ast, subprocess, sys
W, A, B = sys.argv[1:4]
def src(rev, p):
    return subprocess.run(["git", "-C", W, "show", f"{rev}:{p}"], capture_output=True, text=True, check=True).stdout
def neutral(tree):
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            b = n.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str):
                b[0].value.value = "<doc>"
    return tree
def asserts(t):
    return sum(1 for n in ast.walk(t) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr.startswith("assert"))
files = ["packages/spine/console/holds.py", "packages/spine/tests/test_console_holds.py",
         "packages/spine/tests/test_journey_1_member_reports.py", "packages/spine/tests/test_verification.py"]
for p in files:
    a, b = ast.parse(src(A, p)), ast.parse(src(B, p))
    raw_eq = ast.dump(a) == ast.dump(b)
    na, nb = neutral(a), neutral(b)
    print(f"{p}: AST equal (docstrings neutralized) {ast.dump(na) == ast.dump(nb)}; with docstrings {raw_eq}; asserts {asserts(na)} -> {asserts(nb)}")
    if p.endswith("test_verification.py"):
        ca = {n.name: n for n in na.body if isinstance(n, ast.ClassDef)}
        cb = {n.name: n for n in nb.body if isinstance(n, ast.ClassDef)}
        for c in ("RideBack", "RideBackWindowsEnd", "Attestation"):
            print(f"   class {c}: equal {ast.dump(ca[c]) == ast.dump(cb[c])}; asserts {asserts(ca[c])} -> {asserts(cb[c])}; methods {sum(isinstance(x, ast.FunctionDef) for x in ca[c].body)} -> {sum(isinstance(x, ast.FunctionDef) for x in cb[c].body)}")
    if p.endswith("test_journey_1_member_reports.py"):
        def sl(t):
            for n in ast.walk(t):
                if isinstance(n, ast.Assign) and any(getattr(x, "id", None) == "SESSIONLESS" for x in n.targets):
                    return {e.value for e in n.value.elts}
        print("   SESSIONLESS equal as sets:", sl(na) == sl(nb), len(sl(nb)))
