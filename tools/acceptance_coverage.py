"""List the executable test references and open measurement work for AC-1 to AC-16.

Attach one or more "# acceptance-floor: AC-N functional" or "measurement"
comments immediately before a unittest method or its decorator block. A
measurement marker names the test for the complete floor. It does not establish
that a run passed.

Supply a complete GitHub issue status export as a JSON list of number/state
objects covering all tracked issues. This reader makes no network requests and
reports the source it was given.
"""
import argparse
import ast
import contextlib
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
}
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


def _unwrap_callable(obj):
    if isinstance(obj, (classmethod, staticmethod)):
        obj = obj.__func__
    if hasattr(obj, "__func__"):
        obj = obj.__func__
    return obj


def _stmt_bound_names(stmt):
    if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return {stmt.name}
    if isinstance(stmt, ast.Assign):
        names = set()
        for target in stmt.targets:
            if isinstance(target, ast.Name):
                names.add(target.id)
        return names
    if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
        return {stmt.target.id}
    if isinstance(stmt, ast.Delete):
        return {t.id for t in stmt.targets if isinstance(t, ast.Name)}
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
        if stashed:
            for name in list(sys.modules):
                if name not in pre_modules:
                    sys.modules.pop(name, None)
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


def _has_runtime_skip(obj) -> bool:
    seen = set()
    cur = obj
    while cur is not None and id(cur) not in seen:
        seen.add(id(cur))
        if getattr(cur, "__unittest_skip__", False) or getattr(cur, "__unittest_expecting_failure__", False):
            return True
        cur = getattr(cur, "__wrapped__", None)
    return False


class _FileAstCache:
    def __init__(self, tree: Path):
        self.tree = tree.resolve()
        self._funcs = {}
        self._classes = {}

    def _load(self, path: Path):
        resolved = path.resolve()
        if resolved in self._funcs:
            return
        funcs = {}
        classes = {}
        try:
            source = resolved.read_text(encoding="utf-8")
            parsed = ast.parse(source, filename=str(resolved))
        except (OSError, SyntaxError):
            self._funcs[resolved] = funcs
            self._classes[resolved] = classes
            return
        for node in ast.walk(parsed):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                funcs[(node.lineno, node.name)] = node
                if node.decorator_list:
                    funcs[(node.decorator_list[0].lineno, node.name)] = node
            elif isinstance(node, ast.ClassDef):
                classes[(node.lineno, node.name)] = node
                if node.decorator_list:
                    classes[(node.decorator_list[0].lineno, node.name)] = node
        self._funcs[resolved] = funcs
        self._classes[resolved] = classes

    def function_node(self, func):
        func = _unwrap_callable(func)
        code = getattr(func, "__code__", None)
        if code is None:
            return None
        source_file = inspect.getsourcefile(func) or code.co_filename
        if not source_file:
            return None
        path = Path(source_file)
        if not path.is_file() or not _is_within(path, self.tree):
            return None
        resolved = path.resolve()
        self._load(resolved)
        return self._funcs[resolved].get((code.co_firstlineno, code.co_name))

    def class_node(self, cls_obj):
        try:
            source_file = inspect.getsourcefile(cls_obj)
            _, lineno = inspect.getsourcelines(cls_obj)
        except (OSError, TypeError):
            return None
        if not source_file:
            return None
        path = Path(source_file)
        if not path.is_file() or not _is_within(path, self.tree):
            return None
        resolved = path.resolve()
        self._load(resolved)
        return self._classes[resolved].get((lineno, cls_obj.__name__))


def _local_unittest_imports(node):
    bindings = {}
    for child in ast.walk(node):
        if isinstance(child, ast.Import):
            for alias in child.names:
                if alias.name == "unittest":
                    bindings[alias.asname or "unittest"] = unittest
                elif alias.name == "unittest.case":
                    bindings[alias.asname or "unittest.case"] = unittest.case
        elif isinstance(child, ast.ImportFrom) and child.module in {"unittest", "unittest.case"}:
            mod = unittest if child.module == "unittest" else unittest.case
            for alias in child.names:
                if hasattr(mod, alias.name):
                    bindings[alias.asname or alias.name] = getattr(mod, alias.name)
    return bindings


def _resolve_expr(node, env, cls_obj=None, owner_cls=None, local_env=None):
    if isinstance(node, ast.Name):
        if local_env and node.id in local_env:
            return local_env[node.id]
        return env.get(node.id)
    if isinstance(node, ast.Attribute):
        if isinstance(node.value, ast.Name) and node.value.id in {"self", "cls"} and cls_obj is not None:
            return getattr(cls_obj, node.attr, None)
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
        base = _resolve_expr(node.value, env, cls_obj=cls_obj, owner_cls=owner_cls, local_env=local_env)
        if base is not None:
            return getattr(base, node.attr, None)
    return None


def _is_skip_decorator(decorator, env) -> bool:
    if named(decorator) in SKIP_NAMES:
        return True
    target = decorator.func if isinstance(decorator, ast.Call) else decorator
    resolved = _resolve_expr(target, env)
    return resolved in SKIP_DECORATORS


def _is_skip_exception(obj) -> bool:
    if isinstance(obj, unittest.SkipTest):
        return True
    return isinstance(obj, type) and issubclass(obj, unittest.SkipTest)


def _body_or_callees_skip(func_obj, cls_obj, cache: _FileAstCache, visited: set) -> bool:
    func_obj = _unwrap_callable(func_obj)
    if func_obj is None:
        return False
    code = getattr(func_obj, "__code__", None)
    if code is None:
        return False
    key = (id(code), id(cls_obj))
    if key in visited:
        return False
    visited.add(key)

    fn_node = cache.function_node(func_obj)
    if fn_node is None:
        return False

    env = getattr(func_obj, "__globals__", {})
    local_env = _local_unittest_imports(fn_node)
    owner_cls = None
    if cls_obj is not None:
        for base in cls_obj.__mro__:
            raw = base.__dict__.get(code.co_name)
            if raw is not None and _unwrap_callable(raw) is func_obj:
                owner_cls = base
                break

    skip_vars = set()
    for node in ast.walk(fn_node):
        if isinstance(node, ast.Assign):
            val = node.value
            val_target = val.func if isinstance(val, ast.Call) else val
            resolved = _resolve_expr(val_target, env, cls_obj=cls_obj, owner_cls=owner_cls, local_env=local_env)
            if named(val_target) == "SkipTest" or _is_skip_exception(resolved):
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        skip_vars.add(t.id)
        elif isinstance(node, ast.AnnAssign) and node.value is not None and isinstance(node.target, ast.Name):
            val = node.value
            val_target = val.func if isinstance(val, ast.Call) else val
            resolved = _resolve_expr(val_target, env, cls_obj=cls_obj, owner_cls=owner_cls, local_env=local_env)
            if named(val_target) == "SkipTest" or _is_skip_exception(resolved):
                skip_vars.add(node.target.id)

    for node in ast.walk(fn_node):
        if isinstance(node, ast.Attribute) and node.attr == "skipTest":
            return True
        if isinstance(node, ast.Call) and named(node.func) == "skipTest":
            return True
        if isinstance(node, ast.Raise) and node.exc is not None:
            exc_target = node.exc.func if isinstance(node.exc, ast.Call) else node.exc
            if named(exc_target) == "SkipTest":
                return True
            if isinstance(exc_target, ast.Name) and exc_target.id in skip_vars:
                return True
            resolved = _resolve_expr(exc_target, env, cls_obj=cls_obj, owner_cls=owner_cls, local_env=local_env)
            if _is_skip_exception(resolved):
                return True
        if isinstance(node, ast.Call):
            callee = _resolve_expr(node.func, env, cls_obj=cls_obj, owner_cls=owner_cls, local_env=local_env)
            if callee is not None:
                cur = _unwrap_callable(callee)
                seen_wraps = set()
                while cur is not None and id(cur) not in seen_wraps:
                    seen_wraps.add(id(cur))
                    if _body_or_callees_skip(cur, cls_obj, cache, visited):
                        return True
                    cur = _unwrap_callable(getattr(cur, "__wrapped__", None))
    return False


def _has_any_skip(cls_obj, cls_node, method_node, live_fn, mod, cache: _FileAstCache) -> bool:
    if _has_runtime_skip(cls_obj) or _has_runtime_skip(live_fn):
        return True
    mod_env = vars(mod)
    if any(_is_skip_decorator(d, mod_env) for d in cls_node.decorator_list):
        return True
    if any(_is_skip_decorator(d, mod_env) for d in method_node.decorator_list):
        return True
    for base in cls_obj.__mro__[1:]:
        if base in (unittest.TestCase, unittest.IsolatedAsyncioTestCase, object):
            continue
        base_node = cache.class_node(base)
        base_mod = sys.modules.get(base.__module__)
        base_env = vars(base_mod) if base_mod is not None else {}
        if base_node is not None and any(_is_skip_decorator(d, base_env) for d in base_node.decorator_list):
            return True

    visited = set()
    cur = _unwrap_callable(live_fn)
    seen_wraps = set()
    while cur is not None and id(cur) not in seen_wraps:
        seen_wraps.add(id(cur))
        if _body_or_callees_skip(cur, cls_obj, cache, visited):
            return True
        cur = _unwrap_callable(getattr(cur, "__wrapped__", None))

    fixtures = [
        getattr(cls_obj, "setUp", None),
        getattr(cls_obj, "setUpClass", None),
        getattr(mod, "setUpModule", None),
    ]
    if issubclass(cls_obj, unittest.IsolatedAsyncioTestCase):
        fixtures.append(getattr(cls_obj, "asyncSetUp", None))
    for fixture in fixtures:
        if fixture is not None and _body_or_callees_skip(fixture, cls_obj, cache, visited):
            return True
    return False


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
                cls_obj = getattr(mod, cls_node.name, None)
                if not (isinstance(cls_obj, type) and issubclass(cls_obj, unittest.TestCase)):
                    raise ValueError(f"{first_where}: marker is not immediately before a collected unittest method")
                if (cls_obj, method_node.name) not in collected:
                    raise ValueError(f"{first_where}: marker is not immediately before a collected unittest method")
                if isinstance(method_node, ast.AsyncFunctionDef) and not issubclass(
                    cls_obj, unittest.IsolatedAsyncioTestCase
                ):
                    raise ValueError(f"{first_where}: async test method requires unittest.IsolatedAsyncioTestCase")
                live_fn = getattr(cls_obj, method_node.name, None)
                if _has_runtime_skip(cls_obj) or _has_runtime_skip(live_fn):
                    raise ValueError(f"{first_where}: a skipped test cannot supply an acceptance marker")
                unwrapped = inspect.unwrap(_unwrap_callable(live_fn))
                code = getattr(unwrapped, "__code__", None)
                src_file = inspect.getsourcefile(unwrapped) if code is not None else None
                valid_lines = {method_node.lineno}
                if method_node.decorator_list:
                    valid_lines.add(method_node.decorator_list[0].lineno)
                if (
                    code is None
                    or not src_file
                    or Path(src_file).resolve() != resolved_path
                    or code.co_firstlineno not in valid_lines
                ):
                    raise ValueError(f"{first_where}: a shadowed test method cannot supply an acceptance marker")
                if _has_any_skip(cls_obj, cls_node, method_node, live_fn, mod, cache):
                    raise ValueError(f"{first_where}: a skipped test cannot supply an acceptance marker")
                seen_on_method = set()
                for floor, kind, where in attached:
                    if (floor, kind) in seen_on_method:
                        raise ValueError(f"{where}: duplicate acceptance floor marker on method")
                    seen_on_method.add((floor, kind))
                    references[floor].append((kind, f"{cls_node.name}.{method_node.name}", where))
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
