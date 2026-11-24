"""Rehearse the exact #657 slot fixture using fictional state and no engine."""

import argparse
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from types import ModuleType, SimpleNamespace
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch

WITNESS = "test_runner_657_slot_fixture"
MARKER = b"Fictional parcel for example.edu\n"
IMAGE = "sha256:" + "b" * 64
CURRENT = "a" * 64
HELPER = "c" * 64
VOLUME = "libration-657-fixture-volume"
TAG = "libration-657-fixture:parcel"
SLEEPER = "libration-657-fixture-sleeper"

def load_pinned(name, filename):
    spec = importlib.util.spec_from_file_location(name, filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def prepare(args):
    global SCRATCH, slot_fixture, suite, PROJECTOR, READER, BAKED_DRIVER, KEEP_FICTIONAL_STDOUT
    KEEP_FICTIONAL_STDOUT = args.retain_fictional_stdout
    SCRATCH = args.scratch.resolve(strict=True)
    require = SCRATCH.stat()
    if not stat.S_ISDIR(require.st_mode) or require.st_uid != os.getuid() or require.st_mode & 0o077:
        raise SystemExit("supply an owner-only scratch directory")
    if any(SCRATCH.iterdir()):
        raise SystemExit("supply an empty scratch directory")
    candidate = args.candidate.resolve(strict=True)
    items = {
        "road/suite.py": (candidate / "road/suite.py",
                          "a904ca6b08bf6bf4195d8ccf7e02359e9402e3dba16a7b3563a729e047d76fd5"),
        "road/runner/slot_fixture.py": (candidate / "road/runner/slot_fixture.py",
                                        "cf055f97c6bd822ecf20a655dc7554a71ee15bb9b192684745363589e2c204bb"),
        "road/scan.py": (candidate / "road/scan.py",
                         "d658244020650a38b63e65224b378e0691ec137cb98b55715b6abd5485961051"),
        "road/suite_weights.tsv": (candidate / "road/suite_weights.tsv",
                                   "fddf8b92cf5efcc9cad3e1d781e1f75101647ff2a4a71592903eb142478ff161"),
        "road/runner/host-job/evidence.py": (args.projector,
                                            "2ab3c9fbf5c003fb6272e44b3818c7d6759423a0ad19b9529d895cea234ef5ac"),
        "tools/runner_shadow.py": (args.reader,
                                    "ac9221653d262f1a2e10b4f8f9f1d51a2f3f4ecd635d61f5863b6bd561a2bf8c"),
        "workload-reference.py": (args.workload_driver,
                                  "a154aa909e71972dcd9d83ce697f721ca4b67fadee43c81e468193f8f1135f9c"),
    }
    staged = SCRATCH / "verified-source"
    for relative, (path, expected) in items.items():
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise SystemExit(f"source digest differs for {relative}")
        destination = staged / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
    BAKED_DRIVER = (staged / "workload-reference.py").read_bytes()
    runner_package = ModuleType("runner")
    runner_package.__path__ = [str(staged / "road/runner")]
    sys.modules["runner"] = runner_package
    slot_fixture = load_pinned("runner.slot_fixture", staged / "road/runner/slot_fixture.py")
    runner_package.slot_fixture = slot_fixture
    suite = load_pinned("suite", staged / "road/suite.py")
    PROJECTOR = load_pinned("exact_projector", staged / "road/runner/host-job/evidence.py")
    READER = load_pinned("exact_880", staged / "tools/runner_shadow.py")


class FakeDocker:
    def __init__(self, broken=()):
        self.calls = []
        self.broken = broken
        self.volume = self.tag = self.sleeper = False
        self.file = b""
        self.volume_stamp = None
        self.volume_calls = []
        self.volume_responses = []
        self.reuse_on_create = False

    def volume_connection(self, host, *, timeout):
        assert host == "localhost" and timeout == 15
        closed = []
        def request(method, target):
            parsed = urlsplit(target)
            assert method == "GET" and parsed.path == "/v1.44/volumes"
            filters, = parse_qs(parsed.query)["filters"]
            assert json.loads(filters) == {"name": [f"^{VOLUME}$"]}
            self.volume_calls.append((method, target))
        def getresponse():
            result = {"Volumes": [{"Name": VOLUME, "Driver": "local", "Scope": "local",
                                   "Labels": {slot_fixture.VOLUME_LABEL: self.volume_stamp}}] if self.volume else [],
                      "Warnings": None}
            status, result = self.volume_responses.pop(0) if self.volume_responses else (200, result)
            if isinstance(result, OSError):
                raise result
            return SimpleNamespace(status=status, read=lambda n: json.dumps(result).encode()[:n])
        return SimpleNamespace(request=request, getresponse=getresponse, close=lambda: closed.append(True))

    def __call__(self, cmd, **kwargs):
        self.calls.append(cmd)
        assert cmd[:5] == ["/usr/bin/docker", "--config", "/opt/libration/slot-fixture-empty-client",
                           "--host", "unix:///var/run/docker.sock"]
        assert kwargs["env"] == {"HOME": "/opt/libration/slot-fixture-empty-client",
                                  "PATH": "/usr/bin:/bin", "LC_ALL": "C"}
        words = cmd[5:]
        top = tuple(words[:2])
        if self.broken and (self.broken == top or self.broken == ("info", "format") and words[0] == "info"):
            raise subprocess.CalledProcessError(1, cmd)
        formats = {"info": json.dumps(["name=rootless"]) + "\n",
                   "current": json.dumps([CURRENT, IMAGE, "/usr/local/bin/python3.14", True, False, "host"]) + "\n",
                   "image": json.dumps([IMAGE, "linux", "arm64"]) + "\n"}
        if words[0] == "info":
            return formats["info"].encode()
        if top == ("container", "ls") and f"--filter=ancestor={IMAGE}" in words:
            assert "--no-trunc" in words and "--filter=status=running" in words
            return (CURRENT + "\n").encode()
        if top == ("container", "inspect") and words[-1] == CURRENT:
            return formats["current"].encode()
        if top == ("image", "inspect"):
            assert words[-1] == "libration-workload:offline" or words[-1] == TAG and self.tag
            return formats["image"].encode()
        if top in (("image", "ls"), ("container", "ls")):
            assert "--no-trunc" in words and "--format={{.ID}}" in words
            if words[0] == "image":
                assert f"--filter=reference={TAG}" in words
                marker = IMAGE if self.tag else ""
            else:
                assert "--all" in words and f"--filter=name=^/{SLEEPER}$" in words
                marker = HELPER if self.sleeper else ""
            return (marker + "\n").encode() if marker else b""
        if top == ("volume", "create"):
            assert words[-1] == VOLUME and not self.volume
            self.volume = True
            label, = (word for word in words if word.startswith("--label=" + slot_fixture.VOLUME_LABEL + "="))
            self.volume_stamp = "f" * 32 if self.reuse_on_create else label.rsplit("=", 1)[1]
            return (VOLUME + "\n").encode()
        if top == ("image", "tag"):
            assert words[2:] == [IMAGE, TAG]
            self.tag = True
            return b""
        if words[0] == "run":
            assert "--pull=never" in words and "--network=none" in words and "--read-only" in words
            assert "--cap-drop=ALL" in words and "--security-opt=no-new-privileges" in words
            assert "--entrypoint=/bin/sleep" in words and words[-2:] == [IMAGE, str(slot_fixture.LIFETIME)]
            assert "--privileged" not in words and not any("type=bind" in w for w in words)
            assert any("type=volume" in w and VOLUME in w for w in words)
            assert not self.sleeper and self.volume
            self.sleeper = True
            return (HELPER + "\n").encode()
        if top == ("container", "inspect"):
            assert words[-1] == SLEEPER and self.sleeper
            return json.dumps([HELPER, True]).encode() + b"\n"
        if words[0] == "exec":
            assert words[1] == SLEEPER and self.sleeper
            if words[2:4] == ["/bin/sh", "-c"]:
                assert not self.file and "Fictional parcel for example.edu" in words[4]
                self.file = MARKER
                return b""
            if words[-1] == "/proc/1/cmdline":
                return b"/bin/sleep\x00" + str(slot_fixture.LIFETIME).encode() + b"\x00"
            assert words[-1] == "/slot-fixture/parcel.txt"
            return self.file
        raise AssertionError(words)


def successful_cli(fake):
    def run(cmd, **options):
        assert options["capture_output"] and options["check"]
        return subprocess.CompletedProcess(cmd, 0, fake(cmd, **options), b"")
    return run


def isolate(engine, commands):
    return (patch.object(slot_fixture, "confined", return_value=True),
            patch.object(slot_fixture.subprocess, "run", side_effect=commands),
            patch.object(slot_fixture, "VolumeConnection", side_effect=engine.volume_connection))


class SlotFixtureTest(unittest.TestCase):
    def setUp(self):
        no_cli = patch.object(slot_fixture.subprocess, "run", side_effect=AssertionError("real engine call refused"))
        no_socket = patch.object(slot_fixture.VolumeConnection, "connect", side_effect=AssertionError("real socket refused"))
        no_cli.start()
        self.addCleanup(no_cli.stop)
        no_socket.start()
        self.addCleanup(no_socket.stop)
        self.fresh_tree()

    def fresh_tree(self):
        scratch = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(scratch.cleanup)
        self.tree = Path(scratch.name)
        tests = self.tree / "packages/spine/tests"
        tests.mkdir(parents=True)
        for i in range(16):
            (tests / f"test_fictional_{i:02}.py").write_text(
                "import unittest\n"
                "class Parcel(unittest.TestCase):\n"
                "    def test_address(self):\n"
                "        self.assertEqual('example.edu', 'example.edu')\n"
            )

    def entry(self, engine, group="1/8", output=None, commands=None):
        if commands is None:
            commands = successful_cli(output or engine)
        confinement, client, socket = isolate(engine, commands)
        stream = io.StringIO()
        with confinement, client, socket, redirect_stdout(stream), redirect_stderr(stream):
            code = suite.main(["run", "--tree", str(self.tree), "--job", group, "--workers", "2"])
        return code, stream.getvalue()

    def assert_green(self, engine, group="1/8"):
        outcome, log = self.entry(engine, group=group)
        self.assertEqual(0, outcome, log)
        self.assertRegex(log, rf"(?m)^ROAD-SECONDS\t{WITNESS}\t[0-9]+\.[0-9]\t1$")
        self.assertRegex(log, rf"(?m)^ROAD-SUITE job={group} processes=2 modules=3 tests=3 seconds=[0-9]+ exits=0,0 ok$")
        self.assertEqual(MARKER, (self.tree / ".libration-657-slot-marker").read_bytes())
        self.assertEqual(MARKER, engine.file)
        self.assertTrue(engine.volume and engine.tag and engine.sleeper)
        return log

    def test_first_job_creates_all_witnesses_and_same_slot_refuses_inherited_tree(self):
        engine = FakeDocker()
        self.assert_green(engine)
        code, log = self.entry(engine)
        self.assertEqual(1, code, log)
        self.assertIn("worktree marker exists", log)
        self.assertNotIn("ROAD-SECONDS", log)

    def test_same_engine_refuses_each_inherited_named_object_with_clean_tree(self):
        for name in ("volume", "tag", "sleeper"):
            with self.subTest(name=name):
                engine = FakeDocker()
                setattr(engine, name, True)
                code, log = self.entry(engine)
                self.assertEqual(1, code, log)
                self.assertIn("marker exists", log)
                self.assertNotIn("ROAD-SECONDS", log)

    def test_adjacent_group_rehearsal_projects_scope_controls_and_recovers_in_fresh_state(self):
        for group in (1, 2):
            if group == 2:
                self.fresh_tree()
            engine = FakeDocker()
            log = self.assert_green(engine, group=f"{group}/8")
            projected = PROJECTOR.project("suite", 0, log.encode(), group, READER)
            modules, workers, failures = READER.suite_result(PROJECTOR.SuiteObservation(0, projected), group, 1)
            self.assertEqual([f"test_fictional_{2 * group - 2:02}", WITNESS, f"test_fictional_{2 * group - 1:02}"], modules)
            self.assertEqual({"tests": 1, "verdict": "success"}, workers[0]["modules"][WITNESS])
            self.assertEqual([2, 1], [sum(report["tests"] for report in worker["modules"].values()) for worker in workers])
            self.assertEqual([], failures)
            self.assertNotIn("Fictional parcel", "\n".join(projected))
            self.assertEqual(4, len(engine.volume_calls))
            self.assertEqual(1, len(set(engine.volume_calls)))
            for pred in (f"--filter=reference={TAG}", f"--filter=name=^/{SLEEPER}$"):
                matching = [tuple(cmd) for cmd in engine.calls if pred in cmd]
                self.assertEqual(3, len(matching))
                self.assertEqual(1, len(set(matching)))
            (SCRATCH / f"projected-suite-{group}.txt").write_text("\n".join(projected) + "\n")
            if KEEP_FICTIONAL_STDOUT:
                (SCRATCH / f"fictional-suite-{group}.txt").write_text(log)
            print(next(line for line in projected if line.startswith("ROAD-SECONDS\t" + WITNESS)))
            if group == 1:
                code, refusal = self.entry(engine, group="2/8")
                self.assertEqual(1, code, refusal)
                self.assertIn("worktree marker exists", refusal)
                with self.assertRaises(PROJECTOR.Refusal):
                    PROJECTOR.project("suite", 1, refusal.encode(), 2, READER)
                (SCRATCH / "reuse-refused.txt").write_text(refusal)

    def test_wrong_workload_or_ambiguous_running_workload_refuses_before_mutation(self):
        for multiple in (False, True):
            with self.subTest(multiple=multiple):
                engine = FakeDocker()

                def response(cmd, **options):
                    valid = engine(cmd, **options)
                    if multiple and f"--filter=ancestor={IMAGE}" in cmd:
                        return valid * 2
                    if not multiple and cmd[-1] == CURRENT:
                        return json.dumps([CURRENT, "sha256:" + "d" * 64, "/usr/local/bin/python3.14", True, False, "host"]).encode()
                    return valid

                code, log = self.entry(engine, output=response)
                self.assertEqual(1, code, log)
                self.assertNotIn("ROAD-SECONDS", log)
                self.assertFalse(engine.volume or engine.tag or engine.sleeper)

    def test_empty_volume_read_with_warnings_errors_or_unknown_reply_never_proves_absence(self):
        cases = ((200, {"Volumes": [], "Warnings": ["incomplete"]}),
                 (200, {"Volumes": []}),
                 (200, {"Volumes": [{"Name": VOLUME, "Driver": "local", "Scope": "local", "Labels": ["bad"]}],
                        "Warnings": None}),
                 (503, {"Volumes": [], "Warnings": None}),
                 (200, OSError("fictional inaccessible socket")))
        for case in cases:
            with self.subTest(case=case):
                engine = FakeDocker()
                engine.volume_responses.append(case)
                code, log = self.entry(engine)
                self.assertEqual(1, code, log)
                self.assertNotIn("ROAD-SECONDS", log)
                self.assertFalse(engine.volume or engine.tag or engine.sleeper)

    def test_empty_image_read_with_diagnostics_never_proves_absence(self):
        engine = FakeDocker()
        def warning(cmd, **options):
            stdout = engine(cmd, **options)
            stderr = b"fictional image catalogue was incomplete\n" if cmd[5:7] == ["image", "ls"] else b""
            return subprocess.CompletedProcess(cmd, 0, stdout, stderr)
        code, log = self.entry(engine, commands=warning)
        self.assertEqual(1, code, log)
        self.assertIn("scoped query returned diagnostics", log)
        self.assertNotIn("ROAD-SECONDS", log)
        self.assertFalse(engine.volume or engine.tag or engine.sleeper)

    def test_existing_empty_volume_returned_by_create_never_receives_the_marker(self):
        engine = FakeDocker()
        engine.reuse_on_create = True
        code, log = self.entry(engine)
        self.assertEqual(1, code, log)
        self.assertIn("fictional volume creation differed", log)
        self.assertTrue(engine.volume)
        self.assertEqual(b"", engine.file)
        self.assertFalse(engine.tag or engine.sleeper)

    def test_failed_engine_or_failed_scoped_read_is_never_absence(self):
        for failing in (("info", "format"), ("image", "ls")):
            with self.subTest(failing=failing):
                engine = FakeDocker(broken=failing)
                code, log = self.entry(engine)
                self.assertEqual(1, code, log)
                self.assertIn("guest engine command failed", log)
                self.assertNotIn("ROAD-SECONDS", log)
                self.assertFalse(engine.volume or engine.tag or engine.sleeper)

    def test_missing_end_witness_fails_without_projecting_a_green_count(self):
        engine = FakeDocker()
        def vanish(cmd, **kw):
            response = engine(cmd, **kw)
            if cmd[-1] == "/proc/1/cmdline" and engine.calls.count(cmd) == 2:
                return b""
            return response
        code, log = self.entry(engine, output=vanish)
        self.assertEqual(1, code, log)
        self.assertNotIn("ROAD-SECONDS", log)
        with self.assertRaises(PROJECTOR.Refusal):
            PROJECTOR.project("suite", 1, log.encode(), 1, READER)
        (SCRATCH / "verification-refused.txt").write_text(
            next(line for line in log.splitlines() if line.startswith("slot fixture refused:")) + "\n"
        )

    def test_full_mac_or_unclassified_linux_refuses_before_workers_or_engine(self):
        for platform, flags in (("darwin", self.hosted_flags()), ("linux", {}), ("linux", self.hosted_flags("ARM64"))):
            with self.subTest(platform=platform, flags=flags), patch.object(sys, "platform", platform), \
                    patch.object(os, "environ", flags), patch.object(os, "uname", return_value=SimpleNamespace(machine="x86_64")), \
                    patch.object(slot_fixture.subprocess, "run", side_effect=AssertionError("engine called")), \
                    patch.object(suite, "run_group", side_effect=RuntimeError("workers started")):
                stream = io.StringIO()
                with redirect_stdout(stream), redirect_stderr(stream):
                    code = suite.main(["run", "--tree", str(self.tree), "--job", "1/8", "--workers", "2"])
                self.assertEqual(1, code, stream.getvalue())
                self.assertIn("verified guest or GitHub-hosted Linux", stream.getvalue())
                self.assertNotIn("ROAD-SECONDS", stream.getvalue())

    def hosted_flags(self, architecture="X64"):
        return {"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "github-hosted", "RUNNER_OS": "Linux",
                "RUNNER_ARCH": architecture, "GITHUB_WORKSPACE": str(self.tree)}

    def test_verified_hosted_linux_uses_only_normal_workers_without_witness(self):
        stream = io.StringIO()

        def normal_worker(tree, modules, worker, echo):
            self.assertEqual(str(self.tree), tree)
            self.assertTrue(all(module.startswith("test_fictional_") for module in modules))
            return 0, len(modules), {module: [0.1, 1] for module in modules}, []

        with patch.object(sys, "platform", "linux"), patch.object(os, "environ", self.hosted_flags()), \
                patch.object(os, "uname", return_value=SimpleNamespace(machine="x86_64")), \
                patch.object(slot_fixture.subprocess, "run", side_effect=AssertionError("engine called")), \
                patch.object(suite, "run_group", side_effect=normal_worker) as workers, \
                redirect_stdout(stream), redirect_stderr(stream):
            code = suite.main(["run", "--tree", str(self.tree), "--job", "1/8", "--workers", "2"])
        self.assertEqual(0, code, stream.getvalue())
        self.assertEqual(2, workers.call_count)
        self.assertNotIn(WITNESS, stream.getvalue())

    def test_narrow_mac_suite_can_run_only_the_ordinary_fictional_tree_without_engine(self):
        stream = io.StringIO()
        with patch.object(sys, "platform", "darwin"), \
                patch.object(slot_fixture.subprocess, "run", side_effect=AssertionError("engine called")), \
                redirect_stdout(stream), redirect_stderr(stream):
            code = suite.main(["run", "--tree", str(self.tree), "--job", "1/1", "--workers", "1"])
        self.assertEqual(0, code, stream.getvalue())
        self.assertNotIn(WITNESS, stream.getvalue())

    def test_positive_and_mismatched_guest_gate_using_only_fictional_runtime_metadata(self):
        root = slot_fixture.WORKTREE
        driver = slot_fixture.DRIVER
        socket = slot_fixture.SOCKET
        expected_argv = ["/usr/local/bin/python3.14", "-I", str(driver), "suite", "--node-modules",
                         "/opt/libration/node_modules", "--database-reference",
                         "pgvector/pgvector:pg18", "--group", "1", ""]
        argv = "\0".join(expected_argv).encode()
        pinned = BAKED_DRIVER

        def resolve(path, **options):
            if path == socket:
                return Path("/run/docker.sock")
            self.assertEqual(root, path)
            return root

        def lstat(path):
            if path == driver:
                return SimpleNamespace(st_mode=stat.S_IFREG | 0o644, st_uid=0, st_gid=0, st_size=len(pinned))
            self.assertEqual(Path(slot_fixture.CLIENT), path)
            raise FileNotFoundError

        def pathstat(path):
            self.assertEqual(socket, path)
            return SimpleNamespace(st_mode=stat.S_IFSOCK | 0o660, st_uid=0, st_gid=0)

        def text(path):
            if path == Path("/proc/self/status"):
                return "CapEff:\t0000000000000000\nNoNewPrivs:\t1\n"
            self.assertEqual(Path("/proc/self/mountinfo"), path)
            return "1 2 0:1 / /worktree rw - ext4 /dev/vda rw\n2 1 0:1 /socket /run/docker.sock rw - tmpfs tmpfs rw\n"

        def open_parent(path, mode):
            self.assertEqual(Path("/proc/543/cmdline"), path)
            self.assertEqual("rb", mode)
            return io.BytesIO(argv)

        with patch.object(sys, "platform", "linux"), patch.object(Path, "cwd", return_value=root), \
                patch.object(Path, "resolve", resolve), patch.object(Path, "lstat", lstat), \
                patch.object(Path, "stat", pathstat), patch.object(Path, "read_text", text), \
                patch.object(Path, "read_bytes", return_value=pinned), patch.object(Path, "open", open_parent), \
                patch.object(os, "getppid", return_value=543), patch.object(os, "geteuid", return_value=0), \
                patch.object(os, "getegid", return_value=0), \
                patch.object(os, "statvfs", return_value=SimpleNamespace(f_flag=os.ST_RDONLY)), \
                patch.object(os, "uname", return_value=SimpleNamespace(machine="aarch64", nodename="fictional-guest")):
            self.assertIs(True, slot_fixture.confined(root, 1, 8, 2))
            with self.assertRaisesRegex(slot_fixture.Refusal, "protected parent workload invocation differs"):
                slot_fixture.confined(root, 2, 8, 2)
            with patch.object(Path, "read_bytes", return_value=b"different"), \
                    self.assertRaisesRegex(slot_fixture.Refusal, "baked workload driver differs"):
                slot_fixture.confined(root, 1, 8, 2)
            with patch.object(Path, "read_text", return_value="CapEff:\t1\nNoNewPrivs:\t0\n"), \
                    self.assertRaisesRegex(slot_fixture.Refusal, "guest capabilities or no-new-privileges differ"):
                slot_fixture.confined(root, 1, 8, 2)

    def test_guest_path_with_missing_prerequisite_fails_before_any_client(self):
        stream = io.StringIO()
        with patch.object(sys, "platform", "linux"), patch.object(slot_fixture, "WORKTREE", Path.cwd()), \
                patch.object(slot_fixture.subprocess, "run", side_effect=AssertionError("client called")), \
                redirect_stdout(stream), redirect_stderr(stream):
            code = suite.main(["run", "--tree", str(self.tree), "--job", "1/8", "--workers", "2"])
        self.assertEqual(1, code, stream.getvalue())
        self.assertNotIn("ROAD-SECONDS", stream.getvalue())


def main():
    if not sys.flags.isolated or not sys.flags.no_site:
        raise SystemExit("use Python -I -S -B with an empty environment")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--projector", type=Path, required=True)
    parser.add_argument("--reader", type=Path, required=True)
    parser.add_argument("--workload-driver", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--retain-fictional-stdout", action="store_true",
                        help="keep only this rehearsal's two successful fictional suite outputs for private framing")
    prepare(parser.parse_args())
    unittest.main(argv=[sys.argv[0]], verbosity=2)


if __name__ == "__main__":
    main()
