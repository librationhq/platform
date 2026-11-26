"""Attack on #977 at dc0490a7: what guest preparation reports, and where the changed Vitest fixture can pass.

Failures named first. Each is OPEN: it is real, but only under a condition nobody has said we support. Each test is
marked as an expected failure that names the condition it waits for.
1. archive_input.extract turns every tier.PortableNameError raised while it classifies a member path into the input
   refusal "archive path is not portable". One of those errors has nothing to do with the input: tier refuses to judge
   any name when the interpreter's Unicode data is neither 15.0 nor 16.0. Under such an interpreter a well-formed
   archive of ASCII paths is reported as holding a non-portable path. On 42621c2a the same run reported the
   infrastructure failure. The exit code is 70 on both.
2. The changed fixture keeps the caller's PATH. The agent detection in Vitest 4.1.12 (std-env 4.2.0) reads PATH and
   names the `pi` agent when PATH holds a `.pi/agent` folder. Vitest then discards FORCE_COLOR, and the fixture fails
   as it did on main.
3. The changed fixture drops TMPDIR, so Vitest makes its temporary folder under /tmp. Where only the caller's TMPDIR is
   writable, as in a sandbox that confines writes to it, both color legs fail with EPERM. On 42621c2a the
   no-color leg passed in the same sandbox.
Fictional data only. Run with the fixture's own environment:
    python3.14 road/runner/guest-workload/test_workload_attack_977.py -v
"""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SUPERVISOR = HERE / "supervisor.py"
FIXTURE = HERE / "test_workload.py"
CHANGED = "GuestWorkload.test_fixed_oracle_and_real_vitest_are_independent_commands"
REFUSED_INPUT = "archive path is not portable"
INFRASTRUCTURE = "preparation, engine, or device failure"
# The real entry, in an interpreter whose Unicode data is a version tier.py does not support. Nothing else changes.
UNICODE_17 = ("import runpy, sys, unicodedata; unicodedata.unidata_version = '17.0.0'; "
              "sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')")
# The variables std-env 4.2.0 reads to name an agent, other than PATH, EDITOR and TERM_PROGRAM (node_modules/std-env).
AGENT_MARKERS = ("AI_AGENT", "CLAUDECODE", "CLAUDE_CODE", "REPL_ID", "GEMINI_CLI", "CODEX_SANDBOX", "CODEX_THREAD_ID",
                 "OPENCODE", "AUGMENT_AGENT", "GOOSE_PROVIDER", "JUNIE_DATA", "JUNIE_SHIM_PATH", "CURSOR_AGENT")


class UnsupportedUnicodeData(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.stage = Path(tmp.name).resolve() / "staging"
        self.stage.mkdir(mode=0o700)
        self.archive = self.stage / "fixed.raw"
        manifest = json.dumps({"schema": "libration-job-input-1", "sha": "a" * 40, "job": "fixed", "group": None},
                              separators=(",", ":")).encode() + b"\n"
        with tarfile.open(self.archive, "w", format=tarfile.USTAR_FORMAT) as archive:
            for name, mode, data in (("manifest.json", 0o444, manifest), ("tree/fictional.txt", 0o644, b"fictional\n")):
                info = tarfile.TarInfo(name)
                info.mode, info.size = mode, len(data)
                archive.addfile(info, io.BytesIO(data))
        self.target = self.stage / "prepared"

    def prepare(self, *runner):
        command = [sys.executable, "-I", *runner, str(SUPERVISOR), "prepare", str(self.archive), str(self.target)]
        return subprocess.run(command, capture_output=True, text=True)

    def test_the_fictional_archive_is_prepared_with_supported_unicode_data(self):
        prepared = self.prepare()
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        self.assertEqual((self.target / "tree/fictional.txt").read_bytes(), b"fictional\n")

    @unittest.expectedFailure
    def test_unsupported_unicode_data_is_not_reported_as_a_refused_input_path(self):
        """EXPECTED_FAILURE: an interpreter whose Unicode data is neither 15.0 nor 16.0 prepares or runs a guest job. That is not supported today: road/tier.py admits only those two, and the guest runs CPython 3.14 (16.0). Or it waits for archive_input.py to keep that refusal an infrastructure failure.
        EXPECTED_FAILURE_PATH: road/runner/guest-workload/archive_input.py
        EXPECTED_FAILURE_PATH: road/tier.py
        EXPECTED_FAILURE_PATH: road/runner/guest-image/boot-job.sh
        """
        prepared = self.prepare("-c", UNICODE_17)
        self.assertEqual(prepared.returncode, 70, prepared.stderr)
        self.assertFalse(os.path.lexists(self.target))
        self.assertNotIn(REFUSED_INPUT, prepared.stderr)
        self.assertIn(INFRASTRUCTURE, prepared.stderr)


def tmp_refuses_writes():
    try:
        probe = tempfile.mkdtemp(dir="/tmp", prefix="attack-977-probe-")
    except PermissionError:
        return True
    os.rmdir(probe)
    return False


@unittest.skipUnless(sys.platform == "darwin", "the changed fixture runs only on the Mac")
class ChangedVitestFixture(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def changed_fixture(self, env):
        return subprocess.run([sys.executable, "-I", str(FIXTURE), CHANGED], env=env, capture_output=True, text=True)

    def caller(self):
        return {key: value for key, value in os.environ.items() if key not in AGENT_MARKERS}

    @unittest.expectedFailure
    def test_changed_fixture_passes_for_a_caller_whose_path_names_an_agent(self):
        """EXPECTED_FAILURE: a caller whose PATH holds a `.pi/agent` folder (an agent harness nobody has said we support) runs the fixture. Or it waits for test_workload.py to build its Vitest PATH without the caller's.
        EXPECTED_FAILURE_PATH: road/runner/guest-workload/test_workload.py
        EXPECTED_FAILURE_PATH: web/package-lock.json
        """
        folder = self.root / "fictional-home/.pi/agent/bin"
        folder.mkdir(parents=True)
        env = self.caller()
        env["PATH"] = f"{folder}:{env['PATH']}"
        result = self.changed_fixture(env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @unittest.skipUnless(tmp_refuses_writes(), "/tmp accepts writes here; the condition is a sandbox that refuses them")
    @unittest.expectedFailure
    def test_changed_fixture_passes_where_only_the_callers_tmpdir_is_writable(self):
        """EXPECTED_FAILURE: the fixture runs in a sandbox that refuses writes under /tmp and accepts them under the caller's TMPDIR (nobody has said the fixture supports one). Or it waits for test_workload.py to pass TMPDIR to Vitest.
        EXPECTED_FAILURE_PATH: road/runner/guest-workload/test_workload.py
        """
        result = self.changed_fixture(self.caller())
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
