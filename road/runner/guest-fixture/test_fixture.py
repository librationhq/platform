"""Exercise synthetic image building and receipt generation with ordinary files."""

import gzip
import hashlib
import io
from pathlib import Path
import struct
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

import stage_debian


HERE = Path(__file__).resolve().parent


class FixtureTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name)

    def build(self, name):
        output = self.scratch / name
        subprocess.run([sys.executable, HERE / "build.py", output], check=True, capture_output=True)
        return output

    def test_offline_artifacts_reproduce_and_root_is_fat12(self):
        first = self.build("first")
        second = self.build("second")
        self.assertEqual((first / "SHA256SUMS").read_bytes(), (second / "SHA256SUMS").read_bytes())
        names = set()
        for line in (first / "SHA256SUMS").read_text().splitlines():
            digest, name = line.split("  ")
            names.add(name)
            self.assertEqual(hashlib.sha256((first / name).read_bytes()).hexdigest(), digest)
        self.assertEqual(names, {"root.raw", "success.raw", "failure.raw", "missing.raw", "initrd-source.cpio.gz"})
        root = (first / "root.raw").read_bytes()
        self.assertEqual(len(root), 2880 * 512)
        self.assertEqual(root[54:62], b"FAT12   ")
        self.assertEqual(root[510:512], b"\x55\xaa")
        self.assertEqual((first / "root.raw").stat().st_mode & 0o777, 0o444)

    def test_source_initramfs_decodes_without_vendor_executables(self):
        output = self.build("source")
        archive = gzip.decompress((output / "initrd-source.cpio.gz").read_bytes())
        listing = subprocess.run(["cpio", "-it"], input=archive, check=True, capture_output=True)
        self.assertEqual(set(listing.stdout.decode().splitlines()),
                         {"bin", "dev", "modules", "mnt", "proc", "sys", "init", "witness.sh"})
        self.assertFalse((output / "initrd.img").exists())
        self.assertFalse((output / "kernel.img").exists())

    def test_same_witness_emits_success_failure_or_no_receipt(self):
        inputs = self.build("inputs")
        statuses = {"success": 0, "failure": 1, "missing": None}
        for kind, status in statuses.items():
            with self.subTest(kind=kind):
                volume = self.scratch / kind
                volume.mkdir()
                disk = inputs / f"{kind}.raw"
                before = disk.read_bytes()
                self.assertEqual(len(before), 512)
                result = subprocess.run(["/bin/sh", HERE / "witness.sh", disk, volume],
                                        check=True, capture_output=True)
                self.assertEqual(disk.read_bytes(), before)
                self.assertEqual((volume / "fixture.txt").read_text(), "fictional visit recorded\n")
                if status is None:
                    self.assertEqual(result.stdout, b"")
                    continue
                header, verdict, length = struct.unpack(">15sBI", result.stdout[:20])
                self.assertEqual(header, b"LIBRATION-VM-1\n")
                self.assertEqual(verdict, status)
                self.assertEqual(length, len(result.stdout[20:]))
                self.assertIn(b"fixture status=", result.stdout[20:])

    def test_existing_guest_marker_cannot_emit_a_receipt(self):
        output = self.build("stale")
        mountpoint = self.scratch / "volume"
        mountpoint.mkdir()
        marker = mountpoint / "fixture.txt"
        marker.write_text("fictional stale marker\n")
        result = subprocess.run(["/bin/sh", HERE / "witness.sh", output / "success.raw", mountpoint],
                                capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(marker.read_text(), "fictional stale marker\n")

    def test_unpinned_vendor_manifest_is_refused_before_output(self):
        vendor = self.scratch / "vendor"
        vendor.mkdir()
        (vendor / "vendor.json").write_text('{"files": {}}\n')
        output = self.scratch / "unverified"
        command = [sys.executable, HERE / "build.py", output, "--vendor", vendor, "--vendor-sha256", "0" * 64]
        result = subprocess.run(command, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"vendor manifest digest mismatch", result.stderr)
        self.assertFalse(output.exists())

    def test_selected_debian_archive_member_must_be_regular(self):
        stream = io.BytesIO()
        item = tarfile.TarInfo("./usr/bin/busybox")
        item.type = tarfile.SYMTYPE
        item.linkname = "synthetic-target"
        with tarfile.open(fileobj=stream, mode="w") as archive:
            archive.addfile(item)
        stream.seek(0)
        with patch.object(stage_debian.subprocess, "Popen") as process:
            process.return_value.__enter__.return_value.stdout = stream
            with self.assertRaisesRegex(ValueError, "bounded regular Debian archive member"):
                stage_debian.read_package(self.scratch / "fictional.deb", self.scratch, kernel=False)
        self.assertEqual(list(self.scratch.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
