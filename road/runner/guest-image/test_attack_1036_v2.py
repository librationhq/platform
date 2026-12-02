"""Attack on #1036, second verdict, confirmed at ac41a9d: one archive, two readers.

`recipe.populate_ext4` reads the guest archive with Python's tarfile and asks for the per-member binary marker on a
non-ASCII PAX `path`, `linkpath` or `GNU.sparse.name`. mke2fs then reads the same bytes with libarchive under
`LC_ALL=C.UTF-8`: the locale in which libarchive rewrites an unmarked UTF-8 name to one Unicode form (NFC on Linux,
NFD on Darwin) and reports success. Where the two readers disagree about what the archive holds, an unmarked name
passes the guard and is rewritten, which is the merge #1036 exists to prevent.

At 93b94ef three hand-made archives got through. ac41a9d refuses all three, and the first test below keeps it so with
the archives themselves. Four more get through at ac41a9d, each made only of member types the guard admits: the two
readers still disagree about where a member's data ends. The supported writers (the pinned GNU tar and the recipe's
own preflight) make none of the seven, so what remains is OPEN and its test is an expected failure.

The stand-in for mke2fs is the system libarchive, read as e2fsprogs reads it: the character set from the command's
own environment, the tar format, the plain pathname accessor, a stop at any status other than success. It runs under
the command line the recipe itself issues. Every archive is fictional and made here, byte by byte.
"""
import ctypes.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import recipe

LIBARCHIVE = ctypes.util.find_library("archive")
SPELLINGS = ("café.txt".encode(), "café.txt".encode())  # one fictional name, composed and decomposed
MARKER = (b"hdrcharset", b"BINARY")

MKE2FS = r'''
import ctypes, json, locale, os, sys
libc = ctypes.CDLL(None)
libc.setlocale.restype, libc.setlocale.argtypes = ctypes.c_char_p, [ctypes.c_int, ctypes.c_char_p]
la = ctypes.CDLL(sys.argv[1])
for name, res, args in (("archive_read_new", ctypes.c_void_p, []),
                        ("archive_read_support_format_tar", ctypes.c_int, [ctypes.c_void_p]),
                        ("archive_read_open_filename", ctypes.c_int, [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t]),
                        ("archive_read_next_header", ctypes.c_int, [ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]),
                        ("archive_read_data_skip", ctypes.c_int, [ctypes.c_void_p]),
                        ("archive_entry_pathname", ctypes.c_void_p, [ctypes.c_void_p]),
                        ("archive_error_string", ctypes.c_char_p, [ctypes.c_void_p])):
    function = getattr(la, name)
    function.restype, function.argtypes = res, args
args = sys.argv[2:]
libc.setlocale(locale.LC_CTYPE, b"")
source, disk = args[args.index("-d") + 1], args[-1]
archive, entry, image = la.archive_read_new(), ctypes.c_void_p(), {"stopped": None, "paths": []}
la.archive_read_support_format_tar(archive)
if la.archive_read_open_filename(archive, os.fsencode(source), 10240):
    image["stopped"] = "cannot open the archive"
while not image["stopped"] and (status := la.archive_read_next_header(archive, ctypes.byref(entry))) != 1:
    if status:
        image["stopped"] = "cannot read archive header: " + (la.archive_error_string(archive) or b"").decode("utf-8", "replace")
        break
    image["paths"].append(ctypes.string_at(la.archive_entry_pathname(entry)).hex())
    la.archive_read_data_skip(archive)
with open(disk, "w") as file:
    json.dump(image, file)
'''


def header(name, kind=b"0", size=0, uid=b"0000000\0", link=b"", extended=False):
    block = bytearray(512)
    block[0:len(name)] = name
    block[100:108], block[108:116], block[116:124] = b"0000644\0", uid, b"0000000\0"
    block[124:136], block[136:148] = b"%011o\0" % size, b"%011o\0" % 0
    block[148:156], block[156:157], block[257:265] = b" " * 8, kind, b"ustar\x0000"
    block[157:157 + len(link)] = link
    block[482] = extended  # tarfile reads this byte of a type S header as "one more block follows"
    block[148:156] = b"%06o\0 " % sum(block)
    return bytes(block)


def padded(data):
    return data + b"\0" * (-len(data) % 512)


def member(name, data=b"fictional\n", **fields):
    return header(name, size=len(data), **fields) + padded(data)


def record(key, value):
    line = b" " + key + b"=" + value + b"\n"
    length = len(line) + 1
    while len(str(length)) + len(line) != length:
        length = len(str(length)) + len(line)
    return str(length).encode() + line


def pax(*records):
    return member(b"PaxHeaders/fictional", b"".join(record(key, value) for key, value in records), kind=b"x")


def finish(*parts):
    return b"".join(parts) + b"\0" * 1024


def refused_since_ac41a9d(name):
    """The three archives of the first witness: the PAX pathname `name` has no binary marker."""
    yield ("the pathname is in GNU.sparse.name", [name],
           finish(pax((b"GNU.sparse.name", name), (b"path", b"plain.txt")), member(b"plain.txt")))
    yield ("tarfile ends at a number libarchive reads as zero", [b"first", b"second", name],
           finish(member(b"first"), member(b"second", uid=b"zzzzzzz\0"), pax((b"path", name)), member(b"x")))
    yield ("tarfile skips the blocks a volume header claims; libarchive reads them", [name, b"after"],
           finish(header(b"volume", b"V", size=2048), pax((b"path", name)), member(b"x"), member(b"after")))


def still_unmarked(name):
    """Four more, from admitted member types alone. In each, tarfile takes the unmarked header for a member's data."""
    hidden = pax((b"path", name)) + member(b"x")  # 2048 bytes: an unmarked PAX pathname and its member
    path = record(b"path", name)
    yield ("a regular file named like a directory has a size: libarchive gives it no data",
           [b"decoy/", name, b"x", b"after"], finish(header(b"decoy/", size=2048), hidden, member(b"after")))
    yield ("the same, the directory-like name given as an ASCII PAX path",
           [b"decoy/", b"decoy", name, b"x", b"after"],
           finish(pax((b"path", b"decoy/")), header(b"d", size=2048), hidden, member(b"after")))
    yield ("a hard link has a size: in a PAX archive libarchive skips that data, tarfile does not",
           [b"first", b"h", b"decoy", name, b"x"],
           finish(pax((b"comment", b"fictional")), member(b"first"), header(b"h", b"1", size=512, link=b"first"),
                  header(b"decoy", size=1024), header(b"PaxHeaders/x", b"x", size=len(path)), padded(path), header(b"x")))
    yield ("a type S member in a POSIX header says one more block follows: only tarfile reads it",
           [b"sparse", path, name, b"x"],
           finish(header(b"sparse", b"S", size=1024, extended=True), bytes(1024),
                  header(b"PaxHeaders/x", b"x", size=len(path)), header(path), header(b"x")))


@unittest.skipUnless(LIBARCHIVE, "no libarchive can be loaded on this machine")
class TwoReadersOfOneArchive(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.stage = Path(scratch.name)
        tools = self.stage / "tools"
        tools.mkdir()
        (tools / "mke2fs.py").write_text(MKE2FS)
        words = " ".join(f'"{word}"' for word in (sys.executable, "-I", tools / "mke2fs.py", LIBARCHIVE))
        (tools / "mke2fs").write_text(f'#!/bin/sh\nexec {words} "$@"\n')
        (tools / "mke2fs").chmod(0o755)
        self.env = {**recipe.BUILD_ENV, "PATH": f"{tools}:{recipe.BUILD_ENV['PATH']}"}
        self.commands = []

    def execute(self, *args, **kwargs):
        self.commands.append(args)
        return subprocess.run(args, check=True, env=self.env, **kwargs)

    def imported(self, contents, guard=True):
        """What reaches the image: ("refused", why), ("stopped", why) or ("imported", [names])."""
        archive, disk = self.stage / "guest.tar", self.stage / "guest.raw"
        archive.write_bytes(contents)
        if guard:
            try:
                recipe.populate_ext4(archive, disk, self.execute)
            except ValueError as error:
                return "refused", str(error)
        else:  # the recipe's own command line, as it issued it for an archive it accepted
            command = self.commands[-1]
            self.execute(*command[:command.index("-d") + 1], archive, disk)
        image = json.loads(disk.read_text())
        disk.unlink()
        if image["stopped"]:
            return "stopped", image["stopped"]
        return "imported", [bytes.fromhex(path) for path in image["paths"]]

    def rewrites_here(self):
        """Does this machine's libarchive rewrite an unmarked PAX name under the recipe's command line?"""
        self.assertEqual(self.imported(finish(member(b"plain.txt"))), ("imported", [b"plain.txt"]))
        seen = [self.imported(finish(pax((b"path", name)), member(b"x")), guard=False) for name in SPELLINGS]
        return any(outcome == "imported" and names != [name] for (outcome, names), name in zip(seen, SPELLINGS))

    def rewritten(self, shapes):
        """Of these archives, those the guard accepts and the importer then imports under a name they do not hold."""
        found = []
        for name in SPELLINGS:
            for shape, written, contents in shapes(name):
                outcome, names = self.imported(contents)
                if outcome == "imported" and not set(names) <= set(written):
                    found.append((shape, written, names))
        return found

    def test_marked_names_are_kept_and_an_unmarked_path_is_refused(self):
        # The same harness, on what #1036 does claim: GNU tar's record order (the marker last), then no marker.
        marked = finish(*(part for name in SPELLINGS for part in (pax((b"path", name), MARKER), member(b"x"))))
        self.assertEqual(self.imported(marked), ("imported", list(SPELLINGS)))
        for name in SPELLINGS:
            before = len(self.commands)
            outcome, why = self.imported(finish(pax((b"path", name)), member(b"x")))
            self.assertEqual((outcome, len(self.commands)), ("refused", before), why)
            self.assertIn("PAX", why)

    def test_the_three_archives_of_the_first_witness_stay_refused(self):
        if not self.rewrites_here():
            self.skipTest("this machine's libarchive does not rewrite an unmarked name under the recipe's locale")
        self.assertEqual(self.rewritten(refused_since_ac41a9d), [])
        for name in SPELLINGS:  # and refused by the guard itself, before the importer runs
            for shape, _, contents in refused_since_ac41a9d(name):
                before = len(self.commands)
                self.assertEqual((self.imported(contents)[0], len(self.commands)), ("refused", before), shape)

    @unittest.expectedFailure
    def test_no_archive_the_guard_accepts_is_rewritten_by_the_importer(self):
        """EXPECTED_FAILURE: The guest archive comes from a writer other than the pinned GNU tar or the recipe's own preflight.
        EXPECTED_FAILURE_PATH: road/runner/guest-image/recipe.py
        """
        if not self.rewrites_here():
            self.skipTest("this machine's libarchive does not rewrite an unmarked name under the recipe's locale")
        self.assertEqual(self.rewritten(still_unmarked), [])


if __name__ == "__main__":
    unittest.main()
