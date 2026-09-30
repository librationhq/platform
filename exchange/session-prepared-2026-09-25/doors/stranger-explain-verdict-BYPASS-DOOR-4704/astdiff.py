"""Door 4704: which top-level and method-level nodes of a file differ between two commits (AST dump)."""
import ast, subprocess, sys
repo, path, a, b = sys.argv[1:5]
def nodes(rev):
    src = subprocess.run(['git', '-C', repo, 'show', f'{rev}:{path}'], capture_output=True, check=True).stdout
    out = {}
    for i, n in enumerate(ast.parse(src).body):
        name = getattr(n, 'name', None) or ast.unparse(n).split('\n')[0][:60]
        if isinstance(n, ast.ClassDef):
            for m in n.body:
                mn = getattr(m, 'name', None) or ast.unparse(m).split('\n')[0][:60]
                out[f'{n.name}.{mn}'] = ast.dump(m)
            out[n.name + ' (class header)'] = ast.dump(ast.ClassDef(n.name, n.bases, n.keywords, [], n.decorator_list))
        else:
            out[name] = ast.dump(n)
    return out
A, B = nodes(a), nodes(b)
print('only in', a[:8], sorted(set(A) - set(B)))
print('only in', b[:8], sorted(set(B) - set(A)))
print('changed', sorted(k for k in set(A) & set(B) if A[k] != B[k]))
print('unchanged count', sum(1 for k in set(A) & set(B) if A[k] == B[k]), 'of', len(set(A) & set(B)))
