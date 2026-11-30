"""Attack on #1036: a UTF-8 guest path that the tar import rewrites is sealed into the image, unseen by the preflight.

#1036 runs both tar-to-ext4 imports under LC_ALL=C.UTF-8, so libarchive now converts each PAX `path` record from
UTF-8 to a UTF-8 locale instead of refusing it. The libarchive this module loads normalizes Unicode as it converts a
pathname it reads. Darwin's 3.7.4 does, from composed to decomposed. Whether the builder's libarchive does so was not
run here. The preflight's fixture name, `ordinary-λ-file`, has no decomposition, so it reads back byte for byte under
either normal form. The preflight therefore cannot tell a reader that keeps names from one that rewrites them.

The fixture drives `recipe.filesystem_preflight` and then `recipe.artifact`, in the order `recipe.build` calls them,
with the environment `provision_image.build` passes (BUILD_ENV with a tools directory first on PATH). The tools are
stand-ins. Each is a small program run through the recipe's own `/usr/bin/env LC_ALL=C.UTF-8 mke2fs` command. The
stand-in mke2fs calls setlocale(LC_CTYPE, "") as e2fsprogs does. It then reads every header with the system
libarchive. It refuses a header that is not ARCHIVE_OK, as #1036 reports the hosted import refused one under
LC_ALL=C. It records the name that archive_entry_pathname returns, with its owner and mode. No ext4 image is
written, nothing is mounted, and nothing is downloaded. The test is skipped where no libarchive can be loaded.
Fictional data only.

Run: python3 -m unittest discover -s road/runner/guest-image -v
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
    files[path.hex()] = [la.archive_entry_uid(entry), la.archive_entry_gid(entry), la.archive_entry_mode(entry)]
with open(disk, "w") as image:
    json.dump(files, image)
'''

DEBUGFS = r'''
import json, os, sys
request, image = sys.argv[2], sys.argv[3]
found = json.load(open(image)).get(os.fsencode(request.split(" ", 1)[1]).lstrip(b"/").hex())
if not found:
    sys.exit(print("stat: File not found by ext2_lookup", file=sys.stderr))
uid, gid, mode = found
print("Inode: 12   Type: regular    Mode:  0%03o   Flags: 0x80000\n" % (mode & 0o7777) +
      "User: %5d   Group: %5d   Project:     0   Size: 35" % (uid, gid))
'''

E2FSCK = 'print("Pass 1: Checking inodes, blocks, and sizes\\nPass 5: Checking group summary information")\n'
ZSTD = 'import sys\nif "-o" in sys.argv:\n    open(sys.argv[-1], "wb").write(b"fictional zstd frame")\n'


def add(archive, name, data=b"fictional\n", uid=0, mode=0o644):
    info = tarfile.TarInfo(name)
    info.size, info.uid, info.gid, info.mode = len(data), uid, uid, mode
    archive.addfile(info, io.BytesIO(data))


def rootfs(path, kind):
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
        for name in GUEST_NAMES:
            add(archive, "./" + name, b"fictional guest file\n", 1000, 0o640)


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
        if str(args[0]) == recipe.MMDEBSTRAP:
            if len(args) > 2:
                rootfs(Path(args[-2]), "workload" if "bash,git" in " ".join(map(str, args)) else "guest")
            return subprocess.CompletedProcess(args, 0, stdout="mmdebstrap stand-in")
        return subprocess.run(args, check=True, env=self.env, **kwargs)

    @unittest.expectedFailure
    def test_a_guest_path_the_import_rewrites_is_refused_or_kept_byte_for_byte(self):
        """A UTF-8 guest path is either stored with its own bytes or the build stops loudly.

        Found (#1036, independent fallback review): on the system libarchive this module loads (Darwin's 3.7.4), the
        preflight passes and the guest import stores the composed fictional name in decomposed form. An image would
        be sealed under different path bytes than the guest archive holds. This leaves the runner no worse than main:
        under LC_ALL=C, main refuses every non-ASCII PAX path and seals no image.
        EXPECTED_FAILURE: The builder's ext4 import either keeps every UTF-8 guest path byte for byte, or the preflight or import refuses loudly a path it would rewrite. The fault is real only under a condition nobody has said holds: the builder's libarchive normalizes names under the UTF-8 locale, and the guest root holds a name that is not already in that form. Whether Ubuntu's libarchive on the ubuntu-26.04-arm builder composes decomposed names was NOT RUN here.
        EXPECTED_FAILURE_PATH: road/runner/guest-image/recipe.py
        """
        (self.stage / "inputs").mkdir()
        pins = {"kernel_release": RELEASE, "apt_packages": PACKAGES, "database_reference": recipe.DATABASE,
                "images": {"postgres": {"arm64": "sha256:" + "2" * 64, "id": "sha256:" + "3" * 64}}}
        try:
            recipe.filesystem_preflight(self.stage, self.execute)
            recipe.artifact(self.stage, self.stage / "inputs", self.stage / "deliverable", pins,
                            dict.fromkeys(recipe.DEPENDENCIES, "a" * 64), "b" * 64, self.execute)
        except (ValueError, subprocess.CalledProcessError):
            return  # refused loudly: no image is sealed
        image = json.loads((self.stage / "root.raw").read_text())
        self.assertEqual(image.get(b"usr/bin/newuidmap".hex()), [0, 0, 0o104755])  # the import ran
        rewritten = [name for name in GUEST_NAMES if name.encode().hex() not in image]
        self.assertEqual(rewritten, [], "the image was sealed with these fictional guest paths rewritten")


if __name__ == "__main__":
    unittest.main()
