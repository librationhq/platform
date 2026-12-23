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
from pydantic import ValidationError

from packages.spine.api import app as api
from packages.spine.api import oncall_roster, receipt_door, session
from packages.spine.notify.compose import artifact_hash
from packages.spine.understand.health_store import DbProviderHealth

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


class _SpoofNonCallableMockLeaf:
    """Adversarial leaf object spoofing `__class__ -> NonCallableMock` (`M01`)."""

    @property
    def __class__(self):
        return mock.NonCallableMock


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
        info = getattr(self._conn, "info", None)
        if (
            getattr(self._conn, "autocommit", True) is False
            and info is not None
            and getattr(info, "transaction_status", None) is TX_IDLE
        ):
            info.transaction_status = TX_INTRANS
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

        # Single-read TOCTOU checks across ALL 5 connection attributes (`closed`,
        # `broken`, `info`, `transaction_status`, `autocommit`).
        class _CountingInfo:
            def __init__(self, status=TX_IDLE, *, explode: bool = False):
                self._status = status
                self._explode = explode
                self.tx_reads = 0

            @property
            def transaction_status(self):
                self.tx_reads += 1
                if self._explode:
                    raise ZeroDivisionError("exploding transaction_status")
                return self._status

        class _CountingConn(_TxConn):
            def __init__(
                self,
                *,
                closed_val=False,
                broken_val=False,
                info_obj=None,
                autocommit_val=True,
                explode_attr: str | None = None,
                omit_info: bool = False,
            ):
                super().__init__(autocommit=True, tx_status=TX_IDLE)
                self._closed_val = closed_val
                self._broken_val = broken_val
                self._info_obj = info_obj
                self._autocommit_val = autocommit_val
                self._explode_attr = explode_attr
                self._omit_info = omit_info
                self.closed_reads = 0
                self.broken_reads = 0
                self.info_reads = 0
                self.autocommit_reads = 0

            @property
            def closed(self):
                self.closed_reads += 1
                if self._explode_attr == "closed":
                    raise ZeroDivisionError("exploding closed")
                return self._closed_val if self.closed_reads == 1 else False

            @closed.setter
            def closed(self, _v):
                pass

            @property
            def broken(self):
                self.broken_reads += 1
                if self._explode_attr == "broken":
                    raise ZeroDivisionError("exploding broken")
                return self._broken_val if self.broken_reads == 1 else False

            @broken.setter
            def broken(self, _v):
                pass

            @property
            def info(self):
                self.info_reads += 1
                if self._omit_info:
                    raise AttributeError("no info")
                if self._explode_attr == "info":
                    raise ZeroDivisionError("exploding info")
                return self._info_obj

            @info.setter
            def info(self, _v):
                pass

            @property
            def autocommit(self):
                self.autocommit_reads += 1
                if self._explode_attr == "autocommit":
                    raise ZeroDivisionError("exploding autocommit")
                return self._autocommit_val

            @autocommit.setter
            def autocommit(self, _v):
                pass

        # Single-read checks on closed, broken, info, transaction_status, autocommit
        c_closed = _CountingConn(closed_val=True, info_obj=_CountingInfo(TX_IDLE))
        with self.assertRaises(RuntimeError):
            self._call_receive(c_closed)
        self.assertEqual(c_closed.closed_reads, 1)

        c_broken = _CountingConn(broken_val=True, info_obj=_CountingInfo(TX_IDLE))
        with self.assertRaises(RuntimeError):
            self._call_receive(c_broken)
        self.assertEqual(c_broken.closed_reads, 1)
        self.assertEqual(c_broken.broken_reads, 1)

        c_info_none = _CountingConn(info_obj=None)
        with self.assertRaises(RuntimeError):
            self._call_receive(c_info_none)
        self.assertEqual(c_info_none.info_reads, 1)

        bad_tx_info = _CountingInfo(TX_ACTIVE)
        c_tx = _CountingConn(info_obj=bad_tx_info)
        with self.assertRaises(RuntimeError):
            self._call_receive(c_tx)
        self.assertEqual(c_tx.info_reads, 1)
        self.assertEqual(bad_tx_info.tx_reads, 1)

        ok_info = _CountingInfo(TX_IDLE)
        c_ac = _CountingConn(info_obj=ok_info, autocommit_val=False)
        with self.assertRaises(ValueError):
            self._call_receive(c_ac)
        self.assertEqual(c_ac.closed_reads, 1)
        self.assertEqual(c_ac.broken_reads, 1)
        self.assertEqual(c_ac.info_reads, 1)
        self.assertEqual(ok_info.tx_reads, 1)
        self.assertEqual(c_ac.autocommit_reads, 1)

        # Exploding properties on info, transaction_status, and autocommit (M08/M11/M13/M18)
        c_exp_info = _CountingConn(explode_attr="info")
        with self.assertRaises(RuntimeError):
            self._call_receive(c_exp_info)
        with self.assertRaises(RuntimeError):
            self._call_notice_words(c_exp_info)

        c_exp_tx = _CountingConn(info_obj=_CountingInfo(explode=True))
        with self.assertRaises(RuntimeError):
            self._call_receive(c_exp_tx)
        with self.assertRaises(RuntimeError):
            self._call_notice_words(c_exp_tx)

        class _NoInfoExplodingAcConn:
            closed = False
            broken = False

            def __init__(self):
                self.ac_reads = 0

            @property
            def autocommit(self):
                self.ac_reads += 1
                raise ZeroDivisionError("exploding autocommit")

        c_exp_ac_no_info = _NoInfoExplodingAcConn()
        with self.assertRaises(RuntimeError):
            self._call_notice_words(c_exp_ac_no_info)
        self.assertEqual(c_exp_ac_no_info.ac_reads, 1)

        c_exp_ac_idle = _CountingConn(info_obj=_CountingInfo(TX_IDLE), explode_attr="autocommit")
        with self.assertRaises(RuntimeError):
            self._call_receive(c_exp_ac_idle)

        # `@property __class__ -> NonCallableMock` spoofs must NEVER bypass `_is_mock_obj` (M01)!
        class _MockClassSpoof(_TxConn):
            @property
            def __class__(self):
                return mock.NonCallableMock

        spoof_cases = (
            ("spoof_conn_closed_true", _MockClassSpoof(closed=True, autocommit=True, tx_status=TX_IDLE)),
            ("spoof_conn_tx_active", _MockClassSpoof(closed=False, autocommit=True, tx_status=TX_ACTIVE)),
            ("spoof_conn_mock_closed", _MockClassSpoof(closed=mock.MagicMock(), autocommit=True, tx_status=TX_IDLE)),
            ("spoof_conn_mock_broken", _MockClassSpoof(broken=mock.MagicMock(), autocommit=True, tx_status=TX_IDLE)),
            (
                "spoof_conn_mock_info",
                _MockClassSpoof(use_info_override=True, info_override=mock.MagicMock(), autocommit=True),
            ),
        )
        for label, bad_conn in spoof_cases:
            with self.subTest(case=label):
                with self.assertRaises(RuntimeError):
                    self._call_receive(bad_conn)
                with self.assertRaises(RuntimeError):
                    self._call_notice_words(bad_conn)

        # Genuine MagicMock with `@property __class__ -> NonCallableMock` spoofed leaves (M01)!
        mm_spoof_closed = mock.MagicMock()
        mm_spoof_closed.closed = _SpoofNonCallableMockLeaf()
        mm_spoof_broken = mock.MagicMock()
        mm_spoof_broken.broken = _SpoofNonCallableMockLeaf()
        mm_spoof_info = mock.MagicMock()
        mm_spoof_info.info = _SpoofNonCallableMockLeaf()
        mm_spoof_tx = mock.MagicMock()
        mm_spoof_tx.info.transaction_status = _SpoofNonCallableMockLeaf()
        for label, bad_mm in (
            ("mm_spoof_closed", mm_spoof_closed),
            ("mm_spoof_broken", mm_spoof_broken),
            ("mm_spoof_info", mm_spoof_info),
            ("mm_spoof_tx", mm_spoof_tx),
        ):
            with self.subTest(case=label):
                with self.assertRaises(RuntimeError):
                    self._call_receive(bad_mm)
                with self.assertRaises(RuntimeError):
                    self._call_notice_words(bad_mm)

        mm_spoof_ac_idle = mock.MagicMock()
        mm_spoof_ac_idle.autocommit = _SpoofNonCallableMockLeaf()
        with self.assertRaises(ValueError):
            self._call_receive(mm_spoof_ac_idle)

        mm_spoof_ac_intrans = mock.MagicMock()
        mm_spoof_ac_intrans.info.transaction_status = TX_INTRANS
        mm_spoof_ac_intrans.autocommit = _SpoofNonCallableMockLeaf()
        with self.assertRaises(RuntimeError):
            self._call_receive(mm_spoof_ac_intrans)

    def test_f1_property_descriptor_slot_getattr_and_getattribute_attribute_errors_fail_closed(self):
        # F1a: @property raising AttributeError on closed/broken must NEVER be swallowed to _UNSET.
        class _PropAttrErrClosed(_TxConn):
            @property
            def closed(self):
                raise AttributeError("broken closed property")

            @closed.setter
            def closed(self, _v):
                pass

        class _PropAttrErrBroken(_TxConn):
            @property
            def broken(self):
                raise AttributeError("broken flag property")

            @broken.setter
            def broken(self, _v):
                pass

        # F1b: @property raising AttributeError on info or transaction_status fails closed.
        class _PropAttrErrInfo(_TxConn):
            @property
            def info(self):
                raise AttributeError("broken info property")

            @info.setter
            def info(self, _v):
                pass

        class _PropAttrErrTxInfo:
            @property
            def transaction_status(self):
                raise AttributeError("broken tx_status property")

        # F1c: @property raising AttributeError on autocommit fails closed with RuntimeError.
        class _PropAttrErrAcNoInfo:
            closed = False
            broken = False

            @property
            def autocommit(self):
                raise AttributeError("broken autocommit property")

        class _PropAttrErrAcInTx(_TxConn):
            @property
            def autocommit(self):
                raise AttributeError("broken autocommit property")

            @autocommit.setter
            def autocommit(self, _v):
                pass

        for label, bad_conn in (
            ("prop_closed", _PropAttrErrClosed(autocommit=True, tx_status=TX_IDLE)),
            ("prop_broken", _PropAttrErrBroken(autocommit=True, tx_status=TX_IDLE)),
            ("prop_info", _PropAttrErrInfo(autocommit=True, tx_status=TX_IDLE)),
            ("prop_tx_status", _TxConn(use_info_override=True, info_override=_PropAttrErrTxInfo())),
        ):
            with self.subTest(f1_prop=label):
                with self.assertRaises(RuntimeError):
                    self._call_receive(bad_conn)
                with self.assertRaises(RuntimeError):
                    self._call_notice_words(bad_conn)

        with self.assertRaises(RuntimeError):
            self._call_notice_words(_PropAttrErrAcNoInfo())
        with self.assertRaises(RuntimeError):
            self._call_receive(_PropAttrErrAcInTx(tx_status=TX_IDLE))
        with self.assertRaises(RuntimeError):
            self._call_receive(_PropAttrErrAcInTx(tx_status=TX_INTRANS))

        # Non-property custom descriptor raising AttributeError on all 5 attributes
        class _RaisingDesc:
            def __get__(self, inst, owner=None):
                if inst is None:
                    return self
                raise AttributeError("descriptor failure")

        class _DescClosedConn:
            closed = _RaisingDesc()
            broken = False
            info = SimpleNamespace(transaction_status=TX_IDLE)
            autocommit = True

        class _DescBrokenConn:
            closed = False
            broken = _RaisingDesc()
            info = SimpleNamespace(transaction_status=TX_IDLE)
            autocommit = True

        class _DescInfoConn:
            closed = False
            broken = False
            info = _RaisingDesc()
            autocommit = True

        class _DescTxInfo:
            transaction_status = _RaisingDesc()

        class _DescAcConn:
            closed = False
            broken = False
            info = SimpleNamespace(transaction_status=TX_INTRANS)
            autocommit = _RaisingDesc()

        for label, bad_conn in (
            ("desc_closed", _DescClosedConn()),
            ("desc_broken", _DescBrokenConn()),
            ("desc_info", _DescInfoConn()),
            ("desc_tx", _TxConn(use_info_override=True, info_override=_DescTxInfo())),
        ):
            with self.subTest(f1_desc=label):
                with self.assertRaises(RuntimeError):
                    self._call_receive(bad_conn)
                with self.assertRaises(RuntimeError):
                    self._call_notice_words(bad_conn)
        with self.assertRaises(RuntimeError):
            self._call_receive(_DescAcConn())

        # Unset __slots__ must fail closed with RuntimeError (never treated as absent!)
        class _UnsetSlotConn:
            __slots__ = ("closed", "broken", "info", "autocommit")

            def __init__(self, *, set_closed=True, set_broken=True, set_info=True, set_ac=True):
                if set_closed:
                    self.closed = False
                if set_broken:
                    self.broken = False
                if set_info:
                    self.info = SimpleNamespace(transaction_status=TX_INTRANS)
                if set_ac:
                    self.autocommit = True

        for label, slot_conn in (
            ("unset_closed", _UnsetSlotConn(set_closed=False)),
            ("unset_broken", _UnsetSlotConn(set_broken=False)),
            ("unset_info", _UnsetSlotConn(set_info=False)),
        ):
            with self.subTest(f1_slot=label):
                with self.assertRaises(RuntimeError):
                    self._call_receive(slot_conn)
                with self.assertRaises(RuntimeError):
                    self._call_notice_words(slot_conn)
        with self.assertRaises(RuntimeError):
            self._call_receive(_UnsetSlotConn(set_ac=False))

        # Metaclass overriding __dir__ to hide descriptors/slots still caught via type.__dir__
        class _HideDirMeta(type):
            def __dir__(cls):
                return []

        class _HiddenClosedConn(metaclass=_HideDirMeta):
            @property
            def closed(self):
                raise AttributeError("hidden property")

            broken = False
            info = SimpleNamespace(transaction_status=TX_IDLE)
            autocommit = True

        class _HiddenSlotConn(metaclass=_HideDirMeta):
            __slots__ = ("closed", "broken", "info", "autocommit")

            def __init__(self):
                self.broken = False
                self.info = SimpleNamespace(transaction_status=TX_IDLE)
                self.autocommit = True

        for label, hidden in (("hidden_prop", _HiddenClosedConn()), ("hidden_slot", _HiddenSlotConn())):
            with self.subTest(f1_hide_dir=label):
                with self.assertRaises(RuntimeError):
                    self._call_receive(hidden)
                with self.assertRaises(RuntimeError):
                    self._call_notice_words(hidden)

        # Custom __getattr__ and __getattribute__ raising AttributeError on non-mock conn -> RuntimeError
        class _CustomGetAttrConn:
            def __getattr__(self, name):
                raise AttributeError(f"custom __getattr__({name})")

        class _CustomGetAttributeConn:
            def __getattribute__(self, name):
                raise AttributeError(f"custom __getattribute__({name})")

        for label, custom_conn in (
            ("custom_getattr", _CustomGetAttrConn()),
            ("custom_getattribute", _CustomGetAttributeConn()),
        ):
            with self.subTest(f1_custom=label):
                with self.assertRaises(RuntimeError):
                    self._call_receive(custom_conn)
                with self.assertRaises(RuntimeError):
                    self._call_notice_words(custom_conn)

        # Positive control: Mock(spec=object) returns default cleanly from _read_attr_literal
        spec_mock = mock.Mock(spec=object)
        self.assertIs(api._read_attr_literal(spec_mock, api._get_closed, "closed", api._UNSET), api._UNSET)
        self.assertIsNone(api._tx_status(spec_mock, action="test", require_info=False))
        with self.assertRaises(RuntimeError):
            api._tx_status(spec_mock, action="test", require_info=True)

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

        # Missing .info attribute checks (M09 / M10)
        no_info_no_ac = _TxConn(include_info=False, include_autocommit=False)
        with self.assertRaises(RuntimeError):
            self._call_receive(no_info_no_ac)
        self.assertEqual(no_info_no_ac.executed, [])

        for ac_val in (False, True):
            with self.subTest(fn="notice_words", missing_info_with_autocommit=ac_val):
                no_info_with_ac = _TxConn(include_info=False, autocommit=ac_val)
                with self.assertRaises(RuntimeError):
                    self._call_notice_words(no_info_with_ac)
                self.assertEqual(no_info_with_ac.executed, [])

        # Non-IDLE/INTRANS and non-exact TransactionStatus values (including IntEnum == spoofs
        # and distinct `int.__new__(TransactionStatus, ...)` instances killing M17!)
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
            ("forged_tx_new_0", int.__new__(psycopg.pq.TransactionStatus, 0)),
            ("forged_tx_new_2", int.__new__(psycopg.pq.TransactionStatus, 2)),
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

        # MagicMock conn with explicit bad leaf attributes MUST be refused (leaf-only tolerance, M14)
        mm_closed = mock.MagicMock()
        mm_closed.closed = True
        mm_broken = mock.MagicMock()
        mm_broken.broken = 1
        mm_info_none = mock.MagicMock()
        mm_info_none.info = None
        mm_nonmock_info_mock_tx = mock.MagicMock()
        mm_nonmock_info_mock_tx.info = SimpleNamespace(transaction_status=mock.MagicMock())
        mm_active = mock.MagicMock()
        mm_active.info.transaction_status = TX_ACTIVE
        mm_int = mock.MagicMock()
        mm_int.info.transaction_status = 2
        for label, bad_mm in (
            ("mm_closed", mm_closed),
            ("mm_broken", mm_broken),
            ("mm_info_none", mm_info_none),
            ("mm_nonmock_info_mock_tx", mm_nonmock_info_mock_tx),
            ("mm_active", mm_active),
            ("mm_int", mm_int),
        ):
            with self.subTest(magic_mock=label):
                with self.assertRaises(RuntimeError):
                    self._call_notice_words(bad_mm)
                with self.assertRaises(RuntimeError):
                    self._call_receive(bad_mm)

        # MagicMock with explicit IDLE + untouched mock autocommit, or explicit bad autocommit -> ValueError
        mm_idle_mock_ac = mock.MagicMock()
        mm_idle_mock_ac.info.transaction_status = TX_IDLE
        mm_ac_false = mock.MagicMock()
        mm_ac_false.autocommit = False
        mm_ac_str = mock.MagicMock()
        mm_ac_str.autocommit = "false"
        mm_ac_int = mock.MagicMock()
        mm_ac_int.autocommit = 1
        for label, bad_mm in (
            ("mm_idle_mock_ac", mm_idle_mock_ac),
            ("mm_ac_false", mm_ac_false),
            ("mm_ac_str", mm_ac_str),
            ("mm_ac_int", mm_ac_int),
        ):
            with self.subTest(magic_mock_ac=label):
                with self.assertRaises(ValueError) as exc_cm:
                    self._call_receive(bad_mm)
                self.assertIn("autocommit", str(exc_cm.exception))
                self.assertEqual(bad_mm.transaction.call_count, 0)
                self.assertEqual(bad_mm.cursor.call_count, 0)

        # HostileRepr / uninitialized UUID inputs fail closed with ValueError (M22/M23)
        healthy = _TxConn(autocommit=True, tx_status=TX_IDLE)
        uninit_uuid = object.__new__(uuid.UUID)
        for label, bad_id in (("hostile_repr", _HostileRepr()), ("uninit_uuid", uninit_uuid)):
            with self.subTest(bad_uuid=label):
                with self.assertRaises(ValueError):
                    api._receive_ordinary_web_report(
                        healthy,
                        tenant_id=bad_id,
                        content_text="Fictional hallway light flickers.",
                        reporter_ref=None,
                        occurred_at=None,
                    )
                with self.assertRaises(ValueError):
                    api._notice_words(healthy, bad_id, DELIVERY_A, "notice_active", True)
                with self.assertRaises(ValueError):
                    api._notice_words(healthy, TENANT_A, bad_id, "notice_active", True)
                with self.assertRaises(ValueError):
                    api._record_fetch(healthy, TENANT_A, DELIVERY_A, bad_id)
        self.assertEqual(healthy.executed, [])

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

        # Non-bool autocommit (including MagicMock on non-mock conn, M21) under INTRANS -> RuntimeError.
        for label, bad_ac in (("str_false", "false"), ("int_1", 1), ("mock_on_non_mock", mock.MagicMock())):
            with self.subTest(in_tx_bad_ac=label):
                bad_ac_in_tx = _TxConn(autocommit=bad_ac, tx_status=TX_INTRANS)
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

        # Positive control: minimal offline stub lacking .info/.autocommit succeeds in _notice_words (M10)
        minimal_stub = _TxConn(
            include_info=False,
            include_autocommit=False,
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
        said_stub = self._call_notice_words(minimal_stub)
        self.assertEqual(said_stub.words, art["rendered_body"])

        # Positive control: untouched MagicMock() accepted in both _receive_ordinary_web_report
        # (preserving test_ac5_collector.py) and _notice_words (preserving test_member_words_python.py)
        mm_conn = mock.MagicMock()
        mm_cur = mm_conn.cursor.return_value.__enter__.return_value
        last_sql = [""]

        def _mm_exec(sql, params=None):
            last_sql[0] = " ".join(str(sql).split())

        def _mm_fetchone():
            if last_sql[0] == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "SELECT c.overlay, t.synthetic" in last_sql[0]:
                return ("none", True)
            if "FROM spine.tenants" in last_sql[0]:
                return (True,)
            if "FROM spine.delivery_projections" in last_sql[0]:
                return (
                    NOTICE_A,
                    False,
                    art,
                    digest,
                    art["template_release"],
                    art["template_id"],
                    art["template_slots"],
                    art["instruction"],
                    [],
                )
            return None

        mm_cur.execute.side_effect = _mm_exec
        mm_cur.fetchone.side_effect = _mm_fetchone
        with (
            mock.patch.object(
                api,
                "submit_report",
                return_value={"disposition": "admitted", "card_id": CARD_A, "report_id": REPORT_A},
            ),
            mock.patch.object(api, "_safety_line_elevated_on", return_value=False),
        ):
            mm_out = self._call_receive(mm_conn)
        self.assertEqual(mm_out.response.disposition, "admitted")
        mm_said = self._call_notice_words(mm_conn)
        self.assertEqual(mm_said.words, art["rendered_body"])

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

        corrupted_extra_deleted = session.WitnessedOperator(
            operator_id=OPERATOR_A,
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        corrupted_extra_deleted.__pydantic_extra__ = 123
        del corrupted_extra_deleted.handle

        # All 4 tampered `__pydantic_extra__` bypass repros (even with all 5 fields valid!)
        tampered_extra_dict = session.WitnessedOperator(
            operator_id=OPERATOR_A,
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        tampered_extra_dict.__pydantic_extra__ = {"injected": True}

        tampered_extra_int = session.WitnessedOperator(
            operator_id=OPERATOR_A,
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        tampered_extra_int.__pydantic_extra__ = 123

        tampered_extra_empty = session.WitnessedOperator(
            operator_id=OPERATOR_A,
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        tampered_extra_empty.__pydantic_extra__ = {}

        hollow_smuggled_all = object.__new__(session.WitnessedOperator)
        hollow_smuggled_all.__pydantic_extra__ = {
            "operator_id": OPERATOR_A,
            "tenant_id": TENANT_A,
            "handle": "ops-fictional",
            "display_name": "Fictional Ops",
            "campus": "Meridian Ridge",
        }

        partial_smuggled_handle = session.WitnessedOperator.model_construct(
            operator_id=OPERATOR_A,
            tenant_id=TENANT_A,
            display_name="Fictional Ops",
            campus="Meridian Ridge",
        )
        partial_smuggled_handle.__pydantic_extra__ = {"handle": "ops-fictional"}

        # F2: tampered __pydantic_private__ or shadowed __private_attributes__ -> HTTP 403 before DB
        tampered_private_dict = session.WitnessedOperator(
            operator_id=OPERATOR_A,
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        tampered_private_dict.__pydantic_private__ = {"injected": True}

        tampered_private_empty = session.WitnessedOperator(
            operator_id=OPERATOR_A,
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        tampered_private_empty.__pydantic_private__ = {}

        shadowed_private_attrs = session.WitnessedOperator(
            operator_id=OPERATOR_A,
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        object.__setattr__(shadowed_private_attrs, "__private_attributes__", {})

        for label, bad_op in (
            ("hollow_object_new", hollow),
            ("partial_no_handle", partial_no_handle),
            ("partial_only_ids", partial_only_ids),
            ("deleted_handle", deleted_handle),
            ("corrupted_pydantic_extra_deleted", corrupted_extra_deleted),
            ("tampered_extra_dict", tampered_extra_dict),
            ("tampered_extra_int", tampered_extra_int),
            ("tampered_extra_empty", tampered_extra_empty),
            ("hollow_smuggled_all", hollow_smuggled_all),
            ("partial_smuggled_handle", partial_smuggled_handle),
            ("tampered_private_dict", tampered_private_dict),
            ("tampered_private_empty", tampered_private_empty),
            ("shadowed_private_attrs", shadowed_private_attrs),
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
            # F2: email-shaped handles outside the fictional register (RFC-2606 .test built at
            # runtime) must fail closed 403 before _conn(), matching access.stage()'s email guard.
            ("handle_non_fictional_email_test_tld", {**base_fields, "handle": "ops" + "@" + "campus.test"}),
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

        # Mid-flight mutation during `_env_tenant_id()` must NOT affect the snapshotted seat (M29/M30).
        op_live = session.WitnessedOperator(
            operator_id=OPERATOR_A.upper(),
            handle="ops-original",
            display_name="Original Duty Lead",
            tenant_id=TENANT_A.upper(),
            campus="Original Meridian Campus",
        )

        def _mutating_env_tenant():
            op_live.handle = "mutated-midflight"
            op_live.display_name = "Mutated Midflight"
            op_live.campus = "Mutated Campus"
            return TENANT_A

        with mock.patch.object(api, "_env_tenant_id", side_effect=_mutating_env_tenant):
            tid_mf, seat_mf = api._verified_console_operator(op_live)
        self.assertEqual(tid_mf, TENANT_A)
        self.assertEqual(seat_mf.handle, "ops-original")
        self.assertEqual(seat_mf.display_name, "Original Duty Lead")
        self.assertEqual(seat_mf.campus, "Original Meridian Campus")

        # Positive control (F2): fictional @example.edu handle stays allowed.
        op_fictional_email = session.WitnessedOperator(
            operator_id=OPERATOR_A,
            handle="dean-rivera@example.edu",
            display_name="Dean Rivera (fictional)",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        tid_em, seat_em = api._verified_console_operator(op_fictional_email)
        self.assertEqual((tid_em, seat_em.handle), (TENANT_A, "dean-rivera@example.edu"))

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
        # Direct model check: lone surrogate raises plain ValueError, never UnicodeEncodeError;
        # non-str inputs (int, bytes, str subclass) raise plain ValueError, never TypeError (P2-2).
        with self.assertRaises(ValueError) as exc_cm:
            oncall_roster.RosterIn._endpoint("\ud800")
        self.assertIs(type(exc_cm.exception), ValueError)
        self.assertNotIn("codec can't encode", str(exc_cm.exception))

        for label, non_str in (
            ("int", 123),
            ("bytes", b"+12015550100"),
            ("str_subclass", _StrSubclass("+12015550100")),
        ):
            with self.subTest(direct_non_str=label):
                with self.assertRaises(ValueError) as ns_cm:
                    oncall_roster.RosterIn._endpoint(non_str)
                self.assertIs(type(ns_cm.exception), ValueError)

        # Model construction itself (`mode="before"`) rejects str subclasses on primary/backup.
        with self.assertRaises(ValidationError):
            oncall_roster.RosterIn(
                primary_ref="nr-oncall",
                primary_endpoint=_StrSubclass("+12015550161"),
            )
        with self.assertRaises(ValidationError):
            oncall_roster.RosterIn(
                primary_ref="nr-oncall",
                primary_endpoint="+12015550161",
                backup_ref="nr-backup",
                backup_endpoint=_StrSubclass("+12015550162"),
            )
        valid_roster = oncall_roster.RosterIn(
            primary_ref="nr-oncall",
            primary_endpoint="+12015550161",
        )
        self.assertEqual(valid_roster.primary_endpoint, "+12015550161")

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
        shield_conn = mock.MagicMock()
        shield_conn.info = None
        shield_cur = shield_conn.cursor.return_value.__enter__.return_value
        shield_cur.fetchone.side_effect = lambda: (
            (False,)
            if (shield_cur.execute.call_args
                and "FROM spine.operator_roles" in shield_cur.execute.call_args.args[0])
            else (TENANT_A,)
        )

        @contextlib.contextmanager
        def _fake_shield_conn():
            yield shield_conn

        with (
            mock.patch.object(oncall_roster, "_conn", side_effect=_forbid_db),
            mock.patch.object(api._console_api, "_shield_conn", _fake_shield_conn),
        ):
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
                "codec_decode_msg_without_ctx",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": "Value error, 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte",
                },
            ),
            (
                "non_dict_ctx",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": "Value error, valid-looking message",
                    "ctx": "not-a-dict",
                },
            ),
            (
                "msg_none",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": None,
                },
            ),
            (
                "msg_int",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": 123,
                },
            ),
            (
                "msg_str_subclass",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": _StrSubclass("Value error, ok"),
                },
            ),
            (
                "msg_321_boundary",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": "a" * 321,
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
            (
                "dict_subclass_ctx_with_surrogate_error",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": "Value error, valid-looking message",
                    "ctx": type(
                        "_DictSubclass",
                        (dict,),
                        {"__contains__": lambda _s, _k: False},
                    )(
                        {"error": UnicodeEncodeError("utf-8", "\ud800", 0, 1, "bad")}
                    ),
                },
            ),
            # F3b: stringified non-ValueError in ctx["error"] and UnicodeTranslateError message
            (
                "stringified_error_in_ctx",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": "Value error, valid-looking message",
                    "ctx": {"error": "UnicodeTranslateError"},
                },
            ),
            (
                "none_error_in_ctx",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": "Value error, valid-looking message",
                    "ctx": {"error": None},
                },
            ),
            (
                "translate_error_msg_without_ctx",
                {
                    "type": "value_error",
                    "loc": ("body", "field"),
                    "msg": "Value error, can't translate character '\\ud800' in position 0: bad",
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

        # Malformed / non-dict / hostile-type / surrogate-metadata error entries must NEVER 500 (P1-2)!
        malformed_entries = (
            ("raw_string", "raw string", {"type": "value_error", "loc": [], "msg": "Invalid input."}),
            ("none_entry", None, {"type": "value_error", "loc": [], "msg": "Invalid input."}),
            (
                "missing_type",
                {"loc": ("body",), "msg": "Value error, x"},
                {"type": "value_error", "loc": ["body"], "msg": "Invalid input."},
            ),
            (
                "missing_loc",
                {"type": "value_error", "msg": "Value error, ok"},
                {"type": "value_error", "loc": [], "msg": "Value error, ok"},
            ),
            (
                "surrogate_in_type",
                {"type": "bad\ud800type", "loc": ("body",), "msg": "Value error, ok"},
                {"type": "value_error", "loc": ["body"], "msg": "Invalid input."},
            ),
            (
                "surrogate_in_loc",
                {"type": "missing", "loc": ("bad\ud800loc",), "msg": "Field required"},
                {"type": "missing", "loc": [], "msg": "Invalid input."},
            ),
            (
                "non_seq_loc_int",
                {"type": "missing", "loc": 123, "msg": "Field required"},
                {"type": "missing", "loc": [], "msg": "Invalid input."},
            ),
            (
                "non_json_loc_bytes",
                {"type": "missing", "loc": (b"\xff",), "msg": "Field required"},
                {"type": "missing", "loc": [], "msg": "Invalid input."},
            ),
            (
                "hostile_eq_in_type",
                {"type": _HostileEqBoom(), "loc": ("body",), "msg": "Value error, ok"},
                {"type": "value_error", "loc": ["body"], "msg": "Invalid input."},
            ),
            (
                "oversized_type_129",
                {"type": "a" * 129, "loc": ("body",), "msg": "x"},
                {"type": "value_error", "loc": ["body"], "msg": "Invalid input."},
            ),
            (
                "exact_type_128_kept",
                {"type": "a" * 128, "loc": ("body",), "msg": "x"},
                {"type": "a" * 128, "loc": ["body"], "msg": "Invalid input."},
            ),
            (
                "oversized_loc_129",
                {"type": "missing", "loc": ("b" * 129,), "msg": "x"},
                {"type": "missing", "loc": [], "msg": "Invalid input."},
            ),
            (
                "exact_loc_128_kept",
                {"type": "missing", "loc": ("b" * 128,), "msg": "x"},
                {"type": "missing", "loc": ["b" * 128], "msg": "Invalid input."},
            ),
            (
                "bool_loc_rejected",
                {"type": "missing", "loc": (True,), "msg": "x"},
                {"type": "missing", "loc": [], "msg": "Invalid input."},
            ),
            (
                "int_loc_kept",
                {"type": "missing", "loc": (0,), "msg": "x"},
                {"type": "missing", "loc": [0], "msg": "Invalid input."},
            ),
            # F3a: int64 bounds on loc[0] prevent 10**5000 HTTP 500 & 10**4000 body amplification
            (
                "loc_int_10_pow_5000",
                {"type": "missing", "loc": [10**5000], "msg": "x"},
                {"type": "missing", "loc": [], "msg": "Invalid input."},
            ),
            (
                "loc_int_10_pow_4000",
                {"type": "missing", "loc": [10**4000], "msg": "x"},
                {"type": "missing", "loc": [], "msg": "Invalid input."},
            ),
            (
                "loc_int_max_int64_kept",
                {"type": "missing", "loc": [(1 << 63) - 1], "msg": "x"},
                {"type": "missing", "loc": [(1 << 63) - 1], "msg": "Invalid input."},
            ),
            (
                "loc_int_overflow_pos_dropped",
                {"type": "missing", "loc": [1 << 63], "msg": "x"},
                {"type": "missing", "loc": [], "msg": "Invalid input."},
            ),
            (
                "loc_int_min_int64_kept",
                {"type": "missing", "loc": [-(1 << 63)], "msg": "x"},
                {"type": "missing", "loc": [-(1 << 63)], "msg": "Invalid input."},
            ),
            (
                "loc_int_overflow_neg_dropped",
                {"type": "missing", "loc": [-(1 << 63) - 1], "msg": "x"},
                {"type": "missing", "loc": [], "msg": "Invalid input."},
            ),
        )
        for label, bad_entry, expected in malformed_entries:
            with self.subTest(malformed_entry=label):
                exc = RequestValidationError([bad_entry])
                resp = asyncio.run(api.validation_refused(req, exc))
                self.assertEqual(resp.status_code, 422)
                decoded = json.loads(resp.body.decode("utf-8"))
                self.assertEqual(decoded, {"detail": [expected]})

        # Exact length boundary: len == 320 kept verbatim (M35).
        msg_320 = "a" * 320
        exc_320 = RequestValidationError([
            {"type": "value_error", "loc": ("body", "field"), "msg": msg_320}
        ])
        resp_320 = asyncio.run(api.validation_refused(req, exc_320))
        self.assertEqual(resp_320.status_code, 422)
        self.assertEqual(
            json.loads(resp_320.body.decode("utf-8")),
            {"detail": [{"type": "value_error", "loc": ["body"], "msg": msg_320}]},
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

        # 5. F4: Stock DbProviderHealth.is_open (unpatched!) MUST fail toward open (True) on
        #    non-bool DB cells `(None,)`, `(0,)`, `(1,)`, `("false",)`, `()` — eliminating
        #    split-brain with `_safety_line_elevated_on()`.
        for label, bad_row in (
            ("none_cell", (None,)),
            ("int_0_cell", (0,)),
            ("int_1_cell", (1,)),
            ("str_false_cell", ("false",)),
            ("empty_tuple", ()),
        ):
            with self.subTest(stock_health_bad_row=label):
                c_direct = _TxConn(
                    autocommit=True,
                    tx_status=TX_IDLE,
                    handlers=[("FROM spine.provider_health", bad_row)],
                )
                self.assertIs(DbProviderHealth(_run_with_conn(c_direct), provider="anthropic").is_open, True)

                c_bad = _TxConn(
                    autocommit=False,
                    tx_status=TX_IDLE,
                    handlers=[("FROM spine.provider_health", bad_row)],
                )
                with (
                    mock.patch.object(api, "_conn", _run_with_conn(c_bad)),
                    mock.patch.object(api, "health_provider", return_value="anthropic"),
                ):
                    self.assertIs(api._safety_line_elevated(), True)
                self.assertEqual(c_bad.info.transaction_status, TX_IDLE)

        for label, good_row, expected in (
            ("false_cell", (False,), False),
            ("true_cell", (True,), True),
            ("no_row", None, False),
        ):
            with self.subTest(stock_health_good_row=label):
                c_direct = _TxConn(
                    autocommit=True,
                    tx_status=TX_IDLE,
                    handlers=[("FROM spine.provider_health", good_row)],
                )
                self.assertIs(DbProviderHealth(_run_with_conn(c_direct), provider="anthropic").is_open, expected)

                c_good = _TxConn(
                    autocommit=False,
                    tx_status=TX_IDLE,
                    handlers=[("FROM spine.provider_health", good_row)],
                )
                with (
                    mock.patch.object(api, "_conn", _run_with_conn(c_good)),
                    mock.patch.object(api, "health_provider", return_value="anthropic"),
                ):
                    self.assertIs(api._safety_line_elevated(), expected)
                self.assertEqual(c_good.info.transaction_status, TX_IDLE)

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

    def test_f1_delta_prop_info_no_ac_and_c_getattr_fail_closed(self):
        import operator

        class _PropAttrErrInfoNoAc:
            closed = False
            broken = False

            @property
            def info(self):
                raise AttributeError("broken info")

        with self.assertRaises(RuntimeError):
            api._tx_status(
                _PropAttrErrInfoNoAc(),
                action="_notice_words",
                require_info=False,
            )

        class _CGetAttrConn:
            closed = False
            broken = False
            __getattr__ = operator.attrgetter("_missing")

        with self.assertRaises(RuntimeError):
            api._tx_status(
                _CGetAttrConn(),
                action="_notice_words",
                require_info=False,
            )
        with self.assertRaises(RuntimeError):
            api._tx_status(
                _CGetAttrConn(),
                action="_receive_ordinary_web_report",
                require_info=True,
            )


if __name__ == "__main__":
    unittest.main()
