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
import collections
import contextlib
import functools
import importlib
import inspect
import io
import json
import re
import sys
import tokenize
import types
import unittest
from pathlib import Path
from unittest import mock as _umock

# Published issue map, verified 2026-11-21.
SOURCE = "https://github.com/librationhq/platform/issues/461"
ISSUES = dict(enumerate((576, 587, 588, 589, 577, 581, 590, 591,
                         582, 583, 584, 592, 593, 594, 595, 596), 1))
MARKER_CANDIDATE = re.compile(r"^#\s*acceptance-floor\b", re.IGNORECASE)
MARKER = re.compile(r"# acceptance-floor: AC-([1-9]\d*) (functional|measurement)")
SKIP_NAMES = {"skip", "skipIf", "skipUnless", "expectedFailure"}
SKIP_DECORATORS = tuple(
    item for item in (
        unittest.skip,
        unittest.skipIf,
        unittest.skipUnless,
        unittest.expectedFailure,
        getattr(unittest.case, "_id", None),
    ) if item is not None
)
SKIP_CALLABLES = (unittest.TestCase.skipTest,)
SKIP_ATTRS = {"__unittest_skip__", "__unittest_expecting_failure__"}
CLEANUP_METHODS = {"addCleanup", "addClassCleanup", "addModuleCleanup", "addAsyncCleanup"}
STDLIB_NOOP_FIXTURES = (
    unittest.TestCase.setUp,
    unittest.TestCase.tearDown,
    unittest.TestCase.setUpClass.__func__,
    unittest.TestCase.tearDownClass.__func__,
    unittest.IsolatedAsyncioTestCase.asyncSetUp,
    unittest.IsolatedAsyncioTestCase.asyncTearDown,
)
TRUSTED_WRAPPER_MODULES = ("unittest.mock", "contextlib")
COROUTINE_RUNNER_NAMES = {"run", "run_until_complete"}
PROJECT_SOURCE_DIRS = ("packages", "tools", "road", "evals")
EXCLUDED_PATH_PARTS = frozenset({".venv", "venv", "site-packages", "dist-packages"})
MAX_CALLABLE_LAYERS = 256
TEST_PREFIX = unittest.TestLoader.testMethodPrefix
SUITE_GLOB = "test*.py"


def _in_identity(obj, items) -> bool:
    return any(obj is item for item in items)


def _is_mock(obj) -> bool:
    return isinstance(obj, _umock.Base)


def _static_attr(obj, name: str, default=None):
    if obj is None or _is_mock(obj):
        return default
    try:
        static = inspect.getattr_static(obj, name)
    except AttributeError:
        return default
    if isinstance(static, (types.GetSetDescriptorType, types.MemberDescriptorType)):
        if isinstance(obj, type):
            return default
        try:
            return getattr(obj, name)
        except Exception:
            return default
    return static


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
    if obj is None or _is_mock(obj):
        return None
    try:
        return inspect.getsourcefile(obj)
    except (OSError, TypeError):
        return None


def _unwrap_callable(obj):
    if obj is None or _is_mock(obj):
        return obj
    if isinstance(obj, (classmethod, staticmethod)):
        obj = obj.__func__
    if not isinstance(obj, type):
        func_attr = _static_attr(obj, "__func__", None)
        if func_attr is not None:
            obj = func_attr
    return obj


def _is_callable_instance(obj) -> bool:
    """True for callable class instances, including method descriptors (__get__ + __call__)."""
    if obj is None or isinstance(obj, type) or _is_mock(obj):
        return False
    if inspect.isfunction(obj) or inspect.ismethod(obj) or inspect.isbuiltin(obj):
        return False
    if isinstance(obj, (classmethod, staticmethod, functools.partial, functools.partialmethod)):
        return False
    if type(obj).__module__ == "functools":
        return False
    return callable(obj) and _static_attr(type(obj), "__call__", None) is not None


def _callable_entry(obj):
    """Return the underlying function/method executed when `obj` is called."""
    cur = _unwrap_callable(obj)
    if cur is None or _is_mock(cur):
        return cur
    if isinstance(cur, (functools.partial, functools.partialmethod)):
        return _callable_entry(cur.func)
    if _is_callable_instance(cur):
        return _unwrap_callable(_static_attr(type(cur), "__call__", None))
    return cur


def _defining_module(obj) -> str:
    if obj is None or _is_mock(obj):
        return ""
    entry = _unwrap_callable(obj)
    if entry is not None and not _is_mock(entry):
        globs = _static_attr(entry, "__globals__", None)
        if isinstance(globs, dict):
            mod = globs.get("__name__", "") or ""
            if mod:
                return mod
    type_mod = getattr(type(obj), "__module__", "")
    if isinstance(type_mod, str) and type_mod and type_mod != "builtins":
        return type_mod
    mod = _static_attr(obj, "__module__", "")
    if isinstance(mod, str) and mod:
        return mod
    return type_mod if isinstance(type_mod, str) else ""


def _is_trusted_wrapper(obj) -> bool:
    mod = _defining_module(obj)
    return any(mod == prefix or mod.startswith(prefix + ".") for prefix in TRUSTED_WRAPPER_MODULES)


def _is_stdlib_or_builtin(obj) -> bool:
    if obj is None or _is_mock(obj) or isinstance(obj, (functools.partial, functools.partialmethod)):
        return False
    if _is_skip_callable(obj) or _in_identity(obj, SKIP_DECORATORS):
        return False
    entry = _unwrap_callable(obj)
    if entry is None or _is_mock(entry):
        return False
    if _is_skip_callable(entry) or _in_identity(entry, SKIP_DECORATORS):
        return False
    if inspect.isbuiltin(obj) or inspect.isbuiltin(entry):
        return True
    mod = _defining_module(obj) or _defining_module(entry)
    top = mod.split(".", 1)[0] if mod else ""
    if not top or top not in sys.stdlib_module_names:
        return False
    code = _static_attr(entry, "__code__", None)
    if code is not None and code.co_filename in {"<string>", "<stdin>"}:
        return False
    return True


def _iter_callable_layers(obj, *, tree: Path | None = None, max_nodes: int = MAX_CALLABLE_LAYERS):
    """Traverse a callable, its __wrapped__ chain, partial/partialmethod targets, callable-object attributes, and wrapper closures."""
    queue = collections.deque([obj])
    seen = set()
    while queue:
        raw = queue.popleft()
        if raw is None or id(raw) in seen:
            continue
        seen.add(id(raw))
        if len(seen) > max_nodes:
            raise ValueError("callable wrapper chain exceeded static inspection bound")
        yield raw

        if _is_mock(raw):
            continue

        unwrapped = _unwrap_callable(raw)
        if unwrapped is not raw and unwrapped is not None and id(unwrapped) not in seen:
            queue.append(unwrapped)

        wrapped_attr = _static_attr(raw, "__wrapped__", None)
        if wrapped_attr is not None and id(wrapped_attr) not in seen:
            queue.append(wrapped_attr)
        if unwrapped is not None and not _is_mock(unwrapped):
            inner_wrapped = _static_attr(unwrapped, "__wrapped__", None)
            if inner_wrapped is not None and id(inner_wrapped) not in seen:
                queue.append(inner_wrapped)

        # functools.partial and functools.partialmethod wrap .func directly.
        if isinstance(raw, (functools.partial, functools.partialmethod)):
            if id(raw.func) not in seen:
                queue.append(raw.func)
            continue

        # Callable-class decorator instances (including method descriptors with __get__ + __call__).
        if _is_callable_instance(raw):
            for dunder in ("__call__", "__get__", "__init__"):
                fn = _unwrap_callable(_static_attr(type(raw), dunder, None))
                if fn is not None and fn is not object.__init__ and id(fn) not in seen:
                    queue.append(fn)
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
                    val = _static_attr(raw, slot, _MISSING)
                    if val is not _MISSING:
                        attr_values.append(val)
            for val in attr_values:
                if (
                    (callable(val) or isinstance(val, (functools.partial, functools.partialmethod)))
                    and not isinstance(val, type)
                    and not _is_mock(val)
                    and id(val) not in seen
                ):
                    queue.append(val)

        # Follow callable closure cells on project-local wrapper functions and
        # functools.partialmethod bound _method closures (which do not set __wrapped__).
        target = unwrapped if unwrapped is not None else raw
        if _is_mock(target):
            continue
        closure = _static_attr(target, "__closure__", None)
        if not closure or _is_trusted_wrapper(target):
            continue
        is_functools_unwrapped = (
            _defining_module(target) == "functools"
            and _static_attr(target, "__wrapped__", None) is None
        )
        src = _safe_getsourcefile(target)
        is_project = tree is not None and src is not None and _is_project_source(Path(src), tree)
        if is_project or is_functools_unwrapped:
            for cell in closure:
                try:
                    val = cell.cell_contents
                except ValueError:
                    continue
                if isinstance(val, (functools.partial, functools.partialmethod)):
                    if id(val) not in seen:
                        queue.append(val)
                elif callable(val) and not isinstance(val, type) and not _is_mock(val) and id(val) not in seen:
                    if is_functools_unwrapped or not _is_stdlib_or_builtin(val):
                        queue.append(val)


_MISSING = object()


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
        if _is_mock(cur):
            continue
        if _static_attr(cur, "__unittest_skip__", False) or _static_attr(cur, "__unittest_expecting_failure__", False):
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
        if func is None or _is_mock(func):
            return []
        code = _static_attr(func, "__code__", None)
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


def _fn_param_defaults(fn_node) -> dict[str, ast.AST]:
    """Map parameter name -> default AST expression for positional & kwonly defaults."""
    args = fn_node.args
    pos_params = [a.arg for a in (*args.posonlyargs, *args.args)]
    out = {}
    if args.defaults:
        for pname, default in zip(pos_params[-len(args.defaults):], args.defaults):
            out[pname] = default
    for kw_arg, kw_default in zip(args.kwonlyargs, args.kw_defaults):
        if kw_default is not None:
            out[kw_arg.arg] = kw_default
    return out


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
            explicit_cls = None
            if node.value.args:
                cand = _resolve_expr(
                    node.value.args[0], env, cls_obj=cls_obj, owner_cls=owner_cls,
                    local_env=local_env, receiver_names=receiver_names, local_types=local_types,
                )
                if isinstance(cand, type):
                    explicit_cls = cand
            pivot = explicit_cls or owner_cls
            if pivot is not None and pivot in mro:
                start = mro.index(pivot) + 1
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
        if base is not None and not _is_mock(base):
            return getattr(base, node.attr, None)
    return None


def _resolve_call_owner_cls(
    func_node,
    callee,
    env,
    cls_obj,
    owner_cls,
    local_env,
    receiver_names,
    local_types,
):
    """Determine the class `self` binds to inside `callee` (e.g. `Gate` for `Gate().check(self)`)."""
    if isinstance(func_node, ast.Attribute):
        val = func_node.value
        if isinstance(val, ast.Name):
            if local_types and val.id in local_types:
                return local_types[val.id]
            if cls_obj is not None and val.id in receiver_names:
                return cls_obj
        if isinstance(val, ast.Call):
            if isinstance(val.func, ast.Name) and val.func.id == "super":
                return cls_obj
            ctor = _resolve_expr(
                val.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                local_env=local_env, receiver_names=receiver_names, local_types=local_types,
            )
            if isinstance(ctor, type):
                return ctor
        base = _resolve_expr(
            val, env, cls_obj=cls_obj, owner_cls=owner_cls,
            local_env=local_env, receiver_names=receiver_names, local_types=local_types,
        )
        if isinstance(base, type):
            return base
        if base is not None and not inspect.ismodule(base) and not _is_mock(base):
            return type(base)
    if inspect.ismethod(callee):
        self_obj = getattr(callee, "__self__", None)
        if isinstance(self_obj, type):
            return self_obj
        if self_obj is not None and not _is_mock(self_obj):
            return type(self_obj)
    return cls_obj


def _is_skip_exception(obj) -> bool:
    if obj is None or _is_mock(obj):
        return False
    if isinstance(obj, unittest.SkipTest):
        return True
    return isinstance(obj, type) and issubclass(obj, unittest.SkipTest)


def _is_skip_callable(obj) -> bool:
    if obj is None or _is_mock(obj):
        return False
    if isinstance(obj, (functools.partial, functools.partialmethod)):
        return _is_skip_callable(obj.func)
    cur = _unwrap_callable(obj)
    return _in_identity(cur, SKIP_CALLABLES)


def _eval_const_strings(expr, const_strs: dict[str, set[str]], *, env=None, cls_obj=None, local_env=None) -> set[str] | None:
    """Resolve an AST expression to its finite set of concrete string values, or None if dynamic."""
    if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
        return {expr.value}
    if isinstance(expr, ast.Name) and expr.id in const_strs:
        return set(const_strs[expr.id])
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Add):
        left = _eval_const_strings(expr.left, const_strs, env=env, cls_obj=cls_obj, local_env=local_env)
        right = _eval_const_strings(expr.right, const_strs, env=env, cls_obj=cls_obj, local_env=local_env)
        if left is not None and right is not None and len(left) * len(right) <= 64:
            return {a + b for a in left for b in right}
        return None
    if isinstance(expr, ast.JoinedStr):
        acc = {""}
        for part in expr.values:
            if isinstance(part, ast.Constant) and isinstance(part.value, str):
                acc = {s + part.value for s in acc}
            elif isinstance(part, ast.FormattedValue) and part.format_spec is None and part.conversion == -1:
                inner = _eval_const_strings(part.value, const_strs, env=env, cls_obj=cls_obj, local_env=local_env)
                if inner is None or len(acc) * len(inner) > 64:
                    return None
                acc = {a + b for a in acc for b in inner}
            else:
                return None
        return acc
    if isinstance(expr, ast.Attribute) and env is not None:
        resolved = _resolve_expr(expr, env, cls_obj=cls_obj, local_env=local_env)
        if isinstance(resolved, str):
            return {resolved}
    return None


def _collect_const_strings(fn_node, env, cls_obj, local_env, receiver_names) -> dict[str, set[str]]:
    """Collect local variables bound to finite sets of constant strings (assignments & for-loops)."""
    const_strs: dict[str, set[str]] = {}
    # Seed from simple assignments and for-loop iterables (e.g. `for m, p in [('get', ...), ('post', ...)]`
    # or `for name in cls._TOGETHER:`).
    for node in ast.walk(fn_node):
        if isinstance(node, ast.For):
            iter_val = None
            if isinstance(node.iter, (ast.List, ast.Tuple, ast.Set)):
                iter_val = node.iter.elts
            elif isinstance(node.iter, ast.Attribute):
                resolved_iter = _resolve_expr(
                    node.iter, env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names,
                )
                if isinstance(resolved_iter, (tuple, list, set, frozenset)) and all(isinstance(x, str) for x in resolved_iter):
                    if isinstance(node.target, ast.Name):
                        const_strs.setdefault(node.target.id, set()).update(resolved_iter)
            if iter_val is not None:
                if isinstance(node.target, ast.Name):
                    vals = set()
                    ok = True
                    for elt in iter_val:
                        if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                            vals.add(elt.value)
                        else:
                            ok = False
                            break
                    if ok and vals:
                        const_strs.setdefault(node.target.id, set()).update(vals)
                elif isinstance(node.target, (ast.Tuple, ast.List)):
                    slots = [set() for _ in node.target.elts]
                    ok_slots = [True] * len(node.target.elts)
                    for elt in iter_val:
                        if not isinstance(elt, (ast.Tuple, ast.List)) or len(elt.elts) != len(slots):
                            ok_slots = [False] * len(slots)
                            break
                        for idx, sub in enumerate(elt.elts):
                            if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                                slots[idx].add(sub.value)
                            else:
                                ok_slots[idx] = False
                    for t_elt, ok_s, vals in zip(node.target.elts, ok_slots, slots):
                        if ok_s and vals and isinstance(t_elt, ast.Name):
                            const_strs.setdefault(t_elt.id, set()).update(vals)
    # Fixed-point over local string assignments (skipping variables overwritten by non-strings).
    non_const_names = set()
    changed = True
    while changed:
        changed = False
        for node in ast.walk(fn_node):
            if isinstance(node, ast.Assign):
                val = node.value
                targets = [t.id for t in node.targets if isinstance(t, ast.Name)]
            elif isinstance(node, ast.AnnAssign) and node.value is not None and isinstance(node.target, ast.Name):
                val = node.value
                targets = [node.target.id]
            else:
                continue
            if not targets:
                continue
            # Also track `name = case._testMethodName` where `case = cls(loop_var)`.
            res = _eval_const_strings(val, const_strs, env=env, cls_obj=cls_obj, local_env=local_env)
            if res is None and isinstance(val, ast.Attribute) and val.attr == "_testMethodName":
                if cls_obj is not None and hasattr(cls_obj, "_TOGETHER"):
                    tog = getattr(cls_obj, "_TOGETHER", None)
                    if isinstance(tog, (tuple, list)) and all(isinstance(x, str) for x in tog):
                        res = set(tog)
            for name in targets:
                if name in non_const_names:
                    continue
                if res is None:
                    non_const_names.add(name)
                    const_strs.pop(name, None)
                else:
                    prev = const_strs.get(name)
                    if prev is None or not res <= prev:
                        const_strs.setdefault(name, set()).update(res)
                        changed = True
    return const_strs


def _expr_is_skip_exception(
    expr, env, cls_obj, owner_cls, local_env, receiver_names, local_types, skip_exc_vars, cache, seen_ret
) -> bool:
    if expr is None:
        return False
    if isinstance(expr, (ast.List, ast.Tuple, ast.Set)):
        return any(
            _expr_is_skip_exception(
                elt, env, cls_obj, owner_cls, local_env, receiver_names, local_types, skip_exc_vars, cache, seen_ret
            )
            for elt in expr.elts
        )
    target = expr.func if isinstance(expr, ast.Call) else expr
    if named(target) == "SkipTest":
        return True
    if isinstance(target, ast.Name) and target.id in skip_exc_vars:
        return True
    resolved = _resolve_expr(
        target, env, cls_obj=cls_obj, owner_cls=owner_cls,
        local_env=local_env, receiver_names=receiver_names, local_types=local_types,
    )
    if _is_skip_exception(resolved):
        return True
    if isinstance(expr, ast.Call) and resolved is not None and not isinstance(resolved, type) and not _is_mock(resolved):
        src = _safe_getsourcefile(_callable_entry(resolved))
        if src is not None and _is_project_source(Path(src), cache.tree):
            if _may_return_skip_exception(resolved, cls_obj, cache, seen_ret):
                return True
    return False


def _may_return_skip_exception(func_obj, cls_obj, cache: _FileAstCache, seen_ret: set) -> bool:
    """Return True (fail-closed) if `func_obj` can return a SkipTest class/instance or is unreadable."""
    entry = _callable_entry(func_obj)
    if entry is None or _is_mock(entry):
        return True
    code = _static_attr(entry, "__code__", None)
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
        skip_exc_vars = _collect_local_skip_exceptions(
            fn_node, env, cls_obj, None, local_env, param_names, {}, cache, seen_ret,
        )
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
    fn_node, env, cls_obj, owner_cls, local_env, receiver_names, local_types, cache: _FileAstCache, seen_ret: set
) -> set[str]:
    """Fixed-point collection of local names (and defaults) bound to SkipTest, subclasses, or SkipTest factories."""
    skip_vars = set()
    # Parameter default values: e.g. `def test_m(self, exc=unittest.SkipTest("x")): raise exc`
    for pname, default_expr in _fn_param_defaults(fn_node).items():
        if _expr_is_skip_exception(
            default_expr, env, cls_obj, owner_cls, local_env, receiver_names, local_types, skip_vars, cache, seen_ret
        ):
            skip_vars.add(pname)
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
                        local_env=local_env, receiver_names=receiver_names, local_types=local_types,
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
                if _expr_is_skip_exception(
                    val, env, cls_obj, owner_cls, local_env, receiver_names, local_types, skip_vars, cache, seen_ret
                ):
                    skip_vars.update(targets)
                    changed = True
    return skip_vars


def _expr_targets_testcase_or_unittest(
    expr, env, cls_obj, owner_cls, local_env, testcase_receivers, local_types
) -> bool:
    if isinstance(expr, ast.Name) and expr.id in testcase_receivers:
        return True
    if isinstance(expr, ast.Call):
        ctor = _resolve_expr(
            expr.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
            local_env=local_env, receiver_names=testcase_receivers, local_types=local_types,
        )
        if isinstance(ctor, type) and issubclass(ctor, unittest.TestCase):
            return True
    resolved = _resolve_expr(
        expr, env, cls_obj=cls_obj, owner_cls=owner_cls,
        local_env=local_env, receiver_names=testcase_receivers, local_types=local_types,
    )
    if resolved is unittest or resolved is unittest.case:
        return True
    if isinstance(resolved, type) and issubclass(resolved, unittest.TestCase):
        return True
    if isinstance(resolved, unittest.TestCase):
        return True
    return False


def _getattr_expr_is_skip_callable(
    call_node, env, cls_obj, owner_cls, local_env, receiver_names, testcase_receivers, local_types, const_strs
) -> bool:
    """Return True if `getattr(obj, attr)` resolves to a skip callable or dynamically targets a TestCase/unittest."""
    if len(call_node.args) < 2:
        return True
    obj_expr, attr_expr = call_node.args[0], call_node.args[1]
    attr_strs = _eval_const_strings(attr_expr, const_strs, env=env, cls_obj=cls_obj, local_env=local_env)
    if attr_strs is not None:
        return any(s in {"skipTest", "SkipTest"} or s in SKIP_NAMES for s in attr_strs)
    return _expr_targets_testcase_or_unittest(
        obj_expr, env, cls_obj, owner_cls, local_env, testcase_receivers, local_types,
    )


def _collect_local_skip_callables(
    fn_node, env, cls_obj, owner_cls, local_env, receiver_names, testcase_receivers, local_types, const_strs
) -> tuple[set[str], set[str]]:
    """Fixed-point collection of local names and receiver attributes bound to skipTest (or aliases thereof)."""
    skip_calls = set()
    skip_attrs = set()

    def _val_is_skip_call(val) -> bool:
        if isinstance(val, ast.Attribute) and (val.attr == "skipTest" or val.attr in skip_attrs):
            return True
        if isinstance(val, ast.Name) and val.id in skip_calls:
            return True
        if isinstance(val, ast.Call):
            fn_name = named(val.func)
            if fn_name == "getattr":
                return _getattr_expr_is_skip_callable(
                    val, env, cls_obj, owner_cls, local_env, receiver_names, testcase_receivers, local_types, const_strs,
                )
            if fn_name in {"partial", "partialmethod"} and val.args:
                if _val_is_skip_call(val.args[0]):
                    return True
        resolved = _resolve_expr(
            val, env, cls_obj=cls_obj, owner_cls=owner_cls,
            local_env=local_env, receiver_names=receiver_names, local_types=local_types,
        )
        return _is_skip_callable(resolved)

    for pname, default_expr in _fn_param_defaults(fn_node).items():
        if _val_is_skip_call(default_expr):
            skip_calls.add(pname)

    changed = True
    while changed:
        changed = False
        for node in ast.walk(fn_node):
            if isinstance(node, ast.Call) and named(node.func) == "setattr" and len(node.args) >= 3:
                attr_strs = _eval_const_strings(node.args[1], const_strs, env=env, cls_obj=cls_obj, local_env=local_env)
                if _val_is_skip_call(node.args[2]):
                    if attr_strs:
                        for attr_name in attr_strs:
                            if attr_name not in skip_attrs:
                                skip_attrs.add(attr_name)
                                changed = True
                continue
            if not isinstance(node, (ast.Assign, ast.AnnAssign)) or node.value is None:
                continue
            val = node.value
            if not _val_is_skip_call(val):
                continue
            raw_targets = [node.target] if isinstance(node, ast.AnnAssign) else list(node.targets)
            for t in raw_targets:
                if isinstance(t, ast.Attribute):
                    if t.attr not in skip_attrs:
                        skip_attrs.add(t.attr)
                        changed = True
                else:
                    names = _target_names(t)
                    if not names <= skip_calls:
                        skip_calls.update(names)
                        changed = True
    return skip_calls, skip_attrs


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


def _mock_has_skip_side_effect(obj, cls_obj, cache: _FileAstCache, visited: set) -> bool:
    if not _is_mock(obj):
        return False
    try:
        se = vars(obj).get("_mock_side_effect")
    except TypeError:
        return False
    if se is None:
        return False
    if _is_skip_exception(se) or _is_skip_callable(se):
        return True
    if isinstance(se, (list, tuple, set)):
        return any(_is_skip_exception(x) or _is_skip_callable(x) for x in se)
    if callable(se) and not _is_mock(se):
        return _body_or_callees_skip(se, cls_obj, cache, visited)
    return False


def _partial_has_skip(obj, cls_obj, cache: _FileAstCache, visited: set, *, check_skip_decorators: bool = False) -> bool:
    if not isinstance(obj, (functools.partial, functools.partialmethod)):
        return False
    if _is_skip_callable(obj.func):
        return True
    if check_skip_decorators and _in_identity(_unwrap_callable(obj.func), SKIP_DECORATORS):
        return True
    for arg in (*obj.args, *(obj.keywords.values() if obj.keywords else ())):
        if _is_skip_exception(arg) or _is_skip_callable(arg):
            return True
        if _is_mock(arg) and _mock_has_skip_side_effect(arg, cls_obj, cache, visited):
            return True
    return _body_or_callees_skip(obj.func, cls_obj, cache, visited, check_skip_decorators=check_skip_decorators)


def _side_effect_expr_skips(
    se_expr, env, cls_obj, owner_cls, local_env, receiver_names, local_types, skip_exc_vars, skip_call_vars,
    cache: _FileAstCache, visited: set, seen_ret: set,
) -> bool:
    if _expr_is_skip_exception(
        se_expr, env, cls_obj, owner_cls, local_env, receiver_names, local_types, skip_exc_vars, cache, seen_ret
    ):
        return True
    if isinstance(se_expr, ast.Name) and se_expr.id in skip_call_vars:
        return True
    if isinstance(se_expr, ast.Attribute) and se_expr.attr == "skipTest":
        return True
    if isinstance(se_expr, ast.Lambda):
        if _inspect_ast_node_for_skips(
            se_expr, env, cls_obj, None, cache, visited,
            enclosing_env=local_env, enclosing_types=local_types,
        ):
            return True
    if isinstance(se_expr, (ast.List, ast.Tuple, ast.Set)):
        return any(
            _side_effect_expr_skips(
                elt, env, cls_obj, owner_cls, local_env, receiver_names, local_types,
                skip_exc_vars, skip_call_vars, cache, visited, seen_ret,
            )
            for elt in se_expr.elts
        )
    resolved = _resolve_expr(
        se_expr, env, cls_obj=cls_obj, owner_cls=owner_cls,
        local_env=local_env, receiver_names=receiver_names, local_types=local_types,
    )
    if _is_skip_exception(resolved) or _is_skip_callable(resolved):
        return True
    if resolved is not None and callable(resolved) and not isinstance(resolved, type) and not _is_mock(resolved):
        if _body_or_callees_skip(resolved, cls_obj, cache, visited):
            return True
    return False


def _returns_safe_exception_container(func_obj, cls_obj, cache: _FileAstCache, visited: set) -> bool:
    """True when a project-local helper returns a dict/list whose values are only None,
    concrete non-SkipTest exceptions, or caught `except Exception` variables (and does not skip)."""
    entry = _callable_entry(func_obj)
    if entry is None or _is_mock(entry):
        return False
    nodes = cache.function_nodes(entry)
    if not nodes:
        return False
    if _body_or_callees_skip(entry, cls_obj, cache, visited):
        return False
    env = getattr(entry, "__globals__", {})
    for fn_node in nodes:
        local_env = _local_imports(fn_node)
        param_names = _fn_param_names(fn_node)
        except_vars = {
            n.name for n in ast.walk(fn_node)
            if isinstance(n, ast.ExceptHandler) and n.name
        }
        returns = [n.value for n in ast.walk(fn_node) if isinstance(n, ast.Return) and n.value is not None]
        if not returns:
            return False
        for ret in returns:
            if not isinstance(ret, ast.Name):
                return False
            cname = ret.id
            saw_init = False
            for n in ast.walk(fn_node):
                if isinstance(n, ast.Assign):
                    for t in n.targets:
                        if isinstance(t, ast.Name) and t.id == cname:
                            saw_init = True
                            if isinstance(n.value, ast.DictComp):
                                v = n.value.value
                                if not _expr_is_safe_exc_or_none(v, env, cls_obj, local_env, param_names, except_vars):
                                    return False
                            elif isinstance(n.value, ast.Dict):
                                if not all(_expr_is_safe_exc_or_none(v, env, cls_obj, local_env, param_names, except_vars) for v in n.value.values):
                                    return False
                            elif isinstance(n.value, ast.List):
                                if not all(_expr_is_safe_exc_or_none(v, env, cls_obj, local_env, param_names, except_vars) for v in n.value.elts):
                                    return False
                            else:
                                return False
                        elif isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name) and t.value.id == cname:
                            if not _expr_is_safe_exc_or_none(n.value, env, cls_obj, local_env, param_names, except_vars):
                                return False
            if not saw_init:
                return False
    return True


def _expr_is_safe_exc_or_none(expr, env, cls_obj, local_env, param_names, except_vars) -> bool:
    if isinstance(expr, ast.Constant) and expr.value is None:
        return True
    if isinstance(expr, ast.Name) and expr.id in except_vars:
        return True
    if isinstance(expr, ast.IfExp):
        return (
            _expr_is_safe_exc_or_none(expr.body, env, cls_obj, local_env, param_names, except_vars)
            and _expr_is_safe_exc_or_none(expr.orelse, env, cls_obj, local_env, param_names, except_vars)
        )
    if isinstance(expr, ast.Call):
        res = _resolve_expr(expr.func, env, cls_obj=cls_obj, local_env=local_env, receiver_names=param_names)
        if isinstance(res, type) and issubclass(res, BaseException) and not issubclass(res, unittest.SkipTest):
            return True
    return False


def _match_tainted_call_args(call_node, target_fn_node, skip_exc_vars, skip_call_vars,
                             env, cls_obj, owner_cls, local_env, receiver_names, local_types,
                             cache: _FileAstCache, seen_ret: set, is_bound_method: bool) -> tuple[frozenset[str], frozenset[str]]:
    """Map caller arguments that carry a SkipTest exception or skipTest callable onto callee parameter names."""
    pos_params = [a.arg for a in (*target_fn_node.args.posonlyargs, *target_fn_node.args.args)]
    if is_bound_method and pos_params:
        pos_params = pos_params[1:]
    tainted_exc = set()
    tainted_call = set()
    for idx, arg in enumerate(call_node.args):
        if isinstance(arg, ast.Starred):
            continue
        pname = pos_params[idx] if idx < len(pos_params) else (target_fn_node.args.vararg.arg if target_fn_node.args.vararg else None)
        if pname is None:
            continue
        if _expr_is_skip_exception(arg, env, cls_obj, owner_cls, local_env, receiver_names, local_types, skip_exc_vars, cache, seen_ret):
            tainted_exc.add(pname)
        if (
            (isinstance(arg, ast.Attribute) and arg.attr == "skipTest")
            or (isinstance(arg, ast.Name) and arg.id in skip_call_vars)
            or _is_skip_callable(_resolve_expr(arg, env, cls_obj=cls_obj, owner_cls=owner_cls,
                                               local_env=local_env, receiver_names=receiver_names, local_types=local_types))
        ):
            tainted_call.add(pname)
    for kw in call_node.keywords:
        if kw.arg is None:
            continue
        if _expr_is_skip_exception(kw.value, env, cls_obj, owner_cls, local_env, receiver_names, local_types, skip_exc_vars, cache, seen_ret):
            tainted_exc.add(kw.arg)
        if (
            (isinstance(kw.value, ast.Attribute) and kw.value.attr == "skipTest")
            or (isinstance(kw.value, ast.Name) and kw.value.id in skip_call_vars)
            or _is_skip_callable(_resolve_expr(kw.value, env, cls_obj=cls_obj, owner_cls=owner_cls,
                                               local_env=local_env, receiver_names=receiver_names, local_types=local_types))
        ):
            tainted_call.add(kw.arg)
    return frozenset(tainted_exc), frozenset(tainted_call)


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
    enclosing_env: dict | None = None,
    enclosing_types: dict | None = None,
    testcase_receivers: frozenset[str] | None = None,
    tainted_exc_params: frozenset[str] = frozenset(),
    tainted_call_params: frozenset[str] = frozenset(),
    class_skip_attrs: frozenset[str] = frozenset(),
) -> bool:
    local_env = {}
    if enclosing_env:
        local_env.update(enclosing_env)
    if closure_env:
        local_env.update(closure_env)
    local_env.update(_local_imports(fn_node))
    param_names = _fn_param_names(fn_node)
    if testcase_receivers is not None:
        tc_receivers = testcase_receivers
    elif owner_cls is not None and cls_obj is not None and issubclass(cls_obj, unittest.TestCase) and param_names:
        tc_receivers = frozenset({param_names[0]})
    else:
        tc_receivers = frozenset()
    receiver_names = tuple(dict.fromkeys((*param_names, *tc_receivers)))

    local_types = dict(enclosing_types) if enclosing_types else {}
    local_types.update(
        _collect_local_types(fn_node, env, cls_obj, owner_cls, local_env, receiver_names)
    )
    const_strs = _collect_const_strings(fn_node, env, cls_obj, local_env, receiver_names)
    seen_ret = set()
    skip_exc_vars = _collect_local_skip_exceptions(
        fn_node, env, cls_obj, owner_cls, local_env, receiver_names, local_types, cache, seen_ret,
    )
    skip_exc_vars.update(tainted_exc_params)
    skip_call_vars, skip_attrs = _collect_local_skip_callables(
        fn_node, env, cls_obj, owner_cls, local_env, receiver_names, tc_receivers, local_types, const_strs,
    )
    skip_call_vars.update(tainted_call_params)
    skip_attrs.update(class_skip_attrs)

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
    # Track attributes populated from helpers that only return safe caught-exception containers
    # (e.g., `cls._outcomes = _run_together(cls)` in `test_overlay_release.py`).
    safe_exc_attrs = set()
    for n in ast.walk(fn_node):
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call):
            for t in n.targets:
                if isinstance(t, ast.Attribute):
                    helper = _resolve_expr(
                        n.value.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                        local_env=local_env, receiver_names=receiver_names, local_types=local_types,
                    )
                    if helper is not None and _returns_safe_exception_container(helper, cls_obj, cache, visited):
                        safe_exc_attrs.add(t.attr)
    for n in ast.walk(fn_node):
        if isinstance(n, ast.Assign):
            val = n.value
            if (
                (isinstance(val, ast.Name) and val.id in caught_containers)
                or (isinstance(val, ast.Subscript) and isinstance(val.value, ast.Name) and val.value.id in caught_containers)
                or (isinstance(val, ast.Subscript) and isinstance(val.value, ast.Attribute) and val.value.attr in safe_exc_attrs)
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
                if isinstance(expr, ast.Subscript) and isinstance(expr.value, ast.Attribute) and expr.value.attr in safe_exc_attrs:
                    continue
                if isinstance(expr, ast.Call):
                    res = _resolve_expr(
                        expr.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                        local_env=local_env, receiver_names=receiver_names, local_types=local_types,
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
                            local_env=local_env, receiver_names=receiver_names, local_types=local_types,
                        )
                        if _is_skip_exception(r_res) or r_res is None:
                            return True
            resolved = _resolve_expr(
                exc_target, env, cls_obj=cls_obj, owner_cls=owner_cls,
                local_env=local_env, receiver_names=receiver_names, local_types=local_types,
            )
            if _is_skip_exception(resolved):
                return True
            if isinstance(exc, ast.Call) and resolved is not None and not isinstance(resolved, type):
                if _may_return_skip_exception(resolved, cls_obj, cache, seen_ret):
                    return True
            if resolved is None and not (isinstance(exc_target, ast.Name) and exc_target.id in safe_exc_vars):
                is_caught_reraise = (
                    isinstance(exc_target, ast.Subscript)
                    and (
                        (isinstance(exc_target.value, ast.Name) and exc_target.value.id in caught_containers)
                        or (isinstance(exc_target.value, ast.Attribute) and exc_target.value.attr in safe_exc_attrs)
                    )
                )
                is_safe_helper_param = (
                    owner_cls is None
                    and isinstance(exc_target, ast.Name)
                    and exc_target.id in param_names
                    and exc_target.id not in skip_exc_vars
                )
                if not is_caught_reraise and not is_safe_helper_param:
                    return True

        if isinstance(node, ast.Call):
            if named(node.func) == "skipTest":
                return True
            if isinstance(node.func, ast.Name) and node.func.id in skip_call_vars:
                return True
            if isinstance(node.func, ast.Attribute) and node.func.attr in skip_attrs:
                return True
            # Fail closed on dynamic code execution: eval(), exec().
            if isinstance(node.func, ast.Name) and node.func.id in {"eval", "exec"}:
                return True
            # side_effect=SkipTest(...) on patch / Mock / MagicMock / AsyncMock calls.
            for kw in node.keywords:
                if kw.arg == "side_effect":
                    if _side_effect_expr_skips(
                        kw.value, env, cls_obj, owner_cls, local_env, receiver_names, local_types,
                        skip_exc_vars, skip_call_vars, cache, visited, seen_ret,
                    ):
                        return True
            # Dynamic getattr(obj, attr)(...): resolve statically when possible, fail closed on skip/TestCase targets.
            if isinstance(node.func, ast.Call) and named(node.func.func) == "getattr":
                ga_call = node.func
                if _getattr_expr_is_skip_callable(
                    ga_call, env, cls_obj, owner_cls, local_env, receiver_names, tc_receivers, local_types, const_strs
                ):
                    return True
                if len(ga_call.args) >= 2:
                    attr_strs = _eval_const_strings(ga_call.args[1], const_strs, env=env, cls_obj=cls_obj, local_env=local_env)
                    obj_expr = ga_call.args[0]
                    if attr_strs is None:
                        if any(isinstance(a, ast.Name) and a.id in tc_receivers for a in node.args):
                            return True
                    else:
                        target_owner = None
                        if isinstance(obj_expr, ast.Name) and obj_expr.id in tc_receivers:
                            target_owner = cls_obj
                        elif isinstance(obj_expr, ast.Name) and obj_expr.id in local_types:
                            target_owner = local_types[obj_expr.id]
                        elif isinstance(obj_expr, ast.Call):
                            ctor = _resolve_expr(
                                obj_expr.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                                local_env=local_env, receiver_names=receiver_names, local_types=local_types,
                            )
                            if isinstance(ctor, type):
                                target_owner = ctor
                            elif (
                                isinstance(obj_expr.func, ast.Name)
                                and obj_expr.func.id in param_names
                                and cls_obj is not None
                            ):
                                target_owner = cls_obj
                        if target_owner is not None:
                            for attr_name in attr_strs:
                                target_method = getattr(target_owner, attr_name, None)
                                if _is_skip_callable(target_method):
                                    return True
                                if target_method is not None and _body_or_callees_skip(
                                    target_method, target_owner, cache, visited,
                                    check_skip_decorators=check_skip_decorators,
                                    class_skip_attrs=frozenset(skip_attrs),
                                ):
                                    return True
            # setattr(x, "__unittest_skip__", ...)
            if named(node.func) == "setattr" and len(node.args) >= 2:
                attr_strs = _eval_const_strings(node.args[1], const_strs, env=env, cls_obj=cls_obj, local_env=local_env)
                if attr_strs and any(s in SKIP_ATTRS for s in attr_strs):
                    return True
            if check_skip_decorators and named(node.func) in SKIP_NAMES:
                return True

            # Nested local helper call (`helper()` or `gate_lambda()`).
            if isinstance(node.func, ast.Name) and node.func.id in local_nested_funcs:
                for nested in local_nested_funcs[node.func.id]:
                    t_exc, t_call = _match_tainted_call_args(
                        node, nested, skip_exc_vars, skip_call_vars,
                        env, cls_obj, owner_cls, local_env, receiver_names, local_types, cache, seen_ret,
                        is_bound_method=False,
                    )
                    if _inspect_ast_node_for_skips(
                        nested, env, cls_obj, None, cache, visited,
                        check_skip_decorators=check_skip_decorators,
                        enclosing_env=local_env, enclosing_types=local_types,
                        testcase_receivers=tc_receivers,
                        tainted_exc_params=t_exc, tainted_call_params=t_call,
                        class_skip_attrs=frozenset(skip_attrs),
                    ):
                        return True

            callee = _resolve_expr(
                node.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                local_env=local_env, receiver_names=receiver_names, local_types=local_types,
            )
            if _is_skip_callable(callee):
                return True
            if check_skip_decorators and _in_identity(callee, SKIP_DECORATORS):
                return True
            if _is_mock(callee) and _mock_has_skip_side_effect(callee, cls_obj, cache, visited):
                return True

            # Cleanup callbacks registered via addCleanup / addClassCleanup / addModuleCleanup.
            if named(node.func) in CLEANUP_METHODS and node.args:
                cb_arg = node.args[0]
                if isinstance(cb_arg, ast.Name) and cb_arg.id in skip_call_vars:
                    return True
                if isinstance(cb_arg, ast.Attribute) and (cb_arg.attr == "skipTest" or cb_arg.attr in skip_attrs):
                    return True
                if isinstance(cb_arg, ast.Lambda):
                    if _inspect_ast_node_for_skips(
                        cb_arg, env, cls_obj, None, cache, visited,
                        check_skip_decorators=check_skip_decorators,
                        enclosing_env=local_env, enclosing_types=local_types,
                        testcase_receivers=tc_receivers,
                        class_skip_attrs=frozenset(skip_attrs),
                    ):
                        return True
                cb = _resolve_expr(
                    cb_arg, env, cls_obj=cls_obj, owner_cls=owner_cls,
                    local_env=local_env, receiver_names=receiver_names, local_types=local_types,
                )
                if _is_skip_callable(cb):
                    return True
                if cb is not None and _body_or_callees_skip(
                    cb, cls_obj, cache, visited, check_skip_decorators=check_skip_decorators,
                    class_skip_attrs=frozenset(skip_attrs),
                ):
                    return True

            # Direct callable-object constructor invocation: `Gate()(self)` or `Gate().check(self)`
            if isinstance(node.func, ast.Call):
                ctor = _resolve_expr(
                    node.func.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                    local_env=local_env, receiver_names=receiver_names, local_types=local_types,
                )
                if isinstance(ctor, type):
                    for attr in ("__init__", "__call__"):
                        method = getattr(ctor, attr, None)
                        if method is not None and _body_or_callees_skip(
                            method, ctor, cache, visited, check_skip_decorators=check_skip_decorators,
                            class_skip_attrs=frozenset(skip_attrs),
                        ):
                            return True
            if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Call):
                ctor = _resolve_expr(
                    node.func.value.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                    local_env=local_env, receiver_names=receiver_names, local_types=local_types,
                )
                if isinstance(ctor, type):
                    init_fn = getattr(ctor, "__init__", None)
                    if init_fn is not None and _body_or_callees_skip(
                        init_fn, ctor, cache, visited, check_skip_decorators=check_skip_decorators,
                        class_skip_attrs=frozenset(skip_attrs),
                    ):
                        return True
                elif ctor is not None and not _is_mock(ctor):
                    for ret_cls in _return_classes_of(ctor, cls_obj, cache):
                        ret_method = getattr(ret_cls, node.func.attr, None)
                        if ret_method is not None and _body_or_callees_skip(
                            ret_method, ret_cls, cache, visited, check_skip_decorators=check_skip_decorators,
                            class_skip_attrs=frozenset(skip_attrs),
                        ):
                            return True

            if callee is not None and not _is_mock(callee):
                callee_cls = _resolve_call_owner_cls(
                    node.func, callee, env, cls_obj, owner_cls, local_env, receiver_names, local_types,
                )
                if isinstance(callee, type):
                    init_fn = getattr(callee, "__init__", None)
                    if init_fn is not None and init_fn is not object.__init__:
                        if _body_or_callees_skip(
                            init_fn, callee, cache, visited, check_skip_decorators=check_skip_decorators,
                            class_skip_attrs=frozenset(skip_attrs),
                        ):
                            return True
                else:
                    is_bound = isinstance(node.func, ast.Attribute) and (
                        inspect.ismethod(callee)
                        or (callee_cls is not None and getattr(callee_cls, node.func.attr, None) is not None
                            and not isinstance(_static_attr(callee_cls, node.func.attr, None), staticmethod))
                    )
                    for layer in _iter_callable_layers(callee, tree=cache.tree):
                        t_exc = frozenset()
                        t_call = frozenset()
                        layer_nodes = cache.function_nodes(layer)
                        if layer_nodes:
                            t_exc, t_call = _match_tainted_call_args(
                                node, layer_nodes[0], skip_exc_vars, skip_call_vars,
                                env, cls_obj, owner_cls, local_env, receiver_names, local_types,
                                cache, seen_ret, is_bound_method=is_bound,
                            )
                        if _body_or_callees_skip(
                            layer, callee_cls, cache, visited, check_skip_decorators=check_skip_decorators,
                            tainted_exc_params=t_exc, tainted_call_params=t_call,
                            class_skip_attrs=frozenset(skip_attrs) if callee_cls is cls_obj else frozenset(),
                        ):
                            return True
            elif callee is None:
                # Fail closed if an unresolved callable inside a TestCase method is
                # explicitly handed the TestCase receiver (`self`/`cls`), excluding
                # already-verified safe `getattr(...)()` calls and nested local functions.
                is_verified_getattr = isinstance(node.func, ast.Call) and named(node.func.func) == "getattr"
                if (
                    tc_receivers
                    and not is_verified_getattr
                    and any(
                        isinstance(arg, ast.Name) and arg.id in tc_receivers
                        for arg in node.args
                    )
                    and not (isinstance(node.func, ast.Name) and node.func.id in local_nested_funcs)
                ):
                    return True
    return False


def _body_or_callees_skip(
    func_obj,
    cls_obj,
    cache: _FileAstCache,
    visited: set,
    *,
    check_skip_decorators: bool = False,
    tainted_exc_params: frozenset[str] = frozenset(),
    tainted_call_params: frozenset[str] = frozenset(),
    class_skip_attrs: frozenset[str] = frozenset(),
) -> bool:
    if func_obj is None:
        return False
    if _is_mock(func_obj):
        return _mock_has_skip_side_effect(func_obj, cls_obj, cache, visited)
    if isinstance(func_obj, (functools.partial, functools.partialmethod)):
        return _partial_has_skip(func_obj, cls_obj, cache, visited, check_skip_decorators=check_skip_decorators)
    entry = _callable_entry(func_obj)
    if entry is None or _is_mock(entry):
        return False
    if _is_skip_callable(entry):
        return True
    if check_skip_decorators and _in_identity(entry, SKIP_DECORATORS):
        return True
    code = _static_attr(entry, "__code__", None)
    if code is None:
        return False
    key = (id(code), id(cls_obj), check_skip_decorators, tainted_exc_params, tainted_call_params, class_skip_attrs)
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
            if raw is not None and any(
                _callable_entry(layer) is entry or _unwrap_callable(layer) is entry
                for layer in _iter_callable_layers(raw, tree=cache.tree)
            ):
                owner_cls = base
                break

    for fn_node in fn_nodes:
        if _inspect_ast_node_for_skips(
            fn_node, env, cls_obj, owner_cls, cache, visited,
            check_skip_decorators=check_skip_decorators,
            closure_env=closure_bindings,
            tainted_exc_params=tainted_exc_params,
            tainted_call_params=tainted_call_params,
            class_skip_attrs=class_skip_attrs,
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
        if _in_identity(resolved, SKIP_DECORATORS):
            return True
        if isinstance(target, ast.Name) and _module_binding_is_skip_decorator(target.id, mod, cache, seen_names):
            return True
    return False


def _decorator_skips_or_unreadable(decorator, mod, cls_obj, cache: _FileAstCache, visited: set) -> bool:
    """Return True if a decorator is a skip/expectedFailure decorator, wraps one, or is unreadable."""
    mod_env = vars(mod) if mod is not None else {}
    if named(decorator) in SKIP_NAMES:
        return True
    if isinstance(decorator, ast.Call):
        for kw in decorator.keywords:
            if kw.arg == "side_effect":
                if _side_effect_expr_skips(
                    kw.value, mod_env, cls_obj, None, {}, (), {}, set(), set(), cache, visited, set()
                ):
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
    if _in_identity(resolved, SKIP_DECORATORS):
        return True
    if _has_runtime_skip(resolved, tree=cache.tree):
        return True
    if isinstance(resolved, type):
        for attr in ("__init__", "__call__", "__get__"):
            fn = getattr(resolved, attr, None)
            if fn is not None and _body_or_callees_skip(
                fn, resolved, cache, visited, check_skip_decorators=True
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
    if _is_mock(layer):
        return True
    if isinstance(layer, (functools.partial, functools.partialmethod)):
        return _is_readable_or_trusted_layer(layer.func, tree)
    if _is_stdlib_or_builtin(layer):
        return True
    entry = _callable_entry(layer)
    if entry is None:
        return False
    if _in_identity(entry, STDLIB_NOOP_FIXTURES) or _is_trusted_wrapper(entry) or _is_stdlib_or_builtin(entry):
        return True
    mod = getattr(entry, "__module__", "") or ""
    if mod in {"unittest.case", "unittest.async_case"}:
        return True
    code = _static_attr(entry, "__code__", None)
    if code is None:
        return False
    src = _safe_getsourcefile(entry) or code.co_filename
    if not src:
        return False
    path = Path(src)
    return path.is_file() and _is_project_source(path, tree)


def _collect_fixture_skip_attrs(fixtures, cls_obj, cache: _FileAstCache) -> frozenset[str]:
    """Collect any `self.<attr> = self.skipTest` attribute aliases assigned inside class fixtures."""
    attrs = set()
    for fixture in fixtures:
        if fixture is None:
            continue
        for layer in _iter_callable_layers(fixture, tree=cache.tree):
            entry = _callable_entry(layer)
            if entry is None or _is_mock(entry):
                continue
            env = getattr(entry, "__globals__", {})
            for fn_node in cache.function_nodes(entry):
                local_env = _local_imports(fn_node)
                param_names = _fn_param_names(fn_node)
                tc_receivers = frozenset({param_names[0]}) if param_names else frozenset()
                local_types = _collect_local_types(fn_node, env, cls_obj, cls_obj, local_env, param_names)
                const_strs = _collect_const_strings(fn_node, env, cls_obj, local_env, param_names)
                _, found_attrs = _collect_local_skip_callables(
                    fn_node, env, cls_obj, cls_obj, local_env, param_names, tc_receivers, local_types, const_strs,
                )
                attrs.update(found_attrs)
    return frozenset(attrs)


def _has_any_skip(cls_obj, cls_node, method_node, live_fn, mod, cache: _FileAstCache) -> bool:
    raw_method = _static_attr(cls_obj, method_node.name, None)
    if (
        _has_runtime_skip(cls_obj, tree=cache.tree)
        or _has_runtime_skip(live_fn, tree=cache.tree)
        or (raw_method is not None and _has_runtime_skip(raw_method, tree=cache.tree))
    ):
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

    # Collect setup and teardown fixtures (both bound and raw class descriptors, e.g. partialmethod).
    fixture_names = ("setUp", "setUpClass", "tearDown", "tearDownClass")
    if issubclass(cls_obj, unittest.IsolatedAsyncioTestCase):
        fixture_names = (*fixture_names, "asyncSetUp", "asyncTearDown")
    fixtures = []
    for fname in fixture_names:
        val = getattr(cls_obj, fname, None)
        raw_val = _static_attr(cls_obj, fname, None)
        if val is not None:
            fixtures.append(val)
        if raw_val is not None and raw_val is not val:
            fixtures.append(raw_val)
    for mfname in ("setUpModule", "tearDownModule"):
        mval = getattr(mod, mfname, None)
        if mval is not None:
            fixtures.append(mval)

    class_skip_attrs = _collect_fixture_skip_attrs(fixtures, cls_obj, cache)

    # Inspect every layer of the live test callable (and raw descriptor if distinct).
    test_roots = [live_fn]
    if raw_method is not None and raw_method is not live_fn:
        test_roots.append(raw_method)
    for root_fn in test_roots:
        for layer in _iter_callable_layers(root_fn, tree=cache.tree):
            if _has_runtime_skip(layer, tree=cache.tree):
                return True
            if not _is_readable_or_trusted_layer(layer, cache.tree):
                return True
            if _body_or_callees_skip(layer, cls_obj, cache, visited, class_skip_attrs=class_skip_attrs):
                return True

    # Inspect every setup and teardown fixture across its full wrapper chain.
    for fixture in fixtures:
        if fixture is None:
            continue
        entry = _callable_entry(fixture)
        if _in_identity(entry, STDLIB_NOOP_FIXTURES) and not isinstance(fixture, (functools.partial, functools.partialmethod)):
            continue
        for layer in _iter_callable_layers(fixture, tree=cache.tree):
            if _has_runtime_skip(layer, tree=cache.tree):
                return True
            if not _is_readable_or_trusted_layer(layer, cache.tree):
                return True
            if _body_or_callees_skip(layer, cls_obj, cache, visited, class_skip_attrs=class_skip_attrs):
                return True
    return False


def _wrapper_calls_name(fn_node, name: str) -> bool:
    """True when `fn_node` invokes `name(...)`, `self.<name>(...)`, or passes `name` to a call."""
    for n in ast.walk(fn_node):
        if isinstance(n, ast.Call):
            if isinstance(n.func, ast.Name) and n.func.id == name:
                return True
            if isinstance(n.func, ast.Attribute) and n.func.attr == name:
                return True
            if any(
                (isinstance(arg, ast.Name) and arg.id == name)
                or (isinstance(arg, ast.Attribute) and arg.attr == name)
                for arg in n.args
            ):
                return True
    return False


def _live_reaches_annotated_method(
    live_fn, raw_method, resolved_path: Path, method_node, cache: _FileAstCache
) -> bool:
    """Confirm `live_fn` is or actually invokes the exact annotated method in `resolved_path`."""
    valid_lines = {method_node.lineno}
    if method_node.decorator_list:
        valid_lines.add(method_node.decorator_list[0].lineno)
    queue = collections.deque([live_fn])
    if raw_method is not None and raw_method is not live_fn:
        queue.append(raw_method)
    seen = set()
    while queue:
        raw = queue.popleft()
        if raw is None or id(raw) in seen or _is_mock(raw):
            continue
        seen.add(id(raw))
        if len(seen) > MAX_CALLABLE_LAYERS:
            return False

        fn = _unwrap_callable(raw)
        code = _static_attr(fn, "__code__", None)
        if code is not None:
            src = _safe_getsourcefile(fn)
            if (
                src
                and Path(src).resolve() == resolved_path
                and code.co_firstlineno in valid_lines
                and code.co_name == method_node.name
            ):
                return True

        if fn is not raw and fn is not None and id(fn) not in seen:
            queue.append(fn)

        if isinstance(raw, (functools.partial, functools.partialmethod)):
            if id(raw.func) not in seen:
                queue.append(raw.func)
            continue

        # Trusted stdlib wrappers (@patch, @lru_cache, @wraps on trusted modules) expose __wrapped__.
        wrapped = _static_attr(raw, "__wrapped__", None) or (
            _static_attr(fn, "__wrapped__", None) if fn is not None else None
        )
        if wrapped is not None and (_is_trusted_wrapper(raw) or _is_stdlib_or_builtin(raw)):
            if id(wrapped) not in seen:
                queue.append(wrapped)
            continue

        # Callable-class decorator instances: follow attributes actually invoked by __call__ (or __get__).
        if _is_callable_instance(raw):
            call_fn = _unwrap_callable(_static_attr(type(raw), "__call__", None))
            get_fn = _unwrap_callable(_static_attr(type(raw), "__get__", None))
            caller_nodes = (cache.function_nodes(call_fn) if call_fn else []) + (
                cache.function_nodes(get_fn) if get_fn else []
            )
            attr_items = []
            try:
                attr_items.extend(vars(raw).items())
            except TypeError:
                pass
            for slot_owner in type(raw).__mro__:
                slots = slot_owner.__dict__.get("__slots__", ())
                if isinstance(slots, str):
                    slots = (slots,)
                for slot in slots:
                    val = _static_attr(raw, slot, _MISSING)
                    if val is not _MISSING:
                        attr_items.append((slot, val))
            for attr_name, val in attr_items:
                if callable(val) and not isinstance(val, type) and not _is_mock(val) and id(val) not in seen:
                    if any(_wrapper_calls_name(cn, attr_name) for cn in caller_nodes):
                        queue.append(val)
            continue

        # Project-local wrapper functions (with or without @functools.wraps): only follow closure cells
        # that the wrapper body actually calls or passes into a call (preventing dead-reference spoofs).
        target = fn if fn is not None else raw
        t_code = _static_attr(target, "__code__", None)
        closure = _static_attr(target, "__closure__", None)
        if t_code is not None and closure:
            t_nodes = cache.function_nodes(target)
            for free_name, cell in zip(t_code.co_freevars, closure):
                try:
                    val = cell.cell_contents
                except ValueError:
                    continue
                if (
                    (callable(val) or isinstance(val, (functools.partial, functools.partialmethod)))
                    and not isinstance(val, type)
                    and not _is_mock(val)
                    and id(val) not in seen
                ):
                    if any(_wrapper_calls_name(tn, free_name) for tn in t_nodes):
                        queue.append(val)
    return False


def _sync_wrapper_runs_coroutine(live_fn, raw_method, method_node, cache: _FileAstCache) -> bool:
    """Confirm a sync wrapper over `async def test_*` actually executes the coroutine via an event-loop runner."""
    queue = collections.deque([live_fn])
    if raw_method is not None and raw_method is not live_fn:
        queue.append(raw_method)
    seen = set()
    while queue:
        raw = queue.popleft()
        if raw is None or id(raw) in seen or _is_mock(raw):
            continue
        seen.add(id(raw))
        entry = _callable_entry(raw)
        if entry is None or _is_mock(entry):
            continue
        if inspect.iscoroutinefunction(entry):
            continue
        env = getattr(entry, "__globals__", {})
        closure_bindings = _closure_env(entry)
        for fn_node in cache.function_nodes(entry):
            local_env = dict(closure_bindings)
            local_env.update(_local_imports(fn_node))
            for n in ast.walk(fn_node):
                if isinstance(n, ast.Call):
                    if named(n.func) in COROUTINE_RUNNER_NAMES:
                        return True
                    resolved = _resolve_expr(n.func, env, local_env=local_env)
                    if resolved is not None and getattr(resolved, "__name__", None) in COROUTINE_RUNNER_NAMES:
                        return True
        if isinstance(raw, (functools.partial, functools.partialmethod)):
            queue.append(raw.func)
        elif _is_callable_instance(raw):
            try:
                for val in vars(raw).values():
                    if callable(val) and not isinstance(val, type):
                        queue.append(val)
            except TypeError:
                pass
        else:
            wrapped = _static_attr(raw, "__wrapped__", None) or _static_attr(entry, "__wrapped__", None)
            if wrapped is not None and (_is_trusted_wrapper(raw) or _is_stdlib_or_builtin(raw)):
                queue.append(wrapped)
    return False


def _is_unexecuted_generator(live_fn, raw_method) -> bool:
    """True if calling the live test method produces a generator or async generator."""
    queue = collections.deque([live_fn])
    if raw_method is not None and raw_method is not live_fn:
        queue.append(raw_method)
    seen = set()
    while queue:
        raw = queue.popleft()
        if raw is None or id(raw) in seen or _is_mock(raw):
            continue
        seen.add(id(raw))
        fn = _callable_entry(raw)
        if fn is not None and not _is_mock(fn):
            if inspect.isgeneratorfunction(fn) or inspect.isasyncgenfunction(fn):
                return True
        if isinstance(raw, (functools.partial, functools.partialmethod)):
            queue.append(raw.func)
            continue
        wrapped = _static_attr(raw, "__wrapped__", None) or (
            _static_attr(fn, "__wrapped__", None) if fn is not None else None
        )
        if wrapped is not None and (_is_trusted_wrapper(raw) or _is_stdlib_or_builtin(raw)):
            queue.append(wrapped)
    return False


def _has_overridden_run(cls_obj) -> bool:
    is_async = issubclass(cls_obj, unittest.IsolatedAsyncioTestCase)
    base_cls = unittest.IsolatedAsyncioTestCase if is_async else unittest.TestCase
    for hook in ("run", "__call__", "_callTestMethod", "_callSetUp", "_callTearDown", "_callCleanup", "doCleanups"):
        expected = getattr(base_cls, hook, None)
        actual = getattr(cls_obj, hook, None)
        if expected is not None and actual is not expected:
            return True
    return False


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
                for cls_obj in concrete_classes:
                    if _has_overridden_run(cls_obj):
                        raise ValueError(
                            f"{first_where}: a skipped test or overridden TestCase.run cannot supply an acceptance marker"
                        )
                    live_fn = getattr(cls_obj, method_node.name, None)
                    raw_method = _static_attr(cls_obj, method_node.name, None)
                    if _has_runtime_skip(cls_obj, tree=tree) or _has_runtime_skip(live_fn, tree=tree):
                        raise ValueError(f"{first_where}: a skipped test cannot supply an acceptance marker")
                    if _is_unexecuted_generator(live_fn, raw_method):
                        raise ValueError(
                            f"{first_where}: a generator test method cannot supply an acceptance marker"
                        )
                    live_entry = _callable_entry(live_fn)
                    if (
                        (inspect.iscoroutinefunction(live_fn) or inspect.iscoroutinefunction(live_entry))
                        and not issubclass(cls_obj, unittest.IsolatedAsyncioTestCase)
                    ):
                        raise ValueError(f"{first_where}: async test method requires unittest.IsolatedAsyncioTestCase")
                    if (
                        isinstance(method_node, ast.AsyncFunctionDef)
                        and not issubclass(cls_obj, unittest.IsolatedAsyncioTestCase)
                        and not _sync_wrapper_runs_coroutine(live_fn, raw_method, method_node, cache)
                    ):
                        raise ValueError(f"{first_where}: async test method requires unittest.IsolatedAsyncioTestCase")
                    if not _live_reaches_annotated_method(live_fn, raw_method, resolved_path, method_node, cache):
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
