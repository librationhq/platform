"""Concrete fictional receipt controls; PG/process-boundary races follow at C.

These tests do not qualify the handoff performer, actual DB-role authority,
real delivery, hostile-host storage, or power-loss recovery. Future fake imports
are deliberately method-local; no missing-import failure earns predecessor RED.

Shared apparatus lives in `governed_handoff_races_common.py` and is re-exported
here for existing importers and child subprocess hooks. Additional race classes
live in `test_governed_handoff_races_part2.py` and
`test_governed_handoff_races_part3.py`.
"""
import hashlib
import importlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo

from packages.spine.tests import db_util
from packages.spine.tests import governed_handoff_common as gh
from packages.spine.tests.governed_handoff_races_common import (  # noqa: F401
    CUTC_CHILD,
    CUTC_NOT_FICTIONAL,
    FAKE_LOG,
    NO_ENROLLMENT,
    NOT_ENROLLED,
    SIBLINGS,
    CutCCursor,
    CutCLiveAckLoss,
    CutCUnsentCommit,
    CutCWatch,
    E27Deferring,
    E27Locker,
    PerformerCureHelpers,
    ProcessDeathHelpers,
    _CUTC_INTENT,
    _CUTC_SESSIONS_LOCK,
    captured_wal,
    cutc_app,
    cutc_barrier,
    cutc_child,
    cutc_child_beats,
    cutc_child_main,
    cutc_child_sessions,
    cutc_child_spec,
    cutc_fence_sessions,
    cutc_reap,
    cutc_record_sessions,
    cutc_sessions_ended,
    cutc_watch,
    encoded,
    enrolled_fake,
    enrollment_record,
    fresh_folder,
    kept_warnings,
    same_uuid_store,
    store_rows,
    swap_in,
)


class GovernedFakeReceiptTest(unittest.TestCase):
    def setUp(self):
        self.fake_module = importlib.import_module(
            "packages.spine.triage.handoff_fake")
        self.temp = tempfile.TemporaryDirectory(prefix="fictional-handoff-")
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name).resolve()
        self.enrollment = fresh_folder(self) / "enrollment.json"
        self.path, self.store_uuid = self.fake_module.initialize_fake_store(
            self.directory, enrollment=self.enrollment,
            refused_contact_refs=("fictional-refusing-desk",))
        self.fake = self.fake_module.GovernedHandoffFake(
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
            "rendered_sha256": hashlib.sha256(rendered.encode()).hexdigest(),
        }
        self.entry = {
            "entry_at_db": "2026-01-01T00:00:00.000000Z",
            "first_due_at_db": "2026-01-01T00:01:00.000000Z",
            "permit_id": str(uuid4()), "lease_generation": 1,
            "entry_epoch": {"fixture": "declared-only", "version": 1},
        }

    def accept(self, request=None, entry=None):
        return self.fake.accept(encoded(request or self.request),
                                entry=encoded(entry or self.entry))

    def lookup(self):
        return self.fake.lookup(
            tenant_id=self.request["tenant_id"],
            attempt_id=self.request["attempt_id"],
            request_sha256=hashlib.sha256(encoded(self.request)).hexdigest())

    def rows(self):
        with closing(sqlite3.Connection(self.path)) as conn:
            return {name: conn.execute(f"SELECT * FROM {name}").fetchall()
                    for name in ("receipts", "calls", "store")}

    def test_accept_commits_original_entry_and_independent_hash(self):
        self.assertEqual(self.lookup().status, "not_seen")
        result = self.accept()
        self.assertEqual(result.status, "accepted")
        self.assertFalse(result.replay)
        receipt = result.receipt
        for key, value in self.entry.items():
            self.assertEqual(receipt["entry"][key], value)
        self.assertEqual(receipt["request"], self.request)
        self.assertEqual(receipt["store_uuid"], self.store_uuid)
        self.assertIsNotNone(receipt["accepted_at_fake"])
        original = dict(receipt)
        digest = original.pop("receipt_sha256")
        self.assertEqual(hashlib.sha256(encoded(original)).hexdigest(), digest)
        self.assertEqual(self.lookup().receipt, receipt)
        self.assertEqual(len(self.rows()["receipts"]), 1)

    def test_reopen_and_same_payload_keep_first_entry_despite_new_permit(self):
        first = self.accept().receipt
        self.fake = self.fake_module.GovernedHandoffFake(
            self.path, store_uuid=self.store_uuid, enrollment=self.enrollment)
        later = dict(self.entry, permit_id=str(uuid4()), lease_generation=2,
                     entry_at_db="2026-01-01T00:00:20Z")
        result = self.fake.accept(json.dumps(self.request, indent=2).encode(),
                                entry=encoded(later))
        self.assertTrue(result.replay)
        self.assertEqual(result.receipt, first)
        self.assertEqual(len(self.rows()["receipts"]), 1)
        self.assertEqual(len(self.rows()["calls"]), 2)

    def test_same_identity_different_payload_refuses_without_any_write(self):
        self.accept()
        before = self.rows()
        changed = dict(self.request, endpoint="555-0143")
        self.assertEqual(self.accept(changed).status, "conflict")
        self.assertEqual(self.rows(), before)
        other_hash = hashlib.sha256(encoded(changed)).hexdigest()
        self.assertEqual(self.fake.lookup(
            tenant_id=changed["tenant_id"], attempt_id=changed["attempt_id"],
            request_sha256=other_hash).status, "conflict")
        self.assertEqual(self.rows(), before)

    def test_strict_request_and_entry_refusals_have_no_receipt(self):
        base = encoded(self.request)
        invalid = [base[:-1] + b',"contact_index":0}',
                   base.replace(b'"contact_index":0', b'"contact_index":NaN'),
                   base.replace(b'"contact_index":0', b'"contact_index":1.0')]
        for key, value in [("contact_index", True), ("contact_index", -1),
                           ("contact_index", 4), ("endpoint", "555-0242"),
                           ("schema", "future"), ("extra", "refused"),
                           ("rendered_text", "An arbitrary message"),
                           ("artifact_sha256", "A" * 64)]:
            invalid.append(encoded(dict(self.request, **{key: value})))
        altered = self.request["rendered_text"].replace(". Use", "! Use")
        invalid.append(encoded(dict(self.request, rendered_text=altered,
            rendered_sha256=hashlib.sha256(altered.encode()).hexdigest())))
        for value in invalid:
            with self.subTest(request=value):
                self.assertEqual(self.fake.accept(
                    value, entry=encoded(self.entry)).status, "conflict")
        for key, value in [("lease_generation", True), ("lease_generation", 0),
                           ("entry_at_db", "2026-01-01T00:00:00"),
                           ("first_due_at_db", "not-a-date"), ("extra", 1),
                           ("entry_epoch", {"oversize": "x" * 9000})]:
            with self.subTest(entry=key):
                self.assertEqual(self.fake.accept(base, entry=encoded(
                    dict(self.entry, **{key: value}))).status, "conflict")
        duplicate = encoded(self.entry)[:-1] + b',"lease_generation":1}'
        self.assertEqual(self.fake.accept(base, entry=duplicate).status, "conflict")
        self.assertEqual(len(self.rows()["receipts"]), 0)
        self.assertEqual(len(self.rows()["calls"]), 0)

    def test_clean_refusal_is_durable_and_never_accepted(self):
        self.request["contact_ref"] = "fictional-refusing-desk"
        first = self.accept()
        self.assertEqual(first.status, "refused")
        self.assertIsNone(first.receipt["accepted_at_fake"])
        self.assertEqual(self.lookup().receipt, first.receipt)
        self.assertTrue(self.accept().replay)
        self.assertEqual(len(self.rows()["receipts"]), 1)

    def test_two_concurrent_accepts_have_one_receipt(self):
        # The overlap is built, not raced. Each accept's own connection
        # watches its statements: the first stops at its COMMIT, holding the
        # write lock over an uncommitted receipt; the second connects and
        # reads beside it, and stops as it asks for the write lock; the first
        # commits; the second goes on. No step waits on a clock, so the
        # fake's 100 ms busy wait decides nothing here (its own answer has
        # the test below). Every pause is also released when its accept
        # ends, so a broken fake turns this red and cannot hang it.
        import threading
        from unittest import mock
        holding, asking, committed = (threading.Event() for _ in range(3))
        role, seen, connect = threading.local(), [], sqlite3.connect

        class Watched(sqlite3.Connection):
            def execute(conn, sql, *params):
                name = getattr(role, "name", None)
                if name == "first" and sql == "COMMIT":
                    seen.append("first holds the write lock, uncommitted")
                    holding.set()
                    asking.wait()
                    done = super().execute(sql, *params)
                    seen.append("first committed")
                    committed.set()
                    return done
                if name == "second" and sql == "BEGIN IMMEDIATE":
                    seen.append("second has connected and asks for the lock")
                    asking.set()
                    committed.wait()
                return super().execute(sql, *params)

        def accept(name, *released_at_end):
            role.name = name
            try:
                return self.accept()
            finally:
                for event in released_at_end:
                    event.set()

        with mock.patch.object(
                sqlite3, "connect",
                lambda *a, **k: connect(*a, factory=Watched, **k)), \
                ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(accept, "first", holding, committed)
            holding.wait()
            second = pool.submit(accept, "second", asking)
            results = [first.result(), second.result()]
        self.assertEqual(seen, ["first holds the write lock, uncommitted",
                                "second has connected and asks for the lock",
                                "first committed"])
        self.assertEqual([r.status for r in results], ["accepted", "accepted"])
        self.assertEqual([r.replay for r in results], [False, True])
        self.assertEqual(results[0].receipt, results[1].receipt)
        self.assertEqual(len(self.rows()["receipts"]), 1)

    def test_a_store_held_busy_answers_unavailable_and_writes_nothing(self):
        # The busy state is held, not raced: this test's own connection takes
        # the write lock before the accept is called and gives it up only
        # after the accept has answered. A slower machine makes the fake's
        # wait longer; it cannot change the answer.
        from unittest import mock
        carried, connect = [], sqlite3.connect

        class Asking(sqlite3.Connection):
            def execute(conn, sql, *params):
                if sql == "BEGIN IMMEDIATE":
                    carried.extend(
                        super().execute("PRAGMA busy_timeout").fetchone())
                return super().execute(sql, *params)

        before = self.rows()
        with closing(sqlite3.Connection(self.path, isolation_level=None)) as holder:
            holder.execute("BEGIN IMMEDIATE")
            with mock.patch.object(
                    sqlite3, "connect",
                    lambda *a, **k: connect(*a, factory=Asking, **k)):
                held = self.accept()
            read_while_held = self.lookup()
            holder.execute("ROLLBACK")
        self.assertEqual((held.status, held.receipt, held.replay),
                         ("unavailable", None, False))
        # The fake asked for the held lock, once, on a connection set to wait
        # its designed 100 ms for it: read from that connection as it asked,
        # not from a clock. This is what tells a fake that waits at the lock
        # from one that gives up at once, on a slow machine as on a fast one.
        self.assertEqual(carried, [100])
        # The store itself was there and readable: only the lock was refused.
        self.assertEqual(read_while_held.status, "not_seen")
        self.assertEqual(self.rows(), before)
        after = self.accept()
        self.assertEqual((after.status, after.replay), ("accepted", False))
        self.assertEqual(len(self.rows()["receipts"]), 1)

    def test_receipt_survives_actual_process_exit(self):
        code = (
            "import os,sys; from packages.spine.triage.handoff_fake import "
            "GovernedHandoffFake; f=GovernedHandoffFake(sys.argv[1],"
            "store_uuid=sys.argv[2],enrollment=sys.argv[5]); "
            "r=f.accept(sys.argv[3].encode(),"
            "entry=sys.argv[4].encode()); assert r.status=='accepted'; "
            "os._exit(23)")
        result = subprocess.run([sys.executable, "-B", "-c", code,
                                 str(self.path), self.store_uuid,
                                 encoded(self.request).decode(),
                                 encoded(self.entry).decode(),
                                 str(self.enrollment)],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 23, result.stderr)
        recovered = self.lookup()
        self.assertEqual(recovered.status, "accepted")
        self.assertEqual(recovered.receipt["entry"]["entry_at_db"],
                         self.entry["entry_at_db"])
        self.assertEqual(len(self.rows()["receipts"]), 1)

    def test_missing_wrong_store_and_symlink_do_not_initialize_history(self):
        # The older guard named beside each fake below is the one that
        # refuses it: the missing path before its enrollment is read; the
        # other two carry a record that the enrollment checks would accept.
        missing = self.directory / "absent.sqlite3"
        fake = self.fake_module.GovernedHandoffFake(   # _regular_path
            missing, store_uuid=self.store_uuid, enrollment=self.enrollment)
        self.assertEqual(fake.lookup(
            tenant_id=self.request["tenant_id"],
            attempt_id=self.request["attempt_id"],
            request_sha256="a" * 64).status, "unavailable")
        self.assertFalse(missing.exists())
        other = str(uuid4())
        wrong = self.fake_module.GovernedHandoffFake(   # the in-file UUID
            self.path, store_uuid=other,
            enrollment=enrollment_record(self, other, self.path))
        self.assertEqual(wrong.accept(encoded(self.request),
                                      entry=encoded(self.entry)).status,
                         "unavailable")
        link = self.directory / "linked.sqlite3"
        link.symlink_to(self.path)
        linked = self.fake_module.GovernedHandoffFake(   # _regular_path
            link, store_uuid=self.store_uuid,
            enrollment=enrollment_record(self, self.store_uuid, link))
        self.assertEqual(linked.accept(encoded(self.request),
                                       entry=encoded(self.entry)).status,
                         "unavailable")
        self.assertEqual(len(self.rows()["receipts"]), 0)

    def test_new_fixture_cannot_overwrite_and_receipts_are_append_only(self):
        self.accept()
        before = self.rows()
        with self.assertRaises(ValueError):
            self.fake_module.initialize_fake_store(
                self.directory, enrollment=fresh_folder(self) / "enrollment.json")
        with closing(sqlite3.Connection(self.path)) as conn:
            for sql in ("DELETE FROM receipts", "UPDATE receipts SET receipt='{}'",
                        "DELETE FROM store", "DELETE FROM calls"):
                with self.subTest(sql=sql), self.assertRaises(sqlite3.DatabaseError):
                    conn.execute(sql)
        self.assertEqual(self.rows(), before)

    def test_ordinary_sms_interface_cleanly_refuses(self):
        from packages.spine.notify.sms import SendRefused
        with self.assertRaises(SendRefused):
            self.fake.send(endpoint="555-0142", body="Fictional SMS",
                           client_ref="fictional-ref")
        self.assertEqual(len(self.rows()["receipts"]), 0)

    def test_corrupt_original_entry_digest_refuses_lookup_and_accept(self):
        # This owned-file fault injection tests inconsistent evidence, not an
        # application writer's ability to bypass immutable-history triggers.
        lawful = self.accept()
        self.assertEqual(lawful.status, "accepted")
        self.assertEqual(self.lookup().receipt, lawful.receipt)
        corrupted = json.loads(encoded(lawful.receipt))
        corrupted["entry"]["entry_at_db"] = "2026-01-01T00:00:30Z"
        self.assertEqual(corrupted["receipt_sha256"],
                         lawful.receipt["receipt_sha256"])
        self.assertNotEqual(corrupted["entry"], lawful.receipt["entry"])
        with closing(sqlite3.Connection(self.path)) as conn:
            trigger_sql = conn.execute(
                "SELECT sql FROM sqlite_master WHERE type='trigger' "
                "AND name='receipts_update_refused'").fetchone()[0]
            conn.execute("DROP TRIGGER receipts_update_refused")
            conn.execute("UPDATE receipts SET receipt=? WHERE attempt_id=?",
                         (encoded(corrupted), self.request["attempt_id"]))
            conn.execute(trigger_sql)
            conn.commit()
            self.assertEqual(conn.execute(
                "SELECT sql FROM sqlite_master WHERE type='trigger' "
                "AND name='receipts_update_refused'").fetchone()[0], trigger_sql)
        before = self.rows()
        for name, operation in (("lookup", self.lookup), ("accept", self.accept)):
            with self.subTest(operation=name):
                result = operation()
                self.assertEqual(result.status, "conflict")
                self.assertIsNone(result.receipt)
                self.assertEqual(self.rows(), before)

    # ── #539 (ruling 222): one enrolled store per fixture ──────────────────
    def test_E539_F1_a_copy_put_back_after_a_contact_is_refused_and_nothing_is_written_into_it(self):
        """#539 F1: a copy of the store taken before a contact is put back.

        Failure modes: a copy of the store made before `accept` (or any other
        file carrying the same in-file UUID) is renamed onto the store's
        path after the contact; the fake reads it as the store, answers
        `not_seen`, and a second `accept` makes the contact again and writes
        it into the copy. Expected: `lookup`, `accept` and `accept` again
        each answer `unavailable`, each with one warning "fixture file is
        not the enrolled store", and the fake never opens the copy; the
        copy's receipts and calls stay empty; the original, renamed aside,
        still holds exactly one receipt.
        σ: remove the identity check before the open (`_connect` step 4) →
        the copy is opened three times (the check after the open still
        refuses it); σ: remove both identity checks → the copy answers
        `not_seen`, then `accepted` (handoff_fake.py).
        Role: none (the SQLite fixture only). Real wait: none.
        First RED on main 113f404f: the copy answered
        ['not_seen', 'accepted', 'accepted'] (a second contact).
        """
        import os
        import shutil
        from unittest import mock
        copy = self.directory / "fictional-copy.sqlite3"
        shutil.copy2(self.path, copy)
        self.assertEqual(self.accept().status, "accepted")
        aside = self.directory / "fictional-original-aside.sqlite3"
        swap_in(self, self.path, aside, copy)
        self.assertNotEqual(os.lstat(self.path).st_ino, os.lstat(aside).st_ino)
        opened, connect = [], sqlite3.connect

        def opening(*args, **kwargs):
            opened.append(args[0])
            return connect(*args, **kwargs)
        with mock.patch.object(sqlite3, "connect", opening), \
                self.assertLogs(FAKE_LOG, "WARNING") as logs:
            answers = [self.lookup().status, self.accept().status, self.accept().status]
            self.assertEqual(answers, ["unavailable"] * 3)
        self.assertEqual(opened, [], "the fake opened a file that is not the enrolled store")
        rows = store_rows(self.path)
        self.assertEqual((rows["receipts"], rows["calls"]), ([], []))
        original = store_rows(aside)
        self.assertEqual((len(original["receipts"]), [c[-1] for c in original["calls"]]),
                         (1, ["accepted"]))
        self.assertEqual(logs.output, [NOT_ENROLLED] * 3)

    def test_E539_F2_a_fake_declared_with_another_fixtures_enrollment_path_or_uuid_is_refused(self):
        """#539 F2: two fixtures, A (setUp's) and B, and fakes that mix them.

        Failure modes: a fake declared with one fixture's path and another
        fixture's enrollment, or with a store UUID its enrollment does not
        name, opens a store the enrollment never enrolled. Cases and the
        check that refuses each (`_connect`'s steps, handoff_fake.py):
        (a) A's path and UUID with B's enrollment: step 3 (the record names
        B's UUID and path); step 4 backs it up (B's device and inode are
        not A's file's). (b) B's path and UUID with A's enrollment: step 3;
        step 4 backs it up. (c) A's path and enrollment with another UUID:
        step 3 (the record's UUID); the in-file UUID check (step 7) backs
        it up. Expected: each answers `unavailable` to `lookup` and
        `accept`, with one warning "fixture enrollment unavailable" each;
        both stores' rows unchanged.
        σ: drop step 3's `path`/`store_uuid` comparisons → (a) and (b)
        still refuse at step 4 and (c) at step 7: a backed-up check, so
        this σ is not red alone; σ: remove step 3's comparisons AND step 4
        → (a) answers `accepted` into A (handoff_fake.py).
        Role: none (the SQLite fixture only). Real wait: none.
        First RED on main 113f404f: (a) and (b) answered
        ['not_seen', 'accepted']; (c) was refused by the in-file UUID alone.
        """
        b_enrollment = fresh_folder(self) / "enrollment.json"
        b_path, b_uuid = self.fake_module.initialize_fake_store(
            fresh_folder(self, "fictional-handoff-"), enrollment=b_enrollment)
        before = (store_rows(self.path), store_rows(b_path))
        cases = {"A's path with B's enrollment": (self.path, self.store_uuid, b_enrollment),
                 "B's path with A's enrollment": (b_path, b_uuid, self.enrollment),
                 "A's path and enrollment, another UUID": (self.path, str(uuid4()), self.enrollment)}
        for label, (path, store_uuid, enrollment) in cases.items():
            with self.subTest(case=label):
                self.fake = enrolled_fake(path, store_uuid, enrollment)
                with self.assertLogs(FAKE_LOG, "WARNING") as logs:
                    answers = [self.lookup().status, self.accept().status]
                    self.assertEqual(answers, ["unavailable", "unavailable"])
                self.assertEqual(logs.output, [NO_ENROLLMENT] * 2)
                self.assertEqual((store_rows(self.path), store_rows(b_path)), before)

    def test_E539_F3_one_enrollment_enrolls_one_store_and_bad_enrollment_paths_create_nothing(self):
        """#539 F3: setup mints the UUID and refuses a bad enrollment path.

        Failure modes: setup accepts an enrollment path that already exists
        (a second store enrolled over the first's record), or one that is
        relative, not canonical, reached through a symlink, a dangling link,
        or inside the fixture directory (where the record would be swapped
        with the file it names); or two setups share one UUID. Expected:
        two setups mint different UUIDs; each bad path raises `ValueError`
        before anything is created: the fixture directory stays empty (the
        "inside" case holds only the folder the test made there) and the
        first enrollment's bytes are unchanged.
        σ: drop the "parent is the fixture directory" check → the record is
        written inside the fixture directory (handoff_fake.py,
        `_enrollment_path`); σ: drop the `lexists` check → the existing
        enrollment case raises only after creating the store.
        Role: none (the filesystem only). Real wait: none.
        First RED on main 113f404f: "ValueError not raised"
        for every bad path (each made a store).
        """
        import os
        first = self.enrollment.read_bytes()
        _, other_uuid = self.fake_module.initialize_fake_store(
            fresh_folder(self, "fictional-handoff-"),
            enrollment=fresh_folder(self) / "enrollment.json")
        self.assertNotEqual(other_uuid, self.store_uuid)
        base = fresh_folder(self, "fictional-enrollment-paths-")
        (base / "real" / "sub").mkdir(parents=True)
        (base / "link").symlink_to(base / "real")
        (base / "alias").symlink_to(base / "real")
        (base / "dangling.json").symlink_to(base / "nowhere.json")
        cases = {"an existing enrollment": lambda d: self.enrollment,
                 "a relative path": lambda d: Path("fictional-enrollment.json"),
                 "a path containing ..": lambda d: base / "real" / "sub" / ".." / "e.json",
                 "a symlinked parent": lambda d: base / "link" / "e.json",
                 "a symlinked ancestor": lambda d: base / "alias" / "sub" / "e.json",
                 "the fixture directory itself": lambda d: d / "e.json",
                 "a dangling symlink": lambda d: base / "dangling.json"}
        for label, enrollment in cases.items():
            with self.subTest(case=label):
                directory = fresh_folder(self, "fictional-handoff-")
                with self.assertRaises(ValueError):
                    self.fake_module.initialize_fake_store(directory, enrollment=enrollment(directory))
                self.assertEqual(list(directory.iterdir()), [])
        with self.subTest(case="a parent inside the fixture directory"):
            directory = fresh_folder(self, "fictional-handoff-")
            (directory / "inner").mkdir()
            with self.assertRaises(ValueError):
                self.fake_module.initialize_fake_store(directory, enrollment=directory / "inner" / "e.json")
            self.assertEqual(list(directory.iterdir()), [directory / "inner"])
            self.assertEqual(list((directory / "inner").iterdir()), [])
        self.assertEqual(self.enrollment.read_bytes(), first)
        self.assertFalse(os.path.lexists(base / "nowhere.json"))

    def test_E539_F4_a_store_whose_enrollment_was_never_written_is_never_opened(self):
        """#539 F4: setup's store committed and its enrollment write failed.

        Failure modes: setup fails after the store committed and before its
        enrollment exists; the file is left without a record and a fake
        opens it anyway, or setup reports success. Expected: setup raises
        the writer's `OSError`; the store file exists (its `store` row
        committed) and the enrollment does not; a fake given that
        enrollment path answers `unavailable` to `lookup` and `accept`;
        `calls` and `receipts` stay empty.
        σ: setup swallows the writer's failure → no `OSError` raised
        (handoff_fake.py, `initialize_fake_store`).
        Role: none (the SQLite fixture only). Real wait: none.
        First RED on main 113f404f: "OSError not raised".
        """
        import os
        from unittest import mock
        directory = fresh_folder(self, "fictional-handoff-")
        enrollment = fresh_folder(self) / "enrollment.json"
        with mock.patch.object(self.fake_module, "_write_enrollment",
                               side_effect=OSError("fictional enrollment write failure")), \
                self.assertRaises(OSError):
            self.fake_module.initialize_fake_store(directory, enrollment=enrollment)
        store = directory / "handoff-receipts.sqlite3"
        rows = store_rows(store)
        self.assertEqual((len(rows["store"]), os.path.lexists(enrollment)), (1, False))
        self.fake = enrolled_fake(store, rows["store"][0][2], enrollment)
        with self.assertLogs(FAKE_LOG, "WARNING"):
            self.assertEqual([self.lookup().status, self.accept().status], ["unavailable"] * 2)
        self.assertEqual(store_rows(store), rows)
        self.assertEqual((rows["receipts"], rows["calls"]), ([], []))

    def test_E539_F5_a_malformed_or_altered_enrollment_fails_closed_and_never_raises(self):
        """#539 F5: the enrollment record is altered, malformed or absent.

        Failure modes: a record that is not exactly the canonical bytes
        setup wrote is read as an enrollment, or an exception escapes
        `lookup`/`accept` (it would reach `_enter` as `callback_error`).
        Cases: truncated; a duplicate key; a JSON list; 1000 open brackets
        (deep nesting; a decode error on 3.12 and 3.14, never raised out
        of `lookup`); non-canonical spacing; over
        1024 bytes; a wrong device (computed); another path; a symlink to a
        valid enrollment; missing. Expected: each answers `unavailable` to
        `lookup` and `accept` without raising, with a warning; the store's
        rows unchanged.
        σ: drop the canonical-bytes comparison → the non-canonical spacing
        case answers `not_seen`, then `accepted` (handoff_fake.py, step 3).
        Role: none (the SQLite fixture only). Real wait: none.
        First RED on main 113f404f: "truncated" answered
        ['not_seen', 'accepted'].
        """
        import os
        valid = self.enrollment.read_bytes()
        record = json.loads(valid)
        named = os.lstat(self.path)
        held = fresh_folder(self)
        (held / "link.json").symlink_to(self.enrollment)
        cases = {"truncated": valid[:-1],
                 "a duplicate key": valid[:-1] + b',"inode":' + str(named.st_ino).encode() + b"}",
                 "a JSON list": encoded([record]),
                 "1000 open brackets": b"[" * 1000,
                 "non-canonical spacing": json.dumps(record, sort_keys=True, indent=1).encode(),
                 "over 1024 bytes": valid + b" " * 1100,
                 "a wrong device": encoded(dict(record, device=named.st_dev + 1)),
                 "another path": encoded(dict(record, path=str(self.directory / "other.sqlite3"))),
                 "a symlink to a valid enrollment": None,
                 "missing": None}
        before = self.rows()
        for label, raw in cases.items():
            with self.subTest(case=label):
                enrollment = {"a symlink to a valid enrollment": held / "link.json",
                              "missing": held / "absent.json"}.get(label)
                if enrollment is None:
                    enrollment = fresh_folder(self) / "enrollment.json"
                    enrollment.write_bytes(raw)
                self.fake = enrolled_fake(self.path, self.store_uuid, enrollment)
                with self.assertLogs(FAKE_LOG, "WARNING"):
                    answers = [self.lookup().status, self.accept().status]
                    self.assertEqual(answers, ["unavailable", "unavailable"])
                self.assertEqual(self.rows(), before)

    def test_E539_F6_a_swap_inside_the_open_is_caught_by_the_second_stat(self):
        """#539 F6: the file is swapped between the first stat and the open.

        Failure modes: a same-UUID substitute is renamed onto the path after
        the identity check before the open and before the connection opens
        its file; the fake writes into it. Built, not raced: the fake's own
        `sqlite3.connect` renames the original aside and the substitute in,
        then connects. Expected: `accept` answers `unavailable` with one
        warning "fixture file is not the enrolled store"; the substitute's
        receipts and calls unchanged.
        σ: remove the identity check after the open (`_connect` step 6) →
        `accepted`, written into the substitute (handoff_fake.py).
        Role: none (the SQLite fixture only). Real wait: none.
        First RED on main 113f404f: 'accepted' != 'unavailable'.
        """
        from unittest import mock
        substitute = same_uuid_store(self, self.store_uuid)
        before = store_rows(substitute)
        aside, connect, swapped = self.directory / "fictional-original-aside.sqlite3", sqlite3.connect, []

        def connecting(*args, **kwargs):
            if kwargs.get("uri") and not swapped:   # the fake's own connection
                swap_in(self, self.path, aside, substitute)
                swapped.append(str(args[0]))
            return connect(*args, **kwargs)
        with mock.patch.object(sqlite3, "connect", connecting), \
                self.assertLogs(FAKE_LOG, "WARNING") as logs:
            result = self.accept()
            self.assertEqual(swapped, [self.path.as_uri() + "?mode=rw"])
            self.assertEqual(result.status, "unavailable")
        self.assertEqual(store_rows(self.path), before)
        self.assertEqual(logs.output, [NOT_ENROLLED])

    def _bounded(self, call, pipe=None, bound=60):
        """`call()` in a thread given `bound` seconds. A reader then still
        waiting in the open of a named pipe at `pipe` is let go (a writer
        opens and closes it), at most 30 times. -> (waited, answers)."""
        import os
        import threading
        answers = []
        caller = threading.Thread(target=lambda: answers.append(call()), daemon=True)
        caller.start()
        caller.join(bound)
        waited = caller.is_alive()
        for _ in range(30):
            if not caller.is_alive():
                break
            try:
                os.close(os.open(pipe, os.O_WRONLY | os.O_NONBLOCK))
            except (OSError, TypeError):
                pass
            caller.join(1)
        self.assertFalse(caller.is_alive(), f"bound reached: the call still waited after its release ({pipe})")
        return waited, answers

    def test_E539_F8_a_sibling_file_that_is_not_regular_is_refused_before_any_open(self):
        """#539 F8 (the beat lens's round-two finding, at the fake).

        Failure modes: at the store's -journal, -wal or -shm stands
        something that is not a regular file; SQLite opens it by name at
        the fake's first statement, and a named pipe there makes that open
        wait (inside the worker's fence, holding its locks). Cases, at each
        of the three: a named pipe with no writer, a directory, a symlink
        to /dev/zero, a symlink to a named pipe, a symlink to a regular
        file (the -journal is taken only as a regular file of its own, never
        through a link). Expected for each: `lookup`
        and `accept` answer `unavailable` without waiting, each with the
        warning "fixture file is not the enrolled store"; the sibling still
        there; the store's rows unchanged. Each call is given 5 s; a cured
        call answers in milliseconds.
        σ: drop the sibling check (`_connect`, handoff_fake.py) → the pipe
        at -journal waits, the other cases are read as the store.
        Role: none (the SQLite fixture only). Real wait: none; the bound
        only names how long a call was given.
        """
        import os
        self.maxDiff = None
        kept = kept_warnings(self)
        before = self.rows()
        pipes = fresh_folder(self, "fictional-pipes-")
        seen, expected = {}, {}
        for suffix in SIBLINGS:
            for kind in ("a named pipe", "a directory", "a link to /dev/zero", "a link to a named pipe",
                         "a link to a regular file"):
                sibling = Path(f"{self.path}{suffix}")
                target = pipes / f"target{suffix}"
                if kind == "a named pipe":
                    os.mkfifo(sibling)
                elif kind == "a directory":
                    os.mkdir(sibling)
                elif kind == "a link to /dev/zero":
                    os.symlink("/dev/zero", sibling)
                else:
                    if kind == "a link to a named pipe":
                        os.mkfifo(target)
                    else:
                        target.write_bytes(b"\0" * 512)
                    os.symlink(target, sibling)
                try:
                    del kept[:]
                    lookup = self._bounded(self.lookup, sibling)
                    accept = self._bounded(self.accept, sibling)
                    seen[suffix, kind] = (lookup[0], accept[0], [r.status for r in lookup[1] + accept[1]],
                                          list(kept), os.path.lexists(sibling))
                finally:
                    if os.path.lexists(sibling):
                        (os.rmdir if kind == "a directory" else os.unlink)(sibling)
                    if os.path.lexists(target):
                        os.unlink(target)
                expected[suffix, kind] = (False, False, ["unavailable"] * 2,
                                          ["fixture file is not the enrolled store"] * 2, True)
        self.assertEqual(seen, expected)
        self.assertEqual(self.rows(), before)

    def test_E539_F9_a_wal_or_shm_beside_the_store_is_refused_and_nothing_is_read_or_written(self):
        """#539 F9 (the store lens's open finding A1005_3).

        Failure modes: the store keeps no -wal and no -shm of its own, so a
        regular one beside the enrolled file came from elsewhere; SQLite
        reads a -wal by name at the first statement, so the fake answers
        `not_seen` for a contact already made (and on close copies the
        foreign pages into the enrolled file), and `accept` makes the
        contact again. Cases: a -wal captured from a fresh same-UUID store
        put beside the untouched enrolled file after a contact; a regular
        -shm; the same -wal put there inside the fake's own open (after its
        identity checks). Expected for each: `lookup` and `accept` answer
        `unavailable`, each with the warning "fixture file is not the
        enrolled store"; the enrolled file and the planted file
        byte-identical; nothing else created beside it. With the planted
        file gone, the same receipt is read and `accept` is a replay.
        σ: let a regular -wal or -shm through (`_connect`, handoff_fake.py)
        → `not_seen`, then a second `accepted`.
        Role: none (the SQLite fixture only). Real wait: none.
        """
        import os
        from unittest import mock
        self.maxDiff = None
        first = self.accept()
        self.assertEqual(first.status, "accepted")
        self.assertEqual([s for s in SIBLINGS if os.path.lexists(f"{self.path}{s}")], [])
        kept = kept_warnings(self)
        main = self.path.read_bytes()
        cases = {"a captured -wal": ("-wal", captured_wal(self, self.store_uuid, self.path), False),
                 "a regular -shm": ("-shm", b"\0" * 32768, False),
                 "a captured -wal put there inside the open": (
                     "-wal", captured_wal(self, self.store_uuid, self.path), True)}
        connect = sqlite3.connect
        seen, expected = {}, {}
        for label, (suffix, raw, inside) in cases.items():
            sibling = Path(f"{self.path}{suffix}")

            def connecting(*args, **kwargs):
                if kwargs.get("uri"):   # the fake's own connection, after its identity checks
                    sibling.write_bytes(raw)
                return connect(*args, **kwargs)
            try:
                del kept[:]
                if inside:
                    with mock.patch.object(sqlite3, "connect", connecting):
                        answers = [self.lookup().status]
                    if os.path.lexists(sibling):
                        sibling.unlink()
                    with mock.patch.object(sqlite3, "connect", connecting):
                        answers.append(self.accept().status)
                else:
                    sibling.write_bytes(raw)
                    answers = [self.lookup().status, self.accept().status]
                seen[label] = (answers, list(kept), self.path.read_bytes() == main,
                               os.path.lexists(sibling) and sibling.read_bytes() == raw,
                               [s for s in SIBLINGS if s != suffix and os.path.lexists(f"{self.path}{s}")])
            finally:
                if os.path.lexists(sibling):
                    sibling.unlink()
            expected[label] = (["unavailable"] * 2, ["fixture file is not the enrolled store"] * 2, True, True, [])
        self.assertEqual(seen, expected)
        self.assertEqual(self.lookup().receipt, first.receipt)
        self.assertTrue(self.accept().replay)
        self.assertEqual(sorted(r[4] for r in self.rows()["calls"]), ["accepted", "replay"])

    def test_E539_F10_a_writers_own_journal_is_read_beside_and_a_dead_writers_keeps_the_receipt(self):
        """#539 F10: the one sibling the store does write.

        Failure modes: the store's own rollback journal (a regular file)
        is refused like a foreign log, so a lookup beside a live writer, or
        after a writer died inside its transaction, answers `unavailable`
        for a store that is there; or the journal of a writer that died is
        not rolled back and its uncommitted rows are read. Built: (live)
        this test's own connection holds a write transaction with a row
        written, its -journal a regular file, while the fake looks up the
        receipt; (dead) a child process writes rows inside a transaction
        and dies before COMMIT, leaving its -journal. Expected: (live) the
        receipt; (dead) the receipt, the child's rows gone, its -journal
        gone, nothing else beside the store.
        σ: refuse a regular -journal too (`_connect`, handoff_fake.py) →
        `unavailable` in both.
        Role: none (the SQLite fixture only). Real wait: none.
        """
        import os
        import stat as stats
        first = self.accept()
        journal = f"{self.path}-journal"
        row = (self.store_uuid, self.request["tenant_id"], self.request["attempt_id"])
        with closing(sqlite3.Connection(self.path, isolation_level=None)) as writer:
            writer.execute("BEGIN IMMEDIATE")
            writer.execute("INSERT INTO calls (store_uuid,tenant_id,attempt_id,observation) "
                           "VALUES (?,?,?,'replay')", row)
            live = (os.path.lexists(journal) and stats.S_ISREG(os.lstat(journal).st_mode), self.lookup().receipt)
            writer.execute("ROLLBACK")
        code = ("import os,sqlite3,sys; c=sqlite3.connect(sys.argv[1],isolation_level=None); "
                "c.execute('PRAGMA cache_size=1'); c.execute('BEGIN IMMEDIATE'); "
                "[c.execute(\"INSERT INTO calls (store_uuid,tenant_id,attempt_id,observation) "
                "VALUES (?,?,?,'replay')\", (sys.argv[2], sys.argv[3], str(i) * 300)) for i in range(200)]; "
                "os._exit(24)")
        died = subprocess.run([sys.executable, "-B", "-c", code, str(self.path), self.store_uuid,
                               self.request["tenant_id"]], capture_output=True, text=True, timeout=120)
        left = os.path.lexists(journal) and stats.S_ISREG(os.lstat(journal).st_mode)
        dead = (died.returncode, left, self.lookup().receipt,
                [s for s in SIBLINGS if os.path.lexists(f"{self.path}{s}")])
        self.assertEqual(live, (True, first.receipt))
        self.assertEqual(dead, (24, True, first.receipt, []), died.stderr[-2000:])
        self.assertEqual(sorted(r[4] for r in self.rows()["calls"]), ["accepted"])

    def test_E539_F15_a_store_switched_to_a_write_ahead_log_in_place_is_refused(self):
        """#539 F15: witness of the journal-mode check.

        Failure modes: the enrolled file itself (same device and inode) is
        switched to a write-ahead log by whoever can write it; the fake
        then runs it as one, and a worker that dies at the fake's COMMIT
        leaves its receipt in a -wal. Built: after a contact, this test's
        own connection sets `journal_mode=WAL` on the enrolled file and
        closes (nothing is left beside it). Expected: `lookup` answers
        `unavailable`; nothing is left beside the store.
        σ: drop the journal-mode check (`_connect`, handoff_fake.py) →
        `accepted`.
        Role: none (the SQLite fixture only). Real wait: none.
        """
        import os
        self.assertEqual(self.accept().status, "accepted")
        with closing(sqlite3.Connection(self.path, isolation_level=None)) as conn:
            self.assertEqual(conn.execute("PRAGMA journal_mode=WAL").fetchone()[0], "wal")
        self.assertEqual([s for s in SIBLINGS if os.path.lexists(f"{self.path}{s}")], [])
        self.assertEqual(self.lookup().status, "unavailable")
        self.assertEqual([s for s in SIBLINGS if os.path.lexists(f"{self.path}{s}")], [])

    def test_E539_F11_a_named_pipe_at_the_record_whose_writer_holds_a_valid_record_is_never_read(self):
        """#539 F11: witness of the record's regular-file check (the store
        lens's R9, live and unwitnessed).

        Failure modes: a named pipe stands at the enrollment record's path
        and a writer has put the valid record into it; without the
        regular-file check the fake reads the record from the pipe and
        accepts it. Built: the pipe opened read-write by this test (so its
        own open never waits), the valid record's bytes written into it.
        Expected: `lookup` answers `unavailable` within 5 s with the warning
        "fixture enrollment unavailable", and every byte of the record is
        still in the pipe (refused before any read).
        σ: drop `S_ISREG` from `_enrolled` (handoff_fake.py) → `not_seen`.
        Role: none (the SQLite fixture only). Real wait: none.
        """
        import os
        valid = self.enrollment.read_bytes()
        pipe = fresh_folder(self) / "enrollment.json"
        os.mkfifo(pipe)
        self.addCleanup(os.unlink, pipe)
        held = os.open(pipe, os.O_RDWR | os.O_NONBLOCK)
        self.addCleanup(os.close, held)
        os.write(held, valid)
        kept = kept_warnings(self)
        self.fake = enrolled_fake(self.path, self.store_uuid, pipe)
        waited, answers = self._bounded(self.lookup, pipe)
        try:
            remaining = os.read(held, 4096)
        except BlockingIOError:   # the pipe was drained
            remaining = b""
        self.assertEqual((waited, [r.status for r in answers], kept, remaining),
                         (False, ["unavailable"], ["fixture enrollment unavailable"], valid))

    def test_E539_F12_a_negative_device_number_at_setup_enrolls_nothing(self):
        """#539 F12: witness of the writer's own check of the record (the
        store lens's R7, live and unwitnessed).

        Failure modes: the file system reports a negative device number
        for the new store (setup's check before it creates sizes the record
        with the widest positive values, so it does not see the sign); the
        writer writes the record anyway, setup reports success, and its
        fake refuses that record. Built: `os.fstat` and `os.lstat` of the
        store file report device -1 while setup runs. Expected: setup
        raises `ValueError` and no enrollment record exists.
        σ: write the record without `_enrollment_bytes` in
        `_write_enrollment` (handoff_fake.py) → setup succeeds.
        Role: none (the SQLite fixture only). Real wait: none.
        """
        import os
        from unittest import mock
        directory = fresh_folder(self, "fictional-handoff-")
        enrollment = fresh_folder(self) / "enrollment.json"
        store = str(directory / "handoff-receipts.sqlite3")
        real_fstat, real_lstat = os.fstat, os.lstat

        def negative(info):
            return os.stat_result((info.st_mode, info.st_ino, -1, info.st_nlink, info.st_uid, info.st_gid,
                                   info.st_size, int(info.st_atime), int(info.st_mtime), int(info.st_ctime)))
        with mock.patch.object(os, "fstat", lambda fd: negative(real_fstat(fd))), \
                mock.patch.object(os, "lstat", lambda path, *a, **k: negative(real_lstat(path, *a, **k))
                                  if str(path) == store else real_lstat(path, *a, **k)), \
                self.assertRaises(ValueError):
            self.fake_module.initialize_fake_store(directory, enrollment=enrollment)
        self.assertFalse(os.path.lexists(enrollment))


class GovernedHandoffCutCProcessDeath(unittest.TestCase):
    """PR-117 Cut C, family 2: C-W6, C-W7, C-W8, C-W9, C-W14, C-W18.

    A worker process dies, or loses an acknowledgment, at each named kill
    point of plan v2 §5 (A, B, C1, C2, C3, D). The child is a real
    `worker.beat` in a `python -c` process on the owner DSN; the parent reads
    the database and the fake's SQLite store, steps past the 10-s lease
    on the database clock, and beats once itself. Fresh fictional campus per
    method; more campuses from B's `_second_tenant` recipe.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    _second_tenant = gh.CutBHelpers._second_tenant

    def _campus(self, tenant, mode):
        with gh.cutc_on(self, tenant):
            artifact = gh.cutc_ratify(self)
            _, card = gh.cutc_card(self)
            path, fake = gh.cutc_fake(self)
            child = cutc_child(self, path, fake, mode)
        return SimpleNamespace(tenant=tenant, artifact=artifact, card=card, path=path, fake=fake, child=child)

    def _states(self, card):
        return [(a['outbox']['state'], a['outbox']['lease_generation']) for a in gh.cutc_attempts(self, card)]

    def test_C_W6_a_lost_intent_acknowledgment_calls_nothing_then_recovers_by_lookup(self):
        """C-W6 — F4 / U8 (plan v2 §3.4), with A16's attempt id kept.

        Failure modes: B's COMMIT reaches the server and its acknowledgment
        is lost — a performer that enters C anyway, or treats the claimed row
        it later finds as its own entry permit, may call twice. The child's
        connection forwards the COMMIT that follows the permit INSERT, reads
        its result, then closes the socket; the child reconnects and beats
        again, then exits. Expected: zero accepts in both beats; the child's
        stderr carries the attempt id (a record id); after the lease, a
        parent beat's D settles g=1 → B at g=2 → one receipt whose entry
        lease_generation is 2 (B did commit: the COMMIT was forwarded).
        σ: enter any claimed row whose claimant equals this process's (the
        child's second beat then calls) → asserts on STATE.
        Role: owner DSN. Stepped over: one 10-s lease.
        First RED on B: "a claimed row exists after the child" (none).
        """
        x = self._campus(db_util.TENANT, 'ack_lost_intent')
        attempts = gh.cutc_attempts(self, x.card)
        self.assertEqual(self._states(x.card), [('claimed', 1)], x.child.stderr[-3000:])
        self.assertEqual(gh.cutc_store(x.path, x.tenant), ([], {}))
        self.assertIn(attempts[0]['attempt_id'], x.child.stderr)
        self.assertEqual([('world' in b) for b in cutc_child_beats(x.child.stdout)], [True, False])
        gh.cutc_leases_expired(self)
        out = gh.cutc_beat(self, x.fake, 'fictional-cutc-parent')
        receipts, calls = gh.cutc_store(x.path, x.tenant)
        self.assertEqual((len(receipts), calls), (1, {'accepted': 1}), out)
        self.assertEqual(receipts[0]['entry']['lease_generation'], 2)
        operations = gh.cutc_operations(self, x.card)
        self.assertLess(operations.index('recovery_completed'), operations.index('lease_reclaimed'))

    def test_C_W7_death_before_intent_commit_after_ack_or_before_accept_never_double_enters(self):
        """C-W7 — F5, F6; F2 and F3 folded (plan v2 A13: no σ of their own).

        Failure modes: a worker dies (ii) after B's acknowledged intent, at
        the fence's lookup; (iii) at C1, after `eh_validate_entry` and before
        `accept`; (i) just before B's COMMIT is sent. Expected: (ii)/(iii)
        a claimed row at g=1, zero calls, and after the lease D settles g=1
        and B reclaims at g=2 — one receipt, entered under the g=2 permit,
        the g=1 permit never used; (i) the episode is queued with no attempt
        (nothing of B committed) and the next beat prepares attempt_ids[0]
        at g=1 — one receipt. (i)'s assertions carry F2/F3 and are disclosed
        as having no σ of their own (the slot is SQL-derived).
        σ: remove pass 3's expired-claim arm → asserts on STATE (no receipt
        after the lease). Role: owner DSN. Stepped over: one 10-s lease.
        First RED on B: "(ii) a claimed row exists after the child" (none).
        """
        a = self._campus(db_util.TENANT, 'exit_at_lookup')
        with gh.cutc_on(self, a.tenant):
            self.assertEqual(self._states(a.card), [('claimed', 1)], a.child.stderr[-3000:])
            self.assertEqual((a.child.returncode, gh.cutc_store(a.path, a.tenant)), (32, ([], {})))
        b = self._campus(self._second_tenant(), 'exit_before_accept')
        with gh.cutc_on(self, b.tenant):
            self.assertEqual(self._states(b.card), [('claimed', 1)], b.child.stderr[-3000:])
            self.assertEqual((b.child.returncode, gh.cutc_store(b.path, b.tenant)), (33, ([], {})))
        c = self._campus(self._second_tenant(), 'exit_before_intent_commit')
        with gh.cutc_on(self, c.tenant):
            episode = gh.cutc_episode(self, c.card) or {}
            self.assertEqual((c.child.returncode, episode.get('phase'), gh.cutc_attempts(self, c.card)),
                             (31, 'queued', []), c.child.stderr[-3000:])
            out = gh.cutc_beat(self, c.fake, 'fictional-cutc-parent')
            self.assertEqual([(x['attempt_id'], x['outcome'], x['outbox']['lease_generation'])
                              for x in gh.cutc_attempts(self, c.card)], [(episode['attempt_ids'][0], 'accepted', 1)], out)
        gh.cutc_leases_expired(self, [a.tenant, b.tenant])
        for x in (a, b):
            with gh.cutc_on(self, x.tenant):
                out = gh.cutc_beat(self, x.fake, 'fictional-cutc-parent')
                receipts, calls = gh.cutc_store(x.path, x.tenant)
                self.assertEqual((len(receipts), calls), (1, {'accepted': 1}), out)
                permits = gh.cutc_attempts(self, x.card)[0]['permits']
                self.assertEqual([p['generation'] for p in permits], [1, 2])
                self.assertEqual(receipts[0]['entry']['permit_id'], permits[1]['permit_id'])

    def test_C_W8_death_after_the_fake_committed_is_recovered_by_lookup_never_by_accept(self):
        """C-W8 — F7 (kill point C2), and Contract §8 family 10 through the worker.

        Failure modes: the fake committed its receipt and the worker died
        before the PostgreSQL outcome; recovery that calls `accept` again (a
        `replay` row), spends a new permit, or refuses a historical
        acceptance because authority later changed. Three campuses, each
        child killed right after the real accept: (base) nothing more; (a)
        the artifact revoked through the route; (b) a campus freeze thrown
        with `set_freeze` — each before the parent's beat. Expected: the
        receipt is recorded from the lookup (provenance lookup_result), one
        governed contact fact, the fake's calls 1 accepted and 0 replay, and
        the permit count unchanged by recovery (still 1). The campus freeze
        dies with its throwaway campus.
        σ: D calls `accept` instead of lookup-first → asserts on STATE (a
        `replay` row). Role: owner DSN. Stepped over: one 10-s lease.
        First RED on B: "fake receipts = 1 after the child" (0).
        """
        from packages.spine.notify.freeze import set_freeze
        base = self._campus(db_util.TENANT, 'exit_after_accept')
        self.assertEqual(len(gh.cutc_store(base.path, base.tenant)[0]), 1, base.child.stderr[-3000:])
        revoked = self._campus(self._second_tenant(), 'exit_after_accept')
        frozen = self._campus(self._second_tenant(), 'exit_after_accept')
        for x in (base, revoked, frozen):
            with gh.cutc_on(self, x.tenant):
                self.assertEqual([(a['status'], a['outbox']['state'], len(a['permits']))
                                  for a in gh.cutc_attempts(self, x.card)], [('prepared', 'claimed', 1)])
                self.assertEqual((x.child.returncode, gh.cutc_store(x.path, x.tenant)[1]), (23, {'accepted': 1}))
        with gh.cutc_on(self, revoked.tenant):
            gh.cutc_revoke(self, revoked.artifact['artifact_id'])
        with gh.cutc_on(self, frozen.tenant):
            set_freeze(self.conn, actor_ref='dean-rivera', reason='Fictional freeze after a possible entry.',
                       frozen=True, tenant_id=frozen.tenant)
        gh.cutc_leases_expired(self, [base.tenant, revoked.tenant, frozen.tenant])
        for x in (base, revoked, frozen):
            with gh.cutc_on(self, x.tenant), self.subTest(campus=x.tenant):
                out = gh.cutc_beat(self, x.fake, 'fictional-cutc-parent')
                self.assertEqual([(a['status'], a['outcome'], a['result_provenance'], len(a['permits']))
                                  for a in gh.cutc_attempts(self, x.card)],
                                 [('observed', 'accepted', 'lookup_result', 1)], out)
                self.assertEqual(len(gh.cutc_governed(self, x.card)), 1)
                self.assertEqual(gh.cutc_store(x.path, x.tenant)[1], {'accepted': 1})

    def test_C_W9_a_lost_outcome_acknowledgment_calls_nothing_more(self):
        """C-W9 — F8, kill point C3 (plan v2 §3.5).

        Failure modes: the fence's COMMIT (the outcome) reaches the server and
        its acknowledgment is lost; a performer that then retries `accept`,
        or reads "nothing was written", calls twice. The child's connection
        forwards the COMMIT of the transaction that ran `eh_validate_entry`,
        then closes the socket; the child reconnects and beats again.
        Expected: one receipt, the fake's calls 1 accepted and 0 replay
        across both child beats and a later parent beat; the attempt
        observed from the accept result.
        σ: retry `accept` after an uncertain outcome COMMIT → asserts on
        STATE (a `replay` row). Role: owner DSN. No lease wait.
        First RED on B: "receipts = 1" (0).
        """
        x = self._campus(db_util.TENANT, 'ack_lost_outcome')
        receipts, calls = gh.cutc_store(x.path, x.tenant)
        self.assertEqual(len(receipts), 1, x.child.stderr[-3000:])
        self.assertEqual(calls, {'accepted': 1})
        self.assertEqual([('world' in b) for b in cutc_child_beats(x.child.stdout)], [True, False])
        self.assertEqual([(a['status'], a['outcome'], a['result_provenance']) for a in gh.cutc_attempts(self, x.card)],
                         [('observed', 'accepted', 'accept_result')])
        out = gh.cutc_beat(self, x.fake, 'fictional-cutc-parent')
        self.assertEqual(gh.cutc_store(x.path, x.tenant)[1], {'accepted': 1}, out)

    def test_C_W14_a_lease_that_expires_during_a_live_callback_is_not_stolen(self):
        """C-W14 — R4 (plan v2 §5).

        Failure modes: a second worker treats a lease that expired DURING a
        live callback as abandoned and recovers or re-enters it while the
        first is still inside `accept`. The child's accept waits, inside the
        callback, until the PARENT releases it (#912: formerly a 12-s sleep,
        which left the parent a ~2-s window held by speed), then makes the
        real call. The parent beats once the lease has expired on the
        database clock and the database shows the child's fence open; it
        releases the child only after its handoff organ returned, so its D
        always meets the fence's card lock for 250 ms → contention, no call.
        The child's receipt records (entry inside the permit window), its
        organ counts over_budget ≥ 1, and no `replay` exists.
        σ: commit the fence after `eh_validate_entry` and call `accept`
        outside it → asserts on STATE (the parent reconciles and a `replay`
        or a second outcome appears; or, first, the child's session is not
        seen in an open transaction during its callback). Role: owner DSN.
        Real wait: one 10-s lease.
        First RED on B: "receipts = 1" (0).
        """
        from packages.spine import worker
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        folder = tempfile.TemporaryDirectory(prefix='fictional-cutc-marker-')
        self.addCleanup(folder.cleanup)
        marker, release, sessions = (Path(folder.name) / n for n in ('entered', 'released', 'sessions'))
        self.addCleanup(release.touch)  # never leave the child waiting, whatever fails first
        proc = subprocess.Popen([sys.executable, '-B', '-c', CUTC_CHILD,
                                 cutc_child_spec(path, fake, 'slow_accept', sessions, marker=str(marker),
                                                 release=str(release))],
                                cwd=db_util.REPO, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(cutc_reap, proc)
        deadline = time.monotonic() + 60
        while not marker.exists() and proc.poll() is None and time.monotonic() < deadline:
            time.sleep(0.05)
        parent, counts, real_handoff = {}, {'lookup': 0, 'accept': 0}, worker._handoff

        def handoff_then_release(*a, **k):
            try:
                return real_handoff(*a, **k)
            finally:
                release.touch()  # D has met the open fence by now; the callback may go on
        if marker.exists():  # on B the child never reaches a callback
            gh.cutc_leases_run_out(self)
            # The database's own view (#912, #1191): among every session the
            # child opened (known by the server's own pid and backend_start),
            # exactly one is in an open transaction holding the fence's PRE
            # lock on the heads, whatever other sessions the worker keeps.
            known = cutc_child_sessions(sessions)
            fence = self.conn.execute(
                "SELECT a.state, EXISTS(SELECT 1 FROM pg_locks l WHERE l.pid=a.pid AND l.granted AND l.locktype='relation' "
                "AND l.relation='spine.emergency_handoff_heads'::regclass AND l.mode='ShareLock') "
                'FROM pg_stat_activity a JOIN unnest(%s::int[], %s::timestamptz[]) s(pid, started) '
                'ON a.pid = s.pid AND a.backend_start = s.started',
                ([p for p, _ in known], [t for _, t in known])).fetchall()
            self.assertEqual(len(cutc_fence_sessions(fence)), 1,
                             "the child's lease expired without exactly one child session inside an open fence "
                             f'holding its locks (sessions seen: {fence}): the callback is not under the locks it '
                             'must hold')
            counts = gh.cutc_counting(fake)
            with patch.object(worker, '_handoff', handoff_then_release):
                parent = gh.cutc_beat(self, fake, 'fictional-cutc-parent')
        release.touch()
        try:
            stdout, stderr = proc.communicate(timeout=60)
        except subprocess.TimeoutExpired:
            self.fail('bound reached: the slow-accept child did not finish in 60 s')
        receipts, calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual(len(receipts), 1, stderr[-3000:])
        self.assertGreaterEqual(gh.cutc_organ(parent).get('contention', 0), 1, parent)
        self.assertEqual(counts['accept'], 0)
        self.assertGreaterEqual(gh.cutc_organ(cutc_child_beats(stdout)[0]).get('over_budget', 0), 1)
        self.assertEqual(calls, {'accepted': 1})
        self.assertEqual([(a['status'], a['outcome'], a['result_provenance']) for a in gh.cutc_attempts(self, card)],
                         [('observed', 'accepted', 'accept_result')])

    def _listed_open(self, episode_id):
        """The episode's (phase, manual_reason, recovery_pending) as the
        operator's open list shows it, or None when it is not listed."""
        gh.handoff_login(self)
        listed = self.client.get('/api/console/emergency-handoffs?scope=open')
        self.assertEqual(listed.status_code, 200, listed.text)
        items = [i for i in listed.json()['items'] if i['episode_id'] == episode_id]
        return (items[0]['phase'], items[0]['manual_reason'], items[0]['recovery_pending']) if items else None


class GovernedHandoffCutCSqliteBoundary(unittest.TestCase):
    """PR-117 Cut C, family 7: C-W19, C-W20 — the fake's own store failing.

    The store is made busy by a test SQLite connection holding
    `BEGIN IMMEDIATE` (the fake's `busy_timeout` is 100 ms), or missing by
    renaming its file away and back; nothing edits the store's rows. Owner
    DSN. Beats after an uncertain accept repeat under a bound of four, since
    settlement, restoration and reclaim may take more than one beat.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def _busy_beat(self, path, fake, claimant):
        """One beat while the store is write-locked: the fence's lookup reads
        (a reserved lock leaves reading open), its accept cannot begin, and
        the fake reports `unavailable`."""
        holder = sqlite3.connect(path, isolation_level=None, timeout=0.1)
        try:
            holder.execute('BEGIN IMMEDIATE')
            return gh.cutc_beat(self, fake, claimant)
        finally:
            holder.close()

    def _beat_until_receipt(self, path, fake, claimant, bound=4):
        outs = []
        for _ in range(bound):
            outs.append(gh.cutc_beat(self, fake, claimant))
            if gh.cutc_store(path, db_util.TENANT)[0]:
                return outs
        self.fail(f'bound reached: no receipt after {bound} beats: {outs}')

    def _pending(self, card):
        episode = gh.cutc_episode(self, card)
        return episode['recovery_pending'] if episode else None

    def test_C_W19_a_busy_store_during_accept_is_reconciled_then_restored(self):
        """C-W19 — R11 / U4 (plan v2 §4).

        Failure modes: an `unavailable` accept (the store was busy) treated
        as "not entered" and re-claimed without a lookup; or the episode left
        stuck after the store recovers. During beat 1 a test connection holds
        the store's write lock: accept-result `unavailable`, the outbox
        `reconcile`, P, `manual_required/backend_unavailable`, zero receipts.
        After release and the lease: lookup `not_seen` → settle `pending` →
        `seam_restored` → `lease_reclaimed` → one receipt entered at
        lease_generation 2.
        σ: treat an `unavailable` accept as not-entered and re-claim without
        lookup → asserts on STATE. Role: owner DSN. Stepped over: one 10-s lease.
        First RED on B: "outbox `reconcile`" (no row).
        """
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        busy = self._busy_beat(path, fake, 'fictional-cutc-w19')
        attempts = gh.cutc_attempts(self, card)
        self.assertEqual([a['outbox']['state'] for a in attempts], ['reconcile'], busy)
        episode = gh.cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['manual_reason'], episode['recovery_pending']),
                         ('manual_required', 'backend_unavailable', True))
        self.assertEqual((attempts[0]['actual_result_kind'], attempts[0]['result_provenance'],
                          gh.cutc_store(path, db_util.TENANT)), ('unavailable', 'accept_result', ([], {})))
        gh.cutc_leases_expired(self)
        self._beat_until_receipt(path, fake, 'fictional-cutc-w19')
        receipts, calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual(([r['entry']['lease_generation'] for r in receipts], calls), ([2], {'accepted': 1}))
        operations = gh.cutc_operations(self, card)
        for operation in ('recovery_completed', 'seam_restored', 'lease_reclaimed'):
            self.assertIn(operation, operations)
        self.assertFalse(self._pending(card))

    def test_C_W20_a_missing_or_foreign_store_never_invents_not_seen(self):
        """C-W20 — R12 (GD §1: "a different empty store must not turn an old
        uncertain attempt into not_seen"); R14 folded (plan v2 A13: no σ of its own).

        Failure modes: with the pinned store missing, or a fake of another
        `store_uuid` in the seam, a lookup's `unavailable` (or no lookup at
        all) is read as `not_seen`, which would settle a possibly-entered
        attempt and let the ladder move. Beat 1 makes the attempt uncertain
        (a busy store: `reconcile`, P). Then the store file is renamed away:
        over three beats no `not_seen` is ever appended, P stays true, the
        file is never re-created (the fake opens `mode=rw`), `contact_index`
        stays 0 and no attempt exists at index 1 (R14, carried here). A fake
        of another `store_uuid` appends nothing for the pinned attempt. The
        file restored, recovery completes: one receipt.
        σ: map a lookup `unavailable` to `not_seen` → asserts on STATE.
        Role: owner DSN. Stepped over: one 10-s lease.
        First RED on B: "P true" (no episode).
        """
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        busy = self._busy_beat(path, fake, 'fictional-cutc-w20')
        self.assertIs(self._pending(card), True, busy)
        moved = path.with_name('fictional-moved-away.sqlite3')
        os.rename(path, moved)
        gh.cutc_leases_expired(self)
        for _ in range(3):
            out = gh.cutc_beat(self, fake, 'fictional-cutc-w20')
            attempts = gh.cutc_attempts(self, card)
            self.assertEqual(([o['kind'] for o in attempts[0]['lookup_observations'] if o['kind'] == 'not_seen'],
                              self._pending(card), path.exists()), ([], True, False), out)
            self.assertEqual((gh.cutc_episode(self, card)['contact_index'], [a['contact_index'] for a in attempts]), (0, [0]))
        observed = len(attempts[0]['lookup_observations'])
        _, foreign = gh.cutc_fake(self)
        gh.cutc_beat(self, foreign, 'fictional-cutc-w20')
        self.assertEqual((len(gh.cutc_attempts(self, card)[0]['lookup_observations']), self._pending(card)), (observed, True))
        os.rename(moved, path)
        self._beat_until_receipt(path, fake, 'fictional-cutc-w20')
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1], {'accepted': 1})
        self.assertFalse(self._pending(card))
    def test_E539_F7_a_fresh_card_beaten_while_the_store_is_substituted_makes_no_contact(self):
        """#539 F7 (ruling 222), through `_intent` and `_enter`.

        Failure modes: before the first contact of a fresh card, a fresh
        store carrying the same in-file UUID is put at the store's path;
        the fence's lookup reads it as the store, `accept` makes the
        contact into a file that is not the enrolled one, and its receipt
        proves nothing about the real store. Built: the original renamed
        aside (kept alive) and a lawfully enrolled same-UUID store renamed
        onto the path; the fake's calls counted; one beat. Expected: the
        substitute untouched and `accept` called 0 times; the attempt in
        `reconcile` with an `unavailable` lookup observation; the episode
        `manual_required/backend_unavailable` with recovery pending; the
        fake's warnings all "fixture file is not the enrolled store".
        σ: remove both identity checks (`_connect` steps 4 and 6,
        handoff_fake.py) → the substitute holds `{'accepted': 1}`; either
        one alone still refuses a file swapped before the call.
        Role: owner DSN. Real wait: none.
        First RED on main 113f404f: the substitute's calls, the
        accept count and its receipts were ({'accepted': 1}, 1, 1).
        """
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        swap_in(self, path, path.with_name('fictional-original-aside.sqlite3'),
                same_uuid_store(self, fake.store_uuid))
        counts = gh.cutc_counting(fake)
        with self.assertLogs(FAKE_LOG, 'WARNING') as logs:
            out = gh.cutc_beat(self, fake, 'fictional-cutc-f7')
            receipts, calls = gh.cutc_store(path, db_util.TENANT)
            self.assertEqual((calls, counts['accept'], len(receipts)), ({}, 0, 0), out)
        attempts, episode = gh.cutc_attempts(self, card), gh.cutc_episode(self, card)
        self.assertEqual([(a['outbox']['state'], [o['kind'] for o in a['lookup_observations']]) for a in attempts],
                         [('reconcile', ['unavailable'])], out)
        self.assertEqual((episode['phase'], episode['manual_reason'], episode['recovery_pending']),
                         ('manual_required', 'backend_unavailable', True))
        self.assertEqual(set(logs.output), {NOT_ENROLLED})

    def test_E539_F14_a_named_pipe_at_the_journal_is_refused_through_the_beat_and_the_claim_is_the_routes(self):
        """#539 F14 (the beat lens's round-two finding, through the beat).

        Failure modes: a named pipe at the store's -journal makes the
        fake's first statement wait inside the fence: the beat does not
        return, nobody is contacted or paged, and the operator's claim
        answers 503 while the fence holds the episode. Built: a fresh card,
        its store and an on-call contact, a named pipe at the store's
        -journal; one real `worker.beat` on its own connection in a thread,
        given 20 s; then the operator claims the episode through the
        console route. Expected: the beat returns without error; the
        episode `manual_required/backend_unavailable` with recovery
        pending; one page bound to it; the claim answered by the route
        itself (200 or its own 409 refusal, not 503: the fence is closed);
        the fake's warning "fixture
        file is not the enrolled store". The pipe is let go and removed at
        the end in every case.
        σ: drop the sibling check (`_connect`, handoff_fake.py) → the beat
        still waits after 20 s and the claim answers 503.
        Role: owner DSN. Real wait: none; the bound only names how long the
        beat was given.
        """
        from packages.spine import worker
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, 'fictional-handoff-oncall'))
        journal = f'{path}-journal'
        os.mkfifo(journal)
        own = worker._connect(db_util.DSN, db_util.TENANT)
        self.addCleanup(own.close)
        kept, errors = kept_warnings(self), []

        def beat():
            try:
                worker.beat(own, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-cutc-f14')
            except BaseException as exc:  # noqa: BLE001 — reported below, never swallowed
                errors.append(repr(exc))
        running = threading.Thread(target=beat, daemon=True)
        try:
            running.start()
            running.join(60)
            returned = not running.is_alive()
            episode = gh.cutc_episode(self, card)
            gh.handoff_login(self)
            claim = self.client.post('/api/console/emergency-handoffs/' + episode['episode_id'] + '/claim',
                                     json={'request_id': str(uuid4()),
                                           'reason': 'Fictional named human takes the handoff.'})
        finally:
            for _ in range(30):
                if not running.is_alive():
                    break
                try:   # a writer opens and closes the pipe: SQLite's waiting open goes on
                    os.close(os.open(journal, os.O_WRONLY | os.O_NONBLOCK))
                except OSError:
                    pass
                running.join(1)
            os.unlink(journal)
        self.assertEqual((returned, errors), (True, []), (episode, claim.status_code))
        self.assertEqual((episode['phase'], episode['manual_reason'], episode['recovery_pending']),
                         ('manual_required', 'backend_unavailable', True))
        self.assertEqual([p['subject_id'] for p in gh.cutc_pages(self)], [episode['episode_id']])
        self.assertIn(claim.status_code, (200, 409), claim.text)   # the route's own answers; a held fence gives 503
        self.assertEqual(set(kept), {'fixture file is not the enrolled store'})


class GovernedHandoffCutCPerformerCure(unittest.TestCase):
    """PR-125, the performer's cure: the fictional enclosure around pass 5
    (E-W1, E-W1b, E-W2, E-W3), the organ's report beside its error (E-W4),
    pass 5's per-row isolation under the contract's timeouts (E-W5), S2
    restoration of the attempt the guard reads (E-W6, E-W6b), and the IDLE
    check after an uncertain ACK (E-W7, E-W7b). Owner DSN; one fresh
    fictional campus per method (the isolated store fixture).
    PR-142 (maker 4706, 2026-09-30): E-W6 is replaced by AM2-W1, S2's
    restoration at the episode's current index once E-19's amendment lifts
    R5's restriction; AM2-W2 and AM2-W3 witness E-17's pinned binding, and
    AM2-W4 S2's refused-current arm.
    PR-156 (maker 4717, 2026-09-30): residual E-27's seven witnesses —
    E27-W1 to E27-W6 and E27-W3b — hold that each store guard reads its
    clock after the waits these witnesses construct, and that
    `_uncertain` takes ROWS(ep) before its write."""
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    # ── apparatus ───────────────────────────────────────────────────────
    def _discovered(self, card):
        """B's typed store discovery (a fixture act, as C-W23c's): with no
        head, the guard derives manual_required/artifact_missing, not_due."""
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            return str(self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) '
                                         'VALUES(%s,%s) RETURNING episode_id', (db_util.TENANT, card)).fetchone()[0])

    def _oncall(self):
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, 'fictional-cure-oncall'))

    def _flag_false(self):
        return self.conn.execute('UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s',
                                 (db_util.TENANT,)).rowcount

    def _census(self):
        """What pass 5 may write, for this campus: page rows, staged
        page.sent facts, and each episode's phase, reason and page columns."""
        q = lambda sql: self.conn.execute(sql, (db_util.TENANT,)).fetchall()
        return {'pages': q("SELECT count(*) FROM spine.pages WHERE tenant_id=%s AND subject_kind='emergency_handoff'"),
                'page_sent': q("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='page.sent'"),
                'episodes': q('SELECT phase,manual_reason,page_status,page_id FROM spine.emergency_handoffs '
                              'WHERE tenant_id=%s ORDER BY episode_id')}

    def _owed_unpaged(self, episode):
        """The construction's precondition, read: an absorbing manual episode,
        unpaged, whose first deadline is more than 10 s away — so no pass 1–4
        nomination can name it in the next beat."""
        row = self.conn.execute(
            "SELECT phase,manual_reason,page_status,page_id,first_due_at>clock_timestamp()+interval '10 seconds' "
            'FROM spine.emergency_handoffs WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode)).fetchone()
        if row[4] is not True:
            self.fail('bound reached: the construction outlived the first deadline (origin + 50 s)')
        self.assertEqual(row[:4], ('manual_required', 'artifact_missing', 'not_due', None))

    def _flipping(self):
        """A watching connection (CutCWatch/CutCCursor) whose hook sets this
        campus non-synthetic ONCE, just before pass 5's nomination SELECT is
        sent — the organ's entry check has then read the flag true, and the
        connection holds no lock there (autocommit, between transactions)."""
        flipped = []

        def before(text):
            if not flipped and 'spine.emergency_handoffs' in text and 'page_id IS NULL' in text:
                flipped.append(self._flag_false())
        conn = cutc_watch(db_util.DSN, db_util.TENANT, before_statement=before)
        self.addCleanup(conn.close)
        return conn, flipped

    def _unsent(self, withhold):
        conn = CutCUnsentCommit.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.cursor_factory = CutCCursor
        conn.cutc_seen, conn.cutc_withhold = [], withhold
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
        return conn

    def _world(self, conn, fake, claimant):
        """One beat on `conn`; returns the beat's value or the exception that
        left it, so a RED line can show what the beat did instead."""
        from packages.spine.worker import beat
        pid = conn.info.backend_pid
        try:
            left = beat(conn, tenant_id=db_util.TENANT, adapter=fake, claimant=claimant)
        except psycopg.OperationalError as exc:
            left = exc
        return left, pid

    def _session_gone(self, pid):
        """The server has ended the closed connection's session, so its open
        transaction is rolled back and its locks are gone."""
        gh.cutc_until(self, 'SELECT NOT EXISTS(SELECT 1 FROM pg_stat_activity WHERE pid=%s)', (pid,), 60,
                      'the closed session ' + str(pid) + ' ended')

    def _probe(self, sql, params):
        """`gh.handoff_named`'s shape — the sqlstate and constraint name, read
        after `SET CONSTRAINTS ALL IMMEDIATE`, as `spine_app` — but always
        rolled back and RETURNED, so a witness asserts it last: None when the
        store admits the write, else (sqlstate, constraint). Any other error,
        or an update that matched no row, reads red, never a pass."""
        try:
            with self.conn.transaction(force_rollback=True):
                self.conn.execute('SET LOCAL ROLE spine_app')
                self.conn.execute(sql, params)
                self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
        except psycopg.Error as exc:
            return exc.sqlstate, exc.diag.constraint_name
        return None

    # ── the enclosure (door 4679 B1, A5) ────────────────────────────────
    def test_E_W1_a_campus_flagged_false_before_the_beat_is_refused_before_any_write(self):
        """E-W1 — door 4679 B1 (its B4.c), R1.

        Failure mode: pass 5 runs outside the fictional enclosure, so on a
        campus whose `synthetic` flag is false it writes an emergency page and
        its `page.sent` fact, silently. Construction: a card with no head, B's
        typed discovery (manual_required/artifact_missing, unpaged, owed), an
        on-call row, then the flag set false; one beat with no seam. Passes
        1–4 nominate nothing in that beat: the card has its episode (pass 1);
        `artifact_missing` is absorbing, in neither `_BINDABLE` nor `_INVALID`
        (2a); the first deadline is > 10 s away and the basis is not
        discovery_only (2b); no attempt exists and the reason is not a seam
        reason (3); the phase is not queued/awaiting_human (4) — so on the tip
        nothing reaches `_start`'s check before pass 5 writes.
        Surface: the beat's `errors`/organ value; `spine.pages`, staged
        `page.sent`, the episode's page columns.
        σ (R1's hunk): drop `sweep`'s entry check → the refusal arrives from
        pass 5's prelude after entry, with the organ value beside it → RED at
        "no organ value".
        First RED on 419912b4: the error (None — a page was written)."""
        _, card = gh.cutc_card(self)
        episode = self._discovered(card)
        self._oncall()
        self._owed_unpaged(episode)
        self.assertEqual(self._flag_false(), 1)
        before = self._census()
        out = gh.cutc_beat(self, None, 'fictional-cure-w1')
        self.assertEqual(out['errors'].get('emergency_handoff'), CUTC_NOT_FICTIONAL, out.get('emergency_handoff'))
        self.assertEqual(self._census(), before)
        self.assertNotIn('emergency_handoff', out, 'an entry refusal moved nothing and stays a plain error (R4)')

    def test_E_W1b_a_flag_flipped_during_the_beat_is_seen_before_pass_five_writes(self):
        """E-W1b — R2: every write of pass 5 begins with PRE(t).

        Failure mode: the entry check passed, then the campus was flagged
        non-synthetic before pass 5's first transaction; pass 5 pages anyway.
        Construction: an on-call row and a card with no head; one beat on a
        watching connection whose hook flips the flag just before pass 5's
        nomination SELECT (no lock held there). In that beat pass 1 discovers
        the card (committed while the flag was true) and pass 5 owes it a
        page (manual_required/artifact_missing).
        Surface: `spine.pages`, staged `page.sent`, the episode's page
        columns; the beat's error, and the organ value beside it (R4).
        σ (R2's hunk): `_page_owed` without its PRE(t) prelude → a page is
        written → RED at the first assertion.
        First RED on 419912b4: "pages = 0" (a page was written)."""
        self._oncall()
        _, card = gh.cutc_card(self)
        conn, flipped = self._flipping()
        from packages.spine.worker import beat
        out = beat(conn, tenant_id=db_util.TENANT, adapter=None, claimant='fictional-cure-w1b')
        census = self._census()
        self.assertEqual((census['pages'], census['page_sent']), ([(0,)], [(0,)]), out.get('emergency_handoff'))
        self.assertEqual(census['episodes'], [('manual_required', 'artifact_missing', 'not_due', None)])
        self.assertEqual(flipped, [1], 'the hook never fired: the flag was not flipped mid-beat')
        self.assertEqual(out['errors'].get('emergency_handoff'), CUTC_NOT_FICTIONAL)
        self.assertEqual(gh.cutc_organ(out).get('discovered'), 1, 'what committed before the refusal is reported beside it')

    def test_E_W2_an_idle_campus_created_non_synthetic_is_refused_loudly(self):
        """E-W2 — door 4679 A5, R1.

        Failure mode: an idle campus that is not synthetic gets an ordinary
        zero report, as if the enclosure served it. Construction: a campus
        row created with `synthetic = false` and nothing else; one beat.
        Surface: the beat's `errors` and organ value; the campus's episodes
        and pages (none may be written).
        σ (R1's hunk): drop `sweep`'s entry check → a zero report, no error.
        First RED on 419912b4: the error (None — a normal zero report)."""
        campus = str(uuid4())
        label = uuid4().hex.translate(str.maketrans('0123456789', 'ghijklmnop'))
        self.conn.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                          "VALUES(%s,%s,'Fictional Campus Created Non-Synthetic',false)", (campus, 'cure-' + label))
        with gh.cutc_on(self, campus):
            out = gh.cutc_beat(self, None, 'fictional-cure-w2')
            self.assertEqual(out['errors'].get('emergency_handoff'), CUTC_NOT_FICTIONAL, out.get('emergency_handoff'))
            self.assertNotIn('emergency_handoff', out)
            self.assertEqual(self._census(), {'pages': [(0,)], 'page_sent': [(0,)], 'episodes': []})

    def test_E_W3_with_no_oncall_the_unconfigured_mark_is_inside_the_enclosure(self):
        """E-W3 — R2's other write (`unconfigured_contact`).

        Failure mode: with no on-call row, pass 5 marks an owed episode
        `unconfigured_contact` on a campus that is no longer synthetic.
        Construction: as E-W1b with NO on-call row — pass 1 discovers the card
        while the flag is true, the hook flips it before pass 5's nomination.
        Surface: the episode's `page_status`; the beat's error.
        σ (R2's hunk): `_page_owed` without its PRE(t) prelude → the mark is
        written → RED at the first assertion.
        First RED on 419912b4: "page_status = not_due" (unconfigured_contact
        was written)."""
        _, card = gh.cutc_card(self)
        conn, flipped = self._flipping()
        from packages.spine.worker import beat
        out = beat(conn, tenant_id=db_util.TENANT, adapter=None, claimant='fictional-cure-w3')
        self.assertEqual(self._census()['episodes'], [('manual_required', 'artifact_missing', 'not_due', None)],
                         out.get('emergency_handoff'))
        self.assertEqual(flipped, [1], 'the hook never fired: the flag was not flipped mid-beat')
        self.assertEqual(out['errors'].get('emergency_handoff'), CUTC_NOT_FICTIONAL)

    # ── the report beside the error (door 4679 A4 / B-12; door 4678 A1) ──
    def test_E_W4_a_pass_five_failure_keeps_the_committed_counts_beside_the_error(self):
        """E-W4 — R4: the worker's `_Partial` convention.

        Failure mode: pass 5 cannot run (`_ack_minutes` raises LookupError,
        the seeded `oncall_page_ack` row missing) after passes 1–4 committed
        an accept, and the organ's value — the only report of that accept —
        is dropped. Construction: the row removed for this method only
        (restored by cleanup; this class owns its database), a ready episode,
        one beat with the fake.
        Surface: `out['emergency_handoff']` and `errors['emergency_handoff']`;
        the fake's store.
        σ (R4's hunk): the organ statement calls `sweep` directly again →
        RED at the first assertion.
        First RED on 419912b4: "'emergency_handoff' in out" (the key is absent)."""
        gh.cutc_ratify(self)
        gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        saved = [r[0] for r in self.conn.execute(
            "SELECT to_jsonb(p) FROM spine.send_policy p WHERE policy_key='oncall_page_ack'").fetchall()]
        self.assertTrue(saved)
        self.conn.execute("DELETE FROM spine.send_policy WHERE policy_key='oncall_page_ack'")
        for row in saved:
            self.addCleanup(self.conn.execute, 'INSERT INTO spine.send_policy SELECT * FROM '
                            'jsonb_populate_record(NULL::spine.send_policy,%s)', (json.dumps(row),))
        out = gh.cutc_beat(self, fake, 'fictional-cure-w4')
        self.assertIn('emergency_handoff', out, out['errors'])
        self.assertEqual(out['emergency_handoff'].get('accepted'), 1, out['emergency_handoff'])
        self.assertEqual(out['errors'].get('emergency_handoff'),
                         "LookupError: send_policy carries no 'oncall_page_ack' row — the page clock "
                         'is unconfigured and this sweep refuses to guess')
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1], {'accepted': 1})

    # ── pass 5, isolated per row under the contract's timeouts ──────────
    def test_E_W5_a_held_episode_lock_is_contention_and_the_next_page_is_sent(self):
        """E-W5 — R3 and R2's timeouts (door 4679 A4).

        Failure mode: pass 5 takes no `lock_timeout` and no per-row
        isolation, so one episode's held row lock stalls the worker for as
        long as it is held, and no later row is paged meanwhile.
        Construction: two cards with no head, B's typed discovery for each
        (owed, unpaged; no pass 1–4 nomination names either — see E-W1), an
        on-call row; a second connection holds `FOR UPDATE` on the first
        episode, released by a named `threading.Timer` at 15 s (and by
        cleanup). The Timer is the bound: a beat that blocks returns once it
        fires, so the method is finite either way.
        Surface: whether the release happened before the beat returned; the
        organ's `contention`, `pages`, `failures`; `spine.pages`.
        σ (R3's hunk): pass 5's owed loop without `_isolated` → contention
        escapes and the second episode is not paged → RED at "contention 1";
        σ' (R2's hunk): `_page_owed` without PRE(t) → no lock_timeout → the
        beat waits → RED at the first assertion.
        First RED on 419912b4: "released is not set" (the beat waited)."""
        _, first_card = gh.cutc_card(self)
        _, second_card = gh.cutc_card(self)
        first, second = self._discovered(first_card), self._discovered(second_card)
        self._oncall()
        for episode in (first, second):
            self._owed_unpaged(episode)
        holder = psycopg.connect(db_util.DSN)  # not autocommit: the row lock lasts until close
        self.addCleanup(holder.close)
        holder.execute('SELECT 1 FROM spine.emergency_handoffs WHERE tenant_id=%s AND episode_id=%s FOR UPDATE',
                       (db_util.TENANT, first))
        released = threading.Event()

        def release():
            released.set()
            holder.close()
        timer = threading.Timer(15, release)
        timer.start()
        self.addCleanup(timer.cancel)
        out = gh.cutc_beat(self, None, 'fictional-cure-w5')
        self.assertFalse(released.is_set(), ('the beat waited for the held row lock', gh.cutc_organ(out)))
        organ = gh.cutc_organ(out)
        self.assertEqual((organ.get('contention'), organ.get('pages'), organ.get('failures')),
                         (1, {'sent': 1, 'unconfigured': 0, 'stale': 0}, []), out)
        self.assertEqual([p['subject_id'] for p in gh.cutc_pages(self)], [second])

    # ── S2 restoration reads the attempt the guard reads (door 4678 B1) ──

    def test_E_W6b_restoration_with_no_attempt_still_restores_and_dispatches(self):
        """E-W6b — R5 keeps what worked (door 4678's drive D8).

        Failure mode: R5's restriction also stops the restoration that
        behaved — an episode manualized `adapter_missing` before any attempt
        is never restored when the seam returns. Construction: a ready
        episode; a no-seam beat (U0 at index 0, no attempt); a beat with the
        seam → `seam_restored`, then dispatch in the same beat.
        Surface: the episode after U0; each organ's `restored`; the progress
        operations; the fake's calls.
        GREEN on 419912b4 BY CONSTRUCTION (the tip's restoration already does
        this); its σ is mandatory: `_CURRENT` → false (the restoration arm
        restores nothing) → RED at "restored 1".
        PR-138 (maker 4706, 2026-09-30): E-19's amendment removes `_CURRENT`;
        from it on, the σ is `_restore` returning None directly after
        `_rows(cur, t, ep)` → RED at "restored 1". Its failure mode is plan
        v2's FM-5."""
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        seamless = gh.cutc_beat(self, None, 'fictional-cure-w6b')
        episode = gh.cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['manual_reason'], episode['contact_index'],
                          gh.cutc_attempts(self, card)), ('manual_required', 'adapter_missing', 0, []), seamless)
        back = gh.cutc_beat(self, fake, 'fictional-cure-w6b')
        self.assertEqual(gh.cutc_organ(back).get('restored'), 1, back)
        self.assertIn('seam_restored', gh.cutc_operations(self, card))
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1], {'accepted': 1})

    def test_AM2_W2_an_episode_pinned_before_its_head_is_replaced_stays_bound_and_goes_manual(self):
        """AM2-W2 — E-17 end to end (PR-138; plan v2 §5.2).

        Failure modes: FM-3 — an episode pinned to head A while A's proof
        was pending is bound to B, the head that replaced A, and B's ladder
        is run under an authority the episode never had. FM-4 — the organ
        asks to bind what the store refuses, and files a failure every beat.
        Construction: a card folded FIRST (`cutc_card` folds every staged
        row of the campus, so a head ratified before it would seal before
        discovery), then A ratified unfolded, an on-call row; a beat with no
        seam → discovery pins A `waiting_proof` (and `chain` seals A in that
        beat); B ratified, replacing A (A revoked); a probe asking `queued`;
        one beat with the seam.
        Surface: the first beat's organ (`bound` 0, `failures` []: door
        4699's A1); the route read `GET /api/console/cards/{card_id}/
        emergency-handoff`; the staged progress operations; the fake's
        receipts and calls; `spine.pages`; the probe, asserted LAST.
        σ (0127's new binding clause removed; mandatory) → RED only at the
        probe; σ (`_BINDABLE`'s new clause removed) → RED at
        "manual_required/artifact_revoked" (the bind is refused, a failure
        filed, the episode left waiting_proof); both removed → RED at the
        first assertion after the second beat; `_BINDABLE`'s clause written
        without its parentheses → RED at the first beat's `failures` (door
        4699's A1: the organ asks to bind a pending head, the store refuses).
        First RED on 8e9a12da: "artifact_id is A" (it reads B; the organ
        bound 1, claimed 1, accepted 1)."""
        _, card = gh.cutc_card(self)
        a = gh.cutc_ratify(self, fold=False)
        self._oncall()
        path, fake = gh.cutc_fake(self)
        pinned = gh.cutc_beat(self, None, 'fictional-am2-w2')
        episode = gh.cutc_episode(self, card) or {}
        self.assertEqual((episode.get('phase'), episode.get('artifact_id')), ('waiting_proof', a['artifact_id']), pinned)
        self.assertEqual((gh.cutc_organ(pinned).get('bound'), gh.cutc_organ(pinned).get('failures')), (0, []), pinned)
        gh.cutc_ratify(self, contacts=(gh.CUTC_SECOND,))
        probe = self._probe("UPDATE spine.emergency_handoffs SET phase='queued' WHERE tenant_id=%s AND episode_id=%s",
                            (db_util.TENANT, episode['episode_id']))
        out = gh.cutc_beat(self, fake, 'fictional-am2-w2')
        gh.handoff_login(self)
        read = self.client.get('/api/console/cards/' + card + '/emergency-handoff').json()['episode']
        self.assertEqual(read.get('artifact_id'), a['artifact_id'], (gh.cutc_organ(out), out['errors'], read))
        self.assertEqual((read['phase'], read['manual_reason']), ('manual_required', 'artifact_revoked'),
                         gh.cutc_organ(out))
        self.assertEqual(read['attempts'], [])
        self.assertEqual(gh.cutc_store(path, db_util.TENANT), ([], {}))
        self.assertNotIn('authority_bound', gh.cutc_operations(self, card))
        self.assertEqual([p['subject_id'] for p in gh.cutc_pages(self)], [episode['episode_id']])
        self.assertEqual(probe, ('23514', 'eh_episode_transition'))

    def test_AM2_W3_an_episode_pinned_to_a_pending_head_binds_to_that_same_head_once_it_seals(self):
        """AM2-W3 — FM-6, the lawful pinned binding (door 4699's B1; plan v2
        §5.3): Contract 4650:67, "Waiting_proof may become queued once its
        exact retained predecessor successfully seals".

        Failure mode: FM-6 — a pinned episode whose OWN head seals is refused
        its binding, or never nominated, and strands.
        Construction: AM2-W2's first four steps without the on-call row
        (nothing here reads a page): a card folded first, A ratified
        unfolded, a beat with no seam → `waiting_proof` pinned to A, nothing
        bound or filed (door 4699's A1); then one beat with the seam.
        Surface: the staged progress operations; the organ's `bound` and
        `failures`; the route read `GET /api/console/cards/{card_id}/
        emergency-handoff`; the fake's calls.
        GREEN on 8e9a12da BY CONSTRUCTION (0127's binding branch admits an
        episode's own head, and neither new clause refuses it); its σs are
        mandatory, each on one of the amendment's own clauses: σ-S (0127's
        clause without its second conjunct, `OR (OLD.artifact_id IS NOT
        NULL)`) → the store refuses, a failure is filed → RED at "one
        authority_bound"; σ-O (`_BINDABLE`'s clause without its second
        disjunct, `AND (h.artifact_id IS NULL)`) → never nominated, left
        waiting_proof → RED there; `_BINDABLE`'s clause written without its
        parentheses → RED at the first beat's `failures`."""
        _, card = gh.cutc_card(self)
        a = gh.cutc_ratify(self, fold=False)
        path, fake = gh.cutc_fake(self)
        pinned = gh.cutc_beat(self, None, 'fictional-am2-w3')
        episode = gh.cutc_episode(self, card) or {}
        self.assertEqual((episode.get('phase'), episode.get('artifact_id')), ('waiting_proof', a['artifact_id']), pinned)
        self.assertEqual((gh.cutc_organ(pinned).get('bound'), gh.cutc_organ(pinned).get('failures')), (0, []), pinned)
        out = gh.cutc_beat(self, fake, 'fictional-am2-w3')
        organ = gh.cutc_organ(out)
        self.assertEqual(gh.cutc_operations(self, card).count('authority_bound'), 1, (organ, out['errors']))
        self.assertEqual((organ.get('bound'), organ.get('failures')), (1, []), out)
        gh.handoff_login(self)
        read = self.client.get('/api/console/cards/' + card + '/emergency-handoff').json()['episode']
        self.assertEqual((read['artifact_id'], read['phase'], [(x['contact_index'], x['status'], x['outcome'],
                                                                x['outbox_state']) for x in read['attempts']]),
                         (a['artifact_id'], 'awaiting_human', [(0, 'observed', 'accepted', 'observed')]))
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1], {'accepted': 1})


    # ── no transaction on a connection that is not IDLE (door 4678 A3) ──
    def test_E_W7_an_unsent_fence_commit_on_an_open_connection_leaves_by_the_world_path(self):
        """E-W7 — R6, Decision A5's branch.

        Failure mode: the fence's COMMIT fails with no sqlstate while the
        connection stays open and in a transaction; the A5 branch's "new
        top-level transaction" is then a SAVEPOINT inside the uncommitted
        fence — it reads its own uncommitted outcome, concludes the fence
        committed, and the beat carries on inside a transaction that never
        commits. Construction: `CutCUnsentCommit` withholds the COMMIT of
        the transaction that ran `eh_validate_entry` (the fake's accept has
        run). Expected: `OperationalError` out of `beat`, the connection
        closed, no `uncertainty_cause` written (the server rolled the fence
        back; B's claim stands); after the session ends and the lease, one
        beat on the fixture's own connection reconciles by lookup — exactly
        one accept call in all.
        Surface: what left the beat; the connection; the attempt and outbox;
        the fake's instance calls and store.
        Apparatus, not observation: the state `CutCUnsentCommit` constructs
        (a COMMIT never sent, a no-sqlstate error raised in its place, the
        connection open and INTRANS) is the input PR-125's R6 rules for this
        branch, not a state this campaign has observed a real driver produce;
        its reachability with real psycopg 3.3.4 is not established, and door
        4678, by its reading, finds it practically unreachable (its §4, A3).
        σ (R6's `_enter` hunk): drop the IDLE check there → RED at the first
        assertion.
        First RED on 419912b4: "OperationalError left the beat" (it returned)."""
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        counts = gh.cutc_counting(fake)
        conn = self._unsent(lambda seen: any('eh_validate_entry' in s for s in seen))
        left, pid = self._world(conn, fake, 'fictional-cure-w7')
        self.assertIsInstance(left, psycopg.OperationalError, (
            conn.fired, conn.closed, None if conn.closed else conn.info.transaction_status.name,
            gh.cutc_organ(left) if isinstance(left, dict) else left))
        self.assertEqual((conn.fired, conn.closed), (True, True))
        self._session_gone(pid)
        self.assertEqual([(a['status'], a['uncertainty_cause'], a['outbox']['state']) for a in gh.cutc_attempts(self, card)],
                         [('prepared', None, 'claimed')])
        self.assertEqual(dict(counts), {'lookup': 1, 'accept': 1})
        gh.cutc_leases_expired(self)
        again = gh.cutc_beat(self, fake, 'fictional-cure-w7')
        self.assertEqual([(a['status'], a['outcome'], a['result_provenance'], a['outbox']['state'])
                          for a in gh.cutc_attempts(self, card)], [('observed', 'accepted', 'lookup_result', 'observed')], again)
        self.assertEqual((counts['accept'], gh.cutc_store(path, db_util.TENANT)[1]), (1, {'accepted': 1}))

    def test_E_W7b_an_unsent_intent_commit_on_an_open_connection_leaves_by_the_world_path(self):
        """E-W7b — R6, TC U8's branch.

        Failure mode: B's COMMIT fails with no sqlstate while the connection
        stays open and in a transaction; the U8 branch returns and the beat's
        every later "top-level" transaction is a SAVEPOINT inside B's
        uncommitted one. Construction: `CutCUnsentCommit` withholds the
        COMMIT of the transaction that inserted the permit. Expected:
        `OperationalError` out of `beat`, the connection closed, no call and
        no committed attempt (the server rolled B back); after the session
        ends, one beat on the fixture's own connection prepares and enters
        once — exactly one accept call in all.
        Surface: what left the beat; the connection; the attempts; the
        fake's instance calls and store.
        Apparatus, not observation: the state `CutCUnsentCommit` constructs
        (a COMMIT never sent, a no-sqlstate error raised in its place, the
        connection open and INTRANS) is the input PR-125's R6 rules for this
        branch, not a state this campaign has observed a real driver produce;
        its reachability with real psycopg 3.3.4 is not established, and door
        4678, by its reading, finds it practically unreachable (its §4, A3).
        σ (R6's `_intent` hunk): drop the IDLE check there → RED at the first
        assertion.
        First RED on 419912b4: "OperationalError left the beat" (it returned)."""
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        counts = gh.cutc_counting(fake)
        conn = self._unsent(lambda seen: any(_CUTC_INTENT.search(s) for s in seen))
        left, pid = self._world(conn, fake, 'fictional-cure-w7b')
        self.assertIsInstance(left, psycopg.OperationalError, (
            conn.fired, conn.closed, None if conn.closed else conn.info.transaction_status.name,
            gh.cutc_organ(left) if isinstance(left, dict) else left))
        self.assertEqual((conn.fired, conn.closed), (True, True))
        self._session_gone(pid)
        self.assertEqual((gh.cutc_attempts(self, card), dict(counts)), ([], {'lookup': 0, 'accept': 0}))
        again = gh.cutc_beat(self, fake, 'fictional-cure-w7b')
        self.assertEqual([(a['status'], a['outcome']) for a in gh.cutc_attempts(self, card)],
                         [('observed', 'accepted')], again)
        self.assertEqual((counts['accept'], gh.cutc_store(path, db_util.TENANT)[1]), (1, {'accepted': 1}))

    # ── residual E-27: each guard reads its clock after the waits it meets ──
    # PR-156 (maker 4717, 2026-09-30); investigator 4703's plan v2, door 4699
    # SAFE. Every holder raises if it is not released within 30 s; a holder
    # is released only once its waiter is observed waiting on its lock; every
    # "the race was not run" outcome is a FAIL.
    _row = gh.CutBHelpers._row
    _prepare = gh.CutBHelpers._prepare
    _claim = gh.CutBHelpers._claim
    _permit = gh.CutBHelpers._permit
    _app = gh.CutBHelpers._app
    _discover = gh.CutBHelpers._discover
    _distinct_owner_artifact = gh.CutBHelpers._distinct_owner_artifact
    _E27_CLAIM_WRITE = 'UPDATE spine.emergency_handoffs SET owner_operator_id='
    _E27_HEADS = 'SELECT 1 FROM spine.emergency_handoff_heads WHERE tenant_id=%s FOR UPDATE'

    @staticmethod
    def _at(text):
        from datetime import datetime
        return datetime.fromisoformat(str(text).replace('Z', '+00:00'))

    @staticmethod
    def _refusal(exc):
        """(sqlstate, constraint, type, first line) of an error; None for none."""
        return None if exc is None else (getattr(exc, 'sqlstate', None),
                                         getattr(getattr(exc, 'diag', None), 'constraint_name', None),
                                         type(exc).__name__, (str(exc).splitlines() or [''])[0][:160])

    @staticmethod
    def _permit_on(conn, attempt):
        """The fixture permit INSERT, as spine_app, on `conn` (no lock_timeout)."""
        with conn.transaction():
            conn.execute('SET LOCAL ROLE spine_app')
            conn.execute('INSERT INTO spine.emergency_handoff_permits(tenant_id,attempt_id) VALUES(%s,%s)',
                         (db_util.TENANT, attempt))

    def _watching(self, **hooks):
        conn = cutc_watch(db_util.DSN, db_util.TENANT, **hooks)
        self.addCleanup(conn.close)
        return conn

    def _thread(self, fn):
        """`fn` on its own thread; its value or its error is kept for the witness."""
        res = {}

        def run():
            try:
                res['value'] = fn()
            except BaseException as exc:  # asserted by the witness, never swallowed
                res['error'] = exc
        t = threading.Thread(target=run)
        t.start()
        return t, res

    def _observed(self, watch, pid, blocker, alive, bound=60):
        """Poll until `pid` waits on a Lock that `blocker` holds; False if the
        waiter ends first or the bound is reached."""
        deadline = time.monotonic() + bound
        while time.monotonic() < deadline:
            row = watch.execute('SELECT wait_event_type,pg_blocking_pids(pid) FROM pg_stat_activity WHERE pid=%s',
                                (pid,)).fetchone()
            if row and row[0] == 'Lock' and blocker in row[1]:
                return True
            if not alive():
                return False
        return False

    def _claimant(self):
        from packages.spine.api.session import WitnessedOperator
        r = self.conn.execute("SELECT o.operator_id,o.handle,o.display_name,t.display_name FROM spine.operators o "
                              'JOIN spine.tenants t ON t.tenant_id=o.tenant_id WHERE o.tenant_id=%s '
                              "AND o.handle='dean-rivera' AND o.active", (db_util.TENANT,)).fetchone()
        return WitnessedOperator(operator_id=str(r[0]), handle=r[1], display_name=r[2],
                                 tenant_id=db_util.TENANT, campus=r[3])

    def _paused_claim(self, episode):
        """A named human's `claim_handoff`, paused by this test's hook before
        its one write — after its card and episode FOR UPDATE."""
        from packages.spine.triage import handoff as H
        gate = {'paused': threading.Event(), 'go': threading.Event(), 'abort': []}

        def before(text):
            if text.startswith(self._E27_CLAIM_WRITE):
                gate['paused'].set()
                if not gate['go'].wait(120) or gate['abort']:
                    raise RuntimeError('the claim was not released on an observation')
        B = self._watching(before_statement=before)
        op = self._claimant()
        t, res = self._thread(lambda: H.claim_handoff(B, tenant_id=db_util.TENANT, operator=op, episode_id=episode,
                              body={'request_id': str(uuid4()), 'reason': 'Fictional duty officer takes the task.'}))
        self.assertTrue(gate['paused'].wait(120), 'the race was not run: the claim never reached its write')
        return B, t, res, gate

    def _rows_holder(self, episode, *, then=None):
        """Another transaction under PRE(t) and ROWS(ep) — the organ's own
        helpers — held open until released; `then(cur)` runs just before its
        COMMIT. (E27-W3's; its waiter has no lock_timeout, so a late release
        decides nothing there.)"""
        from packages.spine.triage import handoff as H
        gate = {'held': threading.Event(), 'go': threading.Event()}
        L = self._watching()

        def run():
            with L.transaction(), L.cursor() as cur:
                H._pre(cur, db_util.TENANT)
                H._rows(cur, db_util.TENANT, episode)
                gate['held'].set()
                if not gate['go'].wait(120):
                    raise RuntimeError('the locker was not released on an observation')
                if then:
                    then(cur)
        t, res = self._thread(run)
        self.assertTrue(gate['held'].wait(120), 'the race was not run: the locker never held its rows')
        return L, t, res, gate

    def _key_share_holder(self):
        """An ordinary campus write held open: a card inserted, whose foreign
        key holds FOR KEY SHARE on the campus's tenant row; its clock is read
        just before its COMMIT."""
        gate = {'held': threading.Event(), 'go': threading.Event()}
        L, stamp = self._watching(), {}

        def hold():
            with L.transaction():
                L.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s)', (db_util.TENANT,))
                gate['held'].set()
                if not gate['go'].wait(120):
                    raise RuntimeError('the holder was not released on an observation')
                stamp['pre_commit'] = L.execute('SELECT clock_timestamp()').fetchone()[0]
        t, res = self._thread(hold)
        self.assertTrue(gate['held'].wait(120), 'the race was not run: the holder never inserted')
        return L, t, res, gate, stamp

    def _claim_race(self, waiter, *, cancel_only=False):
        """E27-W1/W2's schedule: a distinct owner's artifact; one card, B's
        typed discovery, its attempt prepared (and, unless `cancel_only`,
        claimed and permitted) as spine_app; the owner disabled; the named
        human's claim paused before its write; `waiter(conn, attempt)` on its
        own connection; the claim released once the waiter is observed
        waiting on it (aborted, so it raises, if never observed)."""
        owner, _, _ = self._distinct_owner_artifact()
        _, card = gh.cutc_card(self)
        episode = self._discover(card)
        with self.conn.transaction():
            self._app()
            attempt = self._prepare(episode)
            if not cancel_only:
                self._claim(attempt)
                self._permit(attempt)
        self.assertEqual(self.conn.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s',
                                           (db_util.TENANT, owner)).rowcount, 1)
        start = len(gh.cutc_facts(self, card))
        B, tb, claim, gate = self._paused_claim(episode)
        A, watch = self._watching(), self._watching()
        ta, res = self._thread(lambda: waiter(A, attempt))
        seen = self._observed(watch, A.info.backend_pid, B.info.backend_pid, ta.is_alive)
        if not seen:
            gate['abort'].append(1)
        gate['go'].set()
        tb.join(120)
        ta.join(120)
        return seen, claim, res, card, attempt, gh.cutc_facts(self, card)[start:]

    def _stamp_race(self, waiter, locker_episode):
        """E27-W3/W4's schedule: another transaction holds PRE(t) and
        ROWS(`locker_episode`); `waiter(conn)` runs on its own connection;
        once it is observed waiting on the locker, the locker prepares an
        attempt on its own episode (its stamp) and commits."""
        def then(cur):
            cur.execute('INSERT INTO spine.emergency_handoff_attempts(tenant_id,episode_id,contact_index,'
                        'expected_store_uuid) VALUES(%s,%s,0,%s)', (db_util.TENANT, locker_episode, str(uuid4())))
        L, tl, locker, gate = self._rows_holder(locker_episode, then=then)
        W, watch = self._watching(), self._watching()
        tw, res = self._thread(lambda: waiter(W))
        seen = self._observed(watch, W.info.backend_pid, L.info.backend_pid, tw.is_alive)
        gate['go'].set()
        tl.join(120)
        tw.join(120)
        return seen, locker, res

    def test_E27_W1_an_uncertain_write_that_waited_behind_a_named_humans_claim_writes_no_false_clock_uncertain(self):
        """E27-W1 — hunk (a): `spine.eh_attempt_guard()` reads its clock again
        under the card and episode locks.

        Failure mode: a named human's claim commits while an attempt's
        uncertainty write waits on the episode's card; the attempt guard's
        clock, read before that wait, is older than the claim's stamp, so
        the store writes a false, absorbing manual_required/clock_uncertain.
        Construction: `_claim_race` — the claim paused before its write
        (holding the card and the episode), the waiter observed waiting on
        it, then the claim released.
        Its waiter is the suite's fixture statement (the one `_execution_uncertain` runs), standing for any attempt writer that reaches this guard's clock before the card lock. The organ's own `_uncertain` did reach it — residual E-27, measured 40 of 40 by investigator 4703 and 1 of 1 by door 4699 — and, after this unit's hunk (b), it takes ROWS first, so its trigger reads the clock only after the card; the fixture statement keeps this witness on hunk (a) alone.
        Surface: the episode's phase, reason and recovery_pending; the
        staged progress operations and their stamps.
        σ: delete hunk (a)'s re-read → RED at the phase assertion.
        First RED on ca85a7df: the phase assertion (manual_required/clock_uncertain)."""
        def write(conn, attempt):
            with conn.transaction():
                conn.execute('SET LOCAL ROLE spine_app')
                conn.execute("UPDATE spine.emergency_handoff_attempts SET uncertainty_cause='callback_error' "
                             'WHERE tenant_id=%s AND attempt_id=%s', (db_util.TENANT, attempt))
        seen, claim, res, card, _, facts = self._claim_race(write)
        episode = gh.cutc_episode(self, card)
        stamps = [(f['operation'], f['reason_code'], f['observed_at']) for f in facts]
        self.assertTrue(seen, "the race was not run: the uncertain write was never observed waiting on the claim's lock")
        self.assertNotIn('error', claim, 'the race was not run: the claim did not commit')
        self.assertIsNone(self._refusal(res.get('error')), 'the uncertain write was refused')
        self.assertEqual((episode['phase'], episode['manual_reason'], episode['recovery_pending']), ('queued', None, True),
                         'a claim committed while the uncertain write waited made the store write '
                         f"{episode['phase']}/{episode['manual_reason']}; facts {stamps}")
        self.assertEqual([f['operation'] for f in facts], ['owner_claimed', 'outcome_observed'], stamps)
        self.assertGreaterEqual(self._at(facts[1]['observed_at']), self._at(facts[0]['observed_at']),
                                'the uncertain write is stamped before the claim it waited behind')

    def test_E27_W2_a_lawful_cancellation_that_waited_behind_a_claim_is_not_refused_as_a_clock_regression(self):
        """E27-W2 — hunk (a+): `spine.eh_outbox_guard()` reads its clock again
        under the card and episode locks.

        Failure mode: a lawful outbox move that waited on the card behind a
        named human's claim is refused `eh_clock_uncertain`: the guard's
        clock, read before the wait, is older than the claim's stamp.
        Construction: `_claim_race` with the attempt only prepared; the
        waiter is the fixture statement `UPDATE spine.emergency_handoff_outbox
        SET state='cancelled' …` as spine_app, lawful because the disabled
        owner gives `owner_unavailable`.
        Its state is constructed by the apparatus; no product path was observed to reach it: every product writer of an outbox row holds the episode's card first.
        Surface: the waiter's refusal; the outbox state; the episode's phase
        and reason; the staged operations.
        σ: delete hunk (a+)'s re-read → RED at "refused"; E27-W6 stays green.
        First RED on ca85a7df: the refusal assertion (23514, eh_clock_uncertain)."""
        def cancel(conn, attempt):
            with conn.transaction():
                conn.execute('SET LOCAL ROLE spine_app')
                conn.execute("UPDATE spine.emergency_handoff_outbox SET state='cancelled' WHERE tenant_id=%s AND attempt_id=%s",
                             (db_util.TENANT, attempt))
        seen, claim, res, card, attempt, facts = self._claim_race(cancel, cancel_only=True)
        episode, box = gh.cutc_episode(self, card), self._row('emergency_handoff_outbox', 'attempt_id', attempt)
        self.assertTrue(seen, "the race was not run: the cancellation was never observed waiting on the claim's lock")
        self.assertNotIn('error', claim, 'the race was not run: the claim did not commit')
        self.assertIsNone(self._refusal(res.get('error')),
                          'a lawful cancellation that waited behind a committed claim was refused')
        self.assertEqual((box['state'], episode['phase'], episode['manual_reason']),
                         ('cancelled', 'manual_required', 'owner_unavailable'))
        self.assertEqual([f['operation'] for f in facts], ['owner_claimed', 'manual_required'])

    def test_E27_W3_a_permit_that_waited_behind_another_episodes_rows_is_stamped_after_their_stamp(self):
        """E27-W3 — hunk (c): `spine.eh_permit_guard()` reads its clock again
        after the epoch's card, head and episode locks and the outbox lock.

        Failure mode: a permit that waited on the campus's head row behind
        another episode's transaction is stamped `reserved_at` before a stamp
        that transaction wrote meanwhile.
        Construction: a ratified head; two cards, B's typed discovery of
        each; episode 1's attempt prepared and claimed as spine_app;
        `_stamp_race` — the locker holds PRE and ROWS(episode 2), the waiter
        is the fixture permit INSERT for episode 1; on the observation the
        locker prepares episode 2's attempt and commits.
        Its state is constructed by the apparatus; no product path was observed to reach it: the organ's permit INSERT follows ROWS and its own claim's budget lock in the same transaction.
        Surface: the permit's `reserved_at`; the locker's `attempt_prepared`
        stamp.
        σ: hunk (c) placed before `eh_current_epoch` → RED; E27-W3b green.
        Where that red lands (door 4719 A1, 2026-09-30): at the locker
        assertion, not the stamp. The σ inverts the lock order — the
        waiter's permit guard holds the tenant row while it waits for the
        head row the locker holds in ROWS; the locker's attempt INSERT then
        needs KEY SHARE on that tenant row; the locker's 250 ms lock_timeout
        fires first (55P03). The stamp assertion is reddened only together
        with E27-W3b, by (c)'s re-read alone moved before `eh_current_epoch`
        (maker 4717's σ_W3r).
        First RED on ca85a7df: the stamp assertion (reserved_at before the locker's stamp)."""
        gh.cutc_ratify(self)
        _, card1 = gh.cutc_card(self)
        ep1 = self._discover(card1)
        _, card2 = gh.cutc_card(self)
        ep2 = self._discover(card2)
        with self.conn.transaction():
            self._app()
            attempt = self._prepare(ep1)
            self._claim(attempt)
        seen, locker, res = self._stamp_race(lambda conn: self._permit_on(conn, attempt), ep2)
        self.assertTrue(seen, 'the race was not run: the permit was never observed waiting on the locker')
        self.assertIsNone(self._refusal(locker.get('error')), 'the locker did not commit after the waiter was observed')
        self.assertIsNone(self._refusal(res.get('error')), 'the permit was refused')
        reserved = self._row('emergency_handoff_permits', 'attempt_id', attempt)['reserved_at']
        theirs = [f['observed_at'] for f in gh.cutc_facts(self, card2) if f['operation'] == 'attempt_prepared']
        self.assertGreaterEqual(self._at(reserved), self._at(theirs[-1]),
                                'the permit is stamped reserved_at before the stamp of the transaction it waited behind')

    def test_E27_W3b_a_permit_that_waited_behind_a_campus_write_is_stamped_after_its_commit(self):
        """E27-W3b — hunk (c): `spine.eh_permit_guard()` locks the tenant row
        the budget locks before it reads its clock again (door 4699's B1c).

        Failure mode: a permit that waited on the campus's tenant row behind
        an ordinary campus write is stamped `reserved_at` before that write's
        commit.
        Construction: a ratified head; one card, B's typed discovery, its
        attempt prepared and claimed as spine_app; `_key_share_holder` — a
        card INSERT held open (FOR KEY SHARE on the tenant row); the waiter is
        the fixture permit INSERT, released on the observation.
        Its state is constructed by the apparatus; no product path was observed to reach it: the organ's permit INSERT follows ROWS and its own claim's budget lock in the same transaction.
        Surface: the permit's `reserved_at`; the holder's clock read just
        before its COMMIT.
        σ: delete hunk (c)'s tenant-row lock → RED; E27-W3 green.
        First RED on ca85a7df: the stamp assertion (reserved_at before the holder's commit)."""
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        episode = self._discover(card)
        with self.conn.transaction():
            self._app()
            attempt = self._prepare(episode)
            self._claim(attempt)
        L, tl, holder, gate, stamp = self._key_share_holder()
        W, watch = self._watching(), self._watching()
        tw, res = self._thread(lambda: self._permit_on(W, attempt))
        seen = self._observed(watch, W.info.backend_pid, L.info.backend_pid, tw.is_alive)
        gate['go'].set()
        tl.join(120)
        tw.join(120)
        self.assertTrue(seen, 'the race was not run: the permit was never observed waiting on the holder')
        self.assertIsNone(self._refusal(holder.get('error')), 'the race was not run: the holder did not commit')
        self.assertIsNone(self._refusal(res.get('error')), 'the permit was refused')
        reserved = self._row('emergency_handoff_permits', 'attempt_id', attempt)['reserved_at']
        self.assertGreaterEqual(self._at(reserved), stamp['pre_commit'],
                                'the permit is stamped reserved_at before the commit it waited behind in eh_budget')

    # ── #912: the 250 ms races, released by the server alone ──
    # E27-W4, W5 and W6 put an organ waiter behind a locker. The organ asks
    # for a 250 ms lock_timeout and a 2 s statement_timeout, which each test
    # asserts from the statements its connection sent; on that connection
    # alone they go to the server as 60 s (`gh.cutc_patient`), so no stall of
    # the machine ends the wait before the locker lets go. W4 and
    # W6's lockers do their product work BEFORE the waiter starts (W4 its
    # attempt INSERT, W6 its card INSERT, each followed by SET CONSTRAINTS
    # ALL IMMEDIATE, so their deferred checks, reads only, run then and not
    # at the COMMIT). W5's locker takes PRE and ROWS' card before the waiter
    # starts and keeps ROWS from its head statement on (the head, the
    # episode, the outbox and attempt rows) for the window. An uncertain
    # write that locks one of those rows before it asks for the card meets a
    # sibling inside ROWS in a cycle; the test sees that only if its locker
    # asks for the row after the write holds it (#919 round two). Each
    # locker then arms ONE simple-query batch that the server runs alone:
    # wait (bounded) until the waiter is blocked by it; read the waiter's
    # waitstart; do what is left (W5: ROWS from its head statement on; W4
    # and W6: nothing) under a 1 ms lock_timeout, so it never waits on
    # anyone, the waiter included; read the clock; COMMIT without a
    # synchronous flush; read the clock again. The server-side wait is a
    # bounded wait for a state to become true: once the waiter waits it stays
    # waiting until the locker acts. The bounds only end a hang.
    _E27_WAIT = ("DO $e27$ DECLARE deadline timestamptz := clock_timestamp() + interval '60 seconds'; BEGIN "
                 'WHILE NOT (pg_backend_pid() = ANY(pg_blocking_pids({pid})) AND EXISTS(SELECT 1 FROM pg_locks '
                 'WHERE pid = {pid} AND NOT granted AND waitstart IS NOT NULL)) LOOP '
                 "IF clock_timestamp() > deadline THEN RAISE EXCEPTION 'e27: the waiter never waited on the locker'; "
                 'END IF; PERFORM pg_sleep(0.001); END LOOP; END $e27$;')

    def _e27_locker(self):
        """The locker's connection: autocommit, its cursors bind client-side
        (so the release goes as one simple query) and can defer statements."""
        conn = E27Locker.connect(db_util.DSN, autocommit=True, cursor_factory=E27Deferring)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
        return conn

    def _e27_release(self, L, waiter_pid, work=()):
        """Send, on L's open transaction, the one batch described above, on a
        thread of its own. Returns (thread, record): the record carries the
        database's readings, or the locker's error."""
        pid = int(waiter_pid)
        batch = ("SET LOCAL statement_timeout = '90s'; SET LOCAL synchronous_commit = off; "
                 + self._E27_WAIT.format(pid=pid)
                 + f' SELECT clock_timestamp(), (SELECT max(waitstart) FROM pg_locks WHERE pid = {pid} AND NOT granted),'
                 f' (SELECT query FROM pg_stat_activity WHERE pid = {pid});'
                 + ' SET LOCAL lock_timeout = ' + "'1ms'" + ';'
                 + ''.join(' ' + statement + ';' for statement in work)
                 + ' SELECT clock_timestamp(); COMMIT; SELECT clock_timestamp();')
        record = {'locker_pid': L.info.backend_pid}

        def run():
            try:
                with L.cursor() as cur:
                    cur.execute(batch)
                    rows = []
                    while True:
                        if cur.pgresult is not None and cur.pgresult.status == psycopg.pq.ExecStatus.TUPLES_OK:
                            rows.append(cur.fetchone())
                        if not cur.nextset():
                            break
                # the first reading, then the rest of ROWS' own rows (W5), then the two clocks
                (seen, waitstart, query), (pre,), (post,) = rows[0], rows[-2], rows[-1]
                record.update(seen=seen, waitstart=waitstart, waiter_query=query, pre_commit=pre, post_commit=post)
            except BaseException as exc:  # judged by `_e27_judge`, never swallowed
                record['error'] = exc
                if not L.closed and L.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:
                    L.execute('ROLLBACK')
        t = threading.Thread(target=run)
        t.start()
        return t, record

    def _e27_armed(self, locker_pid, bound=60):
        """Wait, bounded, until pg_stat_activity shows the locker's release
        running in the server: only then may the waiter start."""
        deadline = time.monotonic() + bound
        while not self.conn.execute("SELECT EXISTS(SELECT 1 FROM pg_stat_activity WHERE pid=%s AND state='active' "
                                    'AND query LIKE %s)', (locker_pid, '%$e27$%')).fetchone()[0]:
            if time.monotonic() > deadline:
                self.fail(f"bound reached: the locker's release did not run in the server within {bound} s")
            time.sleep(0.01)
        # armed: the waiter may start

    def _e27_judge(self, what, record, exc, inside):
        """The outcomes the database can show (#912, #919). Every one that is
        not the race run as built is a FAIL: a waiter never seen waiting, a
        locker that had to wait (a lock cycle), no readings, and any 55P03 of
        the waiter. A 55P03 prints the database's split of the window:
        `inside` names the product's part of it, so a reader can tell a slow
        runner from a slow product; the test does not, and cannot (a stalled
        server and a slow product read the same)."""
        error = record.get('error')
        if error is None and 'post_commit' not in record:
            self.fail(f"the locker's release left no readings: {record}")
        if error is not None:
            if getattr(error, 'sqlstate', None) == '55P03':
                self.fail(f'a lock cycle: once {what} waited on the locker, the locker itself had to wait on a lock '
                          f'(55P03 under its 1 ms lock_timeout): {self._refusal(error)}')
            self.fail(f"the race was not run: {what} was never seen waiting on the locker, or the locker's release "
                      f'failed: {self._refusal(error)}')
        if getattr(exc, 'sqlstate', None) != '55P03':
            return
        limit = 60_000  # `gh.cutc_patient`'s, on the waiter's connection
        ms = lambda a, b: round((b - a).total_seconds() * 1000, 1)
        released = ms(record['waitstart'], record['post_commit'])
        context = (getattr(getattr(exc, 'diag', None), 'context', None) or '').replace('\n', ' | ')[:300]
        self.fail(f"{what} got 55P03 under a lock_timeout of {limit} ms: the locker released "
                  f"{released} ms after the wait began ({'after' if released >= limit else 'before'} the limit). "
                  f"The window: seen {ms(record['waitstart'], record['seen'])} ms after the wait began; then "
                  f"{ms(record['seen'], record['pre_commit'])} ms of the locker's work inside it ({inside}); then its "
                  f"COMMIT, {ms(record['pre_commit'], record['post_commit'])} ms. This FAIL does not say which: a "
                  f'product that keeps the lock past the limit and a runner too slow for this race both end here, '
                  f'and the split above says where the time went. Context: {context}')

    def test_E27_W4_a_discovery_that_waited_behind_another_episodes_rows_is_stamped_after_their_stamp(self):
        """E27-W4 — hunk (d): `spine.eh_episode_guard()`'s INSERT branch reads
        its clock again after the card and head locks.

        Failure mode: a discovery that waited on the campus's head row behind
        another episode's transaction is stamped `discovered` before a stamp
        that transaction wrote meanwhile.
        Construction: a ratified head; card 2 carded and discovered, card 3
        carded; the locker holds PRE and ROWS(episode 2), prepares episode 2's
        attempt (its stamp) and runs its deferred checks, all before the
        waiter starts (#912), then arms the server's release; the waiter is
        the organ's `_discover` on card 3 (its 250 ms lock_timeout sent as 60 s); once the
        server shows it waiting on the locker's head row, the server reads
        the locker's clock and commits.
        The pause is the apparatus's. One worker reaches the card-lock variant behind a named human's confirmation (door 4699 A7); two workers on one campus reach this head-row variant; no run has observed either in the product.
        Surface: `discovered` in the organ's count; the `discovered` fact's
        stamp; the locker's `attempt_prepared` stamp, and its clock read just
        before its COMMIT while the discovery waited (the later bound).
        σ: delete hunk (d)'s re-read → RED at the stamp assertion.
        First RED on ca85a7df: the stamp assertion (discovered before the locker's stamp)."""
        from packages.spine.triage import handoff as H
        gh.cutc_ratify(self)
        _, card2 = gh.cutc_card(self)
        ep2 = self._discover(card2)
        _, card3 = gh.cutc_card(self)
        out = {'discovered': 0}
        L, W = self._e27_locker(), self._watching()
        asked = gh.cutc_patient(W)
        L.execute('BEGIN')
        with L.cursor() as cur:
            H._pre(cur, db_util.TENANT)
            H._rows(cur, db_util.TENANT, ep2)
            cur.execute('INSERT INTO spine.emergency_handoff_attempts(tenant_id,episode_id,contact_index,'
                        'expected_store_uuid) VALUES(%s,%s,0,%s)', (db_util.TENANT, ep2, str(uuid4())))
            cur.execute('SET CONSTRAINTS ALL IMMEDIATE')  # the deferred checks run now, not inside the window
        tl, record = self._e27_release(L, W.info.backend_pid)
        self._e27_armed(record['locker_pid'])
        tw, res = self._thread(lambda: H._discover(W, db_util.TENANT, card3, out))
        tl.join(120)
        tw.join(120)
        self.assertFalse(tl.is_alive() or tw.is_alive(), 'bound reached: the locker or the discovery did not finish')
        self.assertEqual(set(asked), gh.CUTC_ORGAN_LIMITS, "the organ's own limits")
        self._e27_judge('the discovery', record, res.get('error'),
                        "none: its attempt INSERT and deferred checks ran before the discovery started")
        self.assertTrue(str(record['waiter_query']).startswith('INSERT INTO spine.emergency_handoffs('),
                        ('the race was not run: discovery waited on the locker elsewhere than its INSERT', record))
        self.assertIsNone(self._refusal(res.get('error')), ('discovery was refused', record))
        self.assertEqual(out['discovered'], 1, record)
        mine = [f['observed_at'] for f in gh.cutc_facts(self, card3) if f['operation'] == 'discovered']
        theirs = [f['observed_at'] for f in gh.cutc_facts(self, card2) if f['operation'] == 'attempt_prepared']
        self.assertGreaterEqual(self._at(mine[0]), self._at(theirs[-1]),
                                'discovery is stamped before the stamp of the transaction it waited behind')
        self.assertGreaterEqual(self._at(mine[0]), record['pre_commit'],
                                'discovery is stamped before the commit of the transaction it waited behind')

    def test_E27_W5_an_uncertain_write_and_a_sibling_holding_rows_never_meet_in_a_lock_cycle(self):
        """E27-W5 — hunk (b): the organ's `_uncertain` takes ROWS(ep) before
        its write, the siblings' order.

        Failure mode: `_uncertain` holds a row that ROWS takes after the
        card (the campus's head, the episode, its outbox or its attempt row)
        while it waits for the card; a sibling holding the card under ROWS
        then waits on that row; the cycle ends in a 55P03 and the
        `callback_error` mark is lost.
        Construction: a ratified head; one card, B's typed discovery, its
        attempt prepared, claimed and permitted as spine_app; the locker runs
        PRE and the organ's own `H._rows(ep)` up to the card before the
        waiter starts; ROWS from its head statement on (the head, the
        episode, the outbox and attempt rows, and whatever ROWS sends after
        them), bound by `_rows` itself and not sent, is deferred into the
        server's release (#912). Each of those rows is one the uncertain
        write may have locked before the card, so the locker asks for each
        only after the write is waiting on the card (#919 round two: a
        locker already holding the head and the episode did not see a write
        that locks either first). The waiter is the organ's `_uncertain`
        (its 250 ms lock_timeout sent as 60 s); once the server shows it waiting on the
        locker, the server runs those statements under a 1 ms lock_timeout
        and commits. The cycle is the locker then having to wait on the
        waiter.
        The pause is the apparatus's; a second worker's move on the same episode reaches this schedule by reading; no run has observed it.
        Surface: the locker's error; the waiter's error; the outbox state,
        the attempt's cause, the episode's recovery_pending.
        σ: delete hunk (b)'s `_rows` → RED at the cycle; so is any of the
        head, the episode, the outbox or the attempt row locked before
        ROWS.
        First RED on ca85a7df: the cycle (the write's 55P03)."""
        from packages.spine.triage import handoff as H
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        episode = self._discover(card)
        with self.conn.transaction():
            self._app()
            attempt = self._prepare(episode)
            self._claim(attempt)
            self._permit(attempt)
        L, A = self._e27_locker(), self._watching()
        asked = gh.cutc_patient(A)
        # the locker's 1 ms finds a cycle; the database's own check must not take the waiter first
        A.execute("SET deadlock_timeout = '60s'")
        L.e27_defer_from = self._E27_HEADS
        L.execute('BEGIN')
        with L.cursor() as cur:
            H._pre(cur, db_util.TENANT)
            H._rows(cur, db_util.TENANT, episode)  # the card is held; the head onward is deferred
        rest, L.e27_defer_from = list(L.e27_deferred), None
        self.assertTrue(rest and rest[0].startswith('SELECT 1 FROM spine.emergency_handoff_heads'),
                        ('the locker did not stop at the head statement of ROWS', rest))
        tl, record = self._e27_release(L, A.info.backend_pid, rest)
        self._e27_armed(record['locker_pid'])
        ta, res = self._thread(lambda: H._uncertain(A, db_util.TENANT, attempt, 'callback_error'))
        tl.join(120)
        ta.join(120)
        self.assertFalse(tl.is_alive() or ta.is_alive(), 'bound reached: the sibling or the uncertain write did not finish')
        self.assertEqual(set(asked), gh.CUTC_ORGAN_LIMITS, "the organ's own limits")
        self._e27_judge('the uncertain write', record, res.get('error'),
                        "the product's own ROWS from its head statement on: the head, the episode, the outbox and "
                        'attempt rows, and anything ROWS sends after them')
        self.assertIsNone(self._refusal(res.get('error')), 'the uncertain write was refused')
        box = self._row('emergency_handoff_outbox', 'attempt_id', attempt)
        cause = self._row('emergency_handoff_attempts', 'attempt_id', attempt)['uncertainty_cause']
        self.assertEqual((box['state'], cause, gh.cutc_episode(self, card)['recovery_pending']),
                         ('reconcile', 'callback_error', True))

    def test_E27_W6_the_organs_claim_that_waited_behind_a_campus_write_is_stamped_after_its_commit(self):
        """E27-W6 — hunk (a++): in `spine.eh_outbox_guard()`'s claimed branch
        the tenant row is locked and the clock read again before the budget
        is asked (door 4699's B1).

        Failure mode: the organ's claim waits in the budget's tenant-row lock
        behind an ordinary campus write; its lease and `lease_claimed` fact
        are stamped, and its budget window counted, from a clock read before
        that wait.
        Construction: a ratified head; one card, B's typed discovery; the
        real fake; the locker holds a card INSERT open, its deferred checks
        run before the waiter starts, and arms the server's release (#912);
        the waiter is the organ's `_dispatch` (its 250 ms lock_timeout sent as 60 s); once
        the server shows it waiting on the locker's tenant row, the server
        reads the locker's clock and commits.
        A product path with one worker: the holder is an ordinary campus write (a card inserted, whose foreign key holds FOR KEY SHARE on the campus's tenant row); the organ's own claim waits behind it in the budget's lock — measured by door 4699 and by investigator 4703.
        Surface: the organ's error; the staged `lease_claimed` fact's stamp;
        the holder's clock read just before its COMMIT.
        σ: delete hunk (a++)'s tenant-row lock and re-read → RED at the stamp
        assertion; E27-W2 stays green.
        First RED on ca85a7df: the stamp assertion (lease_claimed before the holder's commit)."""
        from packages.spine.triage import handoff as H
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        episode = self._discover(card)
        _, fake = gh.cutc_fake(self)
        start = len(gh.cutc_facts(self, card))
        L, W = self._e27_locker(), self._watching()
        asked = gh.cutc_patient(W)
        L.execute('BEGIN')
        L.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s)', (db_util.TENANT,))  # FOR KEY SHARE on the tenant row
        L.execute('SET CONSTRAINTS ALL IMMEDIATE')  # the deferred checks run now, not inside the window
        out = {'discovered': 0, 'bound': 0, 'claimed': 0, 'entered': 0, 'accepted': 0, 'refused': 0,
               'unknown': 0, 'recovered': 0, 'restored': 0, 'advanced': 0, 'deadline_missed': 0,
               'origin_corrected': 0, 'manual': {}, 'held': {'drift': 0, 'cap': 0}, 'contention': 0,
               'over_budget': 0, 'failures': []}
        tl, record = self._e27_release(L, W.info.backend_pid)
        self._e27_armed(record['locker_pid'])
        tw, res = self._thread(lambda: H._dispatch(W, db_util.TENANT, episode, fake, 'fictional-cure-e27-w6', out))
        tl.join(120)
        tw.join(120)
        self.assertFalse(tl.is_alive() or tw.is_alive(), 'bound reached: the holder or the dispatch did not finish')
        self.assertEqual(set(asked), gh.CUTC_ORGAN_LIMITS, "the organ's own limits")
        self._e27_judge("the organ's claim", record, res.get('error'),
                        'none: its card INSERT and deferred checks ran before the claim started')
        self.assertIsNone(self._refusal(res.get('error')), 'the dispatch was refused')
        facts = gh.cutc_facts(self, card)[start:]
        lease = [f['observed_at'] for f in facts if f['operation'] == 'lease_claimed']
        self.assertEqual(len(lease), 1, [f['operation'] for f in facts])
        self.assertGreaterEqual(self._at(lease[0]), record['pre_commit'],
                                "the organ's claim is stamped before the commit it waited behind in eh_budget")


class CutCSessionTrackingUnitTest(unittest.TestCase):
    """No-DB unit witnesses for #1190 (`cutc_record_sessions` / `cutc_child_sessions`)
    and #1191 (`cutc_fence_sessions`)."""

    @staticmethod
    def _stub_pgconn(pid, started, *, status=psycopg.pq.ExecStatus.TUPLES_OK, ntuples=1):
        result = SimpleNamespace(
            status=status,
            ntuples=ntuples,
            error_message=b'fictional query error',
            get_value=lambda r, c: (str(pid).encode(), started.encode())[c],
        )
        return SimpleNamespace(
            exec_=lambda sql: result,
            notice_handler=None,
            notify_handler=None,
            status=psycopg.pq.ConnStatus.BAD,
        )

    def test_cutc_record_sessions_records_sync_async_and_subclass_without_stacking(self):
        orig = psycopg.BaseConnection.__init__
        self.addCleanup(setattr, psycopg.BaseConnection, '__init__', orig)
        folder = fresh_folder(self, 'fictional-cutc-unit-')
        first, second = folder / 'sessions-1', folder / 'sessions-2'
        cutc_record_sessions(first)
        psycopg.Connection(self._stub_pgconn(4101, '2026-01-01 00:00:01+00'))
        psycopg.AsyncConnection(self._stub_pgconn(4102, '2026-01-01 00:00:02+00'))
        self.assertEqual(cutc_child_sessions(first),
                         [(4101, '2026-01-01 00:00:01+00'), (4102, '2026-01-01 00:00:02+00')])
        cutc_record_sessions(second)
        CutCWatch(self._stub_pgconn(4103, '2026-01-01 00:00:03+00'))
        self.assertEqual(cutc_child_sessions(first),
                         [(4101, '2026-01-01 00:00:01+00'), (4102, '2026-01-01 00:00:02+00')])
        self.assertEqual(cutc_child_sessions(second), [(4103, '2026-01-01 00:00:03+00')])

    def test_cutc_record_sessions_raises_when_identity_query_fails(self):
        orig = psycopg.BaseConnection.__init__
        self.addCleanup(setattr, psycopg.BaseConnection, '__init__', orig)
        sessions = fresh_folder(self, 'fictional-cutc-unit-') / 'sessions'
        cutc_record_sessions(sessions)
        bad = self._stub_pgconn(4104, '2026-01-01 00:00:04+00',
                                status=psycopg.pq.ExecStatus.FATAL_ERROR, ntuples=0)
        with self.assertRaises(RuntimeError):
            psycopg.Connection(bad)
        self.assertEqual(cutc_child_sessions(sessions), [])

    def test_cutc_child_sessions_handles_missing_file_and_deduplicates(self):
        folder = fresh_folder(self, 'fictional-cutc-unit-')
        sessions = folder / 'sessions'
        self.assertEqual(cutc_child_sessions(sessions), [])
        sessions.write_text(
            '[5101, "2026-01-01 00:00:01+00"]\n'
            '\n'
            '[5102, "2026-01-01 00:00:02+00"]\n'
            '[5101, "2026-01-01 00:00:01+00"]\n'
        )
        self.assertEqual(cutc_child_sessions(sessions),
                         [(5101, '2026-01-01 00:00:01+00'), (5102, '2026-01-01 00:00:02+00')])

    def test_cutc_fence_sessions_requires_exactly_one_idle_in_transaction_with_pre_lock(self):
        for rows in (
            [('idle in transaction', True)],
            [('idle in transaction', True), ('idle', False)],
            [('idle', False), ('active', False), ('idle in transaction', False), ('idle in transaction', True)],
        ):
            with self.subTest(one=rows):
                self.assertEqual(len(cutc_fence_sessions(rows)), 1)
        for rows in (
            [],
            [('idle', False)],
            [('idle in transaction', False)],
            [('active', True)],
            [('idle', False), ('idle in transaction', False)],
        ):
            with self.subTest(none=rows):
                self.assertEqual(len(cutc_fence_sessions(rows)), 0)
        for rows in (
            [('idle in transaction', True), ('idle in transaction', True)],
            [('idle in transaction', True), ('idle', False), ('idle in transaction', True)],
        ):
            with self.subTest(many=rows):
                self.assertEqual(len(cutc_fence_sessions(rows)), 2)
