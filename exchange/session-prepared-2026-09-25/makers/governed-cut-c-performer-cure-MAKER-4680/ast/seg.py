import ast, sys
src = open(sys.argv[1]).read()
for n in ast.parse(src).body:
    if isinstance(n, ast.FunctionDef) and n.name == sys.argv[2]:
        sys.stdout.write(ast.get_source_segment(src, n))
        break
else:
    sys.exit(f"no {sys.argv[2]}")
