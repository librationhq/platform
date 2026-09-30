"""Words only, proved by the AST: each changed .py at <base> and in the
working tree (run.sh: WT's root) parsed, every docstring (the first string
statement of a module, class or function) replaced by the same placeholder
— comments never enter an AST — and the two dumps compared. Also counts
`assert*` calls before and after.

usage: python3 astcmp.py <base> <path> [<path> ...]
"""
import ast
import subprocess
import sys


def neutral(src):
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef,
                             ast.AsyncFunctionDef)):
            body = node.body
            if (body and isinstance(body[0], ast.Expr)
                    and isinstance(body[0].value, ast.Constant)
                    and isinstance(body[0].value.value, str)):
                body[0].value.value = "<docstring>"
    return tree


def asserts(tree):
    return sum(1 for n in ast.walk(tree) if isinstance(n, ast.Call)
               and isinstance(n.func, ast.Attribute)
               and n.func.attr.startswith("assert"))


base, paths = sys.argv[1], sys.argv[2:]
bad = 0
for path in paths:
    old_src = subprocess.run(["git", "show", f"{base}:{path}"], check=True,
                             capture_output=True, text=True).stdout
    new_src = open(path, encoding="utf-8").read()
    old, new = neutral(old_src), neutral(new_src)
    same = ast.dump(old) == ast.dump(new)
    bad += not same
    print(f"{path}: AST equal with docstrings neutralized: {same}; "
          f"assert calls {asserts(old)} -> {asserts(new)}")
sys.exit(1 if bad else 0)
