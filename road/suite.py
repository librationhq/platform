#!/usr/bin/env python3
"""road/suite.py: the Python suite as the road runs it: found by program, dealt by measured seconds, run in groups.

    suite.py list    --tree T [--no-database | --database-only] [--job K/N]   the module names, one per line
    suite.py run     --tree T --job K/N [--workers W] [--database-only]       job K of N: W processes at once, every module timed
    suite.py fixed   --tree T                               the oracle's own rows that need a database, once
    suite.py image   --tree T                               the test database's image, as the test helper names it
    suite.py weights [--tree T] FILE...                     rewrite road/suite_weights.tsv from runs' output

The modules are `packages/spine/tests/test*.py` of the tree under check (the flat glob the oracle's own runner
uses). A module has NO DATABASE when neither it nor any module of that folder it imports, at any remove, imports
`db_util`, the one helper that starts the test database. Nothing is listed by hand.

The deal: longest module first, each to the lightest group so far, by `road/suite_weights.tsv` (module, seconds
on GitHub's 2-CPU runner). A module the file does not know is dealt after the others, to the lightest group.
`run` deals N x W groups and job K takes the K-th W of them, one process each, each with its own database
(SPINE_TEST_WORKER 1..W): the heaviest groups share a job, since a job lasts as long as its heaviest group.
W is given, never read from the machine, so every job of a run cuts the same deal.
`run` prints one line `ROAD-SECONDS<TAB>module<TAB>seconds<TAB>tests` per module; `weights` reads those lines out
of any saved output (a job log) and rewrites the file, so the file is always a program's output.

`image`: a job that runs database tests pulls that image once before any test. One module
(`test_migration_release`) only inspects the image and fails when no earlier module of its job has pulled it.

The programs are main's; the tree under check is data to `list` and code only to the test processes `run` and
`fixed` start. Standard library only. The required suite and fixed jobs use the shipping runtimes."""
import argparse, ast, concurrent.futures, contextlib, json, os, re, runpy, shlex, statistics, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS, PKG = "packages/spine/tests", "packages.spine.tests"
HELPER = "db_util"
WEIGHTS = os.path.join(HERE, "suite_weights.tsv")
MARK = "ROAD-SECONDS"
SUITE_ROW = "spine-statespec"  # the oracle's row the suite's jobs replace
FAST_ROWS = ("canon-pins",)    # the oracle's rows road/check-fast runs
_NAMED = re.compile(r"\(" + re.escape(PKG) + r"\.(test\w*)[.)]")
_STARTS = re.compile(r"\w+ \(")  # the line unittest -v begins for each test
_RAN = re.compile(r"^Ran (\d+) tests? in ")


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


def database_only(tree, modules=None):
    """The test modules that reach the database: every discovered module outside `no_database`."""
    found = discover(tree) if modules is None else modules
    skip = set(no_database(tree, found))
    return [m for m in found if m not in skip]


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


def job_groups(modules, weights, k, n, workers):
    """What job k of n runs: the k-th `workers` of the n x workers groups. Every group is in exactly one job."""
    groups = deal(modules, weights, n * workers)
    return groups[(k - 1) * workers:k * workers]


def job(text):
    k, _, n = text.partition("/")
    if not (k.isdigit() and n.isdigit() and 1 <= int(k) <= int(n)):
        raise SystemExit(f"suite: --job {text!r} is not K/N with 1 <= K <= N")
    return int(k), int(n)


_NODE_BINS = ("node", "npm", "npx", "yarn", "pnpm", "corepack")
_NODE_SHIM = (
    "#!/bin/sh\n"
    'echo "road/suite.py --database-only: Node/npm is forbidden in DB-only suite workers (run in fast/fixed instead)" >&2\n'
    "exit 127\n"
)
_NODE_AUDIT_SITE = r"""import os, re, subprocess as _sp, sys
_here = os.path.dirname(os.path.abspath(__file__))
for _p in [p for p in sys.path if os.path.abspath(p) != _here]:
    _cand = os.path.join(_p, "sitecustomize.py")
    if os.path.isfile(_cand):
        with open(_cand, encoding="utf-8") as _fh:
            exec(compile(_fh.read(), _cand, "exec"), {"__file__": _cand, "__name__": "sitecustomize"})
        break
_BINS = frozenset({"node", "npm", "npx", "yarn", "pnpm", "corepack"})
_SHELLS = frozenset({"sh", "bash", "dash", "zsh"})
_WRAPPERS = frozenset({
    "env", "exec", "time", "nice", "nohup", "timeout", "xargs", "find",
    "sudo", "setsid", "stdbuf", "command", "builtin",
})
_MSG = "road/suite.py --database-only: Node/npm is forbidden in DB-only suite workers"
_SHELL_RE = re.compile(r"(?:^|[;&|({\s/!`'\x22])(?:node|npm|npx|yarn|pnpm|corepack)(?:$|[;&|)}\s`'\x22])")
def _base(x):
    if x is None:
        return ""
    try:
        return os.path.basename(os.fsdecode(x))
    except TypeError:
        return ""
def _is_python(eb):
    return eb.startswith(("python", "pypy")) or eb == os.path.basename(sys.executable)
def _has_isolated_py_flag(argv):
    skip_next = False
    for raw in argv[1:]:
        a = os.fsdecode(raw)
        if skip_next:
            skip_next = False
            continue
        if a == "--" or not a.startswith("-") or a == "-":
            break
        if a == "--check-hash-based-pycs":
            skip_next = True
            continue
        if a.startswith("--"):
            continue
        if a in ("-c", "-m"):
            break
        if a in ("-W", "-X", "-Q"):
            skip_next = True
            continue
        for ch in a[1:]:
            if ch in ("c", "m"):
                return False
            if ch in ("I", "S", "E"):
                return True
            if ch in ("W", "X", "Q"):
                break
    return False
def _env_get(env, key):
    if hasattr(env, "items"):
        for k, v in env.items():
            if os.fsdecode(k) == key:
                return os.fsdecode(v)
        return None
    if isinstance(env, (list, tuple)):
        prefix = key + "="
        for item in env:
            s = os.fsdecode(item)
            if s.startswith(prefix):
                return s[len(prefix):]
    return None
def _path_blocks_node(path_str):
    paths = path_str.split(os.pathsep) if path_str else []
    if _bin_dir not in paths:
        return False
    for d in paths[:paths.index(_bin_dir)]:
        dd = d or "."
        if any(os.path.isfile(os.path.join(dd, b)) and os.access(os.path.join(dd, b), os.X_OK) for b in _BINS):
            return False
    return True
_orig_popen = _sp.Popen.__init__
def _with_site_pypath(env):
    out = dict(env)
    is_bytes = any(isinstance(k, bytes) for k in out)
    py_key = next((k for k in out if os.fsdecode(k) == "PYTHONPATH"), b"PYTHONPATH" if is_bytes else "PYTHONPATH")
    cur = os.fsdecode(out[py_key]) if py_key in out else ""
    if _here not in cur.split(os.pathsep):
        val = f"{_here}{os.pathsep}{cur}" if cur else _here
        out[py_key] = os.fsencode(val) if isinstance(py_key, bytes) else val
    return out
def _patched_popen(self, *a, **kw):
    env = kw.get("env") if "env" in kw else (a[10] if len(a) > 10 else None)
    if env is not None and hasattr(env, "items"):
        new_env = _with_site_pypath(env)
        if "env" in kw:
            kw["env"] = new_env
        else:
            a = a[:10] + (new_env,) + a[11:]
    return _orig_popen(self, *a, **kw)
_sp.Popen.__init__ = _patched_popen
def _block_node(event, args):
    if event in ("subprocess.Popen", "os.exec", "os.posix_spawn"):
        exe, argv, env = args[0], args[1], args[-1]
        eb = _base(exe)
        if eb in _BINS:
            raise RuntimeError(_MSG)
        argv_list = argv if isinstance(argv, (list, tuple)) else ()
        if argv_list and _base(argv_list[0]) in _BINS:
            raise RuntimeError(_MSG)
        if eb in _WRAPPERS:
            if any(_base(a) in _BINS for a in argv_list[1:]):
                raise RuntimeError(_MSG)
            for i, a in enumerate(argv_list[1:], 1):
                if _is_python(_base(a)) and _has_isolated_py_flag(argv_list[i:]):
                    raise RuntimeError(_MSG)
            if eb == "env" and any(
                _SHELL_RE.search(s) or s == "-i" or s.startswith(("-u", "--unset", "--ignore-environment", "PATH=", "PYTHONPATH="))
                for s in (os.fsdecode(a) for a in argv_list[1:])
            ):
                raise RuntimeError(_MSG)
        if eb in _SHELLS and any(_SHELL_RE.search(os.fsdecode(a)) for a in argv_list[1:]):
            raise RuntimeError(_MSG)
        if _is_python(eb) and _has_isolated_py_flag(argv_list):
            raise RuntimeError(_MSG)
        if _is_python(eb) or eb in _SHELLS or eb in _WRAPPERS:
            eff_env = os.environ if env is None else env
            if not _path_blocks_node(_env_get(eff_env, "PATH") or ""):
                raise RuntimeError(_MSG)
            if _here not in (_env_get(eff_env, "PYTHONPATH") or "").split(os.pathsep):
                raise RuntimeError(_MSG)
    elif event == "os.system" and args:
        if _SHELL_RE.search(os.fsdecode(args[0])):
            raise RuntimeError(_MSG)
        if not _path_blocks_node(os.environ.get("PATH", "")) or _here not in os.environ.get("PYTHONPATH", "").split(os.pathsep):
            raise RuntimeError(_MSG)
sys.addaudithook(_block_node)
"""


@contextlib.contextmanager
def _no_node_worker_env():
    """Refuse Node/npm inside `--database-only` workers via both PATH shims and a Python audit hook."""
    with tempfile.TemporaryDirectory(prefix="road-suite-no-node-") as tmp:
        bin_dir = os.path.abspath(os.path.join(tmp, "bin"))
        site_dir = os.path.abspath(os.path.join(tmp, "site"))
        os.makedirs(bin_dir)
        os.makedirs(site_dir)
        for name in _NODE_BINS:
            shim = os.path.join(bin_dir, name)
            with open(shim, "w", encoding="utf-8") as fh:
                fh.write(_NODE_SHIM)
            os.chmod(shim, 0o755)
        with open(os.path.join(site_dir, "sitecustomize.py"), "w", encoding="utf-8") as fh:
            fh.write(f"_bin_dir = {bin_dir!r}\n" + _NODE_AUDIT_SITE)
        prev_path = os.environ.get("PATH", "")
        prev_pypath = os.environ.get("PYTHONPATH", "")
        yield {
            "PATH": f"{bin_dir}{os.pathsep}{prev_path}" if prev_path else bin_dir,
            "PYTHONPATH": f"{site_dir}{os.pathsep}{prev_pypath}" if prev_pypath else site_dir,
        }


def run_group(tree, modules, worker=1, echo="", extra_env=None):
    """One process runs the group. -> (exit code, tests run, {module: [seconds, tests]}, the lines that matter).
    Seconds: the time before a line that names a module is that module's (its class set-up and its test).
    echo: what to print before each of its lines, or None to print none."""
    env = dict(os.environ, SPINE_TEST_WORKER=str(worker), PYTHONUNBUFFERED="1")
    if extra_env:
        env.update(extra_env)
    proc = subprocess.Popen([sys.executable, "-m", "unittest", "-v", *(f"{PKG}.{m}" for m in modules)], cwd=tree,
                            env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    per, current, last, ran, kept = {m: [0.0, 0] for m in modules}, None, time.monotonic(), 0, []
    for line in (stream := proc.stdout):
        now = time.monotonic()
        if (named := _NAMED.search(line)) and named.group(1) in per:
            current = named.group(1)
            per[current][1] += bool(_STARTS.match(line))
        if current:
            per[current][0] += now - last
        last = now
        if found := _RAN.match(line):
            ran = int(found.group(1))
        if echo is not None:
            sys.stdout.write(echo + line)
        if line.startswith(("FAIL: ", "ERROR: ", "Ran ", "FAILED", "OK")):
            kept.append(line.rstrip("\n"))
    stream.close()
    return proc.wait(), ran, per, kept


def cmd_run(tree, text, workers=1, db_only=False):
    k, n = job(text)
    modules = database_only(tree) if db_only else discover(tree)
    mine = [g for g in job_groups(modules, read_weights(), k, n, workers) if g]
    if not mine:
        raise SystemExit(f"suite: job {k} of {n} is empty: more groups than modules")
    for w, g in enumerate(mine, 1):
        print(f"suite: job {k} of {n}, process {w} of {len(mine)}: {len(g)} modules: {' '.join(g)}", flush=True)
    started = time.monotonic()
    env_ctx = _no_node_worker_env() if db_only else contextlib.nullcontext(None)
    with env_ctx as extra_env, concurrent.futures.ThreadPoolExecutor(len(mine)) as pool:
        done = list(pool.map(
            lambda wg: run_group(tree, wg[1], worker=wg[0], echo=f"[{wg[0]}] ", extra_env=extra_env),
            enumerate(mine, 1),
        ))
    for g, (_code, _ran, per, _kept) in zip(mine, done):
        for m in g:
            print(f"{MARK}\t{m}\t{per[m][0]:.1f}\t{per[m][1]}")
    ran = sum(d[1] for d in done)
    ok = all(d[0] == 0 and d[1] > 0 for d in done)  # a process that ran nothing must not read as a pass
    print(f"ROAD-SUITE job={k}/{n} processes={len(mine)} modules={sum(len(g) for g in mine)} tests={ran} "
          f"seconds={time.monotonic() - started:.0f} exits={','.join(str(d[0]) for d in done)} {'ok' if ok else 'FAIL'}",
          flush=True)
    return 0 if ok else 1


def image(tree):
    """Read the test helper's database image with the protected guest's source reader."""
    reader = runpy.run_path(os.path.join(HERE, "runner", "guest-image", "database_image.py"))
    path = os.path.join(tree, TESTS, HELPER + ".py")
    with open(path, "rb") as fh:
        try:
            return reader["database_ref"](fh.read())
        except ValueError as exc:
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
    ap.add_argument("verb", choices=("list", "run", "fixed", "image", "weights"))
    ap.add_argument("--tree"); ap.add_argument("--job")
    ap.add_argument("--no-database", action="store_true")
    ap.add_argument("--database-only", action="store_true")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("files", nargs="*")
    a = ap.parse_args(argv)
    if a.no_database and a.database_only:
        ap.error("--no-database and --database-only cannot both be given")
    if a.no_database and a.verb != "list":
        ap.error("--no-database is only for list")
    if a.database_only and a.verb not in ("list", "run"):
        ap.error("--database-only is only for list and run")
    if a.verb != "weights" and a.files:
        ap.error(f"{a.verb} takes no positional files: {' '.join(a.files)}")
    if a.verb == "weights":
        return cmd_weights(a.tree, a.files)
    if not a.tree:
        ap.error("--tree is needed")
    if a.verb == "run":
        if a.workers < 1:
            ap.error("--workers is 1 or more")
        return cmd_run(a.tree, a.job or "1/1", a.workers, db_only=a.database_only)
    if a.verb == "image":
        print(image(a.tree))
        return 0
    if a.verb == "fixed":
        return cmd_fixed(a.tree)
    if a.no_database:
        modules = no_database(a.tree)
    elif a.database_only:
        modules = database_only(a.tree)
    else:
        modules = discover(a.tree)
    if a.job:
        k, n = job(a.job)
        modules = deal(modules, read_weights(), n)[k - 1]
    print("\n".join(modules))
    return 0


if __name__ == "__main__":
    sys.exit(main())
