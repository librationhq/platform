"""Attack on #977 round two at 85db8a35: where Vitest's agent detection still reaches the changed fixture.

Failure named first (OPEN; marked as an expected failure that names the condition it waits for). The fixture now gives
Vitest a PATH of its own: a private bin/ under the test's temporary root, then os.defpath. That root lives in the
caller's temporary directory. `npx` also prepends node_modules/.bin for the prepared tree and every folder above it.
So when the caller's temporary directory lies inside a `.pi/agent` folder, Vitest's PATH holds that name. Vitest
4.1.12's agent detection (std-env 4.2.0) then names the `pi` agent and discards FORCE_COLOR, and the fixture fails as
it did on main. The control runs the same fixture from a plain fictional folder and passes.
Fictional data only. Run with the fixture's own environment:
    python3.14 road/runner/guest-workload/test_workload_attack_977_r2.py -v
"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "test_workload.py"
CHANGED = "GuestWorkload.test_fixed_oracle_and_real_vitest_are_independent_commands"


@unittest.skipUnless(sys.platform == "darwin", "the changed fixture runs only on the Mac")
class AgentNameInTheCallersTemporaryDirectory(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve() / "fictional-home"

    def changed_fixture(self, folder):
        temporary = self.home / folder / "tmp"
        temporary.mkdir(parents=True, mode=0o700)
        env = dict(os.environ, TMPDIR=str(temporary))
        return subprocess.run([sys.executable, "-I", str(FIXTURE), CHANGED], env=env, capture_output=True, text=True)

    def test_changed_fixture_passes_from_a_plain_temporary_directory(self):
        result = self.changed_fixture("plain")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @unittest.expectedFailure
    def test_changed_fixture_passes_when_the_callers_temporary_directory_names_an_agent(self):
        """EXPECTED_FAILURE: the caller's temporary directory lies inside a `.pi/agent` folder (an agent harness nobody has said we support). Or it waits for test_workload.py to keep the path of the caller's temporary directory out of Vitest's PATH.
        EXPECTED_FAILURE_PATH: road/runner/guest-workload/test_workload.py
        EXPECTED_FAILURE_PATH: web/package-lock.json
        """
        result = self.changed_fixture(".pi/agent")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
