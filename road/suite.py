#!/usr/bin/env python3
"""road/suite.py: the Python suite as the road runs it: found by program, dealt by measured seconds, run in groups.

    suite.py list           --tree T [--no-database] [--job K/N]   the module names, one per line
    suite.py run            --tree T --job K/N [--workers W] [--receipt-dir DIR]   time every module, optionally record outer test failures
    suite.py needs-web-deps --tree T --job K/N [--workers W]       whether job K of N needs web/node_modules (true/false)
    suite.py fixed          --tree T                               the oracle's own rows that need a database, once
    suite.py image          --tree T                               the test database's image, as the test helper names it
    suite.py weights        [--tree T] FILE...                     rewrite road/suite_weights.tsv from runs' output

The modules are `packages/spine/tests/test*.py` of the tree under check (the flat glob the oracle's own runner
uses). A module has NO DATABASE when neither it nor any module of that folder it imports, at any remove, imports
`db_util`, the one helper that starts the test database. Nothing is listed by hand.

The deal: longest module first, each to the lightest group so far, by `road/suite_weights.tsv` (module, seconds
on GitHub's 2-CPU runner). A module the file does not know is dealt after the others, to the lightest group.
`run` deals N x W groups and job K takes the K-th W of them, one process each, each with its own database
(SPINE_TEST_WORKER 1..W): the heaviest groups share a job, since a job lasts as long as its heaviest group.
W is given, never read from the machine, so every job of a run cuts the same deal.
In a multi-process matrix, the two-contact ladder may move from its measured module to a lighter job.
Any change to that module restores normal whole-module discovery until the split is qualified again.
Its two successive minute-long waits stay together; its sibling cadence runs with the other cases.
`run` prints one ROAD-SECONDS line per selection with elapsed seconds and tests. `weights` combines the two
parts of a split module when both are supplied and rewrites the per-module file from the saved output.
A receipt uses a new directory with one metadata file per worker. The human log shows typed
outer test results and failure locations, and names interrupted tests on POSIX.
Raw test output stays out of the receipt and log.

`image`: a job that runs database tests pulls that image once before any test. One module
(`test_migration_release`) only inspects the image and fails when no earlier module of its job has pulled it.

The programs are main's; the tree under check is data to `list` and code only to the test processes `run` and
`fixed` start. Standard library only. The required suite and fixed jobs use the shipping runtimes."""
import argparse, ast, concurrent.futures, hashlib, json, os, re, runpy, shlex, statistics, subprocess, sys, time
from contextlib import ExitStack, nullcontext
from pathlib import Path
from tempfile import TemporaryFile

HERE = os.path.dirname(os.path.abspath(__file__))
if __package__:
    from . import unittest_receipt
else:
    if HERE not in sys.path:
        sys.path.append(HERE)
    import unittest_receipt
TESTS, PKG = "packages/spine/tests", "packages.spine.tests"
HELPER = "db_util"
WEIGHTS = os.path.join(HERE, "suite_weights.tsv")
MARK = "ROAD-SECONDS"
SUITE_ROW = "spine-statespec"  # the oracle's row the suite's jobs replace
FAST_ROWS = ("canon-pins",)    # the oracle's rows road/check-fast runs
_NAMED = re.compile(r"\(" + re.escape(PKG) + r"\.(test\w*)[.)]")
_STARTS = re.compile(r"\w+ \(")  # the line unittest -v begins for each test
_RAN = re.compile(r"^Ran (\d+) tests? in ")
_SUBPROC_CALLS = frozenset({
    "Popen", "run", "check_output", "check_call", "call", "system", "popen",
    "create_subprocess_exec", "create_subprocess_shell",
    "spawnv", "spawnvp", "spawnve", "spawnvpe",
    "execv", "execvp", "execve", "execvpe",
})
_PATH_CALLS = frozenset({
    "join", "joinpath", "Path", "PurePath", "PurePosixPath", "PosixPath", "PureWindowsPath", "WindowsPath",
})
_DYNAMIC_IMPORT_CALLS = frozenset({
    "import_module", "run_path", "run_module", "spec_from_file_location",
})
_WEB_BINS_RE = re.compile(
    r"(?:^|[;&|]\s*|[/\\])(?:node|npm|npx|tsc|tsx|vitest|eslint|playwright|axe)(?:\.exe)?(?:\s|$)"
)
_SUBPROC_WEB_BINS_RE = re.compile(
    r"(?:^|[\s;&|'\"(/\\])(?:node|npm|npx|tsc|tsx|vitest|eslint|playwright|axe)(?:\.exe)?(?=$|[\s;&|'\"/)])"
)
_WEB_SCRIPT_EXTS = (".mjs", ".cjs", ".js", ".ts", ".tsx")
_WEB_PATH_LITERALS = (
    "web/node_modules", "node_modules/", "/node_modules", "node_modules\\",
    "web/package.json", "web/package-lock.json", "web/tsconfig.json", "web/vitest.config",
    "require('typescript')", 'require("typescript")',
    "require('./node_modules", 'require("./node_modules',
)
_WEB_JOIN_TARGETS = frozenset({
    "package.json", "package-lock.json", "tsconfig.json",
    "vitest.config.ts", "vitest.config.mts", "vitest.config.js", "vitest.config.mjs",
    "node_modules",
})
_SAFE_INLINE_BINS = frozenset({
    "git", "docker", "openssl", "pg_isready", "psql", "pg_dump", "pg_restore", "createdb", "dropdb",
})
_SELF_REAL = os.path.realpath(__file__)

# C-W2 waits on two successive one-minute entries. The unchanged case took 120.880 seconds
# on 2026-11-22; use the two required minutes to estimate its part of the recorded module weight.
HANDOFF = "test_governed_handoff"
# Source whose discovery and independent class fixtures were qualified for this split (at 2ccc86c7).
HANDOFF_SHA256 = "cc8c32e76012cc9d6786412c590484fdc9bbe85e969ba25ff2646d416831748b"
LADDER_CLASS = "GovernedHandoffCutCDiscoveryAndLadder"
LADDER_METHOD = "test_C_W2_two_contact_ladder_advances_from_entry_then_exhausts"
LADDER = f"{HANDOFF}.{LADDER_CLASS}.{LADDER_METHOD}"
REMAINDER = HANDOFF + ":remaining"
LADDER_SECONDS = 120


def discover(tree):
    """Every test module of the tree, by name. A sub-package, or a test or a `load_tests` in the tests package's
    own __init__.py, would be tests this flat glob cannot see: refused, as the oracle's own runner refuses them."""
    folder = os.path.join(tree, TESTS)
    names = sorted(os.listdir(folder))
    hidden = [n for n in names if os.path.isfile(os.path.join(folder, n, "__init__.py"))]
    init = os.path.join(folder, "__init__.py")
    if os.path.exists(init):
        with open(init, encoding="utf-8") as fh:
            for node in ast.walk(ast.parse(fh.read(), filename=init)):
                name = getattr(node, "name", None) or getattr(node, "id", None) or ""
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Name)) and (
                        name == "load_tests" or name.startswith("test_")):
                    hidden.append(f"__init__.py: {name}")
    if hidden:
        raise SystemExit(f"suite: tests the flat glob cannot see: {hidden}")
    return [n[:-3] for n in names if n.startswith("test") and n.endswith(".py")]


def _imports(path, stems):
    """The modules of the tests folder a file imports, by the last part of every imported name."""
    with open(path, encoding="utf-8") as fh:
        tree = ast.parse(fh.read(), filename=path)
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            found |= {(node.module or "").split(".")[-1]} | {a.name for a in node.names}
        elif isinstance(node, ast.Import):
            found |= {a.name.split(".")[-1] for a in node.names}
    return found & stems


def no_database(tree, modules=None):
    """The test modules that reach no database: `db_util` is not among what they import, at any remove."""
    folder = os.path.join(tree, TESTS)
    stems = {n[:-3] for n in os.listdir(folder) if n.endswith(".py")}
    direct = {}

    def reaches(stem, seen):
        if stem == HELPER:
            return True
        seen.add(stem)
        if stem not in direct:
            direct[stem] = _imports(os.path.join(folder, stem + ".py"), stems)
        return any(reaches(d, seen) for d in direct[stem] - seen)
    return [m for m in (discover(tree) if modules is None else modules) if not reaches(m, set())]


def _docstring_nodes(parsed):
    """The ast.Constant nodes that serve solely as leading docstrings on a module, class or function."""
    docs = set()
    for node in ast.walk(parsed):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if (node.body and isinstance(node.body[0], ast.Expr)
                    and isinstance(node.body[0].value, ast.Constant)
                    and isinstance(node.body[0].value.value, str)):
                docs.add(node.body[0].value)
    return docs


def _callee_name(func):
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return ""


def _ordered_path_parts(expr):
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Div):
        parts = []
        for p in _collect_div_parts(expr):
            parts.extend(_ordered_path_parts(p))
        return parts
    if isinstance(expr, ast.Call) and _callee_name(expr.func) in _PATH_CALLS:
        parts = []
        if _callee_name(expr.func) == "joinpath" and isinstance(expr.func, ast.Attribute):
            parts.extend(_ordered_path_parts(expr.func.value))
        for a in expr.args:
            parts.extend(_ordered_path_parts(a))
        return parts
    if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
        return [expr.value]
    return []


def _collect_str_vars(parsed):
    """Collect simple string, list/tuple-of-strings, and path-expression bindings for variable resolution."""
    vars_map = {}
    for node in ast.walk(parsed):
        targets, val = [], None
        if isinstance(node, ast.Assign):
            targets = [t for t in node.targets if isinstance(t, ast.Name)]
            val = node.value
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            targets = [node.target]
            val = node.value
        if not targets or val is None:
            continue
        found = None
        if isinstance(val, ast.Constant) and isinstance(val.value, str):
            found = (val.value,)
        elif isinstance(val, (ast.List, ast.Tuple)):
            found = [e.value for e in val.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]
        elif ((isinstance(val, ast.BinOp) and isinstance(val.op, ast.Div))
              or (isinstance(val, ast.Call) and _callee_name(val.func) in _PATH_CALLS)):
            parts = _ordered_path_parts(val)
            found = list(parts)
            if len(parts) >= 2:
                found.append(os.path.join(*parts))
        if found:
            for t in targets:
                vars_map.setdefault(t.id, set()).update(found)
    return vars_map


def _has_web_segment(text):
    return "web" in re.split(r"[/\\]", text)


def _node_strings(node, str_vars):
    out = []
    for sub in ast.walk(node):
        if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
            out.append(sub.value)
        elif isinstance(sub, ast.Name) and sub.id in str_vars:
            out.extend(str_vars[sub.id])
    return out


def _is_safe_inline_subproc(call_node):
    """True only when a subprocess call passes an explicit inline list/tuple starting with a known
    non-web binary (git/docker/openssl/sys.executable) and no args=/executable= keyword."""
    if not call_node.args or any(kw.arg in ("args", "executable") for kw in call_node.keywords):
        return False
    first = call_node.args[0]
    if not isinstance(first, (ast.List, ast.Tuple)) or not first.elts:
        return False
    head = first.elts[0]
    if isinstance(head, ast.Constant) and isinstance(head.value, str) and head.value in _SAFE_INLINE_BINS:
        return True
    if (isinstance(head, ast.Attribute) and isinstance(head.value, ast.Name)
            and head.value.id == "sys" and head.attr == "executable"):
        return True
    return False


def _collect_div_parts(node):
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        return _collect_div_parts(node.left) + _collect_div_parts(node.right)
    return [node]


def _path_expr_needs_web(nodes, str_vars):
    has_web, has_target = False, False
    for n in nodes:
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            if "node_modules" in n.value:
                return True
            segs = re.split(r"[/\\]", n.value)
            if "web" in segs:
                has_web = True
            if any(s in _WEB_JOIN_TARGETS or s.startswith("vitest.config") for s in segs):
                has_target = True
        elif isinstance(n, ast.Name):
            if "web" in n.id.lower():
                has_web = True
            for val in str_vars.get(n.id, ()):
                if "node_modules" in val:
                    return True
                segs = re.split(r"[/\\]", val)
                if "web" in segs:
                    has_web = True
                if any(s in _WEB_JOIN_TARGETS or s.startswith("vitest.config") for s in segs):
                    has_target = True
        elif isinstance(n, ast.Attribute):
            if "web" in n.attr.lower():
                has_web = True
        elif isinstance(n, ast.Call) and _callee_name(n.func) in _PATH_CALLS:
            call_nodes = ([n.func.value] if _callee_name(n.func) == "joinpath" and isinstance(n.func, ast.Attribute) else []) + list(n.args)
            if _path_expr_needs_web(call_nodes, str_vars):
                return True
            for val in _node_strings(n, str_vars):
                segs = re.split(r"[/\\]", val)
                if "web" in segs:
                    has_web = True
                if any(s in _WEB_JOIN_TARGETS or s.startswith("vitest.config") for s in segs):
                    has_target = True
    return has_web and has_target


def _analyze_web_file(path, tree_real=None):
    """Analyze a single Python file for web/node dependencies.
    -> (needs_web_bool, parsed_ast_or_None, str_vars). Fails closed (True) if unreadable, unparseable,
    or if its realpath escapes `tree_real`."""
    real = os.path.realpath(path)
    if real == _SELF_REAL:
        return False, None, {}
    if tree_real is not None and real != tree_real and not real.startswith(tree_real + os.sep):
        return True, None, {}
    try:
        with open(real, encoding="utf-8") as fh:
            parsed = ast.parse(fh.read(), filename=path)
    except Exception:
        return True, None, {}
    docs = _docstring_nodes(parsed)
    str_vars = _collect_str_vars(parsed)
    has_dynamic_subproc, has_which, has_web_bin = False, False, False
    for node in ast.walk(parsed):
        if isinstance(node, ast.Import):
            if any("web_marks" in a.name for a in node.names):
                return True, parsed, str_vars
        elif isinstance(node, ast.ImportFrom):
            if (node.module and "web_marks" in node.module) or any("web_marks" in a.name for a in node.names):
                return True, parsed, str_vars
        elif isinstance(node, ast.Name):
            if node.id == "web_marks":
                return True, parsed, str_vars
        elif isinstance(node, ast.Attribute):
            if node.attr == "web_marks":
                return True, parsed, str_vars
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            if _path_expr_needs_web(_collect_div_parts(node), str_vars):
                return True, parsed, str_vars
        elif isinstance(node, ast.Call):
            callee = _callee_name(node.func)
            if callee in _PATH_CALLS:
                call_nodes = ([node.func.value] if callee == "joinpath" and isinstance(node.func, ast.Attribute) else []) + list(node.args)
                if _path_expr_needs_web(call_nodes, str_vars):
                    return True, parsed, str_vars
            elif callee in _SUBPROC_CALLS:
                if not _is_safe_inline_subproc(node):
                    has_dynamic_subproc = True
                for s in _node_strings(node, str_vars):
                    if _SUBPROC_WEB_BINS_RE.search(s) or s.endswith(_WEB_SCRIPT_EXTS):
                        return True, parsed, str_vars
                for kw in node.keywords:
                    if kw.arg == "cwd":
                        if any(_has_web_segment(s) for s in _node_strings(kw.value, str_vars)):
                            return True, parsed, str_vars
                        if any(isinstance(sub, ast.Name) and "web" in sub.id.lower() for sub in ast.walk(kw.value)):
                            return True, parsed, str_vars
            elif callee == "which":
                has_which = True
                for arg in node.args:
                    if any(_WEB_BINS_RE.search(s) for s in _node_strings(arg, str_vars)):
                        return True, parsed, str_vars
                for kw in node.keywords:
                    if any(_WEB_BINS_RE.search(s) for s in _node_strings(kw.value, str_vars)):
                        return True, parsed, str_vars
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if node in docs:
                continue
            text = node.value
            if any(tok in text for tok in _WEB_PATH_LITERALS):
                return True, parsed, str_vars
            if not has_web_bin and _WEB_BINS_RE.search(text):
                has_web_bin = True
    return (has_dynamic_subproc or has_which) and has_web_bin, parsed, str_vars


def _file_needs_web_deps(path, tree_real=None):
    """Whether a single test module or helper references web/node dependencies or invokes web binaries.
    Fails closed (True) if the file cannot be read, parsed, or escapes `tree_real`."""
    return _analyze_web_file(path, tree_real)[0]


def _in_repo_deps(path, parsed, tree_real, str_vars, stat_cache):
    """Resolve all in-repo Python imports, dynamic imports, and subprocess .py script references under `tree_real`.
    -> (ok_bool, set_of_real_py_paths). Returns ok_bool=False on symlink escape outside `tree_real`."""
    if parsed is None:
        return True, set()
    deps = set()
    self_real = os.path.realpath(path)
    cur_dir = os.path.dirname(self_real)

    def check_candidate(cand):
        cached = stat_cache.get(cand)
        if cached is not None:
            ok, real = cached
            if ok and real:
                deps.add(real)
            return ok
        if not os.path.lexists(cand):
            stat_cache[cand] = (True, None)
            return True
        real = os.path.realpath(cand)
        if real != tree_real and not real.startswith(tree_real + os.sep):
            stat_cache[cand] = (False, None)
            return False
        resolved = real if os.path.isfile(real) else None
        stat_cache[cand] = (True, resolved)
        if resolved:
            deps.add(resolved)
        return True

    def resolve_dotted(parts, base_dir):
        cur = base_dir
        for part in parts:
            if not part or part in (".", "..") or "/" in part or "\\" in part:
                return True
            cur = os.path.join(cur, part)
            if not check_candidate(cur + ".py"):
                return False
            if not check_candidate(os.path.join(cur, "__init__.py")):
                return False
        return True

    def resolve_script_expr(expr):
        # Collect direct .py literals and joined path segments ending in .py
        candidates = []
        for sub in ast.walk(expr):
            if isinstance(sub, ast.Constant) and isinstance(sub.value, str) and sub.value.endswith(".py"):
                candidates.append(sub.value)
            elif isinstance(sub, ast.Name) and sub.id in str_vars:
                candidates.extend(v for v in str_vars[sub.id] if v.endswith(".py"))
            elif isinstance(sub, ast.BinOp) and isinstance(sub.op, ast.Div):
                parts = _ordered_path_parts(sub)
                if parts and parts[-1].endswith(".py"):
                    candidates.append(os.path.join(*parts))
            elif isinstance(sub, ast.Call) and _callee_name(sub.func) in _PATH_CALLS:
                parts = _ordered_path_parts(sub)
                if parts and parts[-1].endswith(".py"):
                    candidates.append(os.path.join(*parts))
        for rel in candidates:
            for base in (tree_real, cur_dir):
                if not check_candidate(os.path.normpath(os.path.join(base, rel))):
                    return False
        return True

    for node in ast.walk(parsed):
        if isinstance(node, ast.Import):
            for alias in node.names:
                parts = alias.name.split(".")
                before = len(deps)
                if not resolve_dotted(parts, tree_real):
                    return False, deps
                if len(deps) == before and not resolve_dotted(parts, cur_dir):
                    return False, deps
        elif isinstance(node, ast.ImportFrom):
            level = node.level or 0
            mod_parts = node.module.split(".") if node.module else []
            if level > 0:
                base = cur_dir
                for _ in range(level - 1):
                    base = os.path.dirname(base)
                if base != tree_real and not base.startswith(tree_real + os.sep):
                    return False, deps
                if mod_parts and not resolve_dotted(mod_parts, base):
                    return False, deps
                for alias in node.names:
                    if alias.name != "*" and not resolve_dotted(mod_parts + [alias.name], base):
                        return False, deps
            else:
                before = len(deps)
                if mod_parts and not resolve_dotted(mod_parts, tree_real):
                    return False, deps
                for alias in node.names:
                    if alias.name != "*" and not resolve_dotted(mod_parts + [alias.name], tree_real):
                        return False, deps
                if len(deps) == before:
                    if mod_parts and not resolve_dotted(mod_parts, cur_dir):
                        return False, deps
                    for alias in node.names:
                        if alias.name != "*" and not resolve_dotted(mod_parts + [alias.name], cur_dir):
                            return False, deps
        elif isinstance(node, ast.Call):
            callee = _callee_name(node.func)
            if callee in _DYNAMIC_IMPORT_CALLS:
                if not resolve_script_expr(node):
                    return False, deps
                for s in _node_strings(node, str_vars):
                    if not s.endswith(".py") and re.fullmatch(r"\.*[A-Za-z_][A-Za-z0-9_.]*", s):
                        if s.startswith("."):
                            pkg_strs = []
                            for kw in node.keywords:
                                if kw.arg == "package":
                                    pkg_strs.extend(_node_strings(kw.value, str_vars))
                            if not pkg_strs and len(node.args) >= 2:
                                pkg_strs.extend(_node_strings(node.args[1], str_vars))
                            stripped = s.lstrip(".")
                            dots = len(s) - len(stripped)
                            for pkg in pkg_strs:
                                base = os.path.normpath(os.path.join(tree_real, *pkg.split(".")))
                                for _ in range(dots - 1):
                                    base = os.path.dirname(base)
                                if base != tree_real and not base.startswith(tree_real + os.sep):
                                    return False, deps
                                if not resolve_dotted(stripped.split("."), base):
                                    return False, deps
                        else:
                            parts = s.split(".")
                            if not resolve_dotted(parts, tree_real):
                                return False, deps
                            if not resolve_dotted(parts, cur_dir):
                                return False, deps
            elif callee in _SUBPROC_CALLS:
                if not resolve_script_expr(node):
                    return False, deps
    deps.discard(self_real)
    return True, deps


def needs_web_deps(tree, modules):
    """True when any module in `modules` or any transitive in-repo import under `tree` references
    web/node dependencies or cannot be read, parsed, or safely resolved inside `tree` (fail closed)."""
    tree_real = os.path.realpath(tree)
    folder = os.path.join(tree_real, TESTS)
    visited, stat_cache = set(), {}
    stack = [os.path.join(folder, _selection_module(m) + ".py") for m in modules]
    while stack:
        cand = stack.pop()
        real = os.path.realpath(cand)
        if real in visited:
            continue
        visited.add(real)
        need, parsed, str_vars = _analyze_web_file(cand, tree_real)
        if need:
            return True
        ok, deps = _in_repo_deps(real, parsed, tree_real, str_vars, stat_cache)
        if not ok:
            return True
        for dep in deps:
            if dep not in visited:
                stack.append(dep)
    return False


def cmd_needs_web_deps(tree, text, workers=1):
    k, n = job(text)
    modules = [_selection_module(m)
               for g in job_groups(discover(tree), read_weights(), k, n, workers, tree=tree)
               if g for m in g]
    word = "true" if needs_web_deps(tree, modules) else "false"
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.write(f"needed={word}\n")
    print(word)
    return 0


def read_weights():
    out = {}
    with open(WEIGHTS, encoding="utf-8") as fh:
        for line in fh:
            if line.strip() and not line.startswith("#"):
                module, seconds = line.rstrip("\n").split("\t")
                out[module] = float(seconds)
    return out


def deal(modules, weights, n):
    """n groups. Deterministic: the same tree and the same weights give the same groups on every machine."""
    known = sorted((m for m in modules if m in weights), key=lambda m: (-weights[m], m))
    unknown = sorted(m for m in modules if m not in weights)
    middle = statistics.median(weights[m] for m in known) if known else 1.0
    groups, load = [[] for _ in range(n)], [0.0] * n
    for m in known + unknown:
        k = load.index(min(load))
        groups[k].append(m)
        load[k] += weights.get(m, middle)
    return groups


def _can_split_ladder(tree):
    """Only the qualified module can split. Let each worker import its tests in its own environment."""
    try:
        with unittest_receipt.open_regular_under(tree, (*TESTS.split("/"), HANDOFF + ".py"), "rb") as fh:
            return hashlib.file_digest(fh, "sha256").hexdigest() == HANDOFF_SHA256
    except OSError:
        return False  # let the ordinary unittest invocation report its original error


def job_groups(modules, weights, k, n, workers, *, tree=None):
    """Split the measured ladder from its module only when the deal puts them on different runners."""
    mine = slice((k - 1) * workers, k * workers)
    if (tree and n > 1 and workers > 1 and HANDOFF in modules
            and weights.get(HANDOFF, 0) > LADDER_SECONDS and _can_split_ladder(tree)):
        units = [m for m in modules if m != HANDOFF] + [REMAINDER, LADDER]
        estimates = {**weights, REMAINDER: weights[HANDOFF] - LADDER_SECONDS, LADDER: LADDER_SECONDS}
        groups = deal(units, estimates, n * workers)
        runners = {i // workers for i, group in enumerate(groups) if LADDER in group or REMAINDER in group}
        if len(runners) == 2:
            return groups[mine]
    return deal(modules, weights, n * workers)[mine]


def job(text):
    k, _, n = text.partition("/")
    if not (k.isdigit() and n.isdigit() and 1 <= int(k) <= int(n)):
        raise SystemExit(f"suite: --job {text!r} is not K/N with 1 <= K <= N")
    return int(k), int(n)


def _selection_module(selection):
    return HANDOFF if selection in (LADDER, REMAINDER) else selection


def run_remaining(names):
    """Use unittest's full discovery in the test process, with only the separately scheduled case removed."""
    import unittest
    receipt_path = None
    active_fd = None
    args = list(names)
    if args[:1] == ["--receipt"]:
        receipt_path = args[1]
        args = args[2:]
        if args[:1] == ["--active-test-fd"]:
            active_fd = int(args[1])
            args = args[2:]

    class Loader(unittest.TestLoader):
        def _receipt_name(self, name):
            return f"{PKG}.{HANDOFF}" if name == f"{PKG}.{REMAINDER}" else name

        def loadTestsFromName(self, name, module=None):
            if name != f"{PKG}.{REMAINDER}":
                return super().loadTestsFromName(name, module)
            before = len(self.errors)
            full = super().loadTestsFromName(f"{PKG}.{HANDOFF}", module)
            if len(self.errors) != before:
                return full  # preserve unittest's original import/discovery failure

            def cases(item):
                if isinstance(item, unittest.TestCase):
                    yield item
                elif type(item) is self.suiteClass:
                    for child in item:
                        yield from cases(child)
                else:
                    raise ValueError("the ladder partition needs ordinary unittest discovery")

            tests = list(cases(full))
            keep = [test for test in tests if test.id() != f"{PKG}.{LADDER}"]
            if len(tests) - len(keep) != 1 or not keep:
                raise ValueError("the ladder partition requires one matching case and a nonempty remainder")
            return self.suiteClass(keep)

    if receipt_path is not None:
        activity = nullcontext()
        if active_fd is not None:
            os.set_inheritable(active_fd, False)
            activity = os.fdopen(active_fd, "wb")
        with activity as active:
            unittest_receipt.run(receipt_path, args, active=active, loader_base=Loader)
        return
    sys.path.insert(0, os.getcwd())  # the checkout under test, as for python -m unittest
    unittest.main(module=None, argv=["unittest", "-v", *args], testLoader=Loader())


def run_group(tree, modules, worker=1, echo="", receipt_dir=None):
    """One process runs the group. -> (exit code, tests run, {module: [seconds, tests]}, the lines that matter).
    Seconds: the time before a line that names a module is that module's (its class set-up and its test).
    echo: what to print before each human log line, or None to print none.
    receipt_dir: a Path to the job's receipt directory."""
    env = dict(os.environ, SPINE_TEST_WORKER=str(worker), PYTHONUNBUFFERED="1")
    names = [f"{PKG}.{m}" for m in modules]
    receipt_modules = [f"{PKG}.{_selection_module(m)}" for m in modules]
    args = ["-v", *names]
    runner = [os.path.abspath(__file__), "_remaining"] if REMAINDER in modules else ["-m", "unittest", "-v"]
    command = [sys.executable, *runner, *names]
    receipt = None
    with ExitStack() as resources:
        progress = active = None
        active_fd = None
        pinned = None
        receipt_leaf = None
        receipt_identity = None
        if receipt_dir is not None:
            if isinstance(receipt_dir, unittest_receipt.PinnedDirectory):
                pinned = receipt_dir
            else:
                pinned = resources.enter_context(unittest_receipt.pin_directory(receipt_dir))
            receipt_leaf = f"worker-{worker}.jsonl"
            receipt = pinned.path / receipt_leaf
            receipt_identity = unittest_receipt.begin(
                receipt_leaf, worker, receipt_modules, dir_fd=pinned.dir_fd,
            )
            if echo is not None:
                progress = resources.enter_context(unittest_receipt.open_regular(
                    receipt_leaf, "rb", dir_fd=pinned.dir_fd, expected_identity=receipt_identity,
                ))
                if os.name == "posix":
                    # The worker receives its own anonymous file, outside the receipt manifest.
                    try:
                        active = resources.enter_context(TemporaryFile(dir=pinned.path.parent))
                    except OSError:
                        pass
            if active is not None:
                active_fd = active.fileno()
            if REMAINDER in modules:
                activity = [] if active_fd is None else ["--active-test-fd", str(active_fd)]
                command = [sys.executable, "-c", unittest_receipt._BOOTSTRAP, os.path.abspath(__file__),
                           "_remaining", "--receipt", str(receipt), *activity, *args]
            else:
                command = unittest_receipt.command(receipt, args, active_fd=active_fd)
        proc = subprocess.Popen(command, cwd=tree, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, errors="replace",
                                pass_fds=() if active_fd is None else (active_fd,))
        per, current, last, ran, kept = {m: [0.0, 0] for m in modules}, None, time.monotonic(), 0, []
        labels = {_selection_module(m): m for m in modules}
        for line in (stream := proc.stdout):
            now = time.monotonic()
            if (named := _NAMED.search(line)) and named.group(1) in labels:
                current = labels[named.group(1)]
                per[current][1] += bool(_STARTS.match(line))
            if current:
                per[current][0] += now - last
            last = now
            if found := _RAN.match(line):
                ran = int(found.group(1))
            if echo is not None:
                if progress is not None:
                    for observed in unittest_receipt.log_lines(progress):
                        print(echo + observed, flush=True)
                else:
                    sys.stdout.write(echo + line)
            if line.startswith(("FAIL: ", "ERROR: ", "Ran ", "FAILED", "OK")):
                kept.append(line.rstrip("\n"))
        stream.close()
        code = proc.wait()
        if progress is not None:
            for observed in unittest_receipt.log_lines(progress):
                print(echo + observed, flush=True)
        if pinned is not None:
            report = (lambda line: print(echo + line, flush=True)) if echo is not None else None
            verdict = unittest_receipt.verify_and_finish(
                receipt_leaf, code,
                worker=worker,
                modules=receipt_modules,
                active=active,
                report_interruption=report if active is not None else None,
                report_error=report,
                dir_fd=pinned.dir_fd,
                expected_identity=receipt_identity,
                pinned_dir=pinned,
            )
            code = verdict.recorded_exit if (verdict.recorded_exit is not None and verdict.tests == 0) else verdict.code
            ran = verdict.tests
    return code, ran, per, kept


def cmd_run(tree, text, workers=1, receipt_dir=None):
    started_at = int(time.time())
    k, n = job(text)
    mine = [g for g in job_groups(discover(tree), read_weights(), k, n, workers, tree=tree) if g]
    if not mine:
        raise SystemExit(f"suite: job {k} of {n} is empty: more groups than modules")
    with ExitStack() as resources:
        pinned_receipts = None
        if receipt_dir is not None:
            receipt_path = Path(os.path.abspath(os.fspath(receipt_dir)))
            lanes = [(w, [f"{PKG}.{_selection_module(m)}" for m in group]) for w, group in enumerate(mine, 1)]
            pinned_receipts = resources.enter_context(unittest_receipt.prepare(receipt_path, lanes, started_at))
        for w, g in enumerate(mine, 1):
            label = "selections" if LADDER in g or REMAINDER in g else "modules"
            print(f"suite: job {k} of {n}, process {w} of {len(mine)}: {len(g)} {label}: {' '.join(g)}", flush=True)
        started = time.monotonic()
        with concurrent.futures.ThreadPoolExecutor(len(mine)) as pool:
            done = list(pool.map(
                lambda wg: run_group(tree, wg[1], worker=wg[0], echo=f"[{wg[0]}] ", receipt_dir=pinned_receipts),
                enumerate(mine, 1),
            ))
    for g, (_code, _ran, per, _kept) in zip(mine, done):
        for m in g:
            print(f"{MARK}\t{m}\t{per[m][0]:.1f}\t{per[m][1]}")
    ran = sum(d[1] for d in done)
    ok = all(d[0] == 0 and d[1] > 0 for d in done)  # a process that ran nothing must not read as a pass
    module_count = sum(m != LADDER for group in mine for m in group)  # the remainder owns its module count
    print(f"ROAD-SUITE job={k}/{n} processes={len(mine)} modules={module_count} tests={ran} "
          f"seconds={time.monotonic() - started:.0f} exits={','.join(str(d[0]) for d in done)} {'ok' if ok else 'FAIL'}",
          flush=True)
    return 0 if ok else 1


def image(tree):
    """Read the test helper's database image with the protected guest's source reader."""
    reader = runpy.run_path(os.path.join(HERE, "runner", "guest-image", "database_image.py"))
    path = os.path.join(tree, TESTS, HELPER + ".py")
    try:
        with unittest_receipt.open_regular_under(tree, (*TESTS.split("/"), HELPER + ".py"), "rb") as fh:
            return reader["database_ref"](fh.read())
    except (OSError, ValueError) as exc:
        raise SystemExit(f"suite: {path}: {exc}") from None


def oracle_rows(tree):
    """The oracle's own rows, read from the tree's evals/run_evals.py in a process of their own."""
    code = ("import json, run_evals as o; print(json.dumps({'gates': o.GATES, 'checks': "
            "[r for r in o.GATE_CHECKS if r[0] not in o.GATE_CHECK_WAIVERS]}))")
    out = subprocess.run([sys.executable, "-c", code], cwd=os.path.join(tree, "evals"), capture_output=True,
                         text=True, check=True).stdout
    return json.loads(out.splitlines()[-1])


def row_modules(command):
    return [w[len(PKG) + 1:] for w in shlex.split(command) if w.startswith(PKG + ".")]


def cmd_fixed(tree):
    """Every GATES row but the suite's and check-fast's, as the oracle words it. The gate-check rows name modules
    the suite's jobs run: that is checked here, and they are not run a second time."""
    rows, found, bad = oracle_rows(tree), set(discover(tree)), 0
    for label, command in rows["checks"]:
        named = row_modules(command)
        if not named or set(named) - found:
            print(f"FAIL {label}: not wholly run by the suite's jobs: $ {command}")
            bad += 1
        else:
            print(f"ok   {label}: its modules run in the suite's jobs: {' '.join(named)}")
    for label, command in rows["gates"]:
        if label == SUITE_ROW or label in FAST_ROWS:
            continue
        started = time.monotonic()
        code = subprocess.run(shlex.split(command), cwd=tree).returncode
        print(f"{'ok  ' if code == 0 else 'FAIL'} {label}: $ {command}: exit {code}, {time.monotonic() - started:.1f}s",
              flush=True)
        bad += code != 0
    return 1 if bad else 0


def cmd_weights(tree, files):
    """Each measured module takes the mean of its measurements; an unmeasured one keeps its weight; with --tree a
    module the tree no longer has leaves the file."""
    seen = {}
    for path in files:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if MARK + "\t" in line:
                    module, seconds = line[line.index(MARK):].rstrip("\n").split("\t")[1:3]
                    seen.setdefault(module, []).append(float(seconds))
    # The checked-in deal uses whole-module measurements. A single slice cannot replace one.
    ladder, remainder = seen.pop(LADDER, []), seen.pop(REMAINDER, [])
    if ladder and len(ladder) == len(remainder):
        seen.setdefault(HANDOFF, []).extend(a + b for a, b in zip(ladder, remainder))
    weights = read_weights() if os.path.exists(WEIGHTS) else {}
    weights.update({m: round(statistics.fmean(v), 1) for m, v in seen.items()})
    if tree:
        weights = {m: s for m, s in weights.items() if m in set(discover(tree))}
    with open(WEIGHTS + ".new", "w", encoding="utf-8") as fh:
        fh.write("# road/suite_weights.tsv: module, seconds on GitHub's 2-CPU runner. Written by `road/suite.py weights`\n"
                 "# from the ROAD-SECONDS lines of suite runs; never edited by hand. Read by road/suite.py's deal.\n")
        for m in sorted(weights, key=lambda m: (-weights[m], m)):
            fh.write(f"{m}\t{weights[m]:.1f}\n")
    os.replace(WEIGHTS + ".new", WEIGHTS)
    print(f"suite: {len(weights)} modules, {sum(weights.values()):.0f} s in all; {len(seen)} measured in this call")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("verb", choices=("list", "run", "needs-web-deps", "fixed", "image", "weights"))
    ap.add_argument("--tree"); ap.add_argument("--job"); ap.add_argument("--no-database", action="store_true")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--receipt-dir", help="new directory for outer unittest failure receipts (run only)")
    ap.add_argument("files", nargs="*")
    a = ap.parse_args(argv)
    if a.receipt_dir is not None and a.verb != "run":
        ap.error("--receipt-dir is for run")
    if a.verb == "weights":
        return cmd_weights(a.tree, a.files)
    if not a.tree:
        ap.error("--tree is needed")
    if a.verb in ("run", "needs-web-deps"):
        if a.workers < 1:
            ap.error("--workers is 1 or more")
        if a.verb == "run":
            return cmd_run(a.tree, a.job or "1/1", a.workers, a.receipt_dir)
        return cmd_needs_web_deps(a.tree, a.job or "1/1", a.workers)
    if a.verb == "image":
        print(image(a.tree))
        return 0
    if a.verb == "fixed":
        return cmd_fixed(a.tree)
    modules = no_database(a.tree) if a.no_database else discover(a.tree)
    if a.job:
        k, n = job(a.job)
        modules = deal(modules, read_weights(), n)[k - 1]
    print("\n".join(modules))
    return 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["_remaining"]:
        run_remaining(sys.argv[2:])
    else:
        sys.exit(main())
