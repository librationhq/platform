"""Build and apply a fictional packet, using the reviewed inventory and receipt readers."""

from compression import zstd
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import apply
import prepare


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SERVICE = Path(os.environ.get("LIBRATION_DEVICE_TEST_SERVICE", REPO / "road/runner/service/prepare.py"))
PRODUCT = Path(os.environ.get("LIBRATION_DEVICE_TEST_METADATA", REPO / "road/runner/guest-image/artifact_metadata.py"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def release(path, entries):
    with tarfile.open(path, "w:gz") as output:
        for name, data in entries.items():
            record = tarfile.TarInfo(name)
            record.mode = 0o755
            record.size = len(data)
            output.addfile(record, io.BytesIO(data))
    return sha(path.read_bytes())


class Packet(unittest.TestCase):
    def test_projector_uses_an_empty_graft_source_and_preserves_local_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory).resolve()
            prepare.git(repo, "init", "-q")
            local_grafts = repo / ".git/info/grafts"
            local_grafts.touch()
            with patch.dict(os.environ, {"GIT_GRAFT_FILE": str(local_grafts)}):
                selected = prepare.git(repo, "rev-parse", "--git-path", "info/grafts")
            self.assertEqual(os.fsdecode(selected).strip(), os.devnull)
            self.assertEqual(local_grafts.read_bytes(), b"")

    def test_plan_requires_every_source_in_exact_protected_ancestry(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory).resolve()
            prepare.git(repo, "init", "-q", "-b", "main")

            def commit(subject):
                prepare.git(repo, "-c", "user.name=Fictional", "-c", "user.email=fixture@example.edu",
                            "commit", "--allow-empty", "-qm", subject)
                return prepare.git(repo, "rev-parse", "HEAD").decode().strip()

            head = commit("Protected fictional fixture")
            prepare.git(repo, "checkout", "-qb", "other")
            other = commit("Separate fictional fixture")
            plan = {"protected_head": head, "sources": dict.fromkeys(prepare.SOURCE_KEYS, head),
                    "runner_uid": 501, "launcher_sha256": "a" * 64, "bridge_sha256": "b" * 64,
                    "image": {"head_sha": head, "run_id": 1, "run_attempt": 1, "inner_sha256": "c" * 64}}
            prepare.approved_plan(repo, plan)
            plan["sources"]["runtime"] = other
            with self.assertRaises(subprocess.CalledProcessError):
                prepare.approved_plan(repo, plan)

    def test_reviewed_receipt_and_inventory_produce_an_exact_inert_bundle(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            archive, python, launcher = (root / name for name in ("runner.tgz", "python.tgz", "launcher"))
            placeholder = b"fictional executable\n"
            runner_pin = release(archive, dict.fromkeys(("config.sh", "bin/Runner.Listener", "bin/Runner.Worker",
                                  "bin/RunnerService.js", "externals/node24/bin/node"), placeholder))
            python_pin = release(python, dict.fromkeys(("python/bin/python3.14", "python/lib/python3.14/os.py"), placeholder))
            launcher.write_bytes(placeholder)
            metadata = prepare.trusted_module("fixture-metadata", PRODUCT.read_bytes())
            service = prepare.trusted_module("fixture-service", SERVICE.read_bytes())
            service.RELEASE_SHA = runner_pin
            repo = root / "projection-repo"
            repo.mkdir()
            prepare.git(repo, "init", "-q", "-b", "main")

            def commit(subject):
                prepare.git(repo, "add", "--", "road", "tools")
                prepare.git(repo, "-c", "user.name=Fictional", "-c", "user.email=fixture@example.edu", "commit", "-qm", subject)
                return prepare.git(repo, "rev-parse", "HEAD").decode().strip()

            approved_blobs = {
                "road/runner/service/prepare.py": SERVICE.read_bytes(),
                "road/runner/guest-image/artifact_metadata.py": PRODUCT.read_bytes(),
                **{f"road/runner/device-install/{name}": (HERE / name).read_bytes()
                   for name in ("apply.py", "prepare.py", "register.sh")},
            }
            for role, name in prepare.KIT_PATHS:
                if role != "image":
                    path = repo / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(approved_blobs.get(name, placeholder))
            sources = commit("Fictional protected preparers")
            selection = apply.encoded({"workload_revision": sources})
            (repo / "road/runner/guest-image/selection.json").write_bytes(selection)
            protected = commit("Fictional protected selection")
            delivery = root / "delivery"
            delivery.mkdir()
            raw = b"fictional disk" + b"\0" * 8192
            assets = {"root.raw": sha(raw), "kernel.img": sha(b"fictional kernel"), "initrd.img": sha(b"fictional initrd")}
            contents = {"root.raw.zst": zstd.compress(raw), "kernel.img": b"fictional kernel", "initrd.img": b"fictional initrd"}
            for name, data in contents.items():
                (delivery / name).write_bytes(data)
            build = apply.encoded({"assets": assets, "transfer": {name: sha(data) for name, data in contents.items()},
                                   "uncompressed_root_bytes": len(raw)})
            (delivery / "build.json").write_bytes(build)
            provision = apply.encoded({"build_sha256": sha(build), "selection_sha256": sha(selection), "run": "71",
                                       "attempt": "2", "revision": protected, "workflow": metadata.WORKFLOW})
            (delivery / "provision.json").write_bytes(provision)
            repository = {"id": 17, "full_name": metadata.REPOSITORY, "private": True}
            run = {"id": 71, "run_attempt": 2, "repository": repository, "head_repository": repository,
                   "event": "push", "path": metadata.WORKFLOW, "head_branch": "main", "head_sha": protected,
                   "status": "completed", "conclusion": "success"}
            artifacts = {"total_count": 1, "artifacts": [{"id": 312, "expired": False,
                         "name": f"{metadata.ARTIFACT}-{protected}-2-{sha(provision)}", "workflow_run": {
                         "id": 71, "repository_id": 17, "head_repository_id": 17, "head_branch": "main",
                         "head_sha": protected}}]}
            plan = {"protected_head": protected, "sources": dict.fromkeys(prepare.SOURCE_KEYS, sources),
                    "runner_uid": max(501, os.getuid()), "launcher_sha256": sha(placeholder),
                    "bridge_sha256": sha(placeholder), "image": {"head_sha": protected, "run_id": 71,
                    "run_attempt": 2, "inner_sha256": sha(provision)}}
            kit_folder = root / "kit"
            kit_folder.mkdir()
            with self.assertRaisesRegex(ValueError, "exact completed private protected"):
                prepare.project(repo, {**plan, "image": dict(plan["image"], run_attempt=1)}, run, artifacts)
            with patch.object(subprocess, "check_output", wraps=subprocess.check_output) as reads:
                kit = prepare.project(repo, plan, run, artifacts)
            self.assertTrue(reads.call_args_list)
            for call in reads.call_args_list:
                self.assertIn("--no-replace-objects", call.args[0])
            kit_bytes = apply.encoded(kit)
            (kit_folder / "kit.json").write_bytes(kit_bytes)
            repo.rename(root / "disconnected-source")
            self.assertFalse(repo.exists())
            # Synthetic use by the workstation UID only after testing the real
            # projected account gate. The bundle applies to a private fixture.
            effective = os.getuid()
            options = SimpleNamespace(runner_archive=archive, python_archive=python, launcher=launcher, image=delivery)
            original_run = prepare.subprocess.run

            def system(args, **kwargs):
                if args[0] == "/usr/bin/codesign":
                    self.assertEqual(args[1:3], ["--verify", "--strict"])
                    return
                return original_run(args, **kwargs)

            with patch.multiple(prepare, RUNNER_ARCHIVE=runner_pin, PYTHON_ARCHIVE=python_pin, ROOT_BYTES=len(raw)), \
                    patch.object(prepare, "git", side_effect=AssertionError("assembly must stay offline")), \
                    patch.object(prepare, "trusted_module", side_effect=(service, metadata)), \
                    patch.object(prepare.subprocess, "run", side_effect=system), \
                    patch.dict(os.environ, {}, clear=True):
                with self.assertRaisesRegex(ValueError, "protected source kit digest differs"):
                    prepare.load_kit(kit_folder, "b" * 64)
                selected, accepted, blobs = prepare.load_kit(kit_folder, sha(kit_bytes))
                self.assertEqual(selected, plan)
                pin, scripts = prepare.prepare(options, root, {**selected, "runner_uid": effective}, accepted, blobs)
            packet = root / "bundle"
            self.assertEqual(scripts["register.sh"], sha((HERE / "register.sh").read_bytes()))
            target = root / "LibrationRunner"
            uid, gid = os.getuid(), os.getgid()
            config_pin = apply.install(packet, pin, target, uid, gid, uid, gid)
            self.assertEqual(config_pin, sha((target / apply.CONFIG).read_bytes()))
            self.assertEqual(json.loads((target / apply.CONFIG).read_bytes())["assets"], assets)
            self.assertEqual((target / prepare.HOST / "assets/root.raw").read_bytes(), raw)
            self.assertTrue((target / "launch-daemon.plist").is_file())
            self.assertFalse((target / "app/.runner").exists())
            (delivery / "root.raw.zst").write_bytes(b"changed fictional root")
            with self.assertRaisesRegex(ValueError, "delivery digest"):
                prepare.acquire_image(metadata, accepted, delivery, root / "changed", selection)

    def test_unpack_refuses_wrong_vendor_prefix_and_raw_sizes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            archive = root / "release.tgz"
            release(archive, {"another/bin/python3.14": b"fictional bytes"})
            with self.assertRaisesRegex(ValueError, "unexpected vendor archive entry"):
                apply.unpack_python(archive, root / "runtime")
            self.assertFalse((root / "runtime").exists())
            compressed = root / "disk.zst"
            compressed.write_bytes(zstd.compress(b"1234"))
            with self.assertRaisesRegex(ValueError, "raw root size or digest differs"):
                prepare.restore_root(compressed, root / "disk", sha(b"12"), 2)


if __name__ == "__main__":
    unittest.main()
