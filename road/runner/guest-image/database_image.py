"""Read a single module-level database image binding from Python source."""

import ast


SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)
NAMED_BINDINGS = tuple(
    getattr(ast, attr)
    for attr in ("FunctionDef", "AsyncFunctionDef", "ClassDef", "ExceptHandler", "MatchAs", "MatchStar")
    if hasattr(ast, attr)
)
MATCH_MAPPING = (ast.MatchMapping,) if hasattr(ast, "MatchMapping") else ()

ALLOWED_AST_NODES = frozenset({
    ast.Module, ast.Import, ast.ImportFrom, ast.alias,
    ast.FunctionDef, ast.arguments, ast.arg,
    ast.Assign, ast.AnnAssign, ast.AugAssign,
    ast.Return, ast.Raise, ast.Assert, ast.Pass, ast.Break, ast.Continue,
    ast.If, ast.For, ast.While, ast.With, ast.withitem, ast.Try, ast.ExceptHandler, ast.Global, ast.Expr,
    ast.BoolOp, ast.And, ast.Or,
    ast.BinOp, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.BitOr,
    ast.UnaryOp, ast.Not, ast.UAdd, ast.USub,
    ast.IfExp, ast.Compare, ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE,
    ast.Is, ast.IsNot, ast.In, ast.NotIn,
    ast.Call, ast.keyword, ast.Attribute, ast.Subscript, ast.Slice, ast.Starred,
    ast.Name, ast.Load, ast.Store, ast.Constant,
    ast.JoinedStr, ast.FormattedValue,
    ast.Tuple, ast.List, ast.Set, ast.Dict,
    ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.comprehension,
})

ALLOWED_GENEXP_CONSUMERS = frozenset({
    "all", "any", "sum", "min", "max", "tuple", "list", "set", "dict",
})
PROTECTED_BUILTINS = ALLOWED_GENEXP_CONSUMERS | frozenset({"type"})

ALLOWED_IMPORTS = frozenset({
    "atexit", "hashlib", "json", "math", "os", "pathlib", "psycopg", "subprocess", "sys", "time",
})
ALLOWED_FROM_IMPORTS = frozenset({
    ("__future__", "annotations"),
    ("db", "bootstrap"),
    ("pathlib", "Path"),
    ("psycopg", "sql"),
    ("road.suite", "image"),
    ("uuid", "uuid4"),
})
FROM_IMPORT_MODULES = frozenset({
    ("db", "bootstrap"),
    ("psycopg", "sql"),
})
ALLOWED_MODULE_ATTRS = {
    "atexit": frozenset({"register"}),
    "hashlib": frozenset({"sha256"}),
    "json": frozenset({"dumps", "loads"}),
    "math": frozenset({"isfinite"}),
    "os": frozenset({"environ", "getpid"}),
    "pathlib": frozenset({"Path"}),
    "psycopg": frozenset({"Error", "OperationalError", "connect", "errors", "pq"}),
    "subprocess": frozenset({"CompletedProcess", "TimeoutExpired", "run"}),
    "sys": frozenset({"_getframe", "stderr", "path"}),
    "time": frozenset({"monotonic", "sleep"}),
    "bootstrap": frozenset({"ledger_guard", "capture", "PRE47", "Bridge"}),
    "sql": frozenset({"Literal", "SQL", "Identifier"}),
}
ALLOWED_SUBMODULE_ATTRS = {
    ("psycopg", "errors"): frozenset({"ObjectInUse"}),
    ("psycopg", "pq"): frozenset({"TransactionStatus"}),
}
FORBIDDEN_NAMES = frozenset({
    "globals", "locals", "vars", "exec", "eval", "setattr", "delattr", "getattr",
    "compile", "breakpoint", "open", "object",
    "super", "classmethod", "staticmethod", "property", "memoryview", "input",
    "__import__", "__build_class__",
})
FORBIDDEN_ATTRS = frozenset({
    "path", "meta_path", "path_hooks", "path_importer_cache", "modules",
    "_current_frames", "settrace", "setprofile", "addaudithook", "excepthook", "unraisablehook",
    "builtins", "codecs", "io", "sys", "os", "types", "importlib", "inspect", "gc", "ctypes",
    "posix", "nt", "marshal", "pickle", "shutil", "tempfile", "subprocess", "pathlib",
    "getattr", "setattr", "delattr", "exec", "eval", "compile", "open",
    "globals", "locals", "vars", "breakpoint",
    "parser", "_flavour",
    "gi_frame", "gi_code", "gi_yieldfrom", "gi_running", "gi_suspended",
    "cr_frame", "cr_code", "cr_await", "cr_running", "cr_suspended", "cr_origin",
    "ag_frame", "ag_code", "ag_await", "ag_running", "ag_suspended",
    "tb_frame", "tb_next", "tb_lineno", "tb_lasti",
    "co_names", "co_code", "co_consts", "co_varnames", "co_freevars", "co_cellvars",
    "co_filename", "co_firstlineno", "co_flags", "co_lnotab", "co_lines", "co_positions",
    "f_back", "f_builtins", "f_locals", "f_trace", "f_trace_lines", "f_trace_opcodes",
    "f_lasti", "f_lineno",
    "func_globals", "func_code", "func_closure", "func_defaults",
    "im_func", "im_self", "im_class", "cell_contents",
})
ALLOWED_DUNDER_NAMES = frozenset({"__name__", "__file__"})
ALLOWED_TOP_BUILTINS = frozenset({"int", "str", "sorted", "Path"})
ORACLE_CALL_DUMP = ast.dump(ast.parse("test_database_image(ROOT.parent)", mode="eval").body)
SYS_PATH_INSERT_DUMP = ast.dump(ast.parse("sys.path.insert(0, str(ROOT.parent))", mode="eval").body)
MAIN_GUARD_TEST_DUMP = ast.dump(ast.parse("__name__ == '__main__'", mode="eval").body)
MAIN_RAISE_DUMP = ast.dump(ast.parse("raise SystemExit(main())", mode="exec").body[0])
MAIN_CALL_DUMP = ast.dump(ast.parse("main()", mode="exec").body[0])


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


def _is_dunder(identifier):
    return len(identifier) >= 4 and identifier.startswith("__") and identifier.endswith("__")


def _validate_annotation(node):
    if node is None:
        return
    if isinstance(node, ast.Constant):
        return
    if isinstance(node, ast.Name):
        if not isinstance(node.ctx, ast.Load) or node.id in FORBIDDEN_NAMES or (
            _is_dunder(node.id) and node.id not in ALLOWED_DUNDER_NAMES
        ):
            raise ValueError("disallowed name in top-level annotation")
        return
    if isinstance(node, ast.Attribute):
        if not isinstance(node.ctx, ast.Load) or _is_dunder(node.attr) or node.attr in FORBIDDEN_ATTRS:
            raise ValueError("disallowed attribute in top-level annotation")
        _validate_annotation(node.value)
        return
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        _validate_annotation(node.left)
        _validate_annotation(node.right)
        return
    if isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Load):
        _validate_annotation(node.value)
        _validate_annotation(node.slice)
        return
    if isinstance(node, (ast.Tuple, ast.List)) and isinstance(node.ctx, ast.Load):
        for elt in node.elts:
            _validate_annotation(elt)
        return
    raise ValueError("disallowed top-level annotation expression")


def _validate_top_level_expr(node, *, allow_calls=True):
    if isinstance(node, ast.Constant):
        return
    if isinstance(node, ast.Name):
        if not isinstance(node.ctx, ast.Load) or node.id in FORBIDDEN_NAMES or (
            _is_dunder(node.id) and node.id not in ALLOWED_DUNDER_NAMES
        ):
            raise ValueError("disallowed name in top-level expression")
        return
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        if hasattr(node, "ctx") and not isinstance(node.ctx, ast.Load):
            raise ValueError("disallowed container context in top-level expression")
        for elt in node.elts:
            _validate_top_level_expr(elt, allow_calls=allow_calls)
        return
    if isinstance(node, ast.Dict):
        for k, v in zip(node.keys, node.values):
            if k is not None:
                _validate_top_level_expr(k, allow_calls=allow_calls)
            _validate_top_level_expr(v, allow_calls=allow_calls)
        return
    if isinstance(node, ast.UnaryOp):
        _validate_top_level_expr(node.operand, allow_calls=allow_calls)
        return
    if isinstance(node, ast.BinOp):
        _validate_top_level_expr(node.left, allow_calls=allow_calls)
        _validate_top_level_expr(node.right, allow_calls=allow_calls)
        return
    if isinstance(node, ast.BoolOp):
        for val in node.values:
            _validate_top_level_expr(val, allow_calls=allow_calls)
        return
    if isinstance(node, ast.Compare):
        _validate_top_level_expr(node.left, allow_calls=allow_calls)
        for comp in node.comparators:
            _validate_top_level_expr(comp, allow_calls=allow_calls)
        return
    if isinstance(node, ast.IfExp):
        _validate_top_level_expr(node.test, allow_calls=allow_calls)
        _validate_top_level_expr(node.body, allow_calls=allow_calls)
        _validate_top_level_expr(node.orelse, allow_calls=allow_calls)
        return
    if isinstance(node, ast.JoinedStr):
        for val in node.values:
            _validate_top_level_expr(val, allow_calls=allow_calls)
        return
    if isinstance(node, ast.FormattedValue):
        _validate_top_level_expr(node.value, allow_calls=allow_calls)
        if node.format_spec is not None:
            _validate_top_level_expr(node.format_spec, allow_calls=allow_calls)
        return
    if isinstance(node, ast.Slice):
        for part in (node.lower, node.upper, node.step):
            if part is not None:
                _validate_top_level_expr(part, allow_calls=allow_calls)
        return
    if isinstance(node, ast.Subscript):
        if not isinstance(node.ctx, ast.Load):
            raise ValueError("disallowed subscript write in top-level expression")
        _validate_top_level_expr(node.value, allow_calls=allow_calls)
        _validate_top_level_expr(node.slice, allow_calls=allow_calls)
        return
    if isinstance(node, ast.Attribute):
        if (not isinstance(node.ctx, ast.Load) or _is_dunder(node.attr) or
                node.attr in FORBIDDEN_ATTRS or node.attr == "_getframe" or node.attr.startswith("f_")):
            raise ValueError("disallowed attribute in top-level expression")
        _validate_top_level_expr(node.value, allow_calls=allow_calls)
        return
    if isinstance(node, ast.Call):
        if not allow_calls:
            raise ValueError("disallowed call in top-level default or expression")
        if node.keywords:
            raise ValueError("disallowed keyword arguments in top-level call")
        func = node.func
        allowed = False
        if isinstance(func, ast.Name):
            if func.id in ALLOWED_TOP_BUILTINS:
                allowed = True
        elif isinstance(func, ast.Attribute):
            if (isinstance(func.value, ast.Name) and func.value.id == "pathlib" and func.attr == "Path"):
                allowed = True
            elif (isinstance(func.value, ast.Attribute) and isinstance(func.value.value, ast.Name) and
                  func.value.value.id == "os" and func.value.attr == "environ" and func.attr == "get"):
                allowed = True
            elif func.attr == "resolve" and not node.args:
                allowed = True
            elif func.attr == "glob" and len(node.args) == 1 and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                allowed = True
            elif func.attr in {"rsplit", "split"}:
                allowed = True
            if allowed:
                _validate_top_level_expr(func.value, allow_calls=True)
        if not allowed:
            raise ValueError("disallowed call in top-level expression")
        for arg in node.args:
            _validate_top_level_expr(arg, allow_calls=True)
        return
    raise ValueError("disallowed top-level expression node")


def _in_function(node, parent):
    cur = parent.get(node)
    while cur is not None:
        if isinstance(cur, ast.FunctionDef):
            return True
        cur = parent.get(cur)
    return False


def _allowed_caller_frame_attr(node, parent):
    if not _in_function(node, parent) or not isinstance(node.ctx, ast.Load):
        return False
    if node.attr == "_getframe":
        call = parent.get(node)
        return (
            isinstance(node.value, ast.Name) and node.value.id == "sys" and
            isinstance(call, ast.Call) and call.func is node and not call.keywords and
            len(call.args) == 1 and isinstance(call.args[0], ast.Constant) and
            type(call.args[0].value) is int and call.args[0].value == 1
        )
    if node.attr == "f_globals":
        attr_parent = parent.get(node)
        call_parent = parent.get(attr_parent)
        return (
            isinstance(node.value, ast.Name) and
            isinstance(attr_parent, ast.Attribute) and attr_parent.value is node and
            isinstance(attr_parent.ctx, ast.Load) and attr_parent.attr == "get" and
            isinstance(call_parent, ast.Call) and call_parent.func is attr_parent and
            not call_parent.keywords and (
                (len(call_parent.args) == 1 and
                 isinstance(call_parent.args[0], ast.Constant) and call_parent.args[0].value == "__name__") or
                (len(call_parent.args) == 2 and
                 isinstance(call_parent.args[0], ast.Constant) and call_parent.args[0].value == "__name__" and
                 isinstance(call_parent.args[1], ast.Constant) and type(call_parent.args[1].value) is str)
            )
        )
    if node.attr == "f_code":
        attr_parent = parent.get(node)
        return (
            isinstance(node.value, ast.Name) and
            isinstance(attr_parent, ast.Attribute) and attr_parent.value is node and
            attr_parent.attr == "co_qualname" and isinstance(attr_parent.ctx, ast.Load)
        )
    return False


def reject_dynamic_bindings(tree, *, allow_sys_path_insert=False, allow_caller_frame=True,
                            allow_oracle_call=False, allow_main_guard=False, name="IMAGE"):
    # 0. Closed positive AST node allowlist across the entire module.
    parent = {}
    for node in ast.walk(tree):
        if type(node) not in ALLOWED_AST_NODES:
            raise ValueError(f"disallowed AST node: {type(node).__name__}")
        for child in ast.iter_child_nodes(node):
            parent[child] = node

    # 1. Positive allowlist of top-level statements.
    allowed_sys_path_expr = None
    oracle_call_assign_index = None
    for idx, stmt in enumerate(tree.body):
        if idx == 0 and isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str):
            continue
        if isinstance(stmt, (ast.Import, ast.ImportFrom)):
            continue
        if isinstance(stmt, ast.Assign):
            if not stmt.targets or not all(isinstance(t, ast.Name) for t in stmt.targets):
                raise ValueError("top-level assignment must bind only simple names")
            if (allow_oracle_call and len(stmt.targets) == 1 and stmt.targets[0].id == name and
                    ast.dump(stmt.value) == ORACLE_CALL_DUMP):
                if oracle_call_assign_index is None:
                    oracle_call_assign_index = idx
                for arg in stmt.value.args:
                    _validate_top_level_expr(arg, allow_calls=True)
            else:
                _validate_top_level_expr(stmt.value, allow_calls=True)
            continue
        if isinstance(stmt, ast.AnnAssign):
            if not isinstance(stmt.target, ast.Name):
                raise ValueError("top-level annotated assignment must bind a simple name")
            _validate_annotation(stmt.annotation)
            if stmt.value is not None:
                if (allow_oracle_call and stmt.target.id == name and
                        ast.dump(stmt.value) == ORACLE_CALL_DUMP):
                    if oracle_call_assign_index is None:
                        oracle_call_assign_index = idx
                    for arg in stmt.value.args:
                        _validate_top_level_expr(arg, allow_calls=True)
                else:
                    _validate_top_level_expr(stmt.value, allow_calls=True)
            continue
        if isinstance(stmt, ast.FunctionDef):
            if stmt.decorator_list or getattr(stmt, "type_params", ()):
                raise ValueError("decorated or generic top-level functions are forbidden")
            for default in stmt.args.defaults:
                _validate_top_level_expr(default, allow_calls=False)
            for default in stmt.args.kw_defaults:
                if default is not None:
                    _validate_top_level_expr(default, allow_calls=False)
            for arg in (*stmt.args.posonlyargs, *stmt.args.args, *stmt.args.kwonlyargs):
                _validate_annotation(arg.annotation)
            if stmt.args.vararg is not None:
                _validate_annotation(stmt.args.vararg.annotation)
            if stmt.args.kwarg is not None:
                _validate_annotation(stmt.args.kwarg.annotation)
            _validate_annotation(stmt.returns)
            continue
        if (allow_main_guard and idx == len(tree.body) - 1 and isinstance(stmt, ast.If) and not stmt.orelse and
                ast.dump(stmt.test) == MAIN_GUARD_TEST_DUMP and len(stmt.body) == 1 and
                ast.dump(stmt.body[0]) in {MAIN_RAISE_DUMP, MAIN_CALL_DUMP}):
            continue
        if (allow_sys_path_insert and allowed_sys_path_expr is None and
                isinstance(stmt, ast.Expr) and ast.dump(stmt.value) == SYS_PATH_INSERT_DUMP):
            allowed_sys_path_expr = stmt.value
            continue
        raise ValueError("disallowed top-level statement in database image module")

    # 1b. If IMAGE uses test_database_image(ROOT.parent), require one unshadowed import before IMAGE.
    if oracle_call_assign_index is not None:
        helper_bindings, helper_global = module_bindings(tree, "test_database_image")
        if len(helper_bindings) != 1 or helper_global:
            raise ValueError("expected one unshadowed test_database_image import before IMAGE")
        helper_alias, = helper_bindings
        import_index = next(
            (i for i, stmt in enumerate(tree.body)
             if isinstance(stmt, ast.ImportFrom) and stmt.level == 0 and stmt.module == "road.suite" and
             helper_alias in stmt.names and helper_alias.name == "image" and
             helper_alias.asname == "test_database_image"),
            None,
        )
        if import_index is None or import_index >= oracle_call_assign_index:
            raise ValueError("expected unshadowed from road.suite import image as test_database_image before IMAGE")

    # 2. Forbid shadowing of top-level builtins and core imported modules/classes.
    for builtin_name in ("int", "str", "sorted"):
        if module_bindings(tree, builtin_name) != ([], False):
            raise ValueError(f"shadowing builtin {builtin_name} is forbidden")
    for mod_name in ("os", "sys", "pathlib"):
        mod_bindings, mod_global = module_bindings(tree, mod_name)
        if mod_global or any(not (isinstance(b, ast.alias) and b.name == mod_name and b.asname is None) for b in mod_bindings):
            raise ValueError(f"shadowing module {mod_name} is forbidden")
    path_bindings, path_global = module_bindings(tree, "Path")
    if path_global or any(
        not (isinstance(b, ast.alias) and b.name == "Path" and b.asname is None) for b in path_bindings
    ):
        raise ValueError("shadowing pathlib.Path is forbidden")

    # 3. Full-file positive import allowlist and imported-module name collection.
    imported_module_names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name not in ALLOWED_IMPORTS or alias.asname is not None:
                    raise ValueError(f"disallowed module import: {alias.name}")
                imported_module_names.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.level != 0 or not node.module:
                raise ValueError("relative imports are forbidden")
            for alias in node.names:
                pair = (node.module, alias.name)
                if pair not in ALLOWED_FROM_IMPORTS:
                    raise ValueError(f"disallowed from-import: {node.module}.{alias.name}")
                expected_asname = "test_database_image" if pair == ("road.suite", "image") else None
                if alias.asname != expected_asname:
                    raise ValueError(f"disallowed import alias: {node.module}.{alias.name} as {alias.asname}")
                if pair in FROM_IMPORT_MODULES:
                    imported_module_names.add(alias.name)

    def _forbidden_binding_name(ident):
        return (
            _is_dunder(ident) or
            ident in FORBIDDEN_NAMES or
            ident in imported_module_names or
            ident in PROTECTED_BUILTINS
        )

    # 4. Full-file closed module-attribute discipline and reflection/dunder/frame/sys.path/genexp/type ban.
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            if node.id in FORBIDDEN_NAMES:
                raise ValueError("dynamic namespace mutation or evaluation is forbidden")
            if _is_dunder(node.id):
                if node.id not in ALLOWED_DUNDER_NAMES or not isinstance(node.ctx, ast.Load):
                    raise ValueError("dunder name mutation or disallowed dunder access is forbidden")
            if node.id in PROTECTED_BUILTINS and not isinstance(node.ctx, ast.Load):
                raise ValueError(f"shadowing protected builtin {node.id} is forbidden")
            if node.id == "type":
                call = parent.get(node)
                cmp = parent.get(call)
                allowed_type = (
                    isinstance(node.ctx, ast.Load) and
                    isinstance(call, ast.Call) and call.func is node and
                    len(call.args) == 1 and not call.keywords and
                    not isinstance(call.args[0], ast.Starred) and
                    isinstance(cmp, ast.Compare) and len(cmp.ops) == 1 and
                    isinstance(cmp.ops[0], (ast.Is, ast.IsNot)) and
                    (cmp.left is call or (len(cmp.comparators) == 1 and cmp.comparators[0] is call))
                )
                if not allowed_type:
                    raise ValueError("type() is only allowed as a single-arg identity check (type(x) is ...)")
            if node.id in imported_module_names:
                if not isinstance(node.ctx, ast.Load):
                    raise ValueError(f"shadowing or mutating imported module {node.id} is forbidden")
                par = parent.get(node)
                if not (
                    isinstance(par, ast.Attribute) and par.value is node and
                    isinstance(par.ctx, ast.Load) and par.attr in ALLOWED_MODULE_ATTRS[node.id]
                ):
                    raise ValueError(f"disallowed access to imported module {node.id}")
        elif isinstance(node, ast.GeneratorExp):
            par = parent.get(node)
            allowed_genexp = (
                isinstance(par, ast.Call) and par.args == [node] and not par.keywords and (
                    (isinstance(par.func, ast.Name) and isinstance(par.func.ctx, ast.Load) and
                     par.func.id in ALLOWED_GENEXP_CONSUMERS) or
                    (isinstance(par.func, ast.Attribute) and isinstance(par.func.ctx, ast.Load) and
                     par.func.attr == "join" and
                     isinstance(par.func.value, ast.Constant) and isinstance(par.func.value.value, str))
                )
            )
            if not allowed_genexp:
                raise ValueError("generator expressions are only allowed directly inside approved consumer calls")
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute) and node.func.attr == "replace" and node.keywords:
                raise ValueError("keyword arguments to .replace() are forbidden")
        elif isinstance(node, ast.FunctionDef):
            if node.decorator_list or getattr(node, "type_params", ()):
                raise ValueError("decorated or generic functions are forbidden")
            if _forbidden_binding_name(node.name):
                raise ValueError("dunder, forbidden, or imported-module definition name is forbidden")
        elif isinstance(node, ast.ExceptHandler):
            if node.name is not None and _forbidden_binding_name(node.name):
                raise ValueError("dunder, forbidden, or imported-module exception binding name is forbidden")
        elif isinstance(node, ast.arg):
            if _forbidden_binding_name(node.arg):
                raise ValueError("dunder, forbidden, or imported-module parameter name is forbidden")
        elif isinstance(node, ast.Global):
            if any(_forbidden_binding_name(ident) for ident in node.names):
                raise ValueError("dunder, forbidden, or imported-module scope declaration is forbidden")
        elif isinstance(node, ast.Attribute):
            if _is_dunder(node.attr):
                raise ValueError("dynamic namespace attribute access is forbidden")
            if node.attr == name and isinstance(node.ctx, (ast.Store, ast.Del)):
                raise ValueError(f"dynamic attribute mutation of {name} is forbidden")
            if node.attr == "_getframe" or node.attr.startswith("f_"):
                if not (allow_caller_frame and _allowed_caller_frame_attr(node, parent)):
                    raise ValueError("dynamic frame access is forbidden")
            if (isinstance(node.value, ast.Name) and node.value.id in imported_module_names and
                    (node.value.id, node.attr) in ALLOWED_SUBMODULE_ATTRS):
                sub_par = parent.get(node)
                if not (
                    isinstance(sub_par, ast.Attribute) and sub_par.value is node and
                    isinstance(sub_par.ctx, ast.Load) and
                    sub_par.attr in ALLOWED_SUBMODULE_ATTRS[(node.value.id, node.attr)]
                ):
                    raise ValueError(f"disallowed access to imported submodule {node.value.id}.{node.attr}")
            if node.attr in FORBIDDEN_ATTRS:
                if node.attr == "path":
                    call_node = parent.get(parent.get(node))
                    allowed_sys_path = (
                        allow_sys_path_insert and allowed_sys_path_expr is not None and
                        isinstance(node.value, ast.Name) and node.value.id == "sys" and
                        call_node is allowed_sys_path_expr
                    )
                    if not allowed_sys_path:
                        raise ValueError("sys.path access or mutation is forbidden")
                else:
                    raise ValueError("dynamic runtime hook or namespace attribute access is forbidden")


def image_assignment(contents, name="IMAGE", *, allow_sys_path_insert=False, allow_caller_frame=True,
                     allow_oracle_call=False, allow_main_guard=False):
    """Read one direct binding, allowing ordinary names local to functions."""
    tree = ast.parse(contents)
    reject_dynamic_bindings(
        tree,
        allow_sys_path_insert=allow_sys_path_insert,
        allow_caller_frame=allow_caller_frame,
        allow_oracle_call=allow_oracle_call,
        allow_main_guard=allow_main_guard,
        name=name,
    )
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
    node, _ = image_assignment(
        contents, variable,
        allow_sys_path_insert=False, allow_caller_frame=True,
        allow_oracle_call=False, allow_main_guard=False,
    )
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    raise ValueError("expected a literal database reference")
