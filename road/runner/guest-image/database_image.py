"""Read a single module-level database image binding from Python source."""

import ast
import builtins
import re
import string


SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)
NAMED_BINDINGS = tuple(
    getattr(ast, attr)
    for attr in ("FunctionDef", "AsyncFunctionDef", "ClassDef", "ExceptHandler", "MatchAs", "MatchStar")
    if hasattr(ast, attr)
)
MATCH_MAPPING = (ast.MatchMapping,) if hasattr(ast, "MatchMapping") else ()

# Closed positive AST node allowlist: exact node classes used by
# packages/spine/tests/db_util.py and db/apply_harness.py.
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

# Closed positive import allowlists.
ALLOWED_IMPORTS = frozenset({
    "atexit", "hashlib", "json", "math", "os", "pathlib", "psycopg", "subprocess", "sys", "time",
})
LOCK_IO_IMPORTS = frozenset({
    "fcntl", "stat", "tempfile",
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
APPLY_PROBES_FROM_IMPORTS = frozenset({
    ("road", "apply_probes"),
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
APPLY_PROBES_MODULE_ATTRS = {
    "apply_probes": frozenset({"run_migration_probes", "declared_insert_only_tables"}),
}
LOCK_IO_MODULE_ATTRS = {
    "fcntl": frozenset({"LOCK_EX", "LOCK_NB", "flock"}),
    "os": frozenset({"O_CREAT", "O_NOFOLLOW", "O_RDONLY", "close", "fsencode", "getuid", "open", "unlink"}),
    "stat": frozenset({"S_IMODE", "S_ISDIR"}),
    "tempfile": frozenset({"gettempdir"}),
}
ALLOWED_SUBMODULE_ATTRS = {
    ("psycopg", "errors"): frozenset({"ObjectInUse"}),
    ("psycopg", "pq"): frozenset({"TransactionStatus"}),
}

ALLOWED_DUNDER_NAMES = frozenset({"__name__", "__file__"})
ALLOWED_TOP_BUILTINS = frozenset({"int", "str", "sorted", "Path"})

# Closed positive builtin allowlist: exact safe builtins & exceptions used by
# packages/spine/tests/db_util.py and db/apply_harness.py.
# `type` is additionally restricted to 1-arg `type(x) is/is not ...`, and
# `repr` (used in db_util.py) is restricted to a direct 1-arg `repr(x)` call.
ALLOWED_BUILTIN_NAMES = frozenset({
    "all", "any", "bool", "bytes", "dict", "enumerate", "float", "frozenset",
    "int", "isinstance", "len", "list", "max", "min", "print", "range", "repr",
    "set", "sorted", "str", "sum", "tuple", "zip",
    "BaseException", "BlockingIOError", "Exception", "RuntimeError", "SystemExit", "UnicodeDecodeError", "ValueError",
    "OSError", "TimeoutError", "KeyError", "FileNotFoundError", "TypeError",
    "AssertionError", "LookupError", "StopIteration",
    "__name__", "__file__",
    "type",
})

# All Python builtin names (including site-added interactive builtins that may
# be absent under `python -I`/`-S`) are forbidden from being shadowed/bound.
ALL_BUILTINS = frozenset(dir(builtins)) | frozenset({
    "help", "license", "credits", "copyright", "quit", "exit",
    "__import__", "__build_class__",
})

# Closed positive non-module attribute allowlist: exact safe data/method
# attributes used by packages/spine/tests/db_util.py and db/apply_harness.py.
ALLOWED_VALUE_ATTRS = frozenset({
    "decode", "encode", "isdecimal", "join", "removeprefix", "removesuffix",
    "replace", "rsplit", "split", "splitlines", "startswith", "strip",
    "append", "get", "insert", "items", "update", "values",
    "glob", "name", "parent", "parents", "resolve",
    "returncode", "stderr", "stdout",
    "IDLE", "closed", "execute", "fetchall", "fetchone", "info", "transaction_status",
    "bridge", "checked_notice", "committed_receipt", "digest", "identity",
    "migrations", "sha", "source", "version",
})
LOCK_IO_VALUE_ATTRS = frozenset({
    "hexdigest", "lstat", "mkdir", "read_text", "stat", "st_dev", "st_ino", "st_mode", "st_uid", "with_suffix",
})

# Closed positive universe of all attribute names that may appear anywhere in an
# AST (module/submodule and context-gated attributes are further restricted).
ALLOWED_ATTR_NAMES = (
    ALLOWED_VALUE_ATTRS
    | frozenset().union(*ALLOWED_MODULE_ATTRS.values(), *ALLOWED_SUBMODULE_ATTRS.values())
    | frozenset({"co_qualname", "f_code", "f_globals", "format"})
)

SIMPLE_FORMAT_FIELD_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*|[0-9]+")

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


def _validate_annotation(node, *, allowed_attr_names=ALLOWED_ATTR_NAMES):
    if node is None:
        return
    if isinstance(node, ast.Constant):
        return
    if isinstance(node, ast.Name):
        if not isinstance(node.ctx, ast.Load) or (
            _is_dunder(node.id) and node.id not in ALLOWED_DUNDER_NAMES
        ):
            raise ValueError("disallowed name in top-level annotation")
        return
    if isinstance(node, ast.Attribute):
        if (not isinstance(node.ctx, ast.Load) or _is_dunder(node.attr) or
                node.attr not in allowed_attr_names):
            raise ValueError("disallowed attribute in top-level annotation")
        _validate_annotation(node.value, allowed_attr_names=allowed_attr_names)
        return
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        _validate_annotation(node.left, allowed_attr_names=allowed_attr_names)
        _validate_annotation(node.right, allowed_attr_names=allowed_attr_names)
        return
    if isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Load):
        _validate_annotation(node.value, allowed_attr_names=allowed_attr_names)
        _validate_annotation(node.slice, allowed_attr_names=allowed_attr_names)
        return
    if isinstance(node, (ast.Tuple, ast.List)) and isinstance(node.ctx, ast.Load):
        for elt in node.elts:
            _validate_annotation(elt, allowed_attr_names=allowed_attr_names)
        return
    raise ValueError("disallowed top-level annotation expression")


def _validate_top_level_expr(node, *, allow_calls=True, allowed_attr_names=ALLOWED_ATTR_NAMES):
    if isinstance(node, ast.Constant):
        return
    if isinstance(node, ast.Name):
        if not isinstance(node.ctx, ast.Load) or (
            _is_dunder(node.id) and node.id not in ALLOWED_DUNDER_NAMES
        ):
            raise ValueError("disallowed name in top-level expression")
        return
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        if hasattr(node, "ctx") and not isinstance(node.ctx, ast.Load):
            raise ValueError("disallowed container context in top-level expression")
        for elt in node.elts:
            _validate_top_level_expr(elt, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        return
    if isinstance(node, ast.Dict):
        for k, v in zip(node.keys, node.values):
            if k is not None:
                _validate_top_level_expr(k, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
            _validate_top_level_expr(v, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        return
    if isinstance(node, ast.UnaryOp):
        _validate_top_level_expr(node.operand, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        return
    if isinstance(node, ast.BinOp):
        _validate_top_level_expr(node.left, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        _validate_top_level_expr(node.right, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        return
    if isinstance(node, ast.BoolOp):
        for val in node.values:
            _validate_top_level_expr(val, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        return
    if isinstance(node, ast.Compare):
        _validate_top_level_expr(node.left, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        for comp in node.comparators:
            _validate_top_level_expr(comp, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        return
    if isinstance(node, ast.IfExp):
        _validate_top_level_expr(node.test, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        _validate_top_level_expr(node.body, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        _validate_top_level_expr(node.orelse, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        return
    if isinstance(node, ast.JoinedStr):
        for val in node.values:
            _validate_top_level_expr(val, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        return
    if isinstance(node, ast.FormattedValue):
        _validate_top_level_expr(node.value, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        if node.format_spec is not None:
            _validate_top_level_expr(node.format_spec, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        return
    if isinstance(node, ast.Slice):
        for part in (node.lower, node.upper, node.step):
            if part is not None:
                _validate_top_level_expr(part, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        return
    if isinstance(node, ast.Subscript):
        if not isinstance(node.ctx, ast.Load):
            raise ValueError("disallowed subscript write in top-level expression")
        _validate_top_level_expr(node.value, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        _validate_top_level_expr(node.slice, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
        return
    if isinstance(node, ast.Attribute):
        if (not isinstance(node.ctx, ast.Load) or _is_dunder(node.attr) or
                node.attr not in allowed_attr_names or
                node.attr in {"_getframe", "f_code", "f_globals", "co_qualname", "path", "format",
                              "open", "close", "unlink", "flock"}):
            raise ValueError("disallowed attribute in top-level expression")
        _validate_top_level_expr(node.value, allow_calls=allow_calls, allowed_attr_names=allowed_attr_names)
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
                _validate_top_level_expr(func.value, allow_calls=True, allowed_attr_names=allowed_attr_names)
        if not allowed:
            raise ValueError("disallowed call in top-level expression")
        for arg in node.args:
            _validate_top_level_expr(arg, allow_calls=True, allowed_attr_names=allowed_attr_names)
        return
    raise ValueError("disallowed top-level expression node")


def _enclosing_function(node, parent):
    cur = parent.get(node)
    while cur is not None:
        if isinstance(cur, ast.FunctionDef):
            return cur
        cur = parent.get(cur)
    return None


def _allowed_caller_frame_attr(node, parent):
    if _enclosing_function(node, parent) is None or not isinstance(node.ctx, ast.Load):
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
    if node.attr == "co_qualname":
        return (
            isinstance(node.value, ast.Attribute) and node.value.attr == "f_code" and
            isinstance(node.value.value, ast.Name)
        )
    return False


def _is_safe_format_template(template):
    try:
        parsed = list(string.Formatter().parse(template))
    except (ValueError, IndexError):
        return False
    for _literal_text, field_name, format_spec, conversion in parsed:
        if field_name is None:
            continue
        if conversion is not None or format_spec != "":
            return False
        if field_name != "" and not SIMPLE_FORMAT_FIELD_RE.fullmatch(field_name):
            return False
    return True


def _collect_func_str_literals(fn):
    params = {a.arg for a in (*fn.args.posonlyargs, *fn.args.args, *fn.args.kwonlyargs)}
    if fn.args.vararg is not None:
        params.add(fn.args.vararg.arg)
    if fn.args.kwarg is not None:
        params.add(fn.args.kwarg.arg)
    literal_vals = {}
    unsafe = set(params)
    safe_store_nodes = set()

    def walk_body(node):
        if isinstance(node, ast.FunctionDef):
            unsafe.add(node.name)
            return
        if isinstance(node, ast.Global):
            unsafe.update(node.names)
            return
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                unsafe.add(alias.asname or alias.name.split(".")[0])
            return
        if isinstance(node, ast.ExceptHandler) and node.name is not None:
            unsafe.add(node.name)
        if isinstance(node, ast.Assign):
            if (len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and
                    isinstance(node.value, ast.Constant) and type(node.value.value) is str):
                target = node.targets[0]
                safe_store_nodes.add(target)
                literal_vals.setdefault(target.id, []).append(node.value.value)
        elif isinstance(node, ast.AnnAssign):
            if (isinstance(node.target, ast.Name) and isinstance(node.value, ast.Constant) and
                    type(node.value.value) is str):
                safe_store_nodes.add(node.target)
                literal_vals.setdefault(node.target.id, []).append(node.value.value)
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store) and node not in safe_store_nodes:
            unsafe.add(node.id)
        for child in ast.iter_child_nodes(node):
            walk_body(child)

    for stmt in fn.body:
        walk_body(stmt)

    return {k: v for k, v in literal_vals.items() if k not in unsafe and v}


def _allowed_format_attr(node, parent, imported_module_names, func_str_literals):
    if not isinstance(node.ctx, ast.Load):
        return False
    call = parent.get(node)
    if not (isinstance(call, ast.Call) and call.func is node):
        return False
    if any(isinstance(arg, ast.Starred) for arg in call.args):
        return False
    if any(kw.arg is None for kw in call.keywords):
        return False
    receiver = node.value
    # 1. psycopg.sql.SQL("<safe literal>").format(...)
    if ("sql" in imported_module_names and isinstance(receiver, ast.Call) and
            not receiver.keywords and len(receiver.args) == 1 and
            isinstance(receiver.args[0], ast.Constant) and type(receiver.args[0].value) is str and
            isinstance(receiver.func, ast.Attribute) and
            isinstance(receiver.func.value, ast.Name) and receiver.func.value.id == "sql" and
            receiver.func.attr == "SQL"):
        return _is_safe_format_template(receiver.args[0].value)
    # 2. "<safe literal>".format(...)
    if isinstance(receiver, ast.Constant) and type(receiver.value) is str:
        return _is_safe_format_template(receiver.value)
    # 3. <local constant str>.format(...) inside a function (e.g. db/apply_harness.py)
    if isinstance(receiver, ast.Name) and isinstance(receiver.ctx, ast.Load):
        fn = _enclosing_function(node, parent)
        if fn is not None:
            templates = func_str_literals.get(fn, {}).get(receiver.id)
            if templates:
                return all(_is_safe_format_template(tpl) for tpl in templates)
    return False


def _shallow_scope_bindings(stmts):
    bound = set()
    globals_ = set()

    def walk(node):
        if isinstance(node, ast.FunctionDef):
            bound.add(node.name)
            return
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            return
        if isinstance(node, ast.Global):
            globals_.update(node.names)
            return
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                bound.add(alias.asname or alias.name.split(".")[0])
            return
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            bound.add(node.id)
        elif isinstance(node, ast.ExceptHandler) and node.name is not None:
            bound.add(node.name)
        for child in ast.iter_child_nodes(node):
            walk(child)

    for stmt in stmts:
        walk(stmt)
    return bound, globals_


def _validate_scopes(tree, parent, *, allow_oracle_call, oracle_call_node):
    module_bound, _ = _shallow_scope_bindings(tree.body)

    def check(node, env):
        if isinstance(node, ast.Module):
            for stmt in node.body:
                check(stmt, module_bound)
            return
        if isinstance(node, ast.FunctionDef):
            for default in node.args.defaults:
                check(default, env)
            for default in node.args.kw_defaults:
                if default is not None:
                    check(default, env)
            for arg in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs):
                if arg.annotation is not None:
                    check(arg.annotation, env)
            if node.args.vararg is not None and node.args.vararg.annotation is not None:
                check(node.args.vararg.annotation, env)
            if node.args.kwarg is not None and node.args.kwarg.annotation is not None:
                check(node.args.kwarg.annotation, env)
            if node.returns is not None:
                check(node.returns, env)
            params = {a.arg for a in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs)}
            if node.args.vararg is not None:
                params.add(node.args.vararg.arg)
            if node.args.kwarg is not None:
                params.add(node.args.kwarg.arg)
            local_bound, global_decls = _shallow_scope_bindings(node.body)
            for ident in global_decls:
                if ident not in module_bound:
                    raise ValueError(f"global declaration for unbound name: {ident}")
            inner_env = env | params | local_bound
            for stmt in node.body:
                check(stmt, inner_env)
            return
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            cur = set(env)
            for i, gen in enumerate(node.generators):
                check(gen.iter, env if i == 0 else cur)
                for target_node in ast.walk(gen.target):
                    if isinstance(target_node, ast.Name) and isinstance(target_node.ctx, ast.Store):
                        cur.add(target_node.id)
                for cond in gen.ifs:
                    check(cond, cur)
            if isinstance(node, ast.DictComp):
                check(node.key, cur)
                check(node.value, cur)
            else:
                check(node.elt, cur)
            return
        if isinstance(node, ast.Name):
            if isinstance(node.ctx, ast.Load):
                if node.id in env or node.id in ALLOWED_BUILTIN_NAMES:
                    return
                if (allow_oracle_call and oracle_call_node is not None and
                        node.id == "ROOT" and parent.get(node) is oracle_call_node.args[0]):
                    return
                raise ValueError(f"disallowed or unbound name: {node.id}")
            return
        for child in ast.iter_child_nodes(node):
            check(child, env)

    check(tree, set())


def _allowed_direct_module_call(node, parent, arity):
    if _enclosing_function(node, parent) is None or not isinstance(node.ctx, ast.Load):
        return False
    call = parent.get(node)
    return (
        isinstance(call, ast.Call) and call.func is node and not call.keywords and
        len(call.args) == arity and not any(isinstance(arg, ast.Starred) for arg in call.args)
    )


def _collect_os_open_flags(expr):
    if (isinstance(expr, ast.Attribute) and isinstance(expr.ctx, ast.Load) and
            isinstance(expr.value, ast.Name) and isinstance(expr.value.ctx, ast.Load) and
            expr.value.id == "os" and expr.attr in {"O_CREAT", "O_RDONLY", "O_NOFOLLOW"}):
        return {expr.attr}
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.BitOr):
        left = _collect_os_open_flags(expr.left)
        right = _collect_os_open_flags(expr.right)
        if left is not None and right is not None:
            return left | right
    return None


def _allowed_os_open_attr(node, parent):
    if not _allowed_direct_module_call(node, parent, 3):
        return False
    call = parent.get(node)
    flags = _collect_os_open_flags(call.args[1])
    if flags is None or not {"O_CREAT", "O_RDONLY"}.issubset(flags):
        return False
    mode = call.args[2]
    return isinstance(mode, ast.Constant) and type(mode.value) is int and mode.value == 0o600


def reject_dynamic_bindings(tree, *, allow_sys_path_insert=False, allow_caller_frame=True,
                            allow_oracle_call=False, allow_main_guard=False, allow_lock_io=False,
                            allow_apply_probes=False, name="IMAGE"):
    allowed_imports = ALLOWED_IMPORTS | (LOCK_IO_IMPORTS if allow_lock_io else frozenset())
    allowed_from_imports = ALLOWED_FROM_IMPORTS | (APPLY_PROBES_FROM_IMPORTS if allow_apply_probes else frozenset())
    from_import_modules = FROM_IMPORT_MODULES | (APPLY_PROBES_FROM_IMPORTS if allow_apply_probes else frozenset())
    allowed_module_attrs = {k: v for k, v in ALLOWED_MODULE_ATTRS.items()}
    if allow_lock_io:
        for mod_name, extra in LOCK_IO_MODULE_ATTRS.items():
            allowed_module_attrs[mod_name] = allowed_module_attrs.get(mod_name, frozenset()) | extra
    if allow_apply_probes:
        for mod_name, extra in APPLY_PROBES_MODULE_ATTRS.items():
            allowed_module_attrs[mod_name] = allowed_module_attrs.get(mod_name, frozenset()) | extra
    allowed_value_attrs = ALLOWED_VALUE_ATTRS | (LOCK_IO_VALUE_ATTRS if allow_lock_io else frozenset())
    allowed_attr_names = (
        allowed_value_attrs
        | frozenset().union(*allowed_module_attrs.values(), *ALLOWED_SUBMODULE_ATTRS.values())
        | frozenset({"co_qualname", "f_code", "f_globals", "format"})
    )

    # 0. Closed positive AST node allowlist across the entire module.
    parent = {}
    func_str_literals = {}
    for node in ast.walk(tree):
        if type(node) not in ALLOWED_AST_NODES:
            raise ValueError(f"disallowed AST node: {type(node).__name__}")
        if isinstance(node, ast.FunctionDef):
            func_str_literals[node] = _collect_func_str_literals(node)
        for child in ast.iter_child_nodes(node):
            parent[child] = node

    # 1. Positive allowlist of top-level statements.
    allowed_sys_path_expr = None
    oracle_call_assign_index = None
    oracle_call_node = None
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
                    oracle_call_node = stmt.value
                for arg in stmt.value.args:
                    _validate_top_level_expr(arg, allow_calls=True, allowed_attr_names=allowed_attr_names)
            else:
                _validate_top_level_expr(stmt.value, allow_calls=True, allowed_attr_names=allowed_attr_names)
            continue
        if isinstance(stmt, ast.AnnAssign):
            if not isinstance(stmt.target, ast.Name):
                raise ValueError("top-level annotated assignment must bind a simple name")
            _validate_annotation(stmt.annotation, allowed_attr_names=allowed_attr_names)
            if stmt.value is not None:
                if (allow_oracle_call and stmt.target.id == name and
                        ast.dump(stmt.value) == ORACLE_CALL_DUMP):
                    if oracle_call_assign_index is None:
                        oracle_call_assign_index = idx
                        oracle_call_node = stmt.value
                    for arg in stmt.value.args:
                        _validate_top_level_expr(arg, allow_calls=True, allowed_attr_names=allowed_attr_names)
                else:
                    _validate_top_level_expr(stmt.value, allow_calls=True, allowed_attr_names=allowed_attr_names)
            continue
        if isinstance(stmt, ast.FunctionDef):
            if stmt.decorator_list or getattr(stmt, "type_params", ()):
                raise ValueError("decorated or generic top-level functions are forbidden")
            for default in stmt.args.defaults:
                _validate_top_level_expr(default, allow_calls=False, allowed_attr_names=allowed_attr_names)
            for default in stmt.args.kw_defaults:
                if default is not None:
                    _validate_top_level_expr(default, allow_calls=False, allowed_attr_names=allowed_attr_names)
            for arg in (*stmt.args.posonlyargs, *stmt.args.args, *stmt.args.kwonlyargs):
                _validate_annotation(arg.annotation, allowed_attr_names=allowed_attr_names)
            if stmt.args.vararg is not None:
                _validate_annotation(stmt.args.vararg.annotation, allowed_attr_names=allowed_attr_names)
            if stmt.args.kwarg is not None:
                _validate_annotation(stmt.args.kwarg.annotation, allowed_attr_names=allowed_attr_names)
            _validate_annotation(stmt.returns, allowed_attr_names=allowed_attr_names)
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

    # 2. Forbid shadowing of core imported modules/classes at module level.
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
                if alias.name not in allowed_imports or alias.asname is not None:
                    raise ValueError(f"disallowed module import: {alias.name}")
                imported_module_names.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.level != 0 or not node.module:
                raise ValueError("relative imports are forbidden")
            for alias in node.names:
                pair = (node.module, alias.name)
                if pair not in allowed_from_imports:
                    raise ValueError(f"disallowed from-import: {node.module}.{alias.name}")
                expected_asname = "test_database_image" if pair == ("road.suite", "image") else None
                if alias.asname != expected_asname:
                    raise ValueError(f"disallowed import alias: {node.module}.{alias.name} as {alias.asname}")
                if pair in from_import_modules:
                    imported_module_names.add(alias.name)

    def _forbidden_binding_name(ident):
        return (
            _is_dunder(ident) or
            ident in ALL_BUILTINS or
            ident in imported_module_names
        )

    # 4. Full-file closed positive binding, builtin, module-attr, genexp, and attribute enforcement.
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            if not isinstance(node.ctx, ast.Load):
                if _forbidden_binding_name(node.id):
                    raise ValueError(f"shadowing or mutating builtin, dunder, or imported module {node.id} is forbidden")
            else:
                if _is_dunder(node.id) and node.id not in ALLOWED_DUNDER_NAMES:
                    raise ValueError(f"disallowed dunder access: {node.id}")
                if node.id == "type":
                    call = parent.get(node)
                    cmp = parent.get(call)
                    allowed_type = (
                        isinstance(call, ast.Call) and call.func is node and
                        len(call.args) == 1 and not call.keywords and
                        not isinstance(call.args[0], ast.Starred) and
                        isinstance(cmp, ast.Compare) and len(cmp.ops) == 1 and
                        isinstance(cmp.ops[0], (ast.Is, ast.IsNot)) and
                        (cmp.left is call or (len(cmp.comparators) == 1 and cmp.comparators[0] is call))
                    )
                    if not allowed_type:
                        raise ValueError("type() is only allowed as a single-arg identity check (type(x) is ...)")
                elif node.id == "repr":
                    call = parent.get(node)
                    allowed_repr = (
                        _enclosing_function(node, parent) is not None and
                        isinstance(call, ast.Call) and call.func is node and
                        len(call.args) == 1 and not call.keywords and
                        not isinstance(call.args[0], ast.Starred)
                    )
                    if not allowed_repr:
                        raise ValueError("repr() is only allowed as a direct single-arg call inside a function")
                elif node.id == "print":
                    call = parent.get(node)
                    allowed_print = (
                        _enclosing_function(node, parent) is not None and
                        isinstance(call, ast.Call) and call.func is node and
                        all(
                            kw.arg is not None and (
                                (kw.arg == "flush" and isinstance(kw.value, ast.Constant) and
                                 type(kw.value.value) is bool) or
                                (kw.arg == "file" and "sys" in imported_module_names and
                                 isinstance(kw.value, ast.Attribute) and isinstance(kw.value.ctx, ast.Load) and
                                 isinstance(kw.value.value, ast.Name) and isinstance(kw.value.value.ctx, ast.Load) and
                                 kw.value.value.id == "sys" and kw.value.attr == "stderr")
                            )
                            for kw in call.keywords
                        )
                    )
                    if not allowed_print:
                        raise ValueError(
                            "print() is only allowed as a direct call inside a function with optional flush=<bool> and file=sys.stderr"
                        )
                elif node.id in imported_module_names:
                    par = parent.get(node)
                    if not (
                        isinstance(par, ast.Attribute) and par.value is node and
                        isinstance(par.ctx, ast.Load) and par.attr in allowed_module_attrs[node.id]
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
        elif isinstance(node, ast.FunctionDef):
            if node.decorator_list or getattr(node, "type_params", ()):
                raise ValueError("decorated or generic functions are forbidden")
            if _forbidden_binding_name(node.name):
                raise ValueError(f"disallowed function name: {node.name}")
        elif isinstance(node, ast.ExceptHandler):
            if node.name is not None and _forbidden_binding_name(node.name):
                raise ValueError(f"disallowed exception binding name: {node.name}")
        elif isinstance(node, ast.arg):
            if _forbidden_binding_name(node.arg):
                raise ValueError(f"disallowed parameter name: {node.arg}")
        elif isinstance(node, ast.Global):
            if any(_forbidden_binding_name(ident) for ident in node.names):
                raise ValueError("disallowed global scope declaration")
        elif isinstance(node, ast.Attribute):
            if not isinstance(node.ctx, ast.Load):
                raise ValueError(f"attribute mutation is forbidden: .{node.attr}")
            if _is_dunder(node.attr) or node.attr not in allowed_attr_names:
                raise ValueError(f"disallowed attribute access: .{node.attr}")
            if isinstance(node.value, ast.Name) and node.value.id in imported_module_names:
                mod_name = node.value.id
                if node.attr not in allowed_module_attrs[mod_name]:
                    raise ValueError(f"disallowed module attribute: {mod_name}.{node.attr}")
                if (mod_name, node.attr) == ("sys", "_getframe"):
                    if not (allow_caller_frame and _allowed_caller_frame_attr(node, parent)):
                        raise ValueError("dynamic frame access is forbidden")
                elif (mod_name, node.attr) == ("sys", "path"):
                    call_node = parent.get(parent.get(node))
                    allowed_sys_path = (
                        allow_sys_path_insert and allowed_sys_path_expr is not None and
                        call_node is allowed_sys_path_expr
                    )
                    if not allowed_sys_path:
                        raise ValueError("sys.path access or mutation is forbidden")
                elif (mod_name, node.attr) == ("os", "open"):
                    if not (allow_lock_io and _allowed_os_open_attr(node, parent)):
                        raise ValueError("os.open() is only allowed as a direct read-only lockfile open (O_CREAT|O_RDONLY[|O_NOFOLLOW], 0o600)")
                elif (mod_name, node.attr) in {("os", "unlink"), ("os", "close")}:
                    if not (allow_lock_io and _allowed_direct_module_call(node, parent, 1)):
                        raise ValueError(f"disallowed {mod_name}.{node.attr}() call")
                elif (mod_name, node.attr) == ("fcntl", "flock"):
                    if not (allow_lock_io and _allowed_direct_module_call(node, parent, 2)):
                        raise ValueError("disallowed fcntl.flock() call")
                elif (mod_name, node.attr) in ALLOWED_SUBMODULE_ATTRS:
                    sub_par = parent.get(node)
                    if not (
                        isinstance(sub_par, ast.Attribute) and sub_par.value is node and
                        isinstance(sub_par.ctx, ast.Load) and
                        sub_par.attr in ALLOWED_SUBMODULE_ATTRS[(mod_name, node.attr)]
                    ):
                        raise ValueError(f"disallowed access to imported submodule {mod_name}.{node.attr}")
            elif (isinstance(node.value, ast.Attribute) and isinstance(node.value.value, ast.Name) and
                  node.value.value.id in imported_module_names and
                  (node.value.value.id, node.value.attr) in ALLOWED_SUBMODULE_ATTRS):
                if node.attr not in ALLOWED_SUBMODULE_ATTRS[(node.value.value.id, node.value.attr)]:
                    raise ValueError(f"disallowed submodule attribute: {node.value.value.id}.{node.value.attr}.{node.attr}")
            elif node.attr in {"_getframe", "f_globals", "f_code", "co_qualname"}:
                if not (allow_caller_frame and _allowed_caller_frame_attr(node, parent)):
                    raise ValueError("dynamic frame access is forbidden")
            elif node.attr == "format":
                if not _allowed_format_attr(node, parent, imported_module_names, func_str_literals):
                    raise ValueError("disallowed .format() call")
            elif node.attr == "replace":
                call = parent.get(node)
                if not (isinstance(call, ast.Call) and call.func is node and not call.keywords):
                    raise ValueError("disallowed .replace() access or keyword arguments")
            elif node.attr not in allowed_value_attrs:
                raise ValueError(f"disallowed non-module attribute access: .{node.attr}")

    # 5. Full-file lexical scope resolution against closed positive ALLOWED_BUILTIN_NAMES.
    _validate_scopes(
        tree,
        parent,
        allow_oracle_call=allow_oracle_call,
        oracle_call_node=oracle_call_node,
    )


def image_assignment(contents, name="IMAGE", *, allow_sys_path_insert=False, allow_caller_frame=True,
                     allow_oracle_call=False, allow_main_guard=False, allow_lock_io=False,
                     allow_apply_probes=False):
    """Read one direct binding, allowing ordinary names local to functions."""
    tree = ast.parse(contents)
    reject_dynamic_bindings(
        tree,
        allow_sys_path_insert=allow_sys_path_insert,
        allow_caller_frame=allow_caller_frame,
        allow_oracle_call=allow_oracle_call,
        allow_main_guard=allow_main_guard,
        allow_lock_io=allow_lock_io,
        allow_apply_probes=allow_apply_probes,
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
        allow_oracle_call=False, allow_main_guard=False, allow_lock_io=True,
    )
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    raise ValueError("expected a literal database reference")
