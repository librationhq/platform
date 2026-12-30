"""PR #3360 Split B — Offline Unit Witnesses for #3308, #3309, #3310 (plus R3 cures).

Covers all 3 security and correctness areas in `packages/spine/api/`:
  1. [P0] #3309 — `api/receipt_door.py` exact `type(domain) is bytes` key-domain
                  isolation (#601), exact `type(receipt) is str` canonical
                  base64url enforcement, local `_require_canonical_uuid` guard
                  (defeating hollow `object.__new__(uuid.UUID)` and hostile
                  `__repr__`), and hardened `_read_snapshot` transaction hygiene.
  2. [P1] #3310 — `api/oncall_roster.py` (all 4 routes) and
                  `api/record_requests_api.py` (all 4 routes + `_seat`) exact
                  `type(operator) is session.WitnessedOperator`, extra/private
                  attribute checks (`model_extra`, `__pydantic_private__`,
                  `__private_attributes__`), single-snapshot validation of all
                  5 fields (`require_canonical_uuid`, `access._HANDLE`,
                  `is_visible_single_line`), and brand-new clean
                  `WitnessedOperator` propagation into every route/seal.
  3. [P1] #3308 — `api/ask_door.py` malformed `Host` header resilience on
                  `POST /ask` (preserving seated 911 line + Floor-1 §5.8
                  deflection), `_validate_base_url` / `rp` hardening (lowercase
                  `http://`/`https://`, `FORBIDDEN_SINGLE_LINE_CHARS_RE`,
                  Unicode `Cf` invisibles, `"//"` in path), `_request_base_url`
                  scheme/netloc consistency against pre-cached `_base_url` or
                  flipping `scope`, and hardened `_read_snapshot` across
                  `fictional()` + `her_state()` in `ask_read()`.

Zero database connections (`road/suite.py --no-database` safe).
Fictional data only (`example.edu`).
"""
from __future__ import annotations

import asyncio
import contextlib
import os
import pathlib
import sys
import types
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import HTTPException  # noqa: E402
import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402
from starlette.datastructures import URL  # noqa: E402
from starlette.requests import Request  # noqa: E402

from packages.spine.api import (  # noqa: E402
    ask_door,
    oncall_roster,
    receipt_door,
    record_requests_api,
    session,
)

TENANT_A = "00000000-0000-4000-8000-0000000054d1"
TENANT_B = "00000000-0000-4000-8000-0000000054d2"
REPORT_ID = "00000000-0000-4000-8000-0000000054d3"
APPEAL_ID = "00000000-0000-4000-8000-0000000054d4"
PAGE_ID = uuid.UUID("00000000-0000-4000-8000-0000000054d5")
REQ_ID = uuid.UUID("00000000-0000-4000-8000-0000000054d6")
FLOOD_ID = uuid.UUID("00000000-0000-4000-8000-0000000054d7")
OPERATOR_ID = "00000000-0000-4000-8000-0000000054d8"
DIALABLE_ENDPOINT = "+1" + "201" + "555" + "0161"


# ── Adversarial fixtures ────────────────────────────────────────────────────


class _PlainStrSub(str):
    """Minimal `str` subclass."""


class _CrossTenantStr(str):
    """`str` subclass whose `str()`/`__eq__` can diverge across layers."""

    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, first)
        obj._second = second
        return obj

    def __str__(self) -> str:
        return self._second


class _UUIDSub(uuid.UUID):
    """`uuid.UUID` subclass."""


class _HostileRepr:
    """Object whose `__repr__` explodes if formatted into an error message."""

    def __repr__(self) -> str:
        raise RuntimeError("repr must never be invoked")


class _SpoofDomainBytes(bytes):
    """`bytes` subclass matching `receipt_door._DOMAIN` on `__eq__` (selecting
    receipt keys) while prepending a different domain prefix on `__add__`."""

    def __new__(cls, actual_prefix: bytes, spoofed_eq: bytes):
        obj = super().__new__(cls, actual_prefix)
        obj._spoofed_eq = spoofed_eq
        return obj

    def __eq__(self, other: object) -> bool:
        return other == self._spoofed_eq

    def __hash__(self) -> int:
        return hash(self._spoofed_eq)


class _AlwaysEqReceiptStr(str):
    """`str` subclass that defeats `re_encoded != receipt` via `__ne__`."""

    def __ne__(self, other: object) -> bool:
        return False


class _WitnessedOperatorSub(session.WitnessedOperator):
    """Forged subclass of `WitnessedOperator`."""


# ── Fake connection recording transaction lifecycle ─────────────────────────


class _TxTrackingConn:
    """Minimal psycopg-shaped connection tracking transaction status & SQL."""

    def __init__(
        self,
        *,
        status: TransactionStatus = TransactionStatus.IDLE,
        autocommit: bool = False,
        closed: bool = False,
        broken: bool = False,
        session_tenant: str = TENANT_A,
        isolation: object = "repeatable read",
        fetchone_map=None,
    ):
        self.autocommit = autocommit
        self.closed = closed
        self.broken = broken
        self.info = types.SimpleNamespace(transaction_status=status)
        self.session_tenant = session_tenant
        self.isolation = isolation
        self.fetchone_map = fetchone_map
        self.executed: list[tuple[str, object]] = []
        self.tx_entries = 0
        self.tx_exits = 0

    @contextlib.contextmanager
    def transaction(self):
        prev = self.info.transaction_status
        self.tx_entries += 1
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield self
        finally:
            self.tx_exits += 1
            self.info.transaction_status = prev

    @contextlib.contextmanager
    def cursor(self):
        conn = self

        class _Cur:
            def __init__(self):
                self._last = None

            def execute(self, sql, params=None):
                conn.executed.append((sql, params))
                self._last = (sql, params)

            def fetchone(self):
                sql, params = self._last
                normalized = " ".join(sql.split())
                if normalized == "SELECT spine.current_tenant()":
                    return (conn.session_tenant,)
                if conn.fetchone_map is not None:
                    mapped = conn.fetchone_map(sql, params)
                    if mapped is not None or (
                        normalized != "SHOW transaction_isolation"
                        and "FROM spine.operator_roles" not in normalized
                    ):
                        return mapped
                if "FROM spine.operator_roles" in normalized:
                    return (False,)
                if normalized == "SHOW transaction_isolation":
                    return (conn.isolation,)
                return None

            def fetchall(self):
                return []

        yield _Cur()


# ── 1. #3309 [P0] receipt_door exact types, UUIDs, & snapshot hygiene ──────


class Test3309ReceiptDoorHardening(unittest.TestCase):
    def test_domain_bytes_subclass_key_isolation_bypass_rejected(self):
        spoof_domain = _SpoofDomainBytes(b"libration.render\x00", receipt_door._DOMAIN)
        with mock.patch.dict(
            os.environ,
            {
                "SPINE_SESSION_SECRET": "fictional-session-secret-3360b",
                "SPINE_RECEIPT_KEY": "fictional-receipt-key-3360b",
            },
        ):
            with self.assertRaises(ValueError):
                receipt_door._signing_key(spoof_domain)
            with self.assertRaises(ValueError):
                receipt_door._verifying_keys(spoof_domain)
            with self.assertRaises(ValueError):
                receipt_door._mac(TENANT_A, uuid.UUID(REPORT_ID).bytes, spoof_domain)
            with self.assertRaises(ValueError):
                receipt_door.token(TENANT_A, REPORT_ID, domain=spoof_domain)
            with self.assertRaises(ValueError):
                receipt_door.read("A" * 43, TENANT_A, domain=spoof_domain)

    def test_token_and_mac_reject_str_and_uuid_subclasses_and_urn_uuid(self):
        cross = _CrossTenantStr(TENANT_A, TENANT_B)
        sub_uuid = _UUIDSub(TENANT_A)
        urn = f"urn:uuid:{TENANT_A}"
        with mock.patch.dict(
            os.environ, {"SPINE_SESSION_SECRET": "fictional-session-secret-3360b"}
        ):
            for bad_tid in (cross, sub_uuid, urn, _PlainStrSub(TENANT_A)):
                with self.assertRaises(ValueError):
                    receipt_door.token(bad_tid, REPORT_ID)
                with self.assertRaises(ValueError):
                    receipt_door._mac(bad_tid, uuid.UUID(REPORT_ID).bytes)
            for bad_rid in (
                _CrossTenantStr(REPORT_ID, APPEAL_ID),
                _UUIDSub(REPORT_ID),
                f"urn:uuid:{REPORT_ID}",
                _PlainStrSub(REPORT_ID),
            ):
                with self.assertRaises(ValueError):
                    receipt_door.token(TENANT_A, bad_rid)
            # Positive controls: exact str (incl. uppercase/braced) and exact uuid.UUID
            tok_lower = receipt_door.token(TENANT_A, REPORT_ID)
            tok_upper = receipt_door.token(TENANT_A.upper(), uuid.UUID(REPORT_ID))
            self.assertEqual(tok_lower, tok_upper)
            self.assertEqual(receipt_door.read(tok_lower, TENANT_A), REPORT_ID)

    def test_p2_2_hollow_uuid_and_hostile_repr_fail_closed_with_value_error(self):
        """[P2-2] Hollow `object.__new__(uuid.UUID)`, corrupted `.int`, and
        `_HostileRepr` fail closed with `ValueError` (never `AttributeError`
        and never invoking `__repr__`) across all 5 receipt_door entry points."""
        hollow_uuid = object.__new__(uuid.UUID)
        bad_int_neg = object.__new__(uuid.UUID)
        object.__setattr__(bad_int_neg, "int", -1)
        bad_int_big = object.__new__(uuid.UUID)
        object.__setattr__(bad_int_big, "int", 1 << 128)
        bad_int_str = object.__new__(uuid.UUID)
        object.__setattr__(bad_int_str, "int", "not-an-int")
        bad_int_bool = object.__new__(uuid.UUID)
        object.__setattr__(bad_int_bool, "int", True)
        hostile = _HostileRepr()

        bad_uuids = (
            ("hollow_uuid", hollow_uuid),
            ("neg_int_uuid", bad_int_neg),
            ("overflow_int_uuid", bad_int_big),
            ("str_int_uuid", bad_int_str),
            ("bool_int_uuid", bad_int_bool),
            ("hostile_repr", hostile),
        )

        with mock.patch.dict(
            os.environ, {"SPINE_SESSION_SECRET": "fictional-session-secret-3360b"}
        ):
            valid_tok = receipt_door.token(TENANT_A, REPORT_ID)
            for label, bad_val in bad_uuids:
                with self.subTest(case=label):
                    with self.assertRaises(ValueError):
                        receipt_door._mac(bad_val, uuid.UUID(REPORT_ID).bytes)
                    with self.assertRaises(ValueError):
                        receipt_door.token(bad_val, REPORT_ID)
                    with self.assertRaises(ValueError):
                        receipt_door.token(TENANT_A, bad_val)
                    with self.assertRaises(ValueError):
                        receipt_door.read(valid_tok, bad_val)

                    conn = _TxTrackingConn(
                        status=TransactionStatus.IDLE,
                        autocommit=False,
                        session_tenant=TENANT_A,
                    )
                    with self.assertRaises(ValueError):
                        receipt_door.status(conn, bad_val, REPORT_ID)
                    with self.assertRaises(ValueError):
                        receipt_door.appeal_said(conn, bad_val, APPEAL_ID)
                    self.assertEqual(conn.executed, [])

                    with self.assertRaises(ValueError):
                        receipt_door.status(conn, TENANT_A, bad_val)
                    with self.assertRaises(ValueError):
                        receipt_door.appeal_said(conn, TENANT_A, bad_val)

    def test_read_rejects_str_subclass_defeating_canonical_b64_check(self):
        with mock.patch.dict(
            os.environ, {"SPINE_SESSION_SECRET": "fictional-session-secret-3360b"}
        ):
            tok = receipt_door.token(TENANT_A, REPORT_ID)
            alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
            idx = alphabet.index(tok[-1])
            sibling = tok[:-1] + alphabet[idx ^ 1]
            self.assertIsNone(receipt_door.read(sibling, TENANT_A))
            evil_receipt = _AlwaysEqReceiptStr(sibling)
            self.assertIsNone(receipt_door.read(evil_receipt, TENANT_A))
            self.assertIsNone(receipt_door.read(_PlainStrSub(tok), TENANT_A))
            self.assertIsNone(receipt_door.read("fictional-status-link", "fictional-campus"))

    def test_status_and_appeal_said_canonicalize_uuids_and_order_tenancy_first(self):
        conn = _TxTrackingConn(status=TransactionStatus.IDLE, autocommit=False)
        for bad_tid in (_CrossTenantStr(TENANT_A, TENANT_B), f"urn:uuid:{TENANT_A}"):
            with self.assertRaises(ValueError):
                receipt_door.status(conn, bad_tid, REPORT_ID)
            with self.assertRaises(ValueError):
                receipt_door.appeal_said(conn, bad_tid, APPEAL_ID)
        self.assertEqual(conn.executed, [])

        wrong_conn = _TxTrackingConn(
            status=TransactionStatus.IDLE,
            autocommit=False,
            session_tenant=TENANT_B,
        )
        with self.assertRaisesRegex(ValueError, "tenant"):
            receipt_door.status(wrong_conn, TENANT_A, f"urn:uuid:{REPORT_ID}")
        with self.assertRaisesRegex(ValueError, "tenant"):
            receipt_door.appeal_said(wrong_conn, TENANT_A, f"urn:uuid:{APPEAL_ID}")

        good_conn = _TxTrackingConn(
            status=TransactionStatus.IDLE,
            autocommit=False,
            session_tenant=TENANT_A,
        )
        for bad_id in (f"urn:uuid:{REPORT_ID}", _PlainStrSub(REPORT_ID), _UUIDSub(REPORT_ID)):
            good_conn.executed.clear()
            with self.assertRaises(ValueError):
                receipt_door.status(good_conn, TENANT_A, bad_id)
            sqls = [sql for sql, _ in good_conn.executed]
            self.assertFalse(any("spine.reports" in s for s in sqls), sqls)

            good_conn.executed.clear()
            with self.assertRaises(ValueError):
                receipt_door.appeal_said(good_conn, TENANT_A, bad_id)
            sqls = [sql for sql, _ in good_conn.executed]
            self.assertFalse(any("spine.tenants" in s for s in sqls), sqls)

    def test_status_and_appeal_said_snapshot_transaction_hygiene(self):
        for fn, obj_id in (
            (receipt_door.status, REPORT_ID),
            (receipt_door.appeal_said, APPEAL_ID),
        ):
            conn = _TxTrackingConn(
                status=TransactionStatus.IDLE,
                autocommit=False,
                session_tenant=TENANT_A,
            )
            self.assertIsNone(fn(conn, TENANT_A.upper(), obj_id.upper()))
            self.assertEqual((conn.tx_entries, conn.tx_exits), (1, 1))
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
            self.assertTrue(
                any("REPEATABLE READ, READ ONLY" in sql for sql, _ in conn.executed),
                conn.executed,
            )

            ac_conn = _TxTrackingConn(
                status=TransactionStatus.IDLE,
                autocommit=True,
                session_tenant=TENANT_A,
            )
            self.assertIsNone(fn(ac_conn, TENANT_A, obj_id))
            self.assertEqual((ac_conn.tx_entries, ac_conn.tx_exits), (1, 1))
            self.assertEqual(ac_conn.info.transaction_status, TransactionStatus.IDLE)
            self.assertTrue(
                any("REPEATABLE READ, READ ONLY" in sql for sql, _ in ac_conn.executed),
                ac_conn.executed,
            )

            in_conn = _TxTrackingConn(
                status=TransactionStatus.INTRANS,
                autocommit=False,
                session_tenant=TENANT_A,
            )
            self.assertIsNone(fn(in_conn, TENANT_A, obj_id))
            self.assertEqual(in_conn.tx_entries, 0)
            self.assertEqual(in_conn.info.transaction_status, TransactionStatus.INTRANS)

            for bad_status, expected_label in (
                (TransactionStatus.INERROR, "INERROR"),
                (TransactionStatus.ACTIVE, "ACTIVE"),
                (TransactionStatus.UNKNOWN, "UNKNOWN"),
            ):
                bad_conn = _TxTrackingConn(status=bad_status, autocommit=False)
                with self.assertRaises(RuntimeError) as ctx:
                    fn(bad_conn, TENANT_A, obj_id)
                self.assertIn(expected_label, str(ctx.exception))
                self.assertNotIn("TransactionStatus.", str(ctx.exception))
                self.assertEqual(bad_conn.executed, [])

            closed_conn = _TxTrackingConn(
                status=TransactionStatus.IDLE, autocommit=False, closed=True
            )
            with self.assertRaises(RuntimeError):
                fn(closed_conn, TENANT_A, obj_id)
            self.assertEqual(closed_conn.executed, [])

            broken_conn = _TxTrackingConn(
                status=TransactionStatus.IDLE, autocommit=False, broken=True
            )
            with self.assertRaises(RuntimeError):
                fn(broken_conn, TENANT_A, obj_id)
            self.assertEqual(broken_conn.executed, [])

            mock_conn = mock.MagicMock()
            cur = mock_conn.cursor.return_value.__enter__.return_value
            cur.fetchone.side_effect = [(TENANT_A,), None]
            self.assertIsNone(fn(mock_conn, TENANT_A, obj_id))
            mock_conn.transaction.assert_not_called()

    def test_mac_rejects_non_exact_bytes_or_wrong_length_report_and_non_bytes_key(self):
        """[P2-1] `_mac` enforces exact 16-byte `bytes` for `report` and exact `bytes` for `key`."""
        class _BytesSub(bytes):
            pass

        valid_report = uuid.UUID(REPORT_ID).bytes
        valid_key = b"fictional-mac-key-3360b"
        for label, bad_report in (
            ("report_bytes_subclass", _BytesSub(valid_report)),
            ("report_bytearray", bytearray(valid_report)),
            ("report_too_short", b"x" * 15),
            ("report_too_long", b"x" * 17),
            ("report_str", "0" * 16),
        ):
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    receipt_door._mac(TENANT_A, bad_report, key=valid_key)

        for label, bad_key in (
            ("key_bytes_subclass", _BytesSub(valid_key)),
            ("key_bytearray", bytearray(valid_key)),
            ("key_str", "fictional-mac-key-3360b"),
            ("key_int", 12345),
        ):
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    receipt_door._mac(TENANT_A, valid_report, key=bad_key)

        mac = receipt_door._mac(TENANT_A, valid_report, key=valid_key)
        self.assertIs(type(mac), bytes)
        self.assertEqual(len(mac), 16)


# ── 2. [P1-2] Hardened _read_snapshot in ask_door & receipt_door ──────────


class TestP12ReadSnapshotHardening(unittest.TestCase):
    """Adversarial witnesses for `[P1-2]` across BOTH `ask_door._read_snapshot`
    and `receipt_door._read_snapshot`."""

    def test_hostile_properties_getattr_slots_and_hollow_pg_fail_closed(self):
        class _PropClosedErr:
            @property
            def closed(self):
                raise AttributeError("broken closed property")

        class _PropBrokenErr:
            closed = False

            @property
            def broken(self):
                raise AttributeError("broken flag property")

        class _PropAutocommitErr:
            closed = False
            broken = False

            @property
            def autocommit(self):
                raise AttributeError("broken autocommit property")

        class _PropInfoErr:
            closed = False
            broken = False
            autocommit = False

            @property
            def info(self):
                raise AttributeError("broken info property")

        class _PropTxStatusErr:
            @property
            def transaction_status(self):
                raise AttributeError("broken tx_status property")

        class _ConnInfoPropErr:
            closed = False
            broken = False
            autocommit = False
            info = _PropTxStatusErr()

        class _HostileGetattrConn:
            def __getattr__(self, name: str):
                raise AttributeError(f"hostile __getattr__({name})")

        class _HostileGetattrInfo:
            def __getattr__(self, name: str):
                raise AttributeError(f"hostile info __getattr__({name})")

        class _ConnHostileInfoGetattr:
            closed = False
            broken = False
            autocommit = False
            info = _HostileGetattrInfo()

        class _HollowSlottedConn:
            __slots__ = ("closed", "broken", "info", "autocommit")

        class _EvilTxObj:
            def __eq__(self, other: object) -> bool:
                return True

            def __repr__(self) -> str:
                raise AssertionError("repr must never be invoked on tx_status")

        class _NonMockWithMockFlags:
            closed = mock.MagicMock()
            broken = False
            autocommit = False
            info = types.SimpleNamespace(transaction_status=TransactionStatus.IDLE)

        class _NonMockWithMockBroken:
            closed = False
            broken = mock.MagicMock()
            autocommit = False
            info = types.SimpleNamespace(transaction_status=TransactionStatus.IDLE)

        class _NonMockWithMockAutocommit:
            closed = False
            broken = False
            autocommit = mock.MagicMock()
            info = types.SimpleNamespace(transaction_status=TransactionStatus.IDLE)

        class _NonMockWithMockTxStatus:
            closed = False
            broken = False
            autocommit = False
            info = types.SimpleNamespace(transaction_status=mock.MagicMock())

        class _NonMockIntFlags:
            closed = 0
            broken = False
            autocommit = False
            info = types.SimpleNamespace(transaction_status=TransactionStatus.IDLE)

        class _NonMockNoneInfo:
            closed = False
            broken = False
            autocommit = False
            info = None

        class _NonMockEmptyInfo:
            closed = False
            broken = False
            autocommit = False
            info = types.SimpleNamespace()

        class _NonMockEvilTx:
            closed = False
            broken = False
            autocommit = False
            info = types.SimpleNamespace(transaction_status=_EvilTxObj())

        class _NonMockIntTx:
            closed = False
            broken = False
            autocommit = False
            info = types.SimpleNamespace(transaction_status=int(TransactionStatus.IDLE))

        class _NonMockNonCallableTx:
            closed = False
            broken = False
            autocommit = False
            info = types.SimpleNamespace(transaction_status=TransactionStatus.IDLE)
            transaction = "not-callable"
            cursor = lambda self: None  # noqa: E731

        mock_closed_true = mock.MagicMock()
        mock_closed_true.closed = True
        mock_broken_true = mock.MagicMock()
        mock_broken_true.broken = True

        bad_conns = (
            ("none_conn", None),
            ("prop_closed_attr_err", _PropClosedErr()),
            ("prop_broken_attr_err", _PropBrokenErr()),
            ("prop_autocommit_attr_err", _PropAutocommitErr()),
            ("prop_info_attr_err", _PropInfoErr()),
            ("prop_tx_status_attr_err", _ConnInfoPropErr()),
            ("hostile_getattr_conn", _HostileGetattrConn()),
            ("hostile_getattr_info", _ConnHostileInfoGetattr()),
            ("hollow_slotted", _HollowSlottedConn()),
            ("hollow_pg_conn", object.__new__(psycopg.Connection)),
            ("non_mock_with_mock_closed", _NonMockWithMockFlags()),
            ("non_mock_with_mock_broken", _NonMockWithMockBroken()),
            ("non_mock_with_mock_autocommit", _NonMockWithMockAutocommit()),
            ("non_mock_with_mock_tx_status", _NonMockWithMockTxStatus()),
            ("non_mock_int_closed_0", _NonMockIntFlags()),
            ("non_mock_none_info", _NonMockNoneInfo()),
            ("non_mock_empty_info", _NonMockEmptyInfo()),
            ("non_mock_evil_tx_eq_repr", _NonMockEvilTx()),
            ("non_mock_int_tx", _NonMockIntTx()),
            ("non_mock_non_callable_tx", _NonMockNonCallableTx()),
            ("mock_explicit_closed_true", mock_closed_true),
            ("mock_explicit_broken_true", mock_broken_true),
        )

        for mod_name, snap_fn in (
            ("ask_door", ask_door._read_snapshot),
            ("receipt_door", receipt_door._read_snapshot),
        ):
            for label, bad_conn in bad_conns:
                with self.subTest(mod=mod_name, case=label):
                    with self.assertRaises(RuntimeError):
                        with snap_fn(bad_conn):
                            pass

    def test_single_read_transaction_and_cursor_and_mock_spec_compatibility(self):
        class _SingleReadConn:
            def __init__(self):
                self.closed = False
                self.broken = False
                self.autocommit = False
                self.info = types.SimpleNamespace(transaction_status=TransactionStatus.IDLE)
                self.tx_reads = 0
                self.cur_reads = 0
                self.executed: list[str] = []

            @property
            def transaction(self):
                self.tx_reads += 1
                if self.tx_reads > 1:
                    raise AssertionError("conn.transaction must be read once")

                @contextlib.contextmanager
                def _tx():
                    yield

                return _tx

            @property
            def cursor(self):
                self.cur_reads += 1
                if self.cur_reads > 1:
                    raise AssertionError("conn.cursor must be read once")
                executed = self.executed

                @contextlib.contextmanager
                def _cur():
                    class _C:
                        def execute(self, sql, params=None):
                            executed.append(sql)

                    yield _C()

                return _cur

        class _MinimalPlainStub:
            pass

        for mod_name, snap_fn in (
            ("ask_door", ask_door._read_snapshot),
            ("receipt_door", receipt_door._read_snapshot),
        ):
            with self.subTest(mod=mod_name, case="single_read"):
                c = _SingleReadConn()
                with snap_fn(c):
                    pass
                self.assertEqual((c.tx_reads, c.cur_reads), (1, 1))
                self.assertEqual(
                    c.executed,
                    ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"],
                )

            with self.subTest(mod=mod_name, case="minimal_plain_stub"):
                with snap_fn(_MinimalPlainStub()):
                    pass

            with self.subTest(mod=mod_name, case="magic_mock_spec"):
                spec_mock = mock.MagicMock(spec=["cursor"])
                with snap_fn(spec_mock):
                    pass

    def test_p2_1_autocommit_invalid_class_spoof_and_non_callable_cursor_mutants(self):
        """[P2-1] Kills surviving `_read_snapshot` mutants on `autocommit`,
        `_is_mock` / `__class__` spoofing, `TransactionStatus` `__class__`
        spoofing, and non-callable `cursor` with callable `transaction`."""
        class _SpoofMockClass:
            @property
            def __class__(self):
                return mock.NonCallableMock

        class _SpoofMockConn:
            closed = mock.MagicMock()
            broken = False
            autocommit = False
            info = types.SimpleNamespace(transaction_status=TransactionStatus.INTRANS)

            @property
            def __class__(self):
                return mock.NonCallableMock

        class _SpoofTxClass:
            @property
            def __class__(self):
                return TransactionStatus

        class _ConnSpoofTxClass:
            closed = False
            broken = False
            autocommit = False
            info = types.SimpleNamespace(transaction_status=_SpoofTxClass())

        class _ConnCallableTxNonCallableCursor:
            closed = False
            broken = False
            autocommit = False
            info = types.SimpleNamespace(transaction_status=TransactionStatus.IDLE)
            cursor = "not-callable"

            @contextlib.contextmanager
            def transaction(self):
                yield self

        for mod_name, snap_fn in (
            ("ask_door", ask_door._read_snapshot),
            ("receipt_door", receipt_door._read_snapshot),
        ):
            # 1. Invalid `autocommit` on an otherwise valid INTRANS _TxTrackingConn
            for bad_ac in (1, 0, "true", None, mock.MagicMock()):
                with self.subTest(mod=mod_name, bad_autocommit=bad_ac):
                    c = _TxTrackingConn(
                        status=TransactionStatus.INTRANS,
                        autocommit=bad_ac,
                        closed=False,
                        broken=False,
                    )
                    with self.assertRaises(RuntimeError) as ctx:
                        with snap_fn(c):
                            pass
                    self.assertIn("autocommit", str(ctx.exception))

            # 2. @property __class__ -> NonCallableMock spoof on conn & leaf flags
            with self.subTest(mod=mod_name, case="spoof_mock_conn"):
                self.assertFalse(
                    (ask_door if mod_name == "ask_door" else receipt_door)._is_mock(
                        _SpoofMockConn()
                    )
                )
                with self.assertRaises(RuntimeError):
                    with snap_fn(_SpoofMockConn()):
                        pass

            with self.subTest(mod=mod_name, case="spoof_mock_leaf_on_real_mock"):
                real_mock = mock.MagicMock()
                real_mock.closed = _SpoofMockClass()
                with self.assertRaises(RuntimeError):
                    with snap_fn(real_mock):
                        pass

            # 3. @property __class__ -> TransactionStatus spoof
            with self.subTest(mod=mod_name, case="spoof_tx_status_class"):
                with self.assertRaises(RuntimeError):
                    with snap_fn(_ConnSpoofTxClass()):
                        pass

            # 4. Callable transaction + non-callable cursor
            with self.subTest(mod=mod_name, case="callable_tx_non_callable_cursor"):
                with self.assertRaises(RuntimeError):
                    with snap_fn(_ConnCallableTxNonCallableCursor()):
                        pass

    def test_b1a_through_b1e_read_snapshot_fail_closed_witnesses(self):
        """PR #3715 R1 [P1] B1a-B1e: all 10 fail-closed witnesses across BOTH
        `ask_door._read_snapshot` and `receipt_door._read_snapshot`, plus
        spoofed `SHOW transaction_isolation` rows and positive controls."""
        class _PartialAutocommitTrueNoInfo:
            closed = False
            broken = False
            autocommit = True

        class _PartialAutocommitFalseNoInfo:
            closed = False
            broken = False
            autocommit = False

        class _IdleNoAutocommit:
            closed = False
            broken = False
            info = types.SimpleNamespace(transaction_status=TransactionStatus.IDLE)

            @contextlib.contextmanager
            def transaction(self):
                yield self

            @contextlib.contextmanager
            def cursor(self):
                class _C:
                    def execute(self, sql, params=None):
                        pass

                yield _C()

        class _IntransNonCallableCursor:
            closed = False
            broken = False
            autocommit = False
            info = types.SimpleNamespace(transaction_status=TransactionStatus.INTRANS)
            cursor = "not-callable"

        class _SpoofTupleRow(tuple):
            pass

        class _SpoofListRow(list):
            pass

        class _BadLenTuple(tuple):
            def __len__(self) -> int:
                return 1

        class _BadGetItemTuple(tuple):
            def __getitem__(self, idx):
                return "repeatable read"

        def _intrans_conn_returning(row_value):
            class _RowConn:
                closed = False
                broken = False
                autocommit = False
                info = types.SimpleNamespace(transaction_status=TransactionStatus.INTRANS)

                @contextlib.contextmanager
                def cursor(self):
                    class _C:
                        def execute(self, sql, params=None):
                            pass

                        def fetchone(self):
                            return row_value

                    yield _C()

            return _RowConn()

        class _IntransMissingCursor:
            closed = False
            broken = False
            autocommit = False
            info = types.SimpleNamespace(transaction_status=TransactionStatus.INTRANS)

        class _IntransExplodingCursor:
            closed = False
            broken = False
            autocommit = False
            info = types.SimpleNamespace(transaction_status=TransactionStatus.INTRANS)

            @property
            def cursor(self):
                raise AttributeError("boom")

        class _NonMockWithMockInfo:
            closed = False
            broken = False
            autocommit = False
            info = mock.MagicMock()

        # B1e: MagicMock whose .info was explicitly replaced with a non-mock object
        mock_nonmock_empty_info = mock.MagicMock()
        mock_nonmock_empty_info.info = types.SimpleNamespace()

        mock_nonmock_mock_tx = mock.MagicMock()
        mock_nonmock_mock_tx.info = types.SimpleNamespace(
            transaction_status=mock.MagicMock()
        )

        mock_nonmock_bad_tx = mock.MagicMock()
        mock_nonmock_bad_tx.info = types.SimpleNamespace(transaction_status="bad")

        # B1d: MagicMock(spec=...) with IDLE but missing .autocommit
        mock_idle_missing_autocommit = mock.MagicMock(
            spec=["closed", "broken", "info", "transaction", "cursor"]
        )
        mock_idle_missing_autocommit.closed = False
        mock_idle_missing_autocommit.broken = False
        mock_idle_missing_autocommit.info = types.SimpleNamespace(
            transaction_status=TransactionStatus.IDLE
        )

        # B1a/B1b: MagicMock(spec=...) exposing .autocommit without .info
        mock_autocommit_no_info = mock.MagicMock(spec=["cursor", "autocommit"])

        fail_closed_cases = (
            ("B1a_partial_autocommit_true_no_info", _PartialAutocommitTrueNoInfo()),
            ("B1b_partial_autocommit_false_no_info", _PartialAutocommitFalseNoInfo()),
            ("B1ab_mock_autocommit_no_info", mock_autocommit_no_info),
            (
                "B1c_intrans_read_committed",
                _TxTrackingConn(
                    status=TransactionStatus.INTRANS,
                    autocommit=False,
                    isolation="read committed",
                ),
            ),
            (
                "B1c_intrans_read_uncommitted",
                _TxTrackingConn(
                    status=TransactionStatus.INTRANS,
                    autocommit=False,
                    isolation="read uncommitted",
                ),
            ),
            ("B1c_intrans_none_row", _intrans_conn_returning(None)),
            ("B1c_intrans_empty_tuple", _intrans_conn_returning(())),
            ("B1c_intrans_empty_list", _intrans_conn_returning([])),
            (
                "B1c_intrans_spoof_tuple_row",
                _intrans_conn_returning(_SpoofTupleRow(("repeatable read",))),
            ),
            (
                "B1c_intrans_spoof_list_row",
                _intrans_conn_returning(_SpoofListRow(["repeatable read"])),
            ),
            (
                "B1c_intrans_bad_len_tuple",
                _intrans_conn_returning(_BadLenTuple()),
            ),
            (
                "B1c_intrans_bad_getitem_tuple",
                _intrans_conn_returning(_BadGetItemTuple()),
            ),
            (
                "B1c_intrans_str_subclass_isolation",
                _intrans_conn_returning((_PlainStrSub("repeatable read"),)),
            ),
            ("B1c_intrans_non_callable_cursor", _IntransNonCallableCursor()),
            ("B1c_intrans_missing_cursor", _IntransMissingCursor()),
            ("B1c_intrans_exploding_cursor", _IntransExplodingCursor()),
            ("B1d_idle_missing_autocommit", _IdleNoAutocommit()),
            ("B1d_mock_idle_missing_autocommit", mock_idle_missing_autocommit),
            ("B1e_nonmock_with_mock_info", _NonMockWithMockInfo()),
            ("B1e_mock_nonmock_empty_info", mock_nonmock_empty_info),
            ("B1e_mock_nonmock_mock_tx_status", mock_nonmock_mock_tx),
            ("B1e_mock_nonmock_bad_tx_status", mock_nonmock_bad_tx),
        )

        class _MinimalStubNoInfoNoAutocommit:
            pass

        for mod_name, snap_fn in (
            ("ask_door", ask_door._read_snapshot),
            ("receipt_door", receipt_door._read_snapshot),
        ):
            for label, bad_conn in fail_closed_cases:
                with self.subTest(mod=mod_name, case=label):
                    with self.assertRaises(RuntimeError):
                        with snap_fn(bad_conn):
                            pass

            # Positive controls
            for iso_row in (
                ("repeatable read",),
                ("REPEATABLE READ",),
                ("serializable",),
                ("SERIALIZABLE",),
                ["repeatable read"],
            ):
                with self.subTest(mod=mod_name, ok_iso=iso_row):
                    with snap_fn(_intrans_conn_returning(iso_row)):
                        pass

            with self.subTest(mod=mod_name, ok_case="minimal_stub_no_info_no_autocommit"):
                with snap_fn(_MinimalStubNoInfoNoAutocommit()):
                    pass

            with self.subTest(mod=mod_name, ok_case="genuine_magic_mock"):
                with snap_fn(mock.MagicMock()):
                    pass

            with self.subTest(mod=mod_name, ok_case="magic_mock_idle_auto_autocommit"):
                m_idle = mock.MagicMock()
                m_idle.info.transaction_status = TransactionStatus.IDLE
                with snap_fn(m_idle):
                    pass
                m_idle.transaction.assert_called_once()

            with self.subTest(mod=mod_name, ok_case="magic_mock_spec_info_missing_tx"):
                m_spec_info = mock.MagicMock()
                m_spec_info.info = mock.MagicMock(spec=["other"])
                with snap_fn(m_spec_info):
                    pass


# ── 3. #3310 [P1] oncall_roster & record_requests_api operator gate ───────


class Test3310OperatorTenantAndSubclassGate(unittest.TestCase):
    def _operator(
        self,
        *,
        operator_id=OPERATOR_ID,
        tenant_id=TENANT_A,
        handle="ops-seat",
        display_name="Fictional Seat",
        campus="Fictional Campus",
        cls=session.WitnessedOperator,
        raw: bool = False,
    ):
        fields = dict(
            operator_id=operator_id,
            handle=handle,
            display_name=display_name,
            tenant_id=tenant_id,
            campus=campus,
        )
        return cls.model_construct(**fields) if raw else cls(**fields)

    def test_oncall_roster_all_four_routes_reject_forged_or_cross_tenant_operator(self):
        roster_body = oncall_roster.RosterIn(
            primary_ref="duty-desk", primary_endpoint=DIALABLE_ENDPOINT
        )
        fb_body = oncall_roster.ManualFallbackIn(outcome="attempted")
        bad_operators = [
            ("wrong_tenant", self._operator(tenant_id=TENANT_B)),
            ("subclass", self._operator(cls=_WitnessedOperatorSub)),
            ("cross_tenant_str", self._operator(tenant_id=_CrossTenantStr(TENANT_A, TENANT_B), raw=True)),
            ("urn_tenant", self._operator(tenant_id=f"urn:uuid:{TENANT_A}")),
            ("handle_subclass", self._operator(handle=_PlainStrSub("ops-seat"), raw=True)),
            ("plain_object", types.SimpleNamespace(
                operator_id=OPERATOR_ID,
                handle="ops-seat",
                display_name="Fake",
                tenant_id=TENANT_A,
                campus="Fake",
            )),
        ]
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}):
            for label, op in bad_operators:
                for route_name, call in (
                    ("put_roster", lambda o=op: oncall_roster.put_roster(roster_body, operator=o)),
                    ("get_roster", lambda o=op: oncall_roster.get_roster(operator=o)),
                    ("manual_required", lambda o=op: oncall_roster.manual_required(operator=o)),
                    (
                        "record_manual_fallback",
                        lambda o=op: oncall_roster.record_manual_fallback(PAGE_ID, fb_body, operator=o),
                    ),
                ):
                    with self.subTest(label=label, route=route_name):
                        with mock.patch.object(oncall_roster, "_conn") as opened:
                            with self.assertRaises(HTTPException) as ctx:
                                call()
                        self.assertEqual(ctx.exception.status_code, 403)
                        opened.assert_not_called()

    def test_oncall_roster_binds_canonical_tenant_id_when_env_uppercase(self):
        op = self._operator(tenant_id=TENANT_A)
        conn = _TxTrackingConn(
            status=TransactionStatus.IDLE,
            autocommit=True,
            session_tenant=TENANT_A,
        )
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A.upper()}),
            mock.patch.object(oncall_roster, "_conn") as opened,
        ):
            opened.return_value.__enter__.return_value = conn
            out = oncall_roster.get_roster(operator=op)
        self.assertEqual(out, {"revision": None, "primary": None, "backup": None})
        roster_queries = [
            params for sql, params in conn.executed if "spine.oncall_roster" in sql
        ]
        self.assertEqual(roster_queries, [(TENANT_A, TENANT_A)])

    def test_record_requests_api_all_four_routes_and_seat_reject_forged_operator(self):
        ans_body = record_requests_api.AnswerIn(answer_class="proofing_needed")
        pass_body = record_requests_api.PassIn(reason="conflict_of_interest")
        flood_body = record_requests_api.FloodCloseIn(
            answer_all_not_a_record_request=False
        )
        bad_operators = [
            ("wrong_tenant", self._operator(tenant_id=TENANT_B)),
            ("subclass", self._operator(cls=_WitnessedOperatorSub)),
            ("cross_tenant_str", self._operator(tenant_id=_CrossTenantStr(TENANT_A, TENANT_B), raw=True)),
            ("urn_tenant", self._operator(tenant_id=f"urn:uuid:{TENANT_A}")),
            ("handle_subclass", self._operator(handle=_PlainStrSub("ops-seat"), raw=True)),
        ]
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}):
            for label, op in bad_operators:
                with self.subTest(label=label, route="_seat"):
                    with mock.patch.object(record_requests_api.rr, "shield_role") as sr:
                        with self.assertRaises(HTTPException) as ctx:
                            record_requests_api._seat(mock.MagicMock(), op)
                    self.assertEqual(ctx.exception.status_code, 403)
                    sr.assert_not_called()

                for route_name, call in (
                    ("read_requests", lambda o=op: record_requests_api.read_requests(operator=o)),
                    (
                        "answer_request",
                        lambda o=op: record_requests_api.answer_request(REQ_ID, ans_body, operator=o),
                    ),
                    (
                        "pass_request",
                        lambda o=op: record_requests_api.pass_request(REQ_ID, pass_body, operator=o),
                    ),
                    (
                        "close_flood",
                        lambda o=op: record_requests_api.close_flood(FLOOD_ID, flood_body, operator=o),
                    ),
                ):
                    with self.subTest(label=label, route=route_name):
                        with (
                            mock.patch.object(record_requests_api, "_conn") as opened,
                            mock.patch.object(record_requests_api.access, "seal") as sealed,
                        ):
                            with self.assertRaises(HTTPException) as ctx:
                                call()
                        self.assertEqual(ctx.exception.status_code, 403)
                        opened.assert_not_called()
                        sealed.assert_not_called()

    def test_record_requests_api_binds_canonical_tenant_into_domain_and_seal(self):
        op = self._operator(tenant_id=TENANT_A)
        fake_conn = mock.MagicMock()
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A.upper()}),
            mock.patch.object(record_requests_api, "_conn") as opened,
            mock.patch.object(
                record_requests_api.rr, "shield_role", return_value="shield_officer"
            ) as sr,
            mock.patch.object(
                record_requests_api.rr,
                "list_requests",
                return_value={"requests": [], "flood": None},
            ) as listed,
            mock.patch.object(record_requests_api.access, "seal") as sealed,
        ):
            opened.return_value.__enter__.return_value = fake_conn
            out = record_requests_api.read_requests(operator=op)
        self.assertEqual(out["requests"], [])
        sr.assert_called_once_with(fake_conn, tenant_id=TENANT_A, handle=op.handle)
        listed.assert_called_once_with(fake_conn, tenant_id=TENANT_A, seat=op.handle)
        self.assertEqual(sealed.call_args.kwargs["tenant_id"], TENANT_A)
        # [P1-1] seal receives a brand-new clean WitnessedOperator snapshot
        sealed_seat = sealed.call_args.kwargs["seat"]
        self.assertIs(type(sealed_seat), session.WitnessedOperator)
        self.assertIsNot(sealed_seat, op)
        self.assertEqual(sealed_seat, op)

    def test_p1_1_private_attributes_poisoning_handle_and_single_line_fields(self):
        """[P1-1] Defeats `__private_attributes__` descriptor injection,
        non-None `__pydantic_private__`, non-`_HANDLE` handles, and invalid
        single-line `display_name`/`campus` across all routes."""
        roster_body = oncall_roster.RosterIn(
            primary_ref="duty-desk", primary_endpoint=DIALABLE_ENDPOINT
        )
        fb_body = oncall_roster.ManualFallbackIn(outcome="attempted")
        ans_body = record_requests_api.AnswerIn(answer_class="proofing_needed")
        pass_body = record_requests_api.PassIn(reason="conflict_of_interest")
        flood_body = record_requests_api.FloodCloseIn(
            answer_all_not_a_record_request=False
        )

        class _FlipDescriptor:
            def __init__(self):
                self.reads = 0

            def __get__(self, obj, objtype=None):
                self.reads += 1
                return "ops-seat" if self.reads == 1 else "forged-admin"

        priv_attr_op = session.WitnessedOperator.model_construct(
            operator_id=OPERATOR_ID,
            display_name="Fictional Seat",
            tenant_id=TENANT_A,
            campus="Fictional Campus",
        )
        priv_attr_op.__dict__["__private_attributes__"] = {"handle": _FlipDescriptor()}

        pydantic_priv_op = self._operator()
        pydantic_priv_op.__pydantic_private__ = {"handle": "forged-admin"}

        sentinel = "forged-op-id-sentinel-value"
        bad_operators = [
            ("private_attributes_flip", priv_attr_op),
            ("pydantic_private_non_none", pydantic_priv_op),
            ("non_uuid_op_id", self._operator(operator_id=sentinel)),
            ("uuid_obj_op_id", self._operator(operator_id=uuid.UUID(OPERATOR_ID), raw=True)),
            ("urn_op_id", self._operator(operator_id=f"urn:uuid:{OPERATOR_ID}")),
            ("sub_op_id", self._operator(operator_id=_PlainStrSub(OPERATOR_ID), raw=True)),
            ("sub_display_name", self._operator(display_name=_PlainStrSub("Fictional Seat"), raw=True)),
            ("surrogate_display_name", self._operator(display_name="Seat \udc80", raw=True)),
            ("blank_display_name", self._operator(display_name="   ", raw=True)),
            ("zwsp_display_name", self._operator(display_name="\u200b", raw=True)),
            ("bidi_display_name", self._operator(display_name="Seat\u202eAdmin", raw=True)),
            ("newline_display_name", self._operator(display_name="Seat\nEvil", raw=True)),
            ("sub_campus", self._operator(campus=_PlainStrSub("Fictional Campus"), raw=True)),
            ("surrogate_campus", self._operator(campus="Campus \udc80", raw=True)),
            ("blank_campus", self._operator(campus="", raw=True)),
            ("bidi_campus", self._operator(campus="Campus\u202eX", raw=True)),
            ("empty_handle", self._operator(handle="", raw=True)),
            ("space_handle", self._operator(handle="ops seat", raw=True)),
            ("overlong_handle", self._operator(handle="a" * 65, raw=True)),
            ("non_ascii_handle", self._operator(handle="ops-\u00e9", raw=True)),
            ("newline_handle", self._operator(handle="ops-seat\n", raw=True)),
            ("zwsp_handle", self._operator(handle="\u200b", raw=True)),
            ("nul_handle", self._operator(handle="ops\x00seat", raw=True)),
            ("surrogate_handle", self._operator(handle="ops\udc80seat", raw=True)),
        ]
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}):
            for label, op in bad_operators:
                for route_name, call in (
                    ("put_roster", lambda o=op: oncall_roster.put_roster(roster_body, operator=o)),
                    ("get_roster", lambda o=op: oncall_roster.get_roster(operator=o)),
                    ("manual_required", lambda o=op: oncall_roster.manual_required(operator=o)),
                    (
                        "record_manual_fallback",
                        lambda o=op: oncall_roster.record_manual_fallback(PAGE_ID, fb_body, operator=o),
                    ),
                ):
                    with self.subTest(label=label, route=route_name):
                        with mock.patch.object(oncall_roster, "_conn") as opened:
                            with self.assertRaises(HTTPException) as ctx:
                                call()
                        self.assertEqual(ctx.exception.status_code, 403)
                        self.assertNotIn(sentinel, str(ctx.exception.detail))
                        self.assertIsNone(ctx.exception.__cause__)
                        opened.assert_not_called()

                with self.subTest(label=label, route="_seat"):
                    with mock.patch.object(record_requests_api.rr, "shield_role") as sr:
                        with self.assertRaises(HTTPException) as ctx:
                            record_requests_api._seat(mock.MagicMock(), op)
                    self.assertEqual(ctx.exception.status_code, 403)
                    self.assertNotIn(sentinel, str(ctx.exception.detail))
                    self.assertIsNone(ctx.exception.__cause__)
                    sr.assert_not_called()

                for route_name, call in (
                    ("read_requests", lambda o=op: record_requests_api.read_requests(operator=o)),
                    (
                        "answer_request",
                        lambda o=op: record_requests_api.answer_request(REQ_ID, ans_body, operator=o),
                    ),
                    (
                        "pass_request",
                        lambda o=op: record_requests_api.pass_request(REQ_ID, pass_body, operator=o),
                    ),
                    (
                        "close_flood",
                        lambda o=op: record_requests_api.close_flood(FLOOD_ID, flood_body, operator=o),
                    ),
                ):
                    with self.subTest(label=label, route=route_name):
                        with (
                            mock.patch.object(record_requests_api, "_conn") as opened,
                            mock.patch.object(record_requests_api.access, "seal") as sealed,
                        ):
                            with self.assertRaises(HTTPException) as ctx:
                                call()
                        self.assertEqual(ctx.exception.status_code, 403)
                        self.assertNotIn(sentinel, str(ctx.exception.detail))
                        self.assertIsNone(ctx.exception.__cause__)
                        opened.assert_not_called()
                        sealed.assert_not_called()

    def test_p1_1_clean_operator_snapshot_immune_to_mid_route_mutation(self):
        """[P1-1] Mutating the caller's `operator` after `_require_campus_operator`
        never affects downstream `set_by`, `actor_ref`, `seat`, `seal`, or response."""
        op = self._operator(handle="ops-seat")
        roster_body = oncall_roster.RosterIn(
            primary_ref="duty-desk", primary_endpoint=DIALABLE_ENDPOINT
        )

        # Mutate op.handle inside _conn() to prove put_roster uses clean_operator.handle
        def _mutating_fetchone(sql, _params):
            if "SELECT synthetic" in sql:
                op.handle = "mutated-attacker"
                return (True,)
            if "coalesce(max" in sql:
                return (1,)
            if "o.handle = %(primary)s" in sql:  # the seat can be paged
                return (True,)
            return None

        conn = _TxTrackingConn(
            status=TransactionStatus.IDLE,
            autocommit=True,
            session_tenant=TENANT_A,
            fetchone_map=_mutating_fetchone,
        )
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
            mock.patch.object(oncall_roster, "_conn") as opened,
        ):
            opened.return_value.__enter__.return_value = conn
            oncall_roster.put_roster(roster_body, operator=op)
        inserts = [
            params for sql, params in conn.executed if "INSERT INTO spine.oncall_roster" in sql
        ]
        self.assertEqual(len(inserts), 1)
        self.assertEqual(inserts[0][-1], "ops-seat")

        # Mutate op.handle inside rr.shield_role to prove record_requests_api uses clean_operator
        op2 = self._operator(handle="shield-one")

        def _mutating_role(_c, *, tenant_id, handle):
            op2.handle = "mutated-attacker"
            return "shield_officer"

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
            mock.patch.object(record_requests_api, "_conn") as opened,
            mock.patch.object(record_requests_api.rr, "shield_role", side_effect=_mutating_role),
            mock.patch.object(record_requests_api.rr, "answer") as answered,
        ):
            opened.return_value.__enter__.return_value = mock.MagicMock()
            out = record_requests_api.answer_request(
                REQ_ID,
                record_requests_api.AnswerIn(answer_class="proofing_needed"),
                operator=op2,
            )
        self.assertEqual(answered.call_args.kwargs["seat"], "shield-one")
        self.assertEqual(out["answered_by"], "shield-one")

    def test_operator_gate_rejects_hollow_partial_and_tampered_pydantic_extra(self):
        roster_body = oncall_roster.RosterIn(
            primary_ref="duty-desk", primary_endpoint=DIALABLE_ENDPOINT
        )
        fb_body = oncall_roster.ManualFallbackIn(outcome="attempted")
        ans_body = record_requests_api.AnswerIn(answer_class="proofing_needed")
        pass_body = record_requests_api.PassIn(reason="conflict_of_interest")
        flood_body = record_requests_api.FloodCloseIn(
            answer_all_not_a_record_request=False
        )

        class _FlipExtra(dict):
            def __init__(self):
                super().__init__(handle="ops-seat")
                self._reads = 0

            def __bool__(self) -> bool:
                return False

            def __eq__(self, other: object) -> bool:
                return other is None

            def __getitem__(self, key):
                self._reads += 1
                if key == "handle" and self._reads > 1:
                    return "forged-admin"
                return super().__getitem__(key)

        hollow = object.__new__(session.WitnessedOperator)
        corrupted = self._operator()
        corrupted.__pydantic_extra__ = 123
        partial = session.WitnessedOperator.model_construct(tenant_id=TENANT_A)
        flip_op = session.WitnessedOperator.model_construct(
            operator_id=OPERATOR_ID,
            display_name="Fictional Seat",
            tenant_id=TENANT_A,
            campus="Fictional Campus",
        )
        flip_op.__pydantic_extra__ = _FlipExtra()

        bad_operators = (
            ("hollow_new", hollow),
            ("corrupted_extra_123", corrupted),
            ("partial_model_construct", partial),
            ("flip_extra_dict", flip_op),
        )
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}):
            for label, op in bad_operators:
                for route_name, call in (
                    ("put_roster", lambda o=op: oncall_roster.put_roster(roster_body, operator=o)),
                    ("get_roster", lambda o=op: oncall_roster.get_roster(operator=o)),
                    ("manual_required", lambda o=op: oncall_roster.manual_required(operator=o)),
                    (
                        "record_manual_fallback",
                        lambda o=op: oncall_roster.record_manual_fallback(PAGE_ID, fb_body, operator=o),
                    ),
                ):
                    with self.subTest(label=label, route=route_name):
                        with mock.patch.object(oncall_roster, "_conn") as opened:
                            with self.assertRaises(HTTPException) as ctx:
                                call()
                        self.assertEqual(ctx.exception.status_code, 403)
                        opened.assert_not_called()

                with self.subTest(label=label, route="_seat"):
                    with mock.patch.object(record_requests_api.rr, "shield_role") as sr:
                        with self.assertRaises(HTTPException) as ctx:
                            record_requests_api._seat(mock.MagicMock(), op)
                    self.assertEqual(ctx.exception.status_code, 403)
                    sr.assert_not_called()

                for route_name, call in (
                    ("read_requests", lambda o=op: record_requests_api.read_requests(operator=o)),
                    (
                        "answer_request",
                        lambda o=op: record_requests_api.answer_request(REQ_ID, ans_body, operator=o),
                    ),
                    (
                        "pass_request",
                        lambda o=op: record_requests_api.pass_request(REQ_ID, pass_body, operator=o),
                    ),
                    (
                        "close_flood",
                        lambda o=op: record_requests_api.close_flood(FLOOD_ID, flood_body, operator=o),
                    ),
                ):
                    with self.subTest(label=label, route=route_name):
                        with (
                            mock.patch.object(record_requests_api, "_conn") as opened,
                            mock.patch.object(record_requests_api.access, "seal") as sealed,
                        ):
                            with self.assertRaises(HTTPException) as ctx:
                                call()
                        self.assertEqual(ctx.exception.status_code, 403)
                        opened.assert_not_called()
                        sealed.assert_not_called()

    def test_seat_and_operator_gate_reject_hostile_repr_non_str_tenant_with_403(self):
        valid_op = self._operator()
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}):
            with mock.patch.object(record_requests_api.rr, "shield_role") as sr:
                with self.assertRaises(HTTPException) as ctx:
                    record_requests_api._seat(
                        mock.MagicMock(), valid_op, tenant_id=_HostileRepr()
                    )
            self.assertEqual(ctx.exception.status_code, 403)
            sr.assert_not_called()

        for label, bad_env in (
            ("hostile_repr_env", _HostileRepr()),
            ("str_sub_env", _PlainStrSub(TENANT_A)),
            ("missing_env", None),
        ):
            for mod_name, fn in (
                ("oncall_roster", oncall_roster._require_campus_operator),
                ("record_requests_api", record_requests_api._require_campus_operator),
            ):
                with self.subTest(case=label, mod=mod_name):
                    with mock.patch.object(os.environ, "get", return_value=bad_env):
                        with self.assertRaises(HTTPException) as ctx:
                            fn(valid_op)
                    self.assertEqual(ctx.exception.status_code, 403)

    def test_p1_1_r2_non_fictional_email_handles_shared_priv_attrs_subclass_and_seat_mismatch(self):
        """[P1-1] & [P2-1] Non-fictional email-shaped `operator.handle` fails
        closed with HTTP 403 BEFORE `_conn()` (never HTTP 500 `access.Refused`);
        fictional `op@example.edu` passes; subclass sharing `__private_attributes__`
        by identity is still rejected; `_seat` rejects mismatched `tenant_id`."""
        roster_body = oncall_roster.RosterIn(
            primary_ref="duty-desk", primary_endpoint=DIALABLE_ENDPOINT
        )
        fb_body = oncall_roster.ManualFallbackIn(outcome="attempted")
        ans_body = record_requests_api.AnswerIn(answer_class="proofing_needed")
        pass_body = record_requests_api.PassIn(reason="conflict_of_interest")
        flood_body = record_requests_api.FloodCloseIn(
            answer_all_not_a_record_request=False
        )

        class _SharedPrivAttrsSub(session.WitnessedOperator):
            pass

        _SharedPrivAttrsSub.__private_attributes__ = (
            session.WitnessedOperator.__private_attributes__
        )

        non_fictional_emails = (
            ("email_campus_test", "op@" + "campus.test"),
            ("email_school_edu", "ops@" + "school.edu"),
            ("email_notexample_edu", "op@" + "notexample.edu"),
        )
        bad_ops = [
            (label, self._operator(handle=handle))
            for label, handle in non_fictional_emails
        ]
        bad_ops.append(
            ("shared_priv_attrs_sub", self._operator(cls=_SharedPrivAttrsSub))
        )
        self.assertIs(
            _SharedPrivAttrsSub.__private_attributes__,
            session.WitnessedOperator.__private_attributes__,
        )

        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}):
            for label, op in bad_ops:
                for route_name, call in (
                    ("put_roster", lambda o=op: oncall_roster.put_roster(roster_body, operator=o)),
                    ("get_roster", lambda o=op: oncall_roster.get_roster(operator=o)),
                    ("manual_required", lambda o=op: oncall_roster.manual_required(operator=o)),
                    (
                        "record_manual_fallback",
                        lambda o=op: oncall_roster.record_manual_fallback(PAGE_ID, fb_body, operator=o),
                    ),
                ):
                    with self.subTest(label=label, route=route_name):
                        with mock.patch.object(oncall_roster, "_conn") as opened:
                            with self.assertRaises(HTTPException) as ctx:
                                call()
                        self.assertEqual(ctx.exception.status_code, 403)
                        opened.assert_not_called()

                with self.subTest(label=label, route="_seat"):
                    with mock.patch.object(record_requests_api.rr, "shield_role") as sr:
                        with self.assertRaises(HTTPException) as ctx:
                            record_requests_api._seat(mock.MagicMock(), op)
                    self.assertEqual(ctx.exception.status_code, 403)
                    sr.assert_not_called()

                for route_name, call in (
                    ("read_requests", lambda o=op: record_requests_api.read_requests(operator=o)),
                    (
                        "answer_request",
                        lambda o=op: record_requests_api.answer_request(REQ_ID, ans_body, operator=o),
                    ),
                    (
                        "pass_request",
                        lambda o=op: record_requests_api.pass_request(REQ_ID, pass_body, operator=o),
                    ),
                    (
                        "close_flood",
                        lambda o=op: record_requests_api.close_flood(FLOOD_ID, flood_body, operator=o),
                    ),
                ):
                    with self.subTest(label=label, route=route_name):
                        with (
                            mock.patch.object(record_requests_api, "_conn") as opened,
                            mock.patch.object(record_requests_api.access, "seal") as sealed,
                        ):
                            with self.assertRaises(HTTPException) as ctx:
                                call()
                        self.assertEqual(ctx.exception.status_code, 403)
                        opened.assert_not_called()
                        sealed.assert_not_called()

            # Positive control: fictional email handle `op@example.edu` passes cleanly
            fictional_email_op = self._operator(handle="op@example.edu")
            t_roster, clean_roster = oncall_roster._require_campus_operator(fictional_email_op)
            t_rr, clean_rr = record_requests_api._require_campus_operator(fictional_email_op)
            self.assertEqual((t_roster, clean_roster.handle), (TENANT_A, "op@example.edu"))
            self.assertEqual((t_rr, clean_rr.handle), (TENANT_A, "op@example.edu"))

            # [P2-1] `_seat(conn, valid_op, tenant_id=TENANT_B)` rejects mismatched tenant_id
            valid_op = self._operator()
            with mock.patch.object(record_requests_api.rr, "shield_role") as sr:
                with self.assertRaises(HTTPException) as ctx:
                    record_requests_api._seat(
                        mock.MagicMock(), valid_op, tenant_id=TENANT_B
                    )
            self.assertEqual(ctx.exception.status_code, 403)
            sr.assert_not_called()


# ── 4. #3308 [P1] ask_door malformed Host + base_url + snapshot ask_read ──


class Test3308AskDoorHostGuardAndSnapshot(unittest.TestCase):
    @staticmethod
    def _make_post_request(body: bytes, *, host: bytes | None, scheme: str = "https") -> Request:
        headers = [(b"content-type", b"application/x-www-form-urlencoded")]
        if host is not None:
            headers.append((b"host", host))
        scope = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": scheme,
            "path": "/ask",
            "raw_path": b"/ask",
            "query_string": b"",
            "headers": headers,
            "server": ("127.0.0.1", 8000),
        }
        sent = False

        async def receive():
            nonlocal sent
            if not sent:
                sent = True
                return {"type": "http.request", "body": body, "more_body": False}
            return {"type": "http.request", "body": b"", "more_body": False}

        return Request(scope, receive)

    def test_ask_file_malformed_host_preserves_911_and_deflection_without_500(self):
        fake_token = "A" * 43
        for bad_host in (
            b"[bad",
            b"campus.example.edu:99999",
            b"campus.example.edu:abc",
            b"foo<bar>",
            b'foo"bar',
            b"foo|bar",
            b"foo^bar",
            b"foo`bar",
            b"foo{bar}",
        ):
            with self.subTest(host=bad_host, configured=False):
                req = self._make_post_request(
                    b"words=There+is+smoke+and+fire+in+the+hall.",
                    host=bad_host,
                )
                with (
                    mock.patch.dict(
                        os.environ,
                        {"SPINE_TENANT_ID": TENANT_A, "SPINE_PAGE_BASE_URL": ""},
                    ),
                    mock.patch.object(ask_door, "_conn"),
                    mock.patch.object(
                        ask_door.record_requests, "fictional", return_value=True
                    ),
                    mock.patch.object(
                        ask_door.record_requests,
                        "file_request",
                        return_value=(fake_token, str(REQ_ID)),
                    ),
                ):
                    resp = asyncio.run(ask_door.ask_file(req))
                text = resp.body.decode("utf-8")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("911", text)
                self.assertIn(receipt_door.DEFLECTION_HEADING, text)
                self.assertIn(f'<a href="/ask/{fake_token}">/ask/{fake_token}</a>', text)
                self.assertNotIn("127.0.0.1", text)

            with self.subTest(host=bad_host, configured=True):
                req = self._make_post_request(
                    b"words=What+does+the+campus+hold+about+me%3F",
                    host=bad_host,
                )
                with (
                    mock.patch.dict(
                        os.environ,
                        {
                            "SPINE_TENANT_ID": TENANT_A,
                            "SPINE_PAGE_BASE_URL": "https://campus.example.edu/",
                        },
                    ),
                    mock.patch.object(ask_door, "_conn"),
                    mock.patch.object(
                        ask_door.record_requests, "fictional", return_value=True
                    ),
                    mock.patch.object(
                        ask_door.record_requests,
                        "file_request",
                        return_value=(fake_token, str(REQ_ID)),
                    ),
                ):
                    resp = asyncio.run(ask_door.ask_file(req))
                text = resp.body.decode("utf-8")
                self.assertEqual(resp.status_code, 200)
                self.assertIn(
                    f'<a href="/ask/{fake_token}">https://campus.example.edu/ask/{fake_token}</a>',
                    text,
                )

    def test_ask_file_survives_request_base_url_value_error(self):
        fake_token = "B" * 43
        req = self._make_post_request(
            b"words=There+is+smoke+and+fire+in+the+hall.",
            host=b"campus.example.edu",
        )
        with (
            mock.patch.dict(
                os.environ,
                {"SPINE_TENANT_ID": TENANT_A, "SPINE_PAGE_BASE_URL": ""},
            ),
            mock.patch.object(
                Request,
                "base_url",
                new_callable=mock.PropertyMock,
                side_effect=ValueError("Port out of range 0-65535"),
            ),
            mock.patch.object(ask_door, "_conn"),
            mock.patch.object(ask_door.record_requests, "fictional", return_value=True),
            mock.patch.object(
                ask_door.record_requests,
                "file_request",
                return_value=(fake_token, str(REQ_ID)),
            ),
        ):
            resp = asyncio.run(ask_door.ask_file(req))
        text = resp.body.decode("utf-8")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("911", text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, text)
        self.assertIn(f'<a href="/ask/{fake_token}">/ask/{fake_token}</a>', text)

    def test_p1_3_precached_base_url_and_flipping_scope_defeated(self):
        """[P1-3] Pre-cached `request._base_url` or flipping `request.scope`
        diverging from `(scheme, hosts[0])` falls back to `_configured_base_url()`."""
        fake_token = "G" * 43

        # 1. Pre-cached _base_url with foreign host
        req_evil_host = self._make_post_request(
            b"words=There+is+smoke+and+fire+in+the+hall.",
            host=b"campus.example.edu",
            scheme="https",
        )
        req_evil_host._base_url = URL("https://evil.example.com/")
        with (
            mock.patch.dict(
                os.environ,
                {"SPINE_TENANT_ID": TENANT_A, "SPINE_PAGE_BASE_URL": ""},
            ),
            mock.patch.object(ask_door, "_conn"),
            mock.patch.object(ask_door.record_requests, "fictional", return_value=True),
            mock.patch.object(
                ask_door.record_requests,
                "file_request",
                return_value=(fake_token, str(REQ_ID)),
            ),
        ):
            resp = asyncio.run(ask_door.ask_file(req_evil_host))
        text = resp.body.decode("utf-8")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("911", text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, text)
        self.assertNotIn("evil.example.com", text)
        self.assertIn(f'<a href="/ask/{fake_token}">/ask/{fake_token}</a>', text)

        # 2. Pre-cached _base_url with downgraded scheme (http vs scope https)
        req_wrong_scheme = self._make_post_request(
            b"words=Hello", host=b"campus.example.edu", scheme="https"
        )
        req_wrong_scheme._base_url = URL("http://campus.example.edu/")
        with mock.patch.dict(
            os.environ, {"SPINE_PAGE_BASE_URL": "https://configured.example.edu/"}
        ):
            self.assertEqual(
                ask_door._request_base_url(req_wrong_scheme),
                "https://configured.example.edu",
            )

        # 3. Flipping request.scope across reads
        class _FlippingScopeRequest:
            def __init__(self):
                self.reads = 0

            @property
            def scope(self):
                self.reads += 1
                host = b"campus.example.edu" if self.reads == 1 else b"evil.example.com"
                return {
                    "type": "http",
                    "scheme": "https",
                    "headers": [(b"host", host)],
                    "root_path": "",
                }

            @property
            def base_url(self):
                return "https://evil.example.com/"

        with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
            self.assertEqual(ask_door._request_base_url(_FlippingScopeRequest()), "")

        # 4. Hostile request.scope raising RuntimeError
        class _ExplodingScopeRequest:
            @property
            def scope(self):
                raise RuntimeError("boom")

        with mock.patch.dict(
            os.environ, {"SPINE_PAGE_BASE_URL": "https://campus.example.edu/"}
        ):
            self.assertEqual(
                ask_door._request_base_url(_ExplodingScopeRequest()),
                "https://campus.example.edu",
            )

    def test_p2_1_configured_base_url_and_rp_reject_uppercase_scheme_cf_bidi_and_double_slash(self):
        """[P2-1] `_validate_base_url`, `_configured_base_url`, and `rp` reject
        uppercase schemes (`HTTPS://`), `//` in path, `FORBIDDEN_SINGLE_LINE_CHARS_RE`
        (bidi overrides/isolates, controls, surrogates), and Unicode `Cf` invisibles."""
        fake_token = "E" * 43
        req = self._make_post_request(
            b"words=There+is+smoke+and+fire+in+the+hall.",
            host=b"[bad",
        )
        with (
            mock.patch.dict(
                os.environ,
                {
                    "SPINE_TENANT_ID": TENANT_A,
                    "SPINE_PAGE_BASE_URL": "https://campus.example.edu/\udc80",
                },
            ),
            mock.patch.object(ask_door, "_conn"),
            mock.patch.object(ask_door.record_requests, "fictional", return_value=True),
            mock.patch.object(
                ask_door.record_requests,
                "file_request",
                return_value=(fake_token, str(REQ_ID)),
            ),
        ):
            resp = asyncio.run(ask_door.ask_file(req))
        text = resp.body.decode("utf-8")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("911", text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, text)
        self.assertIn(f'<a href="/ask/{fake_token}">/ask/{fake_token}</a>', text)

        bad_env_values = (
            ("uppercase_HTTPS", "HTTPS://campus.example.edu"),
            ("uppercase_HTTP", "HTTP://campus.example.edu"),
            ("mixed_HttpS", "HttpS://campus.example.edu"),
            ("double_slash_root", "https://campus.example.edu//evil"),
            ("double_slash_mid", "https://campus.example.edu/a//b"),
            ("double_slash_trailing", "https://campus.example.edu//"),
            ("bidi_rlo_202e", "https://campus.example.edu/\u202e"),
            ("bidi_lre_202a", "https://campus.example.edu/\u202a"),
            ("bidi_lri_2066", "https://campus.example.edu/\u2066"),
            ("cf_zwsp_200b", "https://campus.example.edu/\u200b"),
            ("cf_zwnj_200c", "https://campus.example.edu/\u200c"),
            ("cf_zwj_200d", "https://campus.example.edu/\u200d"),
            ("cf_lrm_200e", "https://campus.example.edu/\u200e"),
            ("cf_bom_feff", "\ufeffhttps://campus.example.edu"),
            ("cf_soft_hyphen_00ad", "https://campus.example.edu/\u00ad"),
            ("lone_surrogate_dc80", "https://campus.example.edu/\udc80"),
            ("lone_surrogate_dcff", "https://campus.example.edu/\udcff"),
            ("backslash_host", "https://campus.example.edu\\evil"),
            ("backslash_path", "https://campus.example.edu/a\\b"),
            ("leading_tab", "\thttps://campus.example.edu"),
            ("trailing_crlf", "https://campus.example.edu\r\n"),
            ("leading_vt", "\x0bhttps://campus.example.edu"),
            ("leading_ff", "\x0chttps://campus.example.edu"),
            ("c0_soh", "https://campus.example.edu/\x01"),
            ("c0_us", "https://campus.example.edu/\x1f"),
            ("del_7f", "https://campus.example.edu/\x7f"),
            ("c1_nel_85", "\x85https://campus.example.edu"),
            ("c1_9f", "https://campus.example.edu/\x9f"),
            ("line_sep_2028", "\u2028https://campus.example.edu"),
            ("para_sep_2029", "https://campus.example.edu\u2029"),
            ("nbsp_00a0", "\u00a0https://campus.example.edu"),
            ("ideographic_space", "https://campus.example.edu\u3000"),
            ("internal_space", "https://campus.example.edu/a b"),
        )
        for label, bad_val in bad_env_values:
            with self.subTest(case=label):
                with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": bad_val}):
                    self.assertEqual(ask_door._configured_base_url(), "")

        for label, bad_raw in (
            ("str_subclass", _PlainStrSub("https://campus.example.edu")),
            ("c0_nul", "https://campus.example.edu/\x00"),
        ):
            with self.subTest(case=label):
                with mock.patch.object(os.environ, "get", return_value=bad_raw):
                    self.assertEqual(ask_door._configured_base_url(), "")

        # Bad `app_root_path` / `root_path` values with //, bidi, Cf
        for label, bad_rp in (
            ("rp_double_slash_lead", "//evil.example.com"),
            ("rp_double_slash_mid", "/a//b"),
            ("rp_bidi_rlo", "/sub\u202e"),
            ("rp_cf_zwsp", "/sub\u200b"),
            ("rp_cf_bom", "/sub\ufeff"),
        ):
            with self.subTest(rp_case=label):
                r = Request({
                    "type": "http",
                    "asgi": {"version": "3.0"},
                    "http_version": "1.1",
                    "method": "POST",
                    "scheme": "https",
                    "path": "/ask",
                    "raw_path": b"/ask",
                    "query_string": b"",
                    "headers": [(b"host", b"campus.example.edu")],
                    "server": ("127.0.0.1", 8000),
                    "app_root_path": bad_rp,
                })
                with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
                    self.assertEqual(ask_door._request_base_url(r), "")

        # Positive controls
        with mock.patch.dict(
            os.environ, {"SPINE_PAGE_BASE_URL": "  https://campus.example.edu/  "}
        ):
            self.assertEqual(
                ask_door._configured_base_url(), "https://campus.example.edu"
            )
        with mock.patch.dict(
            os.environ, {"SPINE_PAGE_BASE_URL": "https://campus.example.edu:8443/sub/"}
        ):
            self.assertEqual(
                ask_door._configured_base_url(), "https://campus.example.edu:8443/sub"
            )
        with mock.patch.dict(
            os.environ, {"SPINE_PAGE_BASE_URL": "http://campus.example.edu"}
        ):
            self.assertEqual(
                ask_door._configured_base_url(), "http://campus.example.edu"
            )

    def test_request_base_url_defends_against_missing_nonlowercase_malformed_and_subclass_headers(self):
        class _SpoofMeta(type):
            def __eq__(cls, other: object) -> bool:
                return True

            __hash__ = type.__hash__

        class _EvilKeyBytes(bytes, metaclass=_SpoofMeta):
            def lower(self) -> bytes:
                return b"x-ignored"

        class _EvilValBytes(bytes, metaclass=_SpoofMeta):
            def decode(self, encoding="utf-8", errors="strict") -> str:
                return "campus.example.edu"

        def _req_with_headers(raw_headers) -> Request:
            scope = {
                "type": "http",
                "asgi": {"version": "3.0"},
                "http_version": "1.1",
                "method": "POST",
                "scheme": "https",
                "path": "/ask",
                "raw_path": b"/ask",
                "query_string": b"",
                "headers": raw_headers,
                "server": ("127.0.0.1", 8000),
            }
            return Request(scope)

        fallback_cases = (
            ("missing_host", []),
            ("uppercase_HOST", [(b"HOST", b"campus.example.edu")]),
            ("mixed_Host", [(b"Host", b"campus.example.edu")]),
            ("duplicate_host", [(b"host", b"a.example.edu"), (b"host", b"b.example.edu")]),
            ("evil_key_bytes", [(_EvilKeyBytes(b"host"), b"[bad")]),
            ("evil_val_bytes", [(b"host", _EvilValBytes(b"[bad"))]),
            ("non_iterable_headers", 123),
            ("short_tuple", [(b"host",)]),
            ("long_tuple", [(b"host", b"a.example.edu", b"extra")]),
            ("str_header_pair", [("host", "campus.example.edu")]),
            ("bare_str_headers", "host"),
            ("one_shot_iter", iter([(b"host", b"campus.example.edu")])),
        )
        for label, hdrs in fallback_cases:
            with self.subTest(case=label, configured=False):
                with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
                    got = ask_door._request_base_url(_req_with_headers(hdrs))
                self.assertEqual(got, "")
                self.assertNotIn("127.0.0.1", got)

            with self.subTest(case=label, configured=True):
                with mock.patch.dict(
                    os.environ, {"SPINE_PAGE_BASE_URL": "https://campus.example.edu/"}
                ):
                    got = ask_door._request_base_url(_req_with_headers(hdrs))
                self.assertEqual(got, "https://campus.example.edu")

        valid_req = _req_with_headers([(b"host", b"campus.example.edu")])
        with (
            mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}),
            mock.patch.object(
                Request,
                "base_url",
                new_callable=mock.PropertyMock,
                side_effect=TypeError("bad scope"),
            ),
        ):
            self.assertEqual(ask_door._request_base_url(valid_req), "")
        with (
            mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}),
            mock.patch.object(
                Request,
                "base_url",
                new_callable=mock.PropertyMock,
                return_value="https://campus.example.edu/\udc80",
            ),
        ):
            self.assertEqual(ask_door._request_base_url(valid_req), "")

        js_req = Request({
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": "javascript",
            "path": "/ask",
            "raw_path": b"/ask",
            "query_string": b"",
            "headers": [(b"host", b"campus.example.edu")],
            "server": ("127.0.0.1", 8000),
        })
        with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
            self.assertEqual(ask_door._request_base_url(js_req), "")

        with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
            self.assertEqual(
                ask_door._request_base_url(valid_req), "https://campus.example.edu"
            )

    def test_ask_file_and_request_base_url_defend_against_bad_app_root_path_and_scheme_smuggling(self):
        fake_token = "F" * 43
        for bad_arp in (None, 123):
            with self.subTest(app_root_path=bad_arp):
                scope = {
                    "type": "http",
                    "asgi": {"version": "3.0"},
                    "http_version": "1.1",
                    "method": "POST",
                    "scheme": "https",
                    "path": "/ask",
                    "raw_path": b"/ask",
                    "query_string": b"",
                    "headers": [
                        (b"content-type", b"application/x-www-form-urlencoded"),
                        (b"host", b"campus.example.edu"),
                    ],
                    "server": ("127.0.0.1", 8000),
                    "app_root_path": bad_arp,
                }
                sent = False

                async def receive():
                    nonlocal sent
                    if not sent:
                        sent = True
                        return {
                            "type": "http.request",
                            "body": b"words=There+is+smoke+and+fire+in+the+hall.",
                            "more_body": False,
                        }
                    return {"type": "http.request", "body": b"", "more_body": False}

                req = Request(scope, receive)
                with (
                    mock.patch.dict(
                        os.environ,
                        {"SPINE_TENANT_ID": TENANT_A, "SPINE_PAGE_BASE_URL": ""},
                    ),
                    mock.patch.object(ask_door, "_conn"),
                    mock.patch.object(
                        ask_door.record_requests, "fictional", return_value=True
                    ),
                    mock.patch.object(
                        ask_door.record_requests,
                        "file_request",
                        return_value=(fake_token, str(REQ_ID)),
                    ),
                ):
                    resp = asyncio.run(ask_door.ask_file(req))
                text = resp.body.decode("utf-8")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("911", text)
                self.assertIn(receipt_door.DEFLECTION_HEADING, text)
                self.assertIn(
                    f'<a href="/ask/{fake_token}">/ask/{fake_token}</a>', text
                )

        bad_scopes = (
            ("scheme_fragment_smuggle", {"scheme": "https://evil.example.com#"}),
            ("scheme_str_subclass", {"scheme": _PlainStrSub("https")}),
            ("root_path_space", {"root_path": "/sub path"}),
            ("root_path_query", {"root_path": "/sub?q=1"}),
            ("root_path_fragment", {"root_path": "/sub#frag"}),
            ("root_path_backslash", {"root_path": "/sub\\x"}),
            ("root_path_subclass", {"root_path": _PlainStrSub("/sub")}),
            ("app_root_path_none", {"app_root_path": None}),
            ("app_root_path_int", {"app_root_path": 123}),
            ("app_root_path_subclass", {"app_root_path": _PlainStrSub("/app")}),
            ("app_root_path_space", {"app_root_path": "/app path"}),
        )
        for label, overrides in bad_scopes:
            base_scope = {
                "type": "http",
                "asgi": {"version": "3.0"},
                "http_version": "1.1",
                "method": "POST",
                "scheme": "https",
                "path": "/ask",
                "raw_path": b"/ask",
                "query_string": b"",
                "headers": [(b"host", b"campus.example.edu")],
                "server": ("127.0.0.1", 8000),
            }
            base_scope.update(overrides)
            req = Request(base_scope)
            with self.subTest(case=label, configured=False):
                with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
                    self.assertEqual(ask_door._request_base_url(req), "")
            with self.subTest(case=label, configured=True):
                with mock.patch.dict(
                    os.environ,
                    {"SPINE_PAGE_BASE_URL": "https://campus.example.edu/"},
                ):
                    self.assertEqual(
                        ask_door._request_base_url(req),
                        "https://campus.example.edu",
                    )

        good_req = Request({
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": "https",
            "path": "/campus/ask",
            "raw_path": b"/campus/ask",
            "query_string": b"",
            "headers": [(b"host", b"campus.example.edu")],
            "server": ("127.0.0.1", 8000),
            "app_root_path": "/campus",
        })
        with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
            self.assertEqual(
                ask_door._request_base_url(good_req),
                "https://campus.example.edu/campus",
            )

    def test_ask_read_wraps_fictional_and_her_state_in_one_repeatable_read_snapshot(self):
        tok = "C" * 43
        for autocommit in (True, False):
            with self.subTest(autocommit=autocommit):
                conn = _TxTrackingConn(
                    status=TransactionStatus.IDLE,
                    autocommit=autocommit,
                    session_tenant=TENANT_A,
                )
                seen_in_tx: list[tuple[str, TransactionStatus]] = []

                def _fictional(c, tid):
                    seen_in_tx.append(("fictional", c.info.transaction_status))
                    return True

                def _her_state(c, *, tenant_id, token, with_tie=False):
                    seen_in_tx.append(("her_state", c.info.transaction_status))
                    return ("abcd1234", "waiting", None)

                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
                    mock.patch.object(ask_door, "_conn") as opened,
                    mock.patch.object(
                        ask_door.record_requests, "fictional", side_effect=_fictional
                    ),
                    mock.patch.object(
                        ask_door.record_requests, "her_state", side_effect=_her_state
                    ),
                    mock.patch.object(ask_door.access, "seal_page"),
                ):
                    opened.return_value.__enter__.return_value = conn
                    resp = ask_door.ask_read(tok)
                self.assertEqual(resp.status_code, 200)
                self.assertEqual((conn.tx_entries, conn.tx_exits), (1, 1))
                self.assertEqual(
                    seen_in_tx,
                    [
                        ("fictional", TransactionStatus.INTRANS),
                        ("her_state", TransactionStatus.INTRANS),
                    ],
                )
                self.assertTrue(
                    any("REPEATABLE READ, READ ONLY" in sql for sql, _ in conn.executed),
                    conn.executed,
                )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_ask_read_preserves_intrans_and_fails_closed_on_inerror(self):
        tok = "D" * 43
        in_conn = _TxTrackingConn(
            status=TransactionStatus.INTRANS,
            autocommit=False,
            session_tenant=TENANT_A,
        )
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
            mock.patch.object(ask_door, "_conn") as opened,
            mock.patch.object(ask_door.record_requests, "fictional", return_value=False),
        ):
            opened.return_value.__enter__.return_value = in_conn
            resp = ask_door.ask_read(tok)
        self.assertEqual(resp.status_code, 404)
        self.assertEqual(in_conn.tx_entries, 0)
        self.assertEqual(in_conn.info.transaction_status, TransactionStatus.INTRANS)

        for bad_status, expected_label in (
            (TransactionStatus.INERROR, "INERROR"),
            (TransactionStatus.ACTIVE, "ACTIVE"),
            (TransactionStatus.UNKNOWN, "UNKNOWN"),
        ):
            bad_conn = _TxTrackingConn(status=bad_status, autocommit=False)
            with (
                mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
                mock.patch.object(ask_door, "_conn") as opened,
            ):
                opened.return_value.__enter__.return_value = bad_conn
                with self.assertRaises(RuntimeError) as ctx:
                    ask_door.ask_read(tok)
            self.assertIn(expected_label, str(ctx.exception))
            self.assertNotIn("TransactionStatus.", str(ctx.exception))

    def test_p1_2_and_p2_1_base_url_path_binding_host_limits_and_scope_mutants(self):
        """[P1-2] & [P2-1] Enforces `validated == f'{scheme}://{hosts[0]}{expected_path}'`
        against injected/dropped paths, flipping `scope['root_path']`, prefix-matching
        hosts, `dict`-subclass `scope`, missing-host with matching `scope['server']`,
        overlong hostnames (>253), and invalid IPv6 literals (`[:::1]`)."""
        # 1. Pre-cached `_base_url` injecting `/phish/inject/` when rp == ""
        req_inject = self._make_post_request(
            b"words=Hello", host=b"campus.example.edu", scheme="https"
        )
        req_inject._base_url = URL("https://campus.example.edu/phish/inject/")
        with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
            self.assertEqual(ask_door._request_base_url(req_inject), "")
        with mock.patch.dict(
            os.environ, {"SPINE_PAGE_BASE_URL": "https://configured.example.edu/"}
        ):
            self.assertEqual(
                ask_door._request_base_url(req_inject),
                "https://configured.example.edu",
            )

        # 2. Pre-cached `_base_url` dropping `/campus` root_path
        req_dropped_rp = Request({
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": "https",
            "path": "/campus/ask",
            "raw_path": b"/campus/ask",
            "query_string": b"",
            "headers": [(b"host", b"campus.example.edu")],
            "server": ("127.0.0.1", 8000),
            "app_root_path": "/campus",
        })
        req_dropped_rp._base_url = URL("https://campus.example.edu/")
        with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
            self.assertEqual(ask_door._request_base_url(req_dropped_rp), "")

        # 3. Flipping `scope["root_path"]` across reads
        class _FlippingRootPathRequest:
            def __init__(self):
                self.reads = 0

            @property
            def scope(self):
                self.reads += 1
                rp = "/campus" if self.reads == 1 else "/phish"
                return {
                    "type": "http",
                    "scheme": "https",
                    "headers": [(b"host", b"campus.example.edu")],
                    "root_path": rp,
                }

            @property
            def base_url(self):
                return "https://campus.example.edu/phish/"

        with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
            self.assertEqual(ask_door._request_base_url(_FlippingRootPathRequest()), "")

        # 4. Prefix-matching host `campus.example.edu.evil.com`
        req_prefix = self._make_post_request(
            b"words=Hello", host=b"campus.example.edu", scheme="https"
        )
        req_prefix._base_url = URL("https://campus.example.edu.evil.com/")
        with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
            self.assertEqual(ask_door._request_base_url(req_prefix), "")

        # 5. Non-leading-slash `app_root_path = "campus"` rejected; `/campus/` and `/` accepted
        req_rel_rp = Request({
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": "https",
            "path": "/ask",
            "raw_path": b"/ask",
            "query_string": b"",
            "headers": [(b"host", b"campus.example.edu")],
            "server": ("127.0.0.1", 8000),
            "app_root_path": "campus",
        })
        with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
            self.assertEqual(ask_door._request_base_url(req_rel_rp), "")

        for rp, expected in (
            ("/", "https://campus.example.edu"),
            ("/campus/", "https://campus.example.edu/campus"),
        ):
            good = Request({
                "type": "http",
                "asgi": {"version": "3.0"},
                "http_version": "1.1",
                "method": "POST",
                "scheme": "https",
                "path": "/ask",
                "raw_path": b"/ask",
                "query_string": b"",
                "headers": [(b"host", b"campus.example.edu")],
                "server": ("127.0.0.1", 8000),
                "app_root_path": rp,
            })
            with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
                self.assertEqual(ask_door._request_base_url(good), expected)

        # 6. `dict` subclass `scope` rejected
        class _ScopeDictSub(dict):
            pass

        sub_scope_req = Request(_ScopeDictSub({
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": "https",
            "path": "/ask",
            "raw_path": b"/ask",
            "query_string": b"",
            "headers": [(b"host", b"campus.example.edu")],
            "server": ("127.0.0.1", 8000),
        }))
        with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
            self.assertEqual(ask_door._request_base_url(sub_scope_req), "")

        # 7. Non-`b"host"` header and uppercase `b"HOST"` with matching
        #    `scope["server"]` both fall back (kills `if key != b"host":` -> `if False:`)
        for hdrs in (
            [(b"x-forwarded-for", b"198.51.100.1")],
            [(b"HOST", b"campus.example.edu")],
        ):
            no_host_req = Request({
                "type": "http",
                "asgi": {"version": "3.0"},
                "http_version": "1.1",
                "method": "POST",
                "scheme": "https",
                "path": "/ask",
                "raw_path": b"/ask",
                "query_string": b"",
                "headers": hdrs,
                "server": ("campus.example.edu", 443),
            })
            with mock.patch.dict(os.environ, {"SPINE_PAGE_BASE_URL": ""}):
                self.assertEqual(ask_door._request_base_url(no_host_req), "")

        # 8. `_host_header_valid`: hostname > 253 chars and invalid IPv6 `[:::1]`
        host_253 = "a" * 63 + "." + "b" * 63 + "." + "c" * 63 + "." + "d" * 61
        host_254 = "a" * 63 + "." + "b" * 63 + "." + "c" * 63 + "." + "d" * 62
        self.assertEqual(len(host_253), 253)
        self.assertEqual(len(host_254), 254)
        self.assertTrue(ask_door._host_header_valid(host_253))
        self.assertFalse(ask_door._host_header_valid(host_254))
        self.assertFalse(ask_door._host_header_valid("[:::1]"))
        self.assertFalse(ask_door._host_header_valid("[:::1]:8443"))
        self.assertTrue(ask_door._host_header_valid("[::1]"))
        self.assertTrue(ask_door._host_header_valid("[::1]:8443"))


if __name__ == "__main__":
    unittest.main()
