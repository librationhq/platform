# THE SHARDED GATE MUST RUN EVERY MODULE, AND MUST STILL GO RED.
#
# Sharding is the one change to a test suite that can only ever make it
# look BETTER. A shard that silently drops a module runs faster and
# prints the same word. A runner that forgets to check its children's
# exit codes runs faster and prints the same word. Both failures are
# invisible in exactly the direction nobody audits, because the number
# that moved is the number everybody wanted to move.
#
# The ways the gate can misreport a result or damage a fixture each have a witness.
#   1. a module assigned to NO shard         → the runner must REFUSE
#   2. a failing test inside a shard         → the runner must exit RED
#   3. a partition that drifts between runs  → a flake nobody can reproduce
#      (and, since #856, the deal by MEASURED SECONDS: a module in exactly
#      one shard at every width; the same shards in any input order, in any
#      process, with ties broken by name; every shard within the greedy
#      bound; the alphabet's stacking shown on a constructed tree; a new
#      module moving no measured one; a malformed weights file REFUSED with
#      its line; an unmeasured module at the MEDIAN of THIS tree, spread; a
#      load tie to the shard with fewer modules; rows ended where
#      road/suite.py ends them; with NO module measured, a deal by count;
#      eleven methods in WeightedDealTest. **On the
#      REAL tree these assert only what the deal guarantees on every tree —
#      never a fact of today's names or seconds, which an ordinary landing
#      changes (#857's attack, round two).**)
#   4. worker 0 drifting off the legacy DB   → the un-sharded path breaking
#      silently under a change that claimed to leave it alone (two methods)
#   5. a module the flat glob CANNOT SEE that `unittest discover` RUNS —
#      TWO axes, THREE methods: a test SUBPACKAGE it recurses into, and a
#      TestCase or a load_tests hook in the tests package's OWN __init__.py,
#      the hook caught whether bound by `def` OR by ASSIGNMENT (the cheap
#      half of the runtime axis) → REFUSE on any (measured at tip: RED under
#      discover, GREEN under the runner, exit 0)
#   6. the container sweep firing from a NESTED run and destroying a
#      LIVE shard's database while printing OK
#   7. a SECOND sharded run eating the first's containers inside
#      `start_db`'s `docker rm -f` → REFUSE and name the REAL holder's
#      pid; AND a SIGKILLed holder must NOT wedge the gate, the kernel
#      releases the flock (two methods; the refusal proven against a live
#      acquirer, not a pid the witness planted into the file itself)
#   8. the deal's ground truth LOST → REFUSE and name it, else the slow
#      modules quietly stop being spread and one shard carries two (until
#      #856 the HEAVY list, now the weights file: missing, or naming none of
#      the suite's modules)
#   9. SPINE_SHARDS past the module count or the hard cap → CLAMPED, with
#      a note on stderr (a worker is a postgres container, not a thread)
#  10. a shard child NOT in its own session → `_die`'s killpg would miss
#      it and a cancel orphans the unittest processes and the containers
#  11. a SIGTERM/SIGINT → `_die` kills the shard groups, sweeps, and exits
#      non-zero — the only cleanup a cancelled run gets
#  12. a shard that runs what it was not dealt → a leg dealt NOTHING runs
#      `python -m unittest` bare, which is discovery of the whole tree under
#      a verdict of "0 modules" (#857's attack, round one) → REFUSE before
#      the lock, in every leg, and in `run_shard` itself; and a shard runs
#      its modules in NAME order, read back from the run (three methods in
#      ShardRunTest)
#
# Modes 8-11 are the four guards the re-door found shipping CAUGHT BY
# NOBODY (fix_plan): deleting any one passed green. Each now has a
# standing witness — the guard removed → the witness RED.
#
# SHARD-SAFE BY CONSTRUCTION: nothing here builds a database, binds a
# port, or writes outside a private `mkdtemp`. The subprocesses it spawns
# run against a SCRATCH package tree, never the real suite, so this
# module costs the same whichever worker draws it. **AND NOTHING HERE CAN
# REACH THE REAL DOCKER**: every witness that could provoke a sweep runs
# with PATH set to a decoy directory ALONE, so `docker` does not resolve
# to the real binary at all. A witness for "this could destroy a live
# container" must not be able to destroy a live container. The two
# witnesses that send real signals spawn a child that self-caps and wait
# on it with a timeout, so a cancel witness cannot itself hang.
import itertools
import json
import os
import pathlib
import random
import shutil
import signal
import statistics
import subprocess
import sys
import tempfile
import time
import types
import unittest
from unittest import mock

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "evals"))

import statespec_shards  # noqa: E402

RUNNER = REPO / "evals" / "statespec_shards.py"

#: A scratch module whose one test's verdict we control. `{verdict}` is
#: filled with a passing or a failing body — the SAME harness, the same
#: command, one line different, which is the only way exit 1 proves the
#: runner noticed rather than that something incidental broke.
SCRATCH = """import unittest


class ScratchCase(unittest.TestCase):
    def test_scratch(self):
        {verdict}
"""

#: A tests-package `__init__.py` the runner must REFUSE: a real TestCase
#: `unittest discover` RUNS and the flat glob cannot see. (A `load_tests`
#: hook is the other shape of the same divergence; the guard catches both.)
NONTRIVIAL_INIT = """import unittest


class InInit(unittest.TestCase):
    def test_defined_in_the_package_init(self):
        self.fail("a test in the package __init__ ran")
"""

#: The OTHER shape of the same divergence: a `load_tests` hook BOUND BY
#: ASSIGNMENT, not `def`. `unittest discover` honours the package hook however
#: the name was bound, so this RUNS exactly as `def load_tests` does; a
#: def-only scan missed it and the runner printed GREEN over it at tip. The
#: hook builds its failing case with `type(...)` so NO static `def test_*` /
#: `def load_tests` is present — the ONLY thing the scan can catch here is the
#: `load_tests = <callable>` ASSIGNMENT, so this is a clean witness of that one
#: branch (drop it and the witness goes RED).
LOAD_TESTS_ASSIGN_INIT = """import unittest


def _hook(loader, standard_tests, pattern):
    case = type("InInit", (unittest.TestCase,),
                {"runTest": lambda self: self.fail(
                    "a load_tests bound by ASSIGNMENT ran")})
    return unittest.TestSuite([case("runTest")])


load_tests = _hook
"""

#: Records whether the shard child is a SESSION LEADER (pid == its own
#: process-group id). `start_new_session=True` in run_shard makes the
#: `unittest` child call setsid and lead its own group; drop the flag and
#: it inherits the runner's group and this records unequal. It never FAILS
#: — it RECORDS — so the run is GREEN either way and the witness reads the
#: fact out of band, which is what makes it a mutation witness of the flag.
PGID_MODULE = """import os
import unittest


class PgidCase(unittest.TestCase):
    def test_record_session_leadership(self):
        open(os.environ["PGID_WITNESS"], "w").write(
            f"{os.getpid()} {os.getpgid(0)}")
"""

#: Announces its pid, then BLOCKS on a release file — hard-capped so it can
#: never hang a witness. Used to hold a runner's flock open (the by-name
#: and no-wedge lock witnesses) and to give the signal handler a live child
#: group to kill.
BLOCK_MODULE = """import os
import time
import unittest


class BlockCase(unittest.TestCase):
    def test_block_until_released(self):
        open(os.environ["CHILD_PID"], "w").write(str(os.getpid()))
        deadline = time.time() + 45
        while time.time() < deadline:
            if os.path.exists(os.environ["RELEASE"]):
                return
            time.sleep(0.05)
"""

#: A plain passing module — restores test_scratch.py after a witness has
#: swapped in a blocking one, so a lock re-run is fast and hermetic rather
#: than waiting on the previous body's cap.
PASSING_MODULE = SCRATCH.format(verdict="self.assertTrue(True)")

#: The weights an `its_own_repo` scratch tree carries, in the shape
#: `road/suite.py weights` writes: `test_scratch` plus five more passing
#: modules, so the tree still holds the SIX modules the clamp witness counts
#: (until #856 those five were the HEAVY names).
SCRATCH_WEIGHTS = {"test_scratch": 1.0, "test_weighed_1": 5.0,
                   "test_weighed_2": 4.0, "test_weighed_3": 3.0,
                   "test_weighed_4": 2.0, "test_weighed_5": 2.0}


def _weights_text(weights: dict) -> str:
    return ("# tools/suite_weights.tsv: module, seconds. A scratch copy.\n"
            + "".join(f"{m}\t{s:.1f}\n" for m, s in weights.items()))


def _scratch(verdict: str = "self.assertTrue(True)", *,
             its_own_repo: bool = False) -> pathlib.Path:
    """A minimal importable package tree with one scratch module. Never
    the real suite: a witness that fails a shard must not cost the real
    suite's 64 container builds to observe.

    `its_own_repo` also drops a COPY of the runner at `<root>/evals/`, so
    that copy's own `REPO` (its parent's parent) IS this scratch tree —
    it therefore believes it is the real gate and takes the real gate's
    three root-gated behaviours: the lock, the weights guard, the sweep.
    That is the only honest way to watch the sweep fire without running
    the real suite, and it is why a weights file naming this tree's
    modules is written too — a real gate refuses when its weights are
    lost or name none of its modules.
    """
    root = pathlib.Path(tempfile.mkdtemp(prefix="libration-shards-"))
    tests = root / "packages" / "spine" / "tests"
    tests.mkdir(parents=True)
    for pkg in (root / "packages", root / "packages" / "spine", tests):
        (pkg / "__init__.py").write_text("")
    (tests / "test_scratch.py").write_text(SCRATCH.format(verdict=verdict))
    if its_own_repo:
        (root / "evals").mkdir()
        shutil.copy(RUNNER, root / "evals" / RUNNER.name)
        for module in SCRATCH_WEIGHTS:
            if module != "test_scratch":
                (tests / f"{module}.py").write_text(PASSING_MODULE)
        (root / "tools").mkdir()
        (root / "tools" / "suite_weights.tsv").write_text(
            _weights_text(SCRATCH_WEIGHTS))
    return root


#: The deal of main `9429c503`, reproduced HERE ONLY as the witness of what
#: #856 replaced: five hand-named modules first (largest file first), then
#: every other module by NAME, round-robin. The tests compute it on the same
#: input as the weighted deal so that the reason for the change is a number
#: this file asserts, not a sentence somebody once wrote.
ALPHABET_HEAVY = ("test_pipeline", "test_workorder", "test_console",
                  "test_damper", "test_confession")


def _alphabetical_deal(modules, n):
    size = lambda m: (statespec_shards.TESTS / f"{m}.py").stat().st_size
    heavy = sorted((m for m in ALPHABET_HEAVY if m in modules),
                   key=lambda m: (-size(m), m))
    shards = [[] for _ in range(n)]
    for i, module in enumerate(heavy + sorted(set(modules) - set(heavy))):
        shards[i % n].append(module)
    return shards


def _seconds(shards, weights):
    """Each shard's summed weight, an unmeasured module at the runner's own
    median — the number a shard's length is dealt by."""
    each = statespec_shards.weigh([m for s in shards for m in s], weights)
    return [sum(each[m] for m in shard) for shard in shards]


def _homes(shards):
    return {m: i for i, shard in enumerate(shards) for m in shard}


def _number_only_deal(modules, n, weights):
    """The deal of round one (`ad1488a1`), reproduced as the witness of what
    the count tie-break changes: a load tie went to the lower shard number
    alone. Returns the shards and whether the deal met an exact load tie on
    which the count would have chosen another shard."""
    each = statespec_shards.weigh(modules, weights)
    measured = {m for m in modules if m in weights}
    order = (sorted(measured, key=lambda m: (-each[m], m))
             + sorted(set(modules) - measured))
    shards, load, tied = [[] for _ in range(n)], [0.0] * n, False
    for module in order:
        k = load.index(min(load))
        lightest = [i for i in range(n) if load[i] == load[k]]
        tied |= min(lightest, key=lambda i: (len(shards[i]), i)) != k
        shards[k].append(module)
        load[k] += each[module]
    return [sorted(shard) for shard in shards], tied


#: A module that writes its own name into the log the run names, so a
#: witness reads back WHAT ran and IN WHAT ORDER from the run itself.
RAN_MODULE = """import os
import unittest


class Ran(unittest.TestCase):
    def test_ran(self):
        with open(os.environ["RAN_LOG"], "a") as log:
            log.write(__name__.rsplit(".", 1)[-1] + "\\n")
"""

#: Runs a COPY of the runner whose `partition` is replaced by one that
#: leaves every shard but the first EMPTY — the state the count tie-break
#: makes unreachable through the weights — so the refusal behind it is
#: witnessed on its own.
EMPTY_DEAL = ("import sys; sys.path.insert(0, sys.argv[1]); "
              "import statespec_shards as s; "
              "s.partition = lambda modules, n, weights=None: "
              "[sorted(modules)] + [[] for _ in range(n - 1)]; "
              "sys.exit(s.main())")


def _child_env(root: pathlib.Path, **extra) -> dict:
    """The environment a NESTED gate may inherit — one place, three callers.

    **`SPINE_SHARDS` AND `SPINE_SHARD_INDEX` ARE A PAIR, AND ONLY ONE OF
    THEM WAS EVER ANSWERED HERE.** The width has always been pinned to 1 so
    a witness's partition is its own; the INDEX has to be cleared for
    exactly the same reason, because a spawned gate inherits the
    environment and the parent's matrix slice is not the child's.

    MEASURED 2026-08-19, on the CI matrix knob's very first outing: a real
    slice run (`SPINE_SHARD_INDEX=3`) handed the index to these nested
    gates, which refused — correctly — for asking shard 3 of a one-shard
    partition. Three witnesses went red inside a green leg. Driven, not
    foreseen.

    **IT IS A FUNCTION BECAUSE THE THREE SPAWN SITES WERE THREE COPIES.**
    Fixing the copies would have left the next spawn site to rediscover
    this the same way; a per-run identity that must be answered has exactly
    one place to be answered. Empty string rather than a `pop`, so the
    clearing is VISIBLE in the child's environment instead of being a hole
    where a variable used to be.
    """
    return dict(os.environ, SPINE_TESTS_ROOT=str(root),
                SPINE_SHARDS="1", SPINE_SHARD_INDEX="") | extra


def _run(root: pathlib.Path, runner: pathlib.Path = RUNNER, **env):
    return subprocess.run(
        [sys.executable, str(runner)], cwd=root, text=True,
        capture_output=True, timeout=120, env=_child_env(root, **env))


def _decoy_docker(root: pathlib.Path):
    """A `docker` that only WRITES DOWN what it was asked to do.

    Returns `(bin_dir, log)`. Callers pass `PATH=str(bin_dir)` — the
    directory ALONE, not prepended — so the real docker is not shadowed,
    it is unreachable. If this shim ever fails to run, `docker` is simply
    not found and the witness fails loudly; it can never fall through to
    a real `rm -f` against a live shard's container.
    """
    bin_dir, log = root / "decoy-bin", root / "docker-calls.log"
    bin_dir.mkdir()
    shim = bin_dir / "docker"
    shim.write_text(f'#!/bin/sh\nprintf "%s\\n" "$*" >> "{log}"\n')
    shim.chmod(0o755)
    return bin_dir, log


def _wait_for(path: pathlib.Path, timeout: float, runner=None) -> str:
    """Block until `path` exists and is non-empty; return its text. Keeps
    the signal and lock witnesses deterministic — they act only once the
    child they depend on is provably alive, never on a sleep-and-hope.
    `runner`, the process that is to bring it about, fails the wait at once,
    with its output, if it ends without it; `timeout` only ends a hang."""
    deadline = time.monotonic() + timeout
    while True:
        # Read before the look, so that the last look comes after both.
        ended = runner is not None and runner.poll() is not None
        late = time.monotonic() >= deadline
        if path.exists() and (text := path.read_text().strip()):
            return text
        if ended:
            out, err = runner.communicate(timeout=timeout)
            raise AssertionError(f"the runner ended ({runner.returncode}) before "
                                 f"{path.name} appeared:\n{out}\n{err}")
        if late:
            raise AssertionError(f"{path} never appeared within {timeout}s")
        time.sleep(0.02)


def _wait_gone(pid: int, timeout: float) -> bool:
    """True once `pid` is no longer a live process (killed and reaped)."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        time.sleep(0.02)
    return False


def _killpg_quietly(pid: int) -> None:
    try:
        os.killpg(pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


class PartitionTest(unittest.TestCase):
    def test_the_completeness_guard_REFUSES_a_module_NO_shard_would_run(self):
        """**THE FAILURE THIS WHOLE FILE EXISTS FOR.** A module left out
        of the partition does not error, does not warn, and does not
        appear anywhere in the output. It reports what a module that
        passed reports: nothing. And the run gets FASTER, so the only
        visible signal points the wrong way."""
        modules = ["test_a", "test_b", "test_c"]
        self.assertEqual(
            statespec_shards.check_complete(modules, [["test_a", "test_b"],
                                                      ["test_c"]]), [],
            "a complete partition must raise no objection")

        dropped = statespec_shards.check_complete(modules, [["test_a"],
                                                            ["test_c"]])
        self.assertTrue(any("NO shard" in p for p in dropped),
                        f"a dropped module was not caught: {dropped}")
        self.assertIn("test_b", "".join(dropped))

        twice = statespec_shards.check_complete(
            modules, [["test_a", "test_b"], ["test_c", "test_b"]])
        self.assertTrue(any("MORE THAN ONE" in p for p in twice),
                        f"a doubly-assigned module was not caught: {twice}")

        ghost = statespec_shards.check_complete(
            modules, [["test_a", "test_b"], ["test_c", "test_ghost"]])
        self.assertTrue(any("NOT discovered" in p for p in ghost),
                        f"a phantom module was not caught: {ghost}")

    def test_the_partition_is_DETERMINISTIC_and_covers_the_REAL_suite(self):
        """Same tree, same shards, every run and every machine. A
        partition that depended on input order or on a set's iteration
        order would move a flaky module between workers run to run, and
        a failure nobody can reproduce is a failure nobody fixes."""
        modules = statespec_shards.discover()
        self.assertGreater(len(modules), 10, "discovery found almost nothing")
        self.assertIn(pathlib.Path(__file__).stem, modules,
                      "the runner cannot see this very file, so its "
                      "discovery has already diverged from unittest's")

        shards = statespec_shards.partition(modules, 6)
        self.assertEqual(shards, statespec_shards.partition(modules, 6))
        self.assertEqual(
            shards, statespec_shards.partition(list(reversed(modules)), 6),
            "the partition changed when the input order did — it is not a "
            "function of the tree, so two machines can disagree")

        assigned = [m for shard in shards for m in shard]
        self.assertEqual(sorted(assigned), sorted(modules))
        self.assertEqual(len(assigned), len(set(assigned)))
        self.assertEqual(statespec_shards.check_complete(modules, shards), [])

        # CHANGED BY #856, and why: this assertion read "the HEAVY names
        # each in a different shard", which pinned the hand-named deal. The
        # measured seconds say those five are not the heavy ones (one takes
        # under a second), and the property it stood for is this one, on the
        # measured weights: the six heaviest modules each lead their own shard.
        weights = statespec_shards.read_weights()
        heaviest = sorted((m for m in modules if m in weights),
                          key=lambda m: (-weights[m], m))[:6]
        homes = [i for i, shard in enumerate(shards)
                 for m in shard if m in heaviest]
        self.assertEqual(len(homes), len(set(homes)),
                         f"two of the six heaviest modules {heaviest} share a "
                         "worker, so one waits behind the other and the shard "
                         "ceiling is higher than it needs to be")


class WeightedDealTest(unittest.TestCase):
    """**THE DEAL BY MEASURED SECONDS (#856), BROUGHT FOR THE FOUNDER'S
    RULING.** Alphabet is not weight: on the hosted run of 24 November the
    six shards took 553/673/987/1586/1054/847 s under a cap of 1800, and
    every new module reshuffled the long ones. These witnesses hold the deal
    that replaces it to what it promises, with the repository's REAL module
    list and REAL weights wherever a number is claimed."""

    def setUp(self):
        self.modules = statespec_shards.discover()
        self.weights = statespec_shards.read_weights()

    def test_every_module_in_EXACTLY_ONE_shard_at_EVERY_width(self):
        """Six on CI, `min(6, cpus - 2)` on a laptop, up to MAX_SHARDS by
        hand: whatever the width, the deal is a partition `check_complete`
        accepts, and every shard is within the greedy deal's own guarantee
        (the even share plus the heaviest single module)."""
        for n in range(1, statespec_shards.MAX_SHARDS + 1):
            with self.subTest(width=n):
                shards = statespec_shards.partition(self.modules, n,
                                                    self.weights)
                self.assertEqual(len(shards), n)
                self.assertEqual(
                    statespec_shards.check_complete(self.modules, shards), [])
                each = statespec_shards.weigh(self.modules, self.weights)
                bound = sum(each.values()) / n + max(each.values())
                self.assertLessEqual(max(_seconds(shards, self.weights)),
                                     bound + 1e-6)

    def test_the_SAME_tree_gives_the_SAME_shards_in_any_order_and_any_process(self):
        """Two machines are two processes: string hashing, and so the order
        of any set or dict built from module names, differs between them.
        The deal is computed here in several input orders, and again in two
        FRESH processes with different hash seeds, and must not move."""
        here = statespec_shards.partition(self.modules, 6, self.weights)
        for seed in range(5):
            shuffled = list(self.modules)
            random.Random(seed).shuffle(shuffled)
            self.assertEqual(
                statespec_shards.partition(shuffled, 6, self.weights), here,
                f"the deal changed with the input order (shuffle {seed})")
        self.assertEqual(statespec_shards.partition(
            self.modules + self.modules[:5], 6, self.weights), here,
            "a module named twice in the input changed the deal")
        code = ("import json, statespec_shards as s; "
                "print(json.dumps(s.partition(s.discover(), 6)))")
        for hash_seed in ("1", "2"):
            other = subprocess.run(
                [sys.executable, "-c", code], cwd=REPO / "evals", text=True,
                capture_output=True, timeout=60,
                env=dict(os.environ, PYTHONHASHSEED=hash_seed,
                         SPINE_TESTS_ROOT=str(REPO)))
            self.assertEqual(other.returncode, 0, other.stderr)
            self.assertEqual(
                json.loads(other.stdout), here,
                f"a fresh process with PYTHONHASHSEED={hash_seed} dealt "
                "different shards: two machines would run two different gates")

    def test_TIES_are_broken_by_NAME_and_by_SHARD_NUMBER(self):
        """Equal seconds are common in the real file (fourteen modules at
        0.3 s). A tie broken by position is a deal that depends on the input
        order or the hash seed. Here everything ties: four measured modules
        of 5 s and one unmeasured, two shards. By name, each to the lightest
        shard and the lower number on equal load, and the unmeasured one after
        the measured: exactly this, in every one of the 120 input orders.
        (This deal is the same whatever the unmeasured module weighs, so it
        does NOT pin the median: `test_UNMEASURED_modules_weigh_the_MEDIAN_and_are_SPREAD`
        does.)"""
        weights = {"test_d": 5.0, "test_b": 5.0, "test_a": 5.0, "test_c": 5.0}
        expected = [["test_a", "test_c", "test_e"], ["test_b", "test_d"]]
        for order in itertools.permutations(
                ["test_a", "test_b", "test_c", "test_d", "test_e"]):
            self.assertEqual(
                statespec_shards.partition(list(order), 2, weights), expected,
                f"the tied deal depends on the input order {order}")

    def test_UNMEASURED_modules_weigh_the_MEDIAN_and_are_SPREAD(self):
        """An unmeasured module weighs the median of the measured ones, which
        is what spreads the unmeasured modules. Weighed at zero, each would
        leave its shard the lightest and they would all land in one shard (on
        the Fold's tree all 50, one leg past the cap).

        Constructed, the sharp expectation: three measured modules of 30, 20
        and 10 s and four unmeasured ones, three shards; at the median (20 s)
        the four go 1-1-2 exactly as stated, at zero all four would go to the
        third shard.

        On the real tree, at every width, only what the deal GUARANTEES: no
        shard that holds an unmeasured module ends more than one median above
        the lightest shard. Proof, from how the tail is dealt: every
        unmeasured module weighs the same median `mu` and is dealt after every
        measured one, each to a shard of LEAST load at that moment (the count
        and the number only choose among shards of least load). Take a shard
        that received one, and its last: just before, its load was at most
        every shard's load at that moment, and loads only grow; it then grows
        by exactly `mu` and never again. So its final load is at most any
        shard's final load plus `mu` — on every tree, every weights file,
        every width. (Rounding is monotone, so the same holds of the computed
        sums; 1e-6 absorbs this test summing each shard in name order rather
        than in deal order.) The loads here are weighed at the tree's median,
        computed in this test, so a deal that weighed the unmeasured at zero
        and stacked them fails it wherever the stack outgrows the next shard.
        """
        weights = {"test_m30": 30.0, "test_m20": 20.0, "test_m10": 10.0}
        modules = sorted(weights) + ["test_u1", "test_u2", "test_u3",
                                     "test_u4"]
        self.assertEqual(
            statespec_shards.weigh(modules, weights)["test_u1"], 20.0)
        self.assertEqual(
            statespec_shards.partition(modules, 3, weights),
            [["test_m30", "test_u3"], ["test_m20", "test_u2"],
             ["test_m10", "test_u1", "test_u4"]],
            "the unmeasured modules were not dealt at the median")
        measured = [self.weights[m] for m in self.modules if m in self.weights]
        mu = statistics.median(measured) if measured else 1.0
        each = {m: self.weights.get(m, mu) for m in self.modules}
        for n in range(1, statespec_shards.MAX_SHARDS + 1):
            with self.subTest(width=n):
                shards = statespec_shards.partition(self.modules, n,
                                                    self.weights)
                loads = [sum(each[m] for m in shard) for shard in shards]
                for shard, load in zip(shards, loads):
                    if any(m not in self.weights for m in shard):
                        self.assertLessEqual(
                            load, min(loads) + mu + 1e-6,
                            f"a shard holding unmeasured modules ends at "
                            f"{load:.1f}s, more than one median ({mu}s) above "
                            f"the lightest ({min(loads):.1f}s): they were "
                            "stacked, not dealt at the median")

    def test_a_LOAD_TIE_goes_to_the_shard_with_FEWER_modules(self):
        """**NO SHARD IS DEALT NOTHING WHILE THERE ARE MODULES ENOUGH.** A
        module of 0.0 s leaves its shard's load unchanged; broken by number
        alone, every 0.0 s module after it went back to the same shard, and
        with fewer modules above zero than shards a shard was dealt nothing
        (the attack of round one, `test_gate_shards_attack_r1`). A load tie
        now goes to the shard with fewer modules, then the lower number:
        one module of 5 s and five of 0.0 s over six shards give one each.
        On the real tree, the property only: the count decides ONLY an exact
        tie of loads. At every width the deal equals the number-only deal
        unless that deal met an exact tie on which the count chooses another
        shard (by induction: the same state and no such tie give the same
        choice at every step). Whether a given tree meets such a tie is a fact
        of its float sums, not of the deal, and is not asserted: renaming one
        module can put one at any width (#857's attack, round two)."""
        weights = {"test_m1": 5.0, "test_m2": 0.0, "test_m3": 0.0,
                   "test_m4": 0.0, "test_m5": 0.0, "test_m6": 0.0}
        self.assertEqual(
            statespec_shards.partition(sorted(weights), 6, weights),
            [[m] for m in sorted(weights)],
            "a load tie did not go to the shard with fewer modules")
        for n in range(1, statespec_shards.MAX_SHARDS + 1):
            with self.subTest(width=n):
                by_number, tied = _number_only_deal(self.modules, n,
                                                    self.weights)
                deal = statespec_shards.partition(self.modules, n,
                                                  self.weights)
                if not tied:
                    self.assertEqual(deal, by_number)

    def test_ROWS_end_where_road_suite_py_ends_them(self):
        """Two programs read the weights file; they must agree on what a
        row is. `road/suite.py` iterates the file in text mode, where a
        carriage return (alone or before a line feed) ends a line and nothing
        else does. `str.splitlines` also splits at U+2028 and `\\x1c`, which
        would have made two rows where `road/suite.py` sees one misshapen
        row. Wherever the runner accepts a file, `road/suite.py` reads the
        same rows; where the row is misshapen to `road/suite.py`, the runner
        refuses it with its line number."""
        from road import suite as road_suite
        folder = pathlib.Path(tempfile.mkdtemp(prefix="libration-rows-"))
        two_rows = {"test_a": 1.0, "test_b": 2.0}
        samples = {
            "carriage return": ("test_a\t1.0\rtest_b\t2.0\n", two_rows),
            "carriage return and line feed": (
                "test_a\t1.0\r\ntest_b\t2.0\r\n", two_rows),
            "line separator U+2028": ("test_a\t1.0 test_b\t2.0\n", None),
            "file separator x1c": ("test_a\t1.0\x1ctest_b\t2.0\n", None),
        }
        for label, (text, expected) in samples.items():
            with self.subTest(label):
                path = folder / f"{label.replace(' ', '-')}.tsv"
                path.write_bytes(text.encode("utf-8"))
                with mock.patch.object(road_suite, "WEIGHTS", str(path)):
                    try:
                        theirs = road_suite.read_weights()
                    except ValueError:
                        theirs = None
                self.assertEqual(theirs, expected,
                                 "road/suite.py reads this file otherwise "
                                 "than this witness was written for")
                if expected is not None:
                    self.assertEqual(statespec_shards.read_weights(path),
                                     expected)
                else:
                    with self.assertRaises(SystemExit) as refused:
                        statespec_shards.read_weights(path)
                    self.assertIn("line 1", str(refused.exception.code),
                                  "a row road/suite.py cannot read was not "
                                  "refused with its line")

    def test_the_weighted_deal_SPREADS_what_the_ALPHABET_stacks(self):
        """The reason for #856, on a constructed tree, because on a real one
        it is a fact of that tree's names and seconds, not of the deal (the
        alphabet can deal evenly by luck). Six modules, two of 100 s whose
        names sit three apart, three shards. The alphabet, round-robin, puts
        both long ones in shard 1 (200 s); the weighted deal gives each its
        own shard (100 s), the small ones to the lightest. And a new module
        that sorts first moves every module under the alphabet, none under
        the weighted deal. (Today's real numbers are in the pull request:
        the heaviest shard 509.3 s under the alphabet, 366.8 s weighted.)"""
        weights = {"test_a": 100.0, "test_b": 1.0, "test_c": 1.0,
                   "test_d": 100.0, "test_e": 1.0, "test_f": 1.0}
        modules = sorted(weights)
        deal = statespec_shards.partition(modules, 3, weights)
        self.assertEqual(
            deal, [["test_a"], ["test_d"],
                   ["test_b", "test_c", "test_e", "test_f"]],
            "the modules were not each dealt to the lightest shard, longest "
            "first")
        alphabet = _alphabetical_deal(modules, 3)
        self.assertEqual(max(_seconds(alphabet, weights)), 200.0)
        self.assertEqual(max(_seconds(deal, weights)), 100.0)
        grown = modules + ["test_0"]
        moved = [m for m in modules if _homes(deal)[m] != _homes(
            statespec_shards.partition(grown, 3, weights))[m]]
        moved_by_alphabet = [m for m in modules if _homes(alphabet)[m] != _homes(
            _alphabetical_deal(grown, 3))[m]]
        self.assertEqual((moved, len(moved_by_alphabet)), ([], 6))

    def test_a_NEW_unmeasured_module_moves_no_measured_one(self):
        """Under the alphabet a new module shifts every module whose name
        sorts after it into another shard (the constructed tree above shows
        it). A new module is unmeasured until the weights are regenerated,
        and unmeasured modules are dealt after every measured one, at a
        median taken over the measured modules only, which the new module
        does not change. So the measured modules are dealt exactly as before,
        and only an unmeasured module whose name sorts after the new one can
        move. On the real tree, with `test_0_new` (it sorts first, the worst
        case), at every width."""
        grown = self.modules + ["test_0_new"]
        for n in range(1, statespec_shards.MAX_SHARDS + 1):
            with self.subTest(width=n):
                before = _homes(statespec_shards.partition(self.modules, n,
                                                           self.weights))
                after = _homes(statespec_shards.partition(grown, n,
                                                          self.weights))
                moved = sorted(m for m in self.modules
                               if before[m] != after[m])
                self.assertEqual(
                    [m for m in moved
                     if m in self.weights or m < "test_0_new"], [],
                    "adding one unmeasured module moved a MEASURED module, or "
                    "an unmeasured one that sorts before it")

    def test_with_NO_module_measured_the_deal_is_BY_COUNT(self):
        """When the weights name none of the tree's modules (only a scratch
        root reaches this; the real gate refuses it), every module weighs the
        same, so the deal is by count: no shard holds more than one module
        more than another, every module is in exactly one shard, and the deal
        is the same in any input order. The constant every module then weighs
        cannot be observed (any non-negative value gives this same deal, the
        count breaking every tie of loads); the property can. A scratch tree:
        a weights file naming only modules elsewhere, module counts 1 to 13
        at widths 1 to 6, most of them not divisible by the width."""
        folder = pathlib.Path(tempfile.mkdtemp(prefix="libration-unweighed-"))
        path = folder / "suite_weights.tsv"
        path.write_text(_weights_text({"test_elsewhere": 9.0,
                                       "test_elsewhere_too": 3.0}))
        weights = statespec_shards.read_weights(path)
        for count in range(1, 14):
            modules = [f"test_scratch_{i:02d}" for i in range(count)]
            for n in range(1, 7):
                with self.subTest(modules=count, width=n):
                    deal = statespec_shards.partition(modules, n, weights)
                    self.assertEqual(
                        statespec_shards.check_complete(modules, deal), [])
                    sizes = [len(shard) for shard in deal]
                    self.assertLessEqual(
                        max(sizes) - min(sizes), 1,
                        f"with no module measured the shards hold {sizes} "
                        "modules: the deal is not by count")
                    for seed in range(3):
                        shuffled = list(modules)
                        random.Random(seed).shuffle(shuffled)
                        self.assertEqual(
                            statespec_shards.partition(shuffled, n, weights),
                            deal)

    def test_the_MEDIAN_is_of_THIS_TREE_and_is_the_MIDDLE_value(self):
        """Which weight an unmeasured module takes, both halves of the rule.
        OF THIS TREE: rows for modules the tree no longer has are kept in the
        file but never weigh; here five stale rows of 1.0 s would pull the
        median of every row to 1.0, and the three unmeasured modules would
        all go to one shard, where the tree's median (80 s) spreads them. THE
        MIDDLE VALUE: `statistics.median`, the mean of the two middle values
        on an even count; on 10 and 30 s that is 20 s, where `median_low`
        gives 10 s and `median_high` 30 s; at 10 s the second and third
        unmeasured modules would trade shards."""
        stale = {f"test_gone_{i}": 1.0 for i in range(5)}
        weights = {"test_m100": 100.0, "test_m60": 60.0} | stale
        modules = ["test_m100", "test_m60", "test_u1", "test_u2", "test_u3"]
        self.assertEqual(statespec_shards.weigh(modules, weights)["test_u1"],
                         80.0, "the median was taken over rows the tree does "
                         "not have")
        self.assertEqual(statespec_shards.partition(modules, 2, weights),
                         [["test_m100", "test_u2"],
                          ["test_m60", "test_u1", "test_u3"]])
        weights = {"test_m30": 30.0, "test_m10": 10.0}
        modules = ["test_m10", "test_m30", "test_u1", "test_u2", "test_u3"]
        self.assertEqual(statespec_shards.weigh(modules, weights)["test_u1"],
                         20.0, "not the middle value of an even count")
        self.assertEqual(statespec_shards.partition(modules, 2, weights),
                         [["test_m30", "test_u2"],
                          ["test_m10", "test_u1", "test_u3"]])

    def test_a_MALFORMED_weights_file_REFUSES_and_says_where(self):
        """**THE DEAL'S GROUND TRUTH IS CHECKED, NOT TRUSTED.** A weights
        file that is missing, unreadable, or not `module<TAB>seconds` makes
        the runner REFUSE, naming the file, the line and the fault — never a
        quiet fallback. A fallback's warning would be invisible: `run_evals`
        prints a gate's output only when the gate FAILS, so a passing leg on
        a changed deal would look exactly like a passing leg on the right one.
        A well-formed file (comments, blank lines, a zero) reads exactly."""
        folder = pathlib.Path(tempfile.mkdtemp(prefix="libration-weights-"))
        good = folder / "good.tsv"
        good.write_text("# a header\n\ntest_a\t2.5\ntest_b\t0.0\n")
        self.assertEqual(statespec_shards.read_weights(good),
                         {"test_a": 2.5, "test_b": 0.0})
        cases = {
            "missing": None,
            "three columns": "# h\ntest_a\t1.0\textra\n",
            "one column": "# h\ntest_a 1.0\n",
            "not a number": "# h\ntest_a\tfast\n",
            "not finite": "# h\ntest_a\tnan\n",
            "infinite": "# h\ntest_a\tinf\n",
            "negative": "# h\ntest_a\t-1.0\n",
            "named twice": "# h\ntest_a\t1.0\ntest_a\t2.0\n",
            "no module name": "# h\n\t1.0\n",
            "no rows": "# only a header\n\n",
        }
        for label, text in cases.items():
            with self.subTest(label):
                path = folder / f"{label.replace(' ', '-')}.tsv"
                if text is not None:
                    path.write_text(text)
                with self.assertRaises(SystemExit) as refused:
                    statespec_shards.read_weights(path)
                said = str(refused.exception.code)
                self.assertIn("REFUSING TO RUN", said)
                self.assertIn(str(path), said)
                if text is not None and label != "no rows":
                    self.assertIn("line", said,
                                  f"the refusal does not say which line: {said}")
        undecodable = folder / "undecodable.tsv"
        undecodable.write_bytes(b"test_a\t1.0\n\xff\xfe\n")
        with self.assertRaises(SystemExit) as refused:
            statespec_shards.read_weights(undecodable)
        self.assertIn("REFUSING TO RUN", str(refused.exception.code))


class CommandLineTest(unittest.TestCase):
    def _probe(self, *args):
        root = _scratch(its_own_repo=True)
        self.addCleanup(shutil.rmtree, root)
        lock = root / "cli.lock"
        runner = root / "evals" / RUNNER.name
        # Exercise the file's __main__ entry with a scratch suite. Even on
        # the old CLI, a dispatch is recorded and never launches a child.
        probe = """
import runpy
import subprocess
import sys

def block_launch(*args, **kwargs):
    print("child launch attempted", file=sys.stderr)
    raise AssertionError("the CLI tried to dispatch")

subprocess.Popen = block_launch
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""
        result = subprocess.run(
            [sys.executable, "-c", probe, str(runner), *args],
            cwd=root, env=_child_env(root, PATH="", SPINE_SHARD_LOCK=str(lock)),
            capture_output=True, text=True, timeout=10,
        )
        return result, lock

    def test_help_prints_usage_without_starting_the_suite(self):
        for option in ("-h", "--help"):
            with self.subTest(option=option):
                result, lock = self._probe(option)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("usage:", result.stdout)
                self.assertIn("SPINE_SHARD_INDEX", result.stdout)
                self.assertNotIn("child launch attempted", result.stderr)
                self.assertFalse(lock.exists())

    def test_unknown_arguments_are_refused_without_starting_the_suite(self):
        for options in (("--unrecognized-option",), ("extra-path",),
                        ("--he",), ("--help", "--unrecognized-option")):
            with self.subTest(options=options):
                result, lock = self._probe(*options)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn("usage:", result.stderr)
                self.assertIn(options[-1], result.stderr)
                self.assertNotIn("child launch attempted", result.stderr)
                self.assertFalse(lock.exists())


class ImportedMainTest(unittest.TestCase):
    def test_main_uses_caller_arguments_without_host_argv(self):
        probe = """
import sys

evals, host_argv, *argv = sys.argv[1:]
sys.path.insert(0, evals)
import statespec_shards

def refuse_child(event, _args):
    if event == "subprocess.Popen":
        raise AssertionError("imported help tried to launch a child")

if argv == ["--help"]:
    sys.addaudithook(refuse_child)
if host_argv == "empty":
    sys.argv = []
else:
    del sys.argv
sys.exit(statespec_shards.main(argv))
"""
        failure = "the fictional shard failed"
        passing = _scratch()
        failing = _scratch(f"self.fail({failure!r})")
        for root in (passing, failing):
            self.addCleanup(shutil.rmtree, root)

        cases = (
            (["--help"], failing, 0, ("usage: statespec_shards.py",)),
            ([], passing, 0, ("GREEN",)),
            ([], failing, 1, ("RED", failure)),
        )
        for host_argv in ("empty", "absent"):
            for argv, root, status, expected in cases:
                with self.subTest(host_argv=host_argv, argv=argv, status=status):
                    lock = root / "imported.lock"
                    result = subprocess.run(
                        [sys.executable, "-c", probe, str(RUNNER.parent), host_argv, *argv],
                        cwd=root, env=_child_env(root, PATH="", SPINE_SHARD_LOCK=str(lock)),
                        capture_output=True, text=True, timeout=10,
                    )
                    self.assertEqual(result.returncode, status, result.stderr)
                    for text in expected:
                        self.assertIn(text, result.stdout)
                    self.assertFalse(lock.exists())


class RunnerVerdictTest(unittest.TestCase):
    def test_a_FAILING_shard_makes_the_runner_exit_NONZERO(self):
        """**A RUNNER THAT DOES NOT READ ITS CHILDREN'S EXIT CODES IS A
        RUNNER THAT ALWAYS PASSES.** The parent's own exit code is the
        only thing `run_evals` looks at; every assertion in every shard
        is downstream of this one number. Both halves are measured
        because exit 1 alone proves nothing — it could be a broken
        scratch tree — and only the pair shows the runner discriminating.
        """
        green = _run(_scratch("self.assertTrue(True)"))
        self.assertEqual(green.returncode, 0,
                         f"a passing shard did not read GREEN:\n{green.stdout}"
                         f"\n{green.stderr}")
        self.assertIn("GREEN", green.stdout)

        red = _run(_scratch('self.fail("the scratch shard fails")'))
        self.assertNotEqual(red.returncode, 0,
                            "A SHARD FAILED AND THE RUNNER EXITED 0 — every "
                            f"test in the gate is now decorative:\n{red.stdout}")
        self.assertIn("RED", red.stdout)
        self.assertIn("the scratch shard fails", red.stdout,
                      "the failing shard's own output never reached the "
                      "summary, so a RED gate says nothing about why")


class LegacyIdentityTest(unittest.TestCase):
    def _identity(self, worker: str | None):
        """`db_util`'s identity as a FRESH process sees it. Asked in a
        subprocess because this module is itself running inside a worker
        — the already-imported `db_util` carries that worker's identity,
        not the one under test."""
        env = {k: v for k, v in os.environ.items() if k != "SPINE_TEST_WORKER"}
        if worker is not None:
            env["SPINE_TEST_WORKER"] = worker
        proc = subprocess.run(
            [sys.executable, "-c",
             "from packages.spine.tests import db_util as d;"
             "print(d.CONTAINER, d.PORT, d.DSN)"],
            cwd=REPO, env=env, text=True, capture_output=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout.split()

    def test_worker_ZERO_is_the_LEGACY_container_and_port_EXACTLY(self):
        """**THE UN-SHARDED PATH MUST BE UNTOUCHED.** `python3 -m
        unittest discover` is still what a human runs, what a bisect
        runs, and what every recorded ORACLE GREEN in `fix_plan.md` was
        measured against. If an unset env var ever stops meaning
        `spine-intake-test-pg` on 5501, that history stops being
        comparable to the present and nothing announces it."""
        self.assertEqual(
            self._identity(None),
            ["spine-intake-test-pg", "5501",
             "postgresql://postgres:test@127.0.0.1:5501/postgres"])
        self.assertEqual(self._identity("0"), self._identity(None),
                         "an explicit worker 0 disagrees with the default")

    def test_each_WORKER_gets_its_OWN_container_and_port(self):
        """The isolation the one-test-process law actually asks for: two
        workers must not be able to reach the same database, which is a
        property of the NAME and the PORT both differing."""
        seen = [tuple(self._identity(str(w))) for w in (1, 2, 5)]
        self.assertEqual(
            [s[:2] for s in seen],
            [("spine-intake-test-pg-1", "5502"),
             ("spine-intake-test-pg-2", "5503"),
             ("spine-intake-test-pg-5", "5506")])
        self.assertEqual(len(set(seen)), len(seen))


class TraversalTest(unittest.TestCase):
    def test_a_module_the_runner_CANNOT_SEE_makes_it_REFUSE(self):
        """**THE COMPLETENESS GUARD CANNOT CATCH THIS ONE, BY
        CONSTRUCTION.** It compares the runner's discovery against a
        partition OF that discovery — a blind spot auditing itself. A
        module the flat glob never found is missing from both sides and
        objected to by neither.

        `unittest discover` recurses into any directory holding an
        `__init__.py` (3.11 dropped namespace-package discovery, so that
        file is exactly the recursion condition). Both halves are
        measured here for the same reason the verdict witness measures
        both: a refusal alone could mean the scratch tree is broken. The
        pair shows discovery RUNNING the hidden test and going RED while
        the runner refuses to pretend it can see it.
        """
        root = _scratch()
        sub = root / "packages" / "spine" / "tests" / "sub"
        sub.mkdir()
        (sub / "__init__.py").write_text("")
        (sub / "test_hidden.py").write_text(
            SCRATCH.format(verdict='self.fail("the hidden shard fails")'))

        seen_by_discover = subprocess.run(
            [sys.executable, "-m", "unittest", "discover",
             "-s", "packages/spine/tests", "-t", "."],
            cwd=root, text=True, capture_output=True, timeout=120)
        self.assertNotEqual(
            seen_by_discover.returncode, 0,
            "`unittest discover` no longer recurses into a subpackage, so "
            "this witness is measuring nothing — check the Python version's "
            "discovery rules before deleting anything")
        self.assertIn("the hidden shard fails",
                      seen_by_discover.stdout + seen_by_discover.stderr)

        refused = _run(root)
        self.assertNotEqual(
            refused.returncode, 0,
            "A TEST MODULE IS INVISIBLE TO THE GATE AND THE GATE SAID "
            f"NOTHING — every module under a subpackage is now decorative:"
            f"\n{refused.stdout}\n{refused.stderr}")
        self.assertIn("SUBPACKAGE", refused.stdout + refused.stderr)

    def test_a_NONTRIVIAL_package_INIT_makes_it_REFUSE(self):
        """**THE SECOND DIVERGENCE AXIS, ONE OVER FROM THE SUBPACKAGE.** A
        TestCase — or a `load_tests` hook — in the tests package's OWN
        `__init__.py` is RUN by `unittest discover` (it imports the start
        package and honours its load_tests) and INVISIBLE to the runner's
        flat glob, which never names `__init__` as a module. `check_complete`
        is as blind to it as to the subpackage, and for the same reason: it
        audits this discovery against a partition OF this discovery. Measured
        at tip 2026-08-12: RED under discover, GREEN under the runner, exit 0.
        Both halves measured, as the subpackage witness measures both.
        """
        root = _scratch()
        (root / "packages" / "spine" / "tests" / "__init__.py").write_text(
            NONTRIVIAL_INIT)

        seen_by_discover = subprocess.run(
            [sys.executable, "-m", "unittest", "discover",
             "-s", "packages/spine/tests", "-t", "."],
            cwd=root, text=True, capture_output=True, timeout=120)
        self.assertNotEqual(
            seen_by_discover.returncode, 0,
            "`unittest discover` no longer RUNS a TestCase defined in the "
            "package __init__ — check the Python version's discovery rules "
            "before deleting anything")
        self.assertIn("a test in the package __init__ ran",
                      seen_by_discover.stdout + seen_by_discover.stderr)

        refused = _run(root)
        self.assertNotEqual(
            refused.returncode, 0,
            "A TEST IN THE PACKAGE __init__ IS INVISIBLE TO THE GATE AND THE "
            f"GATE SAID NOTHING — it is decorative:\n{refused.stdout}"
            f"\n{refused.stderr}")
        self.assertIn("NON-TRIVIAL", refused.stdout + refused.stderr)

    def test_a_load_tests_ASSIGNMENT_in_the_package_INIT_makes_it_REFUSE(self):
        """**THE CHEAP HALF OF THE RUNTIME AXIS — `load_tests` bound by
        ASSIGNMENT, not `def`.** `unittest discover` honours the package hook
        however the name was bound, so `load_tests = <callable>` RUNS exactly
        as `def load_tests` does; the def-only scan missed it and the runner
        printed GREEN over it at tip (measured on the real __init__ 2026-08-12:
        RED under discover, GREEN under the runner). Both halves measured, as
        the `def`-shaped init witness above measures both: discover RUNS the
        assignment-bound hook (RED), and the runner REFUSES. The scratch
        __init__ carries NO static `def test_*`/`def load_tests`, so the only
        thing the scan can catch is the ASSIGNMENT — drop that branch and this
        goes RED.
        """
        root = _scratch()
        (root / "packages" / "spine" / "tests" / "__init__.py").write_text(
            LOAD_TESTS_ASSIGN_INIT)

        seen_by_discover = subprocess.run(
            [sys.executable, "-m", "unittest", "discover",
             "-s", "packages/spine/tests", "-t", "."],
            cwd=root, text=True, capture_output=True, timeout=120)
        self.assertNotEqual(
            seen_by_discover.returncode, 0,
            "`unittest discover` no longer RUNS a load_tests hook BOUND BY "
            "ASSIGNMENT in the package __init__ — check the Python version's "
            "load_tests protocol before deleting anything")
        self.assertIn("a load_tests bound by ASSIGNMENT ran",
                      seen_by_discover.stdout + seen_by_discover.stderr)

        refused = _run(root)
        self.assertNotEqual(
            refused.returncode, 0,
            "A load_tests HOOK BOUND BY ASSIGNMENT IN THE PACKAGE __init__ IS "
            "INVISIBLE TO THE GATE AND THE GATE SAID NOTHING — it is "
            f"decorative:\n{refused.stdout}\n{refused.stderr}")
        self.assertIn("NON-TRIVIAL", refused.stdout + refused.stderr)


class SweepGuardTest(unittest.TestCase):
    """The sweep must preserve other invocations' databases and volumes."""

    def _owned_fixture(self, root, bin_dir, *, interrupt=False):
        """The fake daemon has one owned ID and an unrelated replacement name."""
        module = root / "packages" / "spine" / "tests" / "test_scratch.py"
        receipt = root / "fixture-owner"
        module.write_text(SCRATCH.format(verdict=(
            "import os\n"
            "        from pathlib import Path\n"
            f"        Path({str(receipt)!r}).write_text(os.getenv('SPINE_TEST_RUN_ID', 'missing') + '\\n')"
            + ("\n        import time\n        time.sleep(300)" if interrupt else "")
        )))
        owned, unrelated = "a" * 64, "b" * 64
        with (bin_dir / "docker").open("a") as shim:
            shim.write(f'if [ "$1" = ps ]; then\n'
                       f'    read owner < "{receipt}"\n'
                       '    for argument do\n'
                       '        if [ "$argument" = "label=libration.spine-test-run=$owner" ]; then\n'
                       f'            printf "%s\\n" {owned}\n'
                       '            exit 0\n'
                       '        fi\n'
                       '    done\n'
                       f'    printf "%s\\n" {unrelated}\n'
                       'fi\n')
        return receipt, owned

    def _assert_owned_sweep(self, receipt, owned, log):
        token = receipt.read_text().strip()
        calls = log.read_text().splitlines()
        self.assertEqual([call for call in calls if call.startswith("rm ")],
                         [f"rm -f -v {owned}"])
        self.assertRegex(token, r"^[0-9a-f]{32}$")
        self.assertTrue(any(call.startswith("ps ") and
                            f"label=libration.spine-test-run={token}" in call for call in calls))

    def test_a_NESTED_run_sweeps_NOTHING_while_a_REAL_one_sweeps_ITS_OWN(self):
        nested = _scratch()
        bin_dir, log = _decoy_docker(nested)
        ran = _run(nested, PATH=str(bin_dir),
                   SPINE_SHARD_LOCK=str(nested / "lock"))
        self.assertEqual(ran.returncode, 0,
                         f"the nested scratch run did not pass:\n{ran.stdout}"
                         f"\n{ran.stderr}")
        self.assertEqual(
            log.read_text() if log.exists() else "", "",
            "A NESTED, SCRATCH-ROOT RUN REACHED FOR DOCKER. In the real "
            "gate that call is `rm -f -v spine-intake-test-pg-1` and the shard "
            "hosting this very test is using it — the suite would go RED "
            "with a connection error nobody could explain, and now it would "
            "take the container's data directory with it")

        # The same code, the same command, ONE difference: this copy's own
        # repo IS its tests root, so it is the real gate and must sweep.
        # Without this half, an empty log above could just mean the decoy
        # never worked.
        real = _scratch(its_own_repo=True)
        bin_dir, log = _decoy_docker(real)
        receipt, owned = self._owned_fixture(real, bin_dir)
        ran = _run(real, runner=real / "evals" / RUNNER.name,
                   PATH=str(bin_dir), SPINE_SHARD_LOCK=str(real / "lock"),
                   SPINE_TEST_RUN_ID="inherited-not-owned")
        self.assertEqual(ran.returncode, 0,
                         f"the real-shaped run did not pass:\n{ran.stdout}"
                         f"\n{ran.stderr}")
        # `-v` PINNED HERE, NOT MERELY WRITTEN IN THE SOURCE (the founder's
        # written amendment of 2026-08-19, v1.21). `docker rm -f` detaches a
        # container's anonymous volume and leaves it, so the sweep removed the
        # containers and left their PostgreSQL data directories — measured at
        # ~4 per green run, and 27.1 GB of them reclaimed off this machine on
        # the day the amendment landed. Asserting the exact argv makes the flag
        # a DRIVEN property: drop the `-v` from the block and this witness goes
        # red, instead of the leak going quietly back to being invisible.
        self._assert_owned_sweep(receipt, owned, log)

    def test_failure_before_create_has_no_removal_target(self):
        root = _scratch(its_own_repo=True, verdict='self.fail("before create")')
        bin_dir, log = _decoy_docker(root)
        ran = _run(root, runner=root / "evals" / RUNNER.name,
                   PATH=str(bin_dir), SPINE_SHARD_LOCK=str(root / "lock"))
        self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
        self.assertIn("before create", ran.stdout)
        calls = log.read_text().splitlines()
        self.assertEqual(len(calls), 1)
        self.assertTrue(calls[0].startswith("ps "), calls)

    def test_interrupted_run_sweeps_its_created_id(self):
        root = _scratch(its_own_repo=True)
        bin_dir, log = _decoy_docker(root)
        receipt, owned = self._owned_fixture(root, bin_dir, interrupt=True)
        proc = subprocess.Popen(
            [sys.executable, str(root / "evals" / RUNNER.name)], cwd=root, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            env=_child_env(root, PATH=str(bin_dir), SPINE_SHARD_LOCK=str(root / "lock")))
        try:
            _wait_for(receipt, timeout=120, runner=proc)
            proc.send_signal(signal.SIGTERM)
            out, err = proc.communicate(timeout=120)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate(timeout=5)
        self.assertNotEqual(proc.returncode, 0, out + err)
        self.assertIn("signal", out + err)
        self._assert_owned_sweep(receipt, owned, log)


class ReceiptWitnessTest(unittest.TestCase):
    def setUp(self):
        self.root = _scratch()
        self.addCleanup(shutil.rmtree, self.root)
        self.receipts = self.root / "receipts"
        self.module = self.root / "packages" / "spine" / "tests" / "test_scratch.py"
        # The larger module goes to shard 1. This run must use shard 2's actual ID.
        self.module.with_name("test_other.py").write_text(PASSING_MODULE + "#" * 4096)

    def receipt_env(self, **extra):
        return dict(SPINE_TEST_RECEIPT_DIR=str(self.receipts), SPINE_SHARDS="2", SPINE_SHARD_INDEX="2", **extra)

    def read_receipt(self):
        self.assertEqual(sorted(p.name for p in self.receipts.iterdir()), ["lanes.json", "worker-2.jsonl"])
        plan = json.loads((self.receipts / "lanes.json").read_text())
        self.assertGreater(plan["started_at"], 0)
        self.assertEqual(plan["lanes"], ["2:packages.spine.tests.test_scratch"])
        data = (self.receipts / "worker-2.jsonl").read_text()
        self.assertNotRegex(data, r"FICTIONAL_|Traceback|test_inner|test_other")
        return [json.loads(line) for line in data.splitlines(keepends=True) if line.endswith("\n")]

    def test_actual_oracle_slice_keeps_a_green_outer_result_in_receipt_mode(self):
        self.module.write_text(PASSING_MODULE)
        ran = _run(self.root, **self.receipt_env())
        self.assertEqual(ran.returncode, 0, ran.stdout + ran.stderr)
        self.assertIn("GREEN", ran.stdout)
        self.assertIn({"event": "result", "tests": 1, "success": True}, self.read_receipt())

    def test_actual_oracle_slice_reports_only_outer_failure_and_withholds_test_output(self):
        self.module.write_text("""import sys
import unittest

class Example(unittest.TestCase):
    def test_expected_nested_failure(self):
        class Inner(unittest.TestCase):
            def test_inner(self):
                self.fail("FICTIONAL_NESTED")
        inner = unittest.TextTestRunner(stream=sys.stdout).run(unittest.TestSuite([Inner("test_inner")]))
        self.assertFalse(inner.wasSuccessful())

    def test_real_failure(self):
        self.assertEqual(
            False, True, "FICTIONAL_OUTER"
        )
""")
        ran = _run(self.root, **self.receipt_env())
        self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
        self.assertIn("RED", ran.stdout)
        self.assertIn("SHARD 2/2 ONLY", ran.stdout)
        self.assertNotIn("FICTIONAL_", ran.stdout + ran.stderr)
        events = self.read_receipt()
        module = "packages.spine.tests.test_scratch"
        self.assertEqual(events[0], {"event": "start", "worker": 2, "modules": [module]})
        self.assertEqual([event for event in events if event["event"] == "failure"], [{
            "event": "failure", "kind": "assertion", "test": module + ".Example.test_real_failure",
            "assertion": {"path": "packages/spine/tests/test_scratch.py", "line": 13},
        }])
        self.assertIn({"event": "result", "tests": 2, "success": False}, events)
        self.assertEqual(events[-1], {"event": "exit", "code": 1})

    def test_actual_oracle_slice_names_a_module_fixture_without_its_prose(self):
        self.module.write_text("""import unittest

def setUpModule():
    raise RuntimeError("FICTIONAL_MODULE_FIXTURE")

class Example(unittest.TestCase):
    def test_never_runs(self):
        pass
""")
        ran = _run(self.root, **self.receipt_env())
        self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
        module = "packages.spine.tests.test_scratch"
        self.assertIn(f"ERROR: {module}", ran.stdout)
        self.assertNotRegex(ran.stdout + ran.stderr, r"FICTIONAL_MODULE_FIXTURE|Traceback")
        failures = [event for event in self.read_receipt() if event["event"] == "failure"]
        self.assertEqual(failures, [
            {"event": "failure", "kind": "error", "test": None, "module": module, "assertion": None},
        ])

    def test_actual_oracle_slice_reports_an_active_fixture_before_signal_cleanup(self):
        ready, release = self.root / "ready", self.root / "release"
        self.module.write_text("""import os
from pathlib import Path
import time
import unittest

def setUpModule():
    Path(os.environ["READY"]).write_text("ready")
    # Until killed or released. The cap lies above every bound of the test that
    # waits for the kill, so this fixture never ends by itself inside it.
    deadline = time.monotonic() + 300
    while not Path(os.environ["RELEASE"]).exists() and time.monotonic() < deadline:
        time.sleep(0.02)

class Example(unittest.TestCase):
    def test_fixture_has_to_finish_first(self):
        self.fail("FICTIONAL_AFTER_FIXTURE")
""")
        env = _child_env(self.root, **self.receipt_env(READY=str(ready), RELEASE=str(release)))
        proc = subprocess.Popen([sys.executable, str(RUNNER)], cwd=self.root, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        module = "packages.spine.tests.test_scratch"
        pending = {"event": "module", "module": module, "phase": "module_setup"}
        try:
            _wait_for(ready, 120, runner=proc)
            active = self.read_receipt()
            self.assertEqual(active[-1], pending)
            self.assertFalse(any(event["event"] in ("result", "exit", "failure") for event in active))
            proc.send_signal(signal.SIGTERM)
            out, err = proc.communicate(timeout=120)
        finally:
            release.touch()
            if proc.poll() is None:
                proc.communicate(timeout=120)
        self.assertEqual(proc.returncode, 1, out + err)
        self.assertIn("signal", out + err)
        events = self.read_receipt()
        self.assertEqual(events[-2:], [pending, {"event": "exit", "code": -9}])
        self.assertFalse(any(event["event"] in ("result", "failure") for event in events))


class GuardWitnessTest(unittest.TestCase):
    """**THE FOUR GUARDS THE RE-DOOR FOUND SHIPPING CAUGHT BY NOBODY**
    (fix_plan, the sharded-gate re-door correction): the HEAVY guard (since
    #856, the weights guard), the SPINE_SHARDS clamp, the `start_new_session` flag, and the signal
    handler each shipped UNwitnessed — deleting any one passed green. Two
    of them are the only thing between a cancelled run and orphaned
    unittest processes and postgres containers, which is precisely the
    failure sharding makes invisible. Each now has a standing witness: the
    guard removed → RED here.
    """

    def test_LOST_weights_make_a_real_gate_REFUSE(self):
        """The weights spread the slow modules across workers so one shard
        does not carry two; weights that are lost, or that name none of the
        suite's modules, would deal every module at one weight — the
        alphabet again — and nothing would fail; the ceiling would just
        rise. (Until #856 this witness deleted a HEAVY module; the guard it
        witnessed went with the HEAVY list.) The guard refuses and NAMES the
        file, before any container is built, so this uses an its_own_repo
        copy: deleted → refused; naming none of its modules → refused (the
        real gate only); restored → GREEN, and the deal is announced.
        """
        root = _scratch(its_own_repo=True)
        weights = root / "tools" / "suite_weights.tsv"
        bin_dir, _log = _decoy_docker(root)
        runner = root / "evals" / RUNNER.name
        lock = str(root / "lock")

        weights.unlink()
        ran = _run(root, runner=runner, SPINE_SHARD_LOCK=lock,
                   PATH=str(bin_dir))
        self.assertNotEqual(
            ran.returncode, 0,
            "a real gate did NOT refuse when its weights file was gone:"
            f"\n{ran.stdout}\n{ran.stderr}")
        self.assertIn("REFUSING TO RUN", ran.stdout + ran.stderr)
        self.assertIn("suite_weights.tsv", ran.stdout + ran.stderr,
                      "the refusal does not name the lost file, so the "
                      "maintainer is told nothing to fix")

        weights.write_text(_weights_text({"test_elsewhere": 9.0}))
        ran = _run(root, runner=runner, SPINE_SHARD_LOCK=lock,
                   PATH=str(bin_dir))
        self.assertNotEqual(
            ran.returncode, 0,
            "a real gate did NOT refuse weights naming none of its modules:"
            f"\n{ran.stdout}\n{ran.stderr}")
        self.assertIn("none of", ran.stdout + ran.stderr)

        weights.write_text(_weights_text(SCRATCH_WEIGHTS))
        ran = _run(root, runner=runner, SPINE_SHARD_LOCK=lock,
                   PATH=str(bin_dir))
        self.assertEqual(ran.returncode, 0,
                         f"the restored gate did not pass:\n{ran.stdout}"
                         f"\n{ran.stderr}")
        self.assertIn("dealt by measured seconds", ran.stdout,
                      "the gate ran without saying how it dealt its shards")

    def test_SPINE_SHARDS_is_CLAMPED_to_the_module_count_with_a_note(self):
        """A worker is a postgres container, not a thread; SPINE_SHARDS past
        the module count (or the hard cap) would spawn empty shards and idle
        containers. The clamp lands the count AND prints a note on stderr —
        and a note nobody witnesses is one a later hand deletes with the
        clamp. Asks for far too many workers, reads the clamp back out of
        the summary and the note. The its_own_repo tree has 6 modules, so
        99 → 6; PATH is a decoy so the real-gate sweep cannot reach docker.
        """
        root = _scratch(its_own_repo=True)
        bin_dir, _log = _decoy_docker(root)
        ran = _run(root, runner=root / "evals" / RUNNER.name,
                   SPINE_SHARDS="99", SPINE_SHARD_LOCK=str(root / "lock"),
                   PATH=str(bin_dir))
        self.assertEqual(ran.returncode, 0,
                         f"the clamped run did not pass:\n{ran.stdout}"
                         f"\n{ran.stderr}")
        self.assertIn("across 6 workers", ran.stdout,
                      "SPINE_SHARDS=99 was not clamped to the 6 modules — the "
                      f"runner would spawn empty shards:\n{ran.stdout}")
        self.assertIn("clamped to 6", ran.stderr,
                      "the clamp fired but printed no note; a silent clamp is "
                      f"one a later hand deletes unnoticed:\n{ran.stderr}")

    def test_each_shard_child_is_its_OWN_SESSION_so_killpg_reaches_it(self):
        """`run_shard` starts every child with `start_new_session=True`, so
        the `unittest` child leads its own process group and `_die`'s
        `killpg(child_pid, …)` reaches its whole tree (unittest, psql, the
        docker CLI) on a cancel. Drop the flag and the child inherits the
        RUNNER's group: `killpg(child_pid)` finds no group by that id, the
        handler kills nothing, and a Ctrl-C orphans the processes and the
        containers. The scratch RECORDS its session leadership rather than
        asserting it, so the run is GREEN whatever the flag does and the
        witness reads the fact from the file — a mutation witness, not a
        pass/fail one.
        """
        root = _scratch()
        (root / "packages" / "spine" / "tests" / "test_scratch.py").write_text(
            PGID_MODULE)
        witness = root / "pgid.txt"
        ran = _run(root, PGID_WITNESS=str(witness))
        self.assertEqual(ran.returncode, 0, f"{ran.stdout}\n{ran.stderr}")
        self.assertTrue(witness.exists(),
                        "the scratch child never recorded — it may not have "
                        f"run at all:\n{ran.stdout}\n{ran.stderr}")
        pid, pgid = witness.read_text().split()
        self.assertEqual(
            pid, pgid,
            "the shard child is NOT its own session leader (pid != pgid), so "
            "start_new_session=True is gone and `_die`'s killpg would miss "
            "the child — a cancelled run leaks its unittest processes and "
            "its containers")

    def test_a_SIGNAL_kills_the_shard_group_and_sweeps_then_exits_loudly(self):
        """`run_evals` caps the suite with `subprocess.run(timeout=…)`, which
        SIGTERMs; a Ctrl-C SIGINTs. `_die` catches both, kills the shard
        groups, sweeps, and exits non-zero — the only thing between a
        cancelled run and orphaned processes holding ports and containers.
        Nobody witnessed it, so deleting the handler passed green. Starts a
        real child that BLOCKS, signals the runner, and proves the handler
        fired, named the group it killed, and left no live child. Bounded
        tightly: the child self-caps at 45s and every wait has a timeout.
        """
        root = _scratch()
        (root / "packages" / "spine" / "tests" / "test_scratch.py").write_text(
            BLOCK_MODULE)
        child_pid_file, release = root / "childpid", root / "release"
        proc = subprocess.Popen(
            [sys.executable, str(RUNNER)], cwd=root, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            start_new_session=True,
            env=_child_env(root, SPINE_SHARD_LOCK=str(root / "lock"),
                           CHILD_PID=str(child_pid_file),
                           RELEASE=str(release)))
        self.addCleanup(lambda: release.write_text("x"))
        self.addCleanup(lambda: _killpg_quietly(proc.pid))
        try:
            child_pid = int(_wait_for(child_pid_file, timeout=30))
            proc.send_signal(signal.SIGINT)
            out, err = proc.communicate(timeout=30)
        except Exception:
            proc.kill()
            raise
        self.assertNotEqual(proc.returncode, 0,
                            "the runner caught SIGINT and still exited 0 — the "
                            f"handler did not fire:\n{out}\n{err}")
        self.assertIn("signal", out + err)
        self.assertIn("shard group", out + err,
                      f"the handler did not report the kill:\n{out}\n{err}")
        self.assertTrue(
            _wait_gone(child_pid, timeout=6),
            f"the shard child {child_pid} survived the signal — killpg did "
            "not reach it, so a cancelled run orphans it")


class ShardRunTest(unittest.TestCase):
    """**WHAT A LEG RUNS, READ BACK FROM THE RUN.** Each scratch module here
    writes its name into a log as it runs, so these witnesses assert what a
    real-shaped gate actually ran and in what order — not only what
    `partition` returned. PATH is a decoy `docker` and nothing else."""

    def _gate(self):
        root = _scratch(its_own_repo=True)
        tests = root / "packages" / "spine" / "tests"
        for module in SCRATCH_WEIGHTS:
            (tests / f"{module}.py").write_text(RAN_MODULE)
        bin_dir, _log = _decoy_docker(root)
        return root, bin_dir

    def test_each_shard_RUNS_its_modules_in_NAME_order(self):
        """The deal decides WHERE a module runs, and a shard runs its modules
        in name order (the order `unittest discover` uses), never in the
        order they were dealt. One shard of the six scratch modules: dealt
        heaviest first (`test_weighed_1` first, `test_scratch` last), run by
        name (`test_scratch` first)."""
        root, bin_dir = self._gate()
        log = root / "ran.log"
        ran = _run(root, runner=root / "evals" / RUNNER.name,
                   SPINE_SHARD_LOCK=str(root / "lock"), PATH=str(bin_dir),
                   RAN_LOG=str(log))
        self.assertEqual(ran.returncode, 0, f"{ran.stdout}\n{ran.stderr}")
        self.assertEqual(
            log.read_text().split() if log.exists() else [],
            sorted(SCRATCH_WEIGHTS),
            "the leg did not run its modules in name order")

    def test_a_shard_dealt_NOTHING_is_REFUSED_before_the_lock(self):
        """A shard with no module would start `python -m unittest` with no
        module named, which is DISCOVERY of the whole tree while the verdict
        says "0 modules" (round one's open finding). The count tie-break
        makes that unreachable through the weights; this refusal stands
        behind it, witnessed on a copy whose `partition` leaves shards 2 and
        3 empty. Every leg refuses — the empty one, a full one, and the
        all-shards path — before the lock, before any container, and before
        any module runs, naming the shard, the counts and the weights file."""
        root, bin_dir = self._gate()
        lock, log = root / "lock", root / "ran.log"
        for index in ("2", "1", ""):
            with self.subTest(SPINE_SHARD_INDEX=index):
                ran = subprocess.run(
                    [sys.executable, "-c", EMPTY_DEAL, str(root / "evals")],
                    cwd=root, text=True, capture_output=True, timeout=120,
                    env=_child_env(root, SPINE_SHARDS="3",
                                   SPINE_SHARD_INDEX=index,
                                   SPINE_SHARD_LOCK=str(lock),
                                   PATH=str(bin_dir), RAN_LOG=str(log)))
                said = ran.stdout + ran.stderr
                self.assertNotEqual(ran.returncode, 0,
                                    f"a deal with an empty shard ran:\n{said}")
                self.assertIn("REFUSING TO RUN", said)
                self.assertIn("shards 2, 3 of 3 were dealt no module", said)
                self.assertIn("6 modules", said)
                self.assertIn("suite_weights.tsv", said)
                self.assertFalse(lock.exists(),
                                 f"the refusal came after the lock:\n{said}")
                self.assertFalse(log.exists(),
                                 f"a module ran before the refusal:\n{said}")

    def test_run_shard_REFUSES_an_EMPTY_list_before_any_process(self):
        """`run_shard` itself refuses an empty list, so no future caller can
        reach bare discovery. In-process, with the runner's `subprocess`
        replaced by one whose Popen fails the test: a missing refusal is RED
        here and can never start a real unittest process."""
        def reached(*_args, **_kwargs):
            raise AssertionError("run_shard started a process for no module")

        fake = types.SimpleNamespace(Popen=reached, PIPE=subprocess.PIPE,
                                     CompletedProcess=subprocess.CompletedProcess)
        with mock.patch.object(statespec_shards, "subprocess", fake):
            with self.assertRaises(SystemExit) as refused:
                statespec_shards.run_shard(7, [])
        self.assertIn("REFUSING", str(refused.exception.code))
        self.assertNotIn(7, statespec_shards._STARTED)


class ConcurrencyLockTest(unittest.TestCase):
    def _spawn_holder(self, root):
        """Start a REAL gate that TAKES the lock via `take_the_lock` and then
        BLOCKS holding it (its scratch shard waits on a release file).
        Returns once the lockfile actually carries the holder's OWN pid — so
        a refusal we then provoke is answering a real acquirer, not a pid
        this test wrote by hand. **That was the old witness's hole:** it
        populated the lockfile itself, proving only that the refusal echoes
        whatever the file says, never that a real second run puts it there.
        """
        (root / "packages" / "spine" / "tests" / "test_scratch.py").write_text(
            BLOCK_MODULE)
        bin_dir, _log = _decoy_docker(root)
        lock, release = root / "lock", root / "release"
        # DEVNULL, not PIPE: the holder's output is asserted nowhere (only
        # the lockfile and the SECOND run's output are), and an undrained
        # PIPE would leak its fds until GC — a ResourceWarning in a spine
        # witness. The holder still writes its pid to the LOCKFILE.
        holder = subprocess.Popen(
            [sys.executable, str(root / "evals" / RUNNER.name)], cwd=root,
            text=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=True,
            env=_child_env(root, SPINE_SHARD_LOCK=str(lock),
                           PATH=str(bin_dir),
                           CHILD_PID=str(root / "childpid"),
                           RELEASE=str(release)))
        self.addCleanup(lambda: release.write_text("x"))
        self.addCleanup(holder.wait)
        self.addCleanup(lambda: _killpg_quietly(holder.pid))
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            if lock.exists() and lock.read_text().strip() == str(holder.pid):
                return holder, lock, bin_dir
            if holder.poll() is not None:
                self.fail(f"the holder (pid {holder.pid}) exited "
                          f"[{holder.returncode}] before holding the lock")
            time.sleep(0.02)
        self.fail("the holder never wrote its pid into the lockfile")

    def test_a_REAL_holder_populates_the_lock_and_the_refusal_NAMES_its_pid(self):
        """**TWO SHARDED RUNS DESTROY EACH OTHER SILENTLY.** They share the
        container names and `start_db()` opens with `docker rm -f`, so the
        second deletes the first's databases mid-test — the wreckage arrives
        as ordinary-looking test failures in a run that was correct until
        then. It REFUSES rather than blocks (a gate that waits looks like a
        gate that is slow) and NAMES the pid to go and find. Witnessed
        against a REAL first acquirer whose own `take_the_lock` wrote the
        pid; both halves measured — held → refused by that pid, gone → runs.
        """
        root = _scratch(its_own_repo=True)
        holder, lock, bin_dir = self._spawn_holder(root)
        refused = _run(root, runner=root / "evals" / RUNNER.name,
                       PATH=str(bin_dir), SPINE_SHARD_LOCK=str(lock))
        self.assertNotEqual(
            refused.returncode, 0,
            "a SECOND sharded run started while a REAL holder held the lock — "
            f"the two are now deleting each other's databases:\n{refused.stdout}")
        self.assertIn("REFUSING TO RUN", refused.stderr)
        self.assertIn(str(holder.pid), refused.stderr,
                      "the refusal did not name the REAL holder's pid, so it "
                      "tells the human nothing they can act on")

        (root / "release").write_text("x")
        holder.wait(timeout=30)
        (root / "packages" / "spine" / "tests" / "test_scratch.py").write_text(
            PASSING_MODULE)
        allowed = _run(root, runner=root / "evals" / RUNNER.name,
                       PATH=str(bin_dir), SPINE_SHARD_LOCK=str(lock))
        self.assertEqual(
            allowed.returncode, 0,
            "with the holder gone the same run still failed — the refusal "
            f"above proves nothing:\n{allowed.stdout}\n{allowed.stderr}")

    def test_a_SIGKILLED_holder_does_NOT_wedge_the_gate(self):
        """**A lock that outlived its holder would wedge every future run.**
        `run_evals` caps with `subprocess.run(timeout=…)`, whose path is
        `process.kill()` — SIGKILL, which no handler catches. The gate must
        not deadlock when that happens, and it does not: `flock` is released
        by the KERNEL when the holding process dies, however it dies. Proven:
        hold the lock in a real gate, SIGKILL its group, and watch the next
        run be ADMITTED rather than refused by a ghost.
        """
        root = _scratch(its_own_repo=True)
        holder, lock, bin_dir = self._spawn_holder(root)
        _killpg_quietly(holder.pid)
        holder.wait(timeout=30)
        (root / "release").write_text("x")   # free the orphaned shard child
        (root / "packages" / "spine" / "tests" / "test_scratch.py").write_text(
            PASSING_MODULE)
        admitted = _run(root, runner=root / "evals" / RUNNER.name,
                        PATH=str(bin_dir), SPINE_SHARD_LOCK=str(lock))
        self.assertEqual(
            admitted.returncode, 0,
            "a SIGKILLed holder WEDGED the gate — the flock was not released "
            f"and every future run now refuses a ghost:\n{admitted.stdout}"
            f"\n{admitted.stderr}")
        self.assertIn("GREEN", admitted.stdout)


class SignalRaceGuardTest(unittest.TestCase):
    """Deterministic witnesses for PR #3090 R1 [P1-3]: signal/thread spawn & sweep races."""

    def setUp(self):
        orig_stopping = statespec_shards._STOPPING
        orig_started = set(statespec_shards._STARTED)
        orig_pids = set(statespec_shards._CHILD_PIDS)

        def restore():
            with statespec_shards._PROC_LOCK:
                statespec_shards._STOPPING = orig_stopping
                statespec_shards._STARTED.clear()
                statespec_shards._STARTED.update(orig_started)
                statespec_shards._CHILD_PIDS.clear()
                statespec_shards._CHILD_PIDS.update(orig_pids)

        self.addCleanup(restore)
        with statespec_shards._PROC_LOCK:
            statespec_shards._STOPPING = False
            statespec_shards._STARTED.clear()
            statespec_shards._CHILD_PIDS.clear()

    def test_run_shard_refuses_spawn_once_stopping_is_set(self):
        with statespec_shards._PROC_LOCK:
            statespec_shards._STOPPING = True
        with mock.patch.object(statespec_shards.subprocess, "Popen") as popen:
            with self.assertRaisesRegex(RuntimeError, "stopping"):
                statespec_shards.run_shard(1, ["test_example"])
            popen.assert_not_called()
        self.assertEqual(statespec_shards._STARTED, set())
        self.assertEqual(statespec_shards._CHILD_PIDS, set())

    def test_die_during_popen_kills_spawned_child_and_preserves_started_for_sweep(self):
        fake_pid = 987654
        killed = []
        started_during_popen = []

        class FakeProc:
            pid = fake_pid
            args = ["python", "-m", "unittest"]
            returncode = -9

            def communicate(self):
                return ("", "")

        def fake_popen(*args, **kwargs):
            started_during_popen.append(set(statespec_shards._STARTED))
            # Simulate SIGTERM arriving while Popen is executing (lock-free _die must not deadlock!).
            with self.assertRaises(SystemExit):
                statespec_shards._die(signal.SIGTERM, None)
            return FakeProc()

        with (
            mock.patch.object(statespec_shards.subprocess, "Popen", side_effect=fake_popen),
            mock.patch.object(statespec_shards.os, "killpg", side_effect=lambda pid, sig: killed.append((pid, sig))),
        ):
            statespec_shards.run_shard(3, ["test_example"])

        self.assertEqual(started_during_popen, [{3}])
        self.assertIn(3, statespec_shards._STARTED)
        self.assertIn((fake_pid, signal.SIGKILL), killed)
        self.assertEqual(statespec_shards._CHILD_PIDS, set())


if __name__ == "__main__":
    unittest.main()
