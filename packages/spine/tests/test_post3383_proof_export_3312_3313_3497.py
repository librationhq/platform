"""Offline fail-first hardening tests for Post-#3383 `packages/spine/proof/export.py`
wave (`Closes #3312`, `Closes #3313`, `Closes #3497`).

Covers:
  - #3312 [P0]: Exact canonical UUID validation across `export_card`,
    `export_card_scoped`, `plan_bulk_export`, `verify_export_for_terminal_seal`,
    and `canonicalize_exact_uuid` (rejecting `CrossTenantStr`, `EvilUUID`,
    `SplitUuidStr`, metaclass `__eq__` spoofers, `"urn:uuid:..."`,
    non-canonical whitespace/control/invisible strings, `HostileRepr` without
    ever invoking `repr()`/`str()`, and forged `object.__new__(uuid.UUID)`
    instances); single-validation of `card_id` (zero double-`str`/double-parse
    split); tenancy-first ordering; `autocommit=False, IDLE` TX hygiene.
  - #3497 [P1]: `_can_open_readonly_snapshot` fail-closed guards for
    `conn is None`, adversarial `closed`/`broken`/`autocommit` values,
    spoofed `__module__ == "unittest.mock"`, exact `TransactionStatus`
    pointer identity (`IDLE`/`INTRANS`, rejecting `0`/`False`/`0.0`/`2`/`2.0`/
    `EvilInt`/`_FlipEq`/metaclass `__eq__`/`HostileRepr`/`INERROR`/`UNKNOWN`),
    zero `sys.modules` usage, and `INTRANS` `SHOW transaction_isolation` guard.
  - #3313 [P1] & #3497 [P1]: `verify_export_for_terminal_seal` pre-DB
    `trusted_ca_pem` validation (non-empty exact `bytes`, bounded length,
    failing before any DB or disk access), zero plaintext campus PII written to
    disk (pure in-memory serialization, SHA-256 hashing, and parsing matching
    `write_export` byte-for-byte), and `INTRANS` `READ COMMITTED` tear refusal.

All identifiers and payloads are fictional (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import pathlib
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock
from uuid import UUID

from psycopg.pq import TransactionStatus

from packages.spine.proof import export as proof_export
from packages.spine.proof import export_subjects as subjects_mod
from packages.spine.proof.verify import FORMAT_VERSION, VerifyResult
from packages.spine.store.anchor import tenant_root
from packages.spine.store.merkle import leaf_hash, merkle_root

T1 = "00000000-0000-4000-8000-000000003312"
T2 = "00000000-0000-4000-8000-000000003313"
CARD_1 = "aaaaaaaa-bbbb-4ccc-8ddd-000000003312"
CARD_2 = "aaaaaaaa-bbbb-4ccc-8ddd-000000003313"
EVENT_1 = "00000000-0000-4000-8000-00000000e312"
CP_1 = "00000000-0000-4000-8000-00000000c312"
CP_T = "00000000-0000-4000-8000-00000000c313"
CA_PEM = b"-----BEGIN CERTIFICATE-----\nFICTIONAL-CA\n-----END CERTIFICATE-----\n"

EXPORT_PY = pathlib.Path(__file__).resolve().parents[1] / "proof" / "export.py"


class _CrossTenantStr(str):
    def __new__(cls, real: str, spoof: str):
        obj = super().__new__(cls, real)
        obj._spoof = spoof
        return obj

    def __str__(self) -> str:
        return self._spoof


class _EvilUUID(UUID):
    def __init__(self, real: str, spoof: str | None = None):
        super().__init__(real)
        object.__setattr__(self, "_spoof", spoof or real)

    def __str__(self) -> str:
        return object.__getattribute__(self, "_spoof")


class _SplitUuidStr(str):
    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, first)
        obj._calls = 0
        obj._first = first
        obj._second = second
        return obj

    def __str__(self) -> str:
        self._calls += 1
        return self._first if self._calls == 1 else self._second


class _EvilInt(int):
    pass


class _EvilBytes(bytes):
    pass


class _HostileRepr:
    def __repr__(self) -> str:
        raise AssertionError("repr() must never be invoked on untrusted objects")

    def __str__(self) -> str:
        raise AssertionError("str() must never be invoked on untrusted objects")


class _HostileBool:
    def __bool__(self) -> bool:
        return False

    def __repr__(self) -> str:
        raise AssertionError("repr() must never be invoked on untrusted objects")


class _RaisingBool:
    def __bool__(self) -> bool:
        raise AssertionError("__bool__() must never be invoked on untrusted flags")

    def __repr__(self) -> str:
        raise AssertionError("repr() must never be invoked on untrusted objects")


class _FlipEq:
    def __init__(self, target):
        self._target = target

    def __eq__(self, other) -> bool:
        return other is self._target or other == self._target

    def __repr__(self) -> str:
        raise AssertionError("repr() must never be invoked on untrusted status")


def _forged_uuids() -> list[tuple[str, UUID]]:
    u_uninit = object.__new__(UUID)

    u_neg = object.__new__(UUID)
    object.__setattr__(u_neg, "int", -1)

    u_overflow = object.__new__(UUID)
    object.__setattr__(u_overflow, "int", 1 << 128)

    u_bool = object.__new__(UUID)
    object.__setattr__(u_bool, "int", True)

    u_evil_int = object.__new__(UUID)
    object.__setattr__(u_evil_int, "int", _EvilInt(1))

    u_str_int = object.__new__(UUID)
    object.__setattr__(u_str_int, "int", "not-an-int")

    u_none_int = object.__new__(UUID)
    object.__setattr__(u_none_int, "int", None)

    return [
        ("uninitialized", u_uninit),
        ("negative_int", u_neg),
        ("overflow_1_shl_128", u_overflow),
        ("bool_int", u_bool),
        ("evil_int_subclass", u_evil_int),
        ("str_int", u_str_int),
        ("none_int", u_none_int),
    ]


def _make_event_row(
    *,
    seq: int = 1,
    event_id: str = EVENT_1,
    tenant_id: str = T1,
    card_id: str | None = CARD_1,
    literal: str = "verification.class_selected",
    payload: dict | None = None,
    prev_hash: bytes | None = None,
) -> tuple:
    body = (
        payload
        if payload is not None
        else {
            "leaf_proof_version": 1,
            "member_ref": "pii-sentinel-student@example.edu",
            "campus_note": "SENTINEL-PII-MUST-NEVER-TOUCH-DISK-555-0199",
        }
    )
    canon = json.dumps(
        {
            "tenant_id": tenant_id,
            "seq": seq,
            "card_id": card_id,
            "literal": literal,
            "actor": {"type": "system_job", "ref": "fictional.worker"},
            "payload": body,
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("utf-8")
    row_hash = hashlib.sha256((prev_hash or b"") + canon).digest()
    return (
        event_id,
        tenant_id,
        seq,
        card_id,
        literal,
        "system_job",
        "fictional.worker",
        body,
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
            if self._prior_status is TransactionStatus.IDLE:
                self._conn.info.transaction_status = TransactionStatus.INTRANS
        return self

    def __exit__(self, exc_type, exc, tb):
        if (
            self._conn.info is not None
            and self._prior_status is TransactionStatus.IDLE
        ):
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
            and self._conn.autocommit is False
            and self._conn.info.transaction_status is TransactionStatus.IDLE
        ):
            self._conn.info.transaction_status = TransactionStatus.INTRANS
        self._conn.queries.append((q, params))
        if q == "SHOW transaction_isolation":
            if self._conn.isolation_raw_row is not None:
                self._rows = [self._conn.isolation_raw_row]
            elif self._conn.isolation_level is None:
                self._rows = []
            else:
                self._rows = [(self._conn.isolation_level,)]
            return
        if q == "SELECT spine.current_tenant()":
            self._rows = [(self._conn.session_tenant,)]
            return
        if q.startswith("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"):
            self._conn.readonly_snapshot_set += 1
            self._rows = []
            return
        if q.startswith("SELECT 1 FROM spine.events WHERE tenant_id"):
            self._rows = [(1,) for r in self._conn.event_rows if r[3] == params[1]][:1]
            return
        if q.startswith("SELECT seq FROM ("):
            self._rows = [(1,)]  # one stretch, all of them
            return
        if "FROM spine.events e CROSS JOIN LATERAL" in q:  # nothing cut away
            self._rows = [(r[3], *r[4:8], 1) for r in self._conn.event_rows]
            return
        if q.startswith("SELECT count(*) FROM spine.events"):
            self._rows = [(len(self._conn.event_rows),)]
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
        if "FROM spine.send_policy" in q:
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
        session_tenant: str | None = T1,
        autocommit: object = False,
        tx_status: object = TransactionStatus.IDLE,
        with_info: bool = True,
        with_transaction: bool = True,
        isolation_level: object = "read committed",
        isolation_raw_row: object = None,
        event_rows: list[tuple] | None = None,
    ):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.closed: object = False
        self.broken: object = False
        self.isolation_level = isolation_level
        self.isolation_raw_row = isolation_raw_row
        self.info = (
            SimpleNamespace(transaction_status=tx_status) if with_info else None
        )
        self.queries: list[tuple[str, object]] = []
        self.tx_entered = 0
        self.readonly_snapshot_set = 0
        if event_rows is None:
            e1 = _make_event_row(seq=1, event_id=EVENT_1, card_id=CARD_1)
            event_rows = [e1]
        self.event_rows = event_rows
        self.merkle_rows = [
            (r[3], r[0], leaf_hash(r[10])) for r in self.event_rows if r[3] is not None
        ]
        card_leaves = [m[2] for m in self.merkle_rows if m[0] == CARD_1]
        all_hashes = [r[10] for r in self.event_rows]
        self.checkpoint_rows = [
            (CP_1, merkle_root(card_leaves), "tsa-card", 1, len(self.event_rows)),
            (CP_T, tenant_root(all_hashes), "tsa-tenant", 1, len(self.event_rows)),
        ]
        if with_transaction:
            self.transaction = self._open_tx

    def _open_tx(self):
        return _FakeTx(self)

    def cursor(self):
        return _FakeCursor(self)


class TestIssue3312CanonicalUuidAndTxHygiene(unittest.TestCase):
    """#3312 [P0]: Forged UUIDs, HostileRepr, metaclass spoofers, single validation,
    tenancy-first ordering, and autocommit=False IDLE TX hygiene."""

    def _entry_points(self):
        return [
            (
                "export_card",
                lambda c, tid, cid: proof_export.export_card(
                    c, tenant_id=tid, card_id=cid
                ),
            ),
            (
                "export_card_scoped",
                lambda c, tid, cid: proof_export.export_card_scoped(
                    c, tenant_id=tid, card_id=cid
                ),
            ),
            (
                "plan_bulk_export",
                lambda c, tid, cid: proof_export.plan_bulk_export(
                    c, tenant_id=tid, card_id=cid
                ),
            ),
            (
                "verify_export_for_terminal_seal",
                lambda c, tid, cid: proof_export.verify_export_for_terminal_seal(
                    c, tenant_id=tid, card_id=cid, trusted_ca_pem=CA_PEM
                ),
            ),
        ]

    def test_rejects_forged_object_new_uuids_on_tenant_and_card_id(self):
        for label, bad_uuid in _forged_uuids():
            with self.subTest(direct=label):
                with self.assertRaises(ValueError):
                    subjects_mod.canonicalize_exact_uuid(bad_uuid, field="tenant_id")

            for fn_name, fn in self._entry_points():
                with self.subTest(fn=fn_name, field="tenant_id", variant=label):
                    conn = _FakeConn(autocommit=False, tx_status=TransactionStatus.IDLE)
                    with self.assertRaises(ValueError):
                        fn(conn, bad_uuid, CARD_1)
                    self.assertEqual(conn.queries, [])
                    self.assertEqual(conn.tx_entered, 0)
                    self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

                with self.subTest(fn=fn_name, field="card_id", variant=label):
                    conn = _FakeConn(autocommit=False, tx_status=TransactionStatus.IDLE)
                    with self.assertRaises(ValueError):
                        fn(conn, T1, bad_uuid)
                    self.assertEqual(
                        [q for q, _ in conn.queries],
                        [
                            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
                            "SELECT spine.current_tenant()",
                        ],
                    )
                    self.assertEqual(conn.tx_entered, 1)
                    self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_rejects_hostile_repr_and_metaclass_eq_spoofers_without_calling_repr(self):
        class _SpoofStrUuidMeta(type):
            __hash__ = type.__hash__

            def __eq__(cls, other):
                return other is str or other is UUID or super().__eq__(other)

        class _MetaSpoof(metaclass=_SpoofStrUuidMeta):
            def __repr__(self) -> str:
                raise AssertionError("repr() must never be called on metaclass spoof")

            def __str__(self) -> str:
                raise AssertionError("str() must never be called on metaclass spoof")

        bad_inputs = [
            ("hostile_repr", _HostileRepr()),
            ("metaclass_eq_spoof", _MetaSpoof()),
            ("cross_tenant_str", _CrossTenantStr(T2, T1)),
            ("evil_uuid", _EvilUUID(T2, T1)),
            ("split_uuid_str", _SplitUuidStr(CARD_1, CARD_2)),
            ("urn_uuid", f"urn:uuid:{CARD_1}"),
            ("trailing_newline", f"{CARD_1}\n"),
            ("leading_space", f" {CARD_1}"),
            ("zwsp", f"{CARD_1}\u200b"),
        ]
        for label, bad in bad_inputs:
            for fn_name, fn in self._entry_points():
                with self.subTest(fn=fn_name, field="tenant_id", bad=label):
                    conn = _FakeConn(autocommit=False, tx_status=TransactionStatus.IDLE)
                    with self.assertRaises(ValueError):
                        fn(conn, bad, CARD_1)
                    self.assertEqual(conn.queries, [])
                    self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

                with self.subTest(fn=fn_name, field="card_id", bad=label):
                    conn = _FakeConn(autocommit=False, tx_status=TransactionStatus.IDLE)
                    with self.assertRaises(ValueError):
                        fn(conn, T1, bad)
                    self.assertEqual(
                        [q for q, _ in conn.queries],
                        [
                            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
                            "SELECT spine.current_tenant()",
                        ],
                    )
                    self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        # Also prove dual_control_request_id rejects HostileRepr & forged UUID cleanly.
        for bad_req in (_HostileRepr(), _MetaSpoof(), _forged_uuids()[0][1]):
            conn = _FakeConn(autocommit=False, tx_status=TransactionStatus.IDLE)
            with self.assertRaises(ValueError):
                proof_export.export_card(
                    conn,
                    tenant_id=T1,
                    card_id=CARD_1,
                    dual_control_request_id=bad_req,  # type: ignore[arg-type]
                )
            self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_card_id_validated_strictly_once_per_export_call(self):
        orig = proof_export.canonicalize_exact_uuid
        green = VerifyResult(True, None, "GREEN")

        for fn_name, fn in self._entry_points():
            with self.subTest(fn=fn_name):
                card_calls: list[object] = []

                def _spy(value, *, field):
                    if field == "card_id":
                        card_calls.append(value)
                    return orig(value, field=field)

                conn = _FakeConn(autocommit=False, tx_status=TransactionStatus.IDLE)
                with (
                    mock.patch.object(
                        proof_export, "canonicalize_exact_uuid", side_effect=_spy
                    ),
                    mock.patch.object(
                        proof_export, "verify_export", return_value=green
                    ),
                ):
                    fn(conn, T1, CARD_1.upper())
                self.assertEqual(
                    len(card_calls),
                    1,
                    f"{fn_name} validated card_id {len(card_calls)} times (expected 1)",
                )
                self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_tenancy_refusal_precedes_forged_card_id_and_preserves_idle(self):
        for session_label, session_t in [("wrong_tenant", T2), ("unset_tenant", None)]:
            for fn_name, fn in self._entry_points():
                with self.subTest(session=session_label, fn=fn_name):
                    conn = _FakeConn(
                        session_tenant=session_t,
                        autocommit=False,
                        tx_status=TransactionStatus.IDLE,
                    )
                    with self.assertRaises(ValueError) as ctx:
                        fn(conn, T1, _forged_uuids()[0][1])
                    msg = str(ctx.exception)
                    self.assertTrue(
                        "session's tenant" in msg or "no tenant context" in msg,
                        f"{fn_name}: expected tenancy refusal first, got: {msg}",
                    )
                    self.assertEqual(
                        [q for q, _ in conn.queries],
                        [
                            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
                            "SELECT spine.current_tenant()",
                        ],
                    )
                    self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)


class TestIssue3497ConnectionHealthAndPointerIdentity(unittest.TestCase):
    """#3497 [P1]: `_can_open_readonly_snapshot` fail-closed guards & exact
    `TransactionStatus` pointer identity."""

    def test_conn_is_none_refuses_fail_closed(self):
        with self.assertRaises(RuntimeError):
            proof_export._can_open_readonly_snapshot(None)
        with self.assertRaises(RuntimeError):
            proof_export.export_card(None, tenant_id=T1, card_id=CARD_1)
        with self.assertRaises(RuntimeError):
            proof_export.export_card_scoped(None, tenant_id=T1, card_id=CARD_1)
        with self.assertRaises(RuntimeError):
            proof_export.plan_bulk_export(None, tenant_id=T1, card_id=CARD_1)
        with self.assertRaises(RuntimeError):
            proof_export.verify_export_for_terminal_seal(
                None, tenant_id=T1, card_id=CARD_1, trusted_ca_pem=CA_PEM
            )

    def test_adversarial_closed_and_broken_flags_fail_closed(self):
        class _SpoofBoolMeta(type):
            __hash__ = type.__hash__

            def __eq__(cls, other):
                return other is bool or other is int or super().__eq__(other)

        class _MetaFlag(metaclass=_SpoofBoolMeta):
            def __bool__(self) -> bool:
                return False

            def __repr__(self) -> str:
                raise AssertionError("repr() must never be called on flag")

        bad_flags = [
            ("true", True),
            ("int_1", 1),
            ("int_neg1", -1),
            ("evil_int_0", _EvilInt(0)),
            ("evil_int_1", _EvilInt(1)),
            ("hostile_bool", _HostileBool()),
            ("raising_bool", _RaisingBool()),
            ("meta_spoof_flag", _MetaFlag()),
            ("none", None),
            ("str_zero", "0"),
            ("float_zero", 0.0),
            ("magic_mock_on_real_conn", mock.MagicMock()),
        ]
        for attr in ("closed", "broken"):
            for label, val in bad_flags:
                with self.subTest(attr=attr, val=label):
                    conn = _FakeConn(autocommit=True, tx_status=TransactionStatus.IDLE)
                    setattr(conn, attr, val)
                    with self.assertRaises(RuntimeError):
                        proof_export._can_open_readonly_snapshot(conn)
                    self.assertEqual(conn.queries, [])

        # MagicMock connection itself is allowed when untouched, but closed=True/1 refuses.
        m_ok = mock.MagicMock()
        self.assertFalse(proof_export._can_open_readonly_snapshot(m_ok))
        m_closed = mock.MagicMock()
        m_closed.closed = True
        with self.assertRaises(RuntimeError):
            proof_export._can_open_readonly_snapshot(m_closed)
        m_broken = mock.MagicMock()
        m_broken.broken = 1
        with self.assertRaises(RuntimeError):
            proof_export._can_open_readonly_snapshot(m_broken)

    def test_adversarial_autocommit_values_fail_closed(self):
        class _SpoofBoolMeta(type):
            __hash__ = type.__hash__

            def __eq__(cls, other):
                return other is bool or other is int or super().__eq__(other)

        class _MetaAuto(metaclass=_SpoofBoolMeta):
            def __bool__(self) -> bool:
                return False

        # Exact bool (True/False) and exact int 0 are accepted.
        for good_ac in (True, False, 0):
            conn = _FakeConn(autocommit=good_ac, tx_status=TransactionStatus.IDLE)
            self.assertTrue(proof_export._can_open_readonly_snapshot(conn))

        # Minimal stub with no autocommit attribute is also accepted.
        stub = SimpleNamespace(info=None)
        self.assertFalse(proof_export._can_open_readonly_snapshot(stub))

        for label, bad_ac in [
            ("int_1", 1),
            ("int_neg1", -1),
            ("evil_int_0", _EvilInt(0)),
            ("evil_int_1", _EvilInt(1)),
            ("none", None),
            ("hostile_bool", _HostileBool()),
            ("raising_bool", _RaisingBool()),
            ("str_false", "false"),
            ("meta_spoof", _MetaAuto()),
            ("magic_mock_on_real_conn", mock.MagicMock()),
        ]:
            with self.subTest(autocommit=label):
                conn = _FakeConn(autocommit=bad_ac, tx_status=TransactionStatus.IDLE)
                with self.assertRaises(RuntimeError):
                    proof_export._can_open_readonly_snapshot(conn)

    def test_exact_transaction_status_pointer_identity_and_no_module_spoof(self):
        class _SpoofStatusMeta(type):
            __hash__ = type.__hash__

            def __eq__(cls, other):
                return other is TransactionStatus or super().__eq__(other)

        class _MetaStatus(metaclass=_SpoofStatusMeta):
            def __eq__(self, other):
                return other is TransactionStatus.IDLE

            def __repr__(self) -> str:
                raise AssertionError("repr() must never be called on status")

        class _FakeMockModuleStatus:
            __module__ = "unittest.mock"

            def __repr__(self) -> str:
                raise AssertionError("repr() must never be called on status")

        forged_tx_no_name = int.__new__(TransactionStatus, 0)
        forged_tx_hostile_name = int.__new__(TransactionStatus, 99)
        object.__setattr__(forged_tx_hostile_name, "_name_", _HostileRepr())

        bad_statuses = [
            ("int_0", 0),
            ("bool_false", False),
            ("float_0", 0.0),
            ("int_2", 2),
            ("float_2", 2.0),
            ("bool_true", True),
            ("evil_int_0", _EvilInt(0)),
            ("evil_int_2", _EvilInt(2)),
            ("flip_eq_idle", _FlipEq(TransactionStatus.IDLE)),
            ("flip_eq_intrans", _FlipEq(TransactionStatus.INTRANS)),
            ("meta_spoof", _MetaStatus()),
            ("hostile_repr", _HostileRepr()),
            ("fake_unittest_mock_module", _FakeMockModuleStatus()),
            ("mock_status_on_real_conn", mock.MagicMock()),
            ("forged_tx_no_name", forged_tx_no_name),
            ("forged_tx_hostile_name", forged_tx_hostile_name),
            ("inerror", TransactionStatus.INERROR),
            ("unknown", TransactionStatus.UNKNOWN),
            ("active", TransactionStatus.ACTIVE),
        ]
        for label, bad_status in bad_statuses:
            with self.subTest(status=label):
                conn = _FakeConn(autocommit=True, tx_status=bad_status)
                with self.assertRaises(RuntimeError):
                    proof_export._can_open_readonly_snapshot(conn)

    def test_export_py_has_zero_sys_modules_and_zero_strip_in_branch_gates(self):
        src = EXPORT_PY.read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Attribute)
                and node.attr == "modules"
                and isinstance(node.value, ast.Name)
                and node.value.id == "sys"
            ):
                self.fail(
                    f"sys.modules must never appear in export.py (line {node.lineno})"
                )
        for node in ast.walk(tree):
            if isinstance(node, (ast.If, ast.IfExp)):
                for sub in ast.walk(node.test):
                    if isinstance(sub, ast.Attribute) and sub.attr == "strip":
                        self.fail(
                            f".strip() inside branch condition at line {sub.lineno}"
                        )


class TestIssue3313And3497TerminalSealHardening(unittest.TestCase):
    """#3313 [P1] & #3497 [P1]: Pre-DB `trusted_ca_pem` validation, zero
    plaintext campus PII on disk, and `INTRANS` `SHOW transaction_isolation` guard."""

    def test_trusted_ca_pem_validated_before_db_or_disk(self):
        class _SpoofBytesMeta(type):
            __hash__ = type.__hash__

            def __eq__(cls, other):
                return other is bytes or super().__eq__(other)

        class _MetaBytes(metaclass=_SpoofBytesMeta):
            def __len__(self) -> int:
                return 10

            def __repr__(self) -> str:
                raise AssertionError("repr() must never be called on trusted_ca_pem")

        bad_cas = [
            ("none", None),
            ("empty_bytes", b""),
            ("str_pem", "-----BEGIN CERTIFICATE-----\nFICTIONAL\n-----END CERTIFICATE-----"),
            ("bytearray", bytearray(b"fictional-ca")),
            ("memoryview", memoryview(b"fictional-ca")),
            ("bytes_subclass", _EvilBytes(b"fictional-ca")),
            ("metaclass_bytes_spoof", _MetaBytes()),
            ("hostile_repr", _HostileRepr()),
            ("oversized_bytes", b"x" * (1_048_576 + 1)),
        ]
        for label, bad_ca in bad_cas:
            with self.subTest(trusted_ca_pem=label):
                conn = _FakeConn(autocommit=False, tx_status=TransactionStatus.IDLE)
                with (
                    mock.patch.object(
                        tempfile,
                        "TemporaryDirectory",
                        side_effect=AssertionError("disk touched on invalid CA"),
                    ),
                    self.assertRaises(ValueError),
                ):
                    proof_export.verify_export_for_terminal_seal(
                        conn, tenant_id=T1, card_id=CARD_1, trusted_ca_pem=bad_ca
                    )
                self.assertEqual(conn.queries, [])
                self.assertEqual(conn.tx_entered, 0)
                self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        # Omitting trusted_ca_pem (default None) ALSO refuses BEFORE any DB query.
        conn_default = _FakeConn(autocommit=False, tx_status=TransactionStatus.IDLE)
        with self.assertRaises(ValueError):
            proof_export.verify_export_for_terminal_seal(
                conn_default, tenant_id=T1, card_id=CARD_1
            )
        self.assertEqual(conn_default.queries, [])
        self.assertEqual(conn_default.tx_entered, 0)

    def test_verify_export_for_terminal_seal_writes_zero_plaintext_pii_to_disk(self):
        conn = _FakeConn(autocommit=False, tx_status=TransactionStatus.IDLE)
        green = VerifyResult(True, None, "GREEN")

        def _forbid_disk(*_args, **_kwargs):
            raise AssertionError("verify_export_for_terminal_seal must not touch disk")

        with (
            mock.patch.object(tempfile, "TemporaryDirectory", side_effect=_forbid_disk),
            mock.patch.object(tempfile, "NamedTemporaryFile", side_effect=_forbid_disk),
            mock.patch.object(tempfile, "mkstemp", side_effect=_forbid_disk),
            mock.patch.object(tempfile, "mkdtemp", side_effect=_forbid_disk),
            mock.patch.object(proof_export, "write_export", side_effect=_forbid_disk),
            mock.patch.object(proof_export, "read_export", side_effect=_forbid_disk),
            mock.patch.object(proof_export, "verify_export", return_value=green) as v_mock,
        ):
            verdict, export_sha256, proved = (
                proof_export.verify_export_for_terminal_seal(
                    conn, tenant_id=T1, card_id=CARD_1, trusted_ca_pem=CA_PEM
                )
            )

        self.assertIs(verdict, green)
        self.assertEqual(proved, {(CARD_1, EVENT_1)})
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(v_mock.call_count, 1)
        passed_bundle = v_mock.call_args.args[0]
        self.assertIs(type(passed_bundle["events"][0]["row_hash"]), bytes)

        # Prove SHA-256 matches `write_export` byte-for-byte on the exact same bundle.
        exported = proof_export.export_card(conn, tenant_id=T1, card_id=CARD_1)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "ref.json")
            proof_export.write_export(path, exported)
            with open(path, "rb") as f:
                ref_sha = hashlib.sha256(f.read()).hexdigest()
        self.assertEqual(export_sha256, ref_sha)

    def test_intrans_refuses_read_committed_and_unreadable_isolation_fail_closed(self):
        bad_cases = [
            ("read_committed", "read committed", None),
            ("read_uncommitted", "read uncommitted", None),
            ("missing_row", None, None),
            ("empty_tuple", None, ()),
            ("non_str_iso", 42, None),
            ("str_subclass_iso", _CrossTenantStr("read committed", "repeatable read"), None),
        ]
        for label, iso, raw_row in bad_cases:
            with self.subTest(isolation=label):
                conn = _FakeConn(
                    autocommit=False,
                    tx_status=TransactionStatus.INTRANS,
                    isolation_level=iso,
                    isolation_raw_row=raw_row,
                )
                with self.assertRaises(RuntimeError):
                    proof_export.verify_export_for_terminal_seal(
                        conn, tenant_id=T1, card_id=CARD_1, trusted_ca_pem=CA_PEM
                    )
                self.assertEqual(
                    [q for q, _ in conn.queries],
                    ["SHOW transaction_isolation"],
                    f"domain SQL ran despite weak/bad isolation ({label}): {conn.queries}",
                )
                self.assertEqual(conn.tx_entered, 0)

    def test_intrans_allows_repeatable_read_and_serializable(self):
        green = VerifyResult(True, None, "GREEN")
        for iso in ("repeatable read", "serializable"):
            with self.subTest(isolation=iso):
                conn = _FakeConn(
                    autocommit=False,
                    tx_status=TransactionStatus.INTRANS,
                    isolation_level=iso,
                )
                with mock.patch.object(
                    proof_export, "verify_export", return_value=green
                ):
                    verdict, sha, proved = (
                        proof_export.verify_export_for_terminal_seal(
                            conn, tenant_id=T1, card_id=CARD_1, trusted_ca_pem=CA_PEM
                        )
                    )
                self.assertTrue(verdict.ok)
                self.assertEqual(len(sha), 64)
                self.assertEqual(proved, {(CARD_1, EVENT_1)})
                self.assertEqual(conn.tx_entered, 0)
                self.assertEqual(conn.queries[0][0], "SHOW transaction_isolation")
                self.assertIs(conn.info.transaction_status, TransactionStatus.INTRANS)


if __name__ == "__main__":
    unittest.main()
