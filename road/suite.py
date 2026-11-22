#!/usr/bin/env python3
"""road/suite.py: the Python suite as the road runs it: found by program, dealt by measured seconds, run in groups.

    suite.py list    --tree T [--no-database] [--job K/N]   the module names, one per line
    suite.py run     --tree T --job K/N [--workers W]       job K of N: W processes at once, every module timed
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
In a multi-process matrix, the two-contact ladder may move from its module to a lighter job.
Its two successive minute-long waits stay together; its sibling cadence runs with the other cases.
`run` prints one ROAD-SECONDS line per selection with elapsed seconds and tests. `weights` combines the two
parts of a split module when both are supplied and rewrites the per-module file from the saved output.

`image`: a job that runs database tests pulls that image once before any test. One module
(`test_migration_release`) only inspects the image and fails when no earlier module of its job has pulled it.

The programs are main's; the tree under check is data to `list` and code only to the test processes `run` and
`fixed` start. Standard library only. The required suite and fixed jobs use the shipping runtimes."""
import argparse, ast, concurrent.futures, json, os, re, shlex, statistics, subprocess, sys, time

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

# C-W2 waits on two successive one-minute entries. The unchanged case took 120.880 seconds
# on 2026-11-22; use the two required minutes to estimate its part of the recorded module weight.
HANDOFF = "test_governed_handoff"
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
    """Other versions of the module, including a custom discovery hook, use the ordinary whole-module run."""
    path = os.path.join(tree, TESTS, HANDOFF + ".py")
    try:
        with open(path, "rb") as fh:
            body = ast.parse(fh.read(), filename=path).body
    except (OSError, SyntaxError):
        return False  # let the ordinary unittest invocation report its original error
    if any(getattr(node, "name", None) == "load_tests" for node in body):
        return False
    return any(isinstance(cls, ast.ClassDef) and cls.name == LADDER_CLASS and
               any(isinstance(method, ast.FunctionDef) and method.name == LADDER_METHOD for method in cls.body)
               for cls in body)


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


def run_remaining(names):
    """Use unittest's full discovery in the test process, with only the separately scheduled case removed."""
    import unittest
    sys.path.insert(0, os.getcwd())  # the checkout under test, as for python -m unittest

    class Loader(unittest.TestLoader):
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
                elif type(item) is unittest.TestSuite:
                    for child in item:
                        yield from cases(child)
                else:
                    raise ValueError("the ladder partition needs ordinary unittest discovery")

            tests = list(cases(full))
            keep = [test for test in tests if test.id() != f"{PKG}.{LADDER}"]
            if len(tests) - len(keep) != 1 or not keep:
                raise ValueError("the ladder partition requires one matching case and a nonempty remainder")
            return self.suiteClass(keep)

    unittest.main(module=None, argv=["unittest", "-v", *names], testLoader=Loader())


def run_group(tree, modules, worker=1, echo=""):
    """One process runs the group. -> (exit code, tests run, {module: [seconds, tests]}, the lines that matter).
    Seconds: the time before a line that names a module is that module's (its class set-up and its test).
    echo: what to print before each of its lines, or None to print none."""
    env = dict(os.environ, SPINE_TEST_WORKER=str(worker), PYTHONUNBUFFERED="1")
    runner = [os.path.abspath(__file__), "_remaining"] if REMAINDER in modules else ["-m", "unittest", "-v"]
    proc = subprocess.Popen([sys.executable, *runner, *(f"{PKG}.{m}" for m in modules)], cwd=tree,
                            env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    per, current, last, ran, kept = {m: [0.0, 0] for m in modules}, None, time.monotonic(), 0, []
    labels = {HANDOFF if m in (LADDER, REMAINDER) else m: m for m in modules}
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
            sys.stdout.write(echo + line)
        if line.startswith(("FAIL: ", "ERROR: ", "Ran ", "FAILED", "OK")):
            kept.append(line.rstrip("\n"))
    stream.close()
    return proc.wait(), ran, per, kept


def cmd_run(tree, text, workers=1):
    k, n = job(text)
    mine = [g for g in job_groups(discover(tree), read_weights(), k, n, workers, tree=tree) if g]
    if not mine:
        raise SystemExit(f"suite: job {k} of {n} is empty: more groups than modules")
    for w, g in enumerate(mine, 1):
        label = "selections" if LADDER in g or REMAINDER in g else "modules"
        print(f"suite: job {k} of {n}, process {w} of {len(mine)}: {len(g)} {label}: {' '.join(g)}", flush=True)
    started = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(len(mine)) as pool:
        done = list(pool.map(lambda wg: run_group(tree, wg[1], worker=wg[0], echo=f"[{wg[0]}] "), enumerate(mine, 1)))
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
    """The image the test helper starts its database from: the module-level `IMAGE = "..."` of db_util.py,
    read as text (the helper is not imported)."""
    path = os.path.join(tree, TESTS, HELPER + ".py")
    with open(path, encoding="utf-8") as fh:
        for node in ast.parse(fh.read(), filename=path).body:
            if isinstance(node, ast.Assign) and [getattr(t, "id", None) for t in node.targets] == ["IMAGE"] \
                    and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                return node.value.value
    raise SystemExit(f"suite: {path} names no IMAGE")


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
    ap.add_argument("verb", choices=("list", "run", "fixed", "image", "weights"))
    ap.add_argument("--tree"); ap.add_argument("--job"); ap.add_argument("--no-database", action="store_true")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("files", nargs="*")
    a = ap.parse_args(argv)
    if a.verb == "weights":
        return cmd_weights(a.tree, a.files)
    if not a.tree:
        ap.error("--tree is needed")
    if a.verb == "run":
        if a.workers < 1:
            ap.error("--workers is 1 or more")
        return cmd_run(a.tree, a.job or "1/1", a.workers)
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
