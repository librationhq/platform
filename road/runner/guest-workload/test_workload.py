"""Fictional workstation tests. This file starts neither Docker nor a VM."""
import io
import json
import os
from pathlib import Path
import re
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

DATABASE = "pgvector/pgvector:pg18"
INDEX = "38681dc6eaf55308e2a4c6de392d131652dcfac70e1263e35cd9b5ea3fe39782"
LOCKED_DATABASE = f"{DATABASE}@sha256:{INDEX}"
LOCKED_ORACLE = """import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from road.suite import image as test_database_image
IMAGE = test_database_image(ROOT.parent)
if __name__ == "__main__":
    print("db-apply: GREEN — fictional database release")
"""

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

    def stage_road_suite(self):
        for name in ("suite.py", "unittest_receipt.py", "runner/guest-image/database_image.py"):
            target = self.checkout / "road" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(HERE.parents[1] / name, target)
        self.write("tools/suite_weights.tsv", "")

    def git(self, cwd, *args):
        return subprocess.check_output(["/usr/bin/git", "-C", str(cwd), "-c", "user.name=Fictional",
                                        "-c", "user.email=runner@example.edu", "-c", "commit.gpgsign=false",
                                        "-c", "core.hooksPath=/dev/null", *args], text=True, stderr=subprocess.DEVNULL)

    def cli(self, script, *args, cwd=None, env=None):
        return subprocess.run([sys.executable, "-I", str(script), *map(str, args)], cwd=cwd, env=env,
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
        red = self.cli(DRIVER, "suite", "--group", 3, "--database-reference", DATABASE, "--node-modules", NODE_MODULES, cwd=tree)
        self.assertEqual(red.returncode, 1, red.stderr)
        self.assertIn("fictional phase run", red.stdout)
        (tree / "red.txt").unlink()
        green = self.cli(DRIVER, "suite", "--group", 3, "--database-reference", DATABASE, "--node-modules", NODE_MODULES, cwd=tree)
        self.assertEqual(green.returncode, 0, green.stderr)
        self.assertIn("fictional phase run", green.stdout)
        self.assertEqual(image.read_bytes(), expected)

    def test_real_road_suite_reports_outer_workers_and_module_counts(self):
        self.stage_road_suite()
        self.write("packages/spine/tests/db_util.py", 'IMAGE = "pgvector/pgvector:pg18"\n')
        for number in range(16):
            body = ('import unittest\nfrom pathlib import Path\nclass Fixture(unittest.TestCase):\n'
                    '    def test_ordinary(self):\n'
                    f'        self.assertFalse({number} == 4 and Path("red.txt").exists())\n')
            self.write(f"packages/spine/tests/test_guest_fixture_{number:02}.py", body)
        self.git(self.checkout, "add", "road", "packages", "tools")
        self.git(self.checkout, "commit", "-qm", "Fictional ordinary unittest modules")
        self.sha = self.git(self.checkout, "rev-parse", "HEAD").strip()
        stage, prepared = self.prepare(self.pack())
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        tree = stage / "tree"
        marker = tree / "red.txt"
        marker.touch()
        failed = self.cli(DRIVER, "suite", "--group", 3, "--database-reference", DATABASE, "--node-modules", NODE_MODULES, cwd=tree)
        self.assertEqual(failed.returncode, 1, failed.stdout + failed.stderr)
        self.assertIn("[1] FAILED (failures=1)", failed.stdout)
        self.assertIn("[2] OK", failed.stdout)
        self.assertIn("ROAD-SECONDS\ttest_guest_fixture_04\t", failed.stdout)
        self.assertRegex(failed.stdout, r"ROAD-SUITE job=3/8 processes=2 modules=2 tests=2 .* exits=1,0 FAIL")
        marker.unlink()
        passed = self.cli(DRIVER, "suite", "--group", 3, "--database-reference", DATABASE, "--node-modules", NODE_MODULES, cwd=tree)
        self.assertEqual(passed.returncode, 0, passed.stdout + passed.stderr)
        self.assertRegex(passed.stdout, r"ROAD-SUITE job=3/8 processes=2 modules=2 tests=2 .* exits=0,0 ok")

    def test_fixed_oracle_and_real_vitest_are_independent_commands(self):
        stage, prepared = self.prepare(self.pack(group=None))
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        tree = stage / "tree"
        oracle = self.cli(DRIVER, "oracle", "--database-reference", DATABASE, "--node-modules", NODE_MODULES, cwd=tree)
        self.assertEqual(oracle.returncode, 0, oracle.stderr)
        self.assertIn("fictional phase fixed", oracle.stdout)
        # Vitest detects coding agents even in PATH. Expose just the installed Node tools.
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        for name in ("node", "npx"):
            executable = shutil.which(name)
            self.assertIsNotNone(executable, f"missing fixture prerequisite: {name}")
            (bin_dir / name).symlink_to(Path(executable).resolve())
        tmp_dir = self.root / "tmp"
        tmp_dir.mkdir(mode=0o700)
        base_env = {"PATH": str(bin_dir) + os.pathsep + os.defpath, "HOME": str(self.root),
                    "TMPDIR": str(tmp_dir), "CI": "true"}
        sgr = re.compile(r"\x1b\[[0-9;]*m")
        for color_setting in ("FORCE_COLOR", "NO_COLOR"):
            with self.subTest(color_setting=color_setting):
                vitest = self.cli(DRIVER, "vitest", "--node-modules", NODE_MODULES, cwd=tree,
                                  env={**base_env, color_setting: "1"})
                self.assertEqual(vitest.returncode, 0, vitest.stdout + vitest.stderr)
                self.assertEqual(bool(sgr.search(vitest.stdout)), color_setting == "FORCE_COLOR")
                visible = sgr.sub("", vitest.stdout)
                rows = [line.split() for line in visible.splitlines() if re.match(r"\s*(?:Test Files|Tests)\s", line)]
                self.assertEqual(rows, [["Test", "Files", "1", "passed", "(1)"], ["Tests", "1", "passed", "(1)"]])

    def exercise_database_source(self, reference, oracle):
        self.stage_road_suite()
        self.write("packages/spine/tests/db_util.py", f"IMAGE = {reference!r}\n")
        for number in range(16):
            self.write(f"packages/spine/tests/test_guest_fixture_{number:02}.py",
                       "import unittest\nclass Fixture(unittest.TestCase):\n"
                       "    def test_ordinary(self):\n        self.assertTrue(True)\n")
        self.write("db/apply_harness.py", oracle)
        self.write("evals/run_evals.py", 'GATES = [("db-apply", "python3 db/apply_harness.py")]\n'
                   'GATE_CHECKS = []\nGATE_CHECK_WAIVERS = []\n')
        self.git(self.checkout, "add", "road", "packages", "db", "evals", "tools")
        self.git(self.checkout, "commit", "-qm", "Fictional immutable database reference")
        self.sha = self.git(self.checkout, "rev-parse", "HEAD").strip()
        for phase, group, phase_args, marker in (
                ("suite", 3, ("--group", 3), "ROAD-SUITE job=3/8 processes=2 modules=2 tests=2"),
                ("oracle", None, (), "ok   db-apply: $ python3 db/apply_harness.py: exit 0")):
            with self.subTest(phase=phase):
                stage, prepared = self.prepare(self.pack(group), name=phase)
                self.assertEqual(prepared.returncode, 0, prepared.stderr)
                other = LOCKED_DATABASE if reference == DATABASE else DATABASE
                for wrong in (other, f"{DATABASE}@sha256:{'a' * 64}", "registry.example.edu/other:pg18"):
                    denied = self.cli(DRIVER, phase, *phase_args, "--database-reference", wrong,
                                      "--node-modules", NODE_MODULES, cwd=stage / "tree")
                    self.assertEqual(denied.returncode, 70, denied.stdout + denied.stderr)
                    self.assertNotIn(marker, denied.stdout)
                passed = self.cli(DRIVER, phase, *phase_args, "--database-reference", reference,
                                  "--node-modules", NODE_MODULES, cwd=stage / "tree")
                self.assertEqual(passed.returncode, 0, passed.stdout + passed.stderr)
                self.assertIn(marker, passed.stdout)

    def test_original_database_tag_runs_the_ordinary_suite_and_fixed_entry(self):
        self.exercise_database_source(DATABASE, f"IMAGE = {DATABASE!r}\n"
                                      'if __name__ == "__main__":\n'
                                      '    print("db-apply: GREEN — fictional database release")\n')

    def test_locked_dependency_source_runs_the_ordinary_suite_and_fixed_entry(self):
        self.exercise_database_source(LOCKED_DATABASE, LOCKED_ORACLE)

    def test_missing_baked_node_dependencies_are_an_infrastructure_failure(self):
        stage, prepared = self.prepare(self.pack())
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        refused = self.cli(DRIVER, "suite", "--group", 3, "--database-reference", DATABASE, "--node-modules", self.root / "missing", cwd=stage / "tree")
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

    def test_valid_archive_on_unsupported_unicode_database_reports_preparation_failure(self):
        image = self.pack()
        target = self.stage / "prepared"
        entry = ("import runpy, sys, unicodedata; unicodedata.unidata_version = '17.0.0'; "
                 "runpy.run_path(sys.argv.pop(1), run_name='__main__')")
        result = subprocess.run([sys.executable, "-I", "-c", entry, str(SUPERVISOR), "prepare",
                                 str(image), str(target)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 70)
        self.assertEqual(result.stderr.strip(), "guest workload: preparation, engine, or device failure")
        self.assertFalse(target.exists())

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

    def test_long_and_utf8_pax_paths_pack_extract_and_index_cleanly(self):
        long_name = "docs/" + "fictional-long-name-" * 6 + ".md"
        utf8_name = "docs/équipe.txt"
        self.write(long_name, "fictional long-path contents\n")
        self.write(utf8_name, "fictional utf8 contents\n")
        self.git(self.checkout, "add", long_name, utf8_name)
        self.git(self.checkout, "commit", "-qm", "Fictional PAX long and UTF-8 paths")
        self.sha = self.git(self.checkout, "rev-parse", "HEAD").strip()
        image = self.pack()
        stage, prepared = self.prepare(image, name="prepared-pax")
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        tree = stage / "tree"
        self.assertEqual((tree / long_name).read_bytes(), b"fictional long-path contents\n")
        self.assertEqual((tree / utf8_name).read_bytes(), b"fictional utf8 contents\n")
        self.assertEqual(self.git(tree, "ls-files", "-z"), self.git(self.checkout, "ls-files", "-z"))
        self.assertIn(long_name + "\0", self.git(tree, "ls-files", "-z"))

    def test_pax_negative_cases_are_refused(self):
        manifest_bytes = json.dumps(
            {"schema": "libration-job-input-1", "sha": self.sha, "job": "fixed", "group": None},
            separators=(",", ":"),
        ).encode("ascii") + b"\n"
        long_path = "tree/docs/" + "fictional-long-name-" * 6 + ".md"

        def write_raw(name, chunks):
            raw = b"".join(chunks)
            raw += bytes(2 * tarfile.BLOCKSIZE)
            raw += bytes(-len(raw) % tarfile.RECORDSIZE)
            target = self.stage / f"{name}.raw"
            target.write_bytes(raw)
            return target

        def ustar_block(path, data, mode=0o644):
            info = tarfile.TarInfo(path)
            info.mode = mode
            info.size = len(data)
            pad = -len(data) % tarfile.BLOCKSIZE
            return info.tobuf(format=tarfile.USTAR_FORMAT, encoding="utf-8", errors="strict") + data + bytes(pad)

        def pax_record(key, value):
            body = f" {key}={value}\n".encode("utf-8")
            length = len(body) + len(str(len(body)))
            while len(f"{length}".encode("ascii") + body) != length:
                length = len(f"{length}".encode("ascii") + body)
            return f"{length}".encode("ascii") + body

        def xhd_block(records, *, kind=tarfile.XHDTYPE, name="PaxHeader/fictional"):
            payload = b"".join(records)
            info = tarfile.TarInfo(name)
            info.type = kind
            info.size = len(payload)
            pad = -len(payload) % tarfile.BLOCKSIZE
            return info.tobuf(format=tarfile.USTAR_FORMAT, encoding="utf-8", errors="strict") + payload + bytes(pad)

        manifest_chunk = ustar_block("manifest.json", manifest_bytes, mode=0o444)
        canon_long = tarfile.TarInfo(long_path)
        canon_long.mode = 0o644
        canon_long.size = 4
        canon_long_hdr = canon_long.tobuf(format=tarfile.PAX_FORMAT, encoding="utf-8", errors="strict")
        long_data = b"ok!\n" + bytes(-4 % tarfile.BLOCKSIZE)

        # (a) Global PAX header (XGLTYPE)
        global_pax = write_raw("global-pax", [
            manifest_chunk,
            xhd_block([pax_record("path", long_path)], kind=tarfile.XGLTYPE),
            ustar_block("tree/src/example.txt", b"ok!\n"),
        ])
        # (b) Extra PAX key (mtime alongside path)
        extra_key = write_raw("extra-key", [
            manifest_chunk,
            xhd_block([pax_record("path", long_path), pax_record("mtime", "1")]),
            canon_long_hdr[-tarfile.BLOCKSIZE:],
            long_data,
        ])
        # (c) Unnecessary PAX header on a short ASCII path
        short_pax = write_raw("short-pax", [
            manifest_chunk,
            xhd_block([pax_record("path", "tree/src/example.txt")]),
            ustar_block("tree/src/example.txt", b"ok!\n"),
        ])
        # (d) Nested / duplicate PAX headers
        nested_pax = write_raw("nested-pax", [
            manifest_chunk,
            canon_long_hdr[:-tarfile.BLOCKSIZE],
            canon_long_hdr,
            long_data,
        ])
        # (e) Non-canonical / forged PAX header bytes (altered PaxHeader name)
        forged_pax = write_raw("forged-pax", [
            manifest_chunk,
            xhd_block([pax_record("path", long_path)], name="PaxHeader/forged"),
            canon_long_hdr[-tarfile.BLOCKSIZE:],
            long_data,
        ])
        # (f) PAX header on manifest.json
        manifest_pax = write_raw("manifest-pax", [
            xhd_block([pax_record("path", "manifest.json")]),
            manifest_chunk,
            ustar_block("tree/src/example.txt", b"ok!\n"),
        ])

        for label, image in (
            ("global", global_pax),
            ("extra-key", extra_key),
            ("short-pax", short_pax),
            ("nested-pax", nested_pax),
            ("forged-pax", forged_pax),
            ("manifest-pax", manifest_pax),
        ):
            with self.subTest(case=label):
                dest, refused = self.prepare(image, name=f"refused-{label}")
                self.assertEqual(refused.returncode, 70, refused.stdout + refused.stderr)
                self.assertFalse(dest.exists())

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


class DatabaseMetadata(unittest.TestCase):
    def test_legacy_and_oci_metadata_without_starting_docker(self):
        probe = r"""
import hashlib, json, sys
from unittest.mock import patch
sys.path.insert(0, sys.argv[1])
import supervisor as guest

workload, config_id, index = ("sha256:" + ch * 64 for ch in "123")
base = {"workload_image": workload, "database_image": config_id,
        **dict.fromkeys(guest.DEPENDENCIES, "a" * 64)}
raw = json.dumps({"schemaVersion": 2, "config": {"digest": config_id}}).encode()
child = "sha256:" + hashlib.sha256(raw).hexdigest()
locked = f"{guest.DATABASE}@{index}"
inspect = ("image", "inspect", "--format", "{{json .}}")

def image(identifier, media=None, repository=None):
    result = {"Id": identifier, "Os": "linux", "Architecture": "arm64"}
    if media:
        result["Descriptor"] = {"digest": identifier, "mediaType": media}
    if repository:
        result["RepoDigests"] = [repository]
    return result

legacy = base.copy()
guest.validate_config(legacy)
assert legacy["database_reference"] == guest.DATABASE
with patch.object(guest, "docker_json", side_effect=[image(workload), image(config_id)]) as cli:
    guest.verify_images(legacy)
    assert [call.args for call in cli.call_args_list] == [
        (*inspect, workload), (*inspect, guest.DATABASE)
    ]

pinned = dict(base, database_reference=locked, database_manifest=child)
guest.validate_config(pinned)
guest.verify_database_manifest(raw, child, config_id)
index_image = image(index, "application/vnd.oci.image.index.v1+json", f"pgvector/pgvector@{index}")
platform_image = image(child, "application/vnd.oci.image.manifest.v1+json")
with patch.object(guest, "docker_json", side_effect=[image(workload), index_image, platform_image]) as cli:
    guest.verify_images(pinned)
    assert [call.args for call in cli.call_args_list] == [
        (*inspect, workload), (*inspect, locked), (*inspect, "--platform", "linux/arm64", locked)
    ]

tag = dict(pinned, database_reference=guest.DATABASE)
guest.validate_config(tag)
with patch.object(guest, "docker_json", side_effect=[image(workload), platform_image]) as cli:
    guest.verify_images(tag)
    assert cli.call_args.args == (*inspect, "--platform", "linux/arm64", guest.DATABASE)

def refuse(action, *args):
    try:
        action(*args)
    except guest.Refusal:
        return
    raise AssertionError("unapproved database metadata was accepted")

refuse(guest.validate_config, dict(base, database_reference=locked))
refuse(guest.validate_config, dict(base, database_manifest=child))
refuse(guest.validate_config, dict(base, database_reference="registry.example.edu/pg18"))
refuse(guest.verify_database_manifest, raw + b" ", child, config_id)
refuse(guest.verify_database_manifest, raw, child, workload)
for wrong_index, wrong_child in (
    (dict(index_image, Id="sha256:" + "a" * 64), platform_image),
    (dict(index_image, RepoDigests=[f"another/example@{index}"]), platform_image),
    (index_image, dict(platform_image, Architecture="amd64")),
    (index_image, image(config_id, "application/vnd.oci.image.manifest.v1+json")),
):
    with patch.object(guest, "docker_json", side_effect=[image(workload), wrong_index, wrong_child]):
        refuse(guest.verify_images, pinned)

for job in ("suite", "fixed"):
    phases = [(0, b"fictional suite")] if job == "suite" else [(0, b"fictional oracle"), (0, b"fictional vitest")]
    with patch.object(guest, "docker_capture", side_effect=phases) as cli:
        guest.phases_for({"job": job, "group": 3}, pinned, "/fictional/work")
        command = cli.call_args_list[0].args
        assert command[command.index("--database-reference") + 1] == locked
        if job == "fixed":
            assert "--database-reference" not in cli.call_args_list[1].args
"""
        result = subprocess.run([sys.executable, "-I", "-c", probe, str(HERE)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
