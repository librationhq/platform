import ast, hashlib, subprocess, sys
T = sys.argv[1]
KEEP = ("W_ENCL", "W_FREEZE", "W_HOLDS", "W_LAPSE", "W_NW", "W_QUIET", "W_RACE", "W_RECOVER", "W_STOP", "W_UNSURE", "W_WORDS_CHANGED")
def methods(rev):
    src = subprocess.run(["git", "-C", T, "show", f"{rev}:packages/spine/tests/test_verification.py"], capture_output=True, text=True, check=True).stdout
    tree = ast.parse(src)
    out = {}
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "RideBack":
            for f in node.body:
                if isinstance(f, ast.FunctionDef):
                    seg = ast.get_source_segment(src, f, padded=True)
                    out[f.name] = (hashlib.sha256(seg.encode()).hexdigest()[:16], hashlib.sha256(ast.dump(f, include_attributes=False).encode()).hexdigest()[:16], f.lineno)
    return out
a, b = methods("f7b82e81"), methods("327fb6f0")
for name in sorted(set(a) | set(b)):
    key = name[len("test_"):] if name.startswith("test_") else name
    tag = next((k for k in KEEP if key.startswith(k + "_") and not (k == "W_WORDS" )), None)
    sa, sb = a.get(name), b.get(name)
    same_src = sa and sb and sa[0] == sb[0]
    same_ast = sa and sb and sa[1] == sb[1]
    print(("KEEP " if tag else "     "), name[:58].ljust(58), "src:" + (sa[0] if sa else "-" * 16), (sb[0] if sb else "-" * 16), "ast-equal=" + str(bool(same_ast)))
