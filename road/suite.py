#!/usr/bin/env python3
"""road/suite.py: the Python suite as the road runs it: found by program, dealt by measured seconds, run in groups.

    suite.py list    --tree T [--no-database] [--job K/N]   the module names, one per line
    suite.py run     --tree T --job K/N [--workers W] [--receipt-dir DIR]   time every module, optionally record outer test failures
    suite.py run     --tree T --job K/N [--workers W] --fail-early          shortest module first, and end the job at its first red one
    suite.py fixed   --tree T                               the oracle's own rows that need a database, once
    suite.py image   --tree T                               the test database's image, as the test helper names it
    suite.py weights [--tree T] FILE...                     rewrite tools/suite_weights.tsv from runs' output

The modules are `packages/spine/tests/test*.py` of the tree under check (the flat glob the oracle's own runner
uses). A module has NO DATABASE when neither it nor any module of that folder it imports, at any remove, imports
`db_util`, the one helper that starts the test database. Nothing is listed by hand.

The deal: longest module first, each to the lightest group so far, by `tools/suite_weights.tsv` (module, seconds
on GitHub's runner). A module the file does not know is dealt after the others, to the lightest group.
`run` deals N x W groups and job K takes the K-th W of them, one process each, each with its own database
(SPINE_TEST_WORKER 1..W): the heaviest groups share a job, since a job lasts as long as its heaviest group.
W is given, never read from the machine, so every job of a run cuts the same deal.
In a multi-process matrix, the two-contact ladder may move from its measured module to a lighter job.
Any change to that module restores normal whole-module discovery until the split is qualified again.
Its two successive minute-long waits stay together; its sibling cadence runs with the other cases.
`run` prints one ROAD-SECONDS line per selection that ran to its end, with elapsed seconds and tests, and names the
others on one line: a job is green only when there are none. `weights` combines the two
parts of a split module when both are supplied and rewrites the per-module file from the saved output.
With --fail-early the deal is the same and each process runs its group shortest module first. The first red module
runs to its end; no other starts, and the job's other processes are stopped: each prints the failures it already has,
interrupts itself and its children, and is killed if it still runs after STOP_GRACE seconds.
A receipt uses a new directory with one metadata file per worker. The human log shows typed
outer test results and failure locations, and names interrupted tests on POSIX.
Raw test output stays out of the receipt and log.
On Linux `run` also prints one ROAD-CPU line: the machine's CPUs, how many of them the processes asked for on average
(all that were not idle), how many were idle with a disk wait open, and the share of the elapsed CPU time the kernel
counted. Well below 1, the host kept time it did not report: the tests asked for that too, and `busy` holds it. No
verdict and no deal reads the line.

`image`: a job that runs database tests pulls that image once before any test. One module
(`test_migration_release`) only inspects the image and fails when no earlier module of its job has pulled it.

The programs are main's; the tree under check is data to `list` and code only to the test processes `run` and
`fixed` start. Standard library only. The required suite and fixed jobs use the shipping runtimes."""
import argparse, ast, concurrent.futures, hashlib, json, math, os, re, runpy, select, shlex, signal, statistics
import subprocess, sys, threading, time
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
STAT = "/proc/stat"  # Linux's count of what the CPUs did since the machine started
SUITE_ROW = "spine-statespec"  # the oracle's row the suite's jobs replace
FAST_ROWS = ("canon-pins",)    # the oracle's rows road/check-fast runs
_RAN = re.compile(r"^Ran (\d+) tests? in ")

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
STOP_GRACE = 10  # seconds a stopped worker gets to remove its test database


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


def shortest_first(group, weights):
    """The order that shows a red soonest: the modules without a weight, then the others by ascending seconds."""
    known = {**weights, LADDER: LADDER_SECONDS, REMAINDER: weights.get(HANDOFF, 0) - LADDER_SECONDS}
    return sorted(group, key=lambda m: (m in known, known.get(m, 0), m))


def _selection_module(selection):
    return HANDOFF if selection in (LADDER, REMAINDER) else selection


def _clean_worker_sys_path():
    """Keep the checkout under test at sys.path[0] (as python -m unittest does) without exposing road/."""
    cwd = os.getcwd()
    cwd_real, here_real = os.path.realpath(cwd), os.path.realpath(HERE)
    if cwd_real != here_real:
        sys.path[:] = [p for p in sys.path if os.path.realpath(p) != here_real]
    if not sys.path or os.path.realpath(sys.path[0]) != cwd_real:
        sys.path.insert(0, cwd)


def _run_worker(names, *, remainder=False):
    """Run selected unittest targets in a worker process with optional receipt and per-target timing FD."""
    import unittest

    receipt_path = None
    active_fd = timing_fd = None
    args = list(names)
    if stop_at_red := args[:1] == ["--stop-at-red"]:
        args = args[1:]
    while len(args) >= 2 and args[0] in ("--receipt", "--active-test-fd", "--timing-fd"):
        flag, val = args[0], args[1]
        args = args[2:]
        if flag == "--receipt":
            receipt_path = val
        elif flag == "--active-test-fd":
            active_fd = int(val)
        else:
            timing_fd = int(val)

    class RemainderLoader(unittest.TestLoader):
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

    loader_base = RemainderLoader if remainder else unittest.TestLoader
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


def run_remaining(names):
    """Use unittest's full discovery in the test process, with only the separately scheduled case removed."""
    return _run_worker(names, remainder=True)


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


def run_group(tree, modules, worker=1, echo="", receipt_dir=None, stop=None):
    """One process runs the group. -> (exit code, tests run, {module: [seconds, tests]}, the lines that matter).
    Seconds: each module's own wall-clock duration (import, module/class fixtures, tests, and teardowns). A module
    that did not run to its end has none, and the exit code is then never 0.
    echo: what to print before each human log line, or None to print none.
    receipt_dir: a Path to the job's receipt directory.
    stop: the threading.Event that the processes of a --fail-early job share, set at the first red module."""
    env = dict(os.environ, SPINE_TEST_WORKER=str(worker), PYTHONUNBUFFERED="1")
    names = [f"{PKG}.{m}" for m in modules]
    receipt_modules = [f"{PKG}.{_selection_module(m)}" for m in modules]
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
            if REMAINDER in modules:
                activity = [] if active_fd is None else ["--active-test-fd", str(active_fd)]
                command = [sys.executable, "-c", unittest_receipt._BOOTSTRAP, os.path.abspath(__file__),
                           "_remaining", "--receipt", str(receipt), *activity, "--timing-fd", str(timing_fd), *args]
            else:
                command = unittest_receipt.command(receipt, args, active_fd=active_fd, timing_fd=timing_fd)
        else:
            mode = "_remaining" if REMAINDER in modules else "_run"
            early = [] if stop is None else ["--stop-at-red"]
            command = [sys.executable, os.path.abspath(__file__), mode, *early, "--timing-fd", str(timing_fd), *names]
        pass_fds = (timing_fd,) if active_fd is None else (active_fd, timing_fd)
        proc = subprocess.Popen(command, cwd=tree, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, errors="replace",
                                pass_fds=pass_fds, start_new_session=stop is not None)
        per, ran, kept = {}, 0, []
        by_name = {f"{PKG}.{m}": m for m in modules}
        stream = proc.stdout
        for line in stream if stop is None else _until_stopped(proc, stop):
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
        timing.seek(0)
        seen_bytes = 0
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
                if not (isinstance(entry, list) and len(entry) == 3
                        and isinstance(entry[0], str)
                        and (label := by_name.get(entry[0], entry[0])) in modules
                        and isinstance(entry[1], (int, float)) and not isinstance(entry[1], bool)
                        and type(entry[2]) is int and entry[2] >= 0):
                    continue
                dur = float(entry[1])
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError, RecursionError, OverflowError):
                continue
            if math.isfinite(dur) and dur >= 0:
                per[label] = [0.0 if dur == 0 else dur, entry[2]]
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
    if unfinished := [m for m in modules if m not in per]:
        kept.append(f"did not finish: {' '.join(unfinished)}")
        code = code or 1
    if stop is not None and (code != 0 or ran == 0):
        stop.set()
    return code, ran, per, kept


def cmd_run(tree, text, workers=1, receipt_dir=None, fail_early=False):
    if type(workers) is not int or workers < 1 or workers > MAX_WORKERS:
        raise ValueError(f"workers must be between 1 and {MAX_WORKERS}")
    if fail_early and receipt_dir is not None:
        raise ValueError("a receipt covers every module of its job: it does not go with fail_early")
    started_at = int(time.time())
    k, n = job(text)
    weights = read_weights()
    mine = [g for g in job_groups(discover(tree), weights, k, n, workers, tree=tree) if g]
    if fail_early:
        mine = [shortest_first(g, weights) for g in mine]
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
        before = cpu_ticks()
        started = time.monotonic()
        stop = threading.Event()
        with concurrent.futures.ThreadPoolExecutor(len(mine)) as pool:
            try:
                done = list(pool.map(
                    lambda wg: run_group(tree, wg[1], worker=wg[0], echo=f"[{wg[0]}] ", receipt_dir=pinned_receipts,
                                         stop=stop if fail_early else None),
                    enumerate(mine, 1),
                ))
            except BaseException:  # an interrupt too: leaving the pool waits for its workers to end
                stop.set()
                raise
    unfinished = []
    for g, (_code, _ran, per, _kept) in zip(mine, done):
        for m in g:
            if m in per:
                print(f"{MARK}\t{m}\t{per[m][0]:.1f}\t{per[m][1]}")
            else:
                unfinished.append(m)
    if unfinished:
        print(f"suite: job {k} of {n} did not finish: {' '.join(unfinished)}")
    ran = sum(d[1] for d in done)
    ok = all(d[0] == 0 and d[1] > 0 for d in done)  # a process that ran nothing must not read as a pass
    module_count = sum(m != LADDER for group in mine for m in group)  # the remainder owns its module count
    if used := cpu_use(before, cpu_ticks(), os.cpu_count(), time.monotonic() - started):
        print(f"ROAD-CPU job={k}/{n} processes={len(mine)} {used} seconds={time.monotonic() - started:.0f}")
    print(f"ROAD-SUITE job={k}/{n} processes={len(mine)} modules={module_count} tests={ran} "
          f"seconds={time.monotonic() - started:.0f} exits={','.join(str(d[0]) for d in done)} {'ok' if ok else 'FAIL'}",
          flush=True)
    return 0 if ok else 1


def cpu_ticks():
    """The first eight counts of the kernel's line for all CPUs together: user, nice, system, idle, iowait, irq, softirq,
    steal. The guest counts after them are already in user and nice. -> None when the line cannot be read so."""
    try:
        with open(STAT, encoding="ascii") as fh:
            name, *ticks = fh.readline().split()
        return [int(t) for t in ticks[:8]] if name == "cpu" and len(ticks) >= 8 else None
    except (OSError, ValueError):
        return None


def cpu_use(before, after, cpus, seconds):
    """What `cpus` CPUs did between two readings `seconds` apart, in CPUs. The kernel counts idle time by the clock and work
    by its ticks, so a host that keeps time without a word lowers the work it counts and not the idle time. So busy is
    every CPU that was not idle over the elapsed time: work done, and work that waited for the host, reported (steal) or
    not. -> None without two readings that count forward."""
    spent = [b - a for a, b in zip(before or [], after or [])]
    total = sum(spent)
    if not cpus or not total or min(spent) < 0 or seconds <= 0:
        return None
    idle, iowait = spent[3:5]
    each = seconds * os.sysconf("SC_CLK_TCK")  # the ticks one CPU has in that time
    return (f"cpus={cpus} busy={max(0, cpus - (idle + iowait) / each):.2f} iowait={iowait / each:.2f} "
            f"counted={total / each / cpus:.2f}")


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
        fh.write("# tools/suite_weights.tsv: module, seconds on GitHub's runner. Written by `road/suite.py weights`\n"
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
    ap.add_argument("--receipt-dir", help="new directory for outer unittest failure receipts (run only)")
    ap.add_argument("--fail-early", action="store_true",
                    help="shortest module first, and end the job at its first red one (run only)")
    ap.add_argument("files", nargs="*")
    a = ap.parse_args(argv)
    if a.receipt_dir is not None and a.verb != "run":
        ap.error("--receipt-dir is for run")
    if a.fail_early and (a.verb != "run" or a.receipt_dir is not None):
        ap.error("--fail-early is for run, without --receipt-dir")
    if a.verb == "weights":
        return cmd_weights(a.tree, a.files)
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
        sys.exit(_run_worker(sys.argv[2:], remainder=False))
    if sys.argv[1:2] == ["_remaining"]:
        sys.exit(run_remaining(sys.argv[2:]))
    else:
        sys.exit(main())
