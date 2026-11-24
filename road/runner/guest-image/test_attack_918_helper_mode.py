"""Attack on #918 (head 0faa19fb): the native build's check of the rootless ID helpers reads debugfs's stat output.

e2fsprogs prints an inode's mode as `Mode:  0%03o` of `i_mode & 07777` (debugfs/debugfs.c, internal_dump_inode, at
tag v1.47.2, the version the README names for the ubuntu-26.04-arm builder), so a root-owned setuid helper is
printed `Mode:  04755`. `recipe.artifact` accepts a helper only when `Mode:\\s+4[0-7]{3}\\b` matches, which that
line never does. The build is driven here through `recipe.artifact` with fictional stand-ins for mmdebstrap,
mke2fs, e2fsck, debugfs and zstd (no download, no filesystem tool, no root); the stand-in debugfs prints the
helpers exactly as upstream's format strings do. Fictional data only.

Run: python3 -m unittest discover -s road/runner/guest-image -v
"""
import gzip
import io
import json
from pathlib import Path
import tarfile
import tempfile
from types import SimpleNamespace
import unittest

import recipe

RELEASE = "6.12.57+deb13-cloud-arm64"
ENGINE = "5:29.5.0-1~debian.13~trixie"
PACKAGES = {"containerd.io": "2.2.0-1~debian.13~trixie", "docker-ce": ENGINE, "docker-ce-cli": ENGINE,
            "docker-ce-rootless-extras": ENGINE, f"linux-image-{RELEASE}": "6.12.57-1"}


def debugfs_stat(mode, uid, gid, size=48896, inode=1234):
    """One `debugfs -R "stat PATH"` answer, in e2fsprogs v1.47.2's own format strings (debugfs.c:851-868)."""
    return ("Inode: %u   Type: %s    " % (inode, "regular") +
            "Mode:  0%03o   Flags: 0x%x\n" % (mode & 0o7777, 0x80000) +
            "Generation: %u    Version: 0x%08x:%08x\n" % (0, 0, 1) +
            "User: %5d   Group: %5d" % (uid, gid) + "   Project: %5d" % 0 + "   Size: " + "%u\n" % size)


def rootfs(path, kind):
    evidence = json.dumps({"packages": sorted(f"{name}={version}" for name, version in PACKAGES.items())}).encode()
    with tarfile.open(path, "w") as archive:
        def add(name, data):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
        add("./opt/libration/build-evidence.json", evidence)
        if kind == "workload":
            add("./run/docker.sock", b"")
        else:
            add(f"./boot/vmlinuz-{RELEASE}", gzip.compress(b"\0" * 56 + b"ARM\x64" + b"fictional kernel"))
            add("./boot/libration-initrd.img", b"fictional initrd")


def stand_ins(helper_mode, helper_uid):
    def execute(*args, **_):
        name = str(args[0])
        if name == "mmdebstrap" and len(args) > 2:
            rootfs(Path(args[-2]), "workload" if "bash,git" in " ".join(map(str, args)) else "guest")
        elif name == "mke2fs" and "-d" in args:
            Path(args[-1]).write_bytes(b"fictional ext4 image")
        elif name == "debugfs":
            stat = args[2]
            if stat.startswith("stat /usr/bin/new"):
                return SimpleNamespace(stdout=debugfs_stat(helper_mode, helper_uid, helper_uid))
            return SimpleNamespace(stdout=debugfs_stat(0o600, 1000, 1000, size=35))
        elif name == "zstd" and "-o" in args:
            Path(args[-1]).write_bytes(b"fictional zstd frame")
        return SimpleNamespace(stdout=f"{name} fictional 1.0")
    return execute


class RootlessHelperMode(unittest.TestCase):
    def build(self, helper_mode, helper_uid=0):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        stage = Path(scratch.name)
        (stage / "inputs").mkdir()
        pins = {"kernel_release": RELEASE, "apt_packages": PACKAGES, "database_reference": recipe.DATABASE,
                "images": {"postgres": {"arm64": "sha256:" + "2" * 64, "id": "sha256:" + "3" * 64}}}
        dependencies = dict.fromkeys(recipe.DEPENDENCIES, "a" * 64)
        output = stage / "deliverable"
        recipe.artifact(stage, stage / "inputs", output, pins, dependencies, "b" * 64, stand_ins(helper_mode, helper_uid))
        return output

    def test_upstream_rendering_is_what_the_preflight_already_reads(self):
        # The same tool's line for the preflight's 0600 file: the preflight's own pattern accepts it.
        self.assertRegex(debugfs_stat(0o600, 1000, 1000), r"\bUser:\s+1000\s+Group:\s+1000\b")
        self.assertRegex(debugfs_stat(0o600, 1000, 1000), r"\bMode:\s+0600\b")
        self.assertIn("Mode:  04755", debugfs_stat(0o4755, 0, 0))

    @unittest.expectedFailure
    def test_root_owned_setuid_helpers_as_debugfs_prints_them_are_accepted(self):
        """EXPECTED_FAILURE: The protected native build accepts root-owned setuid rootless ID helpers as debugfs prints them (Mode:  04755); it waits for the first native build, which nothing runs before the protected selection and the #916 image workflow land.
        EXPECTED_FAILURE_PATH: road/runner/guest-image/recipe.py
        EXPECTED_FAILURE_PATH: road/runner/guest-image/selection.json
        EXPECTED_FAILURE_PATH: .github/workflows/runner-guest-image.yml
        """
        output = self.build(0o4755)
        self.assertEqual(set(json.loads((output / "build.json").read_text())["transfer"]),
                         {"kernel.img", "initrd.img", "root.raw.zst"})

    def test_helper_without_setuid_is_still_refused(self):
        with self.assertRaisesRegex(ValueError, "setuid bit is absent"):
            self.build(0o755)

    def test_setuid_helper_not_owned_by_root_is_still_refused(self):
        with self.assertRaisesRegex(ValueError, "setuid bit is absent"):
            self.build(0o4755, helper_uid=1000)


if __name__ == "__main__":
    unittest.main()
