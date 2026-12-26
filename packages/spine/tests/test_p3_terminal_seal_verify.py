"""Focused offline unit tests for Split PR B1b (`Refs #3098`):
internal non-exporting terminal-seal chain self-verification
(`packages.spine.proof.export.verify_export_for_terminal_seal` and its wiring
in `packages.spine.worker._terminal`).

All tests run offline without PostgreSQL and use fictional identifiers only.
"""
from __future__ import annotations

import hashlib
import inspect
import json
import os
import unittest
from types import SimpleNamespace
from unittest import mock
from uuid import UUID

from psycopg.pq import TransactionStatus

from packages.spine import worker
from packages.spine.proof import export as proof_export
from packages.spine.proof.verify import FORMAT_VERSION, VerifyResult
from packages.spine.store.merkle import leaf_hash

TENANT = "00000000-0000-4000-8000-000000003098"
CARD = "00000000-0000-4000-8000-00000000c001"
EVENT_OK = "00000000-0000-4000-8000-00000000e001"
EVENT_BOOL = "00000000-0000-4000-8000-00000000e002"
EVENT_STR = "00000000-0000-4000-8000-00000000e003"
EVENT_INT_SUB = "00000000-0000-4000-8000-00000000e004"
EVENT_V2 = "00000000-0000-4000-8000-00000000e005"
CHECKPOINT = "00000000-0000-4000-8000-00000000c901"
FICTIONAL_CA = b"fictional-ca"


class _EvilStr(str):
    pass


class _EvilUUID(UUID):
    pass


class _EvilInt(int):
    pass


def _make_event_row(
    *,
    seq: int,
    event_id: str,
    literal: str,
    payload: dict,
    prev_hash: bytes | None,
) -> tuple:
    canon = json.dumps(
        {"seq": seq, "literal": literal, "payload": payload},
        sort_keys=True,
    ).encode("utf-8")
    row_hash = hashlib.sha256((prev_hash or b"") + canon).digest()
    return (
        event_id,
        TENANT,
        seq,
        CARD,
        literal,
        "system_job",
        "fictional.worker",
        payload,
        canon,
        prev_hash,
        row_hash,
    )


class _FakeTx:
    def __init__(self, conn: _FakeConn):
        self._conn = conn
        self._prior_status = None

    def __enter__(self):
        self._conn.tx_entered += 1
        if self._conn.info is not None:
            self._prior_status = self._conn.info.transaction_status
            if self._prior_status == TransactionStatus.IDLE:
                self._conn.info.transaction_status = TransactionStatus.INTRANS
        return self

    def __exit__(self, exc_type, exc, tb):
        if self._conn.info is not None and self._prior_status == TransactionStatus.IDLE:
            # Both commit (normal exit) and rollback (exception) return IDLE.
            self._conn.info.transaction_status = TransactionStatus.IDLE
        return False


class _FakeCursor:
    def __init__(self, conn: _FakeConn):
        self._conn = conn
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        if (
            self._conn.info is not None
            and not self._conn.autocommit
            and self._conn.info.transaction_status == TransactionStatus.IDLE
        ):
            # Model real psycopg3 autocommit=False implicit BEGIN on bare cursor.
            self._conn.info.transaction_status = TransactionStatus.INTRANS
        self._conn.queries.append((q, params))
        if q == "SHOW transaction_isolation":
            self._rows = [("repeatable read",)]
            return
        if q == "SELECT spine.current_tenant()":
            self._rows = [(self._conn.session_tenant,)]
            return
        if q.startswith("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"):
            self._conn.readonly_snapshot_set += 1
            self._rows = []
            return
        if "FROM spine.events" in q:
            self._rows = list(self._conn.event_rows)
            return
        if "FROM spine.card_merkle" in q:
            self._rows = list(self._conn.merkle_rows)
            return
        if "FROM spine.checkpoints" in q:
            self._rows = list(self._conn.checkpoint_rows)
            return
        if q.startswith(
            "SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"
        ):
            self._rows = [({"cap": 150},)]
            return
        if "FROM spine.impact_snapshots" in q:
            self._rows = [(0, False)]
            return
        raise AssertionError(f"unexpected SQL executed: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _FakeConn:
    def __init__(
        self,
        *,
        session_tenant: str | None = TENANT,
        autocommit: bool = True,
        tx_status: TransactionStatus | None = TransactionStatus.IDLE,
        with_info: bool = True,
        with_transaction: bool = True,
        event_rows: list[tuple] | None = None,
    ):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.info = (
            SimpleNamespace(transaction_status=tx_status) if with_info else None
        )
        self.queries: list[tuple[str, object]] = []
        self.tx_entered = 0
        self.readonly_snapshot_set = 0
        if event_rows is None:
            e1 = _make_event_row(
                seq=1,
                event_id=EVENT_OK,
                literal="verification.class_selected",
                payload={
                    "leaf_proof_version": 1,
                    "member_ref": "member-alex@example.edu",
                    "fictional_secret": "do-not-leak-payload",
                },
                prev_hash=None,
            )
            event_rows = [e1]
        self.event_rows = event_rows
        self.merkle_rows = [
            (CARD, row[0], leaf_hash(row[10])) for row in self.event_rows
        ]
        self.checkpoint_rows = [
            (CHECKPOINT, self.event_rows[-1][10], None, 1, len(self.event_rows))
        ]
        if with_transaction:
            self.transaction = self._open_tx

    def _open_tx(self):
        return _FakeTx(self)

    def cursor(self):
        return _FakeCursor(self)


class TestVerifyExportForTerminalSeal(unittest.TestCase):
    def test_rejects_str_and_uuid_subclasses_on_tenant_and_card_id(self):
        bad_values = [
            _EvilStr(TENANT),
            _EvilUUID(TENANT),
            "not-a-uuid",
            f"urn:uuid:{TENANT}",
            f" {TENANT} ",
            123,
            None,
        ]
        for bad in bad_values:
            with self.subTest(field="tenant_id", bad=type(bad).__name__):
                conn = _FakeConn(autocommit=False, tx_status=TransactionStatus.IDLE)
                with self.assertRaises(ValueError):
                    proof_export.verify_export_for_terminal_seal(
                        conn,
                        tenant_id=bad,
                        card_id=CARD,
                        trusted_ca_pem=FICTIONAL_CA,
                    )
                self.assertEqual(conn.queries, [])
                self.assertEqual(conn.tx_entered, 0)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
            with self.subTest(field="card_id", bad=type(bad).__name__):
                conn = _FakeConn(autocommit=False, tx_status=TransactionStatus.IDLE)
                with self.assertRaises(ValueError) as ctx:
                    proof_export.verify_export_for_terminal_seal(
                        conn,
                        tenant_id=TENANT,
                        card_id=bad,
                        trusted_ca_pem=FICTIONAL_CA,
                    )
                self.assertIn("card_id", str(ctx.exception))
                # Tenancy check ran first, zero table reads ran, and conn returned to IDLE.
                self.assertEqual(
                    [q for q, _ in conn.queries],
                    [
                        "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
                        "SELECT spine.current_tenant()",
                    ],
                )
                self.assertEqual(conn.tx_entered, 1)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_tenancy_refusal_precedes_malformed_card_id_and_returns_idle(self):
        other_tenant = "00000000-0000-4000-8000-000000009999"
        for label, session_tenant in [("wrong_tenant", other_tenant), ("unset_tenant", None)]:
            for bad_card in ("not-a-uuid", _EvilStr(CARD), None):
                with self.subTest(session=label, bad_card=type(bad_card).__name__):
                    conn = _FakeConn(
                        session_tenant=session_tenant,
                        autocommit=False,
                        tx_status=TransactionStatus.IDLE,
                    )
                    with self.assertRaises(ValueError) as ctx:
                        proof_export.verify_export_for_terminal_seal(
                            conn,
                            tenant_id=TENANT,
                            card_id=bad_card,
                            trusted_ca_pem=FICTIONAL_CA,
                        )
                    msg = str(ctx.exception)
                    self.assertNotIn("card_id", msg)
                    self.assertTrue(
                        "session's tenant" in msg or "no tenant context" in msg,
                        f"expected tenancy refusal before card_id validation, got: {msg}",
                    )
                    self.assertEqual(conn.tx_entered, 1)
                    self.assertEqual(conn.readonly_snapshot_set, 1)
                    self.assertEqual(
                        conn.info.transaction_status,
                        TransactionStatus.IDLE,
                        "autocommit=False IDLE conn must not leak INTRANS on tenancy refusal",
                    )

    def test_accepts_exact_uuid_and_canonicalizes_uppercase_hex(self):
        conn = _FakeConn()
        green = VerifyResult(True, None, "GREEN")
        with mock.patch.object(proof_export, "verify_export", return_value=green):
            verdict, sha, proved = proof_export.verify_export_for_terminal_seal(
                conn,
                tenant_id=UUID(TENANT),
                card_id=CARD.upper(),
                trusted_ca_pem=FICTIONAL_CA,
            )
        self.assertEqual(verdict, green)
        self.assertEqual(len(sha), 64)
        self.assertEqual(proved, {(CARD, EVENT_OK)})

    def test_opens_repeatable_read_readonly_snapshot_on_idle_regardless_of_autocommit(self):
        green = VerifyResult(True, None, "GREEN")
        for autocommit in (True, False):
            with self.subTest(autocommit=autocommit):
                conn = _FakeConn(
                    autocommit=autocommit, tx_status=TransactionStatus.IDLE
                )
                with mock.patch.object(
                    proof_export, "verify_export", return_value=green
                ):
                    verdict, sha, proved = proof_export.verify_export_for_terminal_seal(
                        conn,
                        tenant_id=TENANT,
                        card_id=CARD,
                        trusted_ca_pem=FICTIONAL_CA,
                    )
                self.assertTrue(verdict.ok)
                self.assertEqual(len(sha), 64)
                self.assertEqual(proved, {(CARD, EVENT_OK)})
                self.assertEqual(conn.tx_entered, 1)
                self.assertEqual(conn.readonly_snapshot_set, 1)
                self.assertEqual(
                    conn.queries[0][0],
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
                )
                self.assertEqual(
                    conn.info.transaction_status,
                    TransactionStatus.IDLE,
                    "IDLE connection must return cleanly to IDLE after snapshot read",
                )

    def test_autocommit_false_idle_returns_idle_on_missing_card_or_checkpoint_refusal(self):
        # Missing card events
        conn_missing_card = _FakeConn(
            autocommit=False, tx_status=TransactionStatus.IDLE
        )
        other_card = "00000000-0000-4000-8000-00000000c999"
        with self.assertRaises(ValueError):
            proof_export.verify_export_for_terminal_seal(
                conn_missing_card,
                tenant_id=TENANT,
                card_id=other_card,
                trusted_ca_pem=FICTIONAL_CA,
            )
        self.assertEqual(conn_missing_card.tx_entered, 1)
        self.assertEqual(conn_missing_card.readonly_snapshot_set, 1)
        self.assertEqual(
            conn_missing_card.info.transaction_status, TransactionStatus.IDLE
        )

        # Missing checkpoints
        conn_no_cp = _FakeConn(autocommit=False, tx_status=TransactionStatus.IDLE)
        conn_no_cp.checkpoint_rows = []
        with self.assertRaises(ValueError):
            proof_export.verify_export_for_terminal_seal(
                conn_no_cp,
                tenant_id=TENANT,
                card_id=CARD,
                trusted_ca_pem=FICTIONAL_CA,
            )
        self.assertEqual(conn_no_cp.tx_entered, 1)
        self.assertEqual(conn_no_cp.readonly_snapshot_set, 1)
        self.assertEqual(conn_no_cp.info.transaction_status, TransactionStatus.IDLE)

    def test_refuses_inerror_and_abnormal_transaction_statuses_fail_closed(self):
        for bad_status in (
            TransactionStatus.INERROR,
            TransactionStatus.UNKNOWN,
            TransactionStatus.ACTIVE,
        ):
            with self.subTest(status=bad_status.name):
                conn = _FakeConn(autocommit=False, tx_status=bad_status)
                with self.assertRaises(RuntimeError):
                    proof_export.verify_export_for_terminal_seal(
                        conn,
                        tenant_id=TENANT,
                        card_id=CARD,
                        trusted_ca_pem=FICTIONAL_CA,
                    )
                self.assertEqual(conn.queries, [])
                self.assertEqual(conn.tx_entered, 0)

        # IDLE connection declaring .info without callable conn.transaction also fails closed.
        conn_no_tx = _FakeConn(
            autocommit=False, tx_status=TransactionStatus.IDLE, with_transaction=False
        )
        with self.assertRaises(RuntimeError):
            proof_export.verify_export_for_terminal_seal(
                conn_no_tx,
                tenant_id=TENANT,
                card_id=CARD,
                trusted_ca_pem=FICTIONAL_CA,
            )
        self.assertEqual(conn_no_tx.queries, [])

    def test_preserves_existing_transaction_and_minimal_offline_stubs(self):
        cases = [
            ("in_tx_autocommit_true", True, TransactionStatus.INTRANS, True),
            ("in_tx_autocommit_false", False, TransactionStatus.INTRANS, True),
            ("minimal_offline_stub_without_info", False, None, False),
        ]
        green = VerifyResult(True, None, "GREEN")
        for label, autocommit, status, with_info in cases:
            with self.subTest(case=label):
                conn = _FakeConn(
                    autocommit=autocommit,
                    tx_status=status,
                    with_info=with_info,
                )
                with mock.patch.object(
                    proof_export, "verify_export", return_value=green
                ):
                    verdict, sha, proved = proof_export.verify_export_for_terminal_seal(
                        conn,
                        tenant_id=TENANT,
                        card_id=CARD,
                        trusted_ca_pem=FICTIONAL_CA,
                    )
                self.assertTrue(verdict.ok)
                self.assertEqual(len(sha), 64)
                self.assertEqual(proved, {(CARD, EVENT_OK)})
                self.assertEqual(conn.tx_entered, 0)
                self.assertEqual(conn.readonly_snapshot_set, 0)
                if with_info:
                    self.assertEqual(
                        conn.info.transaction_status, TransactionStatus.INTRANS
                    )

    def test_enforces_assert_session_tenant(self):
        other_tenant = "00000000-0000-4000-8000-000000009999"
        conn = _FakeConn(
            session_tenant=other_tenant,
            autocommit=False,
            tx_status=TransactionStatus.IDLE,
        )
        with self.assertRaises(ValueError):
            proof_export.verify_export_for_terminal_seal(
                conn,
                tenant_id=TENANT,
                card_id=CARD,
                trusted_ca_pem=FICTIONAL_CA,
            )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_returns_only_verdict_sha256_and_proved_selections_no_bundle_leak(self):
        conn = _FakeConn()
        green = VerifyResult(True, None, "GREEN")
        captured_paths: list[str] = []
        real_write = proof_export.write_export

        def _spy_write(path, export_dict):
            captured_paths.append(path)
            return real_write(path, export_dict)

        sig = inspect.signature(proof_export.verify_export_for_terminal_seal)
        self.assertEqual(
            list(sig.parameters.keys()),
            ["conn", "tenant_id", "card_id", "trusted_ca_pem", "token_memory"],
        )
        # the one object it accepts gets hashes and times, never the bundle:
        # anything but the exact class is refused by the real `verify_export`
        self.assertIsNone(sig.parameters["token_memory"].default)
        refused, _, _ = proof_export.verify_export_for_terminal_seal(
            conn, tenant_id=TENANT, card_id=CARD, trusted_ca_pem=b"fictional-ca",
            token_memory=lambda *bundle: True)
        self.assertEqual(refused.failed_layer, "unusable")
        self.assertIn("exact TokenMemory", refused.detail)

        with (
            mock.patch.object(proof_export, "write_export", side_effect=_spy_write),
            mock.patch.object(proof_export, "verify_export", return_value=green),
        ):
            result = proof_export.verify_export_for_terminal_seal(
                conn, tenant_id=TENANT, card_id=CARD, trusted_ca_pem=b"fictional-ca"
            )

        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 3)
        verdict, export_sha256, proved_selections = result
        self.assertIs(verdict, green)
        self.assertIs(type(export_sha256), str)
        self.assertEqual(len(export_sha256), 64)
        self.assertTrue(all(c in "0123456789abcdef" for c in export_sha256))
        self.assertIs(type(proved_selections), set)
        self.assertEqual(proved_selections, {(CARD, EVENT_OK)})

        # In-memory verification writes zero plaintext bundle files to disk (#3313).
        self.assertEqual(captured_paths, [])

        # Zero raw bundle bytes, event payloads, or person data in return value.
        rendered = repr(result)
        self.assertNotIn("member-alex@example.edu", rendered)
        self.assertNotIn("do-not-leak-payload", rendered)
        self.assertNotIn("canonical_bytes", rendered)

    def test_leaf_proof_version_requires_exact_int_one(self):
        e1 = _make_event_row(
            seq=1,
            event_id=EVENT_OK,
            literal="verification.class_selected",
            payload={"leaf_proof_version": 1},
            prev_hash=None,
        )
        e2 = _make_event_row(
            seq=2,
            event_id=EVENT_BOOL,
            literal="verification.class_selected",
            payload={"leaf_proof_version": True},
            prev_hash=e1[10],
        )
        e3 = _make_event_row(
            seq=3,
            event_id=EVENT_STR,
            literal="verification.class_selected",
            payload={"leaf_proof_version": "1"},
            prev_hash=e2[10],
        )
        e4 = _make_event_row(
            seq=4,
            event_id=EVENT_V2,
            literal="verification.class_selected",
            payload={"leaf_proof_version": 2},
            prev_hash=e3[10],
        )
        conn = _FakeConn(event_rows=[e1, e2, e3, e4])
        green = VerifyResult(True, None, "GREEN")

        with mock.patch.object(proof_export, "verify_export", return_value=green):
            verdict, _sha, proved = proof_export.verify_export_for_terminal_seal(
                conn,
                tenant_id=TENANT,
                card_id=CARD,
                trusted_ca_pem=FICTIONAL_CA,
            )
        self.assertTrue(verdict.ok)
        self.assertEqual(
            proved,
            {(CARD, EVENT_OK)},
            "bool True (int subclass), str '1', and int 2 must all be excluded",
        )

        # Also prove a direct int subclass injected via read_export is rejected.
        fake_bundle = {
            "format_version": FORMAT_VERSION,
            "events": [
                {
                    "card_id": CARD,
                    "event_id": EVENT_INT_SUB,
                    "literal": "verification.class_selected",
                    "payload": {"leaf_proof_version": _EvilInt(1)},
                },
                {
                    "card_id": CARD,
                    "event_id": EVENT_BOOL,
                    "literal": "verification.class_selected",
                    "payload": {"leaf_proof_version": True},
                },
                {
                    "card_id": CARD,
                    "event_id": EVENT_OK,
                    "literal": "verification.class_selected",
                    "payload": {"leaf_proof_version": 1},
                },
            ],
            "card_merkle": [],
            "checkpoints": [],
        }
        with (
            mock.patch.object(
                proof_export, "parse_export_bytes", return_value=fake_bundle
            ),
            mock.patch.object(proof_export, "verify_export", return_value=green),
        ):
            _v, _s, proved_sub = proof_export.verify_export_for_terminal_seal(
                conn,
                tenant_id=TENANT,
                card_id=CARD,
                trusted_ca_pem=FICTIONAL_CA,
            )
        self.assertEqual(proved_sub, {(CARD, EVENT_OK)})

        # When verdict.ok is False, proved_selections must be empty.
        red = VerifyResult(False, "timestamp", "fictional failure")
        with mock.patch.object(proof_export, "verify_export", return_value=red):
            verdict_red, _sha_red, proved_red = (
                proof_export.verify_export_for_terminal_seal(
                    conn,
                    tenant_id=TENANT,
                    card_id=CARD,
                    trusted_ca_pem=FICTIONAL_CA,
                )
            )
        self.assertFalse(verdict_red.ok)
        self.assertEqual(proved_red, set())

    def test_export_card_and_export_card_scoped_have_zero_bypass_knobs_and_snapshot_read(self):
        sig_full = inspect.signature(proof_export.export_card)
        sig_scoped = inspect.signature(proof_export.export_card_scoped)
        expected_params = [
            "conn",
            "tenant_id",
            "card_id",
            "dual_control_request_id",
            "dual_control_now",
            "dual_control_zone",
            "executed_by_ref",
        ]
        self.assertEqual(list(sig_full.parameters.keys()), expected_params)
        self.assertEqual(list(sig_scoped.parameters.keys()), expected_params)

        # Under-cap export_card reads inside ONE REPEATABLE READ READ ONLY snapshot
        # and returns IDLE without dual-control consumption.
        conn = _FakeConn(autocommit=True, tx_status=TransactionStatus.IDLE)
        bundle = proof_export.export_card(conn, tenant_id=TENANT, card_id=CARD)
        self.assertEqual(bundle["format_version"], FORMAT_VERSION)
        self.assertEqual(len(bundle["events"]), 1)
        self.assertEqual(len(bundle["card_merkle"]), 1)
        self.assertEqual(len(bundle["checkpoints"]), 1)
        self.assertEqual(conn.tx_entered, 1)
        self.assertEqual(conn.readonly_snapshot_set, 1)
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_worker_module_wires_terminal_to_verify_export_for_terminal_seal(self):
        self.assertIs(
            worker.verify_export_for_terminal_seal,
            proof_export.verify_export_for_terminal_seal,
        )
        self.assertFalse(hasattr(worker, "export_card"))
        self.assertFalse(hasattr(worker, "verify_export"))


if __name__ == "__main__":
    unittest.main()
