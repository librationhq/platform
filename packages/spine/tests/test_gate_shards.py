# THE SHARDED GATE MUST RUN EVERY MODULE, AND MUST STILL GO RED.
#
# Sharding is the one change to a test suite that can only ever make it
# look BETTER. A shard that silently drops a module runs faster and
# prints the same word. A runner that forgets to check its children's
# exit codes runs faster and prints the same word. Both failures are
# invisible in exactly the direction nobody audits, because the number
# that moved is the number everybody wanted to move.
#
# So the four witnesses here are the four ways this could lie:
#   1. a module assigned to NO shard         → the runner must REFUSE
#   2. a failing test inside a shard         → the runner must exit RED
#   3. a partition that drifts between runs  → a flake nobody can reproduce
#   4. worker 0 drifting off the legacy DB   → the un-sharded path breaking
#      silently under a change that claimed to leave it alone
#
# SHARD-SAFE BY CONSTRUCTION: nothing here builds a database, binds a
# port, or writes outside a private `mkdtemp`. The two subprocesses it
# spawns run against a SCRATCH package tree, never the real suite, so
# this module costs the same whichever worker draws it.
import os
import pathlib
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
    def _scratch(self, verdict: str) -> pathlib.Path:
        """A minimal importable package tree with one scratch module.
        Never the real suite: a witness that fails a shard must not cost
        the real suite's 64 container builds to observe."""
        root = pathlib.Path(tempfile.mkdtemp(prefix="libration-shards-"))
        tests = root / "packages" / "spine" / "tests"
        tests.mkdir(parents=True)
        for pkg in (root / "packages", root / "packages" / "spine", tests):
            (pkg / "__init__.py").write_text("")
        (tests / "test_scratch.py").write_text(SCRATCH.format(verdict=verdict))
        return root

    def _run(self, root: pathlib.Path):
        return subprocess.run(
            [sys.executable, str(RUNNER)], cwd=root, text=True,
            capture_output=True, timeout=120,
            env=dict(os.environ, SPINE_TESTS_ROOT=str(root), SPINE_SHARDS="1"))

    def test_a_FAILING_shard_makes_the_runner_exit_NONZERO(self):
        """**A RUNNER THAT DOES NOT READ ITS CHILDREN'S EXIT CODES IS A
        RUNNER THAT ALWAYS PASSES.** The parent's own exit code is the
        only thing `run_evals` looks at; every assertion in every shard
        is downstream of this one number. Both halves are measured
        because exit 1 alone proves nothing — it could be a broken
        scratch tree — and only the pair shows the runner discriminating.
        """
        green = self._run(self._scratch("self.assertTrue(True)"))
        self.assertEqual(green.returncode, 0,
                         f"a passing shard did not read GREEN:\n{green.stdout}"
                         f"\n{green.stderr}")
        self.assertIn("GREEN", green.stdout)

        red = self._run(self._scratch('self.fail("the scratch shard fails")'))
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


if __name__ == "__main__":
    unittest.main()
