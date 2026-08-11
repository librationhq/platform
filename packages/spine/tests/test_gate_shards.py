# THE SHARDED GATE MUST RUN EVERY MODULE, AND MUST STILL GO RED.
#
# Sharding is the one change to a test suite that can only ever make it
# look BETTER. A shard that silently drops a module runs faster and
# prints the same word. A runner that forgets to check its children's
# exit codes runs faster and prints the same word. Both failures are
# invisible in exactly the direction nobody audits, because the number
# that moved is the number everybody wanted to move.
#
# So the SEVEN ways this could lie or wreck each get a witness — in
# EIGHT test methods, because way 4 takes two. **The count is written
# out because the last one rotted:** this header said "four witnesses"
# while five methods ran, and a header that miscounts its own file is
# the smallest possible instance of the thing this file exists to stop.
#   1. a module assigned to NO shard         → the runner must REFUSE
#   2. a failing test inside a shard         → the runner must exit RED
#   3. a partition that drifts between runs  → a flake nobody can reproduce
#   4. worker 0 drifting off the legacy DB   → the un-sharded path breaking
#      silently under a change that claimed to leave it alone
#   5. a module inside a SUBPACKAGE — which `unittest discover` RECURSES
#      into and this runner's flat glob cannot see → the runner must
#      REFUSE (measured at tip: RED under discover, GREEN under the
#      runner, exit 0)
#   6. the container sweep firing from a NESTED run and destroying a
#      LIVE shard's database while printing OK
#   7. a SECOND sharded run eating the first's containers inside
#      `start_db`'s own `docker rm -f` → the runner must REFUSE, and
#      name the pid holding the lock
#
# SHARD-SAFE BY CONSTRUCTION: nothing here builds a database, binds a
# port, or writes outside a private `mkdtemp`. The subprocesses it spawns
# run against a SCRATCH package tree, never the real suite, so this
# module costs the same whichever worker draws it. **AND NOTHING HERE CAN
# REACH THE REAL DOCKER**: the two witnesses that provoke a sweep run
# with PATH set to a decoy directory ALONE, so `docker` does not resolve
# to the real binary at all. A witness for "this could destroy a live
# container" must not be able to destroy a live container.
import fcntl
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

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


def _run(root: pathlib.Path, runner: pathlib.Path = RUNNER, **env):
    return subprocess.run(
        [sys.executable, str(runner)], cwd=root, text=True,
        capture_output=True, timeout=120,
        env=dict(os.environ, SPINE_TESTS_ROOT=str(root),
                 SPINE_SHARDS="1") | env)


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
            "gate that call is `rm -f spine-intake-test-pg-1` and the shard "
            "hosting this very test is using it — the suite would go RED "
            "with a connection error nobody could explain")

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
        self.assertIn(
            "rm -f spine-intake-test-pg-1",
            log.read_text() if log.exists() else "",
            "a run that owns its containers did NOT sweep them — the decoy "
            "sees nothing, so the empty log above proves nothing either, and "
            "N leaked containers per run is back")


class ConcurrencyLockTest(unittest.TestCase):
    def test_a_SECOND_sharded_run_REFUSES_and_NAMES_the_holder(self):
        """**TWO SHARDED RUNS DESTROY EACH OTHER SILENTLY.** They share
        the container names, and `start_db()` opens with `docker rm -f`,
        so the second run deletes the first's databases mid-test — and
        the wreckage arrives as ordinary-looking test failures in a run
        that was, until then, correct.

        It REFUSES rather than blocks: a gate that quietly waits is
        indistinguishable from a gate that is slow, and the useful thing
        to tell a human is which pid to go and find. Both halves are
        measured — lock held → refused by name; same tree, lock free →
        runs — because a refusal alone could mean the tree is broken.
        """
        root = _scratch(its_own_repo=True)
        bin_dir, _log = _decoy_docker(root)
        runner, lock = root / "evals" / RUNNER.name, root / "lock"

        held = open(lock, "a+")
        self.addCleanup(held.close)
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        held.write(f"{os.getpid()}\n")
        held.flush()

        refused = _run(root, runner=runner, PATH=str(bin_dir),
                       SPINE_SHARD_LOCK=str(lock))
        self.assertNotEqual(
            refused.returncode, 0,
            "A SECOND SHARDED RUN STARTED WHILE ONE HELD THE LOCK — the two "
            f"are now deleting each other's databases:\n{refused.stdout}")
        self.assertIn("REFUSING TO RUN", refused.stderr)
        self.assertIn(str(os.getpid()), refused.stderr,
                      "the refusal does not name the holder's pid, so it "
                      "tells the human nothing they can act on")

        fcntl.flock(held, fcntl.LOCK_UN)
        allowed = _run(root, runner=runner, PATH=str(bin_dir),
                       SPINE_SHARD_LOCK=str(lock))
        self.assertEqual(
            allowed.returncode, 0,
            "with the lock FREE the same run still failed — the refusal "
            f"above proves nothing:\n{allowed.stdout}\n{allowed.stderr}")


if __name__ == "__main__":
    unittest.main()
