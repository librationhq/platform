"""Verdict 3's witnesses for #1036 at 93b94ef0. Fictional data only; no filesystem tool runs here.

Every archive is built by hand, block by block, so that each test says exactly which header carries what.

ImporterDecisions   what recipe.populate_ext4 refuses and admits, shape by shape, and that nothing is built on
                    a refusal. Three breaks left the change's own tests green and fail here: a marker taken
                    from a global header, any hdrcharset value, and a check that reads the first member only.
RootImport          recipe.artifact refuses a guest archive whose writer left the marker out, before mke2fs
                    runs. The change's tests stayed green when the root import skipped the importer's check.
EarlyCheckIdentity  recipe.filesystem_preflight refuses a filesystem that gives either name another owner,
                    group or mode, or does not hold it, and runs e2fsck last. The change's tests stayed green
                    here with either check gone (the hosted Linux job alone sees e2fsck).
ReaderAgrees        each shape admitted above comes back from the system libarchive byte for byte (names,
                    link targets, owner, mode, contents), read in the environment the recipe gives mke2fs.
                    Skipped where no libarchive loads. Run on Darwin (Apple's libarchive 3.7.4), not on Linux.
OutsideGnuTar       one OPEN finding, marked as an expected failure: a pathname field the importer does not
                    read, in a shape GNU tar does not write for this build.

Run: python -B -m unittest discover -s road/runner/guest-image
"""
import ctypes.util
import gzip
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import Mock

import recipe

LIBARCHIVE = ctypes.util.find_library("archive")
COMPOSED, DECOMPOSED = "caf\u00e9.txt".encode(), "cafe\u0301.txt".encode()  # one word, two spellings
MARK = (b"hdrcharset", b"BINARY")
LONG = b"fictional-long-directory-name/" * 4  # 120 bytes: over the ustar name and link fields
RELEASE = "6.12.57+deb13-cloud-arm64"
ENGINE = "5:29.5.0-1~debian.13~trixie"
PACKAGES = {"containerd.io": "2.2.0-1~debian.13~trixie", "docker-ce": ENGINE, "docker-ce-cli": ENGINE,
            "docker-ce-rootless-extras": ENGINE, f"linux-image-{RELEASE}": "6.12.57-1"}
MKE2FS = ("/usr/bin/env", "LC_ALL=C.UTF-8", "mke2fs")


def block(name, *, kind=b"0", size=0, mode=0o644, uid=0, gid=0, target=b"", magic=b"ustar\x0000", damaged=False):
    """One 512-byte ustar header."""
    assert len(name) <= 100 and len(target) <= 100
    header = bytearray(512)
    header[0:len(name)] = name
    header[100:108], header[108:116], header[116:124] = b"%07o\0" % mode, b"%07o\0" % uid, b"%07o\0" % gid
    header[124:136], header[136:148] = b"%011o\0" % size, b"%011o\0" % 0
    header[148:156], header[156:157] = b" " * 8, kind
    header[157:157 + len(target)] = target
    header[257:265] = magic
    header[148:156] = b"%06o\0 " % (sum(header) + (7 if damaged else 0))
    return bytes(header)


def padded(data):
    return data + b"\0" * (-len(data) % 512)


def record(key, value):
    body = b" " + key + b"=" + value + b"\n"
    length = len(body) + 1
    while len(str(length)) + len(body) != length:
        length = len(str(length)) + len(body)
    return str(length).encode() + body


def extended(*records, kind=b"x"):
    """A PAX header: extended (x), Solaris extended (X) or global (g)."""
    body = b"".join(record(key, value) for key, value in records)
    return block(b"PaxHeaders/fictional", kind=kind, size=len(body)) + padded(body)


def path(value):
    return (b"path", value)


def link(value):
    return (b"linkpath", value)


def file(name, data=b"fictional\n", **fields):
    return block(name, size=len(data), **fields) + padded(data)


def gnu_long_name(name):
    return block(b"././@LongLink", kind=b"L", size=len(name) + 1, magic=b"ustar  \0") + padded(name + b"\0")


REFUSED = {
    "composed path, unmarked": [extended(path(COMPOSED)), file(b"a")],
    "decomposed path, unmarked": [extended(path(DECOMPOSED)), file(b"a")],
    "full-width lookalike path, unmarked": [extended(path("\uff43\uff41\uff46\uff45.txt".encode())), file(b"a")],
    "path over 100 bytes, unmarked": [extended(path(LONG + DECOMPOSED)), file(b"a")],
    "path that is not UTF-8, unmarked": [extended(path(b"caf\xe9-\xff\xfe.txt")), file(b"a")],
    "non-ASCII path over an ASCII ustar name, unmarked": [extended(path(DECOMPOSED)), file(b"ordinary.txt")],
    "symlink target over 100 bytes, unmarked":
        [extended(link(LONG + DECOMPOSED)), file(b"l", b"", kind=b"2", target=LONG[:100])],
    "hard link target in a PAX field, unmarked":
        [extended(path(DECOMPOSED), MARK), file(b"a"), extended(link(DECOMPOSED)), file(b"h", b"", kind=b"1", target=b"a")],
    "Solaris extended header, unmarked": [extended(path(DECOMPOSED), kind=b"X"), file(b"a")],
    # a check that stops after the first member lets this one through
    "the marker on the first member and not on the next":
        [extended(path(COMPOSED), MARK), file(b"a"), extended(path(DECOMPOSED)), file(b"b")],
    "the marker on the first two members and not on the third":
        [file(b"ordinary.txt"), extended(path(COMPOSED), MARK), file(b"a"), extended(path(DECOMPOSED)), file(b"b")],
    # a check that accepts any hdrcharset value lets these through; libarchive reads each as UTF-8
    "hdrcharset names UTF-8": [extended((b"hdrcharset", b"ISO-IR 10646 2000 UTF-8"), path(DECOMPOSED)), file(b"a")],
    "hdrcharset in lower case": [extended((b"hdrcharset", b"binary"), path(DECOMPOSED)), file(b"a")],
    "hdrcharset with a trailing space": [extended((b"hdrcharset", b"BINARY "), path(DECOMPOSED)), file(b"a")],
    "hdrcharset twice, the last one UTF-8":
        [extended(MARK, path(DECOMPOSED), (b"hdrcharset", b"ISO-IR 10646 2000 UTF-8")), file(b"a")],
    # a check that takes the marker from a global header lets this through; libarchive ignores global headers
    "the marker only in a global header": [extended(MARK, kind=b"g"), extended(path(COMPOSED)), file(b"a")],
}

# name -> (blocks, what a faithful reader returns: (path, hard link target, symlink target, uid, gid, mode, data))
ADMITTED = {
    "both spellings, marker first and marker last (GNU tar appends it)":
        ([extended(MARK, path(COMPOSED)), file(b"caf_.txt", b"fictional swan\n", uid=1000, gid=1000, mode=0o600),
          extended(path(DECOMPOSED), MARK), file(b"cafe_.txt", b"fictional wren\n", uid=1000, gid=1000, mode=0o600)],
         [(COMPOSED, None, None, 1000, 1000, 0o600, b"fictional swan\n"),
          (DECOMPOSED, None, None, 1000, 1000, 0o600, b"fictional wren\n")]),
    "a non-ASCII directory, a file in it, and a symlink with a non-ASCII name and a raw ustar target":
        ([extended(path(b"cafe\xcc\x81-dir/"), MARK), file(b"d/", b"", kind=b"5", mode=0o755),
          extended(path(b"cafe\xcc\x81-dir/" + COMPOSED), MARK), file(b"d/a", b"fictional swan\n"),
          extended(path(b"cafe\xcc\x81-dir/li\xcc\x81nk"), MARK), file(b"d/l", b"", kind=b"2", mode=0o777, target=DECOMPOSED)],
         [(b"cafe\xcc\x81-dir", None, None, 0, 0, 0o755, b""),
          (b"cafe\xcc\x81-dir/" + COMPOSED, None, None, 0, 0, 0o644, b"fictional swan\n"),
          (b"cafe\xcc\x81-dir/li\xcc\x81nk", None, DECOMPOSED, 0, 0, 0o777, b"")]),
    "a hard link to the decomposed name through the raw ustar field (GNU tar's form for a short target)":
        ([extended(path(DECOMPOSED), MARK), file(b"cafe_.txt", b"fictional wren\n"),
          extended(path(COMPOSED), MARK), file(b"caf_.txt", b"fictional swan\n"),
          file(b"hard", b"", kind=b"1", target=DECOMPOSED)],
         [(DECOMPOSED, None, None, 0, 0, 0o644, b"fictional wren\n"), (COMPOSED, None, None, 0, 0, 0o644, b"fictional swan\n"),
          (b"hard", DECOMPOSED, None, 0, 0, 0o644, b"")]),
    # GNU tar keeps the first 100 bytes of a long target in the ustar field beside the PAX record
    "a hard link and a symlink whose marked PAX targets are over 100 bytes":
        ([extended(path(LONG + DECOMPOSED), MARK), file(b"a", b"fictional wren\n"),
          extended(link(LONG + DECOMPOSED), MARK), file(b"hard", b"", kind=b"1", target=LONG[:100]),
          extended(link(LONG + COMPOSED), MARK), file(b"soft", b"", kind=b"2", mode=0o777, target=LONG[:100])],
         [(LONG + DECOMPOSED, None, None, 0, 0, 0o644, b"fictional wren\n"), (b"hard", LONG + DECOMPOSED, None, 0, 0, 0o644, b""),
          (b"soft", None, LONG + COMPOSED, 0, 0, 0o777, b"")]),
    "names that are not UTF-8: a marked PAX path and a raw ustar name":
        ([extended(path(b"caf\xe9-\xff\xfe.txt"), MARK), file(b"a"), file(b"\xff\xfe-raw.txt")],
         [(b"caf\xe9-\xff\xfe.txt", None, None, 0, 0, 0o644, b"fictional\n"), (b"\xff\xfe-raw.txt", None, None, 0, 0, 0o644, b"fictional\n")]),
    "lookalikes that stay apart: full-width letters, a ligature, the Kelvin sign":
        ([extended(MARK, path("\uff43\uff41\uff46\uff45.txt".encode())), file(b"a"), extended(MARK, path("\ufb01le.txt".encode())), file(b"b"),
          file(b"file.txt"), extended(MARK, path("\u212a.txt".encode())), file(b"c"), file(b"K.txt")],
         [(name, None, None, 0, 0, 0o644, b"fictional\n") for name in
          ("\uff43\uff41\uff46\uff45.txt".encode(), "\ufb01le.txt".encode(), b"file.txt", "\u212a.txt".encode(), b"K.txt")]),
    "newline, tab, backslash and control bytes: a ustar name and an unmarked ASCII PAX path over 100 bytes":
        ([file(b"a\nb\tc\\d\x7fe\x01.txt"), extended(path(LONG + b"a\nb\tc\\d\x7fe\x01.txt")), file(b"a")],
         [(b"a\nb\tc\\d\x7fe\x01.txt", None, None, 0, 0, 0o644, b"fictional\n"),
          (LONG + b"a\nb\tc\\d\x7fe\x01.txt", None, None, 0, 0, 0o644, b"fictional\n")]),
    "names that differ only in letter case, and a GNU long name with a non-ASCII part":
        ([file(b"Cafe.txt", b"fictional swan\n"), file(b"cafe.txt", b"fictional wren\n"),
          gnu_long_name(LONG + DECOMPOSED), file(b"a", magic=b"ustar  \0")],
         [(b"Cafe.txt", None, None, 0, 0, 0o644, b"fictional swan\n"), (b"cafe.txt", None, None, 0, 0, 0o644, b"fictional wren\n"),
          (LONG + DECOMPOSED, None, None, 0, 0, 0o644, b"fictional\n")]),
}

READER = r'''
import ctypes, json, locale, sys
libc = ctypes.CDLL(None)
libc.setlocale.restype, libc.setlocale.argtypes = ctypes.c_char_p, [ctypes.c_int, ctypes.c_char_p]
la, P = ctypes.CDLL(sys.argv[1]), ctypes.c_void_p
for name, result, arguments in (("archive_read_new", P, []), ("archive_read_support_format_tar", ctypes.c_int, [P]),
                                ("archive_read_open_filename", ctypes.c_int, [P, ctypes.c_char_p, ctypes.c_size_t]),
                                ("archive_read_next_header", ctypes.c_int, [P, ctypes.POINTER(P)]),
                                ("archive_read_data", ctypes.c_ssize_t, [P, P, ctypes.c_size_t]),
                                ("archive_entry_pathname", P, [P]), ("archive_entry_hardlink", P, [P]),
                                ("archive_entry_symlink", P, [P]), ("archive_entry_uid", ctypes.c_int64, [P]),
                                ("archive_entry_gid", ctypes.c_int64, [P]), ("archive_entry_mode", ctypes.c_uint, [P])):
    function = getattr(la, name)
    function.restype, function.argtypes = result, arguments
text = lambda pointer: ctypes.string_at(pointer).hex() if pointer else None
if not libc.setlocale(locale.LC_CTYPE, b""):
    sys.exit(77)  # the locale the recipe names is not installed on this machine
archive, entry, seen = la.archive_read_new(), P(), []
la.archive_read_support_format_tar(archive)
if la.archive_read_open_filename(archive, sys.argv[2].encode(), 10240):
    sys.exit("cannot open the archive")
while (status := la.archive_read_next_header(archive, ctypes.byref(entry))) != 1:
    if status:
        sys.exit("libarchive did not read a header cleanly: status %d" % status)
    data = ctypes.create_string_buffer(4096)
    size = la.archive_read_data(archive, data, len(data))
    seen.append([text(la.archive_entry_pathname(entry)), text(la.archive_entry_hardlink(entry)),
                 text(la.archive_entry_symlink(entry)), la.archive_entry_uid(entry), la.archive_entry_gid(entry),
                 la.archive_entry_mode(entry) & 0o7777, data.raw[:max(size, 0)].hex()])
print(json.dumps(seen))
'''


class Archives(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name)

    def archive(self, blocks):
        target = self.folder / "fictional.tar"
        target.write_bytes(b"".join(blocks) + b"\0" * 1024)
        return target


class ImporterDecisions(Archives):
    def test_each_unmarked_or_wrongly_marked_non_ascii_pax_field_is_refused_before_anything_is_built(self):
        for name, blocks in REFUSED.items():
            with self.subTest(shape=name):
                execute = Mock()
                with self.assertRaisesRegex(ValueError, "PAX"):
                    recipe.populate_ext4(self.archive(blocks), self.folder / "fictional.ext4", execute)
                execute.assert_not_called()

    def test_each_shape_that_keeps_its_bytes_is_admitted_and_built_once_in_the_utf8_locale(self):
        for name, (blocks, _) in ADMITTED.items():
            with self.subTest(shape=name):
                execute = Mock()
                recipe.populate_ext4(self.archive(blocks), self.folder / "fictional.ext4", execute)
                execute.assert_called_once()
                self.assertEqual(execute.call_args.args[:3], MKE2FS)


class RootImport(unittest.TestCase):
    def test_a_guest_archive_whose_writer_left_the_marker_out_is_refused_before_mke2fs(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        stage, calls = Path(scratch.name), []
        (stage / "inputs").mkdir()
        evidence = json.dumps({"packages": sorted(f"{name}={version}" for name, version in PACKAGES.items())}).encode()

        def root(target, kind):
            # GNU tar's shape for a non-ASCII name when TAR_OPTIONS never reached it: a PAX path, no marker.
            blocks = [file(b"./opt/libration/build-evidence.json", evidence)]
            if kind == "workload":
                blocks += [file(name, b"", kind=b"5", mode=0o755) for name in (b"./var", b"./run", b"./run/lock")]
                blocks += [file(b"./var/run", b"", kind=b"2", target=b"/run")]
            else:
                blocks += [file(f"./boot/vmlinuz-{RELEASE}".encode(), gzip.compress(b"\0" * 56 + b"ARM\x64" + b"fictional kernel")),
                           file(b"./boot/libration-initrd.img", b"fictional initrd"),
                           extended(path(b"./usr/share/fictional/" + COMPOSED)), file(b"./usr/share/fictional/caf_.txt", b"fictional swan\n"),
                           extended(path(b"./usr/share/fictional/" + DECOMPOSED)), file(b"./usr/share/fictional/cafe_.txt", b"fictional wren\n")]
            Path(target).write_bytes(b"".join(blocks) + b"\0" * 1024)

        def execute(*args, **_):
            calls.append(args)
            if recipe.MMDEBSTRAP in args and len(args) > 2:
                root(args[-2], "workload" if "bash,git" in " ".join(map(str, args)) else "guest")
            return subprocess.CompletedProcess(args, 0, stdout="fictional 1.0")

        pins = {"kernel_release": RELEASE, "apt_packages": PACKAGES, "database_reference": recipe.DATABASE,
                "images": {"postgres": {"arm64": "sha256:" + "2" * 64, "id": "sha256:" + "3" * 64}}}
        with self.assertRaisesRegex(ValueError, "PAX"):
            recipe.artifact(stage, stage / "inputs", stage / "deliverable", pins,
                            dict.fromkeys(recipe.DEPENDENCIES, "a" * 64), "b" * 64, execute)
        self.assertEqual(sum(recipe.MMDEBSTRAP in args for args in calls), 2, "both roots were bootstrapped first")
        self.assertEqual([args for args in calls if "mke2fs" in args], [], "no filesystem was made from the refused archive")


def debugfs_stat(mode, uid, gid):
    """One `debugfs -R "stat PATH"` answer in e2fsprogs 1.47.2's format strings, as test_attack_918 renders it."""
    return ("Inode: 12   Type: regular    Mode:  0%03o   Flags: 0x80000\n" % (mode & 0o7777) +
            "Generation: 0    Version: 0x00000000:00000001\n" +
            "User: %5d   Group: %5d   Project:     0   Size: 15\n" % (uid, gid))


class EarlyCheckIdentity(unittest.TestCase):
    """A stand-in filesystem that keeps both names and their contents, and gets one name's identity wrong."""

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name)

    def filesystem(self, wrong_name=None, change=None):
        held, self.calls = {}, []

        def execute(*args, **_):
            self.calls.append(args)
            if "-d" in args:
                with tarfile.open(args[-2]) as archive:
                    for member in archive:
                        held[member.name] = [archive.extractfile(member).read(), member.uid, member.gid, member.mode]
            elif args[0] == "debugfs":
                request, name = args[2].split(" /", 1)
                data, uid, gid, mode = held[name]
                if request == "cat":
                    return subprocess.CompletedProcess(args, 0, stdout=data)
                if name == wrong_name:
                    if change == "absent":  # debugfs prints "File not found by ext2_lookup" on stderr, nothing on stdout
                        return subprocess.CompletedProcess(args, 0, stdout="")
                    uid, gid, mode = {"owner": (0, gid, mode), "group": (uid, 0, mode), "mode": (uid, gid, 0o644),
                                      "setuid": (uid, gid, 0o4600)}[change]
                return subprocess.CompletedProcess(args, 0, stdout=debugfs_stat(mode, uid, gid))
            return subprocess.CompletedProcess(args, 0, stdout="")
        return execute

    def test_the_stand_in_filesystem_is_accepted_when_it_is_faithful_and_is_checked_last(self):
        recipe.filesystem_preflight(self.folder, self.filesystem())
        self.assertEqual(list(self.folder.iterdir()), [])
        self.assertEqual(self.calls[-1][:2], ("e2fsck", "-fn"), "the filesystem check ran after both names were read back")

    def test_a_wrong_owner_group_or_mode_on_either_name_is_refused(self):
        for name in ("caf\u00e9.txt", "cafe\u0301.txt"):
            for change in ("owner", "group", "mode", "setuid", "absent"):
                with self.subTest(name=name.encode(), change=change):
                    folder = self.folder / f"{len(name)}-{change}"
                    folder.mkdir()
                    with self.assertRaisesRegex(ValueError, "identity"):
                        recipe.filesystem_preflight(folder, self.filesystem(name, change))


def read_as_mke2fs_would(test, archive):
    """Admit `archive` through the importer, and read it with libarchive under the locale the importer names."""
    seen = []

    def execute(*args, **_):
        test.assertEqual(args[:3], MKE2FS)
        reader = test.folder / "reader.py"
        reader.write_text(READER)
        done = subprocess.run([*args[:2], sys.executable, "-I", reader, LIBARCHIVE, args[args.index("-d") + 1]],
                              env=recipe.BUILD_ENV, capture_output=True, text=True)
        if done.returncode == 77:
            test.skipTest("the locale the recipe gives mke2fs is not installed on this machine")
        test.assertEqual(done.returncode, 0, done.stderr)
        seen.extend(json.loads(done.stdout))
    recipe.populate_ext4(archive, test.folder / "fictional.ext4", execute)

    def plain(value):
        return None if value is None else bytes.fromhex(value)
    return [(plain(name).rstrip(b"/"), plain(hard), plain(soft), uid, gid, mode, bytes.fromhex(data))
            for name, hard, soft, uid, gid, mode, data in seen]


@unittest.skipUnless(LIBARCHIVE, "no libarchive can be loaded on this machine")
class ReaderAgrees(Archives):
    def test_every_admitted_shape_comes_back_from_libarchive_byte_for_byte(self):
        for name, (blocks, expected) in ADMITTED.items():
            with self.subTest(shape=name):
                self.assertEqual(read_as_mke2fs_would(self, self.archive(blocks)), expected)


class OutsideGnuTar(Archives):
    """libarchive takes a member's name from GNU.sparse.name when that record is present, and converts it from
    UTF-8 like `path`. The importer reads `path` and `linkpath` only. GNU tar writes the record only under
    --sparse, which this build does not pass, and then writes a non-ASCII `path` beside it."""
    SPARSE = [extended(path(b"GNUSparseFile.0/a"), (b"GNU.sparse.name", COMPOSED)), file(b"a", b"fictional swan\n"),
              extended(path(b"GNUSparseFile.0/b"), (b"GNU.sparse.name", DECOMPOSED)), file(b"b", b"fictional wren\n")]

    @unittest.expectedFailure
    def test_an_unmarked_non_ascii_gnu_sparse_name_is_refused(self):
        """EXPECTED_FAILURE: The guest archive comes from a writer other than GNU tar run without --sparse.
        EXPECTED_FAILURE_PATH: road/runner/guest-image/recipe.py
        """
        execute = Mock()
        with self.assertRaisesRegex(ValueError, "PAX"):
            recipe.populate_ext4(self.archive(self.SPARSE), self.folder / "fictional.ext4", execute)
        execute.assert_not_called()

    @unittest.skipUnless(LIBARCHIVE, "no libarchive can be loaded on this machine")
    @unittest.expectedFailure
    def test_two_spellings_in_gnu_sparse_name_reach_the_filesystem_as_two_names(self):
        """EXPECTED_FAILURE: The guest archive comes from a writer other than GNU tar run without --sparse.
        EXPECTED_FAILURE_PATH: road/runner/guest-image/recipe.py
        """
        try:
            names = [entry[0] for entry in read_as_mke2fs_would(self, self.archive(self.SPARSE))]
        except ValueError:
            return  # refused before anything is built: the other cure
        self.assertEqual(names, [COMPOSED, DECOMPOSED])


if __name__ == "__main__":
    unittest.main()
