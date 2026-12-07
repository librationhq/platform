"""Read a single module-level database image binding from Python source."""

import ast


SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)
NAMED_BINDINGS = tuple(
    getattr(ast, attr)
    for attr in ("FunctionDef", "AsyncFunctionDef", "ClassDef", "ExceptHandler", "MatchAs", "MatchStar")
    if hasattr(ast, attr)
)
MATCH_MAPPING = (ast.MatchMapping,) if hasattr(ast, "MatchMapping") else ()
FORBIDDEN_NAMES = frozenset({
    "globals", "locals", "vars", "exec", "eval", "setattr", "delattr", "getattr",
    "compile", "__import__", "builtins", "__builtins__",
})
FORBIDDEN_IMPORTS = frozenset({
    "builtins", "importlib", "inspect", "ctypes",
    "operator", "gc", "types", "runpy", "pkgutil", "code", "pdb", "bdb", "traceback",
})
FORBIDDEN_ATTRS = frozenset({
    "modules", "__dict__", "__setattr__", "__delattr__", "__globals__",
    "__builtins__", "__subclasses__", "__loader__", "__spec__", "f_locals",
})
FORBIDDEN_IMPORT_SYMBOLS = FORBIDDEN_NAMES | FORBIDDEN_ATTRS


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
    if MATCH_MAPPING and isinstance(node, MATCH_MAPPING):
        return node.rest == name
    return isinstance(node, NAMED_BINDINGS) and node.name == name


def module_bindings(tree, name):
    bindings = [node for node in module_nodes(tree) if binds(node, name)]
    has_global = any(isinstance(node, ast.Global) and name in node.names for node in ast.walk(tree))
    return bindings, has_global


def reject_dynamic_bindings(tree):
    parent = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parent[child] = node
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
            raise ValueError("dynamic namespace mutation or evaluation is forbidden")
        if isinstance(node, ast.alias) and node.name.split(".")[0] in FORBIDDEN_IMPORTS:
            raise ValueError("dynamic namespace import is forbidden")
        if isinstance(node, ast.ImportFrom):
            if node.module and node.module.split(".")[0] in FORBIDDEN_IMPORTS:
                raise ValueError("dynamic namespace import is forbidden")
            if any(alias.name in FORBIDDEN_IMPORT_SYMBOLS for alias in node.names):
                raise ValueError("dynamic namespace symbol import is forbidden")
        if isinstance(node, ast.Attribute):
            if node.attr in FORBIDDEN_ATTRS:
                raise ValueError("dynamic namespace attribute access is forbidden")
            if node.attr == "f_globals":
                attr_parent = parent.get(node)
                call_parent = parent.get(attr_parent)
                allowed_read = (
                    isinstance(attr_parent, ast.Attribute) and attr_parent.attr == "get" and
                    isinstance(call_parent, ast.Call) and call_parent.func is attr_parent and
                    not call_parent.keywords and len(call_parent.args) == 1 and
                    isinstance(call_parent.args[0], ast.Constant) and call_parent.args[0].value == "__name__"
                )
                if not allowed_read:
                    raise ValueError("dynamic frame globals access is forbidden")


def image_assignment(contents, name="IMAGE"):
    """Read one direct binding, allowing ordinary names local to functions and classes."""
    tree = ast.parse(contents)
    reject_dynamic_bindings(tree)
    if any(isinstance(node, ast.Attribute) and node.attr == name and isinstance(node.ctx, (ast.Store, ast.Del))
           for node in ast.walk(tree)):
        raise ValueError(f"dynamic attribute mutation of {name} is forbidden")
    bindings, globals_ = module_bindings(tree, name)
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
