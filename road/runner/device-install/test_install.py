"""Fictional device delivery through the same copy and commit operation."""
import hashlib
import importlib.util
import io
import os
from pathlib import Path
import tempfile
import tarfile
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


if __name__ == "__main__":
    unittest.main()
