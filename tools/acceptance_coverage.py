"""Report acceptance floor coverage (AC-1 to AC-16) with fail-closed execution proof.

Two-stage architecture:
  Stage 1 — Pure-AST + token static scanner (zero in-process importlib):
    Scans <tree>/packages/spine/tests/test*.py for "# acceptance-floor: AC-N
    functional|measurement" comments immediately before unittest test methods
    (or their decorator blocks). Rejects malformed/orphan markers, duplicate or
    shadowed class/method definitions, static skip/expectedFailure decorators,
    static skipTest/SkipTest references, and generator/async-generator methods
    with exit code 2. Computes exact SHA-256 digests and source line locations.

  Stage 2 — Isolated execution proof (--run-proof / --write-proof / --proof):
    Static text alone never certifies MEASUREMENT TEST. Without proof, closed
    floors with only static measurement markers report UNPROVEN MEASUREMENT
    (exit 1), while open issues report OPEN ISSUE (exit 0).

    With --run-proof (or --write-proof <path>), executes every annotated test
    in an isolated `python -I` subprocess (immune to PYTHONPATH shadowing) over
    a private pipe FD, using real unittest discovery (so load_tests() runs),
    a closure-backed non-skipping TestResult, a permanent sys.addaudithook,
    and sys.settrace/sys.setprofile verification that each annotated method
    body actually executed on the real TestCase instance and module globals,
    returned cleanly without an uncaught escaping exception, and left tracing
    intact. Any skipped, failing, missing, or unexecuted annotated test exits 2.
    Note: tracing runs inside the isolated worker process and therefore shares
    the inherent Python same-process reflection limit (e.g. a test inspecting
    sys.gettrace().__closure__).

    With --proof <path>, validates a previously generated proof receipt against
    exact file SHA-256 hashes, source lines, qualnames, and non-skipping pass
    fields (malformed, tampered, or mismatched receipts exit 2), but NEVER
    certifies MEASUREMENT TEST: only a live --run-proof on the reported tree
    may certify measurement tests; closed floors report UNPROVEN MEASUREMENT
    (exit 1) under --proof.
"""
from __future__ import annotations

import argparse
import ast
from dataclasses import dataclass
import dis
import errno
import hashlib
import importlib
import inspect
import io
import json
import math
import os
from pathlib import Path
import re
import secrets
import select
import stat
import subprocess
import sys
import tempfile
import time
import tokenize
import types
import unittest

# Published issue map, verified 2026-11-21.
SOURCE = "https://github.com/librationhq/platform/issues/461"
ISSUES = dict(enumerate((576, 587, 588, 589, 577, 581, 590, 591,
                         582, 583, 584, 592, 593, 594, 595, 596), 1))
MARKER_CANDIDATE = re.compile(r"^#\s*acceptance-floor\b", re.IGNORECASE)
MARKER = re.compile(r"^# acceptance-floor: AC-([1-9]\d*) (functional|measurement)$")
SUITE_GLOB = "test*.py"
TEST_PREFIX = unittest.TestLoader.testMethodPrefix
STATIC_SKIP_DECORATORS = frozenset({"skip", "skipIf", "skipUnless", "expectedFailure"})
STATIC_SKIP_NAMES = frozenset({"skipTest", "SkipTest"})
NORMAL_RETURN_OPS = frozenset({"RETURN_VALUE", "RETURN_CONST"})
SUSPEND_OPS = frozenset({"YIELD_VALUE"})
PROOF_SCHEMA_VERSION = 1
PROOF_TOOL = "tools/acceptance_coverage.py"
PROOF_TIMEOUT_SECONDS = 120
_WORKER_FLAG = "--_proof-worker"


@dataclass(frozen=True)
class AnnotatedMethod:
    module: str
    class_name: str
    method_name: str
    rel_path: str
    abs_path: str
    sha256: str
    firstlineno: int
    def_lineno: int
    end_lineno: int
    markers: tuple[tuple[int, str, str], ...]

    @property
    def qualname(self) -> str:
        return f"{self.class_name}.{self.method_name}"

    @property
    def key(self) -> tuple[str, str, str]:
        return (self.module, self.class_name, self.method_name)


def _decorator_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Call):
        return _decorator_name(node.func)
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Name):
        return node.id
    return None


def _contains_yield(func_node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    stack: list[ast.AST] = list(func_node.body)
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.Yield, ast.YieldFrom)):
            return True
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        stack.extend(ast.iter_child_nodes(node))
    return False


def _contains_static_skip_ref(func_node: ast.AST) -> bool:
    for node in ast.walk(func_node):
        if isinstance(node, ast.Name) and node.id in STATIC_SKIP_NAMES:
            return True
        if isinstance(node, ast.Attribute) and node.attr in STATIC_SKIP_NAMES:
            return True
    return False


def _target_names(target: ast.AST) -> list[str]:
    if isinstance(target, ast.Name):
        return [target.id]
    if isinstance(target, ast.Starred):
        return _target_names(target.value)
    if isinstance(target, (ast.Tuple, ast.List)):
        out: list[str] = []
        for elt in target.elts:
            out.extend(_target_names(elt))
        return out
    return []


def _scope_rebound_names(stmts: list[ast.stmt]) -> set[str]:
    rebound: set[str] = set()
    for stmt in stmts:
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if isinstance(stmt, ast.Assign):
            for target in stmt.targets:
                rebound.update(_target_names(target))
        elif isinstance(stmt, (ast.AnnAssign, ast.AugAssign)):
            rebound.update(_target_names(stmt.target))
        elif isinstance(stmt, ast.Delete):
            for target in stmt.targets:
                rebound.update(_target_names(target))
        elif isinstance(stmt, (ast.Import, ast.ImportFrom)):
            for alias in stmt.names:
                rebound.add(alias.asname or alias.name.split(".", 1)[0])
        elif isinstance(stmt, (ast.For, ast.AsyncFor)):
            rebound.update(_target_names(stmt.target))
        elif isinstance(stmt, (ast.With, ast.AsyncWith)):
            for item in stmt.items:
                if item.optional_vars is not None:
                    rebound.update(_target_names(item.optional_vars))
        for field in ("body", "orelse", "finalbody"):
            sub = getattr(stmt, field, None)
            if isinstance(sub, list):
                rebound.update(_scope_rebound_names(sub))
        for handler in getattr(stmt, "handlers", ()):
            if handler.name:
                rebound.add(handler.name)
            rebound.update(_scope_rebound_names(handler.body))
        for case in getattr(stmt, "cases", ()):
            for pat in ast.walk(case.pattern):
                if isinstance(pat, (ast.MatchAs, ast.MatchStar)) and pat.name:
                    rebound.add(pat.name)
                elif isinstance(pat, ast.MatchMapping) and pat.rest:
                    rebound.add(pat.rest)
            rebound.update(_scope_rebound_names(case.body))
    return rebound


def _extract_markers_and_decorator_ats(
    source: str, rel_path: str
) -> tuple[dict[int, tuple[int, str, str]], list[tuple[int, int]]]:
    markers: dict[int, tuple[int, str, str]] = {}
    decorator_ats: list[tuple[int, int]] = []
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    for tok_type, tok_str, (lineno, col), _, line in tokens:
        if tok_type == tokenize.OP and tok_str == "@" and not line[:col].strip():
            decorator_ats.append((lineno, col))
            continue
        if tok_type != tokenize.COMMENT:
            continue
        stripped = tok_str.strip()
        if not MARKER_CANDIDATE.match(stripped):
            continue
        if line[:col].strip():
            raise ValueError(f"{rel_path}:{lineno}: acceptance-floor marker must be on its own line")
        match = MARKER.fullmatch(stripped)
        if not match:
            raise ValueError(f"{rel_path}:{lineno}: malformed acceptance-floor marker: {stripped}")
        floor = int(match.group(1))
        if floor not in ISSUES:
            raise ValueError(f"{rel_path}:{lineno}: unknown acceptance floor AC-{floor}")
        markers[lineno] = (floor, match.group(2), f"{rel_path}:{lineno}")
    return markers, decorator_ats


def _method_start_line(
    method_node: ast.FunctionDef | ast.AsyncFunctionDef,
    decorator_ats: list[tuple[int, int]],
) -> int:
    if not method_node.decorator_list:
        return method_node.lineno
    first_dec = method_node.decorator_list[0]
    dec_pos = (first_dec.lineno, first_dec.col_offset)
    preceding = [ln for ln, col in decorator_ats if (ln, col) < dec_pos]
    if preceding:
        return min(method_node.lineno, preceding[-1])
    return min([method_node.lineno, *(d.lineno for d in method_node.decorator_list)])


def _collect_defs(
    stmts: list[ast.stmt],
    node_types: tuple[type[ast.stmt], ...],
    *,
    in_conditional: bool = False,
) -> list[tuple[ast.stmt, bool]]:
    found: list[tuple[ast.stmt, bool]] = []
    for stmt in stmts:
        if isinstance(stmt, node_types):
            found.append((stmt, in_conditional))
            continue
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for field in ("body", "orelse", "finalbody"):
            sub = getattr(stmt, field, None)
            if isinstance(sub, list):
                found.extend(_collect_defs(sub, node_types, in_conditional=True))
        for handler in getattr(stmt, "handlers", ()):
            found.extend(_collect_defs(handler.body, node_types, in_conditional=True))
        for case in getattr(stmt, "cases", ()):
            found.extend(_collect_defs(case.body, node_types, in_conditional=True))
    return found


def _scan_file(path: Path, tree: Path) -> list[AnnotatedMethod]:
    raw = path.read_bytes()
    if b"acceptance-floor" not in raw.lower():
        return []
    rel_path = path.relative_to(tree).as_posix()
    source = raw.decode("utf-8")
    markers_by_line, decorator_ats = _extract_markers_and_decorator_ats(source, rel_path)
    if not markers_by_line:
        return []
    module_ast = ast.parse(source, filename=str(path))
    sha256 = hashlib.sha256(raw).hexdigest()
    abs_path = str(path.resolve())
    module_name = f"packages.spine.tests.{path.stem}"

    all_classes = _collect_defs(module_ast.body, (ast.ClassDef,))
    class_counts: dict[str, int] = {}
    for cls_node, _ in all_classes:
        class_counts[cls_node.name] = class_counts.get(cls_node.name, 0) + 1
    module_rebound = _scope_rebound_names(module_ast.body)

    consumed_lines: set[int] = set()
    annotated: list[AnnotatedMethod] = []

    for cls_node, cls_conditional in all_classes:
        cls_shadowed = cls_conditional or class_counts[cls_node.name] > 1 or cls_node.name in module_rebound
        cls_has_skip_dec = any(_decorator_name(d) in STATIC_SKIP_DECORATORS for d in cls_node.decorator_list)
        methods = _collect_defs(cls_node.body, (ast.FunctionDef, ast.AsyncFunctionDef))
        method_counts: dict[str, int] = {}
        for m_node, _ in methods:
            method_counts[m_node.name] = method_counts.get(m_node.name, 0) + 1
        cls_rebound = _scope_rebound_names(cls_node.body)

        for method_node, method_conditional in methods:
            if not method_node.name.startswith(TEST_PREFIX):
                continue
            start_line = _method_start_line(method_node, decorator_ats)
            attached_lines: list[int] = []
            cursor = start_line - 1
            while cursor in markers_by_line:
                attached_lines.append(cursor)
                cursor -= 1
            if not attached_lines:
                continue
            attached_lines.reverse()
            consumed_lines.update(attached_lines)
            attached = tuple(markers_by_line[ln] for ln in attached_lines)
            first_where = attached[0][2]

            seen_pairs: set[tuple[int, str]] = set()
            for floor, kind, where in attached:
                if (floor, kind) in seen_pairs:
                    raise ValueError(f"{where}: duplicate acceptance floor marker on method")
                seen_pairs.add((floor, kind))

            method_shadowed = (
                method_conditional
                or method_counts[method_node.name] > 1
                or method_node.name in cls_rebound
            )
            if cls_shadowed or method_shadowed:
                raise ValueError(f"{first_where}: a shadowed test method cannot supply an acceptance marker")
            if cls_has_skip_dec or any(
                _decorator_name(d) in STATIC_SKIP_DECORATORS for d in method_node.decorator_list
            ):
                raise ValueError(f"{first_where}: a skipped test cannot supply an acceptance marker")
            if _contains_static_skip_ref(method_node):
                raise ValueError(f"{first_where}: a skipped test cannot supply an acceptance marker")
            if _contains_yield(method_node):
                raise ValueError(f"{first_where}: a generator test method cannot supply an acceptance marker")

            annotated.append(
                AnnotatedMethod(
                    module=module_name,
                    class_name=cls_node.name,
                    method_name=method_node.name,
                    rel_path=rel_path,
                    abs_path=abs_path,
                    sha256=sha256,
                    firstlineno=start_line,
                    def_lineno=method_node.lineno,
                    end_lineno=method_node.end_lineno or method_node.lineno,
                    markers=attached,
                )
            )

    orphans = sorted(set(markers_by_line) - consumed_lines)
    if orphans:
        where = markers_by_line[orphans[0]][2]
        raise ValueError(f"{where}: marker is not immediately before a unittest test method")
    return annotated


def scan_tree(tree: Path) -> list[AnnotatedMethod]:
    tree = Path(tree).resolve()
    directory = tree / "packages" / "spine" / "tests"
    if not directory.is_dir():
        raise ValueError(f"Unittest directory absent: {directory}")
    annotated: list[AnnotatedMethod] = []
    for path in sorted(directory.glob(SUITE_GLOB)):
        annotated.extend(_scan_file(path, tree))
    return annotated


_SYMLINK_OPEN_ERRNOS = frozenset({
    errno.ELOOP,
    errno.ENOTDIR,
    getattr(errno, "EMLINK", errno.ELOOP),
})


def _open_parent_dir_fd(path: Path, *, create_parents: bool = False) -> tuple[int, str]:
    raw_str = os.fspath(path)
    if not raw_str:
        raise ValueError("Path must not be empty")
    raw = Path(raw_str)
    is_abs = raw.is_absolute()
    parts = list(raw.parts[1:] if is_abs else raw.parts)
    if not parts:
        raise ValueError(f"Path has no target filename: {path}")
    basename = parts[-1]
    if basename in ("", ".", ".."):
        raise ValueError(f"Refusing non-file path target: {path}")
    parent_parts = parts[:-1]
    if create_parents and ".." in parent_parts:
        raise ValueError(f"Refusing parent traversal ('..') when creating directories: {path}")

    dir_access = getattr(os, "O_SEARCH", getattr(os, "O_PATH", os.O_RDONLY))
    dir_flags = dir_access | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    cur_fd = os.open("/" if is_abs else ".", dir_access | getattr(os, "O_DIRECTORY", 0))
    try:
        for idx, part in enumerate(parent_parts):
            if part == ".":
                continue
            try:
                next_fd = os.open(part, dir_flags, dir_fd=cur_fd)
            except FileNotFoundError:
                if not create_parents:
                    raise
                try:
                    os.mkdir(part, 0o777, dir_fd=cur_fd)
                except FileExistsError:
                    pass
                try:
                    next_fd = os.open(part, dir_flags, dir_fd=cur_fd)
                except OSError as exc:
                    if exc.errno in _SYMLINK_OPEN_ERRNOS:
                        raise ValueError(f"Refusing symlink or non-directory ancestor: {path}") from exc
                    raise
            except OSError as exc:
                if (
                    exc.errno in _SYMLINK_OPEN_ERRNOS
                    and sys.platform == "darwin"
                    and is_abs
                    and idx == 0
                    and part in {"var", "tmp", "etc"}
                ):
                    try:
                        link_target = os.readlink(part, dir_fd=cur_fd)
                    except OSError:
                        link_target = ""
                    if link_target == f"private/{part}":
                        priv_fd = os.open("private", dir_flags, dir_fd=cur_fd)
                        try:
                            next_fd = os.open(part, dir_flags, dir_fd=priv_fd)
                        finally:
                            os.close(priv_fd)
                    else:
                        raise ValueError(f"Refusing symlink path component: {path}") from exc
                elif exc.errno in _SYMLINK_OPEN_ERRNOS:
                    raise ValueError(f"Refusing symlink or non-directory ancestor: {path}") from exc
                else:
                    raise
            if not stat.S_ISDIR(os.fstat(next_fd).st_mode):
                os.close(next_fd)
                raise ValueError(f"Refusing non-directory ancestor: {path}")
            os.close(cur_fd)
            cur_fd = next_fd
        return cur_fd, basename
    except BaseException:
        os.close(cur_fd)
        raise


def _read_text_no_symlink(path: Path) -> str:
    parent_fd, basename = _open_parent_dir_fd(Path(path), create_parents=False)
    try:
        flags = (
            os.O_RDONLY
            | getattr(os, "O_NOFOLLOW", 0)
            | getattr(os, "O_NONBLOCK", 0)
        )
        try:
            fd = os.open(basename, flags, dir_fd=parent_fd)
        except OSError as exc:
            if exc.errno in _SYMLINK_OPEN_ERRNOS:
                raise ValueError(f"Refusing symlink target: {path}") from exc
            raise
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise ValueError(f"Refusing non-regular file: {path}")
            with os.fdopen(fd, "r", encoding="utf-8") as handle:
                fd = -1
                return handle.read()
        finally:
            if fd >= 0:
                os.close(fd)
    finally:
        os.close(parent_fd)


def _reject_json_constant(token: str) -> object:
    raise ValueError(f"Non-standard JSON constant is forbidden: {token}")


def _parse_finite_float(token: str) -> float:
    value = float(token)
    if not math.isfinite(value):
        raise ValueError(f"Non-finite JSON float is forbidden: {token}")
    return value


def _unique_object_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    obj: dict[str, object] = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"Duplicate JSON object key: {key!r}")
        obj[key] = value
    return obj


def _loads_strict_json(raw: str) -> object:
    return json.loads(
        raw,
        object_pairs_hook=_unique_object_pairs,
        parse_constant=_reject_json_constant,
        parse_float=_parse_finite_float,
    )


def open_issues(path: Path) -> set[int]:
    rows = _loads_strict_json(_read_text_no_symlink(path))
    if not isinstance(rows, list):
        raise ValueError("Issue snapshot must be a JSON list of number/state objects")
    issues: dict[int, str] = {}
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


# ── Stage 2: Isolated execution proof ────────────────────────────────────────

def _isolate_sys_path(tree: Path) -> None:
    tree_resolved = tree.resolve()
    repo_root = Path(__file__).resolve().parents[1]
    cleaned: list[str] = []
    for entry in sys.path:
        if not entry or entry == ".":
            continue
        try:
            resolved = Path(entry).resolve()
        except OSError:
            continue
        if resolved == tree_resolved:
            continue
        if resolved == repo_root or (resolved / "packages" / "spine").exists():
            continue
        cleaned.append(entry)
    sys.path[:] = [str(tree_resolved), *cleaned]


def _iter_suite_cases(suite: unittest.TestSuite | unittest.TestCase) -> list[unittest.TestCase]:
    cases: list[unittest.TestCase] = []
    if isinstance(suite, unittest.TestSuite):
        for item in suite:
            cases.extend(_iter_suite_cases(item))
    elif isinstance(suite, unittest.TestCase):
        if type(suite).__module__ != "unittest.loader":
            cases.append(suite)
    return cases


def _discover_cases(tree: Path) -> list[unittest.TestCase]:
    test_dir = tree / "packages" / "spine" / "tests"
    loader = unittest.TestLoader()
    has_pkg_inits = all(
        (tree / part / "__init__.py").is_file()
        for part in ("packages", "packages/spine", "packages/spine/tests")
    )
    if has_pkg_inits:
        suite = loader.discover(
            start_dir=str(test_dir),
            pattern=SUITE_GLOB,
            top_level_dir=str(tree),
        )
        return _iter_suite_cases(suite)

    cases: list[unittest.TestCase] = []
    for path in sorted(test_dir.glob(SUITE_GLOB)):
        mod_name = f"packages.spine.tests.{path.stem}"
        try:
            mod = importlib.import_module(mod_name)
        except BaseException:
            continue
        cases.extend(_iter_suite_cases(loader.loadTestsFromModule(mod)))
    return cases


def _matches_target(case: unittest.TestCase, target: dict) -> bool:
    if getattr(case, "_testMethodName", None) != target["method_name"]:
        return False
    cls = type(case)
    return any(
        base.__module__ == target["module"] and base.__name__ == target["class_name"]
        for base in cls.__mro__
    )


def _extract_compiled_method_codes(abs_path: str, expected_sha256: str) -> dict[str, list[types.CodeType]]:
    raw = Path(abs_path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError(f"{abs_path}: source file changed during execution proof")
    source = raw.decode("utf-8")
    mod_code = compile(ast.parse(source, filename=abs_path), abs_path, "exec", dont_inherit=True)
    by_qualname: dict[str, list[types.CodeType]] = {}
    stack: list[types.CodeType] = [mod_code]
    while stack:
        code = stack.pop()
        by_qualname.setdefault(code.co_qualname, []).append(code)
        for const in code.co_consts:
            if isinstance(const, types.CodeType):
                stack.append(const)
    return by_qualname


def _execute_target_case(
    case: unittest.TestCase,
    abs_path: str,
    expected_code: types.CodeType,
    expected_module_dict: dict | None,
    def_lineno: int,
    end_lineno: int,
    audit_state: dict[str, bool],
) -> dict:
    flags = {"body": False, "completed": False, "escaped": False, "tampered": False}
    counts = {
        "passed": 0, "skipped": 0, "failures": 0, "errors": 0,
        "expected_failures": 0, "unexpected_successes": 0, "subtest_problems": 0,
    }
    filename_cache: dict[str, str] = {}
    exp_qualname = expected_code.co_qualname

    monitoring_mod = getattr(sys, "monitoring", None)
    monitoring_funcs = tuple(
        getattr(monitoring_mod, name)
        for name in dir(monitoring_mod)
        if not name.startswith("_") and callable(getattr(monitoring_mod, name, None))
    ) if monitoring_mod is not None else ()
    guarded_c_funcs = (sys.settrace, sys.setprofile, *monitoring_funcs)

    def _resolve_co_filename(raw_name: str) -> str:
        cached = filename_cache.get(raw_name)
        if cached is not None:
            return cached
        try:
            resolved = str(Path(raw_name).resolve())
        except OSError:
            resolved = raw_name
        filename_cache[raw_name] = resolved
        return resolved

    def tracer(frame, event, arg):
        code = frame.f_code
        if (
            code != expected_code
            or code.co_qualname != exp_qualname
            or _resolve_co_filename(code.co_filename) != abs_path
            or expected_module_dict is None
            or frame.f_globals is not expected_module_dict
        ):
            return None
        if code.co_argcount + code.co_posonlyargcount >= 1:
            if frame.f_locals.get(code.co_varnames[0]) is not case:
                return None
        elif code.co_flags & inspect.CO_VARARGS:
            varargs = frame.f_locals.get(code.co_varnames[0])
            if not isinstance(varargs, tuple) or not varargs or varargs[0] is not case:
                return None
        if event == "line":
            if def_lineno <= frame.f_lineno <= end_lineno:
                flags["body"] = True
        elif event == "return":
            lasti = frame.f_lasti
            op = dis.opname[code.co_code[lasti]] if 0 <= lasti < len(code.co_code) else ""
            if op in NORMAL_RETURN_OPS:
                flags["completed"] = True
            elif op not in SUSPEND_OPS:
                flags["escaped"] = True
        return tracer

    def profiler(frame, event, arg):
        if event == "c_call" and any(arg is fn for fn in guarded_c_funcs):
            flags["tampered"] = True

    class _PrivateResult(unittest.TestResult):
        def addSuccess(self, test):
            if test is case:
                counts["passed"] += 1
            super().addSuccess(test)

        def addSkip(self, test, reason):
            counts["skipped"] += 1
            super().addSkip(test, reason)

        def addFailure(self, test, err):
            counts["failures"] += 1
            super().addFailure(test, err)

        def addError(self, test, err):
            counts["errors"] += 1
            super().addError(test, err)

        def addExpectedFailure(self, test, err):
            counts["expected_failures"] += 1
            super().addExpectedFailure(test, err)

        def addUnexpectedSuccess(self, test):
            counts["unexpected_successes"] += 1
            super().addUnexpectedSuccess(test)

        def addSubTest(self, test, subtest, outcome):
            if outcome is not None:
                counts["subtest_problems"] += 1
                exc_type = outcome[0] if isinstance(outcome, tuple) and outcome else None
                if isinstance(exc_type, type) and issubclass(exc_type, unittest.SkipTest):
                    counts["skipped"] += 1
            super().addSubTest(test, subtest, outcome)

    result = _PrivateResult()
    audit_state["tampered"] = False
    sys.settrace(tracer)
    sys.setprofile(profiler)
    audit_state["active"] = True
    try:
        unittest.TestSuite([case]).run(result)
    except BaseException:
        counts["errors"] += 1
    finally:
        audit_state["active"] = False
        trace_intact = (
            (not flags["tampered"])
            and (not audit_state["tampered"])
            and (sys.gettrace() is tracer)
            and (sys.getprofile() is profiler)
        )
        sys.setprofile(None)
        sys.settrace(None)

    all_clean = (
        counts["passed"] == 1
        and all(counts[k] == 0 for k in ("skipped", "failures", "errors", "expected_failures",
                                         "unexpected_successes", "subtest_problems"))
        and flags["body"] and flags["completed"] and (not flags["escaped"]) and trace_intact
    )
    return {
        "status": "passed" if all_clean else "failed",
        "body_line_executed": flags["body"],
        "completed_return": flags["completed"],
        "escaped_exception": flags["escaped"],
        "trace_intact": trace_intact,
        "skipped": counts["skipped"],
        "failures": counts["failures"] + counts["subtest_problems"],
        "errors": counts["errors"],
        "expected_failures": counts["expected_failures"],
        "unexpected_successes": counts["unexpected_successes"],
    }


def _proof_worker(tree_arg: str, out_fd_arg: str) -> int:
    tree = Path(tree_arg).resolve()
    out_fd = int(out_fd_arg)
    sys.argv[:] = [sys.argv[0]]
    audit_state = {"active": False, "tampered": False}

    def _audit_hook(event: str, _args: tuple) -> None:
        if audit_state["active"] and event in ("sys.settrace", "sys.setprofile"):
            audit_state["tampered"] = True

    sys.addaudithook(_audit_hook)
    try:
        targets = json.loads(sys.stdin.read())
        compiled_cache: dict[str, dict[str, list[types.CodeType]]] = {}
        for target in targets:
            abs_path = target["abs_path"]
            if abs_path not in compiled_cache:
                compiled_cache[abs_path] = _extract_compiled_method_codes(abs_path, target["sha256"])
        _isolate_sys_path(tree)
        discovered = _discover_cases(tree)
        records: list[dict] = []
        for target in targets:
            meta = {k: target[k] for k in ("module", "class_name", "method_name", "qualname",
                                           "rel_path", "sha256", "firstlineno", "end_lineno")}
            matches = [case for case in discovered if _matches_target(case, target)]
            expected_codes = [
                c for c in compiled_cache[target["abs_path"]].get(target["qualname"], ())
                if c.co_name == target["method_name"]
            ]
            if not matches or len(expected_codes) != 1:
                records.append({
                    **meta, "status": "missing", "body_line_executed": False, "completed_return": False,
                    "escaped_exception": False, "trace_intact": False, "skipped": 0, "failures": 0,
                    "errors": 1, "expected_failures": 0, "unexpected_successes": 0, "collected_instances": len(matches),
                })
                continue
            expected_code = expected_codes[0]
            target_mod = sys.modules.get(target["module"])
            expected_module_dict = target_mod.__dict__ if target_mod is not None else None
            outcomes = [
                _execute_target_case(
                    case,
                    target["abs_path"],
                    expected_code,
                    expected_module_dict,
                    target["def_lineno"],
                    target["end_lineno"],
                    audit_state,
                )
                for case in matches
            ]
            records.append({
                **meta,
                "status": "passed" if all(o["status"] == "passed" for o in outcomes) else "failed",
                "body_line_executed": all(o["body_line_executed"] for o in outcomes),
                "completed_return": all(o["completed_return"] for o in outcomes),
                "escaped_exception": any(o["escaped_exception"] for o in outcomes),
                "trace_intact": all(o["trace_intact"] for o in outcomes),
                "skipped": sum(o["skipped"] for o in outcomes),
                "failures": sum(o["failures"] for o in outcomes),
                "errors": sum(o["errors"] for o in outcomes),
                "expected_failures": sum(o["expected_failures"] for o in outcomes),
                "unexpected_successes": sum(o["unexpected_successes"] for o in outcomes),
                "collected_instances": len(matches),
            })
        data = json.dumps({"schema_version": PROOF_SCHEMA_VERSION, "tool": PROOF_TOOL, "tests": records},
                          indent=2, sort_keys=True).encode("utf-8")
        view = memoryview(data)
        while view:
            written = os.write(out_fd, view)
            view = view[written:]
    finally:
        os.close(out_fd)
    return 0


def validate_proof(proof: object, annotated: list[AnnotatedMethod]) -> dict[tuple[str, str, str], dict]:
    if not isinstance(proof, dict):
        raise ValueError("Execution proof must be a JSON object")
    if (
        type(proof.get("schema_version")) is not int
        or proof.get("schema_version") != PROOF_SCHEMA_VERSION
        or proof.get("tool") != PROOF_TOOL
    ):
        raise ValueError("Execution proof has unsupported schema_version or tool")
    entries = proof.get("tests")
    if not isinstance(entries, list):
        raise ValueError("Execution proof must contain a 'tests' list")

    by_key: dict[tuple[str, str, str], dict] = {}
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("Execution proof test entry must be a JSON object")
        module = entry.get("module")
        class_name = entry.get("class_name")
        method_name = entry.get("method_name")
        if not all(isinstance(v, str) and v for v in (module, class_name, method_name)):
            raise ValueError("Execution proof entry is missing module/class_name/method_name")
        key = (module, class_name, method_name)
        if key in by_key:
            raise ValueError(f"Execution proof contains duplicate entry for {module}:{class_name}.{method_name}")
        by_key[key] = entry

    expected = {item.key: item for item in annotated}
    if set(by_key) != set(expected):
        raise ValueError("Execution proof does not match the annotated tests in --tree")

    for key, item in expected.items():
        entry = by_key[key]
        if (
            entry.get("sha256") != item.sha256
            or entry.get("rel_path") != item.rel_path
            or type(entry.get("firstlineno")) is not int
            or entry.get("firstlineno") != item.firstlineno
            or type(entry.get("end_lineno")) is not int
            or entry.get("end_lineno") != item.end_lineno
            or entry.get("qualname") != item.qualname
        ):
            raise ValueError(
                f"{item.rel_path}:{item.firstlineno}: execution proof is stale or mismatched for {item.qualname}"
            )
        bool_checks = (
            entry.get("status") == "passed"
            and entry.get("body_line_executed") is True
            and entry.get("completed_return") is True
            and entry.get("escaped_exception") is False
            and entry.get("trace_intact") is True
        )
        int_checks = (
            type(entry.get("skipped")) is int and entry["skipped"] == 0
            and type(entry.get("failures")) is int and entry["failures"] == 0
            and type(entry.get("errors")) is int and entry["errors"] == 0
            and type(entry.get("expected_failures")) is int and entry["expected_failures"] == 0
            and type(entry.get("unexpected_successes")) is int and entry["unexpected_successes"] == 0
            and type(entry.get("collected_instances")) is int and entry["collected_instances"] >= 1
        )
        if not (bool_checks and int_checks):
            raise ValueError(
                f"{item.rel_path}:{item.firstlineno}: skipped or unexecuted test cannot supply an acceptance marker"
            )
    return by_key


def run_execution_proof(tree: Path, annotated: list[AnnotatedMethod]) -> dict:
    tree = Path(tree).resolve()
    if not annotated:
        return {
            "schema_version": PROOF_SCHEMA_VERSION,
            "tool": PROOF_TOOL,
            "tests": [],
        }
    targets = [
        {
            "module": item.module,
            "class_name": item.class_name,
            "method_name": item.method_name,
            "qualname": item.qualname,
            "rel_path": item.rel_path,
            "abs_path": item.abs_path,
            "sha256": item.sha256,
            "firstlineno": item.firstlineno,
            "def_lineno": item.def_lineno,
            "end_lineno": item.end_lineno,
        }
        for item in annotated
    ]
    spec_bytes = json.dumps(targets).encode("utf-8")
    deadline = time.monotonic() + PROOF_TIMEOUT_SECONDS
    r_fd, w_fd = os.pipe()
    with tempfile.TemporaryFile() as stderr_file:
        try:
            proc = subprocess.Popen(
                [sys.executable, "-I", str(Path(__file__).resolve()), _WORKER_FLAG, str(tree), str(w_fd)],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=stderr_file,
                pass_fds=(w_fd,),
                close_fds=True,
                cwd=str(tree),
            )
        finally:
            os.close(w_fd)
        try:
            assert proc.stdin is not None
            try:
                proc.stdin.write(spec_bytes)
                proc.stdin.close()
            except BrokenPipeError:
                pass
            chunks: list[bytes] = []
            while True:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    proc.kill()
                    proc.wait()
                    raise ValueError("Execution proof subprocess timed out")
                ready, _, _ = select.select([r_fd], [], [], remaining)
                if not ready:
                    proc.kill()
                    proc.wait()
                    raise ValueError("Execution proof subprocess timed out")
                chunk = os.read(r_fd, 65536)
                if not chunk:
                    break
                chunks.append(chunk)
        finally:
            os.close(r_fd)
        try:
            rc = proc.wait(timeout=max(0.0, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            raise ValueError("Execution proof subprocess timed out") from None
        stderr_file.seek(0)
        stderr_text = stderr_file.read().decode("utf-8", errors="replace").strip()

    raw = b"".join(chunks)
    if rc != 0 or not raw:
        detail = f": {stderr_text}" if stderr_text else ""
        raise ValueError(f"Execution proof subprocess failed (rc={rc}){detail}")
    try:
        proof = _loads_strict_json(raw.decode("utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"Execution proof subprocess emitted invalid JSON: {error}") from error
    validate_proof(proof, annotated)
    return proof


def load_and_validate_proof(path: Path, annotated: list[AnnotatedMethod]) -> dict:
    try:
        proof = _loads_strict_json(_read_text_no_symlink(path))
    except json.JSONDecodeError as error:
        raise ValueError(f"Execution proof file is not valid JSON: {error}") from error
    validate_proof(proof, annotated)
    return proof


def _atomic_write_json(path: Path, payload: dict) -> None:
    parent_fd, basename = _open_parent_dir_fd(Path(path), create_parents=True)
    tmp_name: str | None = None
    try:
        try:
            st = os.lstat(basename, dir_fd=parent_fd)
        except FileNotFoundError:
            st = None
        if st is not None:
            if stat.S_ISLNK(st.st_mode):
                raise ValueError(f"Refusing symlink target: {path}")
            if not stat.S_ISREG(st.st_mode):
                raise ValueError(f"Refusing non-regular target: {path}")

        data = (json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
        tmp_flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
        tmp_fd = -1
        for _ in range(16):
            candidate = f".{basename}.{secrets.token_hex(8)}.tmp"
            try:
                tmp_fd = os.open(candidate, tmp_flags, 0o600, dir_fd=parent_fd)
                tmp_name = candidate
                break
            except FileExistsError:
                continue
        if tmp_fd < 0 or tmp_name is None:
            raise OSError("Unable to allocate unique temporary proof file")
        try:
            with os.fdopen(tmp_fd, "wb") as handle:
                tmp_fd = -1
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
        finally:
            if tmp_fd >= 0:
                os.close(tmp_fd)

        try:
            st_after = os.lstat(basename, dir_fd=parent_fd)
        except FileNotFoundError:
            st_after = None
        if st_after is not None:
            if stat.S_ISLNK(st_after.st_mode):
                raise ValueError(f"Refusing symlink target: {path}")
            if not stat.S_ISREG(st_after.st_mode):
                raise ValueError(f"Refusing non-regular target: {path}")

        os.replace(tmp_name, basename, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
        tmp_name = None
    except BaseException:
        if tmp_name is not None:
            try:
                os.unlink(tmp_name, dir_fd=parent_fd)
            except OSError:
                pass
        raise
    finally:
        os.close(parent_fd)


def main(argv: list[str] | None = None) -> int:
    raw_argv = sys.argv[1:] if argv is None else list(argv)
    if len(raw_argv) == 3 and raw_argv[0] == _WORKER_FLAG:
        return _proof_worker(raw_argv[1], raw_argv[2])

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tree", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--issues", type=Path, required=True)
    parser.add_argument(
        "--proof",
        type=Path,
        help="validate saved JSON proof receipt structure (non-certifying; run --run-proof to certify)",
    )
    parser.add_argument("--run-proof", action="store_true", help="execute annotated tests in isolated subprocess")
    parser.add_argument("--write-proof", type=Path, help="run --run-proof and atomically write JSON proof receipt")
    args = parser.parse_args(raw_argv)

    if args.proof is not None and (args.run_proof or args.write_proof is not None):
        parser.exit(2, "--proof cannot be combined with --run-proof or --write-proof\n")

    try:
        annotated = scan_tree(args.tree)
        open_numbers = open_issues(args.issues)
        proven = False
        if args.run_proof or args.write_proof is not None:
            proof = run_execution_proof(args.tree, annotated)
            if args.write_proof is not None:
                _atomic_write_json(args.write_proof, proof)
            proven = True
        elif args.proof is not None:
            load_and_validate_proof(args.proof, annotated)
            proven = False
    except (OSError, ValueError, SyntaxError, tokenize.TokenError, json.JSONDecodeError) as error:
        parser.exit(2, f"{error}\n")

    references: dict[int, list[tuple[str, str, str]]] = {floor: [] for floor in ISSUES}
    for item in annotated:
        for floor, kind, where in item.markers:
            references[floor].append((kind, item.qualname, where))

    if proven:
        print("Verified non-skipping execution proof for all annotated acceptance tests.")
    elif args.proof is not None:
        print(
            "Validated saved proof receipt structure (unproven: saved receipts never certify "
            "measurement tests). Supply --run-proof on this tree to certify measurement tests."
        )
    else:
        print("Static test and issue references only (unproven). Supply --run-proof to certify measurement tests.")
    print(f"Issue map: {SOURCE}")
    print(f"Issue state snapshot: {args.issues}")

    missing: list[int] = []
    for floor, issue in ISSUES.items():
        refs = references[floor]
        has_measurement = any(kind == "measurement" for kind, _, _ in refs)
        if has_measurement and proven:
            state = "MEASUREMENT TEST"
        elif issue in open_numbers:
            state = "OPEN ISSUE"
        elif has_measurement:
            state = "UNPROVEN MEASUREMENT"
            missing.append(floor)
        else:
            state = "MISSING"
            missing.append(floor)
        issue_note = f"  https://github.com/librationhq/platform/issues/{issue}" if issue in open_numbers else ""
        print(f"{f'AC-{floor}':<5} {state}{issue_note}")
        suffix = "" if proven else " [unproven]"
        for kind, name, where in refs:
            print(f"      {kind} {name} ({where}){suffix}")
    return int(bool(missing))


if __name__ == "__main__":
    raise SystemExit(main())
