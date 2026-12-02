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
    callable invokes the annotated source method (preserving valid decorators
    with or without @functools.wraps, callable-class decorators, and sync
    runners wrapping async def via a real coroutine runner).
  - The live test and annotated method are neither a generator nor an async
    generator, and an async test on a non-IsolatedAsyncioTestCase class is
    actually executed by a coroutine runner.
  - unittest.TestCase lifecycle hooks (run, __call__, __init__, _callTestMethod,
    _callSetUp, _callTearDown, _callCleanup, doCleanups) are not overridden.
  - No skip/expectedFailure decorator (direct, aliased, pre-built, or
    wrapper-returned) appears on the method, class, or any MRO base.
  - No reference to skipTest, SkipTest (or subclasses/aliases), unittest skip
    flags, dynamic code execution (eval/exec/compile), or skip-inducing
    helpers/hooks/properties/containers appears in the test, its wrapper
    layers, its referenced local classes/callables, or its fixtures (setUp,
    setUpClass, setUpModule, asyncSetUp, tearDown, tearDownClass,
    tearDownModule, asyncTearDown).
  - Any unreadable or dynamic construct outside this static-read scope on an
    annotated test, its decorators, or its fixtures fails closed (exit 2).

Supply a complete GitHub issue status export as a JSON list of number/state
objects covering all tracked issues. This reader makes no network requests and
reports the source it was given.
"""
import argparse
import ast
import asyncio
import builtins
import collections
import contextlib
import functools
import importlib
import inspect
import io
import json
import operator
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
FORBIDDEN_SKIP_NAMES = {"skipTest", "SkipTest"}
CLASS_PROTOCOL_HOOKS = (
    "__new__", "__init__", "__call__", "__enter__", "__exit__",
    "__aenter__", "__aexit__", "__get__", "__getattr__", "__getattribute__",
)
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
MAX_CONTAINER_ITEMS = 128
TEST_PREFIX = unittest.TestLoader.testMethodPrefix
SUITE_GLOB = "test*.py"
_MISSING = object()


def _in_identity(obj, items) -> bool:
    return any(obj is item for item in items)


def _is_mock(obj) -> bool:
    return isinstance(obj, _umock.Base)


def _static_attr(obj, name: str, default=None):
    """Read an attribute without triggering @property / custom __getattr__ side effects."""
    if obj is None or _is_mock(obj):
        return default
    try:
        static = inspect.getattr_static(obj, name)
    except Exception:
        return default
    if isinstance(static, (types.GetSetDescriptorType, types.MemberDescriptorType)):
        if isinstance(obj, type):
            return default
        try:
            return getattr(obj, name)
        except Exception:
            return default
    return static


def _safe_module_attr(obj, name: str, default=None):
    """Safely look up `name` on a module, type, or object without ever raising."""
    if obj is None or _is_mock(obj):
        return default
    if inspect.ismodule(obj):
        mod_dict = _static_attr(obj, "__dict__", None)
        if isinstance(mod_dict, dict) and name in mod_dict:
            return mod_dict[name]
        try:
            return getattr(obj, name)
        except Exception:
            return default
    return _static_attr(obj, name, default)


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
    except Exception:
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


def _is_project_obj(obj, tree: Path) -> bool:
    if obj is None or _is_mock(obj):
        return False
    src = _safe_getsourcefile(obj)
    if not src:
        entry = _callable_entry(obj)
        code = _static_attr(entry, "__code__", None) if entry is not None else None
        src = _safe_getsourcefile(entry) or (code.co_filename if code is not None else None)
    if not src:
        return False
    path = Path(src)
    return path.is_file() and _is_project_source(path, tree)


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

        if isinstance(raw, (functools.partial, functools.partialmethod)):
            if id(raw.func) not in seen:
                queue.append(raw.func)
            continue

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
    if isinstance(stmt, (ast.AnnAssign, ast.AugAssign)):
        return _target_names(stmt.target)
    if isinstance(stmt, ast.Delete):
        names = set()
        for target in stmt.targets:
            names.update(_target_names(target))
        return names
    if isinstance(stmt, (ast.Import, ast.ImportFrom)):
        return {alias.asname or alias.name.split(".")[0] for alias in stmt.names if alias.name != "*"}
    if isinstance(stmt, (ast.If, ast.While)):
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
        self._class_skip_cache = {}
        self._import_cache = {}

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
        except Exception:
            return None
        path = Path(source_file)
        if not path.is_file() or not _is_project_source(path, self.tree):
            return None
        resolved = path.resolve()
        self._load(resolved)
        return self._classes[resolved].get((lineno, cls_obj.__name__))

    def module_ast(self, mod):
        source_file = _safe_getsourcefile(mod) or _static_attr(mod, "__file__", None)
        if not source_file:
            return None
        path = Path(source_file)
        if not path.is_file() or not _is_project_source(path, self.tree):
            return None
        resolved = path.resolve()
        self._load(resolved)
        return self._modules.get(resolved)

    def resolve_module(self, mod_name: str):
        if mod_name in sys.modules:
            return sys.modules[mod_name]
        if mod_name in self._import_cache:
            return self._import_cache[mod_name]
        try:
            mod = importlib.import_module(mod_name)
        except Exception:
            mod = None
        self._import_cache[mod_name] = mod
        return mod


def _local_imports(node, cache: _FileAstCache | None = None):
    bindings = {}
    for child in ast.walk(node):
        if isinstance(child, ast.Import):
            for alias in child.names:
                mod = None
                if alias.name == "unittest":
                    mod = unittest
                elif alias.name == "unittest.case":
                    mod = unittest.case
                elif alias.name in sys.modules:
                    mod = sys.modules[alias.name]
                elif cache is not None:
                    mod = cache.resolve_module(alias.name)
                if mod is not None:
                    target_name = alias.asname or alias.name.split(".")[0]
                    if alias.asname is None and "." in alias.name:
                        top = alias.name.split(".")[0]
                        mod = sys.modules.get(top, mod)
                    bindings[target_name] = mod
        elif isinstance(child, ast.ImportFrom) and child.module and child.level == 0:
            mod = None
            if child.module == "unittest":
                mod = unittest
            elif child.module == "unittest.case":
                mod = unittest.case
            elif child.module in sys.modules:
                mod = sys.modules[child.module]
            elif cache is not None:
                mod = cache.resolve_module(child.module)
            if mod is not None:
                for alias in child.names:
                    if alias.name == "*":
                        continue
                    val = _safe_module_attr(mod, alias.name, _MISSING)
                    if val is _MISSING and cache is not None:
                        val = cache.resolve_module(f"{child.module}.{alias.name}")
                    if val is not _MISSING and val is not None:
                        bindings[alias.asname or alias.name] = val
    return bindings


def _fn_param_names(fn_node) -> tuple[str, ...]:
    if not isinstance(fn_node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
        return ()
    args = fn_node.args
    names = [a.arg for a in (*args.posonlyargs, *args.args, *args.kwonlyargs)]
    if args.vararg:
        names.append(args.vararg.arg)
    if args.kwarg:
        names.append(args.kwarg.arg)
    return tuple(names)


def _is_staticmethod_node(fn_node, owner_cls) -> bool:
    if any(named(d) == "staticmethod" for d in getattr(fn_node, "decorator_list", ())):
        return True
    name = getattr(fn_node, "name", None)
    if owner_cls is not None and name:
        return isinstance(owner_cls.__dict__.get(name), staticmethod)
    return False


def _walk_value_nodes(node):
    """Yield AST nodes in `node` excluding pure type annotations."""
    queue = collections.deque([node])
    while queue:
        cur = queue.popleft()
        yield cur
        if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for arg in (*cur.args.posonlyargs, *cur.args.args, *cur.args.kwonlyargs):
                queue.append(arg)
            if cur.args.vararg:
                queue.append(cur.args.vararg)
            if cur.args.kwarg:
                queue.append(cur.args.kwarg)
            for expr in (*cur.args.defaults, *(d for d in cur.args.kw_defaults if d is not None)):
                queue.append(expr)
            queue.extend(cur.decorator_list)
            queue.extend(cur.body)
        elif isinstance(cur, ast.arg):
            continue
        elif isinstance(cur, ast.AnnAssign):
            queue.append(cur.target)
            if cur.value is not None:
                queue.append(cur.value)
        else:
            queue.extend(ast.iter_child_nodes(cur))


def _resolve_expr(
    node,
    env,
    cls_obj=None,
    owner_cls=None,
    local_env=None,
    receiver_names=(),
    local_types=None,
    fixture_attr_types=None,
):
    """Resolve an AST expression to its runtime object using safe static inspection (never raises)."""
    if isinstance(node, ast.Name):
        if local_env and node.id in local_env:
            return local_env[node.id]
        if node.id in env:
            return env[node.id]
        return _safe_module_attr(builtins, node.id, None)
    if isinstance(node, ast.Subscript):
        base = _resolve_expr(
            node.value, env, cls_obj=cls_obj, owner_cls=owner_cls,
            local_env=local_env, receiver_names=receiver_names,
            local_types=local_types, fixture_attr_types=fixture_attr_types,
        )
        if isinstance(node.slice, ast.Constant):
            key = node.slice.value
            if isinstance(base, (dict, types.MappingProxyType)) and key in base:
                return base[key]
            if isinstance(base, (list, tuple)) and isinstance(key, int) and -len(base) <= key < len(base):
                return base[key]
        return None
    if isinstance(node, ast.Attribute):
        if isinstance(node.value, ast.Name):
            if local_types and node.value.id in local_types:
                return _safe_module_attr(local_types[node.value.id], node.attr, None)
            if node.value.id in receiver_names and fixture_attr_types and node.attr in fixture_attr_types:
                return fixture_attr_types[node.attr]
            if cls_obj is not None and node.value.id in receiver_names:
                found = _safe_module_attr(cls_obj, node.attr, None)
                if found is not None:
                    return found
        if (
            isinstance(node.value, ast.Attribute)
            and isinstance(node.value.value, ast.Name)
            and node.value.value.id in receiver_names
            and fixture_attr_types
            and node.value.attr in fixture_attr_types
        ):
            return _safe_module_attr(fixture_attr_types[node.value.attr], node.attr, None)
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
                    local_env=local_env, receiver_names=receiver_names,
                    local_types=local_types, fixture_attr_types=fixture_attr_types,
                )
                if isinstance(cand, type):
                    explicit_cls = cand
            pivot = explicit_cls or owner_cls
            if pivot is not None and pivot in mro:
                start = mro.index(pivot) + 1
            for base in mro[start:]:
                if node.attr in base.__dict__:
                    return _safe_module_attr(base, node.attr, None)
            return None
        if isinstance(node.value, ast.Call):
            ctor = _resolve_expr(
                node.value.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                local_env=local_env, receiver_names=receiver_names,
                local_types=local_types, fixture_attr_types=fixture_attr_types,
            )
            if isinstance(ctor, type):
                return _safe_module_attr(ctor, node.attr, None)
        base = _resolve_expr(
            node.value, env, cls_obj=cls_obj, owner_cls=owner_cls,
            local_env=local_env, receiver_names=receiver_names,
            local_types=local_types, fixture_attr_types=fixture_attr_types,
        )
        if base is not None and not _is_mock(base):
            return _safe_module_attr(base, node.attr, None)
    return None


def _resolve_call_owner_cls(
    func_node, callee, env, cls_obj, owner_cls, local_env, receiver_names, local_types, fixture_attr_types=None
):
    if isinstance(func_node, ast.Attribute):
        val = func_node.value
        if isinstance(val, ast.Name):
            if local_types and val.id in local_types:
                return local_types[val.id]
            if cls_obj is not None and val.id in receiver_names:
                return cls_obj
        if (
            isinstance(val, ast.Attribute)
            and isinstance(val.value, ast.Name)
            and val.value.id in receiver_names
            and fixture_attr_types
            and val.attr in fixture_attr_types
        ):
            bound = fixture_attr_types[val.attr]
            return bound if isinstance(bound, type) else cls_obj
        if isinstance(val, ast.Call):
            if isinstance(val.func, ast.Name) and val.func.id == "super":
                return cls_obj
            ctor = _resolve_expr(
                val.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                local_env=local_env, receiver_names=receiver_names,
                local_types=local_types, fixture_attr_types=fixture_attr_types,
            )
            if isinstance(ctor, type):
                return ctor
        base = _resolve_expr(
            val, env, cls_obj=cls_obj, owner_cls=owner_cls,
            local_env=local_env, receiver_names=receiver_names,
            local_types=local_types, fixture_attr_types=fixture_attr_types,
        )
        if isinstance(base, type):
            return base
        if base is not None and not inspect.ismodule(base) and not _is_mock(base):
            return type(base)
    if inspect.ismethod(callee):
        self_obj = _static_attr(callee, "__self__", None)
        if isinstance(self_obj, type):
            return self_obj
        if self_obj is not None and not _is_mock(self_obj):
            return type(self_obj)
    return cls_obj


def _eval_const_strings(expr, const_strs: dict[str, set[str]], *, env=None, cls_obj=None, local_env=None, receiver_names=()) -> set[str] | None:
    if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
        return {expr.value}
    if isinstance(expr, ast.Name) and expr.id in const_strs:
        return set(const_strs[expr.id])
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Add):
        left = _eval_const_strings(expr.left, const_strs, env=env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names)
        right = _eval_const_strings(expr.right, const_strs, env=env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names)
        if left is not None and right is not None and len(left) * len(right) <= 64:
            return {a + b for a in left for b in right}
        return None
    if isinstance(expr, ast.JoinedStr):
        acc = {""}
        for part in expr.values:
            if isinstance(part, ast.Constant) and isinstance(part.value, str):
                acc = {s + part.value for s in acc}
            elif isinstance(part, ast.FormattedValue) and part.format_spec is None and part.conversion == -1:
                inner = _eval_const_strings(part.value, const_strs, env=env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names)
                if inner is None or len(acc) * len(inner) > 64:
                    return None
                acc = {a + b for a in acc for b in inner}
            else:
                return None
        return acc
    if isinstance(expr, ast.Attribute) and env is not None:
        resolved = _resolve_expr(expr, env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names)
        if isinstance(resolved, str):
            return {resolved}
    return None


def _seed_iter_strings(target, seq, const_strs: dict[str, set[str]]):
    """Extract constant string sets from a concrete Python sequence or AST sequence into `const_strs`."""
    if isinstance(target, ast.Name):
        vals = set()
        for item in seq:
            if isinstance(item, str):
                vals.add(item)
            elif isinstance(item, ast.Constant) and isinstance(item.value, str):
                vals.add(item.value)
            else:
                return
        if vals:
            const_strs.setdefault(target.id, set()).update(vals)
    elif isinstance(target, (ast.Tuple, ast.List)):
        slots = [set() for _ in target.elts]
        ok_slots = [True] * len(target.elts)
        for item in seq:
            if isinstance(item, (ast.Tuple, ast.List)):
                sub_items = item.elts
            elif isinstance(item, (tuple, list)):
                sub_items = item
            else:
                return
            if len(sub_items) != len(slots):
                return
            for idx, sub in enumerate(sub_items):
                if isinstance(sub, str):
                    slots[idx].add(sub)
                elif isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                    slots[idx].add(sub.value)
                else:
                    ok_slots[idx] = False
        for t_elt, ok_s, vals in zip(target.elts, ok_slots, slots):
            if ok_s and vals and isinstance(t_elt, ast.Name):
                const_strs.setdefault(t_elt.id, set()).update(vals)


def _collect_const_strings(
    fn_node, env, cls_obj, local_env, receiver_names, *, seed_params: dict[str, set[str]] | None = None
) -> dict[str, set[str]]:
    """Collect local variables bound to finite sets of constant strings (assignments, tuple tables, and `_testMethodName`)."""
    const_strs: dict[str, set[str]] = {k: set(v) for k, v in (seed_params or {}).items()}
    case_ctor_args: dict[str, list[ast.AST]] = {}

    for node in ast.walk(fn_node):
        if isinstance(node, ast.For):
            if isinstance(node.iter, (ast.List, ast.Tuple, ast.Set)):
                _seed_iter_strings(node.target, node.iter.elts, const_strs)
            elif isinstance(node.iter, (ast.Attribute, ast.Name)):
                resolved_iter = _resolve_expr(
                    node.iter, env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names,
                )
                if isinstance(resolved_iter, (tuple, list, set, frozenset)):
                    _seed_iter_strings(node.target, resolved_iter, const_strs)
        elif isinstance(node, ast.Assign) and isinstance(node.value, ast.Call) and node.value.args:
            # Track `case = cls(name)` so `case._testMethodName` resolves generically from `name`.
            ctor_expr = node.value.func
            ctor_resolved = _resolve_expr(ctor_expr, env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names)
            is_tc_ctor = (
                (isinstance(ctor_resolved, type) and issubclass(ctor_resolved, unittest.TestCase))
                or (isinstance(ctor_expr, ast.Name) and ctor_expr.id in receiver_names and cls_obj is not None)
            )
            if is_tc_ctor:
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        case_ctor_args.setdefault(t.id, []).append(node.value.args[0])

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
            res = _eval_const_strings(val, const_strs, env=env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names)
            if (
                res is None
                and isinstance(val, ast.Attribute)
                and val.attr == "_testMethodName"
                and isinstance(val.value, ast.Name)
                and val.value.id in case_ctor_args
            ):
                acc = set()
                ok = True
                for arg_expr in case_ctor_args[val.value.id]:
                    part = _eval_const_strings(arg_expr, const_strs, env=env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names)
                    if part is None:
                        ok = False
                        break
                    acc.update(part)
                if ok and acc:
                    res = acc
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


def _collect_local_types(fn_node, env, cls_obj, owner_cls, local_env, receiver_names) -> dict[str, type]:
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


def _collect_fixture_attr_types(fixtures, cls_obj, cache: _FileAstCache) -> dict[str, object]:
    """Track `self.<attr> = SomeClass(...)` and `cls.<attr> = mod_or_cls` bindings inside fixtures."""
    attr_types = {}
    for fixture in fixtures:
        if fixture is None:
            continue
        for layer in _iter_callable_layers(fixture, tree=cache.tree):
            entry = _callable_entry(layer)
            if entry is None or _is_mock(entry):
                continue
            env = _static_attr(entry, "__globals__", {})
            if not isinstance(env, dict):
                continue
            for fn_node in cache.function_nodes(entry):
                local_env = _local_imports(fn_node, cache)
                param_names = _fn_param_names(fn_node)
                for node in ast.walk(fn_node):
                    if not isinstance(node, ast.Assign):
                        continue
                    bound = None
                    if isinstance(node.value, ast.Call):
                        resolved = _resolve_expr(
                            node.value.func, env, cls_obj=cls_obj, owner_cls=cls_obj,
                            local_env=local_env, receiver_names=param_names,
                        )
                        if isinstance(resolved, type):
                            bound = resolved
                    else:
                        resolved = _resolve_expr(
                            node.value, env, cls_obj=cls_obj, owner_cls=cls_obj,
                            local_env=local_env, receiver_names=param_names,
                        )
                        if isinstance(resolved, type) or inspect.ismodule(resolved):
                            bound = resolved
                    if bound is not None:
                        for t in node.targets:
                            if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id in param_names[:1]:
                                attr_types[t.attr] = bound
    return attr_types


def _return_classes_of(func_obj, cls_obj, cache: _FileAstCache) -> list[type]:
    classes = []
    entry = _callable_entry(func_obj)
    if entry is None or _is_mock(entry):
        return classes
    env = _static_attr(entry, "__globals__", {})
    if not isinstance(env, dict):
        return classes
    for fn_node in cache.function_nodes(entry):
        local_env = _local_imports(fn_node, cache)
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
    if entry is None or _is_mock(entry):
        return {}
    code = _static_attr(entry, "__code__", None)
    closure = _static_attr(entry, "__closure__", None)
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
    return _value_has_skip(se, cls_obj, cache, visited)


def _partial_has_skip(obj, cls_obj, cache: _FileAstCache, visited: set, *, check_skip_decorators: bool = False) -> bool:
    if not isinstance(obj, (functools.partial, functools.partialmethod)):
        return False
    if _is_skip_callable(obj.func):
        return True
    if check_skip_decorators and _in_identity(_unwrap_callable(obj.func), SKIP_DECORATORS):
        return True
    for arg in (*obj.args, *(obj.keywords.values() if obj.keywords else ())):
        if _value_has_skip(arg, cls_obj, cache, visited, check_skip_decorators=check_skip_decorators):
            return True
    return _body_or_callees_skip(obj.func, cls_obj, cache, visited, check_skip_decorators=check_skip_decorators)


def _class_hooks_skip(
    cls_val: type, cache: _FileAstCache, visited: set, *, check_skip_decorators: bool = False
) -> bool:
    """Inspect protocol/lifecycle hooks (`__new__`, `__init__`, `__enter__`, `__call__`, etc.) on a project-local class."""
    if not isinstance(cls_val, type):
        return False
    if _is_skip_exception(cls_val):
        return True
    if not _is_project_obj(cls_val, cache.tree):
        return False
    cache_key = (id(cls_val), check_skip_decorators)
    if cache_key in cache._class_skip_cache:
        return cache._class_skip_cache[cache_key]
    cache._class_skip_cache[cache_key] = False
    for hook_name in CLASS_PROTOCOL_HOOKS:
        if issubclass(cls_val, unittest.TestCase) and hook_name in ("__init__", "__call__"):
            continue
        hook = _static_attr(cls_val, hook_name, None)
        if hook is None or hook is _static_attr(object, hook_name, None):
            continue
        if _is_skip_callable(hook):
            cache._class_skip_cache[cache_key] = True
            return True
        if _body_or_callees_skip(hook, cls_val, cache, visited, check_skip_decorators=check_skip_decorators):
            cache._class_skip_cache[cache_key] = True
            return True
    return False


def _value_has_skip(
    val,
    cls_obj,
    cache: _FileAstCache,
    visited: set,
    *,
    check_skip_decorators: bool = False,
    fixture_attr_types: dict[str, object] | None = None,
    depth: int = 0,
    seen_containers: set | None = None,
) -> bool:
    """Clean structural check: does a resolved runtime value represent or reach a skip/SkipTest?"""
    if val is None or depth > 4:
        return False
    if _is_skip_callable(val) or _is_skip_exception(val):
        return True
    if check_skip_decorators and _in_identity(_unwrap_callable(val), SKIP_DECORATORS):
        return True
    if _is_mock(val):
        return _mock_has_skip_side_effect(val, cls_obj, cache, visited)
    if isinstance(val, (functools.partial, functools.partialmethod)):
        return _partial_has_skip(val, cls_obj, cache, visited, check_skip_decorators=check_skip_decorators)
    if isinstance(val, property):
        for accessor in (val.fget, val.fset, val.fdel):
            if accessor is not None and _body_or_callees_skip(
                accessor, cls_obj, cache, visited, check_skip_decorators=check_skip_decorators
            ):
                return True
        return False
    if isinstance(val, type):
        return _class_hooks_skip(val, cache, visited, check_skip_decorators=check_skip_decorators)
    if isinstance(val, (list, tuple, set, frozenset)):
        if seen_containers is None:
            seen_containers = set()
        if id(val) in seen_containers:
            return False
        seen_containers.add(id(val))
        for idx, elt in enumerate(val):
            if idx >= MAX_CONTAINER_ITEMS:
                break
            if _value_has_skip(
                elt, cls_obj, cache, visited,
                check_skip_decorators=check_skip_decorators, depth=depth + 1, seen_containers=seen_containers,
            ):
                return True
        return False
    if isinstance(val, (dict, types.MappingProxyType)):
        if seen_containers is None:
            seen_containers = set()
        if id(val) in seen_containers:
            return False
        seen_containers.add(id(val))
        for idx, item_val in enumerate(val.values()):
            if idx >= MAX_CONTAINER_ITEMS:
                break
            if _value_has_skip(
                item_val, cls_obj, cache, visited,
                check_skip_decorators=check_skip_decorators, depth=depth + 1, seen_containers=seen_containers,
            ):
                return True
        return False
    if callable(val) and not inspect.ismodule(val):
        has_wrapped = _static_attr(val, "__wrapped__", None) is not None
        if not has_wrapped and _is_stdlib_or_builtin(val):
            return False
        if has_wrapped or _is_project_obj(val, cache.tree):
            for layer in _iter_callable_layers(val, tree=cache.tree):
                if _body_or_callees_skip(
                    layer, cls_obj, cache, visited,
                    check_skip_decorators=check_skip_decorators,
                    fixture_attr_types=fixture_attr_types,
                ):
                    return True
    return False


def _match_const_str_args(
    call_node, target_fn_node, const_strs, env, cls_obj, local_env, receiver_names, *, is_bound_method: bool
) -> dict[str, set[str]]:
    """Propagate concrete string arguments from caller to callee so `getattr(self, f'_floor_{key}')` resolves."""
    pos_params = [a.arg for a in (*target_fn_node.args.posonlyargs, *target_fn_node.args.args)]
    if is_bound_method and pos_params:
        pos_params = pos_params[1:]
    out: dict[str, set[str]] = {}
    for idx, arg in enumerate(call_node.args):
        if isinstance(arg, ast.Starred) or idx >= len(pos_params):
            continue
        vals = _eval_const_strings(arg, const_strs, env=env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names)
        if vals:
            out[pos_params[idx]] = vals
    for kw in call_node.keywords:
        if kw.arg is None:
            continue
        vals = _eval_const_strings(kw.value, const_strs, env=env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names)
        if vals:
            out[kw.arg] = vals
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
    enclosing_env: dict | None = None,
    enclosing_types: dict | None = None,
    testcase_receivers: frozenset[str] | None = None,
    fixture_attr_types: dict[str, type] | None = None,
    const_str_params: dict[str, set[str]] | None = None,
) -> bool:
    local_env = {}
    if enclosing_env:
        local_env.update(enclosing_env)
    if closure_env:
        local_env.update(closure_env)
    local_env.update(_local_imports(fn_node, cache))

    param_names = _fn_param_names(fn_node)
    if testcase_receivers is not None:
        tc_receivers = testcase_receivers
    elif (
        owner_cls is not None
        and cls_obj is not None
        and issubclass(cls_obj, unittest.TestCase)
        and param_names
        and not _is_staticmethod_node(fn_node, owner_cls)
    ):
        tc_receivers = frozenset({param_names[0]})
    else:
        tc_receivers = frozenset()
    receiver_names = tuple(dict.fromkeys((*param_names, *tc_receivers)))

    local_types = dict(enclosing_types) if enclosing_types else {}
    local_types.update(
        _collect_local_types(fn_node, env, cls_obj, owner_cls, local_env, receiver_names)
    )
    const_strs = _collect_const_strings(
        fn_node, env, cls_obj, local_env, receiver_names, seed_params=const_str_params,
    )

    # Track simple local aliases (e.g. `engaged = SomeClass._engaged_card`) and tuple-pair bindings for `getattr(*pair)`.
    local_pair_bindings: dict[str, list[tuple[ast.AST, ast.AST]]] = {}
    for child in ast.walk(fn_node):
        if isinstance(child, ast.Assign):
            resolved_rhs = _resolve_expr(
                child.value, env, cls_obj=cls_obj, owner_cls=owner_cls,
                local_env=local_env, receiver_names=receiver_names,
                local_types=local_types, fixture_attr_types=fixture_attr_types,
            )
            if resolved_rhs is not None:
                for t in child.targets:
                    if isinstance(t, ast.Name) and t.id not in local_env:
                        local_env[t.id] = resolved_rhs
            # Extract static 2-tuples (or IfExp of 2-tuples) for `getattr(*where)`.
            branches = [child.value.body, child.value.orelse] if isinstance(child.value, ast.IfExp) else [child.value]
            if all(isinstance(b, (ast.Tuple, ast.List)) and len(b.elts) == 2 for b in branches):
                pairs = [(b.elts[0], b.elts[1]) for b in branches]
                for t in child.targets:
                    if isinstance(t, ast.Name):
                        local_pair_bindings.setdefault(t.id, []).extend(pairs)

    # Collect Call.func nodes that carry constant string args so we inspect them WITH those args (not twice).
    call_funcs_with_str_args: set[int] = set()
    for child in _walk_value_nodes(fn_node):
        if isinstance(child, ast.Call):
            has_str_arg = any(
                not isinstance(a, ast.Starred)
                and _eval_const_strings(a, const_strs, env=env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names) is not None
                for a in child.args
            ) or any(
                kw.arg is not None
                and _eval_const_strings(kw.value, const_strs, env=env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names) is not None
                for kw in child.keywords
            )
            if has_str_arg:
                call_funcs_with_str_args.add(id(child.func))

    local_nested_funcs = {}
    nested_param_names = set(param_names)
    for child in ast.walk(fn_node):
        if child is fn_node:
            continue
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
            local_nested_funcs.setdefault(child.name, []).append(child)
            nested_param_names.update(_fn_param_names(child))
        elif isinstance(child, ast.Lambda):
            nested_param_names.update(_fn_param_names(child))
        elif isinstance(child, ast.Assign) and isinstance(child.value, ast.Lambda):
            for t in child.targets:
                if isinstance(t, ast.Name):
                    local_nested_funcs.setdefault(t.id, []).append(child.value)
        elif isinstance(child, ast.AnnAssign) and isinstance(child.value, ast.Lambda) and isinstance(child.target, ast.Name):
            local_nested_funcs.setdefault(child.target.id, []).append(child.value)

    def _check_getattr_pair(obj_expr, attr_expr) -> bool:
        attr_strs = _eval_const_strings(
            attr_expr, const_strs, env=env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names,
        )
        if attr_strs is not None:
            if any(s in FORBIDDEN_SKIP_NAMES or s in SKIP_ATTRS or s in SKIP_NAMES for s in attr_strs):
                return True
            target_owner = None
            if isinstance(obj_expr, ast.Name) and obj_expr.id in tc_receivers:
                target_owner = cls_obj
            elif isinstance(obj_expr, ast.Name) and obj_expr.id in local_types:
                target_owner = local_types[obj_expr.id]
            elif isinstance(obj_expr, ast.Call):
                ctor = _resolve_expr(
                    obj_expr.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                    local_env=local_env, receiver_names=receiver_names,
                    local_types=local_types, fixture_attr_types=fixture_attr_types,
                )
                if isinstance(ctor, type):
                    target_owner = ctor
                elif isinstance(obj_expr.func, ast.Name) and obj_expr.func.id in param_names and cls_obj is not None:
                    target_owner = cls_obj
            else:
                obj_res = _resolve_expr(
                    obj_expr, env, cls_obj=cls_obj, owner_cls=owner_cls,
                    local_env=local_env, receiver_names=receiver_names,
                    local_types=local_types, fixture_attr_types=fixture_attr_types,
                )
                if isinstance(obj_res, type) or inspect.ismodule(obj_res):
                    target_owner = obj_res
                elif obj_res is not None and not _is_mock(obj_res):
                    target_owner = type(obj_res)
            if target_owner is not None:
                for attr_name in attr_strs:
                    target_member = _safe_module_attr(target_owner, attr_name, None)
                    if target_member is not None and _value_has_skip(
                        target_member,
                        target_owner if isinstance(target_owner, type) else cls_obj,
                        cache, visited, check_skip_decorators=check_skip_decorators,
                    ):
                        return True
            return False
        return _expr_targets_testcase_or_unittest(
            obj_expr, env, cls_obj, owner_cls, local_env, tc_receivers, local_types
        )

    for node in _walk_value_nodes(fn_node):
        # Rule S1: Any direct or aliased reference to skipTest, SkipTest, unittest skip flags, or unsafe __subclasses__.
        if isinstance(node, ast.Name):
            if node.id in FORBIDDEN_SKIP_NAMES:
                return True
            if id(node) not in call_funcs_with_str_args:
                resolved = _resolve_expr(
                    node, env, cls_obj=cls_obj, owner_cls=owner_cls,
                    local_env=local_env, receiver_names=receiver_names,
                    local_types=local_types, fixture_attr_types=fixture_attr_types,
                )
                if resolved is not None and _value_has_skip(
                    resolved, cls_obj, cache, visited, check_skip_decorators=check_skip_decorators
                ):
                    return True

        elif isinstance(node, ast.Attribute):
            if node.attr in FORBIDDEN_SKIP_NAMES or node.attr in SKIP_ATTRS:
                return True
            if node.attr == "__subclasses__":
                sub_base = _resolve_expr(
                    node.value, env, cls_obj=cls_obj, owner_cls=owner_cls,
                    local_env=local_env, receiver_names=receiver_names,
                    local_types=local_types, fixture_attr_types=fixture_attr_types,
                )
                is_safe_project_sub = (
                    isinstance(sub_base, type)
                    and _is_project_obj(sub_base, cache.tree)
                    and not issubclass(sub_base, (unittest.SkipTest, unittest.TestCase))
                )
                is_safe_nested_param = (
                    isinstance(node.value, ast.Name)
                    and node.value.id in nested_param_names
                    and not any(
                        isinstance(other, ast.Name) and other.id in {"BaseException", "Exception", "object"}
                        for other in _walk_value_nodes(fn_node)
                    )
                )
                if not is_safe_project_sub and not is_safe_nested_param:
                    return True
            if node.attr == "__getattribute__":
                if _expr_targets_testcase_or_unittest(
                    node.value, env, cls_obj, owner_cls, local_env, tc_receivers, local_types
                ):
                    return True
            if id(node) not in call_funcs_with_str_args:
                resolved = _resolve_expr(
                    node, env, cls_obj=cls_obj, owner_cls=owner_cls,
                    local_env=local_env, receiver_names=receiver_names,
                    local_types=local_types, fixture_attr_types=fixture_attr_types,
                )
                if resolved is not None:
                    target_owner = _resolve_call_owner_cls(
                        node, resolved, env, cls_obj, owner_cls, local_env, receiver_names, local_types, fixture_attr_types
                    )
                    if _value_has_skip(
                        resolved, target_owner, cache, visited,
                        check_skip_decorators=check_skip_decorators,
                        fixture_attr_types=fixture_attr_types if target_owner is cls_obj else None,
                    ):
                        return True

        elif isinstance(node, ast.Call):
            fn_name = named(node.func)
            # Fail closed on dynamic code execution.
            if isinstance(node.func, ast.Name) and node.func.id in {"eval", "exec", "compile"}:
                return True
            if check_skip_decorators and fn_name in SKIP_NAMES:
                return True

            # Dynamic attribute lookup: getattr / inspect.getattr_static / __getattribute__ / attrgetter / methodcaller.
            callee_resolved = _resolve_expr(
                node.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                local_env=local_env, receiver_names=receiver_names,
                local_types=local_types, fixture_attr_types=fixture_attr_types,
            )
            is_getattr_call = (
                not isinstance(node.func, ast.Call)
                and (
                    fn_name == "getattr"
                    or callee_resolved is getattr
                    or callee_resolved is inspect.getattr_static
                )
            )
            if is_getattr_call:
                if len(node.args) == 1 and isinstance(node.args[0], ast.Starred) and isinstance(node.args[0].value, ast.Name):
                    pairs = local_pair_bindings.get(node.args[0].value.id)
                    if not pairs:
                        return True
                    if any(_check_getattr_pair(o, a) for o, a in pairs):
                        return True
                elif len(node.args) < 2:
                    return True
                else:
                    if _check_getattr_pair(node.args[0], node.args[1]):
                        return True

            if callee_resolved in (operator.attrgetter, operator.methodcaller):
                for arg in node.args:
                    astr = _eval_const_strings(arg, const_strs, env=env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names)
                    if astr is None or any(
                        part in FORBIDDEN_SKIP_NAMES or part in SKIP_ATTRS or part in SKIP_NAMES
                        for s in astr for part in s.split(".")
                    ):
                        return True

            # setattr setting skip attributes or replacing skipTest.
            if fn_name == "setattr" and len(node.args) >= 2:
                attr_strs = _eval_const_strings(
                    node.args[1], const_strs, env=env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names,
                )
                if attr_strs and any(s in SKIP_ATTRS or s in FORBIDDEN_SKIP_NAMES for s in attr_strs):
                    return True

            # Call via returned factory class: `make_gate().check(...)`.
            if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Call):
                ctor = _resolve_expr(
                    node.func.value.func, env, cls_obj=cls_obj, owner_cls=owner_cls,
                    local_env=local_env, receiver_names=receiver_names,
                    local_types=local_types, fixture_attr_types=fixture_attr_types,
                )
                if ctor is not None and not isinstance(ctor, type) and not _is_mock(ctor):
                    for ret_cls in _return_classes_of(ctor, cls_obj, cache):
                        if _class_hooks_skip(ret_cls, cache, visited, check_skip_decorators=check_skip_decorators):
                            return True
                        ret_method = _safe_module_attr(ret_cls, node.func.attr, None)
                        if ret_method is not None and _value_has_skip(
                            ret_method, ret_cls, cache, visited, check_skip_decorators=check_skip_decorators
                        ):
                            return True

            # Inspect callee with propagated constant string arguments (e.g. `self._drive("no_silent_suffering")`).
            if callee_resolved is not None and not _is_mock(callee_resolved):
                if isinstance(callee_resolved, type):
                    if id(node.func) in call_funcs_with_str_args and _class_hooks_skip(
                        callee_resolved, cache, visited, check_skip_decorators=check_skip_decorators
                    ):
                        return True
                else:
                    callee_cls = _resolve_call_owner_cls(
                        node.func, callee_resolved, env, cls_obj, owner_cls, local_env, receiver_names, local_types, fixture_attr_types
                    )
                    is_bound = isinstance(node.func, ast.Attribute) and (
                        inspect.ismethod(callee_resolved)
                        or (callee_cls is not None and _safe_module_attr(callee_cls, node.func.attr, None) is not None
                            and not isinstance(_static_attr(callee_cls, node.func.attr, None), staticmethod))
                    )
                    if _is_skip_callable(callee_resolved):
                        return True
                    if check_skip_decorators and _in_identity(_unwrap_callable(callee_resolved), SKIP_DECORATORS):
                        return True
                    has_wrapped = _static_attr(callee_resolved, "__wrapped__", None) is not None
                    if has_wrapped or _is_project_obj(callee_resolved, cache.tree):
                        for layer in _iter_callable_layers(callee_resolved, tree=cache.tree):
                            layer_nodes = cache.function_nodes(layer)
                            str_args = {}
                            if layer_nodes:
                                str_args = _match_const_str_args(
                                    node, layer_nodes[0], const_strs, env, cls_obj, local_env, receiver_names,
                                    is_bound_method=is_bound,
                                )
                            if (str_args or id(node.func) in call_funcs_with_str_args) and _body_or_callees_skip(
                                layer, callee_cls, cache, visited,
                                check_skip_decorators=check_skip_decorators,
                                fixture_attr_types=fixture_attr_types if callee_cls is cls_obj else None,
                                const_str_params=str_args or None,
                            ):
                                return True

            # Dynamic `getattr(obj, attr)(...)` where `attr` was dynamic and `self` is passed as an argument.
            if isinstance(node.func, ast.Call) and named(node.func.func) == "getattr" and len(node.func.args) >= 2:
                attr_strs = _eval_const_strings(
                    node.func.args[1], const_strs, env=env, cls_obj=cls_obj, local_env=local_env, receiver_names=receiver_names,
                )
                if attr_strs is None and any(isinstance(a, ast.Name) and a.id in tc_receivers for a in node.args):
                    return True

            # Unresolved callable handed the TestCase receiver (`self`/`cls`) fails closed
            # (excluding verified `getattr(...)()`, nested local functions, and helper callback params).
            if callee_resolved is None:
                is_verified_getattr = isinstance(node.func, ast.Call) and named(node.func.func) == "getattr"
                is_local_nested = isinstance(node.func, ast.Name) and node.func.id in local_nested_funcs
                is_helper_param = isinstance(node.func, ast.Name) and node.func.id in param_names and node.func.id not in tc_receivers
                if (
                    tc_receivers
                    and not is_verified_getattr
                    and not is_local_nested
                    and not is_helper_param
                    and any(isinstance(arg, ast.Name) and arg.id in tc_receivers for arg in node.args)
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
    fixture_attr_types: dict[str, type] | None = None,
    const_str_params: dict[str, set[str]] | None = None,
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
    str_key = tuple(sorted((k, frozenset(v)) for k, v in (const_str_params or {}).items()))
    key = (id(code), id(cls_obj), check_skip_decorators, str_key)
    if key in visited:
        return False
    visited.add(key)

    fn_nodes = cache.function_nodes(entry)
    if not fn_nodes:
        return False

    env = _static_attr(entry, "__globals__", {})
    if not isinstance(env, dict):
        env = {}
    closure_bindings = _closure_env(entry)
    owner_cls = None
    if isinstance(cls_obj, type):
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
            fixture_attr_types=fixture_attr_types,
            const_str_params=const_str_params,
        ):
            return True
    return False


def _module_binding_is_skip_decorator(name: str, mod, cache: _FileAstCache, seen_names: set) -> bool:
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
    mod_env = vars(mod) if mod is not None else {}
    if named(decorator) in SKIP_NAMES:
        return True
    if isinstance(decorator, ast.Call):
        for kw in decorator.keywords:
            if kw.arg == "side_effect":
                if _inspect_ast_node_for_skips(
                    kw.value, mod_env, cls_obj, None, cache, visited, check_skip_decorators=True
                ):
                    return True
    target = decorator.func if isinstance(decorator, ast.Call) else decorator
    if isinstance(target, ast.Lambda):
        return _inspect_ast_node_for_skips(
            target, mod_env, cls_obj, None, cache, visited, check_skip_decorators=True
        )
    if isinstance(target, ast.Name) and mod is not None:
        if _module_binding_is_skip_decorator(target.id, mod, cache, set()):
            return True
    resolved = _resolve_expr(target, mod_env, cls_obj=cls_obj)
    if resolved is None:
        return True
    if _in_identity(resolved, SKIP_DECORATORS):
        return True
    if _has_runtime_skip(resolved, tree=cache.tree):
        return True
    if isinstance(resolved, type):
        return _class_hooks_skip(resolved, cache, visited, check_skip_decorators=True)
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
    mod = _static_attr(entry, "__module__", "") or ""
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

    fixture_names = ("setUp", "setUpClass", "tearDown", "tearDownClass")
    if issubclass(cls_obj, unittest.IsolatedAsyncioTestCase):
        fixture_names = (*fixture_names, "asyncSetUp", "asyncTearDown")
    fixtures = []
    for fname in fixture_names:
        val = _safe_module_attr(cls_obj, fname, None)
        if val is not None:
            fixtures.append(val)
    for mfname in ("setUpModule", "tearDownModule"):
        mval = _safe_module_attr(mod, mfname, None)
        if mval is not None:
            fixtures.append(mval)

    fixture_attr_types = _collect_fixture_attr_types(fixtures, cls_obj, cache)

    test_roots = [live_fn]
    if raw_method is not None and raw_method is not live_fn:
        test_roots.append(raw_method)
    for root_fn in test_roots:
        for layer in _iter_callable_layers(root_fn, tree=cache.tree):
            if _has_runtime_skip(layer, tree=cache.tree):
                return True
            if not _is_readable_or_trusted_layer(layer, cache.tree):
                return True
            if _body_or_callees_skip(layer, cls_obj, cache, visited, fixture_attr_types=fixture_attr_types):
                return True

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
            if _body_or_callees_skip(layer, cls_obj, cache, visited, fixture_attr_types=fixture_attr_types):
                return True
    return False


def _wrapper_calls_name(fn_node, name: str) -> bool:
    """True only when `fn_node` invokes `name(...)` or `self.<name>(...)` directly as an ast.Call callee."""
    for n in ast.walk(fn_node):
        if isinstance(n, ast.Call):
            if isinstance(n.func, ast.Name) and n.func.id == name:
                return True
            if isinstance(n.func, ast.Attribute) and n.func.attr == name:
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

        wrapped = _static_attr(raw, "__wrapped__", None) or (
            _static_attr(fn, "__wrapped__", None) if fn is not None else None
        )
        if wrapped is not None and (_is_trusted_wrapper(raw) or _is_stdlib_or_builtin(raw)):
            if id(wrapped) not in seen:
                queue.append(wrapped)
            continue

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


def _is_real_coroutine_runner(func_expr, env, local_env, cache: _FileAstCache) -> bool:
    resolved = _resolve_expr(func_expr, env, local_env=local_env)
    if resolved is asyncio.run:
        return True
    if resolved is not None and _is_project_obj(resolved, cache.tree):
        return False
    if isinstance(func_expr, ast.Attribute) and func_expr.attr in COROUTINE_RUNNER_NAMES:
        if resolved is None:
            return True
        return _is_stdlib_or_builtin(resolved)
    if resolved is not None and _is_stdlib_or_builtin(resolved):
        return _static_attr(resolved, "__name__", None) in COROUTINE_RUNNER_NAMES
    return False


def _expr_calls_any_target(expr, target_names: set[str], coro_vars: set[str]) -> bool:
    if isinstance(expr, ast.Name) and expr.id in coro_vars:
        return True
    if isinstance(expr, ast.Call):
        if isinstance(expr.func, ast.Name) and expr.func.id in target_names:
            return True
        if isinstance(expr.func, ast.Attribute) and expr.func.attr in target_names:
            return True
    return False


def _sync_wrapper_runs_coroutine(live_fn, raw_method, method_node, cache: _FileAstCache) -> bool:
    """Confirm a sync wrapper over `async def test_*` passes `fn(...)` to a real coroutine runner."""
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
        env = _static_attr(entry, "__globals__", {})
        if not isinstance(env, dict):
            env = {}
        closure_bindings = _closure_env(entry)
        target_names = {
            name for name, val in closure_bindings.items()
            if callable(val) and not isinstance(val, type) and not _is_stdlib_or_builtin(val)
        }
        if _is_callable_instance(raw):
            try:
                for attr_name, val in vars(raw).items():
                    if callable(val) and not isinstance(val, type) and not _is_stdlib_or_builtin(val):
                        target_names.add(attr_name)
            except TypeError:
                pass
        for fn_node in cache.function_nodes(entry):
            local_env = dict(closure_bindings)
            local_env.update(_local_imports(fn_node, cache))
            coro_vars = set()
            for n in ast.walk(fn_node):
                if isinstance(n, ast.Assign) and _expr_calls_any_target(n.value, target_names, coro_vars):
                    for t in n.targets:
                        coro_vars.update(_target_names(t))
            for n in ast.walk(fn_node):
                if isinstance(n, ast.Call) and n.args:
                    if _is_real_coroutine_runner(n.func, env, local_env, cache):
                        if any(_expr_calls_any_target(arg, target_names, coro_vars) for arg in n.args):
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


def _node_has_direct_yield(fn_node) -> bool:
    """True when `fn_node` itself yields (ignoring nested defs/lambdas/classes)."""
    queue = collections.deque(fn_node.body)
    while queue:
        cur = queue.popleft()
        if isinstance(cur, (ast.Yield, ast.YieldFrom)):
            return True
        if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            continue
        queue.extend(ast.iter_child_nodes(cur))
    return False


def _is_unexecuted_generator(live_fn, raw_method, method_node=None) -> bool:
    """True if the annotated test or any unwrapped callable layer produces a generator/async generator."""
    if method_node is not None and _node_has_direct_yield(method_node):
        return True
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
        if wrapped is not None and id(wrapped) not in seen:
            queue.append(wrapped)
    return False


def _has_overridden_run(cls_obj) -> bool:
    is_async = issubclass(cls_obj, unittest.IsolatedAsyncioTestCase)
    base_cls = unittest.IsolatedAsyncioTestCase if is_async else unittest.TestCase
    for hook in ("run", "__call__", "__init__", "_callTestMethod", "_callSetUp", "_callTearDown", "_callCleanup", "doCleanups"):
        expected = _static_attr(base_cls, hook, None)
        actual = _static_attr(cls_obj, hook, None)
        if expected is not None and actual is not expected:
            return True
    return False


def _concrete_test_classes(cls_obj, method_name: str, collected: set) -> list[type]:
    if not isinstance(cls_obj, type):
        return []
    if issubclass(cls_obj, unittest.TestCase):
        return [cls_obj] if (cls_obj, method_name) in collected else []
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
                declared_cls = _safe_module_attr(mod, cls_node.name, None)
                concrete_classes = _concrete_test_classes(declared_cls, method_node.name, collected)
                if not concrete_classes:
                    raise ValueError(f"{first_where}: marker is not immediately before a collected unittest method")
                for cls_obj in concrete_classes:
                    if _has_overridden_run(cls_obj):
                        raise ValueError(
                            f"{first_where}: a skipped test or overridden TestCase.run cannot supply an acceptance marker"
                        )
                    live_fn = _safe_module_attr(cls_obj, method_node.name, None)
                    raw_method = _static_attr(cls_obj, method_node.name, None)
                    if _has_runtime_skip(cls_obj, tree=tree) or _has_runtime_skip(live_fn, tree=tree):
                        raise ValueError(f"{first_where}: a skipped test cannot supply an acceptance marker")
                    if _is_unexecuted_generator(live_fn, raw_method, method_node):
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
