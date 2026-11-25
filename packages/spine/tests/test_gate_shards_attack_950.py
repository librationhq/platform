"""Attack on #950 (head 02c35d0b): the shard runner's imported `main()` still
reads the HOST's `sys.argv`, one OPEN finding.

`main(argv)` builds its `ArgumentParser` with no `prog`, so argparse names the
program from `sys.argv[0]` before it parses the caller's own list. In a host
whose `sys.argv` is empty, `main(["--help"])` and `main([])` both raise
IndexError (an absent `sys.argv`, AttributeError) before the help or the run
the caller asked for; on main 3105df25 the same no-argument call ran the
suite. Nothing starts and nothing reads green: the cost is a gate that cannot
run, under a host nobody has said is supported.

Witnessed in a child process on a scratch tree, so the runner never believes
it is the real gate: no lock, no sweep, no container; PATH is empty, so no
`docker` resolves; the one module the child can launch is a passing scratch
module. Fictional data only.
"""
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
EVALS = REPO / "evals"

#: The importer: the caller's own arguments come from this probe's argv, then
#: the host's `sys.argv` is emptied, then `main` is called with the caller's
#: list. A runner that reads only its caller prints help or runs the suite.
PROBE = """
import sys
sys.path.insert(0, sys.argv[1])
wanted = sys.argv[2:]
import statespec_shards
sys.argv = []
sys.exit(statespec_shards.main(wanted))
"""

SCRATCH = """import unittest


class ScratchCase(unittest.TestCase):
    def test_scratch(self):
        self.assertTrue(True)
"""


def _scratch_root() -> pathlib.Path:
    root = pathlib.Path(tempfile.mkdtemp(prefix="libration-shards-950-"))
    tests = root / "packages" / "spine" / "tests"
    tests.mkdir(parents=True)
    for pkg in (root / "packages", root / "packages" / "spine", tests):
        (pkg / "__init__.py").write_text("")
    (tests / "test_scratch.py").write_text(SCRATCH)
    return root


class EmptyHostArgvTest(unittest.TestCase):
    @unittest.expectedFailure
    def test_an_imported_main_honours_its_caller_when_the_host_argv_is_empty(self):
        """EXPECTED_FAILURE: An importer that calls the shard runner's main() from a host whose sys.argv is empty or absent. None exists today: the gate runs the runner as a script, and its only importer, test_gate_shards' EMPTY_DEAL child, never empties its argv.
        EXPECTED_FAILURE_PATH: evals/statespec_shards.py
        EXPECTED_FAILURE_PATH: evals/run_evals.py
        """
        root = _scratch_root()
        self.addCleanup(shutil.rmtree, root)
        lock = root / "lock"
        env = dict(os.environ, SPINE_TESTS_ROOT=str(root), SPINE_SHARDS="1",
                   SPINE_SHARD_INDEX="", SPINE_SHARD_LOCK=str(lock), PATH="")
        for wanted, said in ((["--help"], "usage:"), ([], "GREEN")):
            with self.subTest(argv=wanted):
                ran = subprocess.run(
                    [sys.executable, "-c", PROBE, str(EVALS), *wanted],
                    cwd=root, env=env, capture_output=True, text=True,
                    timeout=60)
                self.assertEqual(
                    ran.returncode, 0,
                    "an imported main() did not do what its caller asked "
                    f"because the host's argv was empty:\n{ran.stderr[-600:]}")
                self.assertIn(said, ran.stdout)
                self.assertFalse(lock.exists())


if __name__ == "__main__":
    unittest.main()
