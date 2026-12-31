#!/usr/bin/env python3
"""road/suite.py: the Python suite as the road runs it: found by program, dealt by measured seconds, run in groups.

    suite.py list    --tree T [--no-database] [--job K/N]   the module names, one per line
    suite.py run     --tree T --job K/N [--workers W] [--receipt-dir DIR]   time every module, optionally record outer test failures
    suite.py run     --tree T --job K/N [--workers W] --fail-early          shortest module first, and end the job at its first red one
    suite.py fixed   --tree T                               the oracle's own rows that need a database, once
    suite.py image   --tree T                               the test database's image, as the test helper names it
    suite.py pull    --tree T                               fetch that image, before any test: up to three tries
    suite.py weights [--tree T] FILE...                     rewrite tools/suite_weights.tsv from runs' output
                     [--split PART=SECONDS]... [--whole MODULE-OR-PART]...

The modules are `packages/spine/tests/test*.py` of the tree under check (the flat glob the oracle's own runner
uses). A module has NO DATABASE when neither it nor any module of that folder it imports, at any remove, imports
`db_util`, the one helper that starts the test database. Nothing is listed by hand.

The deal: longest module first, each to the lightest group so far, by `tools/suite_weights.tsv` (module, seconds
on GitHub's 2-CPU runner). A module the file does not know is dealt after the others, to the lightest group.
`run` deals N x W groups and job K takes the K-th W of them, one process each, each with its own database
(SPINE_TEST_WORKER 1..W): the heaviest groups share a job, since a job lasts as long as its heaviest group.
W is given, never read from the machine, so every job of a run cuts the same deal.

A module without a database never runs behind one with a database in the same process: it could pass there only because
its neighbour had prepared the interpreter. So the modules without a database get processes of their own, as many as make
the longest process of the whole deal shortest. Where one process has to hold both, they run first.

The first module of a process that needs the database pays for its start, and one after a rebuild for that; which one
it is changes with the deal and the order. So a process measures these starts (`db_util.BUILDS`), and `run` prints beside
each ROAD-SECONDS a line ROAD-START: unit, seconds for the process's first start, seconds for later ones. `weights` takes
both off the unit, and writes the median of the first starts as the row `db_util`: `job_groups` counts it for every process
that needs a database. A file without that row deals as if a start cost nothing.

A long module is dealt as several units. The split is data: a row `module.Class` or `module.Class.test_method` of the
weights declares one part, and `module:remaining` is every other test of the module. The list of modules is settled
first (`discover`, or a shorter list); only then does `units` cut them, and `deal` keeps the units of one module in
different processes. A worker loads the module's whole discovery and keeps its own unit's tests, so a new test lands
in the rest and nothing is listed by hand. A part stands in the module's own source, as a class at its top level or a
test in the body of one. One that was renamed, moved or removed, or that the source alone does not settle (`own_parts`), is
no part any more (`fitting`): its tests run in the rest, nothing is red, and a line of road/check-fast and of the job says
so. A part that, once imported, holds no test, or a test twice, or a test of another part turns its own unit and the rest
red. With fewer processes than units the module is dealt whole.

`run` prints one ROAD-SECONDS line per unit that ran to its end (elapsed seconds, tests), names the others on one
line (a job is green only when there are none), and prints one ROAD-TESTS line per class: unit, class, the seconds
before its first test (its set-up, the import, the tear-down of the class before) and the seconds of each test. A unit
with a red test has a line `suite: red in job K of N: UNIT`, printed when the unit ends, for the job may be cancelled
before its own end; such a job is never green. `weights` rewrites the file from the saved output: a module is also the sum
of its units when a run measured them all. `--split` declares parts with computed seconds, and the file names those
units until a run has measured them; the rest takes what its module's seconds leave, unless it is given too.
Runs from before a split changed, or that dealt its module whole, no longer count for it: give `weights` later ones.
Tests that lean on each other must not be cut: who declares a part has to read the module for that, no check does.
On GitHub all processes of a run order their sets alike, and the job prints that PYTHONHASHSEED first (`hash_seed`). A
process that a test starts orders them anew, as a restarted server does.
A line that only informs begins with none of `suite: job `, ROAD-SECONDS, ROAD-SUITE and a process's `[1] `: a reader of
a job's output, road/runner/host-job/evidence.py, claims these and refuses a job with such a line that it does not know.
`--whole` ends a module's split, or one part of it, whose tests are then in the rest; it goes before the `--split`s of
the same call. So a part that got a new name needs one call: `weights --tree . --whole M.Old --split M.New=30`.
With --fail-early the deal is the same and each process runs its group shortest unit first. The first red unit
runs to its end; no other starts, and the job's other processes are stopped: each prints the failures it already has,
interrupts itself and its children, and is killed if it still runs after STOP_GRACE seconds.
A receipt uses a new directory with one metadata file per worker. The human log shows typed
outer test results and failure locations, and names interrupted tests on POSIX.
Raw test output stays out of the receipt and log.

`pull`: a job that runs database tests fetches that image before any test. One module (`test_migration_release`)
only inspects the image and fails when no earlier module of its job has fetched it. Docker Hub sometimes fails for one
layer (a 502, a dropped request): that turned three of 535 merge groups red from 10 to 31 December 2026, two of them
alone. So a failed fetch, and nothing else here, is tried again: no test has begun, and the image is named by its digest,
so no try can bring other bytes. Each failed try stays visible: a warning on the run and a line in the job's summary. After
the last one the job is red. Without a docker to start it is red at once.

The programs are main's; the tree under check is data to `list` and code only to the test processes `run` and
`fixed` start. Standard library only. The required suite and fixed jobs use the shipping runtimes."""
import argparse, ast, collections, concurrent.futures, inspect, json, math, os, re, runpy, select, shlex, signal, statistics
import subprocess, sys, threading, time, unittest
from contextlib import ExitStack, suppress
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
MAX_WORKERS = unittest_receipt.MAX_WORKERS
HELPER = "db_util"
WEIGHTS = os.path.join(os.path.dirname(HERE), "tools", "suite_weights.tsv")
MARK = "ROAD-SECONDS"
SUITE_ROW = "spine-statespec"  # the oracle's row the suite's jobs replace
FAST_ROWS = ("canon-pins",)    # the oracle's rows road/check-fast runs
_RAN = re.compile(r"^Ran (\d+) tests? in ")

REST = ":remaining"            # the unit that holds what no declared part of its module holds
UNIT = re.compile(r"(test\w*)(?:\.[^\W\d]\w*(?:\.test\w*)?|:remaining)")
TEST_MARK = "ROAD-TESTS"
START_MARK = "ROAD-START"
NO_ROW = 30.0  # seconds from which `run` names a module that the weights do not know
COMPUTED = "# Computed from its module's seconds, not measured on GitHub yet: "
STOP_GRACE = 10  # seconds a stopped worker gets to remove its test database
PULLS, PULL_LIMIT, PULL_PAUSE = 3, 90, 10  # tries, seconds for one (214 good ones took 18 at most), seconds between: 290 at worst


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


def read_weights(path=None):
    out = {}
    with open(path or WEIGHTS, encoding="utf-8") as fh:
        for line in fh:
            if line.strip() and not line.startswith("#"):
                module, seconds = line.rstrip("\n").split("\t")
                out[module] = float(seconds)
    return out


def unit_module(unit):
    """The module a unit belongs to; any other name is its own."""
    found = UNIT.fullmatch(unit)
    return found[1] if found else unit


def declared(weights):
    """{module: its declared parts}. A row that looks like a part and is none is refused, never passed over."""
    splits = {}
    for name in sorted(weights):
        if (module := unit_module(name)) != name:
            if name != module + REST:
                splits.setdefault(module, []).append(name[len(module) + 1:])
        elif re.search(r"[.:]", name):
            raise SystemExit(f"suite: {name!r} in the weights is neither a module nor module.Class[.test_method]")
    return splits


# The decorators of unittest hand back the function or the class that they were given, or point to it.
UNITTESTS = re.compile(r"(unittest\.)?(skip|skipIf|skipUnless|expectedFailure|(mock\.)?patch(\.\w+)*)(\(.*\))?", re.S)


def own_parts(source):
    """{`X` or `X.test_y`: its statement} for what a module's source can declare as a part: `class X` at the top level,
    once, and `def test_y` in the body of that class, once. A test or a class that is made at import can have another
    name in another process: as a part it would run twice there, or never. For the same reason nothing is a part that its
    statement alone does not settle: a class or a test with a decorator that is not unittest's, or with a name that is bound
    or deleted in a second place, and a class with no test in its own body, or that is no test case, only a base for some."""
    tree, found, plain = ast.parse(source), collections.defaultdict(list), set()  # plain: the classes that are no test case
    doubt = {getattr(n, "id", None) or getattr(n, "attr", None) for n in ast.walk(tree)
             if isinstance(getattr(n, "ctx", None), (ast.Store, ast.Del))}
    for cls in tree.body:
        if isinstance(cls, ast.ClassDef):
            tests = [n for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
            for name, node in ((cls.name, cls), *((f"{cls.name}.{test.name}", test) for test in tests)):
                found[name].append(node)
            if all(isinstance(base, ast.Name) and base.id in plain for base in cls.bases):
                plain.add(cls.name)
            if not any(test.name.startswith("test") for test in tests):
                doubt.add(cls.name)

    def settled(nodes):
        return len(nodes) == 1 and nodes[0].name not in doubt | plain and all(
            UNITTESTS.fullmatch(ast.unparse(each)) for each in nodes[0].decorator_list)
    return {name: nodes[0] for name, nodes in found.items() if settled(nodes) and settled(found[name.partition(".")[0]])}


NOT_OWN = ("does not stand in the module's source, once, as a class with a test in its body or as such a test, with nothing "
           "beside it that decides at import what it is")


def _unfit(tree, weights):
    """[(the units that are no parts of this tree, what no longer fits)], read from the sources: nothing is imported. A
    part that its own class claims too is a fault of the file alone, whatever the tree holds: it brings no unit."""
    found = []
    for module, parts in declared(weights).items():
        path = os.path.join(tree, TESTS, module + ".py")
        if not os.path.isfile(path):
            found.append(([f"{module}.{part}" for part in parts],
                          f"{module} is split and the tree has no such module: suite.py weights --tree . drops it"))
            continue
        own = own_parts(Path(path).read_bytes())
        for part in parts:
            if part not in own:
                found.append(([f"{module}.{part}"],
                              f"{module}.{part} {NOT_OWN}: suite.py weights --whole {module}.{part} ends this part, and "
                              f"--split {module}.NEW=SECONDS in the same call declares its new name"))
            elif part.partition(".")[0] in set(parts) - {part}:
                found.append(([], f"{module}.{part} is in two parts of the split: its class is one too"))
    return found


def split_faults(tree, weights):
    """What no longer fits of the declared splits, one line each."""
    return [line for _units, line in _unfit(tree, weights)]


def fitting(tree, weights):
    """-> (the weights by which this tree is dealt, a line for each part they leave out). Who renames, moves or removes a
    test need not know that a table names it: a part that the tree does not have is dealt as what it now is, tests of the
    module's rest, which holds every test that no part holds. Its seconds go to the rest too. Every job and every worker
    of a run must go by the same answer; it hangs on the tree and the file alone."""
    fit, gone = dict(weights), []
    for names, line in _unfit(tree, weights):
        for unit in names:
            rest = unit_module(unit) + REST
            fit[rest] = round(fit.get(rest, 0.0) + fit.pop(unit), 1)
        if names:
            gone.append(line)
    return fit, gone


def units(modules, weights, n):
    """The units of a settled list of modules, for a deal of n groups."""
    splits = declared(weights)
    return [u for m in modules for u in
            ([f"{m}.{part}" for part in splits[m]] + [m + REST] if len(splits.get(m, ())) in range(1, n) else [m])]


def _modules(dealt):
    """How many modules a job's units count for: the rest counts for its module, a part does not."""
    return sum(u in (unit_module(u), unit_module(u) + REST) for u in dealt)


def estimates(names, weights):
    """{unit: its seconds}, for every one of them: one the weights do not know takes the median of the others."""
    known = [weights[m] for m in names if m in weights]
    middle = statistics.median(known) if known else 1.0
    return {m: weights.get(m, middle) for m in names}


def deal(names, weights, n):
    """n groups. Deterministic: the same tree and the same weights give the same groups on every machine."""
    seconds = estimates(names, weights)
    groups, load, held = [[] for _ in range(n)], [0.0] * n, {}  # held: the groups that have a unit of the module
    for m in sorted(names, key=lambda m: (m not in weights, -seconds[m] if m in weights else 0, m)):
        taken = held.setdefault(unit_module(m), set())
        k = min((k for k in range(n) if k not in taken) if taken else range(n), key=load.__getitem__)
        groups[k].append(m)
        taken.add(k)
        load[k] += seconds[m]
    return groups


def job_groups(modules, weights, k, n, workers, lean):
    """Job k's groups of units, one per process, of a deal of the settled modules over n jobs. No process holds modules
    of `lean`, which reach no database, together with others, unless the whole deal is one process."""
    total, start = n * workers, weights.get(HELPER, 0.0)  # what a process pays before its first module with a database
    families = [[m for m in modules if m not in lean], [m for m in modules if m in lean]]

    def apart(few):
        """The deal with `few` processes for the modules without a database, and the seconds of its longest process."""
        longest, groups = 0, []
        for family, count, first in zip(families, (total - few, few), (start, 0.0)):
            names = units(family, weights, count)
            seconds, dealt = estimates(names, weights), deal(names, weights, count)
            longest = max(longest, *(first + sum(seconds[u] for u in g) for g in dealt if g))
            groups += dealt
        return longest, groups
    if total == 1 or not all(families):
        groups = deal(units(modules, weights, total), weights, total)
    else:
        groups = min(map(apart, range(1, total)), key=lambda found: found[0])[1]
    groups.sort(key=lambda g: not g)  # the empty ones last, as in a deal of one family
    return groups[(k - 1) * workers:k * workers]


def lean_first(group, lean):
    """The same order, but the modules of `lean` first: it changes only a process that has to hold both kinds."""
    return sorted(group, key=lambda u: unit_module(u) not in lean)


def job(text):
    k, _, n = text.partition("/")
    if not (k.isdigit() and n.isdigit() and 1 <= int(k) <= int(n)):
        raise SystemExit(f"suite: --job {text!r} is not K/N with 1 <= K <= N")
    return int(k), int(n)


def shortest_first(group, weights):
    """The order that shows a red soonest: the units without a weight, then the others by ascending seconds."""
    return sorted(group, key=lambda m: (m in weights, weights.get(m, 0), m))


def unit_loader(splits, base=unittest.TestLoader):
    """A loader that also knows units: the module's whole discovery, less what other units hold."""
    class UnitLoader(base):
        def _receipt_name(self, name):
            return f"{PKG}.{unit_module(name.removeprefix(PKG + '.'))}"

        def loadTestsFromName(self, name, module=None):
            unit = name.removeprefix(PKG + ".")
            home = unit_module(unit)
            if module is not None or home == unit:
                return super().loadTestsFromName(name, module)
            before = len(self.errors)
            whole = super().loadTestsFromName(f"{PKG}.{home}")
            if len(self.errors) != before:
                return whole  # unittest's own import failure
            try:
                return self.suiteClass(self._keep(whole, home, unit))
            except ValueError as exc:  # an ordinary failing test: the other units of the process still run
                return self.suiteClass([unittest.loader._FailedTest(home, exc)])

        def _keep(self, whole, home, unit):
            def cases(item):
                if isinstance(item, unittest.TestCase):
                    return [item]
                if type(item) is not self.suiteClass:
                    raise ValueError(f"{home} cannot be split: its load_tests makes a suite of its own")
                return [case for child in item for case in cases(child)]

            parts = splits[home]
            held, rest = {part: [] for part in parts}, []
            for case in cases(whole):
                cls = type(case)
                names = (cls.__qualname__, f"{cls.__qualname__}.{case._testMethodName}")
                mine = [p for p in parts if p in names] if cls.__module__ == f"{PKG}.{home}" else []
                if len(mine) > 1:
                    raise ValueError(f"{home}: {names[1]} is in two parts of the split: {' and '.join(mine)}")
                (held[mine[0]] if mine else rest).append(case)
            own = own_parts(Path(sys.modules[f"{PKG}.{home}"].__file__).read_bytes())
            checked = parts if unit == home + REST else [unit[len(home) + 1:]]
            for part in checked:
                if not held[part]:
                    raise ValueError(f"{home}.{part} holds no test: the split in tools/suite_weights.tsv no longer fits")
                if max(collections.Counter(case._testMethodName for case in held[part]).values()) > 1:
                    raise ValueError(f"{home}.{part} holds a test twice")
                if not self._own(held[part][0], own.get(part)):
                    raise ValueError(f"{home}.{part} {NOT_OWN}: made at import, it can be another test in another process")
            if unit != home + REST:
                return held[checked[0]]
            return rest  # none at all when the parts hold every test: a unit that ends with 0 tests, and is green

        @staticmethod
        def _own(case, node):
            """Whether the part that was loaded is the statement of the source, and nothing that took its name later."""
            if node is None:
                return False
            if isinstance(node, ast.ClassDef):
                line = vars(type(case)).get("__firstlineno__")
            else:
                line = getattr(getattr(inspect.unwrap(getattr(type(case), node.name)), "__code__", None), "co_firstlineno", None)
            return line == min(at.lineno for at in (node, *node.decorator_list))

    return UnitLoader


def _clean_worker_sys_path():
    """Keep the checkout under test at sys.path[0] (as python -m unittest does) without exposing road/."""
    cwd = os.getcwd()
    cwd_real, here_real = os.path.realpath(cwd), os.path.realpath(HERE)
    if cwd_real != here_real:
        sys.path[:] = [p for p in sys.path if os.path.realpath(p) != here_real]
    if not sys.path or os.path.realpath(sys.path[0]) != cwd_real:
        sys.path.insert(0, cwd)


def _run_worker(names):
    """Run selected unittest targets in a worker process with optional receipt and per-target timing FD."""
    unittest_receipt.own_order_for_children()
    receipt_path = None
    splits = {}
    active_fd = timing_fd = None
    args = list(names)
    if stop_at_red := args[:1] == ["--stop-at-red"]:
        args = args[1:]
    while len(args) >= 2 and args[0] in ("--receipt", "--active-test-fd", "--timing-fd", "--splits"):
        flag, val = args[0], args[1]
        args = args[2:]
        if flag == "--receipt":
            receipt_path = val
        elif flag == "--active-test-fd":
            active_fd = int(val)
        elif flag == "--splits":
            splits = json.loads(val)
        else:
            timing_fd = int(val)

    loader_base = unit_loader(splits) if splits else unittest.TestLoader
    _clean_worker_sys_path()
    with ExitStack() as resources:
        active = timing = None
        if active_fd is not None:
            os.set_inheritable(active_fd, False)
            active = resources.enter_context(os.fdopen(active_fd, "wb"))
        if timing_fd is not None:
            os.set_inheritable(timing_fd, False)
            timing = resources.enter_context(os.fdopen(timing_fd, "w", encoding="utf-8"))
        if receipt_path is not None:
            unittest_receipt.run(receipt_path, args, active=active, loader_base=loader_base, timing=timing)
            return 0
        if not args:
            return 5
        if timing is not None:
            GroupSuite = unittest_receipt.timed_group_suite(unittest.TestSuite, stop_at_red=stop_at_red)

            class Loader(loader_base):
                def loadTestsFromNames(self, target_names, module=None):
                    if module is None:
                        return GroupSuite(target_names, self, timing)
                    return super().loadTestsFromNames(target_names, module)

            loader = Loader()
        else:
            loader = loader_base()
        sys.argv = ["unittest", "-v", *args]
        unittest.main(module=None, argv=sys.argv, testLoader=loader)
    return 0


def _signal_group(proc, number):
    with suppress(ProcessLookupError, PermissionError):  # it has ended: macOS gives the second for a group of zombies
        os.killpg(proc.pid, number)


def _until_stopped(proc, stop):
    """The lines a worker prints until it has ended; a red end of its own sets `stop`. Once `stop` is set the worker gets
    SIGUSR1 and interrupts its process group itself: an interrupt sent from here would look like one that a test sends
    to its own process. After STOP_GRACE seconds, in which it can remove its test database, the group is killed.
    A process that a test left in a session of its own can hold the pipe open: it gets no longer either."""
    pipe, rest, deadline = proc.stdout, bytearray(), None
    while True:
        code = proc.poll()  # before the read: all that an ended worker wrote is then in the pipe
        if code:
            stop.set()
        if deadline is None and stop.is_set():
            deadline = time.monotonic() + STOP_GRACE
            if code is None:
                proc.send_signal(signal.SIGUSR1)
        late = deadline is not None and time.monotonic() > deadline
        ready = select.select([pipe], [], [], 0.1)[0]
        data = os.read(pipe.fileno(), 1 << 16) if ready else b""
        rest += data
        if b"\n" in data:
            *lines, rest = rest.split(b"\n")
            yield from (line.decode(pipe.encoding, "replace") + "\n" for line in lines)
        if code is not None and (late or ready and not data):
            break
        if late:
            _signal_group(proc, signal.SIGKILL)
        elif ready and not data:  # it closed its output and still runs
            time.sleep(0.1)
    if rest:
        yield rest.decode(pipe.encoding, "replace") + "\n"
    if code:
        _signal_group(proc, signal.SIGKILL)  # what the worker left behind in its group


def hash_seed(env):
    """The order of sets that the processes of a run share, as PYTHONHASHSEED, or None to leave each its own. A test
    may take its case by its place in a set; with one order the units of its module still take each case once. It is
    another order in each run, so a fault that hangs on the order is not hidden for ever, and the same one for every
    job of a run and for a job that is run again (GITHUB_RUN_ID, not the attempt). A value that is set stays.
    It is the order of these processes and of none that a test starts (`unittest_receipt.own_order_for_children`)."""
    run = env.get("GITHUB_RUN_ID", "")
    return env.get("PYTHONHASHSEED") or (str(int(run) % 2**32) if re.fullmatch("[0-9]+", run) else None)


def run_group(tree, modules, worker=1, echo="", receipt_dir=None, splits=None, stop=None, say_red=None, starts=None):
    """One process runs the group. -> (exit code, tests run, {unit: [seconds, tests]}, the lines that matter).
    Seconds: each unit's own wall-clock duration (import, module/class fixtures, tests, and teardowns). A unit that
    did not run to its end has none, and the exit code is then never 0, nor with a red unit.
    splits: the declared parts of each split module, as `declared` gives them; needed when a unit is a part or a rest.
    echo: what to print before each human log line, or None to print none.
    receipt_dir: a Path to the job's receipt directory.
    stop: the threading.Event that the processes of a --fail-early job share, set at the first red module.
    say_red: called once with each unit that has a red test, as soon as that unit has ended.
    starts: a dict to fill with {unit: (seconds of the process's first database start, seconds of later ones)}."""
    env = dict(os.environ, SPINE_TEST_WORKER=str(worker), PYTHONUNBUFFERED="1")
    if seed := hash_seed(env):
        env["PYTHONHASHSEED"] = seed
    names = [f"{PKG}.{m}" for m in modules]
    receipt_modules = [f"{PKG}.{unit_module(m)}" for m in modules]
    cut = {home: splits[home] for m in modules if (home := unit_module(m)) != m}
    cut = ["--splits", json.dumps(cut)] if cut else []
    args = ["-v", *names]
    receipt = None
    with ExitStack() as resources:
        timing = resources.enter_context(TemporaryFile(mode="w+b"))
        timing_fd = timing.fileno()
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
            if cut:
                activity = [] if active_fd is None else ["--active-test-fd", str(active_fd)]
                command = [sys.executable, "-c", unittest_receipt._BOOTSTRAP, os.path.abspath(__file__),
                           "_run", "--receipt", str(receipt), *activity, "--timing-fd", str(timing_fd), *cut, *args]
            else:
                command = unittest_receipt.command(receipt, args, active_fd=active_fd, timing_fd=timing_fd)
        else:
            early = [] if stop is None else ["--stop-at-red"]
            command = [sys.executable, os.path.abspath(__file__), "_run", *early, "--timing-fd", str(timing_fd), *cut, *names]
        pass_fds = (timing_fd,) if active_fd is None else (active_fd, timing_fd)
        proc = subprocess.Popen(command, cwd=tree, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, errors="replace",
                                pass_fds=pass_fds, start_new_session=stop is not None)
        per, ran, kept = {}, 0, []
        by_name = {f"{PKG}.{m}": m for m in modules}
        red, told = [], 0

        def look():  # pread: the worker writes at the file position that this process shares with it
            nonlocal told
            while new := os.pread(timing_fd, 1 << 16, told):
                end = new.rfind(b"\n") + 1
                if not end and len(new) < 1 << 16:
                    break  # a line that is still being written
                told += end or len(new)
                for event in new[:end].splitlines():
                    if event.startswith(b'{"red": ') and (unit := by_name.get(json.loads(event)["red"])) and unit not in red:
                        red.append(unit)
                        if say_red is not None:
                            say_red(unit)
        stream = proc.stdout
        for line in stream if stop is None else _until_stopped(proc, stop):
            look()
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
        look()
        timing.seek(0)
        seen_bytes = 0
        classes = []
        while seen_bytes < unittest_receipt.MAX_SPOOL:
            raw = timing.readline(unittest_receipt.MAX_EVENT + 1)
            if not raw:
                break
            seen_bytes += len(raw)
            if len(raw) > unittest_receipt.MAX_EVENT:
                if not raw.endswith(b"\n"):
                    while chunk := timing.readline(unittest_receipt.MAX_EVENT):
                        seen_bytes += len(chunk)
                        if chunk.endswith(b"\n") or seen_bytes >= unittest_receipt.MAX_SPOOL:
                            break
                continue
            try:
                entry = json.loads(raw.decode("utf-8"))
                if isinstance(entry, dict):
                    if "start" in entry:
                        if starts is not None:
                            starts[by_name[entry["start"]]] = float(entry["first"]), float(entry["again"])
                    elif "red" not in entry:
                        _class_seconds(entry, by_name, classes)
                    continue
                if not (isinstance(entry, list) and len(entry) == 3
                        and isinstance(entry[0], str)
                        and (label := by_name.get(entry[0], entry[0])) in modules
                        and isinstance(entry[1], (int, float)) and not isinstance(entry[1], bool)
                        and type(entry[2]) is int and entry[2] >= 0):
                    continue
                dur = float(entry[1])
            except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, ValueError, RecursionError, OverflowError):
                continue
            if math.isfinite(dur) and dur >= 0:
                per[label] = [0.0 if dur == 0 else dur, entry[2]]
        if echo is not None:  # one write, for another process of the job may print meanwhile
            sys.stdout.write("".join(f"{TEST_MARK}\t{unit}\t{cls}\t{before:.2f}\t{' '.join(tests)}\n"
                                     for unit, cls, before, tests in classes))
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
            code = (
                verdict.recorded_exit
                if (verdict.recorded_exit is not None and verdict.recorded_exit != 0 and verdict.tests == 0)
                else verdict.code
            )
            ran = verdict.tests
    if red:
        kept.append(f"red: {' '.join(red)}")
        code = code or 1  # a test can leave behind something that ends its process with 0
    if unfinished := [m for m in modules if m not in per]:
        kept.append(f"did not finish: {' '.join(unfinished)}")
        code = code or 1
    if stop is not None and (code != 0 or ran == 0):
        stop.set()
    return code, ran, per, kept


def _class_seconds(entry, by_name, classes):
    """One line of the worker's per-test measurements, into [unit, class, seconds before its first test, tests]."""
    unit, cls, test, seconds = by_name[entry["unit"]], entry["class"], entry["test"], float(entry["seconds"])
    if not (unittest_receipt._name(cls) and math.isfinite(seconds) and seconds >= 0):
        raise ValueError("not a measurement")
    if test is None:
        classes.append([unit, cls.removeprefix(f"{PKG}.{unit_module(unit)}."), seconds, []])
    elif unittest_receipt._name(test):
        classes[-1][3].append(f"{test}={seconds:.2f}")


def cmd_run(tree, text, workers=1, receipt_dir=None, fail_early=False):
    if type(workers) is not int or workers < 1 or workers > MAX_WORKERS:
        raise ValueError(f"workers must be between 1 and {MAX_WORKERS}")
    if fail_early and receipt_dir is not None:
        raise ValueError("a receipt covers every module of its job: it does not go with fail_early")
    started_at = int(time.time())
    k, n = job(text)
    modules = discover(tree)  # the list is settled here, before any unit is made
    weights, gone = fitting(tree, read_weights())
    lean = set(no_database(tree, modules))
    mine, splits = [g for g in job_groups(modules, weights, k, n, workers, lean) if g], declared(weights)
    if fail_early:
        mine = [shortest_first(g, weights) for g in mine]
    mine = [lean_first(g, lean) for g in mine]
    if not mine:
        raise SystemExit(f"suite: job {k} of {n} is empty: more groups than modules")
    with ExitStack() as resources:
        pinned_receipts = None
        if receipt_dir is not None:
            receipt_path = Path(os.path.abspath(os.fspath(receipt_dir)))
            lanes = [(w, [f"{PKG}.{unit_module(m)}" for m in group]) for w, group in enumerate(mine, 1)]
            pinned_receipts = resources.enter_context(unittest_receipt.prepare(receipt_path, lanes, started_at))
        if seed := hash_seed(os.environ):  # first, so that a red job can be run again in the same order
            print(f"suite: order of sets in job {k} of {n}: PYTHONHASHSEED={seed}", flush=True)
        for line in gone:
            print(f"suite: no part in this tree: {line}", flush=True)
        for w, g in enumerate(mine, 1):
            label = "units" if any(m != unit_module(m) for m in g) else "modules"
            print(f"suite: job {k} of {n}, process {w} of {len(mine)}: {len(g)} {label}: {' '.join(g)}", flush=True)
        started = time.monotonic()
        stop, starts = threading.Event(), {}

        def say_red(unit):  # one write, for another process of the job may print meanwhile
            sys.stdout.write(f"suite: red in job {k} of {n}: {unit}\n")
            sys.stdout.flush()
        with concurrent.futures.ThreadPoolExecutor(len(mine)) as pool:
            try:
                done = list(pool.map(
                    lambda wg: run_group(tree, wg[1], worker=wg[0], echo=f"[{wg[0]}] ", receipt_dir=pinned_receipts,
                                         splits=splits, stop=stop if fail_early else None, say_red=say_red, starts=starts),
                    enumerate(mine, 1),
                ))
            except BaseException:  # an interrupt too: leaving the pool waits for its workers to end
                stop.set()
                raise
    unfinished, unknown = [], []
    for g, (_code, _ran, per, _kept) in zip(mine, done):
        for m in g:
            if m in per:
                print(f"{MARK}\t{m}\t{per[m][0]:.1f}\t{per[m][1]}")
                if m in starts:
                    print(f"{START_MARK}\t{m}\t{starts[m][0]:.1f}\t{starts[m][1]:.1f}")
                    if m not in weights and (own := per[m][0] - sum(starts[m])) >= NO_ROW:
                        unknown.append(f"suite: no row: {m} {own:.0f}")
            else:
                unfinished.append(m)
    if unfinished:
        print(f"suite: job {k} of {n} did not finish: {' '.join(unfinished)}")
    for line in unknown:
        print(line)
    ran = sum(d[1] for d in done)
    ok = all(d[0] == 0 and d[1] > 0 for d in done)  # a process that ran nothing must not read as a pass
    module_count = sum(map(_modules, mine))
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


def cmd_pull(tree):
    """Fetch the test database's image, by digest, in at most PULLS tries. The only thing this program does twice."""
    wanted = image(tree)
    if not re.search(r"@sha256:[0-9a-f]{64}\Z", wanted):
        raise SystemExit(f"suite: {wanted!r} has no digest: a second try could bring another image, so there is no first")
    for n in range(1, PULLS + 1):
        if n > 1:
            time.sleep(PULL_PAUSE)
        started = time.monotonic()
        try:
            done = subprocess.run(["docker", "pull", wanted], stderr=subprocess.PIPE, text=True, errors="replace", timeout=PULL_LIMIT)
            if done.returncode == 0:
                return 0
            why, said = f"exit {done.returncode}", done.stderr
        except subprocess.TimeoutExpired as late:
            why, said = f"stopped after {PULL_LIMIT} s", late.stderr or ""
            said = said if isinstance(said, str) else said.decode(errors="replace")  # bytes here, whatever `text` says
        said = re.sub(r"\?\S*", "", " ".join(said.split()))[-600:]  # one line, no signed address, and the end: there stands the reason
        told = f"suite: fetch {n} of {PULLS} of the test database's image failed after {time.monotonic() - started:.0f} s, no test had begun: {why}: {said}"
        print("\n::warning title=Image fetch failed::" + told.replace("%", "%25"), flush=True)  # docker's own line may lack its end
        if os.environ.get("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
                fh.write(told.replace("<", "&lt;") + "\n\n")
    return 1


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


def cmd_weights(tree, files, split=(), whole=()):
    """Each measured unit takes the mean of its measurements, one that ended with 0 tests too (its seconds are few, and
    a unit without a row would be dealt as a median one); an unmeasured one keeps its weight: a unit that did not
    finish has no line. With --tree a module the tree no longer has leaves the file, with its units.
    Units compare with the file only when the run was cut as the file is: after a split has changed, the logs from
    before say nothing about the module, its rest or a new part, and those of a run that dealt it whole say nothing
    about its units. A line says so, and the module and its rest keep their seconds.
    What a unit paid for a start of the test database is no part of its seconds. Logs from before `run` said it hold it
    unseen: they count only while neither the file (its row `db_util`) nor another log of the call knows it."""
    seen, blind, firsts = read_logs(files)
    weights, computed = {}, set()
    if os.path.exists(WEIGHTS):
        weights = read_weights()
        with open(WEIGHTS, encoding="utf-8") as fh:
            computed = {u for line in fh if line.startswith(COMPUTED) for u in line[len(COMPUTED):].split()}
    if blind and (seen or HELPER in weights):
        print(f"suite: {sum(map(len, blind.values()))} of the measurements do not say what the start of the database cost: "
              "they are left out, for a table holds seconds with it or without it, not both")
    elif blind:
        print("suite: these logs do not say what the start of the database cost: it stays in the seconds of the unit that paid it")
        seen = blind
    if firsts:
        if HELPER not in weights and (old := {u for u in weights if u not in seen}):
            print(f"suite: {len(old)} rows are older than the row {HELPER} and may hold a start of the database themselves")
        weights[HELPER] = round(statistics.median(firsts), 1)
    for name in whole:
        ended = [u for u in weights if u != unit_module(u) and name in (u, unit_module(u))]
        if not ended or name.endswith(REST):
            raise SystemExit(f"suite: NOT WRITTEN: --whole {name}: the file declares no such split or part")
        for unit in ended:
            del weights[unit]
            computed.discard(unit)
    for row in split:
        part, _, seconds = row.partition("=")
        if unit_module(part) == part or not re.fullmatch(r"\d+(\.\d+)?", seconds):
            raise SystemExit(f"suite: --split {row!r} is not module.Class[.test_method]=SECONDS")
        weights[part] = float(seconds)
        computed.add(part)
    splits = declared(weights)
    given = {row.partition("=")[0] for row in split}
    for m in {unit_module(u) for u in (*given, *whole) if unit_module(u) + REST not in given} & set(splits):
        weights[m + REST] = round(max(weights.get(m, 0.0) - sum(weights[f"{m}.{p}"] for p in splits[m]), 0.0), 1)
        computed.add(m + REST)
    held = {m: [f"{m}.{p}" for p in parts] + [m + REST] for m, parts in splits.items()}
    cut = {u for mine in held.values() for u in mine}
    found = set(discover(tree)) if tree else None
    if uncut := sorted(set(seen) & set(held)):
        print(f"suite: these logs hold runs that dealt whole what the file declares in units: {' '.join(uncut)}: "
              "these seconds are left out, and without a run that was cut the rows stay as they are")
        seen = {u: v for u, v in seen.items() if u not in held}
    other = sorted(u for u in seen if u not in cut and u != unit_module(u) and (found is None or unit_module(u) in found))
    if other:
        print(f"suite: the file does not declare these units of the logs: {' '.join(other)}: "
              "so their modules, and the rests of these, keep the seconds they have")
    apart = {unit_module(u) for u in other}  # a measurement declares no split
    seen = {u: v for u, v in seen.items() if u == unit_module(u) or u in cut and u not in {m + REST for m in apart}}
    weights = {u: s for u, s in weights.items() if u in cut or u == unit_module(u)}
    for m, mine in held.items():  # the module itself: only from a measurement of all its units
        runs = {len(seen.get(u, ())) for u in mine}
        if len(runs) != 1 and m not in apart:  # its row stays the old one, and would hide what its units cost now
            print(f"suite: the units of {m} were not measured equally often: "
                  f"{', '.join(f'{u} {len(seen.get(u, ()))}' for u in mine)}: so {m} keeps the seconds it has")
        if len(runs) == 1 and runs != {0}:
            seen.setdefault(m, []).extend(map(sum, zip(*(seen[u] for u in mine))))
    weights.update({u: round(statistics.fmean(v), 1) for u, v in seen.items()})
    if tree:
        weights = {u: s for u, s in weights.items() if unit_module(u) in found or u == HELPER}
        if faults := split_faults(tree, weights):
            raise SystemExit("suite: NOT WRITTEN: " + "\n".join(faults))
    computed = sorted((computed & set(weights)) - set(seen))
    with open(WEIGHTS + ".new", "w", encoding="utf-8") as fh:
        fh.write("# tools/suite_weights.tsv: module, seconds on GitHub's 2-CPU runner. Written by `road/suite.py weights`\n"
                 "# from the ROAD-SECONDS lines of suite runs; never edited by hand. Read by road/suite.py's deal.\n")
        if any(u != unit_module(u) for u in weights):
            fh.write("# A row `module.Class[.test_method]` declares a part of a split module, `module:remaining` is its rest.\n")
        if HELPER in weights:
            fh.write(f"# The row `{HELPER}` is what the first start of the test database costs a process; no other row holds it.\n")
        for m in sorted({unit_module(u) for u in computed}):
            fh.write(COMPUTED + " ".join(u for u in computed if unit_module(u) == m) + "\n")
        for m in sorted(weights, key=lambda m: (-weights[m], m)):
            fh.write(f"{m}\t{weights[m]:.1f}\n")
    os.replace(WEIGHTS + ".new", WEIGHTS)
    modules = [m for m in weights if m == unit_module(m) and m != HELPER]
    print(f"suite: {len(modules)} modules, {sum(weights[m] for m in modules):.0f} s in all, {len(splits)} of them split; "
          f"{len(seen)} measured in this call")
    return 0


def read_logs(files):
    """-> {unit: [seconds, ...]} from runs' output, without what a unit paid for a start of the database; the same for the
    measurements that do not say what that was; and the seconds of each process's first start."""
    seen, blind, firsts = {}, {}, []
    for path in files:
        with open(path, encoding="utf-8", errors="replace") as fh:
            last = None  # the measurement on the line before
            for line in fh:
                if MARK + "\t" in line:
                    unit, seconds = line[line.index(MARK):].rstrip("\n").split("\t")[1:3]
                    last = blind.setdefault(unit, [])
                    last.append(float(seconds))
                    continue
                if START_MARK + "\t" in line and last:
                    told, first, again = line[line.index(START_MARK):].rstrip("\n").split("\t")[1:4]
                    if told == unit:
                        seen.setdefault(unit, []).append(max(last.pop() - float(first) - float(again), 0.0))
                        firsts += [float(first)] if float(first) else []
                last = None
    return seen, {u: v for u, v in blind.items() if v}, firsts


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("verb", choices=("list", "run", "fixed", "image", "pull", "weights"))
    ap.add_argument("--tree"); ap.add_argument("--job"); ap.add_argument("--no-database", action="store_true")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--receipt-dir", help="new directory for outer unittest failure receipts (run only)")
    ap.add_argument("--split", action="append", default=[], metavar="PART=SECONDS",
                    help="weights: declare module.Class or module.Class.test_method a unit, with computed seconds")
    ap.add_argument("--whole", action="append", default=[], metavar="MODULE-OR-PART",
                    help="weights: end a module's split, or one part of it")
    ap.add_argument("--fail-early", action="store_true",
                    help="shortest module first, and end the job at its first red one (run only)")
    ap.add_argument("files", nargs="*")
    a = ap.parse_args(argv)
    if a.receipt_dir is not None and a.verb != "run":
        ap.error("--receipt-dir is for run")
    if a.fail_early and (a.verb != "run" or a.receipt_dir is not None):
        ap.error("--fail-early is for run, without --receipt-dir")
    if a.verb == "weights":
        return cmd_weights(a.tree, a.files, a.split, a.whole)
    if not a.tree:
        ap.error("--tree is needed")
    if a.verb == "run":
        if a.workers < 1 or a.workers > MAX_WORKERS:
            ap.error(f"--workers must be between 1 and {MAX_WORKERS}")
        if a.fail_early:  # its workers are in process groups of their own: a SIGTERM sent to this one ends them too
            signal.signal(signal.SIGTERM, lambda *_: sys.exit(128 + signal.SIGTERM))
        return cmd_run(a.tree, a.job or "1/1", a.workers, a.receipt_dir, a.fail_early)
    if a.verb == "image":
        print(image(a.tree))
        return 0
    if a.verb == "pull":
        return cmd_pull(a.tree)
    if a.verb == "fixed":
        return cmd_fixed(a.tree)
    modules = no_database(a.tree) if a.no_database else discover(a.tree)
    if a.job:
        k, n = job(a.job)
        modules = deal(modules, read_weights(), n)[k - 1]
    print("\n".join(modules))
    return 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["_run"]:
        sys.exit(_run_worker(sys.argv[2:]))
    sys.exit(main())
