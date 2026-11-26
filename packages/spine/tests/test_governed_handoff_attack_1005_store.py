"""Attack on pull request #1005 (issue 539, slice 1; ruling 222), the store's
lens: can a file that is not the enrolled one be read or written as the
fictional handoff fake's receipt store, and does every refusal answer
`unavailable`?

Two BLOCKING findings, two OPEN findings (marked expected failures) and three
witnesses of checks the change left unwitnessed (each kills a sabotage its
own tests survive). Fictional data only; the SQLite fixture only, no
database. Every race and every wait is held by construction: a renamed file,
a FIFO with no writer, a patched seam.
"""
import hashlib
import json
import os
import shutil
import sqlite3
import tempfile
import threading
import unicodedata
import unittest
from contextlib import closing
from pathlib import Path
from unittest import mock
from uuid import uuid4

FAKE_LOG = "packages.spine.triage.handoff_fake"
NO_ENROLLMENT = f"WARNING:{FAKE_LOG}:fixture enrollment unavailable"


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode()


def receipts_of(path, with_wal=True):
    """The receipts of a store, read from a COPY of its main file (and of its
    -wal unless `with_wal` is false), so that reading never creates or
    changes a file beside `path`."""
    with tempfile.TemporaryDirectory(prefix="fictional-read-") as scratch:
        copy = Path(scratch) / "copy.sqlite3"
        shutil.copyfile(path, copy)
        if with_wal and os.path.exists(f"{path}-wal"):
            shutil.copyfile(f"{path}-wal", f"{copy}-wal")
        with closing(sqlite3.connect(copy)) as conn:
            return conn.execute("SELECT attempt_id FROM receipts").fetchall()


def wal_only_store(directory, schema_source, store_uuid):
    """A fresh store carrying `store_uuid`, its schema copied from a COPY of
    `schema_source`, whose whole content lies in its -wal: returns (main,
    wal), copies of the two files taken while its connection was open."""
    source = directory / "schema-source.sqlite3"
    shutil.copyfile(schema_source, source)
    with closing(sqlite3.connect(source)) as conn:
        schema = [r[0] for r in conn.execute(
            "SELECT sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY rowid")]
    made = directory / "made.sqlite3"
    conn = sqlite3.connect(made, isolation_level=None)
    try:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("BEGIN IMMEDIATE")
        for statement in schema:
            conn.execute(statement)
        conn.execute("INSERT INTO store VALUES (1,1,?,?)", (store_uuid, b"[]"))
        conn.execute("COMMIT")
        main, wal = directory / "held.sqlite3", directory / "held.sqlite3-wal"
        shutil.copyfile(made, main)
        shutil.copyfile(f"{made}-wal", wal)
    finally:
        conn.close()
    return main, wal


class StoreAttack1005(unittest.TestCase):
    def setUp(self):
        from packages.spine.triage import handoff_fake
        self.hf = handoff_fake
        self.directory = self.folder("fictional-handoff-")
        self.enrollment = self.folder() / "enrollment.json"
        self.path, self.store_uuid = handoff_fake.initialize_fake_store(
            self.directory, enrollment=self.enrollment)
        self.fake = handoff_fake.GovernedHandoffFake(
            self.path, store_uuid=self.store_uuid, enrollment=self.enrollment)
        card, report = str(uuid4()), str(uuid4())
        rendered = (f"Fictional emergency handoff for card {card}; report "
                    f"{report}. Use the campus manual safety protocol.")
        self.request = {
            "schema": "emergency-handoff/v1", "tenant_id": str(uuid4()),
            "episode_id": str(uuid4()), "attempt_id": str(uuid4()),
            "contact_index": 0, "artifact_id": str(uuid4()),
            "artifact_sha256": "a" * 64, "contact_ref": "fictional-safety-desk",
            "endpoint": "555-0142", "rendered_text": rendered,
            "rendered_sha256": hashlib.sha256(rendered.encode()).hexdigest()}
        self.entry = {
            "entry_at_db": "2026-01-01T00:00:00.000000Z",
            "first_due_at_db": "2026-01-01T00:01:00.000000Z",
            "permit_id": str(uuid4()), "lease_generation": 1,
            "entry_epoch": {"fixture": "declared-only", "version": 1}}

    def folder(self, prefix="fictional-handoff-enrollment-"):
        folder = tempfile.TemporaryDirectory(prefix=prefix)
        self.addCleanup(folder.cleanup)
        return Path(folder.name).resolve()

    def accept(self, fake=None):
        return (fake or self.fake).accept(encoded(self.request), entry=encoded(self.entry))

    def lookup(self, fake=None):
        return (fake or self.fake).lookup(
            tenant_id=self.request["tenant_id"], attempt_id=self.request["attempt_id"],
            request_sha256=hashlib.sha256(encoded(self.request)).hexdigest())

    # ── FINDING BLOCKING 1 ────────────────────────────────────────────────
    def test_A1005_1_a_fifo_at_the_enrollment_path_answers_unavailable_and_is_never_waited_on(self):
        """FINDING BLOCKING (handoff_fake.py, `_enrolled`: `os.open(self.
        enrollment, os.O_RDONLY | os.O_NOFOLLOW)` comes before the
        `S_ISREG` check, and opening a FIFO for reading waits for a writer).

        The change claims: "To pass, the record must be a regular file of at
        most 1024 bytes ... Any failure answers `unavailable`." A FIFO at the
        enrollment path is not a regular file. Built: `os.mkfifo` at the
        path a fake is given; nothing ever opens it for writing until this
        test releases it. Expected: `lookup` and `accept` answer
        `unavailable` at once, with one "fixture enrollment unavailable"
        warning each, and the store is unchanged. On the head both block in
        `open` until a writer appears. Through the worker (a fresh card, one
        beat; run outside this module, it needs the database) the beat
        waits inside the fence's transaction (handoff.py, `_enter`) holding
        the tenant's head row, the episode row and the card row FOR UPDATE,
        so every other governed handoff of the tenant waits on it too; only
        when something opens the FIFO for writing does the episode reach
        the `manual_required/backend_unavailable` the change promises.
        Bound: the calls get ten seconds (a cured call returns in
        milliseconds); then the test opens and closes the FIFO for writing,
        which releases the blocked reader, and fails.
        """
        fifo = self.folder() / "enrollment.json"
        os.mkfifo(fifo)
        fake = self.hf.GovernedHandoffFake(self.path, store_uuid=self.store_uuid, enrollment=fifo)
        before = receipts_of(self.path)
        answers = []
        caller = threading.Thread(
            target=lambda: answers.extend([self.lookup(fake).status, self.accept(fake).status]),
            daemon=True)
        with self.assertLogs(FAKE_LOG, "WARNING") as logs:
            caller.start()
            caller.join(10)
            waited = caller.is_alive()
            while caller.is_alive():
                try:   # a writer opens and closes the FIFO: the reader gets EOF
                    os.close(os.open(fifo, os.O_WRONLY | os.O_NONBLOCK))
                except OSError:
                    pass
                caller.join(1)
        self.assertFalse(waited, "the fake waited on a FIFO at its enrollment path instead of "
                                 "answering `unavailable`")
        self.assertEqual(answers, ["unavailable", "unavailable"])
        self.assertEqual(logs.output, [NO_ENROLLMENT] * 2)
        self.assertEqual(receipts_of(self.path), before)

    # ── FINDING BLOCKING 2 ────────────────────────────────────────────────
    def test_A1005_2_an_enrollment_inside_the_fixture_under_another_name_is_refused(self):
        """FINDING BLOCKING (handoff_fake.py, `_enrollment_path`: "inside the
        fixture" is `parent == directory or directory in parent.parents`, a
        comparison of path strings; "canonical" is `resolve() == parent`).

        The change claims setup writes the record "to a caller-chosen,
        canonical path outside the fixture directory", and ruling 222's
        guarantee rests on an enrollment "retained independently". Where the
        filesystem folds names (letter case and Unicode normalization on
        APFS, the default on macOS; the /System/Volumes/Data firmlink), the
        fixture directory has other names that `resolve()` keeps as they
        are. Given one of them, setup writes the record INSIDE the fixture
        directory. Then the record travels with the directory: move the
        fixture directory away whole and run setup again with the same
        enrollment path (a fresh store with the same UUID, made as the
        change's own tests make one), and the fake, unchanged, reads the new
        record, answers `not_seen` for the contact already made, and accepts
        it again: a second contact. With a record outside, that second setup
        is refused (`lexists`) and the fake answers `unavailable`.
        Expected, for each alias: setup raises `ValueError` and creates
        nothing. Where the filesystem does not fold (Linux), each alias names
        no existing directory and is refused for that reason; the defect is
        reachable on the macOS default filesystem only.
        """
        nfc = unicodedata.normalize("NFC", "fictional-fixture-\u00e9")
        nfd = unicodedata.normalize("NFD", nfc)
        aliases = {"letter case": ("fictional-fixture", lambda base, d: base / d.name.upper()),
                   "Unicode normalization": (nfc, lambda base, d: base / nfd),
                   "firmlink": ("fictional-fixture", lambda base, d: Path("/System/Volumes/Data" + str(d)))}
        for label, (name, alias_of) in aliases.items():
            with self.subTest(alias=label):
                base = self.folder("fictional-alias-")
                directory = base / name
                directory.mkdir()
                enrollment = alias_of(base, directory) / "enrollment.json"
                with self.subTest(part="setup refuses"):
                    try:
                        path, store_uuid = self.hf.initialize_fake_store(directory, enrollment=enrollment)
                    except ValueError:
                        self.assertEqual(list(directory.iterdir()), [])
                        continue
                    self.fail(f"setup wrote the enrollment inside the fixture directory: "
                              f"{sorted(p.name for p in directory.iterdir())}")
                with self.subTest(part="what follows: a second contact"):
                    fake = self.hf.GovernedHandoffFake(path, store_uuid=store_uuid, enrollment=enrollment)
                    self.assertEqual(self.accept(fake).status, "accepted")
                    os.rename(directory, base / "fictional-fixture-moved-away")
                    directory.mkdir()
                    with mock.patch.object(self.hf, "_new_store_uuid", return_value=store_uuid):
                        self.hf.initialize_fake_store(directory, enrollment=enrollment)
                    self.assertNotEqual(self.lookup(fake).status, "not_seen",
                                        "a contact already made reads as never made")
                    self.assertEqual(self.accept(fake).status, "unavailable")

    # ── FINDING OPEN 3 ────────────────────────────────────────────────────
    @unittest.expectedFailure
    def test_A1005_3_a_wal_the_enrolled_store_never_wrote_is_not_read_as_the_store(self):
        """FINDING OPEN (handoff_fake.py, `_connect`: the enrolled identity
        is the main file's device and inode; SQLite opens `<path>-wal` and
        `<path>-shm` by name at the first statement, after both identity
        checks, and nothing identifies them).

        Built: after a contact, the enrolled file at rest (no -wal), a -wal
        captured from a fresh same-UUID store (its whole content in its
        -wal) is put beside the enrolled file; the enrolled file itself is
        not touched (same device, same inode). On the head the fake reads the
        substitute's rows (`lookup` answers `not_seen`, no warning), and when
        that lookup's connection closes SQLite checkpoints the substitute's
        pages INTO the enrolled file: the receipt of the contact is gone
        from the enrolled store for good, and `accept` makes the contact
        again. Main does the same (no identity at all), so nobody is worse
        off than on main: OPEN. The change removed main's disclaimer of
        "filesystem replacement" and its list of what is not detected does
        not name a -wal (or a hot -journal: the same mechanism plays a
        foreign rollback journal back into the enrolled file).
        Expected: the planted -wal is refused (`unavailable`) or ignored,
        and the enrolled store keeps its receipt.
        EXPECTED_FAILURE: #TBD-handoff-fake-sibling-files, the fictional handoff fake refuses or ignores a -wal or -journal beside its enrolled file that its enrolled store did not write, as it refuses a different file at the path
        EXPECTED_FAILURE_PATH: packages/spine/triage/handoff_fake.py
        """
        self.assertEqual(self.accept().status, "accepted")
        self.assertFalse(os.path.lexists(f"{self.path}-wal"))
        _, wal = wal_only_store(self.folder("fictional-substitute-"), self.path, self.store_uuid)
        shutil.copyfile(wal, f"{self.path}-wal")
        identity = (os.lstat(self.path).st_dev, os.lstat(self.path).st_ino)
        seen = self.lookup().status
        self.assertEqual((os.lstat(self.path).st_dev, os.lstat(self.path).st_ino), identity)
        self.assertNotEqual(seen, "not_seen", "the substitute's -wal was read as the store")
        self.assertEqual(receipts_of(self.path, with_wal=False), [(self.request["attempt_id"],)],
                         "the enrolled file lost its receipt")

    # ── FINDING OPEN 4 ────────────────────────────────────────────────────
    @unittest.expectedFailure
    def test_A1005_4_setup_never_enrolls_a_store_that_its_fake_refuses_to_read(self):
        """FINDING OPEN (handoff_fake.py: `_write_enrollment` writes the
        canonical record with no bound; `_enrolled` refuses a record over
        1024 bytes and reads at most 1025).

        `_canonical` escapes every non-ASCII character (`ensure_ascii`): a
        fixture path with about 160 accented letters (well inside SQLite's
        own path bound) gives a record over 1024 bytes. Setup accepts the
        path, creates and enrolls the store and returns success; every
        connection then refuses the record ("fixture enrollment
        unavailable"), so every handoff through that fixture goes to the
        manual path. On main the same path works. Fail-closed, under a
        condition nobody has said is supported (a long non-ASCII fixture
        path): OPEN.
        Expected: setup refuses the path and creates nothing, or the fake it
        enrolled reads the store (`not_seen` for a fresh attempt).
        EXPECTED_FAILURE: #TBD-handoff-enrollment-record-bound, setup refuses a fixture path whose enrollment record its own reader would refuse, or the reader admits every record setup writes
        EXPECTED_FAILURE_PATH: packages/spine/triage/handoff_fake.py
        """
        directory = self.folder("fictional-handoff-") / ("\u00e9" * 100) / ("\u00e9" * 60)
        directory.mkdir(parents=True)
        enrollment = self.folder() / "enrollment.json"
        try:
            path, store_uuid = self.hf.initialize_fake_store(directory, enrollment=enrollment)
        except ValueError:
            self.assertEqual(list(directory.iterdir()), [])
            return
        fake = self.hf.GovernedHandoffFake(path, store_uuid=store_uuid, enrollment=enrollment)
        self.assertEqual(self.lookup(fake).status, "not_seen",
                         f"setup enrolled a store whose {os.path.getsize(enrollment)}-byte record "
                         f"its fake refuses")

    # ── WITNESS (not a finding) ───────────────────────────────────────────
    def test_A1005_W_setup_refuses_a_file_swapped_in_while_its_schema_was_made(self):
        """WITNESS of setup's descriptor check (handoff_fake.py,
        `initialize_fake_store`: `fstat` of the creating descriptor against
        `lstat` of the path), which the change leaves unwitnessed (its kill
        table K16 survived).

        Built: `_create_schema` runs, then the created file is renamed aside
        and a same-UUID store (its minted UUID read from the call) is renamed
        onto the path, before setup compares. Expected: setup raises
        `ValueError` and writes no enrollment, so the substitute is never
        enrolled. σ: drop the comparison → setup enrolls the substitute's
        device and inode, and a fake built from setup's answer opens the
        substitute.
        """
        directory = self.folder("fictional-handoff-")
        enrollment = self.folder() / "enrollment.json"
        real = self.hf._create_schema
        made = {}

        def creating(path, store_uuid, refs):
            real(path, store_uuid, refs)
            substitute = self.folder("fictional-substitute-") / "s.sqlite3"
            real(substitute, store_uuid, refs)
            os.rename(path, directory / "fictional-created-aside.sqlite3")
            os.rename(substitute, path)
            made["uuid"] = store_uuid
        with mock.patch.object(self.hf, "_create_schema", creating), \
                self.assertRaises(ValueError):
            self.hf.initialize_fake_store(directory, enrollment=enrollment)
        self.assertIn("uuid", made)
        self.assertFalse(os.path.lexists(enrollment))

    # ── WITNESS (not a finding) ───────────────────────────────────────────
    def test_A1005_W2_a_substitute_refused_inside_the_open_is_neither_read_nor_written(self):
        """WITNESS of "the file's identity again, before any statement runs"
        (handoff_fake.py, `_connect`), which the change's F6 does not hold:
        its substitute has no -wal and it compares rows, not bytes.

        Built (as F6): the fake's own `sqlite3.connect` renames the original
        aside and a same-UUID substitute in, here one whose content lies in
        its own -wal (copied while its connection was open). Expected:
        `accept` answers `unavailable`; the substitute's main file is
        byte-identical, its -wal is still there and no -shm was made. σ:
        move the second identity check after the first statement (`PRAGMA
        journal_mode`) → the refused substitute is opened, read, and on
        close checkpointed: its main file is rewritten and its -wal consumed.
        """
        self.assertEqual(self.accept().status, "accepted")
        substitute, _ = wal_only_store(self.folder("fictional-substitute-"), self.path, self.store_uuid)
        main_bytes, wal_bytes = substitute.read_bytes(), Path(f"{substitute}-wal").read_bytes()
        aside, connect, swapped = self.directory / "fictional-original-aside.sqlite3", sqlite3.connect, []

        def connecting(*args, **kwargs):
            if kwargs.get("uri") and not swapped:   # the fake's own connection
                os.rename(self.path, aside)
                os.rename(substitute, self.path)
                os.rename(f"{substitute}-wal", f"{self.path}-wal")
                swapped.append(1)
            return connect(*args, **kwargs)
        with mock.patch.object(sqlite3, "connect", connecting), \
                self.assertLogs(FAKE_LOG, "WARNING"):
            self.assertEqual(self.accept().status, "unavailable")
        self.assertEqual(swapped, [1])
        self.assertEqual(self.path.read_bytes(), main_bytes, "the refused substitute was written")
        self.assertEqual(Path(f"{self.path}-wal").read_bytes(), wal_bytes, "the refused substitute's -wal was consumed")
        self.assertFalse(os.path.lexists(f"{self.path}-shm"))

    # ── WITNESS (not a finding) ───────────────────────────────────────────
    def test_A1005_W3_setup_refuses_an_enrollment_whose_folder_does_not_exist(self):
        """WITNESS of setup's "its parent exists" (handoff_fake.py,
        `_enrollment_path`: `not parent.is_dir()`), absent from the change's
        F3 cases. Expected: `ValueError` before anything is created; the
        fixture directory stays empty. σ: drop `not parent.is_dir()` (and
        `strict=True`) → setup creates and commits the store, then fails to
        create the record with `FileNotFoundError`, leaving a store behind.
        """
        directory = self.folder("fictional-handoff-")
        with self.assertRaises(ValueError):
            self.hf.initialize_fake_store(
                directory, enrollment=self.folder() / "fictional-absent-folder" / "enrollment.json")
        self.assertEqual(list(directory.iterdir()), [])
