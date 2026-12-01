"""List the executable test references and open measurement work for AC-1 to AC-16.

Attach one or more "# acceptance-floor: AC-N functional" or "measurement"
comments immediately before a unittest method or its decorator block. A
measurement marker names the test for the complete floor. It does not establish
that a run passed.

Static-read scope (fail-closed):
  This reader imports matching test modules under packages/spine/tests/ and
  inspects project-local source under packages/, tools/, road/, and evals/
  (explicitly excluding .venv/, venv/, site-packages/, and dist-packages/).
  For each annotated test (including mixin methods inherited by a collected
  unittest.TestCase subclass), it certifies the reference only when:
  - No duplicate/conditional class or method shadowing occurs and the live
    callable reaches the annotated source method (preserving valid decorators
    with or without @functools.wraps, callable-class decorators, and sync
    runners wrapping async def).
  - The live test is neither a generator nor an async generator, and is not a
    coroutine function on a non-IsolatedAsyncioTestCase class.
  - unittest.TestCase.run / IsolatedAsyncioTestCase.run is not overridden.
  - No skip/expectedFailure decorator (direct, aliased, pre-built, or
    wrapper-returned) appears on the method, class, or any MRO base.
  - No skipTest call, SkipTest raise (including subclasses, aliases, and
    factories), or skip-inducing helper appears in the test, its wrapper
    layers, or its fixtures (setUp, setUpClass, setUpModule, asyncSetUp,
    tearDown, tearDownClass, tearDownModule, asyncTearDown).
  - Any unreadable or dynamic construct outside this static-read scope on an
    annotated test, its decorators, or its fixtures fails closed (exit 2).

Supply a complete GitHub issue status export as a JSON list of number/state
objects covering all tracked issues. This reader makes no network requests and
reports the source it was given.
"""
import argparse
import ast
import builtins
import contextlib
import functools
import importlib
import inspect
import io
import json
import re
import sys
import tokenize
import unittest
from pathlib import Path

# Published issue map, verified 2026-11-21.
SOURCE = "https://github.com/librationhq/platform/issues/461"
ISSUES = dict(enumerate((576, 587, 588, 589, 577, 581, 590, 591,
                         582, 583, 584, 592, 593, 594, 595, 596), 1))
MARKER_CANDIDATE = re.compile(r"^#\s*acceptance-floor\b", re.IGNORECASE)
MARKER = re.compile(r"# acceptance-floor: AC-([1-9]\d*) (functional|measurement)")
SKIP_NAMES = {"skip", "skipIf", "skipUnless", "expectedFailure"}
SKIP_DECORATORS = {
    unittest.skip,
    unittest.skipIf,
    unittest.skipUnless,
    unittest.expectedFailure,
    getattr(unittest.case, "_id", None),
} - {None}
SKIP_CALLABLES = {unittest.TestCase.skipTest}
SKIP_ATTRS = {"__unittest_skip__", "__unittest_expecting_failure__"}
CLEANUP_METHODS = {"addCleanup", "addClassCleanup", "addModuleCleanup", "addAsyncCleanup"}
STDLIB_NOOP_FIXTURES = {
    unittest.TestCase.setUp,
    unittest.TestCase.tearDown,
    unittest.TestCase.setUpClass.__func__,
    unittest.TestCase.tearDownClass.__func__,
    unittest.IsolatedAsyncioTestCase.asyncSetUp,
    unittest.IsolatedAsyncioTestCase.asyncTearDown,
}
TRUSTED_WRAPPER_MODULES = ("unittest.mock", "functools", "contextlib")
PROJECT_SOURCE_DIRS = ("packages", "tools", "road", "evals")
EXCLUDED_PATH_PARTS = frozenset({".venv", "venv", "site-packages", "dist-packages"})
TEST_PREFIX = unittest.TestLoader.testMethodPrefix
SUITE_GLOB = "test*.py"


def named(node):
    if isinstance(node, ast.Call):
        return named(node.func)
    if isinstance(node, ast.Attribute):
        return node.attr
    return node.id if isinstance(node, ast.Name) else None


def _is_within(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except (OSError, ValueError):
        return False


def _is_project_source(path: Path, root: Path) -> bool:
    try:
        rel = path.resolve().relative_to(root.resolve())
    except (OSError, ValueError):
        return False
    if not rel.parts or rel.parts[0] not in PROJECT_SOURCE_DIRS:
        return False
    return not any(part in EXCLUDED_PATH_PARTS for part in rel.parts)


def _safe_getsourcefile(obj) -> str | None:
    try:
        return inspect.getsourcefile(obj)
    except (OSError, TypeError):
        return None


def _unwrap_callable(obj):
    if isinstance(obj, (classmethod, staticmethod)):
        obj = obj.__func__
    if hasattr(obj, "__func__"):
        obj = obj.__func__
    return obj


def _callable_entry(obj):
    """Return the underlying function/method executed when `obj` is called."""
    cur = _unwrap_callable(obj)
    if cur is None:
        return None
    if not inspect.isroutine(cur) and not isinstance(cur, type) and callable(cur):
        return _unwrap_callable(getattr(type(cur), "__call__", None))
    return cur


def _is_trusted_wrapper(obj) -> bool:
    entry = _unwrap_callable(obj)
    # Check __globals__["__name__"] first because @functools.wraps overwrites __module__.
    defining_mod = ""
    if entry is not None:
        globs = getattr(entry, "__globals__", None)
        if isinstance(globs, dict):
            defining_mod = globs.get("__name__", "") or ""
    mod = defining_mod or getattr(obj, "__module__", "") or ""
    return any(mod == prefix or mod.startswith(prefix + ".") for prefix in TRUSTED_WRAPPER_MODULES)


def _iter_callable_layers(obj, *, tree: Path | None = None):
    """Traverse a callable, its __wrapped__ chain, callable-object attributes, and wrapper closures."""
    queue = [obj]
    seen = set()
    while queue:
        raw = queue.pop(0)
        if raw is None or id(raw) in seen:
            continue
        seen.add(id(raw))
        yield raw

        unwrapped = _unwrap_callable(raw)
        if unwrapped is not raw and unwrapped is not None and id(unwrapped) not in seen:
            queue.append(unwrapped)

        wrapped_attr = getattr(raw, "__wrapped__", None)
        if wrapped_attr is not None and id(wrapped_attr) not in seen:
            queue.append(wrapped_attr)
        if unwrapped is not None:
            inner_wrapped = getattr(unwrapped, "__wrapped__", None)
            if inner_wrapped is not None and id(inner_wrapped) not in seen:
                queue.append(inner_wrapped)

        # functools.partial wraps .func directly.
        if isinstance(raw, functools.partial):
            if id(raw.func) not in seen:
                queue.append(raw.func)
            continue

        # Callable-class decorator instances carry __call__ and typically store the wrapped target.
        if not inspect.isroutine(raw) and not isinstance(raw, type) and callable(raw):
            call_fn = _unwrap_callable(getattr(type(raw), "__call__", None))
            if call_fn is not None and id(call_fn) not in seen:
                queue.append(call_fn)
            init_fn = _unwrap_callable(getattr(type(raw), "__init__", None))
            if init_fn is not None and init_fn is not object.__init__ and id(init_fn) not in seen:
                queue.append(init_fn)
            attr_values = []
            try:
                attr_values.extend(vars(raw).values())
            except TypeError:
                pass
            for slot_owner in type(raw).__mro__:
                slots = slot_owner.__dict__.get("__slots__", ())
                if isinstance(slots, str):
                    slots = (slots,)
                for slot in slots:
                    try:
                        attr_values.append(getattr(raw, slot))
                    except AttributeError:
                        pass
            for val in attr_values:
                if callable(val) and not isinstance(val, type) and id(val) not in seen:
                    queue.append(val)

        # Follow callable closure cells on project-local wrapper functions only
        # (trusted stdlib wrappers like unittest.mock.patch expose __wrapped__
        # directly, while their closures may hold patched C builtins).
        target = unwrapped if unwrapped is not None else raw
        closure = getattr(target, "__closure__", None)
        if closure and not _is_trusted_wrapper(target):
            src = _safe_getsourcefile(target)
            if tree is not None and src is not None and _is_project_source(Path(src), tree):
                for cell in closure:
                    try:
                        val = cell.cell_contents
                    except ValueError:
                        continue
                    if callable(val) and not isinstance(val, type) and id(val) not in seen:
                        queue.append(val)


def _target_names(target) -> set[str]:
    if isinstance(target, ast.Name):
        return {target.id}
    if isinstance(target, (ast.Tuple, ast.List)):
        out = set()
        for elt in target.elts:
            out.update(_target_names(elt))
        return out
    if isinstance(target, ast.Starred):
        return _target_names(target.value)
    return set()


def _stmt_bound_names(stmt) -> set[str]:
    """Collect every name bound or deleted by `stmt`, including inside compound blocks."""
    if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return {stmt.name}
    if isinstance(stmt, ast.Assign):
        names = set()
        for target in stmt.targets:
            names.update(_target_names(target))
        return names
    if isinstance(stmt, ast.AnnAssign):
        return _target_names(stmt.target)
    if isinstance(stmt, ast.AugAssign):
        return _target_names(stmt.target)
    if isinstance(stmt, ast.Delete):
        names = set()
        for target in stmt.targets:
            names.update(_target_names(target))
        return names
    if isinstance(stmt, (ast.Import, ast.ImportFrom)):
        return {alias.asname or alias.name.split(".")[0] for alias in stmt.names if alias.name != "*"}
    if isinstance(stmt, ast.If):
        names = set()
        for child in (*stmt.body, *stmt.orelse):
            names.update(_stmt_bound_names(child))
        return names
    if isinstance(stmt, (ast.With, ast.AsyncWith)):
        names = set()
        for item in stmt.items:
            if item.optional_vars is not None:
                names.update(_target_names(item.optional_vars))
        for child in stmt.body:
            names.update(_stmt_bound_names(child))
        return names
    if isinstance(stmt, (ast.For, ast.AsyncFor)):
        names = _target_names(stmt.target)
        for child in (*stmt.body, *stmt.orelse):
            names.update(_stmt_bound_names(child))
        return names
    if isinstance(stmt, ast.While):
        names = set()
        for child in (*stmt.body, *stmt.orelse):
            names.update(_stmt_bound_names(child))
        return names
    if isinstance(stmt, (ast.Try, getattr(ast, "TryStar", ast.Try))):
        names = set()
        for child in (*stmt.body, *stmt.orelse, *stmt.finalbody):
            names.update(_stmt_bound_names(child))
        for handler in stmt.handlers:
            if handler.name:
                names.add(handler.name)
            for child in handler.body:
                names.update(_stmt_bound_names(child))
        return names
    if hasattr(ast, "Match") and isinstance(stmt, ast.Match):
        names = set()
        for case in stmt.cases:
            for child in case.body:
                names.update(_stmt_bound_names(child))
        return names
    return set()


def _parse_markers(path: Path, tree: Path, source: str):
    lines = source.splitlines()
    markers = {}
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type != tokenize.COMMENT or not MARKER_CANDIDATE.match(token.string):
            continue
        lineno, col = token.start
        where = f"{path.relative_to(tree)}:{lineno}"
        matched = MARKER.fullmatch(token.string.rstrip())
        if matched is None or int(matched[1]) not in ISSUES:
            raise ValueError(f"{where}: invalid acceptance floor marker")
        if lines[lineno - 1][:col].strip():
            raise ValueError(f"{where}: marker is not immediately before a collected unittest method")
        markers[(lineno, col)] = (int(matched[1]), matched[2], where)
    return markers


def _claim_stack(markers, start_line: int, col: int, claimed: set):
    found = []
    line = start_line
    while (line, col) in markers and (line, col) not in claimed:
        found.append((line, markers[(line, col)]))
        claimed.add((line, col))
        line -= 1
    found.reverse()
    return found


def _marked_methods(path: Path, tree: Path, source: str):
    markers = _parse_markers(path, tree, source)
    if not markers:
        return []
    module_ast = ast.parse(source, filename=str(path))
    claimed = set()
    marked = []
    top_stmts = module_ast.body
    for cls_idx, cls in enumerate(top_stmts):
        if not isinstance(cls, ast.ClassDef):
            continue
        cls_shadowed = any(
            cls.name in _stmt_bound_names(later)
            for later in top_stmts[cls_idx + 1:]
        )
        body = cls.body
        for method_idx, method in enumerate(body):
            if not isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if not method.name.startswith(TEST_PREFIX):
                continue
            attached = []
            if method.decorator_list:
                attached.extend(
                    _claim_stack(markers, method.decorator_list[0].lineno - 1, method.col_offset, claimed)
                )
            attached.extend(
                _claim_stack(markers, method.lineno - 1, method.col_offset, claimed)
            )
            if not attached:
                continue
            attached.sort(key=lambda item: item[0])
            method_shadowed = any(
                method.name in _stmt_bound_names(later)
                for later in body[method_idx + 1:]
            )
            marked.append((
                cls,
                cls_shadowed,
                method,
                method_shadowed,
                [item[1] for item in attached],
            ))
    unclaimed = sorted(set(markers) - claimed)
    if unclaimed:
        _, _, where = markers[unclaimed[0]]
        raise ValueError(f"{where}: marker is not immediately before a collected unittest method")
    return marked


@contextlib.contextmanager
def _import_context(tree: Path):
    tree_resolved = tree.resolve()
    tests_resolved = (tree_resolved / "packages" / "spine" / "tests").resolve()
    tree_str = str(tree_resolved)
    tests_str = str(tests_resolved)
    old_path = sys.path[:]
    stashed = {}
    for name in list(sys.modules):
        if name == "packages" or name.startswith("packages."):
            mod = sys.modules[name]
            mod_file = getattr(mod, "__file__", None)
            mod_paths = list(getattr(mod, "__path__", []) or [])
            inside = False
            if mod_file and _is_within(Path(mod_file), tree_resolved):
                inside = True
            elif mod_paths and all(_is_within(Path(p), tree_resolved) for p in mod_paths):
                inside = True
            if not inside:
                stashed[name] = sys.modules.pop(name)
    pre_modules = set(sys.modules)
    sys.path = [tree_str, tests_str] + [p for p in old_path if p not in (tree_str, tests_str)]
    importlib.invalidate_caches()
    try:
        yield
    finally:
        sys.path[:] = old_path
        for name in list(sys.modules):
            if name not in pre_modules:
                sys.modules.pop(name, None)
        if stashed:
            sys.modules.update(stashed)
        importlib.invalidate_caches()


def _collected_pairs(suite):
    pairs = set()
    stack = [suite]
    while stack:
        item = stack.pop()
        if isinstance(item, unittest.TestSuite):
            stack.extend(item)
        elif isinstance(item, unittest.TestCase):
            pairs.add((item.__class__, item._testMethodName))
    return pairs


def _has_runtime_skip(obj, *, tree: Path | None = None) -> bool:
    for cur in _iter_callable_layers(obj, tree=tree):
        if getattr(cur, "__unittest_skip__", False) or getattr(cur, "__unittest_expecting_failure__", False):
            return True
    return False


class _FileAstCache:
    def __init__(self, tree: Path):
        self.tree = tree.resolve()
        self._funcs = {}
        self._classes = {}
        self._modules = {}

    def _load(self, path: Path):
        resolved = path.resolve()
        if resolved in self._funcs:
            return
        funcs = {}
        classes = {}
        parsed = None
        try:
            source = resolved.read_text(encoding="utf-8")
            parsed = ast.parse(source, filename=str(resolved))
        except (OSError, SyntaxError):
            self._funcs[resolved] = funcs
            self._classes[resolved] = classes
            self._modules[resolved] = None
            return
        for node in ast.walk(parsed):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                funcs.setdefault((node.lineno, node.name), []).append(node)
                if node.decorator_list:
                    funcs.setdefault((node.decorator_list[0].lineno, node.name), []).append(node)
            elif isinstance(node, ast.Lambda):
                funcs.setdefault((node.lineno, "<lambda>"), []).append(node)
            elif isinstance(node, ast.ClassDef):
                classes[(node.lineno, node.name)] = node
                if node.decorator_list:
                    classes[(node.decorator_list[0].lineno, node.name)] = node
        self._funcs[resolved] = funcs
        self._classes[resolved] = classes
        self._modules[resolved] = parsed

    def function_nodes(self, func) -> list[ast.AST]:
        func = _callable_entry(func)
        code = getattr(func, "__code__", None)
        if code is None:
            return []
        source_file = _safe_getsourcefile(func) or code.co_filename
        if not source_file:
            return []
        path = Path(source_file)
        if not path.is_file() or not _is_project_source(path, self.tree):
            return []
        resolved = path.resolve()
        self._load(resolved)
        return list(self._funcs[resolved].get((code.co_firstlineno, code.co_name), ()))

    def class_node(self, cls_obj):
        source_file = _safe_getsourcefile(cls_obj)
        if not source_file:
            return None
        try:
            _, lineno = inspect.getsourcelines(cls_obj)
        except (OSError, TypeError):
            return None
        path = Path(source_file)
        if not path.is_file() or not _is_project_source(path, self.tree):
            return None
        resolved = path.resolve()
        self._load(resolved)
        return self._classes[resolved].get((lineno, cls_obj.__name__))

    def module_ast(self, mod):
        source_file = _safe_getsourcefile(mod) or getattr(mod, "__file__", None)
        if not source_file:
            return None
        path = Path(source_file)
        if not path.is_file() or not _is_project_source(path, self.tree):
            return None
        resolved = path.resolve()
        self._load(resolved)
        return self._modules.get(resolved)


def _local_imports(node):
    bindings = {}
    for child in ast.walk(node):
        if isinstance(child, ast.Import):
            for alias in child.names:
                if alias.name == "unittest":
                    bindings[alias.asname or "unittest"] = unittest
                elif alias.name == "unittest.case":
                    bindings[alias.asname or "unittest.case"] = unittest.case
                elif alias.name in sys.modules:
                    bindings[alias.asname or alias.name.split(".")[0]] = sys.modules[alias.name]
        elif isinstance(child, ast.ImportFrom) and child.module:
            mod = None
            if child.module == "unittest":
                mod = unittest
            elif child.module == "unittest.case":
                mod = unittest.case
            elif child.module in sys.modules:
                mod = sys.modules[child.module]
            if mod is not None:
                for alias in child.names:
                    if alias.name != "*" and hasattr(mod, alias.name):
                        bindings[alias.asname or alias.name] = getattr(mod, alias.name)
    return bindings


def _fn_param_names(fn_node) -> tuple[str, ...]:
    args = fn_node.args
    names = [a.arg for a in (*args.posonlyargs, *args.args, *args.kwonlyargs)]
    if args.vararg:
        names.append(args.vararg.arg)
    if args.kwarg:
        names.append(args.kwarg.arg)
    return tuple(names)


def _resolve_expr(
    node,
    env,
    cls_obj=None,
    owner_cls=None,
    local_env=None,
    receiver_names=(),
    local_types=None,
):
    if isinstance(node, ast.Name):
        if local_env and node.id in local_env:
            return local_env[node.id]
        if node.id in env:
            return env[node.id]
        return getattr(builtins, node.id, None)
    if isinstance(node, ast.Attribute):
        if isinstance(node.value, ast.Name):
            if local_types and node.value.id in local_types:
                return getattr(local_types[node.value.id], node.attr, None)
            if cls_obj is not None and node.value.id in receiver_names:
                found = getattr(cls_obj, node.attr, None)
                if found is not None:
                    return found
        if (
            isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Name)
            and node.value.func.id == "super"
            and cls_obj is not None
        ):
            mro = cls_obj.__mro__
            start = 1
            if owner_cls is not None and owner_cls in mro:
                start = mro.index(owner_cls) + 1
            for base in mro[start:]:
                if node.attr in base.__dict__:
                    return getattr(base, node.attr)
            return None
        # Handle direct instantiation calls: `Gate().check(...)`
        if isinstance(node.value, ast.Call):
            ctor = _resolve_expr(
                node.value.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                local_env=local_env, receiver_names=receiver_names, local_types=local_types,
            )
            if isinstance(ctor, type):
                return getattr(ctor, node.attr, None)
        base = _resolve_expr(
            node.value, env, cls_obj=cls_obj, owner_cls=owner_cls,
            local_env=local_env, receiver_names=receiver_names, local_types=local_types,
        )
        if base is not None:
            return getattr(base, node.attr, None)
    return None


def _is_skip_exception(obj) -> bool:
    if isinstance(obj, unittest.SkipTest):
        return True
    return isinstance(obj, type) and issubclass(obj, unittest.SkipTest)


def _is_skip_callable(obj) -> bool:
    cur = _unwrap_callable(obj)
    return cur in SKIP_CALLABLES


def _may_return_skip_exception(func_obj, cls_obj, cache: _FileAstCache, seen_ret: set) -> bool:
    """Return True (fail-closed) if `func_obj` can return a SkipTest class/instance or is unreadable."""
    entry = _callable_entry(func_obj)
    if entry is None:
        return True
    code = getattr(entry, "__code__", None)
    if code is None:
        return True
    key = (id(code), id(cls_obj))
    if key in seen_ret:
        return False
    seen_ret.add(key)
    nodes = cache.function_nodes(entry)
    if not nodes:
        return True
    env = getattr(entry, "__globals__", {})
    for fn_node in nodes:
        local_env = _local_imports(fn_node)
        param_names = _fn_param_names(fn_node)
        skip_exc_vars = _collect_local_skip_exceptions(fn_node, env, cls_obj, None, local_env, param_names, cache, seen_ret)
        exprs = [fn_node.body] if isinstance(fn_node, ast.Lambda) else [
            n.value for n in ast.walk(fn_node) if isinstance(n, ast.Return) and n.value is not None
        ]
        for expr in exprs:
            target = expr.func if isinstance(expr, ast.Call) else expr
            if named(target) == "SkipTest":
                return True
            if isinstance(target, ast.Name) and target.id in skip_exc_vars:
                return True
            resolved = _resolve_expr(target, env, cls_obj=cls_obj, local_env=local_env, receiver_names=param_names)
            if _is_skip_exception(resolved):
                return True
            if isinstance(expr, ast.Call) and resolved is not None and not isinstance(resolved, type):
                if _may_return_skip_exception(resolved, cls_obj, cache, seen_ret):
                    return True
            if resolved is None:
                return True
    return False


def _collect_local_skip_exceptions(
    fn_node, env, cls_obj, owner_cls, local_env, receiver_names, cache: _FileAstCache, seen_ret: set
) -> set[str]:
    """Fixed-point collection of local names bound to SkipTest, subclasses, or SkipTest factories."""
    skip_vars = set()
    changed = True
    while changed:
        changed = False
        for node in ast.walk(fn_node):
            if isinstance(node, ast.ClassDef):
                if node.name in skip_vars:
                    continue
                for base in node.bases:
                    if named(base) == "SkipTest" or (isinstance(base, ast.Name) and base.id in skip_vars):
                        skip_vars.add(node.name)
                        changed = True
                        break
                    resolved = _resolve_expr(
                        base, env, cls_obj=cls_obj, owner_cls=owner_cls,
                        local_env=local_env, receiver_names=receiver_names,
                    )
                    if _is_skip_exception(resolved):
                        skip_vars.add(node.name)
                        changed = True
                        break
            elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                val = node.value
                if val is None:
                    continue
                targets = (
                    _target_names(node.target)
                    if isinstance(node, ast.AnnAssign)
                    else {n for t in node.targets for n in _target_names(t)}
                )
                if not targets or targets <= skip_vars:
                    continue
                val_target = val.func if isinstance(val, ast.Call) else val
                is_skip = (
                    named(val_target) == "SkipTest"
                    or (isinstance(val_target, ast.Name) and val_target.id in skip_vars)
                )
                if not is_skip:
                    resolved = _resolve_expr(
                        val_target, env, cls_obj=cls_obj, owner_cls=owner_cls,
                        local_env=local_env, receiver_names=receiver_names,
                    )
                    if _is_skip_exception(resolved):
                        is_skip = True
                    elif isinstance(val, ast.Call) and resolved is not None and not isinstance(resolved, type):
                        # Only probe project-local factories for returning SkipTest.
                        src = _safe_getsourcefile(_callable_entry(resolved))
                        if src is not None and _is_project_source(Path(src), cache.tree):
                            if _may_return_skip_exception(resolved, cls_obj, cache, seen_ret):
                                is_skip = True
                if is_skip:
                    skip_vars.update(targets)
                    changed = True
    return skip_vars


def _collect_local_skip_callables(fn_node, env, cls_obj, owner_cls, local_env, receiver_names) -> set[str]:
    """Fixed-point collection of local names bound to skipTest (or aliases thereof)."""
    skip_calls = set()
    changed = True
    while changed:
        changed = False
        for node in ast.walk(fn_node):
            if not isinstance(node, (ast.Assign, ast.AnnAssign)) or node.value is None:
                continue
            targets = (
                _target_names(node.target)
                if isinstance(node, ast.AnnAssign)
                else {n for t in node.targets for n in _target_names(t)}
            )
            if not targets or targets <= skip_calls:
                continue
            val = node.value
            is_skip_call = (
                (isinstance(val, ast.Attribute) and val.attr == "skipTest")
                or (isinstance(val, ast.Name) and val.id in skip_calls)
            )
            if not is_skip_call:
                resolved = _resolve_expr(
                    val, env, cls_obj=cls_obj, owner_cls=owner_cls,
                    local_env=local_env, receiver_names=receiver_names,
                )
                if _is_skip_callable(resolved):
                    is_skip_call = True
            if is_skip_call:
                skip_calls.update(targets)
                changed = True
    return skip_calls


def _collect_local_types(fn_node, env, cls_obj, owner_cls, local_env, receiver_names) -> dict[str, type]:
    """Track `x = SomeClass(...)` local bindings so `x.method(...)` can be traced."""
    local_types = {}
    for node in ast.walk(fn_node):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            resolved = _resolve_expr(
                node.value.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                local_env=local_env, receiver_names=receiver_names,
            )
            if isinstance(resolved, type):
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        local_types[t.id] = resolved
        elif isinstance(node, ast.AnnAssign) and isinstance(node.value, ast.Call) and isinstance(node.target, ast.Name):
            resolved = _resolve_expr(
                node.value.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                local_env=local_env, receiver_names=receiver_names,
            )
            if isinstance(resolved, type):
                local_types[node.target.id] = resolved
    return local_types


def _return_classes_of(func_obj, cls_obj, cache: _FileAstCache) -> list[type]:
    """Return concrete classes constructed and returned by a project-local factory function."""
    classes = []
    entry = _callable_entry(func_obj)
    if entry is None:
        return classes
    env = getattr(entry, "__globals__", {})
    for fn_node in cache.function_nodes(entry):
        local_env = _local_imports(fn_node)
        exprs = [fn_node.body] if isinstance(fn_node, ast.Lambda) else [
            n.value for n in ast.walk(fn_node) if isinstance(n, ast.Return) and n.value is not None
        ]
        for expr in exprs:
            if isinstance(expr, ast.Call):
                resolved = _resolve_expr(expr.func, env, cls_obj=cls_obj, local_env=local_env)
                if isinstance(resolved, type):
                    classes.append(resolved)
    return classes


def _closure_env(func_obj) -> dict:
    entry = _callable_entry(func_obj)
    if entry is None:
        return {}
    code = getattr(entry, "__code__", None)
    closure = getattr(entry, "__closure__", None)
    if code is None or not closure:
        return {}
    out = {}
    for name, cell in zip(code.co_freevars, closure):
        try:
            out[name] = cell.cell_contents
        except ValueError:
            continue
    return out


def _inspect_ast_node_for_skips(
    fn_node,
    env,
    cls_obj,
    owner_cls,
    cache: _FileAstCache,
    visited: set,
    *,
    check_skip_decorators: bool = False,
    closure_env: dict | None = None,
) -> bool:
    local_env = dict(closure_env) if closure_env else {}
    local_env.update(_local_imports(fn_node))
    param_names = _fn_param_names(fn_node)
    seen_ret = set()
    skip_exc_vars = _collect_local_skip_exceptions(
        fn_node, env, cls_obj, owner_cls, local_env, param_names, cache, seen_ret,
    )
    skip_call_vars = _collect_local_skip_callables(
        fn_node, env, cls_obj, owner_cls, local_env, param_names,
    )
    local_types = _collect_local_types(
        fn_node, env, cls_obj, owner_cls, local_env, param_names,
    )
    except_vars = {
        n.name for n in ast.walk(fn_node)
        if isinstance(n, ast.ExceptHandler) and n.name
    }
    caught_containers = set()
    for n in ast.walk(fn_node):
        if (
            isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and n.func.attr in {"append", "put", "add"}
            and isinstance(n.func.value, ast.Name)
            and any(isinstance(arg, ast.Name) and arg.id in except_vars for arg in n.args)
        ):
            caught_containers.add(n.func.value.id)
    for n in ast.walk(fn_node):
        if isinstance(n, ast.Assign):
            val = n.value
            if (
                (isinstance(val, ast.Name) and val.id in caught_containers)
                or (isinstance(val, ast.Subscript) and isinstance(val.value, ast.Name) and val.value.id in caught_containers)
            ):
                for t in n.targets:
                    except_vars.update(_target_names(t))
    # Track local variables whose EVERY assignment is provably None, a caught
    # non-SkipTest exception, or a concrete non-SkipTest exception class.
    var_rhs: dict[str, list[ast.AST]] = {}
    for n in ast.walk(fn_node):
        if isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name):
                    var_rhs.setdefault(t.id, []).append(n.value)
        elif isinstance(n, ast.AnnAssign) and n.value is not None and isinstance(n.target, ast.Name):
            var_rhs.setdefault(n.target.id, []).append(n.value)
    safe_exc_vars = set(except_vars) - skip_exc_vars
    changed = True
    while changed:
        changed = False
        for var_name, exprs in var_rhs.items():
            if var_name in safe_exc_vars or var_name in skip_exc_vars:
                continue
            all_safe = True
            for expr in exprs:
                if isinstance(expr, ast.Constant) and expr.value is None:
                    continue
                if isinstance(expr, ast.Name) and expr.id in safe_exc_vars:
                    continue
                if isinstance(expr, ast.Call):
                    res = _resolve_expr(
                        expr.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                        local_env=local_env, receiver_names=param_names, local_types=local_types,
                    )
                    if isinstance(res, type) and issubclass(res, BaseException) and not issubclass(res, unittest.SkipTest):
                        continue
                all_safe = False
                break
            if all_safe:
                safe_exc_vars.add(var_name)
                changed = True
    local_nested_funcs = {}
    for child in ast.walk(fn_node):
        if child is fn_node:
            continue
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
            local_nested_funcs.setdefault(child.name, []).append(child)
        elif isinstance(child, ast.Assign) and isinstance(child.value, ast.Lambda):
            for t in child.targets:
                if isinstance(t, ast.Name):
                    local_nested_funcs.setdefault(t.id, []).append(child.value)
        elif isinstance(child, ast.AnnAssign) and isinstance(child.value, ast.Lambda) and isinstance(child.target, ast.Name):
            local_nested_funcs.setdefault(child.target.id, []).append(child.value)

    for node in ast.walk(fn_node):
        # Direct mutation of unittest skip flags (e.g., fn.__unittest_skip__ = True).
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Attribute) and t.attr in SKIP_ATTRS:
                    return True

        if isinstance(node, ast.Raise) and node.exc is not None:
            exc = node.exc
            exc_target = exc.func if isinstance(exc, ast.Call) else exc
            if named(exc_target) == "SkipTest":
                return True
            if isinstance(exc_target, ast.Name) and exc_target.id in skip_exc_vars:
                return True
            if isinstance(exc, ast.Call) and isinstance(exc.func, ast.Name) and exc.func.id in local_nested_funcs:
                # Local factory function raising/returning exception.
                for nested in local_nested_funcs[exc.func.id]:
                    nested_exprs = [nested.body] if isinstance(nested, ast.Lambda) else [
                        n.value for n in ast.walk(nested) if isinstance(n, ast.Return) and n.value is not None
                    ]
                    for ret_expr in nested_exprs:
                        rt = ret_expr.func if isinstance(ret_expr, ast.Call) else ret_expr
                        if named(rt) == "SkipTest" or (isinstance(rt, ast.Name) and rt.id in skip_exc_vars):
                            return True
                        r_res = _resolve_expr(
                            rt, env, cls_obj=cls_obj, owner_cls=owner_cls,
                            local_env=local_env, receiver_names=param_names, local_types=local_types,
                        )
                        if _is_skip_exception(r_res) or r_res is None:
                            return True
            resolved = _resolve_expr(
                exc_target, env, cls_obj=cls_obj, owner_cls=owner_cls,
                local_env=local_env, receiver_names=param_names, local_types=local_types,
            )
            if _is_skip_exception(resolved):
                return True
            if isinstance(exc, ast.Call) and resolved is not None and not isinstance(resolved, type):
                if _may_return_skip_exception(resolved, cls_obj, cache, seen_ret):
                    return True
            if resolved is None and not (isinstance(exc_target, ast.Name) and exc_target.id in safe_exc_vars):
                is_caught_reraise = (
                    isinstance(exc_target, ast.Subscript)
                    and isinstance(exc_target.value, ast.Name)
                    and exc_target.value.id in caught_containers
                )
                if not is_caught_reraise and not (isinstance(exc_target, ast.Name) and exc_target.id in param_names):
                    return True

        if isinstance(node, ast.Call):
            if named(node.func) == "skipTest":
                return True
            if isinstance(node.func, ast.Name) and node.func.id in skip_call_vars:
                return True
            # Fail closed on dynamic dispatch: eval(), exec(), getattr(...)()
            if isinstance(node.func, ast.Name) and node.func.id in {"eval", "exec"}:
                return True
            if isinstance(node.func, ast.Call) and named(node.func.func) == "getattr":
                return True
            # setattr(x, "__unittest_skip__", ...)
            if named(node.func) == "setattr" and len(node.args) >= 2:
                attr_arg = node.args[1]
                if isinstance(attr_arg, ast.Constant) and attr_arg.value in SKIP_ATTRS:
                    return True
            if check_skip_decorators and named(node.func) in SKIP_NAMES:
                return True

            # Nested local helper call (`helper()` or `gate_lambda()`).
            if isinstance(node.func, ast.Name) and node.func.id in local_nested_funcs:
                for nested in local_nested_funcs[node.func.id]:
                    if _inspect_ast_node_for_skips(
                        nested, env, cls_obj, owner_cls, cache, visited,
                        check_skip_decorators=check_skip_decorators,
                    ):
                        return True

            callee = _resolve_expr(
                node.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                local_env=local_env, receiver_names=param_names, local_types=local_types,
            )
            if _is_skip_callable(callee):
                return True
            if check_skip_decorators and callee in SKIP_DECORATORS:
                return True

            # Cleanup callbacks registered via addCleanup / addClassCleanup / addModuleCleanup.
            if named(node.func) in CLEANUP_METHODS and node.args:
                cb_arg = node.args[0]
                if isinstance(cb_arg, ast.Name) and cb_arg.id in skip_call_vars:
                    return True
                if isinstance(cb_arg, ast.Attribute) and cb_arg.attr == "skipTest":
                    return True
                if isinstance(cb_arg, ast.Lambda):
                    if _inspect_ast_node_for_skips(
                        cb_arg, env, cls_obj, owner_cls, cache, visited,
                        check_skip_decorators=check_skip_decorators,
                    ):
                        return True
                cb = _resolve_expr(
                    cb_arg, env, cls_obj=cls_obj, owner_cls=owner_cls,
                    local_env=local_env, receiver_names=param_names, local_types=local_types,
                )
                if _is_skip_callable(cb):
                    return True
                if cb is not None and _body_or_callees_skip(
                    cb, cls_obj, cache, visited, check_skip_decorators=check_skip_decorators
                ):
                    return True

            # Direct callable-object constructor invocation: `Gate()(self)` or `Gate().check(self)`
            if isinstance(node.func, ast.Call):
                ctor = _resolve_expr(
                    node.func.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                    local_env=local_env, receiver_names=param_names, local_types=local_types,
                )
                if isinstance(ctor, type):
                    for attr in ("__init__", "__call__"):
                        method = getattr(ctor, attr, None)
                        if method is not None and _body_or_callees_skip(
                            method, cls_obj, cache, visited, check_skip_decorators=check_skip_decorators
                        ):
                            return True
            if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Call):
                ctor = _resolve_expr(
                    node.func.value.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                    local_env=local_env, receiver_names=param_names, local_types=local_types,
                )
                if isinstance(ctor, type):
                    init_fn = getattr(ctor, "__init__", None)
                    if init_fn is not None and _body_or_callees_skip(
                        init_fn, cls_obj, cache, visited, check_skip_decorators=check_skip_decorators
                    ):
                        return True
                elif ctor is not None:
                    for ret_cls in _return_classes_of(ctor, cls_obj, cache):
                        ret_method = getattr(ret_cls, node.func.attr, None)
                        if ret_method is not None and _body_or_callees_skip(
                            ret_method, cls_obj, cache, visited, check_skip_decorators=check_skip_decorators
                        ):
                            return True

            if callee is not None:
                if isinstance(callee, type):
                    init_fn = getattr(callee, "__init__", None)
                    if init_fn is not None and init_fn is not object.__init__:
                        if _body_or_callees_skip(
                            init_fn, cls_obj, cache, visited, check_skip_decorators=check_skip_decorators
                        ):
                            return True
                else:
                    for layer in _iter_callable_layers(callee, tree=cache.tree):
                        if _body_or_callees_skip(
                            layer, cls_obj, cache, visited, check_skip_decorators=check_skip_decorators
                        ):
                            return True
            else:
                # Fail closed if an unresolved callable inside a TestCase method is
                # explicitly handed the TestCase receiver (`self`/`cls`/renamed arg 0).
                if (
                    owner_cls is not None
                    and param_names
                    and any(
                        isinstance(arg, ast.Name) and arg.id == param_names[0]
                        for arg in node.args
                    )
                    and not (isinstance(node.func, ast.Name) and node.func.id in local_nested_funcs)
                ):
                    return True
    return False


def _body_or_callees_skip(
    func_obj, cls_obj, cache: _FileAstCache, visited: set, *, check_skip_decorators: bool = False
) -> bool:
    entry = _callable_entry(func_obj)
    if entry is None:
        return False
    if _is_skip_callable(entry):
        return True
    if check_skip_decorators and entry in SKIP_DECORATORS:
        return True
    code = getattr(entry, "__code__", None)
    if code is None:
        return False
    key = (id(code), id(cls_obj), check_skip_decorators)
    if key in visited:
        return False
    visited.add(key)

    fn_nodes = cache.function_nodes(entry)
    if not fn_nodes:
        return False

    env = getattr(entry, "__globals__", {})
    closure_bindings = _closure_env(entry)
    owner_cls = None
    if cls_obj is not None:
        for base in cls_obj.__mro__:
            raw = base.__dict__.get(code.co_name)
            if raw is not None and _unwrap_callable(raw) is entry:
                owner_cls = base
                break

    for fn_node in fn_nodes:
        if _inspect_ast_node_for_skips(
            fn_node, env, cls_obj, owner_cls, cache, visited,
            check_skip_decorators=check_skip_decorators,
            closure_env=closure_bindings,
        ):
            return True
    return False


def _module_binding_is_skip_decorator(name: str, mod, cache: _FileAstCache, seen_names: set) -> bool:
    """Check if a module-level name was bound via a skip decorator call (e.g., `maybe = skipIf(False, ...)`)."""
    if name in seen_names:
        return False
    seen_names.add(name)
    mod_ast = cache.module_ast(mod)
    if mod_ast is None:
        return False
    mod_env = vars(mod)
    for stmt in ast.walk(mod_ast):
        if isinstance(stmt, ast.Assign):
            targets = {n for t in stmt.targets for n in _target_names(t)}
            if name not in targets:
                continue
            val = stmt.value
        elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
            if name not in _target_names(stmt.target):
                continue
            val = stmt.value
        else:
            continue
        if named(val) in SKIP_NAMES:
            return True
        target = val.func if isinstance(val, ast.Call) else val
        resolved = _resolve_expr(target, mod_env)
        if resolved in SKIP_DECORATORS:
            return True
        if isinstance(target, ast.Name) and _module_binding_is_skip_decorator(target.id, mod, cache, seen_names):
            return True
    return False


def _decorator_skips_or_unreadable(decorator, mod, cls_obj, cache: _FileAstCache, visited: set) -> bool:
    """Return True if a decorator is a skip/expectedFailure decorator, wraps one, or is unreadable."""
    mod_env = vars(mod) if mod is not None else {}
    if named(decorator) in SKIP_NAMES:
        return True
    target = decorator.func if isinstance(decorator, ast.Call) else decorator
    if isinstance(target, ast.Lambda):
        if _inspect_ast_node_for_skips(
            target, mod_env, cls_obj, None, cache, visited, check_skip_decorators=True
        ):
            return True
        return False
    if isinstance(target, ast.Name) and mod is not None:
        if _module_binding_is_skip_decorator(target.id, mod, cache, set()):
            return True
    resolved = _resolve_expr(target, mod_env, cls_obj=cls_obj)
    if resolved is None:
        # Unresolved dynamic decorator expression: fail closed.
        return True
    if resolved in SKIP_DECORATORS:
        return True
    if _has_runtime_skip(resolved, tree=cache.tree):
        return True
    if isinstance(resolved, type):
        for attr in ("__init__", "__call__"):
            fn = getattr(resolved, attr, None)
            if fn is not None and _body_or_callees_skip(
                fn, cls_obj, cache, visited, check_skip_decorators=True
            ):
                return True
        return False
    for layer in _iter_callable_layers(resolved, tree=cache.tree):
        if _body_or_callees_skip(layer, cls_obj, cache, visited, check_skip_decorators=True):
            return True
    return False


def _is_readable_or_trusted_layer(layer, tree: Path) -> bool:
    if layer is None or isinstance(layer, type):
        return True
    entry = _callable_entry(layer)
    if entry is None:
        return False
    if entry in STDLIB_NOOP_FIXTURES or _is_trusted_wrapper(entry):
        return True
    mod = getattr(entry, "__module__", "") or ""
    if mod in {"unittest.case", "unittest.async_case"}:
        return True
    code = getattr(entry, "__code__", None)
    if code is None:
        return False
    src = _safe_getsourcefile(entry) or code.co_filename
    if not src:
        return False
    path = Path(src)
    return path.is_file() and _is_project_source(path, tree)


def _has_any_skip(cls_obj, cls_node, method_node, live_fn, mod, cache: _FileAstCache) -> bool:
    if _has_runtime_skip(cls_obj, tree=cache.tree) or _has_runtime_skip(live_fn, tree=cache.tree):
        return True

    visited = set()
    if any(_decorator_skips_or_unreadable(d, mod, cls_obj, cache, visited) for d in cls_node.decorator_list):
        return True
    if any(_decorator_skips_or_unreadable(d, mod, cls_obj, cache, visited) for d in method_node.decorator_list):
        return True

    # Inspect the ENTIRE MRO including cls_obj itself (skipping stdlib bases).
    for base in cls_obj.__mro__:
        if base in (unittest.TestCase, unittest.IsolatedAsyncioTestCase, object):
            continue
        if _has_runtime_skip(base, tree=cache.tree):
            return True
        base_node = cache.class_node(base)
        base_mod = sys.modules.get(base.__module__)
        if base_node is not None and any(
            _decorator_skips_or_unreadable(d, base_mod, cls_obj, cache, visited)
            for d in base_node.decorator_list
        ):
            return True

    # Inspect every layer of the live test callable (including decorators without @wraps).
    for layer in _iter_callable_layers(live_fn, tree=cache.tree):
        if _has_runtime_skip(layer, tree=cache.tree):
            return True
        if not _is_readable_or_trusted_layer(layer, cache.tree):
            return True
        if _body_or_callees_skip(layer, cls_obj, cache, visited):
            return True

    # Inspect every setup and teardown fixture across its full wrapper chain.
    fixtures = [
        getattr(cls_obj, "setUp", None),
        getattr(cls_obj, "setUpClass", None),
        getattr(cls_obj, "tearDown", None),
        getattr(cls_obj, "tearDownClass", None),
        getattr(mod, "setUpModule", None),
        getattr(mod, "tearDownModule", None),
    ]
    if issubclass(cls_obj, unittest.IsolatedAsyncioTestCase):
        fixtures.extend((
            getattr(cls_obj, "asyncSetUp", None),
            getattr(cls_obj, "asyncTearDown", None),
        ))
    for fixture in fixtures:
        if fixture is None:
            continue
        entry = _callable_entry(fixture)
        if entry in STDLIB_NOOP_FIXTURES:
            continue
        for layer in _iter_callable_layers(fixture, tree=cache.tree):
            if _has_runtime_skip(layer, tree=cache.tree):
                return True
            if not _is_readable_or_trusted_layer(layer, cache.tree):
                return True
            if _body_or_callees_skip(layer, cls_obj, cache, visited):
                return True
    return False


def _live_reaches_annotated_method(live_fn, resolved_path: Path, valid_lines: set[int], tree: Path) -> bool:
    """Confirm `live_fn` is or wraps the exact annotated method in `resolved_path`."""
    for layer in _iter_callable_layers(live_fn, tree=tree):
        fn = _unwrap_callable(layer)
        code = getattr(fn, "__code__", None)
        if code is None:
            continue
        src = _safe_getsourcefile(fn)
        if not src:
            continue
        if Path(src).resolve() == resolved_path and code.co_firstlineno in valid_lines:
            return True
    return False


def _is_unexecuted_generator(live_fn, tree: Path) -> bool:
    for layer in _iter_callable_layers(live_fn, tree=tree):
        fn = _callable_entry(layer)
        if fn is None:
            continue
        if inspect.isgeneratorfunction(fn) or inspect.isasyncgenfunction(fn):
            return True
    return False


def _has_overridden_run(cls_obj) -> bool:
    expected = (
        unittest.IsolatedAsyncioTestCase.run
        if issubclass(cls_obj, unittest.IsolatedAsyncioTestCase)
        else unittest.TestCase.run
    )
    return cls_obj.run is not expected


def _concrete_test_classes(cls_obj, method_name: str, collected: set) -> list[type]:
    if not isinstance(cls_obj, type):
        return []
    if issubclass(cls_obj, unittest.TestCase):
        return [cls_obj] if (cls_obj, method_name) in collected else []
    # Mixin class: accept when inherited by one or more collected TestCase subclasses.
    matches = sorted(
        {
            sub_cls
            for sub_cls, name in collected
            if name == method_name and issubclass(sub_cls, cls_obj)
        },
        key=lambda c: c.__qualname__,
    )
    return matches


def test_references(tree):
    tree = Path(tree).resolve()
    directory = tree / "packages" / "spine" / "tests"
    if not directory.is_dir():
        raise ValueError(f"Unittest directory absent: {directory}")
    references = {floor: [] for floor in ISSUES}
    cache = _FileAstCache(tree)
    with _import_context(tree):
        loader = unittest.TestLoader()
        for path in sorted(directory.glob(SUITE_GLOB)):
            source = path.read_text(encoding="utf-8")
            if "acceptance-floor" not in source.lower():
                continue
            marked = _marked_methods(path, tree, source)
            if not marked:
                continue
            try:
                mod = importlib.import_module(f"packages.spine.tests.{path.stem}")
            except Exception as error:
                raise ValueError(f"{path.relative_to(tree)}: failed to import test module: {error}") from error
            collected = _collected_pairs(loader.loadTestsFromModule(mod))
            resolved_path = path.resolve()
            for cls_node, cls_shadowed, method_node, method_shadowed, attached in marked:
                first_where = attached[0][2]
                if cls_shadowed or method_shadowed:
                    raise ValueError(f"{first_where}: a shadowed test method cannot supply an acceptance marker")
                declared_cls = getattr(mod, cls_node.name, None)
                concrete_classes = _concrete_test_classes(declared_cls, method_node.name, collected)
                if not concrete_classes:
                    raise ValueError(f"{first_where}: marker is not immediately before a collected unittest method")
                valid_lines = {method_node.lineno}
                if method_node.decorator_list:
                    valid_lines.add(method_node.decorator_list[0].lineno)
                for cls_obj in concrete_classes:
                    if _has_overridden_run(cls_obj):
                        raise ValueError(
                            f"{first_where}: a skipped test or overridden TestCase.run cannot supply an acceptance marker"
                        )
                    live_fn = getattr(cls_obj, method_node.name, None)
                    if _has_runtime_skip(cls_obj, tree=tree) or _has_runtime_skip(live_fn, tree=tree):
                        raise ValueError(f"{first_where}: a skipped test cannot supply an acceptance marker")
                    if _is_unexecuted_generator(live_fn, tree):
                        raise ValueError(
                            f"{first_where}: a generator test method cannot supply an acceptance marker"
                        )
                    live_entry = _callable_entry(live_fn)
                    if (
                        (inspect.iscoroutinefunction(live_fn) or inspect.iscoroutinefunction(live_entry))
                        and not issubclass(cls_obj, unittest.IsolatedAsyncioTestCase)
                    ):
                        raise ValueError(f"{first_where}: async test method requires unittest.IsolatedAsyncioTestCase")
                    if not _live_reaches_annotated_method(live_fn, resolved_path, valid_lines, tree):
                        raise ValueError(f"{first_where}: a shadowed test method cannot supply an acceptance marker")
                    if _has_any_skip(cls_obj, cls_node, method_node, live_fn, mod, cache):
                        raise ValueError(f"{first_where}: a skipped test cannot supply an acceptance marker")
                seen_on_method = set()
                for floor, kind, where in attached:
                    if (floor, kind) in seen_on_method:
                        raise ValueError(f"{where}: duplicate acceptance floor marker on method")
                    seen_on_method.add((floor, kind))
                    for cls_obj in concrete_classes:
                        references[floor].append((kind, f"{cls_obj.__name__}.{method_node.name}", where))
    return references


def open_issues(path):
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list):
        raise ValueError("Issue snapshot must be a JSON list of number/state objects")
    issues = {}
    for row in rows:
        if not isinstance(row, dict) or type(row.get("number")) is not int:
            raise ValueError("Each issue row must give an integer number")
        number, state = row["number"], row.get("state")
        if number in issues or not isinstance(state, str) or state.lower() not in {"open", "closed"}:
            raise ValueError(f"Issue #{number} has a duplicate or invalid state")
        issues[number] = state.lower()
    missing = sorted(set(ISSUES.values()) - set(issues))
    if missing:
        joined = ", ".join(f"#{number}" for number in missing)
        raise ValueError(f"Issue snapshot is missing tracked issue(s): {joined}")
    return {number for number, state in issues.items() if state == "open"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tree", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--issues", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        references = test_references(args.tree)
        open_numbers = open_issues(args.issues)
    except (OSError, ValueError, SyntaxError, tokenize.TokenError) as error:
        parser.exit(2, f"{error}\n")
    print("Test and issue references only. This command observes no measurements.")
    print(f"Issue map: {SOURCE}")
    print(f"Issue state snapshot: {args.issues}")
    missing = []
    for floor, issue in ISSUES.items():
        refs = references[floor]
        if any(kind == "measurement" for kind, _, _ in refs):
            state = "MEASUREMENT TEST"
        elif issue in open_numbers:
            state = "OPEN ISSUE"
        else:
            state = "MISSING"
            missing.append(floor)
        issue_note = f"  https://github.com/librationhq/platform/issues/{issue}" if issue in open_numbers else ""
        print(f"{f'AC-{floor}':<5} {state}{issue_note}")
        for kind, name, where in refs:
            print(f"      {kind} {name} ({where})")
    return int(bool(missing))


if __name__ == "__main__":
    raise SystemExit(main())
