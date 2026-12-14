"""Runner-backed test collection verifier for `PRODUCT_RULINGS.md` (#2215 PR-B).

PR-A checks citation syntax and git-tracked file integrity. This sibling module
asks the REAL test runners — Python's `unittest.TestLoader` (in an isolated
`python -B` subprocess) and the local Vitest binary (`web/node_modules/.bin/vitest
list <filters...> --json`, never `npx`) — to actually load and collect runnable
tests for every test file and symbol cited on a `kept by:` line in
`PRODUCT_RULINGS.md`.

Ways a cited ruling test can silently stop protecting people, each witnessed by
a synthetic tree below:
- a cited Python test file has a `SyntaxError`, `ImportError`, or load failure
  under `unittest.TestLoader`;
- a cited Python test file collects 0 `TestCase` methods;
- every test in a cited Python test file (or a cited `TestCase` / `test_*`
  target) is unconditionally `@unittest.skip` or `@unittest.expectedFailure`;
- a cited Python `ClassName`, `ClassName::test_method`, or `::test_func` symbol
  does not exist, is not collectable by `unittest.TestLoader`, or collects 0
  runnable tests;
- a cited web `.test.{ts,tsx,js,jsx}` file is missing from git, absent from
  Vitest collection, empty, all-skipped/todo, broken (parse/transform error),
  or missing a cited test title under real Vitest;
- a cited file path is untracked, missing, ambiguous in git, or not a test file.

Scope & limits stated plainly:
- This verifies collection and non-skipped/non-xfail runnability via the real
  runners, not runtime assertions (CI's full suite and `vitest run` execute the
  bodies).
- `vitest list --json` omits `it.skip` and `it.todo` automatically; web
  `it.fails` marks are separately governed by `test_web_marks.py`.
- Commit `3440a4c8` (#2455) moved `NeverRenderedWebCardIsOwnedAndEnds` from
  `test_overlay_release.py` to `test_overlay_release_part2.py` without editing
  wall-path `PRODUCT_RULINGS.md:275`. The real-repo test pins that single
  sharding relocation explicitly — still collecting all four cited symbols from
  `test_overlay_release_part2.py` via `unittest.TestLoader` — and fails if it
  becomes stale. The verifier itself carries NO default relocations.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest
from typing import NamedTuple

from packages.spine.reasons import has_visible_character

REPO = pathlib.Path(__file__).resolve().parents[3]
VITEST_BIN = REPO / "web" / "node_modules" / ".bin" / "vitest"
VITEST_CWD = REPO / "web"
RUNNER_TIMEOUT = 120

#: Pre-existing sharding split from commit 3440a4c8 (#2455) while
#: `PRODUCT_RULINGS.md` (WALL-WORDS) still cites `test_overlay_release.py`.
_KNOWN_SHARD_RELOCATIONS: dict[tuple[str, str], str] = {
    (
        "packages/spine/tests/test_overlay_release.py",
        "NeverRenderedWebCardIsOwnedAndEnds",
    ): "packages/spine/tests/test_overlay_release_part2.py",
}

#: Pre-existing lifecycle citation in `PRODUCT_RULINGS.md:1140` (WALL-WORDS)
#: where `JourneyOne.setUpClass` explicitly cites the ruling in setup.
_KNOWN_LEGACY_LIFECYCLE_CITATIONS: frozenset[tuple[str, str]] = frozenset({
    ("packages/spine/tests/test_journey_1_member_reports.py", "JourneyOne::setUpClass"),
})

_KEPT_BY_RE = re.compile(r"^(?:\s*>\s*)*\s*kept by(?:\s*\([^)]*\))?:\s*(.+)$")
_KNOWN_TRAILING_BRACKET_RE = re.compile(
    r"(?:\s*(?:\[cited in module text only\]"
    r"|\[some give the number without its date; the date is read from context\]))+\s*$"
)
_MORE_NOTE_RE = re.compile(r"\(\+\d+\s+more\)\s*$")
_READING_NOTE_RE = re.compile(r"\(the whole behaviour[^)]*\)\s*$")
_CODE_OR_PATH_HINT_RE = re.compile(r"(?:\.(?:py|tsx?|jsx?|mjs|cjs)\b|/|::)")
_MODULE_TEXT_RE = re.compile(r"^\(module text\)\s*$")
_PY_ENTRY_RE = re.compile(
    r"^([A-Za-z0-9_./-]+\.py)"
    r"(?:(?:::\s*|\s+)([A-Za-z_][A-Za-z0-9_]*(?:(?:::|\.)[A-Za-z_][A-Za-z0-9_]*)?))?"
    r"(?:\s*\(module text\))?$"
)
_WEB_ENTRY_RE = re.compile(r"^([A-Za-z0-9_./-]+\.test\.(?:tsx|ts|jsx|js))(?:\s+(.*))?$")
_FILE_TOKEN_RE = re.compile(r"^[A-Za-z0-9_./-]+\.(?:py|test\.(?:tsx|ts|jsx|js))$")
_SYMBOL_TOKEN_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(?:(?:::|\.)[A-Za-z_][A-Za-z0-9_]*)*$")
_FENCE_OPEN_RE = re.compile(r"^(`{3,}|~{3,})")
_CONNECTOR_SPLIT_RE = re.compile(r"\s*(?:,|&|\||\band\b)\s*")
_PY_TEST_PATH_RE = re.compile(
    r"^(?:packages/[^/]+/tests/(?:.+/)?test[^/]*\.py|road/test[^/]*\.py)$"
)
_WEB_TEST_PATH_RE = re.compile(r"^web/(?:.+/)?[^/]+\.test\.(?:tsx|ts|jsx|js)$")


class Citation(NamedTuple):
    lineno: int
    file_token: str
    symbol: str | None = None
    web_title: str | None = None


class RunnerReport(NamedTuple):
    python_files: dict[str, int]
    web_files: dict[str, int]
    checked_python_symbols: int
    checked_web_titles: int
    used_relocations: tuple[tuple[str, str], ...]
    used_legacy_lifecycle: tuple[tuple[str, str], ...]
    failures: tuple[str, ...]


_PY_LOADER_SCRIPT = r"""
import importlib, inspect, json, pathlib, sys, unittest

real_stdout = sys.stdout
sys.stdout = sys.stderr
payload = json.loads(sys.stdin.read())
repo_root = pathlib.Path(payload["repo_root"]).resolve()
sys.path.insert(0, str(repo_root))

LIFECYCLE_HOOKS = frozenset({
    "setUp", "tearDown", "setUpClass", "tearDownClass",
    "setUpModule", "tearDownModule", "addCleanup", "doCleanups", "subTest",
    "asyncSetUp", "asyncTearDown", "addAsyncCleanup",
})
allowed_lifecycle = {tuple(pair) for pair in payload.get("allowed_lifecycle", [])}
used_lifecycle = set()

def path_to_module(rel_path):
    return rel_path[:-3].replace("/", ".")

def tail_msg(text, limit=400):
    return text[-limit:] if len(text) > limit else text

def verify_module_origin(mod, rel_path):
    mod_file = getattr(mod, "__file__", None)
    if not mod_file:
        return f"loaded module has no __file__ (expected {rel_path})"
    expected = (repo_root / rel_path).resolve()
    actual = pathlib.Path(mod_file).resolve()
    if actual != expected:
        return f"loaded module resolved outside target repo (expected {rel_path})"
    return None

def flatten_cases(suite):
    cases, stack = [], [suite]
    while stack:
        item = stack.pop()
        if isinstance(item, unittest.TestSuite):
            stack.extend(reversed(list(item)))
        else:
            cases.append(item)
    return cases

def inspect_suite(suite, loader_errors):
    errors = list(loader_errors)
    total = 0
    runnable_ids = set()
    for case in flatten_cases(suite):
        if type(case).__module__ == "unittest.loader":
            errors.append(f"unittest loader failure placeholder: {case.id()}")
            continue
        total += 1
        method = getattr(case, case._testMethodName, None)
        if inspect.iscoroutinefunction(method) and not isinstance(case, unittest.IsolatedAsyncioTestCase):
            errors.append(f"{case.id()}: async def test on non-async TestCase")
            continue
        skipped = bool(getattr(case.__class__, "__unittest_skip__", False)
                       or getattr(method, "__unittest_skip__", False))
        xfail = bool(getattr(case.__class__, "__unittest_expecting_failure__", False)
                     or getattr(method, "__unittest_expecting_failure__", False))
        if not skipped and not xfail:
            runnable_ids.add(case.id())
    return errors, total, runnable_ids

def load_target(dotted_name):
    loader = unittest.TestLoader()
    try:
        suite = loader.loadTestsFromName(dotted_name)
    except BaseException as exc:
        return [f"{type(exc).__name__}: {exc}"], 0, set()
    return inspect_suite(suite, loader.errors)

module_counts, module_runnable_ids, failures = {}, {}, []
for rel in payload["modules"]:
    mod_name = path_to_module(rel)
    errors, total, runnable_ids = load_target(mod_name)
    if errors:
        failures.append(f"{rel}: unittest.TestLoader failed: {tail_msg(errors[0])}")
        continue
    loaded_mod = sys.modules.get(mod_name)
    origin_err = verify_module_origin(loaded_mod, rel) if loaded_mod is not None else f"{mod_name} not in sys.modules"
    if origin_err:
        failures.append(f"{rel}: {origin_err}")
        continue
    if total == 0:
        failures.append(f"{rel}: unittest.TestLoader collected 0 tests")
    elif not runnable_ids:
        failures.append(f"{rel}: all {total} collected test(s) are skipped or expectedFailure (0 runnable tests)")
    else:
        module_counts[rel] = len(runnable_ids)
        module_runnable_ids[rel] = runnable_ids

checked_symbols = 0
for entry in payload["symbols"]:
    checked_symbols += 1
    lineno, cited_file, target_file, symbol = (
        entry["lineno"], entry["file"], entry["target_file"], entry["symbol"]
    )
    mod_name = path_to_module(target_file)
    try:
        mod = importlib.import_module(mod_name)
    except BaseException as exc:
        failures.append(f"line {lineno}: {cited_file} {symbol}: could not import {target_file}: {type(exc).__name__}: {exc}")
        continue
    origin_err = verify_module_origin(mod, target_file)
    if origin_err:
        failures.append(f"line {lineno}: {cited_file} {symbol}: {origin_err}")
        continue
    dotted = symbol.replace("::", ".")
    parts = dotted.split(".")
    if target_file != cited_file:
        try:
            cited_mod = importlib.import_module(path_to_module(cited_file))
            if hasattr(cited_mod, parts[0]):
                failures.append(f"line {lineno}: {cited_file} already defines {parts[0]}; remove stale shard relocation to {target_file}")
                continue
        except BaseException:
            pass
    obj, parent, missing = mod, None, False
    for part in parts:
        parent = obj
        if hasattr(obj, part):
            obj = getattr(obj, part)
        else:
            missing = True
            break
    if missing:
        failures.append(f"line {lineno}: {cited_file} {symbol}: symbol not found in {target_file}")
        continue
    mod_ids = module_runnable_ids.get(target_file, set())
    is_tc_class = isinstance(obj, type) and issubclass(obj, unittest.TestCase)
    if is_tc_class or parts[-1].startswith("test_"):
        errors, total, sym_ids = load_target(f"{mod_name}.{dotted}")
        if errors:
            failures.append(f"line {lineno}: {cited_file} {symbol}: unittest.TestLoader failed: {tail_msg(errors[0])}")
        elif total == 0:
            failures.append(f"line {lineno}: {cited_file} {symbol}: unittest.TestLoader collected 0 tests")
        elif not sym_ids:
            failures.append(f"line {lineno}: {cited_file} {symbol}: all {total} collected test(s) are skipped or expectedFailure (0 runnable tests)")
        elif not (sym_ids & mod_ids):
            failures.append(f"line {lineno}: {cited_file} {symbol}: excluded from module collection (e.g. by load_tests) in {target_file}")
        continue

    if len(parts) > 2:
        failures.append(f"line {lineno}: {cited_file} {symbol}: nested non-test attribute is not a valid test citation")
        continue
    attr_name = parts[-1]
    if attr_name in LIFECYCLE_HOOKS:
        key = (cited_file, symbol)
        if key not in allowed_lifecycle:
            failures.append(f"line {lineno}: {cited_file} {symbol}: unittest lifecycle fixture {attr_name!r} is not a runnable test citation")
            continue
        used_lifecycle.add(key)

    if isinstance(parent, type):
        if attr_name not in parent.__dict__:
            failures.append(f"line {lineno}: {cited_file} {symbol}: {attr_name!r} is inherited, not defined on {parent.__name__}")
            continue
        raw = parent.__dict__[attr_name]
        unwrapped = raw.__func__ if isinstance(raw, (staticmethod, classmethod)) else raw
        if not callable(unwrapped):
            failures.append(f"line {lineno}: {cited_file} {symbol}: {attr_name!r} on {parent.__name__} is not callable")
            continue
        if getattr(unwrapped, "__module__", None) != mod_name:
            failures.append(f"line {lineno}: {cited_file} {symbol}: {attr_name!r} is not owned by {target_file}")
            continue
        if issubclass(parent, unittest.TestCase):
            parent_name = ".".join(parts[:-1])
            errors, _total, parent_ids = load_target(f"{mod_name}.{parent_name}")
            if errors or not (parent_ids & mod_ids):
                failures.append(f"line {lineno}: {cited_file} {symbol}: enclosing TestCase {parent_name} has 0 runnable tests in module collection (load_tests)")
        elif getattr(parent, "__module__", None) != mod_name:
            failures.append(f"line {lineno}: {cited_file} {symbol}: enclosing class {parent.__name__} is not owned by {target_file}")
    else:
        if attr_name not in mod.__dict__:
            failures.append(f"line {lineno}: {cited_file} {symbol}: {attr_name!r} is not defined directly in {target_file}")
            continue
        if not callable(obj):
            failures.append(f"line {lineno}: {cited_file} {symbol}: {attr_name!r} is not callable (module/constant citations are refused)")
            continue
        if getattr(obj, "__module__", None) != mod_name:
            failures.append(f"line {lineno}: {cited_file} {symbol}: {attr_name!r} is imported, not owned by {target_file}")
            continue
        if not mod_ids:
            failures.append(f"line {lineno}: {cited_file} {symbol}: module {target_file} collected 0 runnable tests")

real_stdout.write(json.dumps({
    "module_counts": module_counts,
    "checked_symbols": checked_symbols,
    "used_lifecycle": sorted(list(pair) for pair in used_lifecycle),
    "failures": failures,
}))
"""


def _git_tracked_files(repo_root: pathlib.Path) -> tuple[set[str], dict[str, list[str]]]:
    proc = subprocess.run(
        ["git", "-C", str(repo_root), "ls-files", "-z"],
        capture_output=True, check=True, timeout=30,
    )
    tracked = {raw.decode("utf-8", "surrogateescape") for raw in proc.stdout.split(b"\0") if raw}
    by_basename: dict[str, list[str]] = {}
    for rel in sorted(tracked):
        by_basename.setdefault(pathlib.Path(rel).name, []).append(rel)
    return tracked, by_basename


def _split_semicolons_outside_backticks(text: str) -> list[str]:
    clauses: list[str] = []
    buf: list[str] = []
    in_tick = False
    for ch in text:
        if ch == "`":
            in_tick = not in_tick
            buf.append(ch)
        elif ch == ";" and not in_tick:
            clauses.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    clauses.append("".join(buf))
    return clauses


def _parse_plain_entry(lineno: int, piece: str) -> tuple[Citation | None, str | None]:
    py_match = _PY_ENTRY_RE.match(piece)
    if py_match:
        return Citation(lineno, py_match.group(1), symbol=py_match.group(2)), None
    web_match = _WEB_ENTRY_RE.match(piece)
    if web_match:
        rest = (web_match.group(2) or "").strip()
        title = None if (not has_visible_character(rest) or _MODULE_TEXT_RE.match(rest)) else rest
        return Citation(lineno, web_match.group(1), web_title=title), None
    return None, f"line {lineno}: unrecognized kept-by entry: {piece!r}"


def _parse_backtick_clause(lineno: int, clause: str) -> tuple[list[Citation], list[str]]:
    if clause.count("`") % 2 != 0:
        return [], [f"line {lineno}: unclosed backtick in kept-by clause: {clause!r}"]
    citations: list[Citation] = []
    errors: list[str] = []
    owner_files: list[str] = []
    owner_used = False
    bare_pending: list[str] = []
    bare_attached: set[str] = set()

    for idx, raw_seg in enumerate(re.split(r"`([^`]*)`", clause)):
        if idx % 2 == 0:
            cleaned = raw_seg.strip()
            cleaned = cleaned.rstrip(".").strip()
            if not has_visible_character(cleaned):
                continue
            for piece in _CONNECTOR_SPLIT_RE.split(cleaned):
                piece = _strip_safe_reading_note(_MORE_NOTE_RE.sub("", piece.strip()).strip())
                piece = piece.rstrip(".").strip()
                if not has_visible_character(piece) or _MODULE_TEXT_RE.match(piece):
                    continue
                cit, err = _parse_plain_entry(lineno, piece)
                if err is not None:
                    errors.append(err)
                elif cit is not None:
                    citations.append(cit)
                    if cit.symbol is None and cit.web_title is None and cit.file_token.endswith(".py"):
                        owner_files = [cit.file_token] if owner_used else [*owner_files, cit.file_token]
                        owner_used = False
                    elif cit.symbol is not None:
                        owner_files = [cit.file_token]
                        owner_used = True
            continue

        tok = raw_seg.strip()
        if not has_visible_character(tok):
            errors.append(f"line {lineno}: empty backtick token in kept-by line")
            continue
        py_m = _PY_ENTRY_RE.match(tok)
        if py_m and py_m.group(2) is not None:
            citations.append(Citation(lineno, py_m.group(1), symbol=py_m.group(2)))
            owner_files = [py_m.group(1)]
            owner_used = True
            continue
        if _FILE_TOKEN_RE.match(tok):
            bare_pending.append(tok)
            if tok.endswith(".py"):
                owner_files = [tok] if owner_used else [*owner_files, tok]
                owner_used = False
            continue
        web_m = _WEB_ENTRY_RE.match(tok)
        if web_m:
            rest = (web_m.group(2) or "").strip()
            title = None if (not has_visible_character(rest) or _MODULE_TEXT_RE.match(rest)) else rest
            citations.append(Citation(lineno, web_m.group(1), web_title=title))
            continue
        if _SYMBOL_TOKEN_RE.match(tok):
            if len(owner_files) == 1:
                citations.append(Citation(lineno, owner_files[0], symbol=tok))
                bare_attached.add(owner_files[0])
                owner_used = True
            elif not owner_files:
                errors.append(f"line {lineno}: backticked symbol {tok!r} has no preceding test file")
            else:
                errors.append(
                    f"line {lineno}: backticked symbol {tok!r} is ambiguous across multiple cited files {owner_files}"
                )
            continue
        errors.append(f"line {lineno}: unrecognized backtick token in kept-by line: {tok!r}")

    for bare in bare_pending:
        if bare not in bare_attached:
            citations.append(Citation(lineno, bare))
    return citations, errors


def _strip_safe_reading_note(text: str) -> str:
    match = _READING_NOTE_RE.search(text)
    if match and not _CODE_OR_PATH_HINT_RE.search(match.group(0)):
        return text[:match.start()].strip()
    return text


def _strip_inline_html_comments(
    raw_line: str, lineno: int, in_html_comment: bool, comment_open_line: int | None
) -> tuple[str, bool, int | None]:
    line = raw_line
    if in_html_comment:
        close_idx = line.find("-->")
        if close_idx == -1:
            return "", True, comment_open_line
        line = line[close_idx + 3:]
        in_html_comment = False
        comment_open_line = None
    while "<!--" in line:
        start = line.find("<!--")
        end = line.find("-->", start + 4)
        if end != -1:
            line = line[:start] + " " + line[end + 3:]
        else:
            line = line[:start]
            in_html_comment = True
            comment_open_line = lineno
            break
    return line, in_html_comment, comment_open_line


def _extract_kept_by_citations(text: str) -> tuple[list[Citation], list[str]]:
    citations: list[Citation] = []
    errors: list[str] = []
    fence_marker: str | None = None
    fence_open_line: int | None = None
    in_html_comment = False
    comment_open_line: int | None = None

    for lineno, raw_line in enumerate(text.splitlines(), 1):
        stripped = raw_line.strip()
        if fence_marker is not None:
            if stripped.startswith(fence_marker[0] * len(fence_marker)) and not has_visible_character(
                stripped.lstrip(fence_marker[0])
            ):
                fence_marker = None
                fence_open_line = None
            continue
        if not in_html_comment:
            fence_open = _FENCE_OPEN_RE.match(stripped)
            if fence_open:
                fence_marker = fence_open.group(1)
                fence_open_line = lineno
                continue

        visible_line, in_html_comment, comment_open_line = _strip_inline_html_comments(
            raw_line, lineno, in_html_comment, comment_open_line
        )
        if not has_visible_character(visible_line):
            continue

        match = _KEPT_BY_RE.match(visible_line)
        if not match:
            continue
        body = _KNOWN_TRAILING_BRACKET_RE.sub("", match.group(1).strip()).strip()
        body = _MORE_NOTE_RE.sub("", body).strip()
        found_on_line = False
        had_error_on_line = False
        for raw_part in _split_semicolons_outside_backticks(body):
            part = _strip_safe_reading_note(_MORE_NOTE_RE.sub("", raw_part.strip()).strip())
            if not has_visible_character(part):
                continue
            if "`" in part:
                cits, errs = _parse_backtick_clause(lineno, part)
                citations.extend(cits)
                errors.extend(errs)
                found_on_line = found_on_line or bool(cits)
                had_error_on_line = had_error_on_line or bool(errs)
                continue
            cit, err = _parse_plain_entry(lineno, part)
            if err is not None:
                errors.append(err)
                had_error_on_line = True
            elif cit is not None:
                citations.append(cit)
                found_on_line = True
        if not found_on_line and not had_error_on_line:
            errors.append(f"line {lineno}: kept-by line yielded no test citations")
    if in_html_comment:
        errors.append(f"line {comment_open_line}: unclosed HTML comment '<!--' in rulings file")
    if fence_marker is not None:
        errors.append(f"line {fence_open_line}: unclosed fenced code block in rulings file")
    return citations, errors


def _run_python_collection(
    repo_root: pathlib.Path,
    modules: list[str],
    symbols: list[dict[str, object]],
    *,
    allowed_lifecycle: frozenset[tuple[str, str]] = frozenset(),
) -> tuple[dict[str, int], int, tuple[tuple[str, str], ...], list[str]]:
    if not modules and not symbols:
        return {}, 0, (), []
    payload = json.dumps({
        "repo_root": str(repo_root.resolve()),
        "modules": modules,
        "symbols": symbols,
        "allowed_lifecycle": sorted([f, s] for f, s in allowed_lifecycle),
    })
    clean_env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    proc = subprocess.run(
        [sys.executable, "-I", "-B", "-c", _PY_LOADER_SCRIPT],
        input=payload, cwd=repo_root, env=clean_env,
        capture_output=True, text=True, timeout=RUNNER_TIMEOUT,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()[-400:]
        return {}, 0, (), [f"python unittest collector exited {proc.returncode}: {detail}"]
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        return {}, 0, (), [f"python unittest collector returned invalid JSON: {exc}"]
    return (
        {str(k): int(v) for k, v in data["module_counts"].items()},
        int(data["checked_symbols"]),
        tuple((str(p[0]), str(p[1])) for p in data.get("used_lifecycle", [])),
        [str(item) for item in data["failures"]],
    )


def _web_title_matches(cited_prefix: str, full_name: str) -> bool:
    """Match `cited_prefix` against the leaf test title (or full `describe > it`
    path only when `cited_prefix` itself contains `" > "`) as a word-boundary prefix."""
    if not cited_prefix:
        return False
    target = full_name if " > " in cited_prefix else full_name.rsplit(" > ", 1)[-1]
    if not target.startswith(cited_prefix):
        return False
    if len(target) == len(cited_prefix):
        return True
    last_char = cited_prefix[-1]
    next_char = target[len(cited_prefix)]
    return not (
        (last_char.isalnum() or last_char == "_")
        and (next_char.isalnum() or next_char == "_")
    )


def _run_web_collection(
    repo_root: pathlib.Path,
    web_files: list[str],
    web_titles: list[tuple[int, str, str]],
    *,
    vitest_bin: pathlib.Path,
    vitest_cwd: pathlib.Path,
    use_own_config: bool,
) -> tuple[dict[str, int], int, list[str]]:
    if not web_files:
        return {}, 0, []
    if not vitest_bin.is_file():
        return {}, 0, [f"local vitest binary not found: {vitest_bin.name}"]

    web_root = (repo_root / "web").resolve()
    filters: list[str] = []
    for rel in web_files:
        resolved = (repo_root / rel).resolve()
        if not resolved.is_relative_to(web_root):
            return {}, 0, [f"{rel}: web test path escapes web/ root"]
        # Pass exact resolved absolute paths BEFORE --json so leading '-'
        # filenames cannot inject CLI flags into cac and Vitest matches the
        # literal path prefix via isAbsolute(f) && t.startsWith(f).
        filters.append(str(resolved))
    if use_own_config:
        cmd, cwd = [str(vitest_bin), "list", *filters, "--json"], repo_root / "web"
    else:
        cmd = [
            str(vitest_bin), "list", *filters,
            "--root", str(web_root),
            "--globals", "--environment", "node", "--json",
        ]
        cwd = vitest_cwd

    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=RUNNER_TIMEOUT)
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()[-400:]
        return {}, 0, [f"vitest list exited {proc.returncode}: {detail}"]
    try:
        collected = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        return {}, 0, [f"vitest list returned invalid JSON: {exc}"]
    if not isinstance(collected, list):
        return {}, 0, ["vitest list JSON output was not a list"]

    by_resolved: dict[pathlib.Path, list[str]] = {}
    for item in collected:
        if not isinstance(item, dict) or "file" not in item or "name" not in item:
            return {}, 0, [f"vitest list emitted malformed entry: {item!r}"]
        by_resolved.setdefault(pathlib.Path(str(item["file"])).resolve(), []).append(str(item["name"]))

    counts: dict[str, int] = {}
    failures: list[str] = []
    for rel in web_files:
        names = by_resolved.get((repo_root / rel).resolve(), [])
        if not names:
            failures.append(f"{rel}: vitest list collected 0 non-skipped runnable tests")
        else:
            counts[rel] = len(names)

    checked_titles = 0
    for lineno, rel, title_prefix in web_titles:
        checked_titles += 1
        names = by_resolved.get((repo_root / rel).resolve(), [])
        if not any(_web_title_matches(title_prefix, name) for name in names):
            failures.append(
                f"line {lineno}: {rel}: cited web test title not found in vitest collection: {title_prefix!r}"
            )
    return counts, checked_titles, failures


def verify_product_rulings_runners(
    repo_root: pathlib.Path = REPO,
    *,
    rulings_relpath: str = "PRODUCT_RULINGS.md",
    vitest_bin: pathlib.Path | None = None,
    vitest_cwd: pathlib.Path | None = None,
    use_own_vitest_config: bool = True,
    shard_relocations: dict[tuple[str, str], str] | None = None,
    allowed_lifecycle: frozenset[tuple[str, str]] | None = None,
) -> RunnerReport:
    """Verify every `kept by:` test file and symbol in `PRODUCT_RULINGS.md`
    against real `unittest.TestLoader` and local `./node_modules/.bin/vitest`."""
    repo_root = pathlib.Path(repo_root).resolve()
    rulings_path = repo_root / rulings_relpath
    if not rulings_path.is_file():
        return RunnerReport({}, {}, 0, 0, (), (), (f"{rulings_relpath}: file not found",))

    citations, failures = _extract_kept_by_citations(rulings_path.read_text(encoding="utf-8"))
    if not citations and not failures:
        failures.append(f"{rulings_relpath}: no kept-by citations found")

    try:
        tracked, by_basename = _git_tracked_files(repo_root)
    except (OSError, subprocess.SubprocessError) as exc:
        return RunnerReport({}, {}, 0, 0, (), (), (f"git ls-files failed: {exc}",))

    relocations = dict(shard_relocations or {})
    used_relocations: set[tuple[str, str]] = set()
    py_files: set[str] = set()
    web_files: set[str] = set()
    py_symbols: list[dict[str, object]] = []
    web_titles: list[tuple[int, str, str]] = []

    for cit in citations:
        if "/" in cit.file_token:
            if cit.file_token not in tracked:
                failures.append(f"line {cit.lineno}: cited file {cit.file_token!r} is not tracked in git")
                continue
            resolved = cit.file_token
        else:
            matches = by_basename.get(cit.file_token, [])
            if not matches:
                failures.append(f"line {cit.lineno}: cited file {cit.file_token!r} is not tracked in git")
                continue
            if len(matches) > 1:
                failures.append(f"line {cit.lineno}: cited file {cit.file_token!r} is ambiguous in git: {matches}")
                continue
            resolved = matches[0]

        if _PY_TEST_PATH_RE.match(resolved):
            py_files.add(resolved)
            if cit.symbol is not None:
                root_symbol = cit.symbol.replace("::", ".").split(".")[0]
                reloc_key = (resolved, root_symbol)
                target_file = resolved
                if reloc_key in relocations:
                    reloc_target = relocations[reloc_key]
                    if reloc_target not in tracked:
                        failures.append(f"line {cit.lineno}: shard relocation target {reloc_target!r} is not tracked in git")
                        continue
                    used_relocations.add(reloc_key)
                    target_file = reloc_target
                    py_files.add(target_file)
                py_symbols.append({"lineno": cit.lineno, "file": resolved, "target_file": target_file, "symbol": cit.symbol})
        elif _WEB_TEST_PATH_RE.match(resolved):
            web_files.add(resolved)
            if cit.web_title is not None:
                web_titles.append((cit.lineno, resolved, cit.web_title))
        else:
            failures.append(f"line {cit.lineno}: cited file {resolved!r} is not a recognized Python or web test module")

    py_counts, checked_py_symbols, used_lifecycle, py_failures = _run_python_collection(
        repo_root,
        sorted(py_files),
        py_symbols,
        allowed_lifecycle=allowed_lifecycle or frozenset(),
    )
    failures.extend(py_failures)
    web_counts, checked_web_titles, web_failures = _run_web_collection(
        repo_root,
        sorted(web_files),
        web_titles,
        vitest_bin=vitest_bin or (repo_root / "web" / "node_modules" / ".bin" / "vitest"),
        vitest_cwd=vitest_cwd or (repo_root / "web"),
        use_own_config=use_own_vitest_config,
    )
    failures.extend(web_failures)
    return RunnerReport(
        python_files=py_counts,
        web_files=web_counts,
        checked_python_symbols=checked_py_symbols,
        checked_web_titles=checked_web_titles,
        used_relocations=tuple(sorted(used_relocations)),
        used_legacy_lifecycle=used_lifecycle,
        failures=tuple(failures),
    )


def _verify_synthetic(
    files: dict[str, str],
    *,
    untracked: dict[str, str] | None = None,
    delete_after_add: tuple[str, ...] = (),
    vitest_bin: pathlib.Path | None = VITEST_BIN,
) -> RunnerReport:
    with tempfile.TemporaryDirectory(prefix="rulings-runner-") as tmp:
        root = pathlib.Path(tmp)
        for rel, content in files.items():
            target = root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(textwrap.dedent(content), encoding="utf-8")
        subprocess.run(["git", "-C", str(root), "init", "-q"], check=True, capture_output=True)
        if files:
            subprocess.run(["git", "-C", str(root), "add", "--", *sorted(files)], check=True, capture_output=True)
        for rel in delete_after_add:
            (root / rel).unlink()
        for rel, content in (untracked or {}).items():
            target = root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(textwrap.dedent(content), encoding="utf-8")
        return verify_product_rulings_runners(
            root, vitest_bin=vitest_bin, vitest_cwd=VITEST_CWD, use_own_vitest_config=False,
        )


_VALID_PY = (
    "import unittest\n\n"
    "class FictionalRulingTest(unittest.TestCase):\n"
    "    def test_fictional_campus_rule_holds(self):\n"
    "        self.assertEqual(2 + 2, 4)\n"
)


class RealProductRulingsRunnerTest(unittest.TestCase):
    """Run the real Python and Vitest collectors against this repository's `PRODUCT_RULINGS.md`."""

    @classmethod
    def setUpClass(cls):
        cls.report = verify_product_rulings_runners(
            REPO,
            shard_relocations=_KNOWN_SHARD_RELOCATIONS,
            allowed_lifecycle=_KNOWN_LEGACY_LIFECYCLE_CITATIONS,
        )

    def test_every_cited_test_file_and_symbol_collects_runnable_tests(self):
        self.assertEqual(
            list(self.report.failures),
            [],
            "PRODUCT_RULINGS.md cites test files or symbols that failed real runner collection:\n"
            + "\n".join(self.report.failures),
        )

    def test_collection_covers_both_python_and_web_runners_non_vacuously(self):
        self.assertGreaterEqual(len(self.report.python_files), 29)
        self.assertGreaterEqual(len(self.report.web_files), 1)
        self.assertIn("web/src/console/Holds.test.tsx", self.report.web_files)
        self.assertGreater(self.report.web_files["web/src/console/Holds.test.tsx"], 10)
        self.assertGreaterEqual(self.report.checked_python_symbols, 70)
        self.assertGreaterEqual(self.report.checked_web_titles, 3)

    def test_known_shard_relocations_are_not_stale(self):
        stale_reloc = sorted(set(_KNOWN_SHARD_RELOCATIONS) - set(self.report.used_relocations))
        self.assertEqual(
            stale_reloc, [],
            "remove stale _KNOWN_SHARD_RELOCATIONS entries once PRODUCT_RULINGS.md updates: " + str(stale_reloc),
        )
        stale_lifecycle = sorted(set(_KNOWN_LEGACY_LIFECYCLE_CITATIONS) - set(self.report.used_legacy_lifecycle))
        self.assertEqual(
            stale_lifecycle, [],
            "remove stale _KNOWN_LEGACY_LIFECYCLE_CITATIONS entries once PRODUCT_RULINGS.md updates: " + str(stale_lifecycle),
        )


class PythonRunnerSelfTest(unittest.TestCase):
    """Prove `unittest.TestLoader` verification fails loudly on broken, empty, muted, or missing shapes."""

    @staticmethod
    def _run_py(kept_by: str, rel_file: str, source: str) -> RunnerReport:
        return _verify_synthetic({
            "PRODUCT_RULINGS.md": f"kept by: {kept_by}\n",
            "packages/spine/tests/__init__.py": "",
            rel_file: source,
        })

    def test_valid_python_test_file_and_symbol_pass(self):
        report = _verify_synthetic({
            "PRODUCT_RULINGS.md": (
                "kept by: test_fictional.py FictionalRulingTest::test_fictional_campus_rule_holds; "
                "road/test_fictional_road.py::FictionalRulingTest.test_fictional_campus_rule_holds\n"
            ),
            "packages/spine/tests/__init__.py": "",
            "packages/spine/tests/test_fictional.py": _VALID_PY,
            "road/test_fictional_road.py": _VALID_PY,
        })
        self.assertEqual(report.failures, ())
        self.assertEqual(report.python_files, {
            "packages/spine/tests/test_fictional.py": 1, "road/test_fictional_road.py": 1,
        })
        self.assertEqual(report.checked_python_symbols, 2)

    def test_syntax_error_in_cited_python_test_fails_loudly(self):
        joined = "\n".join(self._run_py(
            "test_broken_syntax.py (module text)",
            "packages/spine/tests/test_broken_syntax.py",
            "def broken(:\n    pass\n",
        ).failures)
        self.assertIn("test_broken_syntax.py", joined)
        self.assertIn("SyntaxError", joined)

    def test_import_error_in_cited_python_test_fails_loudly(self):
        joined = "\n".join(self._run_py(
            "test_broken_import.py (module text)",
            "packages/spine/tests/test_broken_import.py",
            "import nonexistent_fictional_dependency_999\n",
        ).failures)
        self.assertIn("test_broken_import.py", joined)
        self.assertIn("nonexistent_fictional_dependency_999", joined)

    def test_empty_python_test_file_with_zero_testcases_fails_loudly(self):
        joined = "\n".join(self._run_py(
            "test_empty.py (module text)",
            "packages/spine/tests/test_empty.py",
            "FICTIONAL_CONSTANT = 1\n",
        ).failures)
        self.assertIn("test_empty.py", joined)
        self.assertIn("0", joined)

    def test_all_skipped_python_test_file_fails_loudly(self):
        joined = "\n".join(self._run_py(
            "test_all_skipped.py (module text)",
            "packages/spine/tests/test_all_skipped.py",
            """\
                import unittest
                class MutedSkipTest(unittest.TestCase):
                    @unittest.skip("deferred")
                    def test_never_runs(self): self.fail("unreachable")
                @unittest.skip("whole class skipped")
                class MutedClassSkipTest(unittest.TestCase):
                    def test_also_never_runs(self): self.fail("unreachable")
            """,
        ).failures)
        self.assertIn("test_all_skipped.py", joined)
        self.assertIn("runnable", joined)

    def test_all_expected_failure_python_test_file_fails_loudly(self):
        joined = "\n".join(self._run_py(
            "test_all_xfail.py (module text)",
            "packages/spine/tests/test_all_xfail.py",
            """\
                import unittest
                class MutedXfailTest(unittest.TestCase):
                    @unittest.expectedFailure
                    def test_always_expected_to_fail(self): self.fail("deferred")
            """,
        ).failures)
        self.assertIn("test_all_xfail.py", joined)
        self.assertIn("runnable", joined)

    def test_missing_muted_or_orphan_python_symbol_fails_loudly(self):
        joined = "\n".join(self._run_py(
            "test_sym.py FictionalRulingTest::test_missing_case; "
            "test_sym.py FictionalRulingTest::test_skipped_case; "
            "test_sym.py::test_orphan_func",
            "packages/spine/tests/test_sym.py",
            """\
                import unittest
                def test_orphan_func(): pass
                class FictionalRulingTest(unittest.TestCase):
                    def test_real_case(self): self.assertTrue(True)
                    @unittest.skip("muted")
                    def test_skipped_case(self): self.fail("unreachable")
            """,
        ).failures)
        for token in ("test_missing_case", "test_skipped_case", "test_orphan_func"):
            self.assertIn(token, joined)

    def test_cited_file_missing_from_git_fails_loudly(self):
        report = _verify_synthetic(
            {
                "PRODUCT_RULINGS.md": "kept by: test_untracked.py (module text); test_nonexistent.py (module text)\n",
                "packages/spine/tests/__init__.py": "",
            },
            untracked={"packages/spine/tests/test_untracked.py": _VALID_PY},
        )
        joined = "\n".join(report.failures)
        self.assertIn("test_untracked.py", joined)
        self.assertIn("test_nonexistent.py", joined)

    def test_backtick_kept_by_parser_never_drops_mixed_multi_single_or_unknown_tokens(self):
        base = {
            "packages/spine/tests/__init__.py": "",
            "packages/spine/tests/test_ok.py": _VALID_PY,
            "packages/spine/tests/test_ok2.py": _VALID_PY,
        }
        cases = {
            "mixed file::sym and bare missing file": (
                "kept by: `test_ok.py::FictionalRulingTest::test_fictional_campus_rule_holds`, `test_missing.py`\n",
                "test_missing.py",
            ),
            "backticked and unbackticked token on same line": (
                "kept by: `test_ok.py`, test_unbackticked_missing.py\n",
                "test_unbackticked_missing.py",
            ),
            "multi-file with standalone symbol": (
                "kept by: `test_ok.py`, `test_ok2.py`, `FictionalRulingTest.test_missing`\n",
                "FictionalRulingTest.test_missing",
            ),
            "single-identifier backticked symbol": (
                "kept by: `test_ok.py`, `MissingTestClass`\n",
                "MissingTestClass",
            ),
            "unrecognized backtick token": (
                "kept by: `test_ok.py`, `not a valid token!`\n",
                "not a valid token!",
            ),
        }
        for label, (rulings, needle) in cases.items():
            with self.subTest(case=label):
                report = _verify_synthetic({**base, "PRODUCT_RULINGS.md": rulings})
                joined = "\n".join(report.failures)
                self.assertTrue(report.failures, f"{label}: expected failure, got none")
                self.assertIn(needle, joined)

    def test_html_comment_inside_fenced_code_block_does_not_swallow_kept_by(self):
        report = _verify_synthetic({
            "PRODUCT_RULINGS.md": (
                "```html\n"
                "<!-- unclosed comment inside a fenced code example\n"
                "```\n"
                "kept by: test_after_fence_missing.py (module text)\n"
            ),
            "packages/spine/tests/__init__.py": "",
        })
        joined = "\n".join(report.failures)
        self.assertIn("test_after_fence_missing.py", joined)

    def test_python_symbol_excluded_by_load_tests_fails_loudly(self):
        report = self._run_py(
            "test_load_tests.py FictionalRulingTest::test_excluded_by_hook",
            "packages/spine/tests/test_load_tests.py",
            """\
                import unittest
                class FictionalRulingTest(unittest.TestCase):
                    def test_kept_by_hook(self): self.assertTrue(True)
                    def test_excluded_by_hook(self): self.assertTrue(True)
                def load_tests(loader, tests, pattern):
                    return unittest.TestSuite([FictionalRulingTest("test_kept_by_hook")])
            """,
        )
        joined = "\n".join(report.failures)
        self.assertIn("test_excluded_by_hook", joined)
        self.assertIn("load_tests", joined)

    def test_pythonpath_env_cannot_hijack_broken_target_repo(self):
        with tempfile.TemporaryDirectory(prefix="pypath-decoy-") as decoy_dir:
            decoy = pathlib.Path(decoy_dir)
            for rel, content in {
                "packages/__init__.py": "",
                "packages/spine/__init__.py": "",
                "packages/spine/tests/__init__.py": "",
                "packages/spine/tests/test_ghost_hijack.py": _VALID_PY,
            }.items():
                target = decoy / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8")
            prev = os.environ.get("PYTHONPATH")
            os.environ["PYTHONPATH"] = str(decoy)
            try:
                report = self._run_py(
                    "test_ghost_hijack.py (module text)",
                    "packages/spine/tests/test_ghost_hijack.py",
                    "def broken(:\n    pass\n",
                )
            finally:
                if prev is None:
                    os.environ.pop("PYTHONPATH", None)
                else:
                    os.environ["PYTHONPATH"] = prev
        joined = "\n".join(report.failures)
        self.assertIn("test_ghost_hijack.py", joined)
        self.assertIn("SyntaxError", joined)

    def test_unowned_noncallable_or_lifecycle_python_symbols_fail_loudly(self):
        source = """\
            import os
            import unittest
            MY_CONST = 42
            class FictionalRulingTest(unittest.TestCase):
                def setUp(self): pass
                def test_real_case(self): self.assertTrue(True)
            class FictionalAsyncRulingTest(unittest.IsolatedAsyncioTestCase):
                async def asyncSetUp(self): pass
                async def asyncTearDown(self): pass
                async def test_async_case(self): self.assertTrue(True)
        """
        for label, kept_by, needle in (
            ("imported module", "test_owned.py::os", "os"),
            ("module constant", "test_owned.py::MY_CONST", "MY_CONST"),
            ("inherited TestCase method", "test_owned.py FictionalRulingTest::assertEqual", "assertEqual"),
            ("lifecycle setUp hook", "test_owned.py FictionalRulingTest::setUp", "setUp"),
            ("lifecycle asyncSetUp hook", "test_owned.py FictionalAsyncRulingTest::asyncSetUp", "asyncSetUp"),
            ("lifecycle asyncTearDown hook", "test_owned.py FictionalAsyncRulingTest::asyncTearDown", "asyncTearDown"),
        ):
            with self.subTest(case=label):
                report = self._run_py(kept_by, "packages/spine/tests/test_owned.py", source)
                self.assertTrue(report.failures, f"{label}: expected failure, got none")
                self.assertIn(needle, "\n".join(report.failures))

    def test_bracket_paren_inline_comment_unclosed_comment_and_indented_kept_by_fail_loudly(self):
        base = {
            "packages/spine/tests/__init__.py": "",
            "packages/spine/tests/test_ok.py": _VALID_PY,
        }
        cases = {
            "bracketed missing file": (
                "kept by: test_ok.py (module text) [test_COMPLETELY_MISSING.py]\n",
                "test_COMPLETELY_MISSING.py",
            ),
            "paren note hiding missing file": (
                "kept by: test_ok.py (the whole behaviour: test_COMPLETELY_MISSING.py)\n",
                "test_COMPLETELY_MISSING.py",
            ),
            "backtick paren note hiding missing file": (
                "kept by: `test_ok.py` (the whole behaviour: test_COMPLETELY_MISSING.py)\n",
                "test_COMPLETELY_MISSING.py",
            ),
            "inline HTML comment before kept by": (
                "<!-- note --> kept by: test_COMPLETELY_MISSING.py (module text)\n",
                "test_COMPLETELY_MISSING.py",
            ),
            "unclosed HTML comment": (
                "kept by: test_ok.py (module text)\n<!-- open comment\nkept by: test_COMPLETELY_MISSING.py (module text)\n",
                "unclosed HTML comment",
            ),
            "indented kept by": (
                "kept by: test_ok.py (module text)\n  kept by: test_COMPLETELY_MISSING.py (module text)\n",
                "test_COMPLETELY_MISSING.py",
            ),
            "blockquoted kept by": (
                "kept by: test_ok.py (module text)\n> kept by: test_COMPLETELY_MISSING.py (module text)\n",
                "test_COMPLETELY_MISSING.py",
            ),
        }
        for label, (rulings, needle) in cases.items():
            with self.subTest(case=label):
                report = _verify_synthetic({**base, "PRODUCT_RULINGS.md": rulings})
                self.assertTrue(report.failures, f"{label}: expected failure, got none")
                self.assertIn(needle, "\n".join(report.failures))


class WebRunnerSelfTest(unittest.TestCase):
    """Prove the real local Vitest runner fails loudly on nonexistent, absent,
    empty, all-skipped, broken, or title-mismatched web `.test.ts` files."""

    @staticmethod
    def _run_web(kept_by: str, rel_file: str, source: str, **kwargs) -> RunnerReport:
        return _verify_synthetic(
            {"PRODUCT_RULINGS.md": f"kept by: {kept_by}\n", rel_file: source},
            **kwargs,
        )

    def test_valid_web_test_ts_file_and_title_pass(self):
        report = self._run_web(
            "RulingPanel.test.ts renders the fictional campus warning",
            "web/src/RulingPanel.test.ts",
            "it('renders the fictional campus warning', () => { expect(1).toBe(1) })\n",
        )
        self.assertEqual(report.failures, ())
        self.assertEqual(report.web_files, {"web/src/RulingPanel.test.ts": 1})
        self.assertEqual(report.checked_web_titles, 1)

    def test_empty_web_test_ts_file_fails_loudly(self):
        report = self._run_web("EmptyPanel.test.ts (module text)", "web/src/EmptyPanel.test.ts", "export const x = 1\n")
        self.assertIn("EmptyPanel.test.ts", "\n".join(report.failures))

    def test_all_skipped_web_test_ts_file_fails_loudly(self):
        report = self._run_web(
            "SkippedPanel.test.ts (module text)",
            "web/src/SkippedPanel.test.ts",
            "it.skip('muted ruling check', () => {})\nit.todo('unfinished ruling check')\n",
        )
        self.assertIn("SkippedPanel.test.ts", "\n".join(report.failures))

    def test_broken_web_test_ts_file_fails_loudly(self):
        report = self._run_web("BrokenPanel.test.ts (module text)", "web/src/BrokenPanel.test.ts", "export const broken = ;\n")
        self.assertIn("vitest", "\n".join(report.failures).lower())

    def test_nonexistent_web_test_ts_file_fails_loudly(self):
        report = _verify_synthetic({"PRODUCT_RULINGS.md": "kept by: web/src/GhostPanel.test.ts (module text)\n"})
        self.assertIn("GhostPanel.test.ts", "\n".join(report.failures))

    def test_tracked_web_test_ts_missing_on_disk_fails_under_vitest(self):
        report = self._run_web(
            "web/src/DeletedPanel.test.ts (module text)",
            "web/src/DeletedPanel.test.ts",
            "it('gone', () => {})\n",
            delete_after_add=("web/src/DeletedPanel.test.ts",),
        )
        joined = "\n".join(report.failures)
        self.assertIn("DeletedPanel.test.ts", joined)
        self.assertIn("vitest list collected 0", joined)

    def test_missing_cited_web_test_title_fails_loudly(self):
        report = self._run_web(
            "RenamedPanel.test.ts old ruling title that vanished",
            "web/src/RenamedPanel.test.ts",
            "it('completely different test title', () => { expect(true).toBe(true) })\n",
        )
        self.assertIn("old ruling title that vanished", "\n".join(report.failures))

    def test_web_title_requires_word_boundary_prefix_on_leaf_not_substring(self):
        source = (
            "describe('fictional suite', () => {\n"
            "  it('renders the catalog warning', () => { expect(1).toBe(1) })\n"
            "})\n"
        )
        for label, bad_title in (
            ("mid-string leaf substring", "catalog warning"),
            ("describe title without separator", "fictional suite"),
            ("mid-word leaf prefix", "renders the cat"),
        ):
            with self.subTest(case=label):
                report = self._run_web(f"PrefixPanel.test.ts {bad_title}", "web/src/PrefixPanel.test.ts", source)
                self.assertIn(bad_title, "\n".join(report.failures))
        ok_report = self._run_web(
            "PrefixPanel.test.ts fictional suite > renders the catalog",
            "web/src/PrefixPanel.test.ts",
            source,
        )
        self.assertEqual(ok_report.failures, ())

    def test_leading_dash_web_test_file_does_not_inject_vitest_cli_flags(self):
        report = self._run_web(
            "web/-dash-panel.test.ts (module text)",
            "web/-dash-panel.test.ts",
            "it('runs safely despite leading dash', () => { expect(1).toBe(1) })\n",
        )
        self.assertEqual(report.failures, ())
        self.assertEqual(report.web_files, {"web/-dash-panel.test.ts": 1})

    def test_missing_vitest_binary_fails_closed(self):
        with tempfile.TemporaryDirectory(prefix="no-vitest-") as empty_dir:
            report = self._run_web(
                "RulingPanel.test.ts (module text)",
                "web/src/RulingPanel.test.ts",
                "it('runs', () => {})\n",
                vitest_bin=pathlib.Path(empty_dir) / "vitest",
            )
        self.assertIn("vitest binary not found", "\n".join(report.failures))


if __name__ == "__main__":
    unittest.main()
