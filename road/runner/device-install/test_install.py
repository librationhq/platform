"""Fictional device delivery through the same copy and commit operation."""
import hashlib
import importlib.util
import base64
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tarfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve().parent


def module(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


class Installation(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name).resolve()
        self.target = self.folder / "LibrationRunner"
        self.bundle = self.folder / "bundle"
        self.payload = self.bundle / "payload"
        self.host = self.payload / "libexec/host-v1"
        self.host.mkdir(parents=True)
        for directory in ("app", "state"):
            (self.payload / directory).mkdir()
        (self.host / "config.json").write_bytes(b'{"fictional":"configuration"}\n')
        self.app = module("apply")
        self.uid, self.gid = os.getuid(), os.getgid()
        self.signed = {"runner_uid": self.uid, "config_sha256": hashlib.sha256(
            (self.host / "config.json").read_bytes()).hexdigest(), "image": {"fictional": True}, "sources": {}}
        self.pin = self.app.make_manifest(self.bundle, self.signed)

    def apply(self):
        return self.app.install(self.bundle, self.pin, self.target, self.uid, self.gid, self.uid, self.gid)

    def test_interrupted_publication_retries_and_repeat_is_exact(self):
        original = os.rename

        def interrupted(was, becomes):
            if becomes == self.target:
                raise InterruptedError("fictional interruption before publication")
            return original(was, becomes)

        with patch.object(self.app.os, "rename", side_effect=interrupted):
            with self.assertRaises(InterruptedError):
                self.apply()
        self.assertFalse(self.target.exists())
        # Like an interruption that killed the process before its finally block.
        pending = self.target.with_name(".LibrationRunner-incoming")
        pending.mkdir(mode=0o700, exist_ok=True)
        (pending / "partial").write_bytes(b"partial fictional bytes")
        self.assertEqual(self.apply(), self.signed["config_sha256"])
        self.assertFalse(pending.exists())
        self.assertEqual(self.apply(), self.signed["config_sha256"])
        self.assertEqual((self.target / "app/_work").stat().st_mode & 0o777, 0o700)
        self.assertEqual((self.target / "state/slot").stat().st_mode & 0o777, 0o700)
        self.assertFalse((self.target / "app/.runner").exists())

    def test_sealed_manifest_reserves_runtime_names_across_mac_aliases(self):
        entries = self.app.tree(self.payload)
        for name in ("app/.RUNNER", "app/_Work", "app/_TMP", "app/_DIAG",
                     "LISTENER.lock", "state/Slot", "state/.Registration-Import"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.app.validate_inventory({**entries, name: ["directory", 0o755]})
        with self.assertRaises(ValueError):
            self.app.validate_inventory({**entries, "app/Café": ["directory", 0o755],
                                         "app/Cafe\u0301": ["directory", 0o755]})

    def test_sealed_manifest_accepts_direct_vendor_alias_and_refuses_indirect_target(self):
        entries = self.app.tree(self.payload)
        entries.update({"app/bin": ["directory", 0o755], "app/lib": ["directory", 0o755],
                        "app/lib/tool": ["file", 0o755, "a" * 64],
                        "app/bin/tool": ["symlink", "../lib/tool"]})
        self.app.validate_inventory(entries)
        entries["app/bin/docs"] = ["symlink", "../lib"]
        entries["app/bin/readme"] = entries["app/readme"] = ["file", 0o644, "b" * 64]
        for target in ("tool", "docs/../readme"):
            with self.subTest(target=target), self.assertRaises(ValueError):
                self.app.validate_inventory({**entries, "app/bin/other": ["symlink", target]})

    def test_runtime_archives_screen_link_metadata_before_extraction(self):
        for vendor in ("python", "runner"):
            prefix = "python/" if vendor == "python" else ""
            archive = self.folder / (vendor + ".tar.gz")
            with tarfile.open(archive, "w:gz") as writer:
                writer.addfile(tarfile.TarInfo(prefix + "bin/tool"))
                for alias, target in (("current", "tool"), ("default", "current")):
                    entry = tarfile.TarInfo(prefix + "bin/" + alias)
                    entry.type, entry.linkname = tarfile.SYMTYPE, target
                    writer.addfile(entry)
            destination = self.folder / vendor
            with self.subTest(vendor=vendor), patch.object(self.app.subprocess, "run") as extract:
                with self.assertRaises(ValueError):
                    getattr(self.app, "unpack_" + vendor)(archive, destination)
                extract.assert_not_called()
                self.assertFalse(destination.exists())

    def test_unsafe_or_changed_delivery_never_publishes(self):
        config = self.host / "config.json"
        config.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "delivery digest"):
            self.apply()
        self.assertFalse(self.target.exists())
        config.unlink()
        config.symlink_to(self.bundle / "bundle.json")
        with self.assertRaises((OSError, ValueError)):
            self.apply()
        self.assertFalse(self.target.exists())

    def test_existing_changed_install_and_unsafe_prefix_are_preserved(self):
        self.apply()
        changed = self.target / "app/unexpected"
        changed.touch()
        with self.assertRaisesRegex(ValueError, "installed inventory"):
            self.apply()
        self.assertTrue(changed.exists())
        alias = self.folder / "alias"
        alias.symlink_to(self.target)
        with self.assertRaises((ValueError, OSError)):
            self.app.install(self.bundle, self.pin, alias / "other", self.uid, self.gid, self.uid, self.gid)
        self.assertFalse((self.target / "other").exists())

    def test_public_cli_cannot_install_from_workstation_identity(self):
        if self.uid != 0:
            with self.assertRaisesRegex(ValueError, "Mac administrator"):
                self.app.production_account()

    def test_unknown_pending_path_is_preserved(self):
        pending = self.target.with_name(".LibrationRunner-incoming")
        pending.mkdir(mode=0o700)
        contents = pending / "unowned"
        contents.touch()
        with self.assertRaises(OSError):
            self.apply()
        self.assertTrue(contents.is_file())

    def test_registration_retries_an_interrupted_import_without_replacing_state(self):
        self.apply()
        home = self.folder / "fictional-home"
        source = home / ".libration-runner/registration-2.338.2"
        source.mkdir(parents=True, mode=0o700)
        for name in self.app.RECORDS:
            record = source / name
            record.write_bytes(b"ordinary fictional placeholder\n")
            record.chmod(0o600)

        def import_fictional():
            self.app.import_registration(self.bundle, self.pin, self.uid, self.gid,
                                         self.target, home, self.uid, self.gid)

        original = os.rename

        def interrupted(path, dest):
            if dest.name == ".credentials":
                raise InterruptedError("fictional interruption after one record")
            return original(path, dest)

        with patch.object(self.app.os, "rename", side_effect=interrupted):
            with self.assertRaises(InterruptedError):
                import_fictional()
        self.assertTrue((self.target / "app/.runner").is_file())
        self.assertFalse((self.target / "app/.credentials").exists())
        import_fictional()
        import_fictional()
        ordinary = self.app.ordinary

        def reject_record_read(path, *args):
            self.assertNotIn(path.name, self.app.RECORDS)
            return ordinary(path, *args)

        with patch.object(self.app, "ordinary", side_effect=reject_record_read):
            with self.assertRaisesRegex(ValueError, "installed inventory differs"):
                self.apply()
        (source / ".runner").write_bytes(b"a different fictional placeholder\n")
        with self.assertRaisesRegex(ValueError, "existing registration record differs"):
            import_fictional()

    def test_registration_stage_retries_without_reusing_or_discarding_a_copy(self):
        archive = self.folder / "release.tar.gz"
        with tarfile.open(archive, "w:gz") as writer:
            data = b"ordinary fictional config script\n"
            record = tarfile.TarInfo("config.sh")
            record.mode, record.size = 0o755, len(data)
            writer.addfile(record, io.BytesIO(data))
        pin = hashlib.sha256(archive.read_bytes()).hexdigest()
        target = self.folder / self.app.REGISTRATION

        def stage(preserve=False):
            self.app.prepare_registration(self.folder, archive, pin, self.uid, preserve_unregistered=preserve)

        with patch.object(self.app.os, "rename", side_effect=InterruptedError("ordinary fictional interruption")):
            with self.assertRaises(InterruptedError):
                stage()
        self.assertFalse(target.exists())
        stage()
        with self.assertRaisesRegex(ValueError, "already exists and was preserved"):
            stage()
        stage(preserve=True)
        preserved, = self.folder.glob(".registration-preserved-*/registration/config.sh")
        self.assertEqual(preserved.read_bytes(), data)
        (target / ".runner").write_bytes(b"ordinary fictional registration state\n")
        with self.assertRaisesRegex(ValueError, "existing registration state was preserved"):
            stage(preserve=True)
        self.assertTrue((target / ".runner").exists())

    def bootstrap_fixture(self):
        kit = self.folder / "fictional-kit"
        kit.mkdir()
        scripts = {name: b"fictional script bytes\n" for name in ("apply.py", "prepare.py")}
        for name, data in scripts.items():
            (kit / name).write_bytes(data)
        receipt = self.app.encoded({"schema": "libration-device-kit-v1", "blobs": {
            f"road/runner/device-install/{name}": base64.b64encode(data).decode("ascii")
            for name, data in scripts.items()}, "receipt": {}})
        (kit / "kit.json").write_bytes(receipt)
        archive = self.folder / "fictional-python.tar.gz"
        with tarfile.open(archive, "w:gz") as output:
            for name in ("python/bin/python3.14", "python/lib/python3.14/pathlib/__init__.py"):
                data = b"ordinary fictional runtime\n"
                entry = tarfile.TarInfo(name)
                entry.mode, entry.size = 0o755, len(data)
                output.addfile(entry, io.BytesIO(data))
        pin = hashlib.sha256(archive.read_bytes()).hexdigest()
        args = SimpleNamespace(kit=kit, kit_sha256=hashlib.sha256(receipt).hexdigest(), python_archive=archive,
                               runner_archive=self.folder / "runner", launcher=self.folder / "launcher",
                               image=self.folder / "image", output=self.folder / "output")
        return args, pin

    def test_offline_bootstrap_copies_verified_inputs_and_discards_interrupted_scratch(self):
        args, pin = self.bootstrap_fixture()
        paths = []

        def child(command, **options):
            runtime, kit = map(Path, command[6:8])
            paths.append(runtime.parent.parent)
            self.assertEqual(command[:5], [runtime / "bin/python3.14", "-I", "-S", "-B", "-c"])
            self.assertEqual(options["env"], {"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
            self.assertEqual((kit / "kit.json").read_bytes(), (args.kit / "kit.json").read_bytes())
            self.assertEqual((kit / "apply.py").read_bytes(), (args.kit / "apply.py").read_bytes())
            self.assertEqual(Path(command[10]).read_bytes(), args.python_archive.read_bytes())
            self.assertEqual(options["cwd"].stat().st_mode & 0o777, 0o700)
            if len(paths) == 1:
                raise KeyboardInterrupt

        with self.assertRaises(KeyboardInterrupt):
            self.app.bootstrap_assemble(args, pin, launch=child)
        self.assertFalse(paths[0].exists())
        self.assertFalse(args.output.exists())
        self.app.bootstrap_assemble(args, pin, launch=child)
        self.assertNotEqual(paths[0], paths[1])
        self.assertFalse(paths[1].exists())

    def test_offline_bootstrap_refuses_changed_script_or_archive_before_launch(self):
        args, pin = self.bootstrap_fixture()
        script = args.kit / "prepare.py"
        previous = script.read_bytes()
        for path in (script, args.python_archive):
            with self.subTest(path=path.name), patch.object(self.app, "unpack_python") as unpack:
                path.write_bytes(b"changed fictional bytes")
                with self.assertRaisesRegex(ValueError, "delivery digest differs"):
                    self.app.bootstrap_assemble(args, pin, launch=self.fail)
                unpack.assert_not_called()
                self.assertFalse(list(self.folder.glob("device-bootstrap-*")))
                script.write_bytes(previous)

    def test_apple_entry_refuses_bad_pins_and_child_rejects_an_external_prefix(self):
        args, _ = self.bootstrap_fixture()
        marker = self.folder / "fictional-script-ran"
        (args.kit / "prepare.py").write_text(f"open({str(marker)!r}, 'w').close()\n")
        command = [self.app.APPLE_PYTHON, "-I", "-S", "-B", HERE / "apply.py", "bootstrap-assemble",
                   args.kit, args.kit_sha256, *(getattr(args, name) for name in self.app.ASSEMBLY_PATHS)]
        result = subprocess.run(command, capture_output=True, text=True, env={}, timeout=10)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("delivery digest differs", result.stderr)
        result = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", self.app.ASSEMBLY_ENTRY,
                                 self.folder / "private-runtime", args.kit],
                                capture_output=True, text=True, env={}, timeout=10)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("private Python version, prefix or standard library differs", result.stderr)
        self.assertFalse(marker.exists())
        self.assertFalse(args.output.exists())

    def test_documented_apple_entry_checks_the_script_before_interpreting_its_bytes(self):
        readme = (HERE / "README.md").read_text().split("## Assemble the physical packet", 1)[1]
        bootstrap = readme.split(" -I -S -B -c '\n", 1)[1].split("\n' ", 1)[0]
        script = self.folder / "fictional-apply.py"
        marker = self.folder / "fictional-script-ran"
        original = b"print('verified fictional entry')\n"
        script.write_bytes(original + f"open({str(marker)!r}, 'w').close()\n".encode())
        command = [self.app.APPLE_PYTHON, "-I", "-S", "-B", "-c", bootstrap, script,
                   hashlib.sha256(original).hexdigest()]
        result = subprocess.run(command, capture_output=True, text=True, env={}, timeout=10)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("device installer digest differs", result.stderr)
        self.assertFalse(marker.exists())
        script.write_bytes(original)
        result = subprocess.run(command, capture_output=True, text=True, env={}, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "verified fictional entry\n")


if __name__ == "__main__":
    unittest.main()
