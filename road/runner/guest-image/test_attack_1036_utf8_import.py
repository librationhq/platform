"""Buildout's #1036 path-rewrite witness, using the system libarchive and fictional tool stand-ins.

The stand-in for mmdebstrap models its GNU tar output, including per-member binary headers when the
recipe requests them. The stand-in mke2fs reads each path and its data with the system libarchive
under the recipe's actual command environment. Both stages must finish and keep the original bytes.
The hosted Linux fast job separately exercises a real ext4 image.
"""
import ctypes.util
import gzip
import io
import json
import locale
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest

import recipe

LIBARCHIVE = ctypes.util.find_library("archive")
RELEASE = "6.12.57+deb13-cloud-arm64"
ENGINE = "5:29.5.0-1~debian.13~trixie"
PACKAGES = {"containerd.io": "2.2.0-1~debian.13~trixie", "docker-ce": ENGINE, "docker-ce-cli": ENGINE,
            "docker-ce-rootless-extras": ENGINE, f"linux-image-{RELEASE}": "6.12.57-1"}
# The same fictional word in both canonical forms: a normalizing reader changes one of them.
GUEST_NAMES = ("usr/share/fictional/café-composed.txt", "usr/share/fictional/café-decomposed.txt")

MKE2FS = r'''
import ctypes, json, os, sys
libc = ctypes.CDLL(None)
libc.setlocale.restype, libc.setlocale.argtypes = ctypes.c_char_p, [ctypes.c_int, ctypes.c_char_p]
la = ctypes.CDLL(sys.argv[1])
for name, res, args in (("archive_read_new", ctypes.c_void_p, []),
                        ("archive_read_support_format_all", ctypes.c_int, [ctypes.c_void_p]),
                        ("archive_read_open_filename", ctypes.c_int, [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t]),
                        ("archive_read_next_header", ctypes.c_int, [ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]),
                        ("archive_read_data", ctypes.c_ssize_t, [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t]),
                        ("archive_entry_pathname", ctypes.c_void_p, [ctypes.c_void_p]),
                        ("archive_entry_uid", ctypes.c_int64, [ctypes.c_void_p]),
                        ("archive_entry_gid", ctypes.c_int64, [ctypes.c_void_p]),
                        ("archive_entry_mode", ctypes.c_uint, [ctypes.c_void_p]),
                        ("archive_error_string", ctypes.c_char_p, [ctypes.c_void_p])):
    function = getattr(la, name)
    function.restype, function.argtypes = res, args
args = sys.argv[2:]
if args == ["-V"]:
    sys.exit(print("mke2fs stand-in"))
libc.setlocale({lc_ctype}, b"")
source, disk = args[args.index("-d") + 1], args[-1]
archive, entry, files = la.archive_read_new(), ctypes.c_void_p(), {{}}
la.archive_read_support_format_all(archive)
if la.archive_read_open_filename(archive, os.fsencode(source), 10240):
    sys.exit("cannot open the archive")
while (status := la.archive_read_next_header(archive, ctypes.byref(entry))) != 1:
    if status:
        sys.exit("cannot read archive header: " + la.archive_error_string(archive).decode())
    path = ctypes.string_at(la.archive_entry_pathname(entry)).removeprefix(b"./")
    content = ctypes.create_string_buffer(1024)
    size = la.archive_read_data(archive, content, len(content))
    if not 0 <= size < len(content):
        sys.exit("unexpected fictional member size")
    files[path.hex()] = [la.archive_entry_uid(entry), la.archive_entry_gid(entry), la.archive_entry_mode(entry),
                         content.raw[:size].hex()]
with open(disk, "w") as image:
    json.dump(files, image)
'''

DEBUGFS = r'''
import json, os, sys
request, image = sys.argv[2], sys.argv[3]
found = json.load(open(image)).get(os.fsencode(request.split(" ", 1)[1]).lstrip(b"/").hex())
if not found:
    sys.exit(print("stat: File not found by ext2_lookup", file=sys.stderr))
uid, gid, mode, content = found
if request.startswith("cat /"):
    sys.stdout.buffer.write(bytes.fromhex(content))
    sys.exit(0)
print("Inode: 12   Type: regular    Mode:  0%03o   Flags: 0x80000\n" % (mode & 0o7777) +
      "User: %5d   Group: %5d   Project:     0   Size: 35" % (uid, gid))
'''

E2FSCK = 'print("Pass 1: Checking inodes, blocks, and sizes\\nPass 5: Checking group summary information")\n'
ZSTD = 'import sys\nif "-o" in sys.argv:\n    open(sys.argv[-1], "wb").write(b"fictional zstd frame")\n'


def add(archive, name, data=b"fictional\n", uid=0, mode=0o644, binary_names=False):
    info = tarfile.TarInfo(name)
    if binary_names:
        info.pax_headers["hdrcharset"] = "BINARY"
    info.size, info.uid, info.gid, info.mode = len(data), uid, uid, mode
    archive.addfile(info, io.BytesIO(data))


def rootfs(path, kind, binary_names):
    evidence = json.dumps({"packages": sorted(f"{name}={version}" for name, version in PACKAGES.items())}).encode()
    with tarfile.open(path, "w") as archive:  # PAX, as mmdebstrap's tar writes a non-ASCII name
        add(archive, "./opt/libration/build-evidence.json", evidence)
        if kind == "workload":
            for name in ("./var", "./run", "./run/lock"):
                directory = tarfile.TarInfo(name)
                directory.type = tarfile.DIRTYPE
                archive.addfile(directory)
            alias = tarfile.TarInfo("./var/run")
            alias.type, alias.linkname = tarfile.SYMTYPE, "/run"
            archive.addfile(alias)
            return
        add(archive, f"./boot/vmlinuz-{RELEASE}", gzip.compress(b"\0" * 56 + b"ARM\x64" + b"fictional kernel"))
        add(archive, "./boot/libration-initrd.img", b"fictional initrd")
        for helper in ("newuidmap", "newgidmap"):
            add(archive, f"./usr/bin/{helper}", b"fictional helper", 0, 0o4755)
        for i, name in enumerate(GUEST_NAMES):
            add(archive, "./" + name, f"fictional guest file {i}\n".encode(), 1000, 0o640, binary_names)


@unittest.skipUnless(LIBARCHIVE, "no libarchive can be loaded on this machine")
class RewrittenGuestPath(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.stage = Path(scratch.name)
        tools = self.stage / "tools"
        tools.mkdir()
        programs = {"mke2fs": (MKE2FS.format(lc_ctype=locale.LC_CTYPE), [LIBARCHIVE]),
                    "debugfs": (DEBUGFS, []), "e2fsck": (E2FSCK, []), "zstd": (ZSTD, [])}
        for name, (source, extra) in programs.items():
            (tools / f"{name}.py").write_text(source)
            wrapper = tools / name
            words = " ".join(f'"{word}"' for word in (sys.executable, "-I", tools / f"{name}.py", *extra))
            wrapper.write_text(f'#!/bin/sh\nexec {words} "$@"\n')
            wrapper.chmod(0o755)
        self.env = {**recipe.BUILD_ENV, "PATH": f"{tools}:{recipe.BUILD_ENV['PATH']}"}

    def execute(self, *args, **kwargs):
        if recipe.MMDEBSTRAP in args:
            if len(args) > 2:
                binary = args[:3] == ("/usr/bin/env", "TAR_OPTIONS=--pax-option=hdrcharset:=BINARY", recipe.MMDEBSTRAP)
                rootfs(Path(args[-2]), "workload" if "bash,git" in " ".join(map(str, args)) else "guest", binary)
            return subprocess.CompletedProcess(args, 0, stdout="mmdebstrap stand-in")
        return subprocess.run(args, check=True, env=self.env, **kwargs)

    def test_guest_paths_and_contents_are_imported_byte_for_byte(self):
        (self.stage / "inputs").mkdir()
        pins = {"kernel_release": RELEASE, "apt_packages": PACKAGES, "database_reference": recipe.DATABASE,
                "images": {"postgres": {"arm64": "sha256:" + "2" * 64, "id": "sha256:" + "3" * 64}}}
        recipe.filesystem_preflight(self.stage, self.execute)
        recipe.artifact(self.stage, self.stage / "inputs", self.stage / "deliverable", pins,
                        dict.fromkeys(recipe.DEPENDENCIES, "a" * 64), "b" * 64, self.execute)
        image = json.loads((self.stage / "root.raw").read_text())
        self.assertEqual(image[b"usr/bin/newuidmap".hex()][:3], [0, 0, 0o104755])
        for i, name in enumerate(GUEST_NAMES):
            self.assertEqual(image[name.encode().hex()],
                             [1000, 1000, 0o100640, f"fictional guest file {i}\n".encode().hex()])


if __name__ == "__main__":
    unittest.main()
