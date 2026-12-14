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

_KEPT_BY_RE = re.compile(r"^kept by(?:\s*\([^)]*\))?:\s*(.+)$")
_BRACKET_NOTE_RE = re.compile(r"\[[^\]]*\]")
_MORE_NOTE_RE = re.compile(r"\(\+\d+\s+more\)\s*$")
_READING_NOTE_RE = re.compile(r"\(the whole behaviour[^)]*\)\s*$")
_MODULE_TEXT_RE = re.compile(r"^\(module text\)\s*$")
_PY_ENTRY_RE = re.compile(
    r"^([A-Za-z0-9_./-]+\.py)"
    r"(?:(?:::\s*|\s+)([A-Za-z_][A-Za-z0-9_]*(?:(?:::|\.)[A-Za-z_][A-Za-z0-9_]*)?))?"
    r"(?:\s*\(module text\))?$"
)
_WEB_ENTRY_RE = re.compile(r"^([A-Za-z0-9_./-]+\.test\.(?:tsx|ts|jsx|js))(?:\s+(.*))?$")
_FILE_TOKEN_RE = re.compile(r"^[A-Za-z0-9_./-]+\.(?:py|test\.(?:tsx|ts|jsx|js))$")
_SYMBOL_TOKEN_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(?:(?:::|\.)[A-Za-z_][A-Za-z0-9_]*)+$")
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
    failures: tuple[str, ...]


_PY_LOADER_SCRIPT = r"""
import importlib, inspect, json, sys, unittest

real_stdout = sys.stdout
sys.stdout = sys.stderr
payload = json.loads(sys.stdin.read())
sys.path.insert(0, payload["repo_root"])

def path_to_module(rel_path):
    return rel_path[:-3].replace("/", ".")

def tail_msg(text, limit=400):
    return text[-limit:] if len(text) > limit else text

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
    total = runnable = 0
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
            runnable += 1
    return errors, total, runnable

def load_target(dotted_name):
    loader = unittest.TestLoader()
    try:
        suite = loader.loadTestsFromName(dotted_name)
    except BaseException as exc:
        return [f"{type(exc).__name__}: {exc}"], 0, 0
    return inspect_suite(suite, loader.errors)

module_counts, failures = {}, []
for rel in payload["modules"]:
    errors, total, runnable = load_target(path_to_module(rel))
    if errors:
        failures.append(f"{rel}: unittest.TestLoader failed: {tail_msg(errors[0])}")
    elif total == 0:
        failures.append(f"{rel}: unittest.TestLoader collected 0 tests")
    elif runnable == 0:
        failures.append(f"{rel}: all {total} collected test(s) are skipped or expectedFailure (0 runnable tests)")
    else:
        module_counts[rel] = runnable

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
    is_tc_class = isinstance(obj, type) and issubclass(obj, unittest.TestCase)
    if is_tc_class or parts[-1].startswith("test_"):
        errors, total, runnable = load_target(f"{mod_name}.{dotted}")
        if errors:
            failures.append(f"line {lineno}: {cited_file} {symbol}: unittest.TestLoader failed: {tail_msg(errors[0])}")
        elif total == 0:
            failures.append(f"line {lineno}: {cited_file} {symbol}: unittest.TestLoader collected 0 tests")
        elif runnable == 0:
            failures.append(f"line {lineno}: {cited_file} {symbol}: all {total} collected test(s) are skipped or expectedFailure (0 runnable tests)")
    elif isinstance(parent, type) and issubclass(parent, unittest.TestCase):
        parent_name = ".".join(parts[:-1])
        errors, _total, runnable = load_target(f"{mod_name}.{parent_name}")
        if errors or runnable == 0:
            failures.append(f"line {lineno}: {cited_file} {symbol}: enclosing TestCase {parent_name} collected 0 runnable tests")

real_stdout.write(json.dumps({
    "module_counts": module_counts,
    "checked_symbols": checked_symbols,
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


def _extract_kept_by_citations(text: str) -> tuple[list[Citation], list[str]]:
    citations: list[Citation] = []
    errors: list[str] = []
    in_fence = in_html_comment = False

    for lineno, raw_line in enumerate(text.splitlines(), 1):
        stripped = raw_line.strip()
        if in_html_comment:
            in_html_comment = "-->" not in raw_line
            continue
        if stripped.startswith("<!--"):
            in_html_comment = "-->" not in raw_line
            continue
        if stripped.startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        match = _KEPT_BY_RE.match(raw_line)
        if not match:
            continue
        body = _MORE_NOTE_RE.sub("", _BRACKET_NOTE_RE.sub("", match.group(1)).strip()).strip()

        if "`" in body:
            ticks = [t.strip() for t in re.findall(r"`([^`]+)`", body)]
            file_tokens, symbol_tokens, direct = [], [], []
            for tok in ticks:
                py_m = _PY_ENTRY_RE.match(tok)
                if py_m and py_m.group(2) is not None:
                    direct.append(Citation(lineno, py_m.group(1), symbol=py_m.group(2)))
                elif _FILE_TOKEN_RE.match(tok):
                    file_tokens.append(tok)
                elif _SYMBOL_TOKEN_RE.match(tok):
                    symbol_tokens.append(tok)
            if direct:
                citations.extend(direct)
            elif not file_tokens:
                errors.append(f"line {lineno}: kept-by line has no recognizable test file")
            elif len(file_tokens) == 1 and symbol_tokens:
                citations.extend(Citation(lineno, file_tokens[0], symbol=s) for s in symbol_tokens)
            else:
                citations.extend(Citation(lineno, ft) for ft in file_tokens)
            continue

        found_on_line = False
        for raw_part in body.split(";"):
            part = _READING_NOTE_RE.sub("", _MORE_NOTE_RE.sub("", raw_part.strip()).strip()).strip()
            if not has_visible_character(part):
                continue
            py_match = _PY_ENTRY_RE.match(part)
            if py_match:
                citations.append(Citation(lineno, py_match.group(1), symbol=py_match.group(2)))
                found_on_line = True
                continue
            web_match = _WEB_ENTRY_RE.match(part)
            if web_match:
                rest = (web_match.group(2) or "").strip()
                title = None if (not has_visible_character(rest) or _MODULE_TEXT_RE.match(rest)) else rest
                citations.append(Citation(lineno, web_match.group(1), web_title=title))
                found_on_line = True
                continue
            errors.append(f"line {lineno}: unrecognized kept-by entry: {part!r}")
        if not found_on_line:
            errors.append(f"line {lineno}: kept-by line yielded no test citations")
    return citations, errors


def _run_python_collection(
    repo_root: pathlib.Path, modules: list[str], symbols: list[dict[str, object]],
) -> tuple[dict[str, int], int, list[str]]:
    if not modules and not symbols:
        return {}, 0, []
    payload = json.dumps({"repo_root": str(repo_root.resolve()), "modules": modules, "symbols": symbols})
    proc = subprocess.run(
        [sys.executable, "-B", "-c", _PY_LOADER_SCRIPT],
        input=payload, cwd=repo_root, capture_output=True, text=True, timeout=RUNNER_TIMEOUT,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()[-400:]
        return {}, 0, [f"python unittest collector exited {proc.returncode}: {detail}"]
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        return {}, 0, [f"python unittest collector returned invalid JSON: {exc}"]
    return (
        {str(k): int(v) for k, v in data["module_counts"].items()},
        int(data["checked_symbols"]),
        [str(item) for item in data["failures"]],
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

    filters = [rel[len("web/"):] for rel in web_files]
    if use_own_config:
        cmd, cwd = [str(vitest_bin), "list", *filters, "--json"], repo_root / "web"
    else:
        cmd = [
            str(vitest_bin), "list", *filters,
            "--root", str((repo_root / "web").resolve()),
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
        if not any(title_prefix in name for name in names):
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
) -> RunnerReport:
    """Verify every `kept by:` test file and symbol in `PRODUCT_RULINGS.md`
    against real `unittest.TestLoader` and local `./node_modules/.bin/vitest`."""
    repo_root = pathlib.Path(repo_root).resolve()
    rulings_path = repo_root / rulings_relpath
    if not rulings_path.is_file():
        return RunnerReport({}, {}, 0, 0, (), (f"{rulings_relpath}: file not found",))

    citations, failures = _extract_kept_by_citations(rulings_path.read_text(encoding="utf-8"))
    if not citations and not failures:
        failures.append(f"{rulings_relpath}: no kept-by citations found")

    try:
        tracked, by_basename = _git_tracked_files(repo_root)
    except (OSError, subprocess.SubprocessError) as exc:
        return RunnerReport({}, {}, 0, 0, (), (f"git ls-files failed: {exc}",))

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

    py_counts, checked_py_symbols, py_failures = _run_python_collection(repo_root, sorted(py_files), py_symbols)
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
        cls.report = verify_product_rulings_runners(REPO, shard_relocations=_KNOWN_SHARD_RELOCATIONS)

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
        stale = sorted(set(_KNOWN_SHARD_RELOCATIONS) - set(self.report.used_relocations))
        self.assertEqual(
            stale, [],
            "remove stale _KNOWN_SHARD_RELOCATIONS entries once PRODUCT_RULINGS.md updates: " + str(stale),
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
