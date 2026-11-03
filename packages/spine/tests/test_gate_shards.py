# THE SHARDED GATE MUST RUN EVERY MODULE, AND MUST STILL GO RED.
#
# Sharding is the one change to a test suite that can only ever make it
# look BETTER. A shard that silently drops a module runs faster and
# prints the same word. A runner that forgets to check its children's
# exit codes runs faster and prints the same word. Both failures are
# invisible in exactly the direction nobody audits, because the number
# that moved is the number everybody wanted to move.
#
# So the ways this could lie or wreck each get a witness — FIFTEEN test
# methods now. **The count is written out because it rotted once:** this
# header said "four witnesses" while five methods ran, and a header that
# miscounts its own file is the smallest possible instance of the thing
# this file exists to stop. Keep this list and the count honest.
#   1. a module assigned to NO shard         → the runner must REFUSE
#   2. a failing test inside a shard         → the runner must exit RED
#   3. a partition that drifts between runs  → a flake nobody can reproduce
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
#   8. a HEAVY name the suite LOST → REFUSE and name it, else the slow
#      modules quietly stop being spread and one shard carries two
#   9. SPINE_SHARDS past the module count or the hard cap → CLAMPED, with
#      a note on stderr (a worker is a postgres container, not a thread)
#  10. a shard child NOT in its own session → `_die`'s killpg would miss
#      it and a cancel orphans the unittest processes and the containers
#  11. a SIGTERM/SIGINT → `_die` kills the shard groups, sweeps, and exits
#      non-zero — the only cleanup a cancelled run gets
#
# Modes 8-11 are the four guards the re-door found shipping CAUGHT BY
# NOBODY (fix_plan): deleting any one passed green. Each now has a
# standing witness — the guard removed → the witness RED.
#
# AMENDED 2026-11-03, when the partition began reading measured weights:
# FOUR more methods, NINETEEN in all.
#  12. weights that are not the committed measurement → the partition is
#      balanced against numbers nobody can check (Q13)
#  13. a partition that ignores its weights → one shard carries the slow
#      modules again; held to the bound of dealing heaviest first to the
#      lightest shard, against the committed table
#  14. a module the table lacks → it must weigh the documented default,
#      never zero and never a refusal
#  15. a table name the suite no longer has → ignored, never refused, so
#      renaming an ordinary module needs no re-seal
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
import json
import os
import pathlib
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "evals"))

import statespec_shards  # noqa: E402

RUNNER = REPO / "evals" / "statespec_shards.py"
#: The measurement the runner's WEIGHTS_MS was written from (Q13).
RECORD = REPO / "evals" / "records" / "statespec-shard-weights-2026-11-03.md"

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


def _scratch(verdict: str = "self.assertTrue(True)", *,
             its_own_repo: bool = False) -> pathlib.Path:
    """A minimal importable package tree with one scratch module. Never
    the real suite: a witness that fails a shard must not cost the real
    suite's 64 container builds to observe.

    `its_own_repo` also drops a COPY of the runner at `<root>/evals/`, so
    that copy's own `REPO` (its parent's parent) IS this scratch tree —
    it therefore believes it is the real gate and takes the real gate's
    three root-gated behaviours: the lock, the HEAVY guard, the sweep.
    That is the only honest way to watch the sweep fire without running
    the real suite, and it is why the HEAVY-named modules are written
    too — a real gate refuses when HEAVY names a module it cannot find.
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
        for heavy in statespec_shards.HEAVY:
            (tests / f"{heavy}.py").write_text(
                SCRATCH.format(verdict="self.assertTrue(True)"))
    return root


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


def _wait_for(path: pathlib.Path, timeout: float) -> str:
    """Block until `path` exists and is non-empty; return its text. Keeps
    the signal and lock witnesses deterministic — they act only once the
    child they depend on is provably alive, never on a sleep-and-hope."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if path.exists() and (text := path.read_text().strip()):
            return text
        time.sleep(0.02)
    raise AssertionError(f"{path} never appeared within {timeout}s")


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

        homes = [i for i, shard in enumerate(shards)
                 for m in shard if m in statespec_shards.HEAVY]
        self.assertEqual(len(homes), len(set(homes)),
                         "two known-heavy modules share a worker, so one "
                         "waits behind the other and the shard ceiling is "
                         "higher than it needs to be")


def _record_weights() -> dict:
    """The weights as the committed record prints them: its ONE fenced json
    block. Read here, never by the runner, so a runner whose table drifts
    from its measurement is caught by something outside the runner."""
    blocks = re.findall(r"^```json\n(.*?)^```$",
                        RECORD.read_text(encoding="utf-8"), re.M | re.S)
    assert len(blocks) == 1, f"{RECORD.name} must hold ONE json block"
    return json.loads(blocks[0])["weights_ms"]


class WeightedPartitionTest(unittest.TestCase):
    """**THE PARTITION READS MEASURED WEIGHTS, AND EACH WAY THAT CAN LIE IS
    DRIVEN** (modes 12-15 above). The balance witness measures shards with
    the RECORD's numbers, not the runner's, so flattening the runner's
    weights cannot make it measure its own fixture."""

    def test_the_weights_ARE_the_committed_measurement(self):
        table = _record_weights()
        self.assertEqual(
            statespec_shards.WEIGHTS_MS, table,
            "the runner's WEIGHTS_MS is not the committed measurement, so CI "
            "is balanced against numbers no artifact carries")
        self.assertEqual(list(statespec_shards.WEIGHTS_MS),
                         sorted(statespec_shards.WEIGHTS_MS),
                         "the table is written sorted by module name")
        self.assertTrue(all(type(v) is int and v > 0 for v in table.values()),
                        "every weight is a positive whole number of ms")

    def test_no_shard_exceeds_the_list_scheduling_BOUND(self):
        """Heaviest first, each module to the lightest shard: then, with the
        weights sorted heaviest first, the fullest shard carries at most
        max over j of (the weight of every module before j) / n + w_j. When
        it took its last module j it was the lightest of n shards, so it held
        at most the n-th part of everything placed before j. The bound is
        derived from the rule, not tuned, and is never looser than the ideal
        share plus (n-1)/n of the heaviest module. Integers: n × load is
        compared with max over j of (prefix + n × w_j)."""
        table = _record_weights()
        values = sorted(table.values())
        default = values[len(values) // 2]
        modules = statespec_shards.discover()
        w = {m: table.get(m, default) for m in modules}
        for n in range(2, 7):
            with self.subTest(shards=n):
                bound = prefix = 0
                for v in sorted(w.values(), reverse=True):
                    bound = max(bound, prefix + n * v)
                    prefix += v
                loads = [sum(w[m] for m in shard)
                         for shard in statespec_shards.partition(modules, n)]
                self.assertLessEqual(
                    n * max(loads), bound,
                    f"at {n} shards the fullest carries {max(loads)} ms; "
                    f"{n} × that is {n * max(loads)} against the bound "
                    f"{bound}. The partition is not dealing heaviest first "
                    "to the lightest shard")

    def test_a_module_the_table_LACKS_weighs_the_DEFAULT(self):
        values = sorted(statespec_shards.WEIGHTS_MS.values())
        self.assertEqual(statespec_shards.DEFAULT_WEIGHT_MS,
                         values[len(values) // 2],
                         "the default is documented as the upper median")
        ghost = "test_zz_a_module_measured_after_the_table"
        self.assertNotIn(ghost, statespec_shards.WEIGHTS_MS)
        self.assertEqual(statespec_shards.weight(ghost),
                         statespec_shards.DEFAULT_WEIGHT_MS)
        modules = statespec_shards.discover() + [ghost]
        shards = statespec_shards.partition(modules, 6)
        self.assertEqual(statespec_shards.check_complete(modules, shards), [])

    def test_a_STALE_table_name_is_IGNORED_never_refused(self):
        heavy = set(statespec_shards.HEAVY)
        stale = next(m for m in sorted(statespec_shards.WEIGHTS_MS)
                     if m not in heavy)
        modules = [m for m in statespec_shards.discover() if m != stale]
        shards = statespec_shards.partition(modules, 6)
        self.assertEqual(statespec_shards.check_complete(modules, shards), [])
        self.assertNotIn(stale, [m for shard in shards for m in shard])

        # End to end: a real-gate copy whose suite is HEAVY plus one scratch
        # module, so every other table name is stale, must run and pass.
        root = _scratch(its_own_repo=True)
        present = {p.stem for p in
                   (root / "packages" / "spine" / "tests").glob("test*.py")}
        self.assertTrue(set(statespec_shards.WEIGHTS_MS) - present,
                        "the drive needs at least one stale table name")
        bin_dir, _log = _decoy_docker(root)
        ran = _run(root, runner=root / "evals" / RUNNER.name,
                   PATH=str(bin_dir), SPINE_SHARD_LOCK=str(root / "lock"))
        self.assertEqual(ran.returncode, 0,
                         "a real gate refused or failed over table names the "
                         f"suite no longer has:\n{ran.stdout}\n{ran.stderr}")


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
    """**THE SWEEP MUST NEVER EAT A LIVE SHARD'S DATABASE.**

    The runner removes `spine-intake-test-pg-1..N` at the end of a run,
    because 35 of the suite's classes never stop the container they
    started. The witnesses in this very file spawn a nested runner FROM
    INSIDE A SHARD — so without the `ROOT == REPO` guard, that nested run
    would `docker rm -f` the container the shard around it is still
    using, and then print OK. The builder measured exactly that by hand
    while building the guard; this is that proof made standing, and made
    incapable of doing the damage it describes (PATH holds a decoy
    `docker` and nothing else).
    """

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
        ran = _run(real, runner=real / "evals" / RUNNER.name,
                   PATH=str(bin_dir), SPINE_SHARD_LOCK=str(real / "lock"))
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
        self.assertIn(
            "rm -f -v spine-intake-test-pg-1",
            log.read_text() if log.exists() else "",
            "a run that owns its containers did NOT sweep them WITH THEIR "
            "VOLUMES — the decoy sees nothing, so the empty log above proves "
            "nothing either, and N leaked containers (and N leaked data "
            "directories) per run is back")


class GuardWitnessTest(unittest.TestCase):
    """**THE FOUR GUARDS THE RE-DOOR FOUND SHIPPING CAUGHT BY NOBODY**
    (fix_plan, the sharded-gate re-door correction): the HEAVY guard, the
    SPINE_SHARDS clamp, the `start_new_session` flag, and the signal
    handler each shipped UNwitnessed — deleting any one passed green. Two
    of them are the only thing between a cancelled run and orphaned
    unittest processes and postgres containers, which is precisely the
    failure sharding makes invisible. Each now has a standing witness: the
    guard removed → RED here.
    """

    def test_a_LOST_heavy_module_makes_a_real_gate_REFUSE(self):
        """HEAVY spreads the slow modules across workers so one shard does
        not carry two; a name it lists that the suite no longer has rots
        silently — nothing fails, the ceiling just rises. The guard refuses
        and NAMES the lost module, for the REAL gate only, so this uses an
        its_own_repo copy and DELETES one HEAVY file it would have written.
        """
        root = _scratch(its_own_repo=True)
        lost = statespec_shards.HEAVY[0]
        (root / "packages" / "spine" / "tests" / f"{lost}.py").unlink()
        ran = _run(root, runner=root / "evals" / RUNNER.name,
                   SPINE_SHARD_LOCK=str(root / "lock"))
        self.assertNotEqual(
            ran.returncode, 0,
            "a real gate did NOT refuse when HEAVY named a module the suite "
            f"no longer has:\n{ran.stdout}\n{ran.stderr}")
        self.assertIn("HEAVY", ran.stdout + ran.stderr)
        self.assertIn(lost, ran.stdout + ran.stderr,
                      "the refusal does not name the lost module, so the "
                      "maintainer is told nothing to fix")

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


if __name__ == "__main__":
    unittest.main()
