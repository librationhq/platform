# DOOR 4674 scratch: the test's own walk (test_human_act_actor.py:767-776), plus line numbers.
import ast, pathlib, sys
SPINE = pathlib.Path(sys.argv[1]) / "packages" / "spine"
found, lines = {}, {}
for path in sorted(SPINE.rglob("*.py")):
    if "tests" in path.parts:
        continue
    tree = ast.parse(path.read_text(encoding="utf-8"))
    hits = [node.lineno for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and node.value == "human"]
    if hits:
        found[str(path.relative_to(SPINE))] = len(hits)
        lines[str(path.relative_to(SPINE))] = sorted(hits)
for k in sorted(found):
    print(k, found[k], lines[k])
