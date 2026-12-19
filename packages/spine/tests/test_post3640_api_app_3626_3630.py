"""Post-#3640 API App Hardening (Closes #3626, #3628, #3629, #3630) — Zero-DB
red-first unit & ASGI regression witnesses for `packages/spine/api/app.py` and
`packages/spine/api/oncall_roster.py`.

Zero-database tests (classified `--no-database` by `road/suite.py`; imports no
`db_util`), using fictional data only (`example.edu`, `+12015550161`, synthetic
UUIDs).

Failure modes witnessed red-first against `d5ce2732`:
  1. #3626 (`_tx_status`, `_receive_ordinary_web_report`, `_notice_words`):
     - Refuses truthy/non-`False` `closed`/`broken` (single-read, leaf-only
       `_MockBase` tolerance, immune to `@property __class__` spoofing and
       `hasattr`+`getattr` TOCTOU).
     - Refuses `conn is None`, `conn.info is None`, missing `transaction_status`,
       `INERROR`/`ACTIVE`/`UNKNOWN`, raw `int(2)`/`2.0`/`Decimal(2)`, `HostileEq`,
       forged `IntEnum`, and metaclass `__eq__` spoofs with `RuntimeError`
       (never uncaught `AttributeError`, never swallowed into `_Said`).
     - Requires exact `conn.autocommit is True` (not truthy `'false'`/`1`) when
       IDLE in `_receive_ordinary_web_report`.
  2. #3628 (`_verified_console_operator`, `console_queue`, `console_card_evidence`):
     - Hollow `object.__new__(WitnessedOperator)`, partial `model_construct`,
       deleted attributes, and corrupted `__pydantic_extra__` fail closed HTTP
       403 (never HTTP 500 `AttributeError`/`TypeError`), zero DB reads.
     - Non-`str` `tenant_id`/`operator_id` (`HostileRepr`, uninitialized
       `object.__new__(uuid.UUID)`, plain `uuid.UUID`, `str` subclasses) fail
       closed HTTP 403 before `require_canonical_uuid()` (zero `__repr__` calls).
     - Invalid `handle` (outside `access._HANDLE` `^[!-~]{1,64}$`) and blank /
       invisible / multiline / control `display_name`/`campus` fail closed HTTP
       403 before `_conn()`, preventing post-read `access.seal` HTTP 500s.
     - Snapshots all 5 fields once into a fresh canonical `WitnessedOperator`
       without forbidden reflective dunders in `api/app.py`.
  3. #3629 (`report_read` `GET /r/{receipt}`):
     - Calls `_env_tenant_id()` strictly BEFORE `receipt_door.read()`, removing
       the 404-vs-500 cryptographic MAC-validity oracle under `urn:uuid:` and
       malformed `SPINE_TENANT_ID`.
  4. #3630 (`validation_refused`, `RosterIn._endpoint`, `_safety_line_elevated`,
     `_safety_line_elevated_on`):
     - `RosterIn._endpoint` guards via `storable_text` before `.encode()`, so
       lone UTF-16 surrogates raise plain `ValueError`, never `UnicodeEncodeError`.
     - `validation_refused` rejects `ValueError` subclasses, codec-error text,
       oversized messages, control/invisible text, and raw lone surrogates ->
       `'Invalid input.'` (never 500 in `JSONResponse.render`).
     - `_safety_line_elevated()` runs `DbProviderHealth(_borrow_conn,
       provider=health_provider(conn)).is_open` inside `with conn.transaction():`
       unconditionally (honoring `DbProviderHealth.is_open` patches and leaving
       `autocommit=False` connections `IDLE`), failing toward open (`True`) on
       any non-`bool` result (and on any non-`bool` cell in
       `_safety_line_elevated_on`).
"""
from __future__ import annotations

import ast
import asyncio
import contextlib
from decimal import Decimal
from enum import IntEnum
import json
import os
import pathlib
import unittest
import uuid
from types import SimpleNamespace
from unittest import mock

import psycopg
from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient

from packages.spine.api import app as api
from packages.spine.api import oncall_roster, receipt_door, session
from packages.spine.notify.compose import artifact_hash

TENANT_A = "00000000-0000-4000-8000-000000003626"
OPERATOR_A = "00000000-0000-4000-8000-000000003628"
DELIVERY_A = "00000000-0000-4000-8000-00000000362a"
CARD_A = "00000000-0000-4000-8000-00000000362b"
REPORT_A = "00000000-0000-4000-8000-00000000362c"
NOTICE_A = "00000000-0000-4000-8000-00000000362d"
SESSION_SECRET = "fictional-post3640-session-secret"
BASE_URL = "http://example.edu"
HTML_HEADERS = {"Accept": "text/html,application/xhtml+xml;q=0.9"}

TX_IDLE = psycopg.pq.TransactionStatus.IDLE
TX_ACTIVE = psycopg.pq.TransactionStatus.ACTIVE
TX_INTRANS = psycopg.pq.TransactionStatus.INTRANS
TX_INERROR = psycopg.pq.TransactionStatus.INERROR
TX_UNKNOWN = psycopg.pq.TransactionStatus.UNKNOWN


def _forbid_db(*_args, **_kwargs):
    raise AssertionError("database path must not execute on refused input")


class _HostileRepr:
    def __repr__(self) -> str:
        raise AssertionError("untrusted __repr__ must never be invoked")

    def __str__(self) -> str:
        raise AssertionError("untrusted __str__ must never be invoked")


class _HostileBool:
    def __bool__(self) -> bool:
        raise AssertionError("untrusted __bool__ must never be invoked")


class _HostileEqTrue:
    def __eq__(self, _other) -> bool:
        return True


class _HostileEqBoom:
    def __eq__(self, _other) -> bool:
        raise ZeroDivisionError("untrusted __eq__ must never be invoked")


class _ForgedIntEnum(IntEnum):
    IDLE = 0
    INTRANS = 2


class _SpoofTxMeta(type):
    __hash__ = type.__hash__

    def __eq__(cls, other):
        return other is psycopg.pq.TransactionStatus or super().__eq__(other)


class _SpoofTxStatus(metaclass=_SpoofTxMeta):
    def __eq__(self, other):
        return True


class _StrSubclass(str):
    pass


class _SignedArtifactFixture:
    @staticmethod
    def build(rendered_body: str = "Fictional notice words for post-3640 witness."):
        art = {
            "recipient_count": 2,
            "criteria_version": "impact/v1",
            "snapshot_id": "00000000-0000-4000-8000-0000000036aa",
            "criteria_trace": {"rule": "building_occupants", "zone": "north-hall"},
            "sample": ["student-a@example.edu"],
            "sample_suppressed": False,
            "k_threshold": 5,
            "template_release": "notice-templates/v2",
            "template_id": "ordinary.urgent",
            "template_slots": {"campus": "Meridian Ridge University (synthetic)"},
            "instruction": "Move to north atrium.",
            "rendered_body": rendered_body,
            "link_rule": "append_url",
        }
        return art, artifact_hash(art)


class _TxCursor:
    def __init__(self, conn: "_TxConn") -> None:
        self._conn = conn
        self._row = None

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, query, params=None):
        sql = " ".join(str(query).split())
        if (
            not self._conn.autocommit
            and getattr(self._conn.info, "transaction_status", None) is TX_IDLE
        ):
            self._conn.info.transaction_status = TX_INTRANS
        self._conn.executed.append((sql, params))
        if sql == "SELECT spine.current_tenant()":
            self._row = (self._conn.session_tenant,)
            return
        if sql.startswith("SELECT set_config('app.tenant_id'"):
            self._conn.session_tenant = params[0] if params else None
            self._row = (self._conn.session_tenant,)
            return
        for needle, handler in self._conn.handlers:
            if needle in sql:
                if isinstance(handler, Exception):
                    raise handler
                self._row = handler(sql, params) if callable(handler) else handler
                return
        self._row = None

    def fetchone(self):
        return self._row


class _TxConn:
    def __init__(
        self,
        *,
        session_tenant: str | None = TENANT_A,
        autocommit: object = True,
        tx_status: object = TX_IDLE,
        closed: object = False,
        broken: object = False,
        include_info: bool = True,
        info_override: object = None,
        use_info_override: bool = False,
        include_autocommit: bool = True,
        handlers: list[tuple[str, object]] | None = None,
    ) -> None:
        self.session_tenant = session_tenant
        if include_autocommit:
            self.autocommit = autocommit
        self.closed = closed
        self.broken = broken
        if use_info_override:
            self.info = info_override
        elif include_info:
            self.info = SimpleNamespace(transaction_status=tx_status)
        self.handlers = list(handlers or [])
        self.executed: list[tuple[str, object]] = []
        self.tx_entries = 0

    def cursor(self):
        return _TxCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        self.tx_entries += 1
        info = getattr(self, "info", None)
        cur_status = getattr(info, "transaction_status", None) if info is not None else None
        was_outer = cur_status is TX_IDLE
        prev_status = cur_status
        if was_outer and info is not None:
            info.transaction_status = TX_INTRANS
        try:
            yield
        except BaseException:
            if info is not None:
                info.transaction_status = TX_IDLE if was_outer else prev_status
            raise
        else:
            if was_outer and info is not None:
                info.transaction_status = TX_IDLE


# ── [P1] #3626: Connection-Health & TransactionStatus Guard Hardening ────────


class Issue3626ConnectionHealthAndTxStatusTest(unittest.TestCase):
    """#3626 [P1]: Fail-closed connection health & exact identity TransactionStatus
    guards in `_tx_status`, `_receive_ordinary_web_report`, and `_notice_words`."""

    def setUp(self):
        self._env = mock.patch.dict(
            os.environ,
            {"SPINE_TENANT_ID": TENANT_A, "SPINE_SESSION_SECRET": SESSION_SECRET},
        )
        self._env.start()
        self.addCleanup(self._env.stop)

    def _call_receive(self, conn):
        return api._receive_ordinary_web_report(
            conn,
            tenant_id=TENANT_A,
            content_text="Fictional hallway light flickers.",
            reporter_ref=None,
            occurred_at=None,
        )

    def _call_notice_words(self, conn):
        return api._notice_words(conn, TENANT_A, DELIVERY_A, "notice_active", True)

    def test_closed_and_broken_non_false_refused_in_both_helpers_before_sql(self):
        bad_flags = (
            ("true", True),
            ("int_1", 1),
            ("int_0", 0),
            ("str_false", "false"),
            ("empty_str", ""),
            ("none", None),
            ("hostile_bool", _HostileBool()),
            ("leaf_mock_on_non_mock", mock.MagicMock()),
        )
        for attr in ("closed", "broken"):
            for label, bad_val in bad_flags:
                with self.subTest(fn="receive", attr=attr, val=label):
                    kwargs = {attr: bad_val}
                    conn = _TxConn(autocommit=True, tx_status=TX_IDLE, **kwargs)
                    with self.assertRaises(RuntimeError):
                        self._call_receive(conn)
                    self.assertEqual(conn.executed, [])
                    self.assertEqual(conn.tx_entries, 0)

                with self.subTest(fn="notice_words", attr=attr, val=label):
                    kwargs = {attr: bad_val}
                    conn = _TxConn(autocommit=True, tx_status=TX_IDLE, **kwargs)
                    with self.assertRaises(RuntimeError):
                        self._call_notice_words(conn)
                    self.assertEqual(conn.executed, [])
                    self.assertEqual(conn.tx_entries, 0)

    def test_exploding_properties_and_class_spoof_refused_without_toctou(self):
        class _ExplodingFlagConn(_TxConn):
            def __init__(self, fail_attr: str):
                super().__init__(autocommit=True, tx_status=TX_IDLE)
                self._fail_attr = fail_attr

            @property
            def closed(self):
                if self._fail_attr == "closed":
                    raise ZeroDivisionError("exploding closed")
                return False

            @closed.setter
            def closed(self, _v):
                pass

            @property
            def broken(self):
                if self._fail_attr == "broken":
                    raise ZeroDivisionError("exploding broken")
                return False

            @broken.setter
            def broken(self, _v):
                pass

        for attr in ("closed", "broken"):
            conn = _ExplodingFlagConn(attr)
            with self.subTest(fn="receive", attr=attr):
                with self.assertRaises(RuntimeError):
                    self._call_receive(conn)
                self.assertEqual(conn.executed, [])
            with self.subTest(fn="notice_words", attr=attr):
                with self.assertRaises(RuntimeError):
                    self._call_notice_words(conn)
                self.assertEqual(conn.executed, [])

        # Single-read check (no hasattr + getattr TOCTOU)
        class _CountingFlagConn(_TxConn):
            def __init__(self):
                super().__init__(autocommit=True, tx_status=TX_IDLE)
                self.closed_reads = 0
                self.broken_reads = 0

            @property
            def closed(self):
                self.closed_reads += 1
                return True if self.closed_reads == 1 else False

            @closed.setter
            def closed(self, _v):
                pass

            @property
            def broken(self):
                self.broken_reads += 1
                return False

            @broken.setter
            def broken(self, _v):
                pass

        counting = _CountingFlagConn()
        with self.assertRaises(RuntimeError):
            self._call_receive(counting)
        self.assertEqual(counting.closed_reads, 1)

        # `@property __class__ -> MagicMock` must NOT bypass closed/broken/tx_status checks!
        class _MockClassSpoof(_TxConn):
            @property
            def __class__(self):
                return mock.MagicMock

        spoof_closed = _MockClassSpoof(closed=True, autocommit=True, tx_status=TX_IDLE)
        spoof_active = _MockClassSpoof(closed=False, autocommit=True, tx_status=TX_ACTIVE)
        for label, bad_conn in (("spoof_closed", spoof_closed), ("spoof_active", spoof_active)):
            with self.subTest(case=label):
                with self.assertRaises(RuntimeError):
                    self._call_receive(bad_conn)
                with self.assertRaises(RuntimeError):
                    self._call_notice_words(bad_conn)

    def test_info_none_missing_and_non_exact_tx_status_refused_with_runtime_error(self):
        # conn is None
        with self.assertRaises(RuntimeError):
            self._call_receive(None)
        with self.assertRaises(RuntimeError):
            self._call_notice_words(None)

        # info is None or missing transaction_status -> RuntimeError (NEVER AttributeError)
        bad_info_conns = (
            ("info_none", _TxConn(use_info_override=True, info_override=None)),
            ("info_missing_tx_attr", _TxConn(use_info_override=True, info_override=SimpleNamespace())),
        )
        for label, conn in bad_info_conns:
            with self.subTest(fn="receive", case=label):
                with self.assertRaises(RuntimeError):
                    self._call_receive(conn)
                self.assertEqual(conn.executed, [])
            with self.subTest(fn="notice_words", case=label):
                with self.assertRaises(RuntimeError):
                    self._call_notice_words(conn)
                self.assertEqual(conn.executed, [])

        # Missing .info attribute in _receive_ordinary_web_report -> RuntimeError (not AttributeError)
        no_info_conn = _TxConn(include_info=False, autocommit=True)
        with self.assertRaises(RuntimeError):
            self._call_receive(no_info_conn)
        self.assertEqual(no_info_conn.executed, [])

        # Non-IDLE/INTRANS and non-exact TransactionStatus values (including IntEnum == spoofs)
        bad_statuses = (
            ("INERROR", TX_INERROR),
            ("ACTIVE", TX_ACTIVE),
            ("UNKNOWN", TX_UNKNOWN),
            ("none", None),
            ("raw_int_0", 0),
            ("raw_int_2", 2),
            ("float_2_0", 2.0),
            ("decimal_2", Decimal(2)),
            ("str_intrans", "INTRANS"),
            ("hostile_eq_true", _HostileEqTrue()),
            ("hostile_eq_boom", _HostileEqBoom()),
            ("forged_int_enum_idle", _ForgedIntEnum.IDLE),
            ("forged_int_enum_intrans", _ForgedIntEnum.INTRANS),
            ("metaclass_spoof_tx", _SpoofTxStatus()),
        )
        for autocommit in (True, False):
            for label, status in bad_statuses:
                with self.subTest(fn="receive", autocommit=autocommit, status=label):
                    conn = _TxConn(autocommit=autocommit, tx_status=status)
                    with self.assertRaises(RuntimeError):
                        self._call_receive(conn)
                    self.assertEqual(conn.executed, [])
                    self.assertEqual(conn.tx_entries, 0)

                with self.subTest(fn="notice_words", autocommit=autocommit, status=label):
                    conn = _TxConn(autocommit=autocommit, tx_status=status)
                    with self.assertRaises(RuntimeError):
                        self._call_notice_words(conn)
                    self.assertEqual(conn.executed, [])
                    self.assertEqual(conn.tx_entries, 0)

        # MagicMock conn with explicit bad leaf attributes MUST be refused (leaf-only tolerance)
        mm_closed = mock.MagicMock()
        mm_closed.closed = True
        mm_broken = mock.MagicMock()
        mm_broken.broken = 1
        mm_info_none = mock.MagicMock()
        mm_info_none.info = None
        mm_active = mock.MagicMock()
        mm_active.info.transaction_status = TX_ACTIVE
        mm_int = mock.MagicMock()
        mm_int.info.transaction_status = 2
        for label, bad_mm in (
            ("mm_closed", mm_closed),
            ("mm_broken", mm_broken),
            ("mm_info_none", mm_info_none),
            ("mm_active", mm_active),
            ("mm_int", mm_int),
        ):
            with self.subTest(magic_mock=label):
                with self.assertRaises(RuntimeError):
                    self._call_notice_words(bad_mm)
                with self.assertRaises(RuntimeError):
                    self._call_receive(bad_mm)

    def test_receive_ordinary_web_report_requires_exact_true_autocommit_when_idle(self):
        for label, bad_ac in (
            ("false", False),
            ("int_1", 1),
            ("int_0", 0),
            ("str_false", "false"),
            ("str_true", "true"),
            ("none", None),
            ("hostile_bool", _HostileBool()),
        ):
            with self.subTest(autocommit=label):
                conn = _TxConn(autocommit=bad_ac, tx_status=TX_IDLE)
                with self.assertRaises(ValueError):
                    self._call_receive(conn)
                self.assertEqual(conn.executed, [])
                self.assertEqual(conn.tx_entries, 0)

        missing_ac = _TxConn(include_autocommit=False, tx_status=TX_IDLE)
        with self.assertRaises(ValueError):
            self._call_receive(missing_ac)
        self.assertEqual(missing_ac.executed, [])

        # Non-bool autocommit even under INTRANS fails closed with RuntimeError.
        bad_ac_in_tx = _TxConn(autocommit="false", tx_status=TX_INTRANS)
        with self.assertRaises(RuntimeError):
            self._call_receive(bad_ac_in_tx)
        self.assertEqual(bad_ac_in_tx.executed, [])

    def test_positive_controls_idle_and_intrans_succeed_cleanly(self):
        art, digest = _SignedArtifactFixture.build()
        for label, ac, status in (
            ("idle_autocommit_true", True, TX_IDLE),
            ("idle_autocommit_false", False, TX_IDLE),
            ("intrans_autocommit_false", False, TX_INTRANS),
        ):
            with self.subTest(fn="notice_words", case=label):
                conn = _TxConn(
                    autocommit=ac,
                    tx_status=status,
                    handlers=[
                        ("FROM spine.tenants", (True,)),
                        (
                            "FROM spine.delivery_projections",
                            (
                                NOTICE_A,
                                False,
                                art,
                                digest,
                                art["template_release"],
                                art["template_id"],
                                art["template_slots"],
                                art["instruction"],
                                [],
                            ),
                        ),
                    ],
                )
                said = self._call_notice_words(conn)
                self.assertEqual(said.words, art["rendered_body"])
                self.assertIsNone(said.withheld)
                self.assertEqual(conn.info.transaction_status, status)

        # Positive control for _receive_ordinary_web_report with autocommit=True IDLE
        conn_idle = _TxConn(
            autocommit=True,
            tx_status=TX_IDLE,
            handlers=[("SELECT c.overlay, t.synthetic", ("none", True))],
        )
        with (
            mock.patch.object(
                api,
                "submit_report",
                return_value={"disposition": "admitted", "card_id": CARD_A, "report_id": REPORT_A},
            ),
            mock.patch.object(api, "_safety_line_elevated_on", return_value=False),
        ):
            out = self._call_receive(conn_idle)
        self.assertEqual(out.response.disposition, "admitted")
        self.assertEqual(conn_idle.info.transaction_status, TX_IDLE)
        self.assertGreaterEqual(conn_idle.tx_entries, 1)


# ── [P1] #3628: _verified_console_operator Hardening ─────────────────────────


class Issue3628VerifiedConsoleOperatorTest(unittest.TestCase):
    """#3628 [P1]: Single-snapshot, exact-str, handle/visibility validation in
    `_verified_console_operator` without forbidden reflective dunders."""

    def setUp(self):
        self._env = mock.patch.dict(
            os.environ,
            {"SPINE_TENANT_ID": TENANT_A, "SPINE_SESSION_SECRET": SESSION_SECRET},
        )
        self._env.start()
        self.addCleanup(self._env.stop)
        self.client = TestClient(api.app, base_url=BASE_URL, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

    def _override_operator(self, op):
        prev = api.app.dependency_overrides.copy()
        api.app.dependency_overrides[session.require_operator] = lambda: op
        self.addCleanup(
            lambda: (api.app.dependency_overrides.clear(), api.app.dependency_overrides.update(prev))
        )

    def _assert_403_no_db(self, bad_op, *, label: str):
        self._override_operator(bad_op)
        with (
            mock.patch.object(api, "_conn", side_effect=_forbid_db),
            mock.patch.object(api, "read_queue", side_effect=_forbid_db),
            mock.patch.object(api, "read_evidence", side_effect=_forbid_db),
            mock.patch.object(api.access, "seal", side_effect=_forbid_db),
        ):
            r_q = self.client.get("/api/console/queue")
            r_e = self.client.get(f"/api/console/cards/{CARD_A}/evidence")
        self.assertEqual(r_q.status_code, 403, f"{label} queue: {r_q.status_code} {r_q.text}")
        self.assertEqual(r_e.status_code, 403, f"{label} evidence: {r_e.status_code} {r_e.text}")
        self.assertEqual(
            r_q.json(),
            {"detail": "operator session is not valid for this campus"},
            f"{label} queue detail leaked/changed",
        )
        self.assertEqual(
            r_e.json(),
            {"detail": "operator session is not valid for this campus"},
            f"{label} evidence detail leaked/changed",
        )

    def test_hollow_partial_deleted_and_corrupted_witnessed_operator_return_403(self):
        hollow = object.__new__(session.WitnessedOperator)

        partial_no_handle = session.WitnessedOperator.model_construct(
            operator_id=OPERATOR_A,
            tenant_id=TENANT_A,
            display_name="Fictional Ops",
            campus="Meridian Ridge",
        )
        partial_only_ids = session.WitnessedOperator.model_construct(
            operator_id=OPERATOR_A,
            tenant_id=TENANT_A,
        )

        deleted_handle = session.WitnessedOperator(
            operator_id=OPERATOR_A,
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        del deleted_handle.handle

        corrupted_extra = session.WitnessedOperator(
            operator_id=OPERATOR_A,
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        corrupted_extra.__pydantic_extra__ = 123
        del corrupted_extra.handle

        for label, bad_op in (
            ("hollow_object_new", hollow),
            ("partial_no_handle", partial_no_handle),
            ("partial_only_ids", partial_only_ids),
            ("deleted_handle", deleted_handle),
            ("corrupted_pydantic_extra", corrupted_extra),
        ):
            with self.subTest(case=label):
                self._assert_403_no_db(bad_op, label=label)

    def test_non_str_hostile_repr_and_uuid_objects_rejected_403_before_uuid_check(self):
        uninit_uuid = object.__new__(uuid.UUID)
        base_fields = {
            "operator_id": OPERATOR_A,
            "tenant_id": TENANT_A,
            "handle": "ops-fictional",
            "display_name": "Fictional Ops",
            "campus": "Meridian Ridge",
        }
        cases = (
            ("tenant_hostile_repr", {**base_fields, "tenant_id": _HostileRepr()}),
            ("operator_hostile_repr", {**base_fields, "operator_id": _HostileRepr()}),
            ("tenant_uninit_uuid", {**base_fields, "tenant_id": uninit_uuid}),
            ("operator_uninit_uuid", {**base_fields, "operator_id": uninit_uuid}),
            ("tenant_uuid_obj", {**base_fields, "tenant_id": uuid.UUID(TENANT_A)}),
            ("operator_uuid_obj", {**base_fields, "operator_id": uuid.UUID(OPERATOR_A)}),
            ("tenant_str_subclass", {**base_fields, "tenant_id": _StrSubclass(TENANT_A)}),
            ("operator_str_subclass", {**base_fields, "operator_id": _StrSubclass(OPERATOR_A)}),
            ("tenant_urn_uuid", {**base_fields, "tenant_id": f"urn:uuid:{TENANT_A}"}),
            ("operator_urn_uuid", {**base_fields, "operator_id": f"urn:uuid:{OPERATOR_A}"}),
            ("handle_str_subclass", {**base_fields, "handle": _StrSubclass("ops-fictional")}),
            ("display_name_str_subclass", {**base_fields, "display_name": _StrSubclass("Fictional Ops")}),
            ("campus_str_subclass", {**base_fields, "campus": _StrSubclass("Meridian Ridge")}),
        )
        for label, fields in cases:
            with self.subTest(case=label):
                bad_op = session.WitnessedOperator.model_construct(**fields)
                self._assert_403_no_db(bad_op, label=label)

    def test_invalid_handle_display_name_and_campus_rejected_403_before_db(self):
        base_fields = {
            "operator_id": OPERATOR_A,
            "tenant_id": TENANT_A,
            "handle": "ops-fictional",
            "display_name": "Fictional Ops",
            "campus": "Meridian Ridge",
        }
        cases = (
            ("handle_empty", {**base_fields, "handle": ""}),
            ("handle_space", {**base_fields, "handle": "bad handle"}),
            ("handle_too_long", {**base_fields, "handle": "a" * 65}),
            ("handle_newline", {**base_fields, "handle": "ops-fictional\n"}),
            ("handle_nul", {**base_fields, "handle": "ops\x00fictional"}),
            ("handle_non_ascii", {**base_fields, "handle": "ops-café"}),
            ("handle_zwsp", {**base_fields, "handle": "\u200b"}),
            ("display_name_empty", {**base_fields, "display_name": ""}),
            ("display_name_spaces", {**base_fields, "display_name": "   "}),
            ("display_name_zwsp", {**base_fields, "display_name": "\u200b"}),
            ("display_name_newline", {**base_fields, "display_name": "Fictional\nOps"}),
            ("display_name_bidi", {**base_fields, "display_name": "Fictional \u202eOps"}),
            ("display_name_surrogate", {**base_fields, "display_name": "Fictional\ud800Ops"}),
            ("campus_empty", {**base_fields, "campus": ""}),
            ("campus_zwsp", {**base_fields, "campus": "\u200b"}),
            ("campus_newline", {**base_fields, "campus": "Meridian\nRidge"}),
            ("campus_nul", {**base_fields, "campus": "Meridian\x00Ridge"}),
        )
        for label, fields in cases:
            with self.subTest(case=label):
                bad_op = session.WitnessedOperator.model_construct(**fields)
                self._assert_403_no_db(bad_op, label=label)

    def test_valid_operator_snapshotted_once_and_app_has_zero_forbidden_dunders(self):
        op = session.WitnessedOperator(
            operator_id=OPERATOR_A.upper(),
            handle="a" * 64,
            display_name="Fictional Duty Lead",
            tenant_id=TENANT_A.upper(),
            campus="Meridian Ridge University (synthetic)",
        )
        tid, seat = api._verified_console_operator(op)
        self.assertEqual(tid, TENANT_A)
        self.assertIsNot(seat, op)
        self.assertIs(type(seat), session.WitnessedOperator)
        self.assertEqual(seat.operator_id, OPERATOR_A)
        self.assertEqual(seat.tenant_id, TENANT_A)
        self.assertEqual(seat.handle, "a" * 64)
        self.assertEqual(seat.display_name, "Fictional Duty Lead")
        self.assertEqual(seat.campus, "Meridian Ridge University (synthetic)")

        # Mutating the input instance after verification must not mutate the returned seat.
        op.handle = "mutated-handle"
        self.assertEqual(seat.handle, "a" * 64)

        # Route-census AST guard on packages/spine/api/app.py
        app_path = pathlib.Path(api.__file__)
        tree = ast.parse(app_path.read_text(encoding="utf-8"))
        forbidden_attrs = {"__getattribute__", "__dict__", "__module__", "__setattr__"}
        forbidden_names = {"vars", "lru_cache"}
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute):
                self.assertNotIn(
                    node.attr,
                    forbidden_attrs,
                    f"forbidden reflective attribute {node.attr!r} at app.py:{node.lineno}",
                )
            elif isinstance(node, ast.Name):
                self.assertNotIn(
                    node.id,
                    forbidden_names,
                    f"forbidden symbol {node.id!r} at app.py:{node.lineno}",
                )
            elif isinstance(node, ast.Constant) and node.value == "human":
                self.fail(f"forbidden exact literal 'human' at app.py:{node.lineno}")


# ── [P1] #3629: GET /r/{receipt} Pre-HMAC Canonical Tenant Check ─────────────


class Issue3629ReportReadTenantOracleTest(unittest.TestCase):
    """#3629 [P1]: `GET /r/{receipt}` calls `_env_tenant_id()` strictly before
    `receipt_door.read()`, eliminating the 404-vs-500 cryptographic MAC oracle."""

    def setUp(self):
        self.client = TestClient(api.app, base_url=BASE_URL, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

    def test_urn_uuid_and_malformed_env_tenant_return_uniform_500_before_mac_read(self):
        with mock.patch.dict(
            os.environ,
            {"SPINE_TENANT_ID": TENANT_A, "SPINE_SESSION_SECRET": SESSION_SECRET},
        ):
            valid_receipt = receipt_door.token(TENANT_A, REPORT_A)
        forged_43 = "A" * 43
        short_receipt = "fictional-short-link"

        bad_tenants = (
            ("urn_uuid", f"urn:uuid:{TENANT_A}"),
            ("malformed", "not-a-uuid"),
            ("empty", ""),
            ("padded", f" {TENANT_A} "),
        )
        for t_label, bad_tenant in bad_tenants:
            for hdr_label, headers in (("html", HTML_HEADERS), ("default", {})):
                statuses = []
                with (
                    mock.patch.dict(
                        os.environ,
                        {"SPINE_TENANT_ID": bad_tenant, "SPINE_SESSION_SECRET": SESSION_SECRET},
                    ),
                    mock.patch.object(api.receipt_door, "read", wraps=receipt_door.read) as read_spy,
                    mock.patch.object(api, "_conn", side_effect=_forbid_db),
                ):
                    for r_label, tok in (
                        ("valid_signed", valid_receipt),
                        ("forged_43", forged_43),
                        ("short", short_receipt),
                    ):
                        resp = self.client.get(f"/r/{tok}", headers=headers)
                        statuses.append((r_label, resp.status_code))
                with self.subTest(tenant=t_label, headers=hdr_label):
                    self.assertEqual(
                        statuses,
                        [("valid_signed", 500), ("forged_43", 500), ("short", 500)],
                        f"404-vs-500 MAC oracle under {t_label}: {statuses}",
                    )
                    self.assertEqual(
                        read_spy.call_count,
                        0,
                        "receipt_door.read ran before _env_tenant_id()",
                    )

    def test_canonical_env_tenant_canonicalizes_uppercase_before_receipt_door_read(self):
        with mock.patch.dict(
            os.environ,
            {"SPINE_TENANT_ID": TENANT_A, "SPINE_SESSION_SECRET": SESSION_SECRET},
        ):
            forged_43 = "A" * 43
        seen_tenants: list[str] = []

        def _spy_read(tok, tenant, domain=receipt_door._DOMAIN):
            seen_tenants.append(tenant)
            return None

        with (
            mock.patch.dict(
                os.environ,
                {"SPINE_TENANT_ID": TENANT_A.upper(), "SPINE_SESSION_SECRET": SESSION_SECRET},
            ),
            mock.patch.object(api.receipt_door, "read", side_effect=_spy_read),
            mock.patch.object(api, "_conn", side_effect=_forbid_db),
        ):
            resp = self.client.get(f"/r/{forged_43}", headers=HTML_HEADERS)
        self.assertEqual(resp.status_code, 404)
        self.assertEqual(seen_tenants, [TENANT_A, TENANT_A])


# ── [P2] #3630: validation_refused, RosterIn._endpoint, & _safety_line_elevated ─


class Issue3630ValidationRefusedAndSafetyLineTest(unittest.TestCase):
    """#3630 [P2]: `validation_refused` / `RosterIn._endpoint` codec & surrogate
    sanitization + `_safety_line_elevated` / `_safety_line_elevated_on` hardening."""

    def setUp(self):
        self._env = mock.patch.dict(
            os.environ,
            {"SPINE_TENANT_ID": TENANT_A, "SPINE_SESSION_SECRET": SESSION_SECRET},
        )
        self._env.start()
        self.addCleanup(self._env.stop)
        self.client = TestClient(api.app, base_url=BASE_URL, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

    def _override_valid_operator(self):
        op = session.WitnessedOperator(
            operator_id=OPERATOR_A,
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        prev = api.app.dependency_overrides.copy()
        api.app.dependency_overrides[session.require_operator] = lambda: op
        self.addCleanup(
            lambda: (api.app.dependency_overrides.clear(), api.app.dependency_overrides.update(prev))
        )

    def test_roster_endpoint_surrogate_and_nul_refused_422_without_codec_leak(self):
        # Direct model check: lone surrogate raises plain ValueError, never UnicodeEncodeError.
        with self.assertRaises(ValueError) as exc_cm:
            oncall_roster.RosterIn._endpoint("\ud800")
        self.assertIs(type(exc_cm.exception), ValueError)
        self.assertNotIn("codec can't encode", str(exc_cm.exception))

        self._override_valid_operator()
        probes = (
            ("primary_surrogate", b'{"primary_ref":"nr-oncall","primary_endpoint":"\\ud800"}'),
            (
                "backup_surrogate",
                b'{"primary_ref":"nr-oncall","primary_endpoint":"+12015550161",'
                b'"backup_ref":"nr-backup","backup_endpoint":"\\ud800"}',
            ),
            ("primary_nul", b'{"primary_ref":"nr-oncall","primary_endpoint":"+12015550161\\u0000"}'),
        )
        with mock.patch.object(oncall_roster, "_conn", side_effect=_forbid_db):
            for label, raw_body in probes:
                with self.subTest(case=label):
                    resp = self.client.put(
                        "/api/console/oncall/roster",
                        content=raw_body,
                        headers={"content-type": "application/json"},
                    )
                    self.assertEqual(resp.status_code, 422, resp.text)
                    self.assertNotIn("codec can't encode", resp.text.lower())
                    self.assertNotIn("surrogates not allowed", resp.text.lower())
                    detail = resp.json()["detail"]
                    self.assertTrue(detail)
                    for item in detail:
                        self.assertEqual(set(item.keys()), {"type", "loc", "msg"})

    def test_validation_refused_scrubs_subclasses_codec_msgs_oversized_and_raw_surrogates(self):
        scope = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": "http",
            "path": "/api/console/session/login",
            "raw_path": b"/api/console/session/login",
            "query_string": b"",
            "headers": [],
            "endpoint": None,
        }
        req = Request(scope)

        bad_errors = (
            (
                "unicode_encode_error_ctx",
                {
                    "type": "value_error",
                    "loc": ("body", "primary_endpoint"),
                    "msg": "Value error, 'utf-8' codec can't encode character '\\ud800' in position 0: surrogates not allowed",
                    "ctx": {"error": UnicodeEncodeError("utf-8", "\ud800", 0, 1, "surrogates not allowed")},
                },
            ),
            (
                "codec_msg_without_ctx",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": "Value error, 'utf-8' codec can't encode character '\\ud800' in position 0: surrogates not allowed",
                },
            ),
            (
                "raw_lone_surrogate_msg",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": "Value error, rejected raw \ud800 surrogate",
                },
            ),
            (
                "oversized_msg",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": "Value error, " + "x" * 600,
                },
            ),
            (
                "json_decode_error_subclass",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": "Value error, Expecting value: line 1 column 1",
                    "ctx": {"error": json.JSONDecodeError("Expecting value", "x", 0)},
                },
            ),
            (
                "multiline_control_msg",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": "Value error, line one\nline two",
                },
            ),
            (
                "bidi_override_msg",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": "Value error, spoofing \u202e text",
                },
            ),
        )
        for label, err_dict in bad_errors:
            with self.subTest(case=label):
                exc = RequestValidationError([err_dict])
                resp = asyncio.run(api.validation_refused(req, exc))
                self.assertEqual(resp.status_code, 422)
                decoded = json.loads(resp.body.decode("utf-8"))
                self.assertEqual(
                    decoded,
                    {"detail": [{"type": "value_error", "loc": ["body"], "msg": "Invalid input."}]},
                )

        # Positive control: exact ValueError with clean bounded message passes through.
        clean_exc = RequestValidationError([
            {
                "type": "value_error",
                "loc": ("body", "primary_ref"),
                "msg": "Value error, a seat ref is 1-64 visible ASCII characters",
                "ctx": {"error": ValueError("a seat ref is 1-64 visible ASCII characters")},
            }
        ])
        clean_resp = asyncio.run(api.validation_refused(req, clean_exc))
        self.assertEqual(clean_resp.status_code, 422)
        self.assertEqual(
            json.loads(clean_resp.body.decode("utf-8")),
            {
                "detail": [
                    {
                        "type": "value_error",
                        "loc": ["body"],
                        "msg": "Value error, a seat ref is 1-64 visible ASCII characters",
                    }
                ]
            },
        )

    def test_safety_line_elevated_honors_is_open_patch_non_bool_and_autocommit_false_idle(self):
        def _run_with_conn(conn):
            @contextlib.contextmanager
            def _fake_conn():
                yield conn

            return _fake_conn

        # 1. Patching DbProviderHealth.is_open directly MUST be honored (not bypassed!).
        stub_conn = _TxConn(
            autocommit=False,
            tx_status=TX_IDLE,
            handlers=[("FROM spine.provider_health", (False,))],
        )
        with (
            mock.patch.object(api, "_conn", _run_with_conn(stub_conn)),
            mock.patch.object(api, "health_provider", return_value="anthropic"),
            mock.patch.object(
                api.DbProviderHealth,
                "is_open",
                new_callable=mock.PropertyMock,
                side_effect=RuntimeError("injected is_open fault"),
            ),
        ):
            self.assertTrue(api._safety_line_elevated())
        self.assertEqual(stub_conn.info.transaction_status, TX_IDLE)

        # 2. Non-bool is_open (from patched property OR patched class) fails toward open (True)
        #    and never 500s GET /api/intake/safety-posture or POST /api/reports!
        for label, non_bool in (
            ("none", None),
            ("int_0", 0),
            ("int_1", 1),
            ("str_false", "false"),
            ("empty_str", ""),
            ("object", object()),
        ):
            with self.subTest(patched_property=label):
                c = _TxConn(autocommit=False, tx_status=TX_IDLE)
                with (
                    mock.patch.object(api, "_conn", _run_with_conn(c)),
                    mock.patch.object(api, "health_provider", return_value="anthropic"),
                    mock.patch.object(
                        api.DbProviderHealth,
                        "is_open",
                        new_callable=mock.PropertyMock,
                        return_value=non_bool,
                    ),
                ):
                    got = api._safety_line_elevated()
                    self.assertIs(got, True)
                    resp = self.client.get("/api/intake/safety-posture")
                    self.assertEqual(resp.status_code, 200, resp.text)
                    self.assertEqual(resp.json(), {"elevate_safety_line": True})
                self.assertEqual(c.info.transaction_status, TX_IDLE)

        # 3. Patched DbProviderHealth class with autocommit=False IDLE where health_provider(conn)
        #    executes SQL MUST stay wrapped inside conn.transaction() -> conn ends IDLE!
        class _FakeHealthClass:
            def __init__(self, connect, provider):
                self._connect = connect
                self.provider = provider

            @property
            def is_open(self):
                return False

        def _querying_health_provider(conn):
            with conn.cursor() as cur:
                cur.execute("SELECT provider FROM spine.model_routes LIMIT 1")
            return "anthropic"

        ac_false_conn = _TxConn(autocommit=False, tx_status=TX_IDLE)
        with (
            mock.patch.object(api, "_conn", _run_with_conn(ac_false_conn)),
            mock.patch.object(api, "health_provider", side_effect=_querying_health_provider),
            mock.patch.object(api, "DbProviderHealth", _FakeHealthClass),
        ):
            self.assertIs(api._safety_line_elevated(), False)
        self.assertEqual(
            ac_false_conn.info.transaction_status,
            TX_IDLE,
            "_safety_line_elevated leaked IDLE -> INTRANS on autocommit=False",
        )
        self.assertEqual(ac_false_conn.tx_entries, 1)

        # 4. Patched DbProviderHealth class returning None -> True (fail toward open, not 500)
        class _NoneHealthClass:
            def __init__(self, connect, provider):
                pass

            @property
            def is_open(self):
                return None

        c_none = _TxConn(autocommit=False, tx_status=TX_IDLE)
        with (
            mock.patch.object(api, "_conn", _run_with_conn(c_none)),
            mock.patch.object(api, "health_provider", return_value="anthropic"),
            mock.patch.object(api, "DbProviderHealth", _NoneHealthClass),
        ):
            self.assertIs(api._safety_line_elevated(), True)
            resp = self.client.get("/api/intake/safety-posture")
            self.assertEqual(resp.status_code, 200, resp.text)
            self.assertEqual(resp.json(), {"elevate_safety_line": True})
        self.assertEqual(c_none.info.transaction_status, TX_IDLE)

    def test_safety_line_elevated_on_fails_toward_open_on_non_bool_row(self):
        for label, bad_row in (
            ("none_cell", (None,)),
            ("int_0_cell", (0,)),
            ("int_1_cell", (1,)),
            ("str_false_cell", ("false",)),
            ("empty_str_cell", ("",)),
            ("empty_tuple", ()),
            ("object_cell", (object(),)),
        ):
            with self.subTest(row=label):
                conn = _TxConn(
                    autocommit=False,
                    tx_status=TX_IDLE,
                    handlers=[("FROM spine.provider_health", bad_row)],
                )
                with mock.patch.object(api, "health_provider", return_value="anthropic"):
                    got = api._safety_line_elevated_on(conn)
                self.assertIs(got, True, f"non-bool cell {bad_row!r} must elevate to True")
                self.assertEqual(conn.info.transaction_status, TX_IDLE)

        # Positive controls: (False,) -> False, (True,) -> True, None -> False
        for label, row, expected in (
            ("false_cell", (False,), False),
            ("true_cell", (True,), True),
            ("no_row", None, False),
        ):
            with self.subTest(positive=label):
                conn = _TxConn(
                    autocommit=False,
                    tx_status=TX_IDLE,
                    handlers=[("FROM spine.provider_health", row)],
                )
                with mock.patch.object(api, "health_provider", return_value="anthropic"):
                    got = api._safety_line_elevated_on(conn)
                self.assertIs(got, expected)
                self.assertEqual(conn.info.transaction_status, TX_IDLE)


if __name__ == "__main__":
    unittest.main()
