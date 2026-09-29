import ast, sys
src = sys.stdin.read()
name = sys.argv[1]
tree = ast.parse(src)
lines = src.splitlines(keepends=True)
for node in tree.body:
    if isinstance(node, ast.ClassDef) and node.name == name:
        start = min([d.lineno for d in node.decorator_list] + [node.lineno])
        sys.stdout.write(''.join(lines[start-1:node.end_lineno]))
        sys.exit(0)
sys.exit(3)
