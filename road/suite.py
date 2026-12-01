#!/usr/bin/env python3
"""road/suite.py: the Python suite as the road runs it: found by program, dealt by measured seconds, run in groups.

    suite.py list    --tree T [--no-database] [--job K/N [--workers W]]   the module names, one per line
    suite.py run     --tree T --job K/N [--workers W] [--receipt-dir DIR]   job K of N: W processes at once, every module
                                                            timed; optionally a receipt of outer test failures
    suite.py fixed   --tree T                               the oracle's own rows that need a database, once
    suite.py image   --tree T                               the test database's image, as the test helper names it
    suite.py weights [--tree T] FILE...                     rewrite road/suite_weights.tsv from runs' output

The modules are `packages/spine/tests/test*.py` of the tree under check (the flat glob the oracle's own runner
uses). A module has NO DATABASE when neither it nor any module of that folder it imports, at any remove, imports
`db_util`, the one helper that starts the test database. Nothing is listed by hand.

The deal: longest module first, each to the lightest group so far (a tie to the group with the fewest modules, then
the first: the oracle's own tie-break, evals/statespec_shards.py), by `road/suite_weights.tsv` (module, seconds on
GitHub's 2-CPU runner). A module the file does not know is dealt after the others, to the lightest group. So, with
weights that are not negative (the oracle's reader refuses a file with one), no group carries more than the mean load
and one module, and while there are as many modules as groups none is empty.
`list --job K/N --workers W` prints, in order, the modules `run` gives its W processes (W is 1 for both when not
given); with `--no-database` the deal is still over every module, and the job's list is filtered after it.
`run` deals N x W groups and job K takes the K-th W of them, one process each, each with its own database
(SPINE_TEST_WORKER 1..W): the heaviest groups share a job, since a job lasts as long as its heaviest group.
W is given, never read from the machine, so every job of a run cuts the same deal.
Each process times each module at its own boundary: the module is loaded and run as its own top-level suite, so
its import, fixtures, tests and teardowns are its seconds, and never the next module's set-up.
`run` prints one line `ROAD-SECONDS<TAB>module<TAB>seconds<TAB>tests` per module; `weights` reads those lines, only as
`run` prints them (a line that anything precedes, such as a test process's echo prefix `[k] `, sets no weight), and
rewrites the file, so the file is always a program's output. `weights --tree <a checkout of C>` drops the modules C
lacks and writes the line `# measured for C`, C read with git from that checkout's HEAD; without --tree a rewrite
that reads no measurement keeps the header byte for byte, and one that reads measurements writes no such line.
A receipt (`--receipt-dir`) uses a new directory with one metadata file per worker, written by the outer runner of
road/unittest_receipt.py, which then times each module at the same boundary. The human log shows typed outer test
results and failure locations. Raw test output stays out of the receipt and log.

`image`: a job that runs database tests pulls that image once before any test. One module
(`test_migration_release`) only inspects the image and fails when no earlier module of its job has pulled it.

The programs are main's; the tree under check is data to `list` and code only to the test processes `run` and
`fixed` start. Standard library only. The required suite and fixed jobs use the shipping runtimes."""
import argparse, ast, concurrent.futures, json, math, os, re, runpy, shlex, statistics, subprocess, sys, tempfile, time

from contextlib import nullcontext
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS, PKG = "packages/spine/tests", "packages.spine.tests"
HELPER = "db_util"
WEIGHTS = os.path.join(HERE, "suite_weights.tsv")
MARK = "ROAD-SECONDS"
PRINTED = re.compile(MARK + r"\t(test\w*)\t(\d+\.\d)\t(\d+)")  # a ROAD-SECONDS line as `run` prints it, whole
HEADER = ("# road/suite_weights.tsv: module, seconds on GitHub's 2-CPU runner. Written by `road/suite.py weights`\n"
          "# from the ROAD-SECONDS lines of suite runs; never edited by hand. Read by road/suite.py's deal.\n")
MEASURED = "# measured for "  # the header line `weights --tree` writes: the commit the measurements are of
SUITE_ROW = "spine-statespec"  # the oracle's row the suite's jobs replace
FAST_ROWS = ("canon-pins",)    # the oracle's rows road/check-fast runs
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
        k = min(range(n), key=lambda i: (load[i], len(groups[i]), i))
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


def receipt_writer():
    """The receipt writer, imported only for a run that asks for a receipt: without one, this file needs no
    sibling (the native runner's workload stages it alone)."""
    if __package__:
        from . import unittest_receipt
    else:
        import unittest_receipt
    return unittest_receipt


def _run_group(timing_fd, modules, receipt=None):
    """Run each module as its own timed top-level unittest suite in one worker process, writing one
    JSON line [module, seconds, tests] per module to `timing_fd` (never mixed with test output).
    receipt: the worker's receipt file, or None. With one, road/unittest_receipt.py's outer runner runs the same
    groups (its loader, its fixture boundaries, its result), and this process exits as that runner does."""
    import unittest

    writer = receipt_writer() if receipt is not None else None  # main's copy, read while this folder is on the path
    if sys.path and os.path.realpath(sys.path[0]) == os.path.realpath(HERE):
        sys.path[0] = os.getcwd()
    else:
        sys.path.insert(0, os.getcwd())
    names = [f"{PKG}.{m}" for m in modules]
    sys.argv = ["unittest", "-v", *names]

    def group(loader, stream):
        """One suite that loads each module only when its turn comes and runs it as its own top-level suite, in
        the loader's own suite class (the receipt's, which records each fixture boundary, when there is one)."""
        base = loader.suiteClass

        class GroupSuite(base):
            def run(self, result, debug=False):
                for module in modules:
                    if result.shouldStop:
                        break
                    started = time.monotonic()
                    tests_before = result.testsRun
                    try:
                        loaded = loader.loadTestsFromName(f"{PKG}.{module}")
                        base([loaded]).run(result, debug=debug)
                    finally:
                        if getattr(result, "_testRunEntered", False):
                            self._tearDownPreviousClass(None, result)
                            self._handleModuleTearDown(result)
                            result._testRunEntered = False
                        result._previousTestClass = None
                        result._moduleSetUpFailed = False
                        stream.write(json.dumps([module, time.monotonic() - started,
                                                 result.testsRun - tests_before]) + "\n")
                        stream.flush()
                return result

        return GroupSuite()

    with os.fdopen(timing_fd, "w", encoding="utf-8") as stream:
        if writer is not None:  # unittest.main inside: it exits with the outer runner's code
            writer.run(receipt, ["-v", *names], group=lambda loader: group(loader, stream))
        result = unittest.TextTestRunner(verbosity=2).run(group(unittest.TestLoader(), stream))
    if not result.wasSuccessful():
        return 1
    if result.testsRun == 0 and not result.skipped:
        return 5
    return 0


def run_group(tree, modules, worker=1, echo="", receipt_dir=None):
    """One process runs the group. -> (exit code, tests run, {module: [seconds, tests]}, the lines that matter).
    Seconds: each module's own wall-clock duration (import, module/class fixtures, tests, and teardowns).
    echo: what to print before each human log line, or None to print none.
    receipt_dir: a Path to the job's receipt directory, or None."""
    env = dict(os.environ, SPINE_TEST_WORKER=str(worker), PYTHONUNBUFFERED="1")
    per, ran, kept = {m: [0.0, 0] for m in modules}, 0, []
    receipt = writer = None
    if receipt_dir is not None:
        writer = receipt_writer()
        receipt = receipt_dir / f"worker-{worker}.jsonl"
        writer.begin(receipt, worker, [f"{PKG}.{m}" for m in modules])
    with tempfile.TemporaryFile(mode="w+t", encoding="utf-8") as timing:
        command = [sys.executable, os.path.abspath(__file__), "_run", str(timing.fileno())]
        if receipt is not None:
            command += ["--receipt", str(receipt)]
        proc = subprocess.Popen(
            [*command, *modules],
            cwd=tree, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace",
            pass_fds=(timing.fileno(),),
        )
        with (receipt.open("rb") if receipt is not None and echo is not None else nullcontext()) as progress:
            for line in (stream := proc.stdout):
                if found := _RAN.match(line):
                    ran = int(found.group(1))
                if echo is not None:
                    if progress is not None:
                        for observed in writer.log_lines(progress):
                            print(echo + observed, flush=True)
                    else:
                        sys.stdout.write(echo + line)
                if line.startswith(("FAIL: ", "ERROR: ", "Ran ", "FAILED", "OK")):
                    kept.append(line.rstrip("\n"))
            stream.close()
            code = proc.wait()
            if progress is not None:
                for observed in writer.log_lines(progress):
                    print(echo + observed, flush=True)
        timing.seek(0)
        for raw in timing:
            try:
                entry = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if (isinstance(entry, list) and len(entry) == 3 and entry[0] in per
                    and isinstance(entry[1], (int, float)) and not isinstance(entry[1], bool)
                    and math.isfinite(entry[1]) and entry[1] >= 0
                    and type(entry[2]) is int and entry[2] >= 0):
                per[entry[0]] = [float(entry[1]), entry[2]]
    if receipt is not None:
        ran = writer.finish(receipt, code)
    return code, ran, per, kept


def cmd_run(tree, text, workers=1, receipt_dir=None):
    started_at = int(time.time())
    k, n = job(text)
    mine = [g for g in job_groups(discover(tree), read_weights(), k, n, workers) if g]
    if not mine:
        raise SystemExit(f"suite: job {k} of {n} is empty: more groups than modules")
    if receipt_dir is not None:
        receipt_dir = Path(receipt_dir).resolve()
        lanes = [(w, [f"{PKG}.{m}" for m in group]) for w, group in enumerate(mine, 1)]
        receipt_writer().prepare(receipt_dir, lanes, started_at)
    for w, g in enumerate(mine, 1):
        print(f"suite: job {k} of {n}, process {w} of {len(mine)}: {len(g)} modules: {' '.join(g)}", flush=True)
    started = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(len(mine)) as pool:
        done = list(pool.map(
            lambda wg: run_group(tree, wg[1], worker=wg[0], echo=f"[{wg[0]}] ", receipt_dir=receipt_dir),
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


def measured_commit(tree):
    """C of `weights --tree`: HEAD of the checkout `tree`, read with git. `tree` must be that checkout's top folder."""
    def ask(*args):
        done = subprocess.run(["git", "-C", tree, *args], capture_output=True, text=True)
        return done.stdout.strip() if done.returncode == 0 else ""
    top, commit = ask("rev-parse", "--show-toplevel"), ask("rev-parse", "--verify", "--end-of-options", "HEAD^{commit}")
    if not top or os.path.realpath(top) != os.path.realpath(tree) or not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise SystemExit(f"suite: --tree {tree!r} is not the top folder of a checkout whose HEAD git names")
    return commit


def cmd_weights(tree, files):
    """Each measured module takes the mean of its measurements; an unmeasured one keeps its weight; with --tree a
    module the tree no longer has leaves the file, and the header names the measured commit."""
    seen, other = {}, 0
    for path in files:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                found = PRINTED.fullmatch(line.rstrip("\n"))
                if found:
                    seen.setdefault(found.group(1), []).append(float(found.group(2)))
                elif MARK in line:
                    other += 1
    commit = measured_commit(tree) if tree else None
    if tree and not seen:
        raise SystemExit("suite: weights --tree writes the measurements of that tree, and no measurement was read")
    exists = os.path.exists(WEIGHTS)
    weights = read_weights() if exists else {}
    header = HEADER
    if tree:
        header += f"{MEASURED}{commit}\n"
    elif not seen and exists:  # nothing measured: the header stays byte for byte
        with open(WEIGHTS, encoding="utf-8") as fh:
            header = "".join(line if line.endswith("\n") else line + "\n" for line in fh if line.startswith("#"))
    weights.update({m: round(statistics.fmean(v), 1) for m, v in seen.items()})
    if tree:
        weights = {m: s for m, s in weights.items() if m in set(discover(tree))}
    with open(WEIGHTS + ".new", "w", encoding="utf-8") as fh:
        fh.write(header)
        for m in sorted(weights, key=lambda m: (-weights[m], m)):
            fh.write(f"{m}\t{weights[m]:.1f}\n")
    os.replace(WEIGHTS + ".new", WEIGHTS)
    print(f"suite: {len(weights)} modules, {sum(weights.values()):.0f} s in all; {len(seen)} measured in this call"
          + (f"; {other} line(s) that name {MARK} not as `run` prints them were not read" if other else "")
          + (f"; measured for {commit}" if commit else ""))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("verb", choices=("list", "run", "fixed", "image", "weights"))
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
    if a.workers < 1:
        ap.error("--workers is 1 or more")
    if a.verb == "run":
        return cmd_run(a.tree, a.job or "1/1", a.workers, a.receipt_dir)
    if a.verb == "image":
        print(image(a.tree))
        return 0
    if a.verb == "fixed":
        return cmd_fixed(a.tree)
    modules = discover(a.tree)
    if a.job:  # what `run` gives its processes, in order: the deal is over every module
        k, n = job(a.job)
        modules = [m for g in job_groups(modules, read_weights(), k, n, a.workers) for m in g]
    if a.no_database:  # filtered after the deal, never dealt over the filtered list
        lean = set(no_database(a.tree, modules))
        modules = [m for m in modules if m in lean]
    for m in modules:
        print(m)
    return 0


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "_run":  # one worker process: _run FD [--receipt FILE] MODULE...
        rest, receipt = sys.argv[3:], None
        if rest[:1] == ["--receipt"]:
            receipt, rest = rest[1], rest[2:]
        sys.exit(_run_group(int(sys.argv[2]), rest, receipt))
    sys.exit(main())
