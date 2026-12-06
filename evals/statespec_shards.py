#!/usr/bin/env python3
"""statespec_shards.py — the state-spec suite, run as N sharded processes.

Each worker process owns a separate container and port. A database test
class gets a fresh database, so the result does not depend on which tests
ran before it. The original implementation read the former E8.8's
"exactly one process builds and tests at a time" as database isolation per
worker rather than as a limit on the number of workers in a suite.

Under current 3_Engineering.md, section 3, the heavy suite runs in CI.
Section 2, wall 10, limits cleanup to this runner's own processes and
resources.

WHY IT EXISTS (the founder's ruled lever 2, 2026-08-11): the suite's ~19
minutes is not its assertions. 56 of its modules stand up a PRISTINE
container and apply 88 migrations before their first assert — 64 `start_db()`
call sites in all, because several modules build one per TestCase — at
roughly 20 seconds each, one after another after another. That is the
overwhelming majority of the wall clock, it was embarrassingly parallel, and
it was serialized by exactly two constants in
`packages/spine/tests/db_util.py`.

WORKERS ARE NUMBERED FROM 1. Worker 0 is the legacy identity
(`spine-intake-test-pg` on 5501) and is deliberately left free, so a hand-run
`python3 -m unittest discover -s packages/spine/tests -t .` on the same
machine cannot collide with a shard run — and so the un-sharded path stays
byte-for-byte what it always was.

**WHOSE NUMBERS THOSE ARE.** 19 min → ~5 min was measured on the founder's
10-core machine, where `min(6, cpus - 2)` gives 6 workers (1021s serial
control vs 291s at N=6, identical 968 tests). A GitHub `ubuntu-latest`
runner has 4 vCPUs, so the same formula gives **2 shards** there — expect
roughly half the serial wall on CI, never five minutes. Memory is why the
default is capped at 6 rather than the core count: a fresh container idles
around 38 MiB, settles near 80 MiB once the 88 migrations are in, and PEAKS
at ~179 MiB while they apply (measured live here 2026-08-11 by `docker
stats`, 1s sampling; the reviewing lens measured ~129 MiB on the same shape —
the peak depends on when the sampler catches the migration, so read it as
150-180 MiB, not a constant). Six workers migrating at once is therefore
about 1 GiB of postgres before the suite's own processes.

ONE SHARDED RUN AT A TIME, BY FILE LOCK. `start_db()` opens with an
unconditional `docker rm -f`, so two concurrent sharded runs on one machine
would eat each other's databases mid-test and report the wreckage as test
failures. The runner holds an exclusive `flock` on SPINE_SHARD_LOCK for the
run's duration; a second sharded run REFUSES LOUDLY, naming the holder's
pid, rather than blocking — a gate that silently waits looks exactly like a
gate that is slow. **HONEST RESIDUAL:** a hand-run single worker
(`SPINE_TEST_WORKER=3 python3 -m unittest ...`, the door-lens pattern) stays
OUTSIDE this lock by convention, and nothing stops two hand-runs from
choosing the same N and destroying each other. The lock guards this runner
against ITSELF; it is not a machine-wide mutex on the container names.

**AND THE RESIDUAL THAT WALKED IN WHILE THIS WAS BEING WRITTEN — MEASURED,
NOT IMAGINED.** A lock binds only the runs that GO THROUGH IT. On
2026-08-11 a second worktree sitting at the pre-lock commit ran ITS copy of
this runner concurrently: its `start_db()` removed this run's
`spine-intake-test-pg-1` mid-test, shard 1 died on a docker name conflict,
and the gate read RED with three errors that were not test failures. That
is this paragraph's own failure mode, arriving unbidden, the same day the
reviewing lens predicted it. No file lock can bind a copy of the file
that predates the lock; until every worktree carries this version, the
guard is a human knowing not to run two gates at once on one machine.

WHAT A SIGNAL CAN AND CANNOT SAVE. Each shard child starts in its own
session (its own process group), and the runner kills those groups and
sweeps the containers on SIGTERM/SIGINT — so a Ctrl-C, or a cap that TERMs,
cannot leave six unittest processes and six postgres containers behind.
**MEASURED, and the hole is real:** `run_evals.py` enforces its 1800s cap
with `subprocess.run(timeout=...)`, whose timeout path calls
`process.kill()` — SIGKILL, which no handler may catch. At tip a SIGKILLed
runner left its shard child alive (measured live: the child outlived its
parent). That path still orphans children after this change; what limits the
damage is that container names are STABLE, so the next run's `start_db()`
(`docker rm -f CONTAINER`) and this runner's own sweep reclaim them by name.
Curing the SIGKILL path means teaching `run_evals` to TERM before it KILLs,
and that file is a check path under 3_Engineering.md, sections 2 and 3.

Knobs:
  SPINE_SHARDS      worker count (default: min(6, cpus - 2), at least 1;
                    clamped to min(modules, 16), with a note on stderr)
  SPINE_TESTS_ROOT  import root to run from (default: this repo)
  SPINE_SHARD_LOCK  the one-run-at-a-time lock (default /tmp/spine-shard-gate.lock)
  SPINE_SHARD_INDEX run ONLY shard K (1-based) of the SPINE_SHARDS-wide
                    partition, in this process. The knob the CI matrix
                    drives; unset, every shard runs here as before.
  SPINE_TEST_RECEIPT_DIR
                    new directory for the optional outer unittest receipts.
                    Each started shard uses its own index in the filename.
                    Ordinary runner output and the oracle deadline still apply.
"""
from __future__ import annotations

import argparse
import ast
import fcntl
import math
import os
import pathlib
import re
import signal
import statistics
import subprocess
import sys
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack

REPO = pathlib.Path(__file__).resolve().parents[1]
#: `.resolve()` on BOTH sides or `REAL_SUITE` below is a spelling test, not
#: an identity test: REPO is resolved, so an unresolved SPINE_TESTS_ROOT
#: naming the same directory through a symlink (macOS `/var` →
#: `/private/var` is the one that caught this) would compare unequal and
#: quietly turn the lock, the sweep and the weights guard OFF for a real run.
ROOT = pathlib.Path(os.environ.get("SPINE_TESTS_ROOT", REPO)).resolve()
TESTS = ROOT / "packages" / "spine" / "tests"
PKG = "packages.spine.tests"
LOCK = pathlib.Path(os.environ.get("SPINE_SHARD_LOCK",
                                  "/tmp/spine-shard-gate.lock"))

#: **AM I THE REAL GATE?** Three behaviours hang on this one question — the
#: container sweep, the concurrency lock, and the weights guard — and all
#: three are wrong for a scratch-root run, which builds no container, owns no
#: lock and has no measured modules. The witnesses in `test_gate_shards.py`
#: spawn scratch-root runs FROM INSIDE A SHARD, so this predicate is what
#: stops a witness wrecking the run that is witnessing it.
REAL_SUITE = ROOT == REPO

#: A hard ceiling on workers. Each one is a postgres container, not a
#: thread; past this the machine starts swapping and the "faster" gate gets
#: slower and flakier — a failure that reads like a bad test.
MAX_SHARDS = 16

#: **`test*.py`, NOT `test_*.py`.** That is `unittest discover`'s OWN default
#: pattern, and the one-character gap `test_suite_integrity.py` was written
#: about: a `testfoo.py` is RUN by discovery and MISSED by the narrower
#: spelling. This runner REPLACES discovery, so anything narrower here would
#: silently drop a module out of the gate — the exact failure that file exists
#: to make impossible.
GLOB = "test*.py"

#: **THE DEAL IS BY MEASURED SECONDS (#856):** each module's seconds on
#: GitHub's runner, as `road/suite.py weights` writes them from the suite's
#: own timed runs — the file the suite's eight jobs are already dealt by.
#: Longest first, each to the lightest shard so far, so the slow modules land
#: on DIFFERENT workers instead of stacking behind one another. Until #856
#: the deal was five hand-named HEAVY modules (largest FILE first) and then
#: every other module by NAME, round-robin; on the hosted run of 24 November
#: that gave shards of 553/673/987/1586/1054/847 s under the 1800 s cap, and
#: every new module shifted every module after it in the alphabet.
#:
#: **MEASURED BEFORE #856 — and it corrected the assumption the HEAVY list
#: was built on.** At six workers on the founder's machine the wall was NOT
#: set by the slowest single module. It was set by a worker's share of the
#: 64 container builds — about 11 modules at ~20s of setup apiece — so the
#: floor was roughly (64 × 20s) / N, not the length of `test_pipeline`. That
#: made more workers or fewer rebuilds the way to go faster there; on the
#: hosted legs of 24 November the slowest shard was 1.7 times the even one,
#: so the deal itself now decides how near a leg runs to the cap. File size
#: was only a proxy for cost; the honest weight was named here as each
#: module's `start_db()` count and "left for the founder to rule on rather
#: than swapped in silently". The measured seconds are brought to him for
#: exactly that ruling (#856), and this deal lands only with his approval.
#:
#: Read here, in a few lines, rather than imported from `road/suite.py`: the
#: oracle stays a standard-library program that loads none of the road's
#: code, and it reads the file STRICTLY (see `read_weights`).
WEIGHTS = REPO / "road" / "suite_weights.tsv"

_RAN = re.compile(r"^Ran (\d+) tests? in ", re.M)

#: Live children, by pid. Each is a session leader, so pid == process-group
#: id and one `killpg` takes its whole tree (unittest, psql, docker CLI).
_CHILD_PIDS: set[int] = set()
#: Worker numbers this run started — i.e. whose container may exist. Never
#: shrinks: the sweep must still name a worker whose process has exited.
_STARTED: set[int] = set()
#: The flock's open file, held for the process's life. The lock dies with
#: the process, however it dies — which is the only cleanup guarantee that
#: survives SIGKILL.
_LOCK_FH = None


def _init_runnables(tree: ast.AST) -> list[str]:
    """Names a tests-package `__init__.py` would put in front of the loader:
    a `def load_tests`/`def test_*` (a `class T(TestCase): def test_x` among
    them — the walk descends into the ClassDef), OR a `load_tests` bound by
    ASSIGNMENT rather than `def`.

    **THE ASSIGNMENT FORM — the cheap half of the runtime axis.** A
    `load_tests = <callable>` (or annotated `load_tests: X = <callable>`)
    binds the SAME package hook a `def load_tests` binds — unittest honours
    the name however it was bound, and `discover` RUNS it identically — so a
    def-only walk was a false pass over it. `setattr(cls, "test_x", fn)` and
    `type("D", (TestCase,), {...})` bind a runnable at RUNTIME; no source
    analysis will ever see it — the DISCLOSED ceiling, not a half-guard (the
    same runtime-binding hole `_scan` in test_suite_integrity discloses). The
    natural shapes and the load_tests assignment are caught; a 0-byte
    __init__ has none of these.
    """
    names = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and (
                node.name == "load_tests" or node.name.startswith("test_")):
            names.append(node.name)
        elif isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "load_tests"
                for t in node.targets):
            names.append("load_tests")
        elif isinstance(node, ast.AnnAssign) and isinstance(
                node.target, ast.Name) and node.target.id == "load_tests":
            names.append("load_tests")
    return sorted(names)


def discover() -> list[str]:
    """Every module the suite would run, by module name.

    AST-parsed before a single container is built: a module that no longer
    parses is otherwise an import error fifteen seconds into a worker, and a
    syntax error should cost nothing.

    **AND IT REFUSES A SUBPACKAGE RATHER THAN WALKING PAST ONE.** This glob
    does not recurse; `unittest discover -t .` DOES, into any directory
    carrying an `__init__.py` (3.11 dropped namespace-package discovery, so
    that file is exactly the recursion condition). A test module under
    `tests/foo/` would therefore be RUN by the legacy path and INVISIBLE
    here — and `check_complete` could never catch it, because it compares
    this discovery against a partition OF this discovery: a blind spot
    auditing itself. Measured at tip, 30 seconds: a failing test in a
    scratch subpackage read RED under `unittest discover` and GREEN under
    this runner, exit 0.

    There is no such subpackage today (`golden/` holds fixtures and no
    `__init__.py`), so the honest minimum is a LOUD STOP, not dotted-name
    plumbing for a shape that does not exist. Whoever adds the first one is
    told at the door, before any container builds, that this runner must
    learn dotted module names first.

    **AND THE SECOND DIVERGENCE AXIS, ONE DIRECTION OVER: the tests
    package's OWN `__init__.py`.** A TestCase — or a `load_tests` hook — in
    `packages/spine/tests/__init__.py` ITSELF is RUN by `unittest discover`
    (it imports the start package and honours its load_tests) and INVISIBLE
    to this flat glob, which never names `__init__` as a module. It is the
    same blind spot as the subpackage, one axis over, and `check_complete`
    is as blind to it as to the first — both compare this discovery to a
    partition OF this discovery. Same cure: a LOUD STOP, because the file is
    0 bytes today and dotted-name plumbing for a hook nobody has written is
    the wrong shape. The check below refuses the moment it is non-trivial.
    """
    if subpkgs := sorted(p.parent.name for p in TESTS.glob("*/__init__.py")):
        raise SystemExit(
            f"statespec-shards: ✗ REFUSING TO RUN — test SUBPACKAGE(S) "
            f"{subpkgs} under {TESTS}. `unittest discover` recurses into a "
            "directory with an `__init__.py`; this runner's flat glob does "
            "not, so those tests would be silently missing from the gate "
            "while it printed GREEN. Teach discover() and partition() dotted "
            "module names before adding one.")
    init = TESTS / "__init__.py"
    if init.exists() and (runnable := _init_runnables(
            ast.parse(init.read_text(encoding="utf-8"), filename=str(init)))):
        raise SystemExit(
            f"statespec-shards: ✗ REFUSING TO RUN — the package __init__ "
            f"{init} is NON-TRIVIAL ({runnable}). `unittest discover -t .` "
            "RUNS a TestCase or a load_tests hook defined in the tests "
            "package's OWN __init__.py; this runner names modules by a flat "
            "glob and never loads the __init__ as a test module, so those "
            "tests would be MISSING from the gate while it printed GREEN — "
            "the SECOND divergence axis, and check_complete is as blind to it "
            "as to the first. Move them into a test*.py module (measured "
            "2026-08-12: a failing TestCase in __init__.py reads RED under "
            "`unittest discover` and GREEN here at tip).")
    modules = []
    for path in sorted(TESTS.glob(GLOB)):
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        modules.append(path.stem)
    return modules


def read_weights(path: pathlib.Path = WEIGHTS) -> dict[str, float]:
    """module → seconds, from the file `road/suite.py weights` writes — or a
    REFUSAL that names the file, the line and the fault.

    **REFUSE, NOT FALL BACK.** A weights file that cannot be read leaves the
    deal without its ground truth, and this runner's answer to a deal hint
    that rots was already a refusal (the HEAVY guard, which this replaces). A
    fallback's warning would be silent where it matters: `run_evals` prints a
    gate's output only when the gate FAILS, so a passing leg on a changed
    deal reads exactly like a passing leg on the right one. And the refusal
    stops only the change that broke the file: it is tracked in this same
    tree, and `road/suite.py` cannot read a missing or misshapen one either.

    STRICT, because a row that parses as garbage still deals: a NaN sorts
    differently on every comparison, a negative weight pulls modules onto one
    shard, a module named twice has two weights. Blank lines and `#` lines
    are skipped; a module the tree no longer has is kept here and simply
    never dealt.

    **A ROW ENDS WHERE `road/suite.py` ENDS IT.** Both read the file in text
    mode, where a carriage return (alone or before a line feed) ends a line,
    and both split at the line feed and nowhere else. `str.splitlines` would
    also split at U+2028, `\\x1c` and their kin, making two rows of what
    `road/suite.py` reads as one misshapen row; such a row is refused here.
    """
    def refuse(why: str):
        raise SystemExit(
            f"statespec-shards: ✗ REFUSING TO RUN — the weights the shards "
            f"are dealt by, {path}, {why}. Without them every shard's length "
            "is a guess, and a guess can put the slow modules in one shard "
            "past the 1800 s cap with nothing wrong in the change. The file "
            "is written by `road/suite.py weights`, never by hand: restore it.")

    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        refuse(f"cannot be read ({type(error).__name__}: {error})")
    weights: dict[str, float] = {}
    for number, line in enumerate(text.split("\n"), 1):
        if not line.strip() or line.startswith("#"):
            continue
        fields = line.split("\t")
        try:
            seconds = float(fields[1]) if len(fields) == 2 else math.nan
        except ValueError:
            seconds = math.nan
        if not (fields[0].strip() and math.isfinite(seconds) and seconds >= 0):
            refuse(f"line {number} is not `module<TAB>seconds` with a "
                   f"finite, non-negative number of seconds: {line!r}")
        if fields[0] in weights:
            refuse(f"line {number} names {fields[0]} a second time")
        weights[fields[0]] = seconds
    if not weights:
        refuse("names no module at all")
    return weights


def weigh(modules: list[str], weights: dict[str, float]) -> dict[str, float]:
    """Each module's weight: its measured seconds, or — for a module the file
    does not name yet — the MEDIAN of the measured modules OF THIS TREE (a
    row for a module the tree no longer has moves nothing), taken by
    `statistics.median`: the mean of the two middle values on an even count.

    When NO module of the tree is measured (only a scratch root reaches this;
    the real gate refuses it), every module weighs the same, so the deal is
    by count: no shard holds more than one module more than another."""
    measured = [weights[m] for m in set(modules) if m in weights]
    middle = statistics.median(measured) if measured else 1.0
    return {m: weights.get(m, middle) for m in modules}


def partition(modules: list[str], n: int,
              weights: dict[str, float] | None = None) -> list[list[str]]:
    """Deterministic deal by measured seconds (`read_weights`, unless given):
    the measured modules longest first (name as the tie-break), then the
    unmeasured ones by name, each to the lightest shard so far; on a tie of
    loads, to the shard with FEWER modules, then the lower number. Each
    shard then runs its modules in name order, the
    order `unittest discover` uses, so the deal decides WHERE a module runs
    and never what runs before it beyond that order.

    Unmeasured modules come LAST so that a new one, unmeasured until the file
    is regenerated, moves no measured module: at most the unmeasured ones
    after it. A greedy deal keeps every shard within the even share plus the
    heaviest single module, and every shard that took an unmeasured module
    within one median of the lightest shard.

    **WHY THE COUNT BREAKS A LOAD TIE.** A module of 0.0 s (the file holds
    such rows) leaves its shard's load unchanged; broken by number alone,
    every zero-weight module after it returned to that same shard, and with
    fewer modules above zero than shards a shard was dealt NOTHING. A shard
    with no module is a leg that runs `python -m unittest` with nothing
    named: discovery of the whole tree under a verdict of "0 modules". With
    the count first, an empty shard (load 0, no module) is always the
    lightest, so while there are at least as many modules as shards — the
    clamp in `main` sees to that — every shard is dealt one. The count
    decides only an exact tie of loads; the arithmetic is unchanged.

    Deterministic on purpose — the same tree must produce the same shards on
    every run and on every machine, or a flake becomes unreproducible and a
    green run stops meaning the same thing twice. Hence the sorts on names,
    never on a set's order; the weights are parsed from the tree's own text,
    so every machine adds the same numbers in the same order.
    """
    if weights is None:
        weights = read_weights()
    each = weigh(modules, weights)
    measured = {m for m in modules if m in weights}
    order = (sorted(measured, key=lambda m: (-each[m], m))
             + sorted(set(modules) - measured))
    shards: list[list[str]] = [[] for _ in range(n)]
    load = [0.0] * n
    for module in order:
        k = min(range(n), key=lambda i: (load[i], len(shards[i]), i))
        shards[k].append(module)
        load[k] += each[module]
    return [sorted(shard) for shard in shards]


def check_complete(modules: list[str], shards: list[list[str]]) -> list[str]:
    """EVERY discovered module in EXACTLY ONE shard, or the runner refuses.

    A sharded gate that quietly drops a module reports precisely what a gate
    that ran everything reports: silence. Refusing to start is the only
    honest answer, because a partial run that prints GREEN is worse than no
    run at all.

    **ITS CEILING, NAMED:** "discovered" here means THIS FILE's discovery.
    A module neither side can see is invisible to both — which is why the
    traversal itself is guarded in `discover()`, not audited here.
    """
    assigned = [m for shard in shards for m in shard]
    problems = []
    if missing := sorted(set(modules) - set(assigned)):
        problems.append(f"discovered but assigned to NO shard: {missing}")
    if dupes := sorted({m for m in assigned if assigned.count(m) > 1}):
        problems.append(f"assigned to MORE THAN ONE shard: {dupes}")
    if extra := sorted(set(assigned) - set(modules)):
        problems.append(f"assigned but NOT discovered: {extra}")
    return problems


def take_the_lock() -> None:
    """ONE sharded run at a time, or a REFUSAL that names the holder.

    Not a queue: the second run does not wait, it stops and says whose pid
    to look for. Blocking would make a wrecked machine look like a slow one,
    and the honest thing to tell a human is which process to go and find.

    **LOCK-PATH RESIDUALS, NAMED NOT FIXED — the threat model is a dev box
    and a CI runner, not a shared multi-user host.** The default lives at a
    FIXED /tmp path in a world-writable directory; `open(LOCK, "a+")`
    FOLLOWS a symlink planted at that path; and a lockfile PRE-CREATED by a
    FOREIGN OWNER is opened as-is (we would flock it and write our pid into
    someone else's file, or fail on its permissions). Hardening — a per-user
    runtime dir, `O_NOFOLLOW`, an owner check — is real but disproportionate
    here, and SPINE_SHARD_LOCK already lets a caller move the lock somewhere
    private if the host is actually hostile.
    """
    global _LOCK_FH
    fh = open(LOCK, "a+")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.seek(0)
        holder = fh.read().strip() or "unknown"
        raise SystemExit(
            f"statespec-shards: ✗ REFUSING TO RUN — another sharded run "
            f"holds {LOCK} (pid {holder}). Both runs share the container "
            "names and `start_db()` opens with `docker rm -f`, so the second "
            "would destroy the first's databases mid-test and report it as "
            "test failures. Wait for it to finish, or run a single worker by "
            "hand with SPINE_TEST_WORKER=N — hand-runs stay outside this "
            "lock by convention.")
    fh.seek(0)
    fh.truncate()
    fh.write(f"{os.getpid()}\n")
    fh.flush()
    _LOCK_FH = fh


def run_shard(worker: int, modules: list[str], receipt_dir: pathlib.Path | object | None = None):
    """One worker: its own process, its own container, its own port — and
    its own SESSION, so `killpg` reaches everything it spawned (unittest,
    psql, the docker CLI) and not only its first child.

    **NEVER FOR NO MODULE.** `python -m unittest` with no module named runs
    DISCOVERY from `ROOT` — the whole tree — so an empty list is refused here,
    whoever the caller, before any process starts."""
    if not modules:
        raise SystemExit(
            f"statespec-shards: ✗ REFUSING TO RUN — shard {worker} was handed "
            "no module, and `python -m unittest` with no module named runs "
            "every test of the tree. The deal must give every shard a module.")
    env = dict(os.environ, SPINE_TEST_WORKER=str(worker))
    started = time.monotonic()
    names = [f"{PKG}.{m}" for m in modules]
    command = [sys.executable, "-m", "unittest", *names]
    with ExitStack() as resources:
        pinned = None
        receipt_leaf = None
        receipt_identity = None
        if receipt_dir is not None:
            from road import unittest_receipt

            env.pop("SPINE_TEST_RECEIPT_DIR", None)
            if isinstance(receipt_dir, unittest_receipt.PinnedDirectory):
                pinned = receipt_dir
            else:
                pinned = resources.enter_context(unittest_receipt.pin_directory(receipt_dir))
            receipt_leaf = f"worker-{worker}.jsonl"
            receipt = pinned.path / receipt_leaf
            receipt_identity = unittest_receipt.begin(
                receipt_leaf, worker, names, dir_fd=pinned.dir_fd,
            )
            command = unittest_receipt.command(receipt, names)
        proc = subprocess.Popen(
            command, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, start_new_session=True)
        _STARTED.add(worker)
        _CHILD_PIDS.add(proc.pid)          # session leader ⇒ pgid == pid
        try:
            out, err = proc.communicate()
        finally:
            _CHILD_PIDS.discard(proc.pid)
        seconds = time.monotonic() - started
        if pinned is None:
            count = sum(int(m) for m in _RAN.findall(out + err))
            returncode = proc.returncode
        else:
            receipt_errors = []
            count = unittest_receipt.finish(
                receipt_leaf, proc.returncode, report_error=receipt_errors.append,
                dir_fd=pinned.dir_fd, expected_identity=receipt_identity, pinned_dir=pinned,
            )
            out, err = "", ""
            returncode = proc.returncode
            if receipt_errors:
                returncode = returncode or 1
                err = "\n".join(receipt_errors)
            else:
                try:
                    pinned.verify()
                    result_count = 0
                    exit_count = 0
                    result_ok = False
                    saw_failure = False
                    with unittest_receipt.open_regular(
                        receipt_leaf, "rb", dir_fd=pinned.dir_fd, expected_identity=receipt_identity,
                    ) as stream:
                        for raw_line in stream:
                            if not raw_line.endswith(b"\n"):
                                receipt_errors.append("ERROR: malformed receipt record")
                                break
                            row = unittest_receipt._parse_event(raw_line)
                            if row is None:
                                receipt_errors.append("ERROR: malformed receipt record")
                                break
                            kind = row["event"]
                            if kind == "failure":
                                saw_failure = True
                            elif kind == "result":
                                result_count += 1
                                result_ok = row["success"] and row["tests"] > 0
                            elif kind == "exit":
                                exit_count += 1
                        if receipt_errors:
                            returncode = returncode or 1
                            err = "\n".join(receipt_errors)
                        elif (returncode != 0 or result_count != 1 or exit_count != 1
                              or not result_ok or saw_failure or count <= 0):
                            returncode = returncode or 1
                            stream.seek(0)
                            tail = deque(unittest_receipt.log_lines(stream, failures_only=True), maxlen=25)
                            if tail:
                                err = "\n".join(tail)
                            elif result_count == 0:
                                err = "No outer result was recorded before the worker exited."
                            elif result_count > 1 or exit_count != 1:
                                err = "ERROR: malformed receipt record"
                            elif count <= 0:
                                err = "No tests were recorded before the worker exited."
                            else:
                                err = "No outer failure was recorded before the worker exited."
                except (OSError, ValueError):
                    returncode = returncode or 1
                    err = "ERROR: receipt rejected (not a regular file or unreadable)"
        done = subprocess.CompletedProcess(proc.args, returncode, out, err)
        return worker, modules, done, seconds, count


def sweep() -> None:
    """Remove the containers THIS run's workers own.

    **THE SUITE HAS 64 `start_db()` CALL SITES AND 29 `stop_db()` ONES** —
    35 classes never stop the container they started. Under ONE container
    name that leaked exactly one, and the next run's `docker rm -f` ate it.
    Under N workers it leaks N, every run, and they sit there holding memory
    and a port until something removes them (measured: four survivors after
    a GREEN run). Sweeping the workers THIS runner owns is safe — the flock
    above means no other sharded run can be holding these names. Worker 0,
    the hand-run legacy container, is never named here and never touched.

    **ONLY AFTER THE REAL SUITE.** A scratch-root run builds no container,
    so it has nothing to clean — and the witness in `test_gate_shards.py`
    spawns exactly such a run FROM INSIDE A SHARD. Unguarded, that nested
    run would delete `spine-intake-test-pg-1` while shard 1 was still using
    it: a green suite made red by its own witness. That witness now stands
    permanently, against a decoy `docker` on PATH.

    **`-v` ADDED 2026-08-19** by the founder's written amendment (v1.21).
    `docker rm -f` DETACHES a container's anonymous volume and leaves it, so
    the same argument the docstring above makes about containers was true one
    layer down and unswept: each shard's PostgreSQL data directory outlived
    its container, ~4 per green run. `-v` removes only the anonymous volumes
    of the containers being removed, and this call names only the workers THIS
    run started — never worker 0 — so `-v` inherits both guards unchanged and
    reaches nothing the sweep was not already removing. `db_util._RM` has
    carried `-v` since it was written; this is the sibling that did not.
    """
    if REAL_SUITE and _STARTED:
        subprocess.run(["docker", "rm", "-f", "-v",
                        *(f"spine-intake-test-pg-{w}" for w in sorted(_STARTED))],
                       capture_output=True)


def _die(signum, _frame) -> None:
    """SIGTERM/SIGINT: kill the shard groups, sweep, then leave loudly.

    The children are in their OWN sessions, so a Ctrl-C at the terminal
    reaches only this process; forwarding is not politeness here, it is the
    only thing standing between a cancelled run and six orphaned unittest
    processes still holding ports and containers.
    """
    for pid in sorted(_CHILD_PIDS):
        try:
            os.killpg(pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
    sweep()
    raise SystemExit(f"statespec-shards: ✗ signal {signum} — killed "
                     f"{len(_STARTED)} shard group(s) and swept their "
                     "containers")


def main(argv=None) -> int:
    """Run the suite using only arguments supplied by the caller."""
    # Argparse normally reads sys.argv to infer prog, even with explicit args.
    parser = argparse.ArgumentParser(
        prog=None if __name__ == "__main__" else pathlib.Path(__file__).name,
        description="Run the state-spec suite in sharded processes.",
        epilog="Environment: SPINE_SHARDS, SPINE_TESTS_ROOT, SPINE_SHARD_LOCK, SPINE_SHARD_INDEX, SPINE_TEST_RECEIPT_DIR.",
        add_help=False, allow_abbrev=False,
    )
    parser.add_argument("-h", "--help", action="store_true",
                        help="show this help message and exit")
    if parser.parse_args(() if argv is None else argv).help:
        parser.print_help()
        return 0

    started_at = int(time.time())
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, _die)

    modules = discover()
    # **LOST WEIGHTS FAIL NOTHING — the slow modules just stop being spread,
    # and the shard ceiling rises with nobody told.** Until #856 the hint was
    # the HEAVY list, refused here when it named a module the suite had
    # lost; its other direction (a NEW slow module nobody added) was silent.
    # The measured seconds are the ground truth that list lacked, brought for
    # the founder's ruling; a weights file that cannot be read refuses in
    # `read_weights`, and one that names NONE of the suite's modules would
    # deal them all at one weight — the alphabet again — so the real gate
    # refuses that too. A module the file does not name yet takes the median
    # and is counted in the line below; that is the file growing stale, not
    # lost, and the suite's own runs are what regenerate it.
    weights = read_weights()
    measured = [m for m in modules if m in weights]
    if REAL_SUITE and not measured:
        raise SystemExit(
            f"statespec-shards: ✗ REFUSING TO RUN — the weights {WEIGHTS} "
            f"name none of the suite's {len(modules)} modules, so every "
            "module would be dealt at one weight: the alphabetical deal "
            "again, with nobody told. Regenerate the file with "
            "`road/suite.py weights` from a suite run of this tree.")

    requested = os.environ.get("SPINE_SHARDS")
    n = int(requested) if requested else min(6, (os.cpu_count() or 3) - 2)
    n = max(1, min(n, len(modules), MAX_SHARDS))
    if requested and n != int(requested):
        print(f"statespec-shards: SPINE_SHARDS={requested} clamped to {n} "
              f"({len(modules)} modules, hard cap {MAX_SHARDS} — a worker is "
              "a postgres container, not a thread)", file=sys.stderr)

    shards = partition(modules, n, weights)
    if problems := check_complete(modules, shards):
        print("statespec-shards: ✗ REFUSING TO RUN — the partition is not "
              "the suite:")
        for problem in problems:
            print(f"    {problem}")
        return 2

    # **ONE SHARD PER PROCESS — the knob the CI matrix drives** (the founder's
    # ruling 2026-08-19, `1_Truth/decisions/2026-08-19-amendment-2-the-gate-
    # runs-its-shards-in-parallel.md`: *matrix the shards as parallel CI
    # jobs*). The partition is computed WHOLE above and `check_complete`
    # audits it WHOLE first, so a matrix job runs a slice of THIS runner's
    # partition — not a second scheme that could quietly disagree with it.
    # Worker numbering is the slice's own index, so container names and ports
    # are exactly what an unsliced run would use.
    #
    # **A SLICE MUST NEVER PRINT THE SUITE'S VERDICT.** A job that ran 16 of
    # 93 modules and printed `GREEN · 93 modules` would be this campaign's
    # most-hunted defect — a proof quietly about something other than what it
    # claims — reintroduced BY the cure for it. So the scope is named in the
    # verdict below, and the SUITE's green is the aggregating job's, never any
    # single shard's.
    only = os.environ.get("SPINE_SHARD_INDEX")
    if only:
        try:
            k = int(only)
        except ValueError:
            raise SystemExit(
                f"statespec-shards: ✗ SPINE_SHARD_INDEX={only!r} is not an "
                "integer. It is a 1-based shard NUMBER, not a count — the "
                "count is SPINE_SHARDS.")
        # An index outside the partition would run NOTHING and exit 0:
        # silence that reads exactly like a pass, which is the one failure
        # this runner refuses everywhere else too.
        if not 1 <= k <= n:
            raise SystemExit(
                f"statespec-shards: ✗ SPINE_SHARD_INDEX={k} is outside "
                f"1..{n}. A matrix job asking for a shard this partition does "
                "not have would run no tests and report success. Set "
                "SPINE_SHARDS to the matrix's own size.")
        chosen = [(k, shards[k - 1])]
    else:
        chosen = list(enumerate(shards, 1))

    # **A SHARD DEALT NOTHING NEVER STARTS — in ANY leg, before the lock.**
    # Audited on the WHOLE partition, like `check_complete` above, so the
    # single-leg path and the all-shards path meet the same refusal, and so
    # every leg of a matrix agrees. `partition` deals every shard a module
    # while there are modules enough; this stands behind it.
    if empty := [k for k, shard in enumerate(shards, 1) if not shard]:
        which = (f"shard {empty[0]} of {n} was" if len(empty) == 1 else
                 f"shards {', '.join(map(str, empty))} of {n} were")
        raise SystemExit(
            f"statespec-shards: ✗ REFUSING TO RUN — {which} dealt no module "
            f"({len(modules)} modules across {n} shards). A leg with no module "
            "would run `python -m unittest` with nothing named, which is the "
            "whole tree under a verdict of no modules. Look at the weights "
            f"the deal stands on, {WEIGHTS}.")

    if REAL_SUITE:
        take_the_lock()

    with ExitStack() as resources:
        pinned_receipts = None
        if directory := os.environ.get("SPINE_TEST_RECEIPT_DIR"):
            receipt_path = pathlib.Path(os.path.abspath(directory))
            sys.path.insert(0, str(REPO))
            from road import unittest_receipt

            lanes = [(worker, [f"{PKG}.{m}" for m in shard]) for worker, shard in chosen]
            pinned_receipts = resources.enter_context(unittest_receipt.prepare(receipt_path, lanes, started_at))

        print(f"statespec-shards: {len(modules)} modules across {n} workers "
              f"(containers spine-intake-test-pg-1..{n}, ports 5502..{5501 + n})")
        each = weigh(modules, weights)
        print(f"statespec-shards: dealt by measured seconds ({WEIGHTS.name}: "
              f"{len(measured)} of {len(modules)} modules measured, the other "
              f"{len(modules) - len(measured)} at their median) — the file's "
              f"seconds per shard "
              f"{'/'.join(f'{sum(each[m] for m in s):.0f}' for s in shards)}")
        if only:
            print(f"statespec-shards: RUNNING SHARD {chosen[0][0]} OF {n} ONLY "
                  f"({len(chosen[0][1])} modules) — this process's verdict covers "
                  "its own slice and NOTHING ELSE; the suite's verdict is the "
                  "aggregating job's")
        wall = time.monotonic()
        results = []
        # **THE SWEEP MUST RUN ON THE WAY OUT, HOWEVER WE LEAVE.** `_die` covers
        # SIGTERM/SIGINT, but a bare exception in the pool — a `future.result()`
        # re-raising a worker's crash, a bug in the summary below — would skip
        # the sweep and leak N containers, the exact resource it exists to
        # reclaim. A `finally` is the one path that covers the normal return,
        # the raise, and the signal's SystemExit alike (the last makes it an
        # idempotent second `docker rm -f`, which is harmless).
        try:
            with ThreadPoolExecutor(max_workers=len(chosen)) as pool:
                futures = [pool.submit(run_shard, worker, shard, pinned_receipts)
                           for worker, shard in chosen]
                for future in as_completed(futures):
                    worker, mods, proc, seconds, ran = future.result()
                    ok = proc.returncode == 0
                    print(f"• shard {worker}/{n}: {len(mods):>2} modules  "
                          f"{ran:>4} tests  {seconds:7.1f}s  "
                          f"{'✓' if ok else f'✗ FAIL (exit {proc.returncode})'}")
                    if not ok:
                        tail = (proc.stdout + proc.stderr).strip().splitlines()[-25:]
                        print("    " + "\n    ".join(tail))
                    results.append((worker, ran, seconds, ok))

            results.sort()
            total_tests = sum(r[1] for r in results)
            times = [r[2] for r in results]
            # A shard that ran NOTHING is a shard whose silence reads like a pass.
            ok = all(r[3] for r in results) and total_tests > 0
            scope = (f"SHARD {chosen[0][0]}/{n} ONLY · "
                     f"{len(chosen[0][1])} of {len(modules)} modules"
                     if only else f"{len(modules)} modules")
            print(f"statespec-shards: {'GREEN ✅' if ok else 'RED ❌'} · "
                  f"{scope} · {total_tests} tests · "
                  f"{n} shards · wall {time.monotonic() - wall:.1f}s · "
                  f"per-shard {'/'.join(f'{t:.1f}' for t in times)}s "
                  f"(slowest {max(times):.1f}s, idlest {min(times):.1f}s)")
            return 0 if ok else 1
        finally:
            sweep()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
