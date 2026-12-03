#!/usr/bin/env python3
"""Read and enforce expected-failure marks for Python and Web tests.

Python marks live on unittest methods in `packages/spine/tests/test*.py`:

    @unittest.expectedFailure
    def test_receipt(self):
        \"\"\"EXPECTED_FAILURE: The fictional writer produces a receipt.
        EXPECTED_FAILURE_PATH: packages/spine/writer.py
        \"\"\"

Web marks live on vitest `it.fails` / `test.fails` calls in `web/src/**/*.test.tsx`,
read through `road/web_marks.py` (TypeScript's own parser/binder):

    // EXPECTED_FAILURE: The fictional writer produces a receipt.
    // EXPECTED_FAILURE_PATH: web/src/console/session.ts
    it.fails('the fictional writer produces a receipt', async () => { ... })

When invoked as a script, fails closed (exit 2) on missing or invalid arguments,
validates marks and enforces the non-increasing ceiling against `--base` (zero net
new Python or Web marks without a founder-reviewed entry in
`road/expected_failure_waivers.toml`).
"""
import ast
import os
import re
import sys
from typing import NamedTuple
from unittest import TestLoader

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

TESTS = "packages/spine/tests"
WEB_TESTS = "web/src"
WEB_SUFFIX = ".test.tsx"
WAIVERS_PATH = "road/expected_failure_waivers.toml"
CONDITION = "EXPECTED_FAILURE:"
PATH = "EXPECTED_FAILURE_PATH:"
TEST_PREFIX = TestLoader.testMethodPrefix
_WEB_SCRIPT_SUFFIXES = (".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs")
_WEB_MARKS_CACHE = {}


class Mark(NamedTuple):
    condition: str
    paths: tuple


def is_test_source(path):
    parent, _, name = path.rpartition("/")
    return parent == TESTS and name.startswith("test") and name.endswith(".py")


def is_web_test_source(path):
    return re.fullmatch(re.escape(WEB_TESTS) + r"/(?:[^/]+/)*[^/]+" + re.escape(WEB_SUFFIX), path) is not None


def read_marks(source, path):
    """Return defining method ID -> mark. Raise ValueError for malformed marks."""
    if "EXPECTED_FAILURE" not in source:
        return {}
    marks = {}
    module = path[:-3].replace("/", ".")
    for cls in ast.parse(source, filename=path).body:
        if not isinstance(cls, ast.ClassDef):
            continue
        for method in cls.body:
            if not isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)) or not method.name.startswith(TEST_PREFIX):
                continue
            lines = (ast.get_docstring(method) or "").splitlines()
            conditions = [line[len(CONDITION):].strip() for line in lines if line.startswith(CONDITION)]
            paths = tuple(line[len(PATH):].strip() for line in lines if line.startswith(PATH))
            if not conditions and not paths:
                continue
            test_id = f"{module}.{cls.name}.{method.name}"
            if len(conditions) != 1 or not conditions[0]:
                raise ValueError(f"{test_id}: give the mark one nonempty {CONDITION} condition")
            if not paths or len(set(paths)) != len(paths) or not all(_valid_path(p) for p in paths):
                raise ValueError(f"{test_id}: give the mark one or more distinct {PATH} paths relative to the repository")
            marks[test_id] = Mark(conditions[0], paths)
    return marks


def _valid_path(path):
    return (path and all(part not in ("", ".", "..") for part in path.split("/"))
            and all(ch.isprintable() and ch not in "\\*?[]" for ch in path))


def _load_web_marks():
    """Load the canonical web-marks reader beside this module, never from candidate trees."""
    if __package__:
        from . import web_marks

        return web_marks
    wm_path = os.path.join(HERE, "web_marks.py")
    key = os.path.realpath(wm_path)
    if key in _WEB_MARKS_CACHE:
        return _WEB_MARKS_CACHE[key]
    if not os.path.isfile(wm_path):
        raise RuntimeError("road/web_marks.py not found: cannot read web expected-failure marks")
    sys.modules.setdefault("expected_failures", sys.modules[__name__])
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import web_marks

    _WEB_MARKS_CACHE[key] = web_marks
    return web_marks


def _resolve_node_modules(tree=None, node_modules=None):
    if node_modules is not None:
        return os.path.abspath(node_modules)
    if tree:
        tree_abs = os.path.abspath(tree)
        tree_nm = os.path.join(tree_abs, "web", "node_modules")
        if os.path.isfile(os.path.join(tree_nm, "typescript", "package.json")):
            return tree_nm
        repo_nm = os.path.join(REPO, "web", "node_modules")
        if tree_abs != REPO and os.path.isfile(os.path.join(repo_nm, "typescript", "package.json")):
            return repo_nm
        return tree_nm
    return os.path.join(REPO, "web", "node_modules")


def _read_web_mark_records(source, path, *, tree=None, node_modules=None):
    wm = _load_web_marks()
    return wm.read_mark_records(source, path, node_modules=_resolve_node_modules(tree, node_modules))


def read_web_marks(source, path, *, tree=None, node_modules=None):
    """Return web test ID -> Mark using web_marks' TypeScript parser/binder."""
    return {
        test_id: web.mark
        for test_id, web in _read_web_mark_records(source, path, tree=tree, node_modules=node_modules).items()
    }


def _discover_python_tests(tree):
    folder = os.path.join(tree, TESTS)
    names = sorted(os.listdir(folder))
    hidden = [n for n in names if os.path.isfile(os.path.join(folder, n, "__init__.py"))]
    init = os.path.join(folder, "__init__.py")
    if os.path.exists(init):
        if os.path.islink(init):
            raise ValueError(f"{TESTS}/__init__.py: symbolic link among Python test sources")
        with open(init, encoding="utf-8") as fh:
            for node in ast.walk(ast.parse(fh.read(), filename=init)):
                name = getattr(node, "name", None) or getattr(node, "id", None) or ""
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Name)) and (
                        name == "load_tests" or name.startswith("test_")):
                    hidden.append(f"__init__.py: {name}")
    if hidden:
        raise ValueError(f"tests the flat glob cannot see: {hidden}")
    return [n[:-3] for n in names if n.startswith("test") and n.endswith(".py")]


def collect_python_marks(tree, is_private=lambda path: False):
    """Read all public Python test marks in `tree`. -> ({test_id: Mark}, {test_id: path})."""
    marks, files = {}, {}
    for module in _discover_python_tests(tree):
        path = f"{TESTS}/{module}.py"
        if is_private(path):
            continue
        source = os.path.join(tree, path)
        if os.path.islink(source):
            raise ValueError(f"{path}: symbolic link among Python test sources")
        with open(source, encoding="utf-8") as fh:
            parsed = read_marks(fh.read(), path)
        marks.update(parsed)
        for test_id in parsed:
            files[test_id] = path
    return marks, files


def _collect_web_mark_records(tree, is_private=lambda path: False, *, node_modules=None, allow_missing_web=True):
    if allow_missing_web and not os.path.isdir(os.path.join(tree, "web")):
        return {}, {}, {}
    wm = _load_web_marks()
    found = wm.census(tree, node_modules=_resolve_node_modules(tree, node_modules), is_private=is_private)
    if found.refusals:
        raise ValueError("; ".join(str(r) for r in found.refusals))
    marks = {test_id: web.mark for test_id, web in found.marks.items()}
    files = {test_id: web.file for test_id, web in found.marks.items()}
    cases = {test_id: web.cases for test_id, web in found.marks.items()}
    return marks, files, cases


def collect_web_marks(tree, is_private=lambda path: False, *, node_modules=None, allow_missing_web=True):
    """Read and validate all web marks in `tree`. -> ({test_id: Mark}, {test_id: file_path})."""
    marks, files, _cases = _collect_web_mark_records(
        tree, is_private, node_modules=node_modules, allow_missing_web=allow_missing_web
    )
    return marks, files


def parse_waivers(data):
    """Parse and strictly validate `road/expected_failure_waivers.toml` bytes. -> {'python': set, 'web': set}."""
    import tomllib

    raw = tomllib.loads(data.decode("utf-8"))
    if set(raw) != {"waivers"} or not isinstance(raw["waivers"], list):
        raise ValueError(f"{WAIVERS_PATH}: must define only `waivers = [...]`")
    out = {"python": set(), "web": set()}
    for idx, entry in enumerate(raw["waivers"], 1):
        if not isinstance(entry, dict) or set(entry) != {"id", "kind", "reason"}:
            raise ValueError(f"{WAIVERS_PATH}: entry {idx} must have exact keys id, kind, reason")
        kind, mark_id, reason = entry["kind"], entry["id"], entry["reason"]
        if kind not in out:
            raise ValueError(f"{WAIVERS_PATH}: entry {idx} kind must be 'python' or 'web'")
        if not isinstance(mark_id, str) or not mark_id.strip():
            raise ValueError(f"{WAIVERS_PATH}: entry {idx} id must be a nonempty string")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError(f"{WAIVERS_PATH}: entry {idx} reason must be a nonempty string")
        if mark_id in out[kind]:
            raise ValueError(f"{WAIVERS_PATH}: duplicate {kind} waiver for {mark_id}")
        out[kind].add(mark_id)
    return out


def _read_tree_waivers(tree):
    full = os.path.join(tree, WAIVERS_PATH)
    if os.path.islink(full):
        raise ValueError(f"{WAIVERS_PATH}: symbolic link is not allowed")
    if not os.path.exists(full):
        return {"python": set(), "web": set()}
    with open(full, "rb") as fh:
        return parse_waivers(fh.read())


def evaluate_change(tree, start, changes, read_base, *, is_private=lambda path: False, node_modules=None):
    """Compare tree vs base expected-failure marks (Python + Web). -> (verdict, text)."""
    changed = {path for _status, path in changes}
    has_web = os.path.isdir(os.path.join(tree, "web")) or any(
        not is_private(p) and (p == "web" or p.startswith("web/")) for _s, p in changes
    )
    now_py, now_py_files = collect_python_marks(tree, is_private)
    now_web, now_web_files, now_web_cases = _collect_web_mark_records(
        tree, is_private, node_modules=node_modules, allow_missing_web=not has_web
    )

    before_py = {k: v for k, v in now_py.items() if now_py_files[k] not in changed}
    before_py_files = {k: now_py_files[k] for k in before_py}
    before_web = {k: v for k, v in now_web.items() if now_web_files[k] not in changed}
    before_web_files = {k: now_web_files[k] for k in before_web}
    before_web_cases = {k: now_web_cases[k] for k in before_web}

    unavailable = set()
    statuses_by_path = {}
    for status, path in changes:
        statuses_by_path.setdefault(path, []).append(status)

    for path in sorted(statuses_by_path):
        if is_private(path):
            continue
        if all(s[:1] == "A" for s in statuses_by_path[path]):
            continue
        is_py = is_test_source(path)
        is_web = has_web and is_web_test_source(path)
        if not (is_py or is_web):
            continue
        old = read_base(path)
        if old is None:
            unavailable.add(path)
            continue
        text = old.decode("utf-8")
        if is_py:
            parsed = read_marks(text, path)
            before_py.update(parsed)
            for k in parsed:
                before_py_files[k] = path
        else:
            parsed = _read_web_mark_records(text, path, tree=tree, node_modules=node_modules)
            for k, web in parsed.items():
                before_web[k] = web.mark
                before_web_files[k] = path
                before_web_cases[k] = web.cases

    tree_waivers = _read_tree_waivers(tree)
    if WAIVERS_PATH in statuses_by_path and any(s[:1] != "A" for s in statuses_by_path[WAIVERS_PATH]):
        old_waivers = read_base(WAIVERS_PATH)
        if old_waivers is None:
            raise RuntimeError(f"base snapshot lacks {WAIVERS_PATH} at {start}")
        base_waivers = parse_waivers(old_waivers)
    else:
        base_waivers = {"python": set(), "web": set()}
    if WAIVERS_PATH in statuses_by_path:
        newly_waived_py = tree_waivers["python"] - base_waivers["python"]
        newly_waived_web = tree_waivers["web"] - base_waivers["web"]
    else:
        newly_waived_py, newly_waived_web = set(), set()

    before_all = before_py | before_web
    now_all = now_py | now_web
    now_files = now_py_files | now_web_files
    all_marks = before_all | now_all

    affected = {name for name, mark in all_marks.items() if changed.intersection(mark.paths)}
    affected.update(
        name for name, mark in before_all.items()
        if mark != now_all.get(name) or before_web_cases.get(name) != now_web_cases.get(name)
    )
    comparable = changed - unavailable
    affected.update(
        name for name, mark in now_all.items()
        if now_files[name] in comparable and (
            mark != before_all.get(name) or before_web_cases.get(name) != now_web_cases.get(name)
        )
    )

    added_py = sorted(now_py.keys() - before_py.keys())
    added_web = sorted(now_web.keys() - before_web.keys())
    expanded_web = sorted(m for m in (now_web.keys() & before_web.keys()) if now_web_cases[m] > before_web_cases[m])
    waived_py = [m for m in added_py if m in newly_waived_py]
    waived_web_ids = [m for m in sorted(set(added_web) | set(expanded_web)) if m in newly_waived_web]
    waived_web_cases = sum(now_web_cases[m] - before_web_cases.get(m, 0) for m in waived_web_ids)
    unwaived_py = [m for m in added_py if m not in newly_waived_py]
    unwaived_web = [m for m in added_web if m not in newly_waived_web] + [
        f"{m} (cases {before_web_cases[m]}->{now_web_cases[m]})"
        for m in expanded_web
        if m not in newly_waived_web
    ]

    now_web_total = sum(now_web_cases.values())
    before_web_total = sum(before_web_cases.values())
    py_excess = len(now_py) - len(waived_py) - len(before_py)
    web_excess = now_web_total - waived_web_cases - before_web_total

    words = [f"{name}: {all_marks[name].condition}" for name in sorted(affected)]
    if not words:
        words.append("none confirmed touched" if unavailable else "none touched")

    if unavailable:
        words.append(f"counts: python {len(now_py)} (base unavailable), web {now_web_total}")
    else:
        waived_note = ""
        if waived_py or waived_web_cases:
            waived_note = f" (waived: python {len(waived_py)}, web {waived_web_cases})"
        words.append(f"counts: python {len(now_py)}/{len(before_py)}, web {now_web_total}/{before_web_total}{waived_note}")

    failures = []
    if unavailable:
        failures.extend(f"base test source unavailable: {path}" for path in sorted(unavailable))
    if py_excess > 0:
        failures.append(
            f"python expected-failure marks increased ({len(now_py)} > base {len(before_py)}; "
            f"added: {', '.join(unwaived_py)})"
        )
    if web_excess > 0:
        failures.append(
            f"web expected-failure marks increased ({now_web_total} > base {before_web_total}; "
            f"added: {', '.join(unwaived_web)})"
        )

    if failures:
        words.extend(failures)
        return "FAIL", "\n".join(words)
    return "ok", "\n".join(words)


def _git_change(tree, base, history=None):
    import subprocess

    repo = history if history is not None else tree

    def git(*args):
        return subprocess.run(["git", "-C", repo, *args], capture_output=True)

    rev = git("rev-parse", "--verify", "--quiet", "--end-of-options", f"{base}^{{commit}}")
    if rev.returncode != 0:
        raise ValueError(f"base commit not found: {base}")
    against = rev.stdout.decode().strip()
    mb = git("merge-base", against, "HEAD")
    start = mb.stdout.decode().strip()
    if mb.returncode != 0 or not start:
        raise ValueError(f"no merge base between {base} and HEAD")
    tracked = git("diff", "--name-status", "--no-renames", "-z", start, *(["HEAD"] if history is not None else []))
    if tracked.returncode != 0:
        raise ValueError("git diff failed")
    tok = tracked.stdout.split(b"\0")
    changes = [(tok[i].decode("ascii", "replace"), os.fsdecode(tok[i + 1])) for i in range(0, len(tok) - 1, 2)]
    if history is None:
        untracked = subprocess.run(
            ["git", "-C", tree, "ls-files", "--others", "--exclude-standard", "-z"],
            capture_output=True,
        )
        if untracked.returncode != 0:
            raise ValueError("git ls-files failed")
        changes += [("A", os.fsdecode(p)) for p in untracked.stdout.split(b"\0") if p]
    return start, changes


def _git_show(repo, rev, path):
    import subprocess

    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1")
    done = subprocess.run(["git", "-C", repo, "show", f"{rev}:{path}"], capture_output=True, env=env)
    return done.stdout if done.returncode == 0 else None


def _safe_line(text):
    return "".join(c if c.isprintable() else f"\\x{ord(c):02x}" for c in str(text))


def main(argv=None):
    import argparse

    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tree", help="tree or repository root to inspect")
    ap.add_argument("--base", help="base commit to compare mark ceiling against (requires --tree)")
    ap.add_argument("--history", help="optional git history repo (with --tree and --base)")
    ap.add_argument("--base-tests", help="optional base test snapshot repo (with --tree and --base)")
    ap.add_argument("files", nargs="*", help="test file(s) to validate")
    a = ap.parse_args(argv)

    for flag, val in (("--tree", a.tree), ("--base", a.base), ("--history", a.history), ("--base-tests", a.base_tests)):
        if val is not None and not val.strip():
            ap.error(f"{flag} must not be empty")

    if a.tree is None and a.base is None and a.history is None and a.base_tests is None and not a.files:
        ap.error("give --tree (optionally with --base) or one or more test files")
    if (a.base is not None or a.history is not None or a.base_tests is not None) and a.tree is None:
        ap.error("--base, --history, and --base-tests require --tree")
    if (a.history is not None or a.base_tests is not None) and a.base is None:
        ap.error("--history and --base-tests require --base")
    if a.tree is not None and a.files:
        ap.error("do not pass positional files together with --tree")

    if a.tree is not None:
        for flag, d in (("--tree", a.tree), ("--history", a.history), ("--base-tests", a.base_tests)):
            if d is not None and not os.path.isdir(d):
                print(f"expected_failures.py: {flag} directory does not exist: {_safe_line(d)}", file=sys.stderr)
                return 2
        tree = os.path.abspath(a.tree)
        def _load_is_private():
            if os.path.isfile(os.path.join(HERE, "tier.py")) and os.path.isfile(os.path.join(HERE, "path_map.toml")):
                if HERE not in sys.path:
                    sys.path.insert(0, HERE)
                import tier
                _pm = tier.load_map()
                return lambda path: tier.classify(path, _pm)[0] == "WALL-FOUNDER"
            return lambda path: False

        if a.base is None:
            try:
                is_private = _load_is_private()
                py_marks, _ = collect_python_marks(tree, is_private)
                _web_marks, _web_files, web_cases = _collect_web_mark_records(
                    tree, is_private, allow_missing_web=True
                )
                _read_tree_waivers(tree)
            except (OSError, RuntimeError, SyntaxError, UnicodeDecodeError, ValueError) as exc:
                print(f"expected_failures.py: {_safe_line(exc)}", file=sys.stderr)
                return 1
            print(f"expected_failures: python {len(py_marks)}, web {sum(web_cases.values())}")
            return 0
        try:
            start, changes = _git_change(tree, a.base, a.history)
        except ValueError as exc:
            print(f"expected_failures.py: {_safe_line(exc)}", file=sys.stderr)
            return 2

        def read_base(path):
            if a.base_tests is not None:
                old = _git_show(a.base_tests, start, path)
                if old is None and a.history is not None and path == WAIVERS_PATH:
                    old = _git_show(a.history, start, path)
                if old is None:
                    raise RuntimeError(f"base test snapshot lacks the source at {start}: {path}")
                return old
            return _git_show(a.history if a.history is not None else tree, start, path)

        try:
            verdict, words = evaluate_change(tree, start, changes, read_base, is_private=_load_is_private())
        except (OSError, RuntimeError, SyntaxError, UnicodeDecodeError, ValueError) as exc:
            print(f"expected_failures.py: {_safe_line(exc)}", file=sys.stderr)
            return 1
        for line in words.splitlines():
            print(_safe_line(line))
        return 0 if verdict == "ok" else 1

    total = 0
    for path in a.files:
        if not path or not path.strip() or not os.path.isfile(path) or os.path.islink(path):
            print(f"expected_failures.py: not a regular file: {_safe_line(path)}", file=sys.stderr)
            return 2
        if not (path.endswith(".py") or path.endswith(_WEB_SCRIPT_SUFFIXES)):
            print(f"expected_failures.py: unsupported test file suffix: {_safe_line(path)}", file=sys.stderr)
            return 2
    def _label(path):
        abs_p = os.path.abspath(path)
        for marker in (
            f"{os.sep}packages{os.sep}spine{os.sep}tests{os.sep}",
            f"{os.sep}web{os.sep}src{os.sep}",
            f"{os.sep}packages{os.sep}",
            f"{os.sep}web{os.sep}",
        ):
            if marker in abs_p:
                return abs_p[abs_p.rindex(marker) + 1:].replace(os.sep, "/")
        rel = os.path.relpath(abs_p, os.getcwd())
        if not rel.startswith(".."):
            return rel.replace(os.sep, "/")
        return abs_p.lstrip(os.sep).replace(os.sep, "/")

    try:
        for path in a.files:
            with open(path, encoding="utf-8") as fh:
                source = fh.read()
            label = _label(path)
            if path.endswith(".py"):
                total += len(read_marks(source, label))
            elif path.endswith(WEB_SUFFIX):
                total += sum(w.cases for w in _read_web_mark_records(source, label).values())
            else:
                if "EXPECTED_FAILURE" in source:
                    raise ValueError(f"{label}: EXPECTED_FAILURE in a script vitest does not collect (*{WEB_SUFFIX})")
                total += sum(w.cases for w in _read_web_mark_records(source, label).values())
    except (OSError, RuntimeError, SyntaxError, UnicodeDecodeError, ValueError) as exc:
        print(f"expected_failures.py: {_safe_line(exc)}", file=sys.stderr)
        return 1
    print(f"expected_failures: {total} mark(s) in {len(a.files)} file(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
