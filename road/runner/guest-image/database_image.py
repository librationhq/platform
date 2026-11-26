"""Read a single module-level database image binding from Python source."""

import ast


SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)
NAMED_BINDINGS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.ExceptHandler, ast.MatchAs, ast.MatchStar)


def module_nodes(node):
    yield node
    for field, value in ast.iter_fields(node):
        if field == "body" and isinstance(node, SCOPES):
            continue
        for child in value if isinstance(value, list) else (value,):
            if isinstance(child, ast.AST):
                yield from module_nodes(child)


def binds(node, name):
    if isinstance(node, ast.Name):
        return node.id == name and isinstance(node.ctx, (ast.Store, ast.Del))
    if isinstance(node, ast.alias):
        return node.name == "*" or (node.asname or node.name.split(".")[0]) == name
    if isinstance(node, ast.MatchMapping):
        return node.rest == name
    return isinstance(node, NAMED_BINDINGS) and node.name == name


def image_assignment(contents, name="IMAGE"):
    """Read one direct binding, allowing ordinary names local to functions and classes."""
    tree = ast.parse(contents)
    bindings = [node for node in module_nodes(tree) if binds(node, name)]
    globals_ = any(isinstance(node, ast.Global) and name in node.names for node in ast.walk(tree))
    message = f"expected one module-level {name} assignment"
    if len(bindings) != 1 or globals_:
        raise ValueError(message)
    target, = bindings
    for stmt in tree.body:
        if isinstance(stmt, ast.Assign) and stmt.targets == [target]:
            return stmt.value, tree
        if isinstance(stmt, ast.AnnAssign) and stmt.target is target and stmt.value is not None:
            return stmt.value, tree
    raise ValueError(message)


def database_ref(contents, variable="IMAGE"):
    node, _ = image_assignment(contents, variable)
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    raise ValueError("expected a literal database reference")
