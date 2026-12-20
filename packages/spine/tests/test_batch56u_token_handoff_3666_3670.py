"""Zero-DB fail-first TDD witness suite for Batch 56U (#3666, #3667, #3668, #3669, #3670).

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).
Fictional data only (``example.edu``, synthetic UUIDs, ``555-01xx`` endpoints,
fixed UTC timestamps).

Covers:
  * #3666 [P1] ``packages/spine/notify/token.py``:
      - ``_is_unittest_mock()`` inspects C-level ``type(obj)`` without touching
        ``obj.__class__``, defeating ``@property def __class__`` spoofs
        returning ``NonCallableMock`` across all 4 health guards
        (``_check_conn_flag``, ``_inspect_conn_status``,
        ``_inspect_cursor_health``, ``_read_only_tx_if_idle``) and all 13
        callers in ``token`` and ``lifecycle``, and preventing
        exploding ``__class__`` properties from escaping as non-``RuntimeError``.
      - ``_inspect_conn_status()`` fails closed with ``RuntimeError`` when
        ``.info`` is absent (``_UNSET``) yet ``conn`` carries an explicit
        non-mock ``autocommit`` attribute (``False``, ``0``, ``True``,
        malformed, or raising property), eliminating the bare ``INTRANS`` leak
        in ``_read_only_tx_if_idle()`` while preserving real ``unittest.mock``
        and lightweight stub compatibility.
  * #3667 [P1] ``packages/spine/triage/handoff.py`` & ``handoff_fake.py``:
      - ``_isolated()`` calls ``_unless_idle(conn)`` before re-raising when
        ``_conn_unusable(conn)`` is ``True`` (``broken=True`` or non-``IDLE``
        ``tx_status`` while ``closed=False``), ensuring ``conn.closed`` becomes
        ``True`` so ``worker._handoff()`` exits on the world path instead of
        wrapping into ``_Partial``, while still preserving healthy-connection
        ``not_fictional`` escalation and surviving a raising ``conn.close()``.
      - ``sweep()`` validates initialized canonical ``store_uuid``, concrete
        ``Path`` ``path``, and concrete ``Path`` ``enrollment`` on ``fake`` at
        entry before Passes 1-2b (defeating ``object.__new__(GovernedHandoffFake)``
        and deleted/mutated attributes).
      - ``GovernedHandoffFake.__init__()`` validates ``path``, canonical
        ``store_uuid``, and ``enrollment``, and ``lookup()`` / ``accept()``
        catch ``AttributeError`` cleanly as ``Lookup("unavailable")``.
  * #3668 [P1] ``packages/spine/triage/handoff.py``:
      - ``HandoffAuthority.__init__()`` refuses immediately without writing any
        slot, defeating ``valid.__init__(OTHER_TENANT, ...)`` in-place mutation.
      - ``_ISSUED_AUTHORITIES`` binds an immutable 8-field snapshot alongside
        the weakref, and ``_is_issued_authority()`` verifies exact slot
        integrity so even ``object.__setattr__`` / ``object.__delattr__``
        tampering (including ``HostileEq`` / ``EvilStr``) is rejected by
        ``_enter()`` with zero SQL.
  * #3669 [P1] ``packages/spine/triage/handoff_fake.py`` & ``handoff.py``:
      - ``initialize_fake_store()`` rejects ``> 65536``-byte canonical
        ``refused_contact_refs`` before creating any file or enrollment while
        accepting an exact ``65536``-byte payload that opens cleanly.
      - ``initialize_fake_store()`` enforces exact ``tuple``/``list`` identity
        (defeating metaclass ``__eq__`` and flipping containers with zero
        iterations) and materializes ``refs`` once.
      - ``handoff_fake._TABLES`` and ``handoff_fake._TRIGGERS`` are frozen
        ``frozenset``s; ``handoff._EFFECTIVE`` is a frozen ``MappingProxyType``.
  * #3670 [P1] ``packages/spine/notify/lifecycle.py``:
      - ``_end_notice()`` enforces ``type(require_due) is bool`` and refuses
        ``due_before is not None`` when ``require_due is False`` immediately
        after ``assert_session_tenant`` (preserving Ruling 140 tenancy-first
        ordering and defeating ``FlipBool`` / ``HostileBool`` / ``HostileRepr``).
      - ``expire_due_notices()`` enforces ``errors is None or type(errors) is
        list`` and ``activated is None or type(activated) is list`` after
        tenancy/health checks and before any notice query or mutation.
"""
from __future__ import annotations

from contextlib import contextmanager
import copy
import dataclasses
from datetime import datetime, timedelta, timezone
import gc
import hashlib
import os
from pathlib import Path, PurePosixPath
import pickle
import tempfile
from types import MappingProxyType, SimpleNamespace
import unittest
from unittest import mock
from unittest.mock import MagicMock, Mock, NonCallableMock
from uuid import UUID

import psycopg
from psycopg import pq
from psycopg.pq import TransactionStatus

from packages.spine import worker as worker_mod
from packages.spine.notify import lifecycle as lifecycle_mod
from packages.spine.notify import token as token_mod
from packages.spine.triage import handoff, handoff_fake


TENANT_A = "11111111-1111-4111-8111-1111111156a1"
TENANT_B = "22222222-2222-4222-8222-2222222256b2"
CARD_ID = "33333333-3333-4333-8333-3333333356c3"
NOTICE_ID = "44444444-4444-4444-8444-4444444456d4"
APPROVAL_ID = "55555555-5555-4555-8555-5555555556e5"
TOKEN_ID = "66666666-6666-4666-8666-6666666656f6"
SNAP_ID = "77777777-7777-4777-8777-7777777756a7"
ARTIFACT_ID = "88888888-8888-4888-8888-8888888856b8"
OTHER_ARTIFACT_ID = "99999999-9999-4999-8999-9999999956c9"
REQUEST_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa56aa"
RATIFIER_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbb56bb"
OWNER_ID = "cccccccc-cccc-4ccc-8ccc-cccccccc56cc"
OTHER_OWNER_ID = "dddddddd-dddd-4ddd-8ddd-dddddddd56dd"
EPISODE_ID = "eeeeeeee-eeee-4eee-8eee-eeeeeeee56ee"
ATTEMPT_ID = "ffffffff-ffff-4fff-8fff-ffffffff56ff"
PERMIT_ID = "12121212-1212-4121-8121-1212121256a1"
REPORT_ID = "34343434-3434-4343-8343-3434343456b2"
STORE_UUID = "56565656-5656-4565-8565-5656565656c3"

FIXED_NOW = datetime(2026, 8, 4, 4, 0, 0, 123450, tzinfo=timezone.utc)
FIXED_EXPIRES = FIXED_NOW + timedelta(seconds=handoff.SETTINGS["artifact_validity_seconds"])
GRAPH_REF = "meridian-ridge-graph/v0"
FICTIONAL_ENDPOINT = "-".join(("555", "0142"))
FICTIONAL_ENDPOINT_2 = "-".join(("555", "0143"))
FICTIONAL_ENDPOINT_FORGED = "-".join(("555", "0199"))


class _MetaEqEverything(type):
    """Metaclass whose ``__eq__`` returns ``True``; preserves ``type.__hash__``."""

    __hash__ = type.__hash__

    def __eq__(cls, other):
        return True

    def __ne__(cls, other):
        return False


class _ClassSpoofAsMock:
    """Non-mock object spoofing ``__class__`` as ``NonCallableMock``."""

    def __init__(self, *, truthy: bool = True):
        self._truthy = truthy

    @property
    def __class__(self):
        return NonCallableMock

    def __bool__(self) -> bool:
        return self._truthy


class _ExplodingClassProp:
    """Object whose ``__class__`` property raises a custom non-RuntimeError."""

    @property
    def __class__(self):
        raise ValueError("exploding __class__ property must not be read")


class _HostileMetaMockSpoof(metaclass=_MetaEqEverything):
    """Metaclass-spoofing non-mock that claims equality with every class."""

    def __bool__(self) -> bool:
        return True


class _HostileRepr:
    def __repr__(self) -> str:
        raise AssertionError("HostileRepr.__repr__ must never be invoked")

    def __str__(self) -> str:
        raise AssertionError("HostileRepr.__str__ must never be invoked")


class _HostileBool:
    def __bool__(self) -> bool:
        raise AssertionError("HostileBool.__bool__ must never be invoked")

    def __repr__(self) -> str:
        raise AssertionError("HostileBool.__repr__ must never be invoked")


class _FlipBool:
    """Stateful object flipping truthiness across reads (#3670)."""

    def __init__(self, seq):
        self._seq = list(seq)
        self.calls = 0

    def __bool__(self) -> bool:
        idx = min(self.calls, len(self._seq) - 1)
        self.calls += 1
        return bool(self._seq[idx])


class _MetaEqBool(metaclass=_MetaEqEverything):
    def __bool__(self) -> bool:
        return True


class _ListSub(list):
    pass


class _MetaEqList(list, metaclass=_MetaEqEverything):
    pass


class _TupleSub(tuple):
    pass


class _MetaEqTuple(tuple, metaclass=_MetaEqEverything):
    pass


class _FlipRefs(metaclass=_MetaEqEverything):
    """Container spoofing ``type(x) in (tuple, list)`` and flipping on pass 3 (#3669)."""

    def __init__(self):
        self.iter_calls = 0

    def __iter__(self):
        self.iter_calls += 1
        if self.iter_calls <= 2:
            return iter(["campus-safety-desk"])
        return iter(["campus-safety-desk", "campus-safety-desk", "bad\x00ref"])

    def __len__(self):
        return 1


class _StrSub(str):
    pass


class _MetaEqStr(str, metaclass=_MetaEqEverything):
    pass


class _EvilEqStr(str):
    """``str`` subclass carrying forged payload while ``__eq__`` always lies True."""

    def __eq__(self, other):
        return True

    def __ne__(self, other):
        return False


class _HostileEq:
    def __eq__(self, other):
        raise AssertionError("HostileEq.__eq__ must never be invoked")

    def __ne__(self, other):
        raise AssertionError("HostileEq.__ne__ must never be invoked")


class _NotifySpyCursor:
    def __init__(self, conn: "_NotifySpyConn", *, closed=False):
        self._conn = conn
        self.closed = closed
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    @property
    def connection(self):
        return self._conn

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        info = getattr(self._conn, "info", None)
        status = getattr(info, "transaction_status", None) if info is not None else None
        if status is pq.TransactionStatus.IDLE and getattr(self._conn, "autocommit", True) is False:
            self._conn.leaked_bare_queries += 1
            info.transaction_status = pq.TransactionStatus.INTRANS
        self._conn.executed.append((q, params))
        if q == "SET TRANSACTION READ ONLY":
            self._rows = []
            self.rowcount = 0
            return
        rows, rc = self._conn._handler(q, params)
        self._rows = list(rows)
        self.rowcount = rc

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _NotifySpyConn:
    _DEFAULT_INFO = object()

    def __init__(
        self,
        handler=None,
        *,
        autocommit=False,
        closed=False,
        broken=False,
        info=_DEFAULT_INFO,
        initial_status=pq.TransactionStatus.IDLE,
        omit_info: bool = False,
        omit_autocommit: bool = False,
    ):
        self._handler = handler or self._default_handler
        if not omit_autocommit:
            self.autocommit = autocommit
        self.closed = closed
        self.broken = broken
        if not omit_info:
            if info is self._DEFAULT_INFO:
                self.info = SimpleNamespace(transaction_status=initial_status)
            else:
                self.info = info
        self.executed: list[tuple[str, object]] = []
        self.leaked_bare_queries = 0
        self.commits = 0
        self.rollbacks = 0

    @staticmethod
    def _default_handler(q: str, _params):
        if q == "SELECT spine.current_tenant()":
            return [(TENANT_A,)], 1
        raise AssertionError(f"unexpected SQL: {q}")

    def cursor(self):
        return _NotifySpyCursor(self)

    @contextmanager
    def transaction(self):
        info = getattr(self, "info", None)
        status = getattr(info, "transaction_status", None) if info is not None else None
        if status is pq.TransactionStatus.INTRANS:
            yield
            return
        if info is not None and hasattr(info, "transaction_status"):
            info.transaction_status = pq.TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.rollbacks += 1
            if info is not None and hasattr(info, "transaction_status"):
                info.transaction_status = pq.TransactionStatus.IDLE
            raise
        else:
            self.commits += 1
            if info is not None and hasattr(info, "transaction_status"):
                info.transaction_status = pq.TransactionStatus.IDLE


class _HandoffStubCursor:
    def __init__(self, conn: "_HandoffStubConn"):
        self._conn = conn
        self._rows: list = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql, params=None):
        compact = " ".join(sql.split())
        self._conn.queries.append((compact, params))
        res = self._conn._handler(compact, params)
        if isinstance(res, tuple) and len(res) == 2 and res[0] == "__rows__":
            self._rows = list(res[1])
        elif res is None:
            self._rows = []
        else:
            self._rows = [res]
        return self

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        out = list(self._rows)
        self._rows = []
        return out


class _HandoffStubConn:
    def __init__(
        self,
        handler=None,
        *,
        closed: bool = False,
        broken: bool = False,
        autocommit: bool = True,
        tx_status=TransactionStatus.IDLE,
        info_none: bool = False,
        isolation_level=psycopg.IsolationLevel.READ_COMMITTED,
        close_error: Exception | None = None,
    ):
        self._handler = handler or (lambda s, p: None)
        self.closed = closed
        self.broken = broken
        self.autocommit = autocommit
        self.isolation_level = isolation_level
        self.info = None if info_none else SimpleNamespace(transaction_status=tx_status)
        self.queries: list[tuple[str, object]] = []
        self.close_calls = 0
        self._close_error = close_error

    def cursor(self):
        return _HandoffStubCursor(self)

    def execute(self, sql, params=None):
        cur = self.cursor()
        cur.execute(sql, params)
        return cur

    @contextmanager
    def transaction(self):
        yield

    def close(self):
        self.close_calls += 1
        if self._close_error is not None:
            raise self._close_error
        self.closed = True


def _eh_time(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _build_artifact_fixture():
    contacts = [
        {"contact_ref": "campus-safety-desk", "endpoint": FICTIONAL_ENDPOINT},
        {"contact_ref": "campus-night-ops", "endpoint": FICTIONAL_ENDPOINT_2},
    ]
    reason = "Fictional standing emergency handoff ratification."
    body = {
        "request_id": REQUEST_ID,
        "replaces_artifact_id": None,
        "reason": reason,
        "owner_handle": "ops-chen",
        "contacts": contacts,
        "template_id": handoff.TEMPLATE_ID,
        "mode": "fake_auto",
    }
    req_snap = {
        "action": "ratify",
        "tenant_id": TENANT_A,
        "actor_id": RATIFIER_ID,
        "body": body,
        "graph_release_ref": GRAPH_REF,
    }
    vf_eh = _eh_time(FIXED_NOW)
    ea_eh = _eh_time(FIXED_EXPIRES)
    snap = {
        "schema": handoff.SCHEMA,
        "simulation": True,
        "tenant_id": TENANT_A,
        "artifact_id": ARTIFACT_ID,
        "request_id": REQUEST_ID,
        "request_snapshot": req_snap,
        "revision": 1,
        "replaces_artifact_id": None,
        "class": "emergency_handoff",
        "mode": "fake_auto",
        "ratifier_operator_id": RATIFIER_ID,
        "ratified_by": "dean-rivera",
        "owner_operator_id": OWNER_ID,
        "owner_handle": "ops-chen",
        "contacts": contacts,
        "template_id": handoff.TEMPLATE_ID,
        "template_text": handoff.TEMPLATE,
        "slot_types": {"card_id": "uuid", "report_id": "uuid"},
        "graph_release_ref": GRAPH_REF,
        "settings_version": 1,
        "valid_from": vf_eh,
        "expires_at": ea_eh,
    }
    snap_canon = handoff.canonical(snap)
    art_sha = hashlib.sha256(snap_canon).hexdigest()
    proof_contacts = [
        {
            "contact_ref": item["contact_ref"],
            "endpoint_sha256": hashlib.sha256(item["endpoint"].encode("utf-8")).hexdigest(),
        }
        for item in contacts
    ]
    proof = {
        "schema": handoff.SCHEMA,
        "scope": "tenant",
        "simulation": True,
        "artifact_id": ARTIFACT_ID,
        "request_id": REQUEST_ID,
        "revision": 1,
        "artifact_sha256": art_sha,
        "replaces_artifact_id": None,
        "class": "emergency_handoff",
        "mode": "fake_auto",
        "owner_operator_id": OWNER_ID,
        "contacts": proof_contacts,
        "template_sha256": hashlib.sha256(handoff.TEMPLATE.encode("utf-8")).hexdigest(),
        "slot_types": {"card_id": "uuid", "report_id": "uuid"},
        "graph_release_ref": GRAPH_REF,
        "settings_version": 1,
        "valid_from": vf_eh,
        "expires_at": ea_eh,
        "reason": reason,
        "_actor": {"type": "human", "ref": "dean-rivera"},
    }
    row = {
        "tenant_id": TENANT_A,
        "artifact_id": ARTIFACT_ID,
        "request_id": REQUEST_ID,
        "request_snapshot": req_snap,
        "request_canonical_hex": handoff.canonical(req_snap).hex(),
        "artifact_snapshot": snap,
        "artifact_canonical_hex": snap_canon.hex(),
        "artifact_sha256": art_sha,
        "ratification_proof": proof,
        "revision": 1,
        "replaces_artifact_id": None,
        "mode": "fake_auto",
        "ratifier_operator_id": RATIFIER_ID,
        "ratified_by": "dean-rivera",
        "owner_operator_id": OWNER_ID,
        "owner_handle": "ops-chen",
        "graph_release_ref": GRAPH_REF,
        "settings_version": 1,
        "valid_from": FIXED_NOW.isoformat(),
        "expires_at": FIXED_EXPIRES.isoformat(),
    }
    sealed_payload = {k: v for k, v in proof.items() if k != "_actor"}
    envelope = {
        "tenant_id": TENANT_A,
        "seq": 1,
        "card_id": None,
        "literal": "emergency_handoff.artifact_ratified",
        "actor": {"type": "human", "ref": "dean-rivera"},
        "payload": sealed_payload,
    }
    encoded = handoff.canonical(envelope)
    row_hash = hashlib.sha256(encoded).digest()
    stage_row = ("10101010-1010-4101-8101-1010101056a1", None, copy.deepcopy(proof), True, FIXED_NOW)
    event_row = (1, None, "human", "dean-rivera", sealed_payload, encoded, None, row_hash, FIXED_NOW)
    return row, stage_row, event_row


def _artifact_handler(row, stage_row, event_row):
    def handler(sql, params):
        if sql == "SHOW transaction_isolation":
            return ("read committed",)
        if sql == "SELECT spine.current_tenant()":
            return (TENANT_A,)
        if sql.startswith(("SET LOCAL ", "LOCK TABLE ")):
            return None
        if sql.startswith("SELECT synthetic FROM spine.tenants"):
            return (True,)
        if sql.startswith("SELECT settings FROM spine.emergency_handoff_settings"):
            return (dict(handoff.SETTINGS),)
        if sql.startswith("SELECT to_jsonb(a) FROM spine.emergency_handoff_artifacts"):
            return (row,)
        if sql.startswith("SELECT artifact_id FROM spine.emergency_handoff_heads"):
            return (ARTIFACT_ID,)
        if sql.startswith("SELECT 1 FROM spine.emergency_handoff_revocations"):
            return None
        if sql == "SELECT clock_timestamp()":
            return (FIXED_NOW + timedelta(seconds=5),)
        if sql.startswith("SELECT r.release_id FROM spine.graph_releases"):
            return (GRAPH_REF,)
        if sql.startswith("SELECT o.handle FROM spine.operators"):
            oid = params["oid"]
            if oid == RATIFIER_ID:
                return ("dean-rivera",)
            if oid == OWNER_ID:
                return ("ops-chen",)
            return None
        if sql.startswith("SELECT staging_id,card_id,payload,folded,created_at FROM spine.event_staging"):
            return ("__rows__", [stage_row])
        if sql.startswith("SELECT 1 FROM spine.staging_quarantine"):
            return None
        if sql.startswith("SELECT seq,card_id,actor_type,actor_ref,payload,canonical_bytes,prev_hash,row_hash,recorded_at FROM spine.events"):
            return ("__rows__", [event_row])
        raise AssertionError(f"Unexpected SQL: {sql}")

    return handler


def _valid_handoff_request_and_entry():
    rendered = (
        f"Fictional emergency handoff for card {CARD_ID}; report {REPORT_ID}. "
        "Use the campus manual safety protocol."
    )
    req = {
        "schema": handoff_fake.SCHEMA,
        "tenant_id": TENANT_A,
        "episode_id": EPISODE_ID,
        "attempt_id": ATTEMPT_ID,
        "contact_index": 0,
        "artifact_id": ARTIFACT_ID,
        "artifact_sha256": "a" * 64,
        "contact_ref": "campus-safety-desk",
        "endpoint": FICTIONAL_ENDPOINT,
        "rendered_text": rendered,
        "rendered_sha256": hashlib.sha256(rendered.encode("utf-8")).hexdigest(),
    }
    entry = {
        "entry_at_db": "2026-08-04T04:00:00.000000Z",
        "first_due_at_db": "2026-08-04T04:01:00.000000Z",
        "permit_id": PERMIT_ID,
        "lease_generation": 1,
        "entry_epoch": {"fixture": "declared-only", "version": 1},
    }
    return handoff_fake._canonical(req), handoff_fake._canonical(entry)


class Issue3666TokenHealthGuardsTest(unittest.TestCase):
    """#3666 [P1]: C-level mock check + fail-closed missing-.info with autocommit."""

    def test_is_unittest_mock_rejects_class_property_spoof_exploding_class_and_meta_eq(self):
        self.assertTrue(token_mod._is_unittest_mock(Mock()))
        self.assertTrue(token_mod._is_unittest_mock(MagicMock()))
        self.assertTrue(token_mod._is_unittest_mock(NonCallableMock()))
        self.assertTrue(token_mod._is_unittest_mock(Mock(spec=int)))

        self.assertFalse(token_mod._is_unittest_mock(_ClassSpoofAsMock()))
        self.assertFalse(token_mod._is_unittest_mock(_ExplodingClassProp()))
        self.assertFalse(token_mod._is_unittest_mock(_HostileMetaMockSpoof()))

    def test_class_spoof_and_exploding_class_blocked_across_all_4_guards_and_13_callers(self):
        conn_callers = (
            ("token.issue_token", lambda c: token_mod.issue_token(c, tenant_id=TENANT_A, approval_id=APPROVAL_ID, kind="case")),
            ("token.load_token", lambda c: token_mod.load_token(c, tenant_id=TENANT_A, token_id=TOKEN_ID)),
            ("token.snapshot_commitment", lambda c: token_mod.snapshot_commitment(c, tenant_id=TENANT_A, snapshot_id=SNAP_ID)),
            ("lifecycle._end_notice", lambda c: lifecycle_mod._end_notice(c, tenant_id=TENANT_A, notice_id=NOTICE_ID, actor_ref="ops-lead", reason="done", act="resolve")),
            ("lifecycle.resolve_notice", lambda c: lifecycle_mod.resolve_notice(c, tenant_id=TENANT_A, notice_id=NOTICE_ID, actor_ref="ops-lead", reason="done")),
            ("lifecycle.expire_notice", lambda c: lifecycle_mod.expire_notice(c, tenant_id=TENANT_A, notice_id=NOTICE_ID, actor_ref="ops-lead", reason="done")),
            ("lifecycle.withdraw_notice", lambda c: lifecycle_mod.withdraw_notice(c, tenant_id=TENANT_A, notice_id=NOTICE_ID, actor_ref="ops-lead", reason="done")),
            ("lifecycle.reject_notice", lambda c: lifecycle_mod.reject_notice(c, tenant_id=TENANT_A, notice_id=NOTICE_ID, actor_ref="ops-lead", reason="done")),
            ("lifecycle.withdraw_from_approved_notice", lambda c: lifecycle_mod.withdraw_from_approved_notice(c, tenant_id=TENANT_A, notice_id=NOTICE_ID, actor_ref="ops-lead", reason="done")),
            ("lifecycle.expire_due_notices", lambda c: lifecycle_mod.expire_due_notices(c, tenant_id=TENANT_A)),
            ("lifecycle.complete_recalls", lambda c: lifecycle_mod.complete_recalls(c, tenant_id=TENANT_A)),
        )
        cur_callers = (
            ("lifecycle.complete_protect", lambda cur: lifecycle_mod.complete_protect(cur, tenant_id=TENANT_A, card_id=CARD_ID)),
            ("lifecycle.rest_holds", lambda cur: lifecycle_mod.rest_holds(cur, tenant_id=TENANT_A, card_id=CARD_ID)),
        )

        for label, bad_val in (
            ("class_spoof_mock", _ClassSpoofAsMock()),
            ("exploding_class", _ExplodingClassProp()),
            ("meta_eq_spoof", _HostileMetaMockSpoof()),
        ):
            bad_conns = (
                (f"closed_{label}", _NotifySpyConn(closed=bad_val)),
                (f"broken_{label}", _NotifySpyConn(broken=bad_val)),
                (f"tx_status_{label}", _NotifySpyConn(initial_status=bad_val)),
            )
            for caller_name, fn in conn_callers:
                for case_name, conn in bad_conns:
                    with self.subTest(caller=caller_name, case=case_name):
                        with self.assertRaises(RuntimeError):
                            fn(conn)
                        self.assertEqual(conn.executed, [])

            for caller_name, fn in cur_callers:
                for case_name, cur in (
                    (f"cur_closed_{label}", _NotifySpyCursor(_NotifySpyConn(), closed=bad_val)),
                    (f"cur_conn_closed_{label}", _NotifySpyCursor(_NotifySpyConn(closed=bad_val))),
                    (f"cur_conn_broken_{label}", _NotifySpyCursor(_NotifySpyConn(broken=bad_val))),
                    (f"cur_conn_tx_status_{label}", _NotifySpyCursor(_NotifySpyConn(initial_status=bad_val))),
                ):
                    with self.subTest(caller=caller_name, case=case_name):
                        with self.assertRaises(RuntimeError):
                            fn(cur)
                        self.assertEqual(cur.connection.executed, [])

        # Spoofed/exploding autocommit on IDLE connection must fail closed in _read_only_tx_if_idle
        read_callers = (
            ("token.load_token", lambda c: token_mod.load_token(c, tenant_id=TENANT_A, token_id=TOKEN_ID)),
            ("token.snapshot_commitment", lambda c: token_mod.snapshot_commitment(c, tenant_id=TENANT_A, snapshot_id=SNAP_ID)),
            ("lifecycle.expire_due_notices", lambda c: lifecycle_mod.expire_due_notices(c, tenant_id=TENANT_A)),
        )
        for label, bad_ac in (
            ("class_spoof_mock", _ClassSpoofAsMock(truthy=False)),
            ("exploding_class", _ExplodingClassProp()),
            ("meta_eq_spoof", _HostileMetaMockSpoof()),
        ):
            for caller_name, fn in read_callers:
                with self.subTest(caller=caller_name, autocommit=label):
                    conn = _NotifySpyConn(autocommit=bad_ac)
                    with self.assertRaises(RuntimeError):
                        fn(conn)
                    self.assertEqual(conn.executed, [])
                    self.assertEqual(conn.leaked_bare_queries, 0)

    def test_missing_info_with_autocommit_fails_closed_while_mocks_and_minimal_stubs_work(self):
        class _ExplodingAutocommitNoInfoConn:
            closed = False
            broken = False

            @property
            def autocommit(self):
                raise ValueError("autocommit getter exploded")

            def cursor(self):
                raise AssertionError("cursor must not open")

        for label, bad_ac in (
            ("autocommit_false", False),
            ("autocommit_int_0", 0),
            ("autocommit_true", True),
            ("autocommit_none", None),
            ("autocommit_str", "false"),
            ("autocommit_class_spoof", _ClassSpoofAsMock(truthy=False)),
            ("autocommit_exploding_class", _ExplodingClassProp()),
            ("autocommit_hostile_repr", _HostileRepr()),
        ):
            with self.subTest(case=label):
                conn = _NotifySpyConn(autocommit=bad_ac, omit_info=True)
                with self.assertRaises(RuntimeError):
                    token_mod.load_token(conn, tenant_id=TENANT_A, token_id=TOKEN_ID)
                self.assertEqual(conn.executed, [])
                with self.assertRaises(RuntimeError):
                    lifecycle_mod.expire_due_notices(conn, tenant_id=TENANT_A)
                self.assertEqual(conn.executed, [])
                with self.assertRaises(RuntimeError):
                    token_mod.snapshot_commitment(conn, tenant_id=TENANT_A, snapshot_id=SNAP_ID)
                self.assertEqual(conn.executed, [])

        # Raising autocommit property without .info fails closed as RuntimeError
        with self.assertRaises(RuntimeError):
            token_mod._inspect_conn_status(_ExplodingAutocommitNoInfoConn())

        # Raising autocommit property WITH IDLE .info fails closed as RuntimeError in _read_only_tx_if_idle
        class _ExplodingAutocommitIdleConn:
            closed = False
            broken = False
            info = SimpleNamespace(transaction_status=pq.TransactionStatus.IDLE)

            @property
            def autocommit(self):
                raise ValueError("autocommit getter exploded on IDLE")

            def cursor(self):
                raise AssertionError("cursor must not open")

        with self.assertRaises(RuntimeError):
            token_mod.load_token(_ExplodingAutocommitIdleConn(), tenant_id=TENANT_A, token_id=TOKEN_ID)

        # Compatibility: real Mock/MagicMock, Mock(spec=psycopg.Connection), and lightweight stubs succeed
        self.assertIsNone(token_mod._inspect_conn_status(Mock()))
        self.assertIsNone(token_mod._inspect_conn_status(MagicMock()))
        self.assertIsNone(token_mod._inspect_conn_status(Mock(spec=psycopg.Connection)))
        self.assertIsNone(token_mod._inspect_conn_status(Mock(spec=["cursor", "transaction"])))
        self.assertIsNone(token_mod._inspect_conn_status(Mock(spec=["cursor", "transaction", "autocommit"])))
        minimal_stub = _NotifySpyConn(omit_info=True, omit_autocommit=True)
        self.assertIsNone(token_mod._inspect_conn_status(minimal_stub))

    def test_p1_1_exploding_properties_and_descriptors_fail_closed_across_all_7_health_attrs(self):
        """[P1-1]: Exploding @property raising EITHER ValueError OR AttributeError
        (plus custom descriptor raising AttributeError on class access) on all 7
        connection/cursor health attributes must fail closed with RuntimeError."""
        class _AlwaysAttrErrDesc:
            def __get__(self, inst, owner=None):
                raise AttributeError("always attr error descriptor")

        def _make_prop_class(attr: str, exc_factory, *, bases=()):
            ns = {
                "closed": False,
                "broken": False,
                "cursor": lambda self: (_ for _ in ()).throw(AssertionError("cursor must not open")),
                "transaction": lambda self: (_ for _ in ()).throw(AssertionError("tx must not open")),
            }
            if attr == "autocommit_idle":
                ns["info"] = SimpleNamespace(transaction_status=pq.TransactionStatus.IDLE)
                target = "autocommit"
            elif attr == "autocommit_no_info":
                target = "autocommit"
            else:
                target = attr

            if exc_factory is _AlwaysAttrErrDesc:
                ns[target] = _AlwaysAttrErrDesc()
            else:
                def _boom(self, _f=exc_factory):
                    raise _f()

                ns[target] = property(_boom)
            return type(f"_Boom_{attr}", bases, ns)

        for exc_label, exc_factory in (
            ("value_error", lambda: ValueError("boom value")),
            ("attribute_error", lambda: AttributeError("boom attr")),
            ("always_attr_err_descriptor", _AlwaysAttrErrDesc),
        ):
            # 1-5: conn.closed, conn.broken, conn.info, conn.autocommit (no info), conn.autocommit (IDLE)
            for attr in ("closed", "broken", "info", "autocommit_no_info", "autocommit_idle"):
                with self.subTest(exc=exc_label, target=f"conn.{attr}"):
                    conn = _make_prop_class(attr, exc_factory)()
                    with self.assertRaises(RuntimeError):
                        token_mod.load_token(conn, tenant_id=TENANT_A, token_id=TOKEN_ID)

            # 6: info.transaction_status
            with self.subTest(exc=exc_label, target="info.transaction_status"):
                info_cls = _make_prop_class("transaction_status", exc_factory)
                conn = _NotifySpyConn(info=info_cls())
                with self.assertRaises(RuntimeError):
                    token_mod.load_token(conn, tenant_id=TENANT_A, token_id=TOKEN_ID)
                self.assertEqual(conn.executed, [])

            # 7a: cur.closed, 7b: cur.connection
            for cur_attr in ("closed", "connection"):
                with self.subTest(exc=exc_label, target=f"cur.{cur_attr}"):
                    cur_cls = _make_prop_class(cur_attr, exc_factory)
                    cur = cur_cls()
                    with self.assertRaises(RuntimeError):
                        lifecycle_mod.complete_protect(cur, tenant_id=TENANT_A, card_id=CARD_ID)
                    with self.assertRaises(RuntimeError):
                        lifecycle_mod.rest_holds(cur, tenant_id=TENANT_A, card_id=CARD_ID)

        # Custom __getattr__ raising AttributeError on non-mock conn/cur must fail closed,
        # including when spoofing __class__ -> NonCallableMock (kills isinstance mock mutant)
        class _CustomGetattrConn:
            def __getattr__(self, name):
                raise AttributeError(f"dynamic attr {name} missing")

            def cursor(self):
                raise AssertionError("cursor must not open")

        class _SpoofCustomGetattrConn:
            @property
            def __class__(self):
                return NonCallableMock

            def __getattr__(self, name):
                raise AttributeError(f"spoofed dynamic attr {name} missing")

            def cursor(self):
                raise AssertionError("cursor must not open")

        for dynamic_conn in (_CustomGetattrConn(), _SpoofCustomGetattrConn()):
            with self.assertRaises(RuntimeError):
                token_mod.load_token(dynamic_conn, tenant_id=TENANT_A, token_id=TOKEN_ID)
            with self.assertRaises(RuntimeError):
                lifecycle_mod.complete_protect(dynamic_conn, tenant_id=TENANT_A, card_id=CARD_ID)

        # Custom __getattribute__ raising AttributeError (no declared health attr, no __getattr__)
        class _CustomGetattributeConn:
            def __getattribute__(self, name):
                raise AttributeError(f"custom getattribute refused {name}")

            def cursor(self):
                raise AssertionError("cursor must not open")

        with self.assertRaises(RuntimeError):
            token_mod.load_token(_CustomGetattributeConn(), tenant_id=TENANT_A, token_id=TOKEN_ID)

        # Unset __slots__ attributes (on closed and on __getattr__) must fail closed
        class _UnsetSlotConn:
            __slots__ = ("closed",)

            def cursor(self):
                raise AssertionError("cursor must not open")

        class _UnsetGetattrSlotConn:
            __slots__ = ("__getattr__",)

            def cursor(self):
                raise AssertionError("cursor must not open")

        for slot_conn in (_UnsetSlotConn(), _UnsetGetattrSlotConn()):
            with self.assertRaises(RuntimeError):
                token_mod.load_token(slot_conn, tenant_id=TENANT_A, token_id=TOKEN_ID)

        # Metaclasses hiding/faking/exploding __dir__ cannot bypass type.__dir__(type(obj))
        class _HideDirMeta(type):
            def __dir__(cls):
                return []

        class _FakeDirEqMeta(type):
            def __dir__(cls):
                class _NeverContains:
                    def __contains__(self, item):
                        return False

                    def __iter__(self):
                        return iter(())

                return _NeverContains()

        class _BoomDirMeta(type):
            def __dir__(cls):
                raise ValueError("dir boom")

        class _HiddenDirPropConn(metaclass=_HideDirMeta):
            @property
            def closed(self):
                raise AttributeError("hidden dir closed boom")

            def cursor(self):
                raise AssertionError("cursor must not open")

        class _HiddenDirDescConn(metaclass=_HideDirMeta):
            closed = _AlwaysAttrErrDesc()

            def cursor(self):
                raise AssertionError("cursor must not open")

        class _HiddenDirGetattrDescConn(metaclass=_HideDirMeta):
            __getattr__ = _AlwaysAttrErrDesc()

            def cursor(self):
                raise AssertionError("cursor must not open")

        class _HiddenDirSlotConn(metaclass=_HideDirMeta):
            __slots__ = ("closed",)

            def cursor(self):
                raise AssertionError("cursor must not open")

        class _FakeDirSlotConn(metaclass=_FakeDirEqMeta):
            __slots__ = ("closed",)

            def cursor(self):
                raise AssertionError("cursor must not open")

        class _BoomDirDescConn(metaclass=_BoomDirMeta):
            closed = _AlwaysAttrErrDesc()

            def cursor(self):
                raise AssertionError("cursor must not open")

        for meta_label, meta_conn in (
            ("hide_dir_prop", _HiddenDirPropConn()),
            ("hide_dir_closed_desc", _HiddenDirDescConn()),
            ("hide_dir_getattr_desc", _HiddenDirGetattrDescConn()),
            ("hide_dir_unset_slot", _HiddenDirSlotConn()),
            ("fake_dir_unset_slot", _FakeDirSlotConn()),
            ("boom_dir_closed_desc", _BoomDirDescConn()),
        ):
            with self.subTest(meta_case=meta_label):
                with self.assertRaises(RuntimeError):
                    token_mod.load_token(meta_conn, tenant_id=TENANT_A, token_id=TOKEN_ID)

    def test_u1_non_mock_conn_and_cursor_reject_mock_leaf_attributes(self):
        """PR #3707 U1 [P1]: Non-mock connections and cursors must NEVER tolerate
        unittest.mock leaf attributes (`closed`, `broken`, `autocommit`, `info`,
        `transaction_status`); only genuine NonCallableMock/MagicMock objects may."""
        # U1a: non-mock conn with closed=MagicMock() or broken=MagicMock()
        for label, bad_conn in (
            ("non_mock_closed_mock", _NotifySpyConn(closed=MagicMock())),
            ("non_mock_broken_mock", _NotifySpyConn(broken=MagicMock())),
            ("non_mock_closed_noncallable_mock", _NotifySpyConn(closed=NonCallableMock())),
            ("non_mock_broken_noncallable_mock", _NotifySpyConn(broken=NonCallableMock())),
        ):
            with self.subTest(case=label):
                with self.assertRaises(RuntimeError):
                    token_mod.load_token(bad_conn, tenant_id=TENANT_A, token_id=TOKEN_ID)
                self.assertEqual(bad_conn.executed, [])

        # U1b: non-mock conn missing .info with autocommit=MagicMock()
        conn_u1b = _NotifySpyConn(omit_info=True, autocommit=MagicMock())
        with self.assertRaises(RuntimeError):
            token_mod.load_token(conn_u1b, tenant_id=TENANT_A, token_id=TOKEN_ID)
        self.assertEqual(conn_u1b.executed, [])

        # U1c: non-mock conn with info.transaction_status=MagicMock() or info=MagicMock()
        for label, bad_info in (
            ("tx_status_magic_mock", SimpleNamespace(transaction_status=MagicMock())),
            ("info_magic_mock", MagicMock()),
        ):
            with self.subTest(case=label):
                conn_u1c = _NotifySpyConn(info=bad_info)
                with self.assertRaises(RuntimeError):
                    token_mod.load_token(conn_u1c, tenant_id=TENANT_A, token_id=TOKEN_ID)
                self.assertEqual(conn_u1c.executed, [])

        # U1d: non-mock IDLE conn with autocommit=MagicMock() in _read_only_tx_if_idle()
        conn_u1d = _NotifySpyConn(
            info=SimpleNamespace(transaction_status=pq.TransactionStatus.IDLE),
            autocommit=MagicMock(),
        )
        with self.assertRaises(RuntimeError):
            token_mod.load_token(conn_u1d, tenant_id=TENANT_A, token_id=TOKEN_ID)
        self.assertEqual(conn_u1d.executed, [])

        # U1e: non-mock cursor with cur.closed=MagicMock() or cur.connection=MagicMock()
        # (including __class__ -> NonCallableMock spoof) in _inspect_cursor_health()
        class _NonMockCurWithMockClosed:
            closed = MagicMock()

            def execute(self, *args, **kwargs):
                raise AssertionError("cursor.execute must not run")

        class _NonMockCurWithMockConn:
            closed = False
            connection = MagicMock()

            def execute(self, *args, **kwargs):
                raise AssertionError("cursor.execute must not run")

        class _SpoofMockCurWithMockConn:
            closed = False
            connection = MagicMock()

            @property
            def __class__(self):
                return NonCallableMock

            def execute(self, *args, **kwargs):
                raise AssertionError("cursor.execute must not run")

        for cur_label, bad_cur in (
            ("non_mock_cur_closed_mock", _NonMockCurWithMockClosed()),
            ("non_mock_cur_conn_mock", _NonMockCurWithMockConn()),
            ("spoof_mock_cur_conn_mock", _SpoofMockCurWithMockConn()),
        ):
            with self.subTest(case=cur_label):
                with self.assertRaises(RuntimeError):
                    token_mod._inspect_cursor_health(bad_cur)
                with self.assertRaises(RuntimeError):
                    lifecycle_mod.complete_protect(bad_cur, tenant_id=TENANT_A, card_id=CARD_ID)
                with self.assertRaises(RuntimeError):
                    lifecycle_mod.rest_holds(bad_cur, tenant_id=TENANT_A, card_id=CARD_ID)

        # Kills U1_T2/U1_T6/U1_T8/U1_T11: genuine Mock/MagicMock configured with non-mock invalid leaves fails closed
        mock_bad_closed = MagicMock()
        mock_bad_closed.closed = "bad"
        mock_bad_broken = MagicMock()
        mock_bad_broken.broken = "bad"
        mock_no_info_bad_ac = Mock(spec=["cursor", "autocommit"])
        mock_no_info_bad_ac.autocommit = False
        mock_bad_tx = MagicMock()
        mock_bad_tx.info.transaction_status = "bad"
        mock_idle_bad_ac = MagicMock()
        mock_idle_bad_ac.info.transaction_status = pq.TransactionStatus.IDLE
        mock_idle_bad_ac.autocommit = "bad"
        mock_cur_bad_closed = MagicMock()
        mock_cur_bad_closed.closed = "bad"

        for bad_mock_label, bad_mock_conn in (
            ("mock_bad_closed", mock_bad_closed),
            ("mock_bad_broken", mock_bad_broken),
            ("mock_no_info_bad_ac", mock_no_info_bad_ac),
            ("mock_bad_tx", mock_bad_tx),
            ("mock_idle_bad_ac", mock_idle_bad_ac),
        ):
            with self.subTest(case=bad_mock_label):
                with self.assertRaises(RuntimeError):
                    with token_mod._read_only_tx_if_idle(bad_mock_conn):
                        pass
        with self.assertRaises(RuntimeError):
            token_mod._inspect_cursor_health(mock_cur_bad_closed)

        # Positive controls: genuine MagicMock / NonCallableMock connections & cursors pass cleanly
        self.assertIsNone(token_mod._inspect_conn_status(MagicMock()))
        self.assertIsNone(token_mod._inspect_conn_status(NonCallableMock()))
        self.assertIsNone(token_mod._inspect_conn_status(Mock(spec=["cursor", "transaction", "autocommit"])))
        idle_mock_conn = MagicMock()
        idle_mock_conn.info.transaction_status = pq.TransactionStatus.IDLE
        with token_mod._read_only_tx_if_idle(idle_mock_conn):
            pass
        token_mod._inspect_cursor_health(MagicMock())
        token_mod._inspect_cursor_health(NonCallableMock())
        token_mod._inspect_cursor_health(_NotifySpyConn().cursor())


class Issue3667IsolatedCloseAndFakeValidationTest(unittest.TestCase):
    """#3667 [P1]: _isolated closes unusable conns; sweep/fake validate invariants & catch AttributeError."""

    def test_isolated_closes_unusable_open_conn_so_worker_handoff_exits_world_path(self):
        unusable_cases = (
            ("broken_true", {"broken": True, "tx_status": TransactionStatus.IDLE}),
            ("tx_intrans", {"broken": False, "tx_status": TransactionStatus.INTRANS}),
            ("tx_inerror", {"broken": False, "tx_status": TransactionStatus.INERROR}),
            ("tx_active", {"broken": False, "tx_status": TransactionStatus.ACTIVE}),
            ("tx_unknown", {"broken": False, "tx_status": TransactionStatus.UNKNOWN}),
            ("info_none", {"broken": False, "info_none": True}),
        )
        for label, conn_kwargs in unusable_cases:
            with self.subTest(case=label):
                conn = _HandoffStubConn(**conn_kwargs)
                out = {"failures": [], "contention": 0, "held": {"drift": 0, "cap": 0}}
                with self.assertRaises(psycopg.OperationalError):
                    handoff._isolated(
                        conn, TENANT_A, EPISODE_ID, out,
                        lambda: (_ for _ in ()).throw(psycopg.OperationalError("simulated fault")),
                    )
                self.assertEqual(conn.close_calls, 1)
                self.assertTrue(conn.closed)
                self.assertEqual(out["failures"], [])

        # If conn.close() itself fails, _isolated still re-raises the original error without masking
        conn_fail_close = _HandoffStubConn(broken=True, close_error=RuntimeError("close failed"))
        out_fc = {"failures": [], "contention": 0, "held": {"drift": 0, "cap": 0}}
        with self.assertRaisesRegex(psycopg.OperationalError, "original pass error"):
            handoff._isolated(
                conn_fail_close, TENANT_A, EPISODE_ID, out_fc,
                lambda: (_ for _ in ()).throw(psycopg.OperationalError("original pass error")),
            )
        self.assertEqual(conn_fail_close.close_calls, 1)

        # Healthy idle conn raising not_fictional re-raises WITHOUT closing conn
        healthy_conn = _HandoffStubConn()
        out_nf = {"failures": [], "contention": 0, "held": {"drift": 0, "cap": 0}}
        with self.assertRaises(handoff.HandoffRefused) as caught:
            handoff._isolated(
                healthy_conn, TENANT_A, EPISODE_ID, out_nf,
                lambda: handoff._fail("not_fictional", "enclosure only"),
            )
        self.assertEqual(caught.exception.code, "not_fictional")
        self.assertEqual(healthy_conn.close_calls, 0)
        self.assertFalse(healthy_conn.closed)

        # H10: Unusable open conn raising not_fictional MUST STILL be closed before re-raising!
        for label, bad_kwargs in (
            ("not_fictional_broken", {"broken": True, "tx_status": TransactionStatus.IDLE}),
            ("not_fictional_inerror", {"broken": False, "tx_status": TransactionStatus.INERROR}),
        ):
            with self.subTest(case=label):
                bad_nf_conn = _HandoffStubConn(**bad_kwargs)
                out_bad_nf = {"failures": [], "contention": 0, "held": {"drift": 0, "cap": 0}}
                with self.assertRaises(handoff.HandoffRefused) as caught_bad:
                    handoff._isolated(
                        bad_nf_conn, TENANT_A, EPISODE_ID, out_bad_nf,
                        lambda: handoff._fail("not_fictional", "enclosure only"),
                    )
                self.assertEqual(caught_bad.exception.code, "not_fictional")
                self.assertEqual(bad_nf_conn.close_calls, 1)
                self.assertTrue(bad_nf_conn.closed)

        # End-to-end through worker._handoff: pass error leaving conn broken/INTRANS MUST re-raise
        # (NOT wrap in worker._Partial) because _isolated closes conn first!
        def broken_on_discover_handler(sql, params):
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if sql.startswith("SELECT synthetic FROM spine.tenants"):
                return (True,)
            if sql == "SELECT clock_timestamp()":
                return (FIXED_NOW,)
            if sql.startswith("SELECT settings FROM spine.emergency_handoff_settings"):
                return (dict(handoff.SETTINGS),)
            if "c.overlay='contact_attempted'" in sql:
                return ("__rows__", [(CARD_ID,)])
            if sql.startswith("INSERT INTO spine.emergency_handoffs"):
                worker_conn.info.transaction_status = TransactionStatus.INERROR
                raise psycopg.OperationalError("connection stuck in INERROR")
            return None

        worker_conn = _HandoffStubConn(broken_on_discover_handler)
        with self.assertRaises(psycopg.OperationalError):
            worker_mod._handoff(worker_conn, tenant_id=TENANT_A, fake=None, claimant="worker-56u")
        self.assertTrue(worker_conn.closed)
        self.assertEqual(worker_conn.close_calls, 1)

    def test_u2a_unless_idle_handles_exploding_attrs_attr_error_and_int_closed_zero(self):
        """PR #3707 U2a [P1]: _unless_idle() and _conn_unusable() guard exploding
        @property/descriptor reads (RuntimeError & AttributeError), treat exact int
        closed=0 as open, close on non-bool/non-int closed or non-mock MagicMock flags,
        and never mask the original escaping exception."""
        class _BaseCloseSpy:
            def __init__(self):
                self.close_calls = 0

            def close(self):
                self.close_calls += 1

        # 1. @property broken raising RuntimeError or AttributeError while IDLE
        for exc_label, exc_factory in (
            ("broken_runtime_error", lambda: RuntimeError("broken getter boom")),
            ("broken_attr_error_idle", lambda: AttributeError("broken attr boom")),
        ):
            with self.subTest(case=exc_label):
                class _BoomBrokenConn(_BaseCloseSpy):
                    closed = False
                    info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

                    @property
                    def broken(self):
                        raise exc_factory()

                c1 = _BoomBrokenConn()
                handoff._unless_idle(c1)
                self.assertEqual(c1.close_calls, 1)

                # Inside _isolated with psycopg.OperationalError: closes conn AND preserves OperationalError
                c2 = _BoomBrokenConn()
                out = {"failures": [], "contention": 0, "held": {"drift": 0, "cap": 0}}
                with self.assertRaisesRegex(psycopg.OperationalError, "original wire fault"):
                    handoff._isolated(
                        c2, TENANT_A, EPISODE_ID, out,
                        lambda: (_ for _ in ()).throw(psycopg.OperationalError("original wire fault")),
                    )
                self.assertEqual(c2.close_calls, 1)
                self.assertEqual(out["failures"], [])

        # 2. @property closed / info / info.transaction_status raising RuntimeError or AttributeError
        for exc_cls in (RuntimeError, AttributeError):
            with self.subTest(target="closed", exc=exc_cls.__name__):
                class _BoomClosedConn(_BaseCloseSpy):
                    @property
                    def closed(self):
                        raise exc_cls("closed boom")

                c = _BoomClosedConn()
                handoff._unless_idle(c)
                self.assertEqual(c.close_calls, 1)

            with self.subTest(target="info", exc=exc_cls.__name__):
                class _BoomInfoConn(_BaseCloseSpy):
                    closed = False
                    broken = False

                    @property
                    def info(self):
                        raise exc_cls("info boom")

                c = _BoomInfoConn()
                handoff._unless_idle(c)
                self.assertEqual(c.close_calls, 1)

            with self.subTest(target="transaction_status", exc=exc_cls.__name__):
                class _BoomInfo:
                    @property
                    def transaction_status(self):
                        raise exc_cls("tx_status boom")

                class _BoomTxConn(_BaseCloseSpy):
                    closed = False
                    broken = False
                    info = _BoomInfo()

                c = _BoomTxConn()
                handoff._unless_idle(c)
                self.assertEqual(c.close_calls, 1)

        # 3. exact int closed=0 is open -> closes on broken=True/INERROR, stays open when healthy IDLE;
        #    closed=1/True skips close
        for label, broken_val, tx_val, expected_closes in (
            ("closed_0_broken", True, TransactionStatus.IDLE, 1),
            ("closed_0_inerror", False, TransactionStatus.INERROR, 1),
            ("closed_0_healthy_idle", False, TransactionStatus.IDLE, 0),
        ):
            with self.subTest(case=label):
                class _IntZeroClosedConn(_BaseCloseSpy):
                    closed = 0
                    broken = broken_val
                    info = SimpleNamespace(transaction_status=tx_val)

                c = _IntZeroClosedConn()
                handoff._unless_idle(c)
                self.assertEqual(c.close_calls, expected_closes)

        for closed_val in (True, 1):
            with self.subTest(already_closed=closed_val):
                class _AlreadyClosedConn(_BaseCloseSpy):
                    closed = closed_val
                    broken = True
                    info = SimpleNamespace(transaction_status=TransactionStatus.INERROR)

                c = _AlreadyClosedConn()
                handoff._unless_idle(c)
                self.assertEqual(c.close_calls, 0)

        # int subclasses (0 and 1) are NOT exact int -> fail closed across _conn_closed_or_broken/_conn_unusable/_unless_idle
        class _IntSub(int):
            pass

        for sub_val in (_IntSub(0), _IntSub(1)):
            with self.subTest(closed_int_sub=int(sub_val)):
                class _IntSubClosedConn(_BaseCloseSpy):
                    closed = sub_val
                    broken = False
                    info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

                c_sub = _IntSubClosedConn()
                self.assertTrue(handoff._conn_closed_or_broken(c_sub))
                self.assertTrue(handoff._conn_unusable(c_sub))
                handoff._unless_idle(c_sub)
                self.assertEqual(c_sub.close_calls, 1)

        # 4. Non-bool/non-int closed, non-mock MagicMock leaves, and __class__->NonCallableMock spoofs close
        class _WeirdClosedConn(_BaseCloseSpy):
            closed = "open"
            broken = False
            info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

        class _MockClosedLeafConn(_BaseCloseSpy):
            closed = MagicMock()
            broken = False
            info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

        class _MockBrokenLeafConn(_BaseCloseSpy):
            closed = False
            broken = MagicMock()
            info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

        class _MockTxLeafConn(_BaseCloseSpy):
            closed = False
            broken = False
            info = SimpleNamespace(transaction_status=MagicMock())

        class _MockInfoLeafConn(_BaseCloseSpy):
            closed = False
            broken = False
            info = MagicMock()

        class _SpoofMockClosedConn(_BaseCloseSpy):
            closed = MagicMock()
            broken = False
            info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

            @property
            def __class__(self):
                return NonCallableMock

        class _SpoofMockBrokenConn(_BaseCloseSpy):
            closed = False
            broken = MagicMock()
            info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

            @property
            def __class__(self):
                return NonCallableMock

        class _SpoofMockGetattrConn(_BaseCloseSpy):
            @property
            def __class__(self):
                return NonCallableMock

            def __getattr__(self, name):
                raise AttributeError(f"spoofed getattr {name}")

        for label, bad_conn in (
            ("weird_closed", _WeirdClosedConn()),
            ("mock_closed_leaf", _MockClosedLeafConn()),
            ("mock_broken_leaf", _MockBrokenLeafConn()),
            ("mock_tx_leaf", _MockTxLeafConn()),
            ("mock_info_leaf", _MockInfoLeafConn()),
            ("spoof_mock_closed", _SpoofMockClosedConn()),
            ("spoof_mock_broken", _SpoofMockBrokenConn()),
            ("spoof_mock_getattr", _SpoofMockGetattrConn()),
        ):
            with self.subTest(case=label):
                handoff._unless_idle(bad_conn)
                self.assertEqual(bad_conn.close_calls, 1)

        # 5. _HideDirMeta + _AlwaysAttrErrDesc / unset __slots__, unset __getattr__ slot, custom lookup hook
        class _AlwaysAttrErrDesc:
            def __get__(self, inst, owner=None):
                raise AttributeError("always attr err desc")

        class _HideDirMeta(type):
            def __dir__(cls):
                return []

        class _HideDirDescConn(_BaseCloseSpy, metaclass=_HideDirMeta):
            closed = _AlwaysAttrErrDesc()

        class _HideDirSlotConn(metaclass=_HideDirMeta):
            __slots__ = ("closed", "close_calls")

            def __init__(self):
                self.close_calls = 0

            def close(self):
                self.close_calls += 1

        class _UnsetClosedSlotConn:
            __slots__ = ("closed", "close_calls")

            def __init__(self):
                self.close_calls = 0

            def close(self):
                self.close_calls += 1

        class _UnsetGetattrSlotConn:
            __slots__ = ("__getattr__", "close_calls")

            def __init__(self):
                self.close_calls = 0

            def close(self):
                self.close_calls += 1

        class _CustomLookupHookConn(_BaseCloseSpy):
            def __getattribute__(self, name):
                if name == "closed":
                    raise AttributeError("custom lookup hook boom")
                return super().__getattribute__(name)

        for label, exotic_conn in (
            ("hide_dir_desc", _HideDirDescConn()),
            ("hide_dir_unset_slot", _HideDirSlotConn()),
            ("unset_closed_slot", _UnsetClosedSlotConn()),
            ("unset_getattr_slot", _UnsetGetattrSlotConn()),
            ("custom_lookup_hook", _CustomLookupHookConn()),
        ):
            with self.subTest(case=label):
                handoff._unless_idle(exotic_conn)
                self.assertEqual(exotic_conn.close_calls, 1)

        # 6. P1-1 parity between _conn_unusable() and _unless_idle():
        #    _NoInfoConn (closed=False, broken=False, no .info) closes & escalates in _isolated();
        #    _IntZeroHealthyConn (closed=0, broken=False, IDLE) is usable in _isolated() (records refusal, stays open);
        #    _conn_closed_or_broken(SimpleNamespace(closed=False)) is False (kills U2_H8).
        self.assertFalse(handoff._conn_closed_or_broken(SimpleNamespace(closed=False)))

        class _NoInfoConn(_BaseCloseSpy):
            closed = False
            broken = False

        c_noinfo = _NoInfoConn()
        self.assertTrue(handoff._conn_unusable(c_noinfo))
        out_noinfo = {"failures": [], "contention": 0, "held": {"drift": 0, "cap": 0}}
        with self.assertRaisesRegex(psycopg.OperationalError, "no info conn fault"):
            handoff._isolated(
                c_noinfo, TENANT_A, EPISODE_ID, out_noinfo,
                lambda: (_ for _ in ()).throw(psycopg.OperationalError("no info conn fault")),
            )
        self.assertEqual(c_noinfo.close_calls, 1)
        self.assertEqual(out_noinfo["failures"], [])

        class _IntZeroHealthyConn(_BaseCloseSpy):
            closed = 0
            broken = False
            info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

        c_z_ok = _IntZeroHealthyConn()
        self.assertFalse(handoff._conn_closed_or_broken(c_z_ok))
        self.assertFalse(handoff._conn_unusable(c_z_ok))
        out_z_ok = {"failures": [], "contention": 0, "held": {"drift": 0, "cap": 0}}
        handoff._isolated(
            c_z_ok, TENANT_A, EPISODE_ID, out_z_ok,
            lambda: handoff._fail("store_refused", "handled on int-zero open idle conn"),
        )
        self.assertEqual(c_z_ok.close_calls, 0)
        self.assertEqual(out_z_ok["failures"], [{"episode_id": EPISODE_ID, "error": "HandoffRefused"}])

        # 7. Safe no-ops: conn=None, minimal stub without closed/broken/info, Mock(spec=["close"]), MagicMock conn
        handoff._unless_idle(None)

        class _MinimalStubConn(_BaseCloseSpy):
            pass

        c_min = _MinimalStubConn()
        handoff._unless_idle(c_min)
        self.assertEqual(c_min.close_calls, 0)

        spec_close_mock = Mock(spec=["close"])
        handoff._unless_idle(spec_close_mock)
        self.assertEqual(spec_close_mock.close.call_count, 0)

        m_conn = MagicMock()
        handoff._unless_idle(m_conn)
        self.assertEqual(m_conn.close.call_count, 0)

    def test_u2b_isolated_closes_unusable_conn_on_any_escaping_exception(self):
        """PR #3707 U2b [P1]: _isolated() calls _unless_idle(conn) on EVERY escaping
        exception (OSError, TimeoutError, RuntimeError, KeyboardInterrupt, SystemExit)
        without masking it."""
        for exc_cls, msg in (
            (OSError, "socket reset"),
            (TimeoutError, "read timed out"),
            (RuntimeError, "unexpected driver fault"),
            (KeyboardInterrupt, "operator interrupt"),
            (SystemExit, "worker shutdown"),
        ):
            for state_label, conn_kwargs in (
                ("broken", {"broken": True, "tx_status": TransactionStatus.IDLE}),
                ("intrans", {"broken": False, "tx_status": TransactionStatus.INTRANS}),
                ("inerror", {"broken": False, "tx_status": TransactionStatus.INERROR}),
            ):
                with self.subTest(exc=exc_cls.__name__, state=state_label):
                    conn = _HandoffStubConn(**conn_kwargs)
                    out = {"failures": [], "contention": 0, "held": {"drift": 0, "cap": 0}}
                    with self.assertRaises(exc_cls) as caught:
                        handoff._isolated(
                            conn, TENANT_A, EPISODE_ID, out,
                            lambda _e=exc_cls, _m=msg: (_ for _ in ()).throw(_e(_m)),
                        )
                    self.assertIn(msg, str(caught.exception))
                    self.assertEqual(conn.close_calls, 1)
                    self.assertTrue(conn.closed)
                    self.assertIsNone(handoff._CLOSE_ATTEMPTED.get())

            # Healthy IDLE conn with escaping exception stays open
            with self.subTest(exc=exc_cls.__name__, state="healthy_idle"):
                ok_conn = _HandoffStubConn()
                out = {"failures": [], "contention": 0, "held": {"drift": 0, "cap": 0}}
                with self.assertRaises(exc_cls) as caught:
                    handoff._isolated(
                        ok_conn, TENANT_A, EPISODE_ID, out,
                        lambda _e=exc_cls, _m=msg: (_ for _ in ()).throw(_e(_m)),
                    )
                self.assertIn(msg, str(caught.exception))
                self.assertEqual(ok_conn.close_calls, 0)
                self.assertFalse(ok_conn.closed)
                self.assertIsNone(handoff._CLOSE_ATTEMPTED.get())

    def test_h7_h8_isolated_double_close_suppression_and_contextvar_reset(self):
        """Kills mutants H7/H8: double-close suppression on failing close + ContextVar reset
        across normal, handled refusal, OperationalError, Exception, BaseException, nested,
        and repeated calls."""
        out = {"failures": [], "contention": 0, "held": {"drift": 0, "cap": 0}}

        # 1. Double-close suppression when inner step calls _unless_idle and close() fails leaving open
        stuck_conn = _HandoffStubConn(
            broken=True,
            close_error=psycopg.OperationalError("close failed"),
        )

        def _inner_closes_then_raises():
            handoff._unless_idle(stuck_conn)
            raise psycopg.OperationalError("after inner _unless_idle")

        with self.assertRaises(psycopg.OperationalError):
            handoff._isolated(stuck_conn, TENANT_A, EPISODE_ID, out, _inner_closes_then_raises)
        self.assertEqual(stuck_conn.close_calls, 1)
        self.assertIsNone(handoff._CLOSE_ATTEMPTED.get())

        # 2. Repeated sequential call on the SAME conn object MUST NOT remember id(conn)
        with self.assertRaises(psycopg.OperationalError):
            handoff._isolated(stuck_conn, TENANT_A, EPISODE_ID, out, _inner_closes_then_raises)
        self.assertEqual(stuck_conn.close_calls, 2)
        self.assertIsNone(handoff._CLOSE_ATTEMPTED.get())

        # 3. Normal return resets ContextVar
        ok_conn = _HandoffStubConn()
        handoff._isolated(ok_conn, TENANT_A, EPISODE_ID, out, lambda: None)
        self.assertIsNone(handoff._CLOSE_ATTEMPTED.get())

        # 4. Handled refusal resets ContextVar
        handoff._isolated(
            ok_conn, TENANT_A, EPISODE_ID, out,
            lambda: handoff._fail("store_refused", "handled"),
        )
        self.assertIsNone(handoff._CLOSE_ATTEMPTED.get())

        # 5. Uncaught Exception resets ContextVar
        with self.assertRaises(RuntimeError):
            handoff._isolated(
                ok_conn, TENANT_A, EPISODE_ID, out,
                lambda: (_ for _ in ()).throw(RuntimeError("uncaught")),
            )
        self.assertIsNone(handoff._CLOSE_ATTEMPTED.get())

        # 6. BaseException (KeyboardInterrupt) resets ContextVar
        with self.assertRaises(KeyboardInterrupt):
            handoff._isolated(
                ok_conn, TENANT_A, EPISODE_ID, out,
                lambda: (_ for _ in ()).throw(KeyboardInterrupt()),
            )
        self.assertIsNone(handoff._CLOSE_ATTEMPTED.get())

        # 7. Nested _isolated via "regressed" -> inner close failure still suppresses double-close
        #    and outer finally resets ContextVar to None
        nested_conn = _HandoffStubConn(
            broken=True,
            close_error=psycopg.OperationalError("nested close failed"),
        )
        with mock.patch.object(
            handoff, "_clock",
            side_effect=psycopg.OperationalError("clock failed on broken conn"),
        ):
            with self.assertRaises(psycopg.OperationalError):
                handoff._isolated(nested_conn, TENANT_A, EPISODE_ID, out, lambda: "regressed")
        self.assertEqual(nested_conn.close_calls, 1)
        self.assertIsNone(handoff._CLOSE_ATTEMPTED.get())

    def test_sweep_refuses_uninitialized_or_malformed_fake_before_passes_1_to_2b(self):
        def tenancy_only(sql, params):
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            raise AssertionError(f"Passes 1-2b or _fictional must not run on bad fake: {sql}")

        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td).resolve()
            sdir = tmp / "store"
            sdir.mkdir()
            edir = tmp / "enroll"
            edir.mkdir()
            store_path, suid = handoff_fake.initialize_fake_store(sdir, enrollment=edir / "e.json")

            bare_uninit = object.__new__(handoff_fake.GovernedHandoffFake)

            only_uuid = object.__new__(handoff_fake.GovernedHandoffFake)
            only_uuid.store_uuid = suid

            missing_enrollment = object.__new__(handoff_fake.GovernedHandoffFake)
            missing_enrollment.store_uuid = suid
            missing_enrollment.path = store_path

            bad_uuid_upper = object.__new__(handoff_fake.GovernedHandoffFake)
            bad_uuid_upper.store_uuid = suid.upper()
            bad_uuid_upper.path = store_path
            bad_uuid_upper.enrollment = edir / "e.json"

            bad_uuid_obj = object.__new__(handoff_fake.GovernedHandoffFake)
            bad_uuid_obj.store_uuid = UUID(suid)
            bad_uuid_obj.path = store_path
            bad_uuid_obj.enrollment = edir / "e.json"

            bad_uuid_str_sub = object.__new__(handoff_fake.GovernedHandoffFake)
            bad_uuid_str_sub.store_uuid = _StrSub(suid)
            bad_uuid_str_sub.path = store_path
            bad_uuid_str_sub.enrollment = edir / "e.json"

            bad_path_str = object.__new__(handoff_fake.GovernedHandoffFake)
            bad_path_str.store_uuid = suid
            bad_path_str.path = str(store_path)
            bad_path_str.enrollment = edir / "e.json"

            bad_enroll_pure = object.__new__(handoff_fake.GovernedHandoffFake)
            bad_enroll_pure.store_uuid = suid
            bad_enroll_pure.path = store_path
            bad_enroll_pure.enrollment = PurePosixPath("/tmp/e.json")

            class _EvilPath(type(Path())):
                pass

            class _FakeSub(handoff_fake.GovernedHandoffFake):
                pass

            class _DuckFake:
                store_uuid = suid
                path = store_path
                enrollment = edir / "e.json"

            missing_path = object.__new__(handoff_fake.GovernedHandoffFake)
            missing_path.store_uuid = suid
            missing_path.enrollment = edir / "e.json"

            bad_uuid_urn = object.__new__(handoff_fake.GovernedHandoffFake)
            bad_uuid_urn.store_uuid = f"urn:uuid:{suid}"
            bad_uuid_urn.path = store_path
            bad_uuid_urn.enrollment = edir / "e.json"

            bad_path_sub = object.__new__(handoff_fake.GovernedHandoffFake)
            bad_path_sub.store_uuid = suid
            bad_path_sub.path = _EvilPath(store_path)
            bad_path_sub.enrollment = edir / "e.json"

            bad_enroll_sub = object.__new__(handoff_fake.GovernedHandoffFake)
            bad_enroll_sub.store_uuid = suid
            bad_enroll_sub.path = store_path
            bad_enroll_sub.enrollment = _EvilPath(edir / "e.json")

            bad_fakes = (
                ("bare_object_new", bare_uninit),
                ("only_store_uuid", only_uuid),
                ("missing_enrollment", missing_enrollment),
                ("missing_path", missing_path),
                ("uppercase_store_uuid", bad_uuid_upper),
                ("urn_uuid_store_uuid", bad_uuid_urn),
                ("uuid_obj_store_uuid", bad_uuid_obj),
                ("str_sub_store_uuid", bad_uuid_str_sub),
                ("str_path", bad_path_str),
                ("pure_posix_enrollment", bad_enroll_pure),
                ("evil_path_subclass", bad_path_sub),
                ("evil_enrollment_subclass", bad_enroll_sub),
                ("fake_subclass", _FakeSub(store_path, store_uuid=suid, enrollment=edir / "e.json")),
                ("duck_fake", _DuckFake()),
            )
            for label, bad_fake in bad_fakes:
                with self.subTest(fake=label):
                    conn = _HandoffStubConn(tenancy_only)
                    out_before = {"sentinel": 1}
                    with self.assertRaises(handoff.HandoffRefused) as caught:
                        handoff.sweep(conn, tenant_id=TENANT_A, fake=bad_fake, claimant="worker-56u", out=out_before)
                    self.assertEqual(caught.exception.code, "store_refused")
                    self.assertEqual(out_before, {"sentinel": 1})

            # [P1-3]: Hostile @property on store_uuid/path/enrollment raising RuntimeError or AttributeError
            valid_fake = handoff_fake.GovernedHandoffFake(store_path, store_uuid=suid, enrollment=edir / "e.json")
            for prop_attr in ("store_uuid", "path", "enrollment"):
                for exc_cls in (RuntimeError, AttributeError):
                    with self.subTest(hostile_prop=prop_attr, exc=exc_cls.__name__):
                        def _boom(self, _e=exc_cls):
                            raise _e(f"boom {prop_attr}")

                        conn = _HandoffStubConn(tenancy_only)
                        out_before = {"sentinel": 1}
                        with mock.patch.object(
                            handoff_fake.GovernedHandoffFake,
                            prop_attr,
                            property(_boom),
                            create=True,
                        ):
                            with self.assertRaises(handoff.HandoffRefused) as caught:
                                handoff.sweep(
                                    conn, tenant_id=TENANT_A, fake=valid_fake,
                                    claimant="worker-56u", out=out_before,
                                )
                        self.assertEqual(caught.exception.code, "store_refused")
                        self.assertEqual(out_before, {"sentinel": 1})

    def test_h16_sweep_binds_entry_validated_store_uuid_even_if_mutated_mid_pass1(self):
        """Kills mutant H16: Pass 3 _RECONCILE and _RESTORABLE must bind the entry-validated
        fake_store_uuid even if fake.store_uuid is mutated during Pass 1."""
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td).resolve()
            sdir = tmp / "store"
            sdir.mkdir()
            edir = tmp / "enroll"
            edir.mkdir()
            store_path, suid = handoff_fake.initialize_fake_store(sdir, enrollment=edir / "e.json")
            fake = handoff_fake.GovernedHandoffFake(store_path, store_uuid=suid, enrollment=edir / "e.json")
            mutated_uuid = "99999999-9999-4999-8999-9999999956f9"
            pass3_store_uuids: list[str] = []

            def sweep_handler(sql, params):
                if sql == "SHOW transaction_isolation":
                    return ("read committed",)
                if sql == "SELECT spine.current_tenant()":
                    return (TENANT_A,)
                if sql.startswith("SELECT synthetic FROM spine.tenants"):
                    return (True,)
                if sql == "SELECT clock_timestamp()":
                    return (FIXED_NOW,)
                if "c.overlay='contact_attempted'" in sql:
                    # Mutate fake.store_uuid during Pass 1 nomination!
                    fake.store_uuid = mutated_uuid
                    return ("__rows__", [])
                if "o.state='reconcile'" in sql or "a.expected_store_uuid IS NULL OR a.expected_store_uuid=%s" in sql:
                    pass3_store_uuids.append(params[1])
                    return ("__rows__", [])
                if sql.startswith("SELECT value FROM spine.send_policy"):
                    return ({"minutes": 15},)
                if sql.startswith("SELECT contact_ref,channel FROM spine.oncall_contacts"):
                    return None
                return ("__rows__", [])

            conn = _HandoffStubConn(sweep_handler)
            handoff.sweep(conn, tenant_id=TENANT_A, fake=fake, claimant="worker-56u")
            self.assertEqual(pass3_store_uuids, [suid, suid])

    def test_fake_init_validates_invariants_and_lookup_accept_catch_attribute_error(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td).resolve()
            sdir = tmp / "store"
            sdir.mkdir()
            edir = tmp / "enroll"
            edir.mkdir()
            store_path, suid = handoff_fake.initialize_fake_store(sdir, enrollment=edir / "e.json")
            enroll_path = edir / "e.json"

            # GovernedHandoffFake.__init__ rejects bad path, enrollment, and store_uuid
            class _BytesPathLike:
                def __fspath__(self):
                    return b"/tmp/x"

            class _StrSubPathLike:
                def __init__(self, s: str):
                    self._s = s

                def __fspath__(self):
                    return _StrSub(self._s)

            class _LawfulPathLike:
                def __init__(self, s: str):
                    self._s = s

                def __fspath__(self):
                    return self._s

            class _ExplodingPathLike:
                def __fspath__(self):
                    raise RuntimeError("fspath boom")

            class _EvilPathSubBoomFspath(type(Path())):
                def __fspath__(self):
                    raise RuntimeError("evil path sub fspath boom")

            class _EvilPathSubCoerced(type(Path())):
                def is_absolute(self):
                    raise AssertionError("subclass method must never run after coercion")

            class _BoomPath(type(Path())):
                def is_absolute(self):
                    raise AssertionError("BoomPath.is_absolute must never be called")

                def __fspath__(self):
                    raise AssertionError("BoomPath.__fspath__ must never be called")

            class _RuntimeErrorClassProp:
                @property
                def __class__(self):
                    raise RuntimeError("boom __class__ must not be read")

            bad_init_cases = (
                ("non_uuid_str", store_path, "not-a-uuid", enroll_path),
                ("uppercase_uuid", store_path, suid.upper(), enroll_path),
                ("uuid_obj", store_path, UUID(suid), enroll_path),
                ("str_sub_uuid", store_path, _StrSub(suid), enroll_path),
                ("none_path", None, suid, enroll_path),
                ("bytes_path", b"/tmp/x", suid, enroll_path),
                ("bytes_pathlike_path", _BytesPathLike(), suid, enroll_path),
                ("str_sub_pathlike_path", _StrSubPathLike(str(store_path)), suid, enroll_path),
                ("exploding_class_path", _RuntimeErrorClassProp(), suid, enroll_path),
                ("exploding_pathlike_path", _ExplodingPathLike(), suid, enroll_path),
                ("evil_path_sub_boom_path", _EvilPathSubBoomFspath(store_path), suid, enroll_path),
                ("nul_str_path", f"{store_path}\x00x", suid, enroll_path),
                ("nul_path_obj", Path(f"{store_path}\x00x"), suid, enroll_path),
                ("nul_pathlike_path", _LawfulPathLike(f"{store_path}\x00x"), suid, enroll_path),
                ("surrogate_high_str_path", f"{store_path}\ud800", suid, enroll_path),
                ("surrogate_low_path_obj", Path(f"{store_path}\udfff"), suid, enroll_path),
                ("surrogate_pathlike_path", _LawfulPathLike(f"{store_path}\ud800"), suid, enroll_path),
                ("none_enrollment", store_path, suid, None),
                ("bytes_enrollment", store_path, suid, b"/tmp/e"),
                ("bytes_pathlike_enrollment", store_path, suid, _BytesPathLike()),
                ("str_sub_pathlike_enrollment", store_path, suid, _StrSubPathLike(str(enroll_path))),
                ("exploding_class_enrollment", store_path, suid, _RuntimeErrorClassProp()),
                ("exploding_pathlike_enrollment", store_path, suid, _ExplodingPathLike()),
                ("evil_path_sub_boom_enrollment", store_path, suid, _EvilPathSubBoomFspath(enroll_path)),
                ("nul_str_enrollment", store_path, suid, f"{enroll_path}\x00e"),
                ("nul_path_enrollment", store_path, suid, Path(f"{enroll_path}\x00e")),
                ("surrogate_str_enrollment", store_path, suid, f"{enroll_path}\ud800"),
                ("surrogate_path_enrollment", store_path, suid, Path(f"{enroll_path}\udfff")),
            )
            for label, p, u, e in bad_init_cases:
                with self.subTest(init_case=label):
                    with self.assertRaises(ValueError):
                        handoff_fake.GovernedHandoffFake(p, store_uuid=u, enrollment=e)

            # Lawful str, Path, PathLike (exact str -> kills F7), and Path subclass coerce to exact _PATH_TYPE
            ok_fake = handoff_fake.GovernedHandoffFake(str(store_path), store_uuid=suid, enrollment=str(enroll_path))
            self.assertIs(type(ok_fake.path), type(Path()))
            self.assertIs(type(ok_fake.enrollment), type(Path()))

            pl_fake = handoff_fake.GovernedHandoffFake(
                _LawfulPathLike(str(store_path)),
                store_uuid=suid,
                enrollment=_LawfulPathLike(str(enroll_path)),
            )
            self.assertIs(type(pl_fake.path), type(Path()))
            self.assertIs(type(pl_fake.enrollment), type(Path()))
            self.assertEqual(
                pl_fake.lookup(tenant_id=TENANT_A, attempt_id=ATTEMPT_ID, request_sha256="a" * 64).status,
                "not_seen",
            )

            sub_coerced = handoff_fake.GovernedHandoffFake(
                _EvilPathSubCoerced(store_path),
                store_uuid=suid,
                enrollment=_EvilPathSubCoerced(enroll_path),
            )
            self.assertIs(type(sub_coerced.path), type(Path()))
            self.assertIs(type(sub_coerced.enrollment), type(Path()))
            self.assertEqual(
                sub_coerced.lookup(tenant_id=TENANT_A, attempt_id=ATTEMPT_ID, request_sha256="a" * 64).status,
                "not_seen",
            )

            # Mutated fake.path / fake.enrollment = BoomPath(...) fails closed in _connect() before touching BoomPath
            req_bytes, entry_bytes = _valid_handoff_request_and_entry()
            req_sha = hashlib.sha256(req_bytes).hexdigest()

            mutated_path_fake = handoff_fake.GovernedHandoffFake(store_path, store_uuid=suid, enrollment=enroll_path)
            mutated_path_fake.path = _BoomPath(store_path)
            mutated_enroll_fake = handoff_fake.GovernedHandoffFake(store_path, store_uuid=suid, enrollment=enroll_path)
            mutated_enroll_fake.enrollment = _BoomPath(enroll_path)

            uninit_bare = object.__new__(handoff_fake.GovernedHandoffFake)
            uninit_only_uuid = object.__new__(handoff_fake.GovernedHandoffFake)
            uninit_only_uuid.store_uuid = suid
            deleted_enroll = handoff_fake.GovernedHandoffFake(store_path, store_uuid=suid, enrollment=enroll_path)
            del deleted_enroll.enrollment

            for label, broken_fake in (
                ("bare_object_new", uninit_bare),
                ("only_store_uuid", uninit_only_uuid),
                ("deleted_enrollment", deleted_enroll),
                ("mutated_boom_path", mutated_path_fake),
                ("mutated_boom_enrollment", mutated_enroll_fake),
            ):
                with self.subTest(broken_fake=label):
                    res_l = broken_fake.lookup(tenant_id=TENANT_A, attempt_id=ATTEMPT_ID, request_sha256=req_sha)
                    self.assertEqual(res_l, handoff_fake.Lookup("unavailable"))
                    res_a = broken_fake.accept(req_bytes, entry=entry_bytes)
                    self.assertEqual(res_a, handoff_fake.Lookup("unavailable"))

            # F10: Direct _enrolled() calls on deleted_enroll / uninit_bare raise ValueError("fixture enrollment unavailable")
            for label, broken_fake in (("deleted_enrollment", deleted_enroll), ("bare_object_new", uninit_bare)):
                with self.subTest(direct_enrolled=label):
                    with self.assertRaisesRegex(ValueError, "fixture enrollment unavailable"):
                        broken_fake._enrolled()


class Issue3668HandoffAuthorityMutationTest(unittest.TestCase):
    """#3668 [P1]: HandoffAuthority.__init__ never mutates slots; _ISSUED_AUTHORITIES binds snapshot."""

    def test_recalling_init_on_issued_authority_refuses_without_mutating_any_slot(self):
        row, stage_row, event_row = _build_artifact_fixture()
        conn = _HandoffStubConn(_artifact_handler(row, stage_row, event_row))
        valid = handoff.load_authority(conn, tenant_id=TENANT_A, artifact_id=ARTIFACT_ID)
        orig_snapshot = (
            valid.tenant_id,
            valid.artifact_id,
            valid.artifact_sha256,
            valid.graph_release_ref,
            valid.owner_operator_id,
            valid.mode,
            valid.contacts,
            valid.expires_at,
        )

        # Direct re-invocation of __init__ with forged cross-tenant/endpoint values
        with self.assertRaises(handoff.HandoffRefused) as caught:
            valid.__init__(
                TENANT_B,
                OTHER_ARTIFACT_ID,
                "f" * 64,
                "forged-graph/v9",
                OTHER_OWNER_ID,
                "fake_auto",
                (("forged-contact", FICTIONAL_ENDPOINT_FORGED),),
                FIXED_EXPIRES + timedelta(days=365),
            )
        self.assertEqual(caught.exception.code, "store_refused")

        # All 8 slots MUST remain completely unchanged!
        after_snapshot = (
            valid.tenant_id,
            valid.artifact_id,
            valid.artifact_sha256,
            valid.graph_release_ref,
            valid.owner_operator_id,
            valid.mode,
            valid.contacts,
            valid.expires_at,
        )
        self.assertEqual(after_snapshot, orig_snapshot)
        self.assertTrue(handoff._is_issued_authority(valid))

        # Direct construction, replace, copy, deepcopy, pickle, subclassing still refused
        with self.assertRaises(handoff.HandoffRefused):
            handoff.HandoffAuthority(
                TENANT_B, OTHER_ARTIFACT_ID, "f" * 64, GRAPH_REF,
                OWNER_ID, "fake_auto", (("c", FICTIONAL_ENDPOINT),), FIXED_EXPIRES,
            )
        with self.assertRaises(handoff.HandoffRefused):
            dataclasses.replace(valid, tenant_id=TENANT_B)
        with self.assertRaises(handoff.HandoffRefused):
            copy.copy(valid)
        with self.assertRaises(handoff.HandoffRefused):
            copy.deepcopy(valid)
        with self.assertRaises(handoff.HandoffRefused):
            pickle.dumps(valid)

    def test_direct_slot_tampering_or_deletion_invalidates_issued_authority_in_enter(self):
        row, stage_row, event_row = _build_artifact_fixture()

        tamper_cases = (
            ("tenant_id_cross_tenant", "tenant_id", TENANT_B),
            ("tenant_id_evil_eq_str", "tenant_id", _EvilEqStr(TENANT_B)),
            ("tenant_id_hostile_eq", "tenant_id", _HostileEq()),
            ("artifact_id", "artifact_id", OTHER_ARTIFACT_ID),
            ("artifact_sha256", "artifact_sha256", "0" * 64),
            ("graph_release_ref", "graph_release_ref", "tampered/v1"),
            ("owner_operator_id", "owner_operator_id", OTHER_OWNER_ID),
            ("mode", "mode", "human_relay"),
            ("contacts", "contacts", (("campus-safety-desk", FICTIONAL_ENDPOINT_FORGED),)),
            ("expires_at", "expires_at", FIXED_EXPIRES + timedelta(days=30)),
        )
        for label, field_name, bad_val in tamper_cases:
            with self.subTest(tampered=label):
                conn = _HandoffStubConn(_artifact_handler(row, stage_row, event_row))
                valid = handoff.load_authority(conn, tenant_id=TENANT_A, artifact_id=ARTIFACT_ID)
                self.assertTrue(handoff._is_issued_authority(valid))

                object.__setattr__(valid, field_name, bad_val)
                self.assertFalse(handoff._is_issued_authority(valid))

                out = {"entered": 0, "accepted": 0, "refused": 0, "unknown": 0, "over_budget": 0, "failures": []}
                no_sql_conn = _HandoffStubConn(
                    lambda s, p: (_ for _ in ()).throw(AssertionError(f"SQL must not run: {s}"))
                )
                with mock.patch.object(handoff, "load_authority", return_value=valid):
                    with self.assertRaises(handoff.HandoffRefused) as caught:
                        handoff._enter(
                            no_sql_conn, TENANT_A, EPISODE_ID, None, "claimant-56u",
                            ATTEMPT_ID, 1, PERMIT_ID, ARTIFACT_ID, out,
                        )
                self.assertEqual(caught.exception.code, "store_refused")
                self.assertEqual(no_sql_conn.queries, [])

        # Slot deletion via object.__delattr__ also invalidates without crashing _is_issued_authority
        conn_del = _HandoffStubConn(_artifact_handler(row, stage_row, event_row))
        valid_del = handoff.load_authority(conn_del, tenant_id=TENANT_A, artifact_id=ARTIFACT_ID)
        object.__delattr__(valid_del, "tenant_id")
        self.assertFalse(handoff._is_issued_authority(valid_del))

        # GC cleanup removes dead entry from _ISSUED_AUTHORITIES even while _ISSUED_LOCK is held ([P2-1] RLock)
        conn_gc = _HandoffStubConn(_artifact_handler(row, stage_row, event_row))
        ephemeral = handoff.load_authority(conn_gc, tenant_id=TENANT_A, artifact_id=ARTIFACT_ID)
        aid = id(ephemeral)
        self.assertIn(aid, handoff._ISSUED_AUTHORITIES)
        with handoff._ISSUED_LOCK:
            del ephemeral
            gc.collect()
        self.assertNotIn(aid, handoff._ISSUED_AUTHORITIES)


class Issue3669FakeStoreCapContainerAndFrozenConstantsTest(unittest.TestCase):
    """#3669 [P1]: 65536B refused_refs cap, exact container + single-pass, frozen constants."""

    def test_tables_triggers_and_effective_are_frozen(self):
        self.assertIs(type(handoff_fake._TABLES), frozenset)
        self.assertIs(type(handoff_fake._TRIGGERS), frozenset)
        with self.assertRaises(AttributeError):
            handoff_fake._TABLES.add("rogue")
        with self.assertRaises(AttributeError):
            handoff_fake._TRIGGERS.clear()

        self.assertIs(type(handoff._EFFECTIVE), MappingProxyType)
        with self.assertRaises(TypeError):
            handoff._EFFECTIVE["artifact_revoked"] = "valid"

    def test_initialize_fake_store_enforces_65536_byte_cap_before_creating_files(self):
        # Construct exact 65536-byte canonical JSON list:
        # 1024 items -> "[" + 1024*("\"rXXXX" + pad + "\"") + 1023 commas + "]"
        # Let's build exact 65536 bytes deterministically:
        # 512 items each of length 125 chars -> 127 bytes quoted + 1 comma = 128 bytes each:
        # 512 * 128 - 1 comma + 2 brackets = 65537 bytes! Shorten last item by 1 char -> 65536 bytes exact!
        items_65537 = [f"r{i:04d}" + ("x" * 120) for i in range(512)]
        self.assertEqual(len(handoff_fake._canonical(items_65537)), 65537)
        items_65536 = items_65537[:-1] + [items_65537[-1][:-1]]
        self.assertEqual(len(handoff_fake._canonical(items_65536)), 65536)

        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td).resolve()

            # 65537 bytes: refused BEFORE creating any file or enrollment record!
            dir_over = tmp / "over"
            dir_over.mkdir()
            enroll_dir = tmp / "enroll"
            enroll_dir.mkdir()
            enroll_over = enroll_dir / "over.json"
            with self.assertRaises(ValueError):
                handoff_fake.initialize_fake_store(
                    dir_over, enrollment=enroll_over, refused_contact_refs=items_65537
                )
            self.assertEqual(list(dir_over.iterdir()), [])
            self.assertFalse(os.path.lexists(enroll_over))

            # 65536 bytes exact: succeeds AND GovernedHandoffFake opens and reads cleanly!
            dir_exact = tmp / "exact"
            dir_exact.mkdir()
            enroll_exact = enroll_dir / "exact.json"
            path, suid = handoff_fake.initialize_fake_store(
                dir_exact, enrollment=enroll_exact, refused_contact_refs=items_65536
            )
            fake = handoff_fake.GovernedHandoffFake(path, store_uuid=suid, enrollment=enroll_exact)
            res = fake.lookup(tenant_id=TENANT_A, attempt_id=ATTEMPT_ID, request_sha256="a" * 64)
            self.assertEqual(res.status, "not_seen")

    def test_initialize_fake_store_rejects_flipping_and_subclass_containers_without_iterating(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td).resolve()
            enroll_dir = tmp / "enroll"
            enroll_dir.mkdir()

            flip = _FlipRefs()
            bad_containers = (
                ("flip_refs_meta_eq", flip),
                ("list_subclass", _ListSub(["campus-safety-desk"])),
                ("meta_eq_list", _MetaEqList(["campus-safety-desk"])),
                ("tuple_subclass", _TupleSub(["campus-safety-desk"])),
                ("meta_eq_tuple", _MetaEqTuple(["campus-safety-desk"])),
                ("set", {"campus-safety-desk"}),
                ("str", "campus-safety-desk"),
                ("meta_eq_str_elem", [_MetaEqStr("campus-safety-desk")]),
                ("str_sub_elem", [_StrSub("campus-safety-desk")]),
                ("duplicate_elem", ["campus-safety-desk", "campus-safety-desk"]),
                ("nul_elem", ["bad\x00ref"]),
                ("control_elem", ["bad\nref"]),
            )
            for idx, (label, bad_refs) in enumerate(bad_containers):
                with self.subTest(case=label):
                    sdir = tmp / f"store_{idx}"
                    sdir.mkdir()
                    enroll = enroll_dir / f"e_{idx}.json"
                    with self.assertRaises(ValueError):
                        handoff_fake.initialize_fake_store(
                            sdir, enrollment=enroll, refused_contact_refs=bad_refs
                        )
                    self.assertEqual(list(sdir.iterdir()), [])
                    self.assertFalse(os.path.lexists(enroll))

            # FlipRefs must NEVER be iterated at all
            self.assertEqual(flip.iter_calls, 0)


class Issue3670LifecycleRequireDueAndAccumulatorsTest(unittest.TestCase):
    """#3670 [P1]: _end_notice require_due exact bool + due_before gate; expire_due_notices accumulators."""

    def test_end_notice_rejects_flip_bool_hostile_bool_and_non_bool_require_due_after_tenancy(self):
        class _ClassSpoofAsBool:
            @property
            def __class__(self):
                return bool

            def __bool__(self) -> bool:
                return True

        bad_require_dues = (
            ("flip_bool", _FlipBool([False, False, True])),
            ("hostile_bool", _HostileBool()),
            ("class_spoof_bool", _ClassSpoofAsBool()),
            ("int_1", 1),
            ("int_0", 0),
            ("str_true", "true"),
            ("none", None),
            ("meta_eq_bool", _MetaEqBool()),
            ("hostile_repr", _HostileRepr()),
        )
        for label, bad_rd in bad_require_dues:
            with self.subTest(require_due=label):
                conn = _NotifySpyConn(autocommit=False)
                with self.assertRaises(ValueError):
                    lifecycle_mod._end_notice(
                        conn,
                        tenant_id=TENANT_A,
                        notice_id=NOTICE_ID,
                        actor_ref="ops-lead",
                        reason="ending check",
                        act="expire",
                        require_due=bad_rd,
                    )
                self.assertEqual([q for q, _ in conn.executed], ["SELECT spine.current_tenant()"])
                self.assertEqual(conn.rollbacks, 1)
                self.assertIs(conn.info.transaction_status, pq.TransactionStatus.IDLE)
                if isinstance(bad_rd, _FlipBool):
                    self.assertEqual(bad_rd.calls, 0)

    def test_end_notice_refuses_due_before_when_require_due_is_false(self):
        for label, bad_due in (
            ("aware_utc_dt", FIXED_NOW),
            ("hostile_bool", _HostileBool()),
            ("hostile_repr", _HostileRepr()),
        ):
            with self.subTest(due_before=label):
                conn = _NotifySpyConn(autocommit=False)
                with self.assertRaises(ValueError):
                    lifecycle_mod._end_notice(
                        conn,
                        tenant_id=TENANT_A,
                        notice_id=NOTICE_ID,
                        actor_ref="ops-lead",
                        reason="ending check",
                        act="expire",
                        require_due=False,
                        due_before=bad_due,
                    )
                self.assertEqual([q for q, _ in conn.executed], ["SELECT spine.current_tenant()"])
                self.assertEqual(conn.rollbacks, 1)
                self.assertIs(conn.info.transaction_status, pq.TransactionStatus.IDLE)

    def test_end_notice_preserves_ruling_140_tenancy_first_before_require_due_and_due_before(self):
        for session_tenant, expected_phrase in (
            (TENANT_B, "session's tenant"),
            (None, "no tenant context"),
        ):
            def _handler(q: str, _params, st=session_tenant):
                if q == "SELECT spine.current_tenant()":
                    return [(st,)], 1
                raise AssertionError(f"unexpected SQL: {q}")

            for label, kwargs in (
                ("hostile_require_due", {"require_due": _HostileBool()}),
                ("due_before_with_false", {"require_due": False, "due_before": FIXED_NOW}),
            ):
                with self.subTest(session_tenant=session_tenant, case=label):
                    conn = _NotifySpyConn(_handler, autocommit=False)
                    with self.assertRaises(ValueError) as caught:
                        lifecycle_mod._end_notice(
                            conn,
                            tenant_id=TENANT_A,
                            notice_id=NOTICE_ID,
                            actor_ref="ops-lead",
                            reason="ok",
                            act="expire",
                            **kwargs,
                        )
                    self.assertIn(expected_phrase, str(caught.exception).lower())
                    self.assertEqual([q for q, _ in conn.executed], ["SELECT spine.current_tenant()"])
                    self.assertEqual(conn.rollbacks, 1)
                    self.assertIs(conn.info.transaction_status, pq.TransactionStatus.IDLE)

    def test_expire_due_notices_rejects_non_list_errors_and_activated_before_notice_sql(self):
        bad_accumulators = (
            ("dict", {}),
            ("tuple", ()),
            ("set", set()),
            ("str", "errors"),
            ("int", 7),
            ("list_subclass", _ListSub()),
            ("meta_eq_list", _MetaEqList()),
            ("hostile_bool", _HostileBool()),
            ("hostile_repr", _HostileRepr()),
        )
        for field_name in ("errors", "activated"):
            for label, bad_acc in bad_accumulators:
                with self.subTest(field=field_name, bad=label):
                    conn = _NotifySpyConn(autocommit=False)
                    with self.assertRaises(ValueError):
                        lifecycle_mod.expire_due_notices(
                            conn,
                            tenant_id=TENANT_A,
                            **{field_name: bad_acc},
                        )
                    # Only SET TRANSACTION READ ONLY + SELECT spine.current_tenant() ran — ZERO spine.notices SQL!
                    self.assertFalse(
                        any("spine.notices" in q for q, _ in conn.executed),
                        conn.executed,
                    )
                    self.assertEqual(conn.rollbacks, 1)
                    self.assertIs(conn.info.transaction_status, pq.TransactionStatus.IDLE)

        # Tenancy-first & conn-health ordering preserved on expire_due_notices
        conn_closed = _NotifySpyConn(closed=True)
        with self.assertRaises(RuntimeError):
            lifecycle_mod.expire_due_notices(conn_closed, tenant_id=TENANT_A, errors={}, activated=())
        self.assertEqual(conn_closed.executed, [])

        for session_tenant, expected_phrase in (
            (TENANT_B, "session's tenant"),
            (None, "no tenant context"),
        ):
            def _wrong_tenant(q: str, _params, st=session_tenant):
                if q == "SELECT spine.current_tenant()":
                    return [(st,)], 1
                raise AssertionError(f"unexpected SQL: {q}")

            conn_t = _NotifySpyConn(_wrong_tenant, autocommit=False)
            with self.assertRaises(ValueError) as caught:
                lifecycle_mod.expire_due_notices(conn_t, tenant_id=TENANT_A, errors={}, activated=())
            self.assertIn(expected_phrase, str(caught.exception).lower())
            self.assertIs(conn_t.info.transaction_status, pq.TransactionStatus.IDLE)

        # Lawful empty exact lists still work cleanly
        def _empty_due(q: str, _params):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_A,)], 1
            if q.startswith("SELECT notice_id, state, expiry FROM spine.notices"):
                return [], 0
            raise AssertionError(f"unexpected SQL: {q}")

        errs: list[dict] = []
        acts: list[dict] = []
        conn_ok = _NotifySpyConn(_empty_due, autocommit=False)
        res = lifecycle_mod.expire_due_notices(conn_ok, tenant_id=TENANT_A, errors=errs, activated=acts)
        self.assertEqual(res, [])
        self.assertEqual(errs, [])
        self.assertEqual(acts, [])
        self.assertIs(conn_ok.info.transaction_status, pq.TransactionStatus.IDLE)


if __name__ == "__main__":
    unittest.main()
