"""Fictional workstation tests. This file starts neither Docker nor a VM."""
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
NODE_MODULES = Path(os.environ.get("LIBRATION_TEST_NODE_MODULES", HERE.parents[2] / "web/node_modules"))
PACKER = HERE.parent / "job_input.py"
SUPERVISOR = HERE / "supervisor.py"
DRIVER = HERE / "workload.py"

SUITE = '''from pathlib import Path
import sys

mode, *arguments = sys.argv[1:]
if mode == "image":
    assert arguments == ["--tree", "."]
    print("pgvector/pgvector:pg18")
else:
    assert (mode, arguments) in [("run", ["--tree", ".", "--job", "3/8", "--workers", "2"]),
                                 ("fixed", ["--tree", "."])]
    print("fictional phase", mode)
    raise SystemExit(int(Path("red.txt").exists()))
'''


@unittest.skipUnless(sys.platform == "darwin", "the real #882 input producer is macOS-only")
class GuestWorkload(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.checkout = self.root / "checkout"
        self.checkout.mkdir()
        self.stage = self.root / "staging"
        self.stage.mkdir(mode=0o700)
        self.git(self.checkout, "init", "-q", "--template=")
        self.write("road/suite.py", SUITE)
        self.write("db/apply_harness.py", 'IMAGE = "pgvector/pgvector:pg18"\n')
        self.write("web/fixture.test.js", 'import { test, expect } from "vitest";\n'
                   'test("fictional gate", () => expect(3).toBe(3));\n')
        self.write(".gitattributes", "fixture.txt text eol=lf\n")
        self.write("fixture.txt", "fictional\r\n")
        # Register fixture.txt without invoking the candidate attributes.
        self.git(self.checkout, "add", "--all")
        blob = self.git(self.checkout, "hash-object", "-w", "--no-filters", "fixture.txt").strip()
        self.git(self.checkout, "update-index", "--cacheinfo", f"100644,{blob},fixture.txt")
        self.git(self.checkout, "commit", "-qm", "Fictional guest workload")
        self.sha = self.git(self.checkout, "rev-parse", "HEAD").strip()

    def write(self, name, data):
        path = self.checkout / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data.encode("utf-8"))

    def git(self, cwd, *args):
        return subprocess.check_output(["/usr/bin/git", "-C", str(cwd), "-c", "user.name=Fictional",
                                        "-c", "user.email=runner@example.edu", "-c", "commit.gpgsign=false",
                                        "-c", "core.hooksPath=/dev/null", *args], text=True, stderr=subprocess.DEVNULL)

    def cli(self, script, *args, cwd=None):
        return subprocess.run([sys.executable, "-I", str(script), *map(str, args)], cwd=cwd,
                              capture_output=True, text=True)

    def pack(self, group=3):
        path = self.stage / ("suite.raw" if group else "fixed.raw")
        job = ["--job", "suite", "--group", str(group)] if group else ["--job", "fixed"]
        result = self.cli(PACKER, "--checkout", self.checkout, "--sha", self.sha, *job, "--output", path)
        self.assertEqual(result.returncode, 0, result.stderr)
        return path

    def prepare(self, path, name="prepared"):
        output = self.stage / name
        return output, self.cli(SUPERVISOR, "prepare", path, output)

    def test_real_pack_then_prepare_and_run_suite_red_and_recovery(self):
        image = self.pack()
        expected = image.read_bytes()
        stage, prepared = self.prepare(image)
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        tree = stage / "tree"
        self.assertEqual(json.loads((stage / "manifest.json").read_text())["sha"], self.sha)
        self.assertEqual(self.git(tree, "ls-files", "-z"), self.git(self.checkout, "ls-files", "-z"))
        self.assertEqual((tree / "fixture.txt").read_bytes(), b"fictional\r\n")
        (tree / "red.txt").write_text("fictional ordinary test failure")
        red = self.cli(DRIVER, "suite", "--group", 3, "--node-modules", NODE_MODULES, cwd=tree)
        self.assertEqual(red.returncode, 1, red.stderr)
        self.assertIn("fictional phase run", red.stdout)
        (tree / "red.txt").unlink()
        green = self.cli(DRIVER, "suite", "--group", 3, "--node-modules", NODE_MODULES, cwd=tree)
        self.assertEqual(green.returncode, 0, green.stderr)
        self.assertIn("fictional phase run", green.stdout)
        self.assertEqual(image.read_bytes(), expected)

    def test_real_road_suite_reports_outer_workers_and_module_counts(self):
        shutil.copyfile(HERE.parents[1] / "suite.py", self.checkout / "road/suite.py")
        self.write("road/suite_weights.tsv", "")
        self.write("packages/spine/tests/db_util.py", 'IMAGE = "pgvector/pgvector:pg18"\n')
        for number in range(16):
            body = ('import unittest\nfrom pathlib import Path\nclass Fixture(unittest.TestCase):\n'
                    '    def test_ordinary(self):\n'
                    f'        self.assertFalse({number} == 4 and Path("red.txt").exists())\n')
            self.write(f"packages/spine/tests/test_guest_fixture_{number:02}.py", body)
        self.git(self.checkout, "add", "road", "packages")
        self.git(self.checkout, "commit", "-qm", "Fictional ordinary unittest modules")
        self.sha = self.git(self.checkout, "rev-parse", "HEAD").strip()
        stage, prepared = self.prepare(self.pack())
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        tree = stage / "tree"
        marker = tree / "red.txt"
        marker.touch()
        failed = self.cli(DRIVER, "suite", "--group", 3, "--node-modules", NODE_MODULES, cwd=tree)
        self.assertEqual(failed.returncode, 1, failed.stdout + failed.stderr)
        self.assertIn("[1] FAILED (failures=1)", failed.stdout)
        self.assertIn("[2] OK", failed.stdout)
        self.assertIn("ROAD-SECONDS\ttest_guest_fixture_04\t", failed.stdout)
        self.assertRegex(failed.stdout, r"ROAD-SUITE job=3/8 processes=2 modules=2 tests=2 .* exits=1,0 FAIL")
        marker.unlink()
        passed = self.cli(DRIVER, "suite", "--group", 3, "--node-modules", NODE_MODULES, cwd=tree)
        self.assertEqual(passed.returncode, 0, passed.stdout + passed.stderr)
        self.assertRegex(passed.stdout, r"ROAD-SUITE job=3/8 processes=2 modules=2 tests=2 .* exits=0,0 ok")

    def test_fixed_oracle_and_real_vitest_are_independent_commands(self):
        stage, prepared = self.prepare(self.pack(group=None))
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        tree = stage / "tree"
        oracle = self.cli(DRIVER, "oracle", "--node-modules", NODE_MODULES, cwd=tree)
        self.assertEqual(oracle.returncode, 0, oracle.stderr)
        self.assertIn("fictional phase fixed", oracle.stdout)
        vitest = self.cli(DRIVER, "vitest", "--node-modules", NODE_MODULES, cwd=tree)
        self.assertEqual(vitest.returncode, 0, vitest.stdout + vitest.stderr)
        self.assertRegex(vitest.stdout, r"Tests\s+1 passed")

    def test_missing_baked_node_dependencies_are_an_infrastructure_failure(self):
        stage, prepared = self.prepare(self.pack())
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        refused = self.cli(DRIVER, "suite", "--group", 3, "--node-modules", self.root / "missing", cwd=stage / "tree")
        self.assertEqual(refused.returncode, 70)
        self.assertIn("prerequisite unavailable", refused.stderr)
        self.assertNotIn("fictional phase run", refused.stdout)

    def test_corrupt_archive_refuses_and_clean_attempt_can_follow(self):
        image = self.pack()
        corrupt = self.stage / "truncated.raw"
        corrupt.write_bytes(image.read_bytes()[:-512])
        path, rejected = self.prepare(corrupt)
        self.assertEqual(rejected.returncode, 70)
        self.assertRegex(rejected.stderr, r"archive.*(?:truncated|tail)")
        self.assertFalse(path.exists())
        _, good = self.prepare(image)
        self.assertEqual(good.returncode, 0, good.stderr)

    def test_unsafe_member_refused_before_publication(self):
        image = self.stage / "bad.raw"
        manifest = json.dumps({"schema": "libration-job-input-1", "sha": self.sha, "job": "fixed", "group": None},
                              separators=(",", ":")).encode() + b"\n"
        with tarfile.open(image, "w", format=tarfile.USTAR_FORMAT) as archive:
            info = tarfile.TarInfo("manifest.json")
            info.size = len(manifest)
            info.mode = 0o444
            archive.addfile(info, io.BytesIO(manifest))
            info = tarfile.TarInfo("tree/.git/config")
            info.mode = 0o644
            archive.addfile(info, io.BytesIO())
        path, refused = self.prepare(image)
        self.assertEqual(refused.returncode, 70)
        self.assertIn("archive path", refused.stderr)
        self.assertFalse(path.exists())

    def test_boot_entry_refuses_on_workstation_before_device_or_engine_access(self):
        denied = self.cli(SUPERVISOR, "run")
        self.assertEqual(denied.returncode, 70)
        self.assertIn("Linux ARM64", denied.stderr)


class ReceiptEvidence(unittest.TestCase):
    def test_real_wait_status_and_phase_lengths_stay_outside_the_log(self):
        probe = r"""
import signal, struct, sys
sys.path.insert(0, sys.argv[1])
from supervisor import capture, receipt, Refusal

python = [sys.executable, "-I", "-c"]
ordinary = b"::notice::fictional oracle output\n"
rc, log = capture([*python, f"import sys; sys.stdout.buffer.write({ordinary!r}); sys.exit(1)"],
                  limit=1024, seconds=3)
assert (rc, log) == (1, ordinary)
header, payload = receipt("a" * 40, [("oracle", rc, log), ("vitest", 2, b"")])
assert header == b"LIBRATION-VM-1\n" + struct.pack(">BI", 1, len(payload))
seed = b"LIBRATION-WORKLOAD-1\n" + b"a" * 40 + b"\n"
assert payload == seed + struct.pack(">BBI", 2, 1, len(log)) + log + struct.pack(">BBI", 3, 2, 0)
rc, log = capture([*python, "import os, signal; os.kill(os.getpid(), signal.SIGTERM)"], limit=1024, seconds=3)
assert rc == -signal.SIGTERM
for exit_code, output in ((rc, log), (0, b"")):
    try:
        receipt("a" * 40, [("suite", exit_code, output)])
    except Refusal:
        pass
    else:
        raise AssertionError("incomplete process supplied a receipt")
try:
    capture([*python, "print('fictional output overflow')"], limit=4, seconds=3)
except Refusal:
    pass
else:
    raise AssertionError("oversize output was accepted")
"""
        result = subprocess.run([sys.executable, "-I", "-c", probe, str(HERE)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
