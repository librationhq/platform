"""Concrete fictional receipt controls; PG/process-boundary races follow at C.

These tests do not qualify the handoff performer, actual DB-role authority,
real delivery, hostile-host storage, or power-loss recovery. Future fake imports
are deliberately method-local; no missing-import failure earns predecessor RED.
"""
import hashlib
import importlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from uuid import uuid4


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode()


class GovernedFakeReceiptTest(unittest.TestCase):
    def setUp(self):
        self.fake_module = importlib.import_module(
            "packages.spine.triage.handoff_fake")
        self.temp = tempfile.TemporaryDirectory(prefix="fictional-handoff-")
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name).resolve()
        self.store_uuid = str(uuid4())
        self.path = self.fake_module.initialize_fake_store(
            self.directory, store_uuid=self.store_uuid,
            refused_contact_refs=("fictional-refusing-desk",))
        self.fake = self.fake_module.GovernedHandoffFake(
            self.path, store_uuid=self.store_uuid)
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
            self.path, store_uuid=self.store_uuid)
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
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: self.accept(), range(2)))
        self.assertEqual([r.status for r in results], ["accepted", "accepted"])
        self.assertEqual(sorted(r.replay for r in results), [False, True])
        self.assertEqual(results[0].receipt, results[1].receipt)
        self.assertEqual(len(self.rows()["receipts"]), 1)

    def test_receipt_survives_actual_process_exit(self):
        code = (
            "import os,sys; from packages.spine.triage.handoff_fake import "
            "GovernedHandoffFake; f=GovernedHandoffFake(sys.argv[1],"
            "store_uuid=sys.argv[2]); r=f.accept(sys.argv[3].encode(),"
            "entry=sys.argv[4].encode()); assert r.status=='accepted'; "
            "os._exit(23)")
        result = subprocess.run([sys.executable, "-B", "-c", code,
                                 str(self.path), self.store_uuid,
                                 encoded(self.request).decode(),
                                 encoded(self.entry).decode()],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 23, result.stderr)
        recovered = self.lookup()
        self.assertEqual(recovered.status, "accepted")
        self.assertEqual(recovered.receipt["entry"]["entry_at_db"],
                         self.entry["entry_at_db"])
        self.assertEqual(len(self.rows()["receipts"]), 1)

    def test_missing_wrong_store_and_symlink_do_not_initialize_history(self):
        missing = self.directory / "absent.sqlite3"
        fake = self.fake_module.GovernedHandoffFake(
            missing, store_uuid=self.store_uuid)
        self.assertEqual(fake.lookup(
            tenant_id=self.request["tenant_id"],
            attempt_id=self.request["attempt_id"],
            request_sha256="a" * 64).status, "unavailable")
        self.assertFalse(missing.exists())
        wrong = self.fake_module.GovernedHandoffFake(
            self.path, store_uuid=str(uuid4()))
        self.assertEqual(wrong.accept(encoded(self.request),
                                      entry=encoded(self.entry)).status,
                         "unavailable")
        link = self.directory / "linked.sqlite3"
        link.symlink_to(self.path)
        linked = self.fake_module.GovernedHandoffFake(
            link, store_uuid=self.store_uuid)
        self.assertEqual(linked.accept(encoded(self.request),
                                       entry=encoded(self.entry)).status,
                         "unavailable")
        self.assertEqual(len(self.rows()["receipts"]), 0)

    def test_new_fixture_cannot_overwrite_and_receipts_are_append_only(self):
        self.accept()
        before = self.rows()
        with self.assertRaises(ValueError):
            self.fake_module.initialize_fake_store(
                self.directory, store_uuid=str(uuid4()))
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
