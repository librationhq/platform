# DOOR 4674 scratch: compare tooth one's generic loop body, base vs HEAD.
import ast, sys
def loop(path):
    t = ast.parse(open(path, encoding="utf-8").read())
    for n in ast.walk(t):
        if isinstance(n, ast.FunctionDef) and n.name == "test_EVERY_member_REFUSES_without_its_human_and_SEALS_with_one":
            fors = [s for s in n.body if isinstance(s, ast.For)]
            assert len(fors) == 1, len(fors)
            return fors[0], [s for s in n.body if not isinstance(s, ast.For) and not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))]
b, b_other = loop(sys.argv[1]); h, h_other = loop(sys.argv[2])
print("base body stmts:", len(b.body), "head body stmts:", len(h.body))
print("head first stmt:", ast.unparse(h.body[0]))
print("for-header equal:", ast.dump(b.target) == ast.dump(h.target), ast.dump(b.iter) == ast.dump(h.iter))
print("incumbent statements identical:", [ast.dump(x) for x in b.body] == [ast.dump(x) for x in h.body[1:]])
print("other non-docstring stmts in method (base, head):", len(b_other), len(h_other))
