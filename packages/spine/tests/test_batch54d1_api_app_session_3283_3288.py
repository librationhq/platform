"""Batch 54D-1 (Closes #3283, #3284, #3285, #3286, #3287, #3288) — Zero-DB
red-first regression witnesses for `packages/spine/api/app.py` and
`packages/spine/api/session.py`.

Zero-database tests (classified `--no-database` by `road/suite.py`; imports no
`db_util`), driving public routes and internal helpers with fictional data only
(`example.edu`, `+12015550141`, synthetic UUIDs).

Failure modes witnessed red-first before the fixes:
  * #3286 (`app.py` & `session.py`): `CrossTenantStr`/`SplitStr` (`str`
    subclasses), `UUID` subclasses, and `urn:uuid:` strings must be refused via
    `reasons.require_canonical_uuid` at function entry strictly BEFORE SQL or
    HMAC calls (`_notice_words`, `_record_fetch`, `_receive_ordinary_web_report`,
    `_seal_deflection`, `_resolve_operator`, `_session_id`, `_session_is_open`,
    `_verify_token`).
  * #3283 (`app.py`): `_notice_words` and `_receive_ordinary_web_report` must
    fail closed with `RuntimeError` on `TransactionStatus.INERROR` regardless
    of `conn.autocommit`; `_notice_words` must run inside `conn.transaction()`
    with nested savepoints so `autocommit=False, IDLE` never leaks `INTRANS`
    and a `psycopg.Error` on `SELECT synthetic FROM spine.tenants` rolls back
    only its savepoint without cascading `INERROR` into `_NOTICE_WORDS`.
  * #3284 (`app.py`): `console_queue` and `console_card_evidence` must enforce
    exact `type(operator) is session.WitnessedOperator`, verify canonical
    equality between `operator.tenant_id` and `SPINE_TENANT_ID` (failing closed
    with HTTP 403 on mismatch or subclass forgery), and scope reads and
    `access.seal` by canonical `operator.tenant_id`.
  * #3285 (`app.py`): `validation_refused` must bound serialized errors to
    `_MAX_VALIDATION_ERRORS` (20), adding `"truncated": True` and
    `"total_errors": total` only when truncated, eliminating unauthenticated
    JSON amplification while keeping small 422 payloads byte-identical.
  * #3287 (`app.py`): `_safety_line_elevated` must delegate to single-connection
    `_safety_line_elevated_on(conn)` inside ONE `_conn()` block (zero nested
    `psycopg.connect`), while preserving fail-toward-open semantics and
    `DbProviderHealth` fault-injection compatibility.
  * #3288 (`session.py`): `require_operator` must combine the operator lookup
    and `NOT EXISTS (... spine.operator_session_ends ...)` check into ONE query
    on ONE connection (eliminating the 2-conn vs 1-conn revoked-token oracle),
    and successful `login()` / `oidc_callback()` must revoke any valid
    unexpired prior `SESSION_COOKIE` for this tenant in
    `spine.operator_session_ends` without leaking secrets or breaking
    first-time / invalid-cookie sign-ins.
"""
from __future__ import annotations

import contextlib
import json
import os
import pathlib
import sys
import time
import unittest
import uuid
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi import HTTPException  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import app as api  # noqa: E402
from packages.spine.api import oidc, session  # noqa: E402
from packages.spine.console.queue import Backlog, QueuePage  # noqa: E402
from packages.spine.notify.compose import artifact_hash  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-0000000054d1"
TENANT_B = "00000000-0000-4000-8000-0000000054d2"
OPERATOR_ID = "00000000-0000-4000-8000-0000000054a1"
DELIVERY_ID = "00000000-0000-4000-8000-0000000054b1"
CARD_ID = "00000000-0000-4000-8000-0000000054c1"
REPORT_ID = "00000000-0000-4000-8000-0000000054e1"
NOTICE_ID = "00000000-0000-4000-8000-0000000054f1"
SESSION_SECRET = "fictional-batch54d1-session-secret"
FICTIONAL_PHONE = "+12015550141"
APP_LOG = "packages.spine.api.app"
SESSION_LOG = "packages.spine.api.session"
TX_IDLE = psycopg.pq.TransactionStatus.IDLE
TX_INTRANS = psycopg.pq.TransactionStatus.INTRANS
TX_INERROR = psycopg.pq.TransactionStatus.INERROR


class _CrossTenantStr(str):
    """Adversarial `str` subclass that lies about equality (claims to equal
    `claimed`) while storing `actual` for SQL binding or HMAC framing."""

    def __new__(cls, actual: str, claimed: str = TENANT_A):
        obj = super().__new__(cls, actual)
        obj._claimed = claimed
        return obj

    def __eq__(self, other):
        if other == self._claimed:
            return True
        return super().__eq__(other)

    def __ne__(self, other):
        return not self.__eq__(other)

    def __hash__(self):
        return hash(self._claimed)


class _SplitStr(str):
    """Adversarial `str` subclass whose `__str__` flips values across reads."""

    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, first)
        obj._vals = (first, second)
        obj._calls = 0
        return obj

    def __str__(self):
        idx = min(self._calls, 1)
        self._calls += 1
        return self._vals[idx]


class _TrickyUUID(uuid.UUID):
    """Adversarial `uuid.UUID` subclass."""


class _ForgedOperator(session.WitnessedOperator):
    """Adversarial `WitnessedOperator` subclass."""


def _forbid_db(*_args, **_kwargs):
    raise AssertionError("database connection must not open on refused input")


def _signed_artifact(rendered_body: str = "Fictional shelter in place until all-clear.") -> tuple[dict, bytes]:
    art = {
        "recipient_count": 2,
        "criteria_version": "impact/v1",
        "snapshot_id": "00000000-0000-4000-8000-0000000054aa",
        "criteria_trace": {"rule": "building_occupants", "zone": "west-hall"},
        "sample": ["student-a@example.edu"],
        "sample_suppressed": False,
        "k_threshold": 5,
        "template_release": "notice-templates/v2",
        "template_id": "ordinary.urgent",
        "template_slots": {"campus": "Meridian Ridge University (synthetic)"},
        "instruction": "Move to west atrium.",
        "rendered_body": rendered_body,
        "link_rule": "append_url",
    }
    return art, artifact_hash(art)


class _TxStateCursor:
    """In-memory cursor modeling PostgreSQL transaction state transitions
    (autocommit=False implicit BEGIN, INERROR rejection, and savepoint rollback)."""

    def __init__(self, conn: "_TxStateConn") -> None:
        self._conn = conn
        self._row = None

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, query, params=None):
        sql = " ".join(str(query).split())
        if self._conn.info.transaction_status == TX_INERROR:
            raise psycopg.errors.InFailedSqlTransaction(
                "current transaction is aborted, commands ignored until end of transaction block"
            )
        # Model psycopg3 autocommit=False implicit transaction start on first statement.
        if not self._conn.autocommit and self._conn.info.transaction_status == TX_IDLE:
            self._conn.info.transaction_status = TX_INTRANS
        self._conn.executed.append((sql, params))
        try:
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
                    if callable(handler):
                        self._row = handler(sql, params)
                    else:
                        self._row = handler
                    return
            self._row = None
        except psycopg.Error:
            if self._conn.info.transaction_status == TX_INTRANS:
                self._conn.info.transaction_status = TX_INERROR
            raise

    def fetchone(self):
        return self._row


class _TxStateConn:
    """In-memory psycopg3 connection state machine for offline #3283/#3286 tests."""

    def __init__(
        self,
        *,
        session_tenant: str | None = TENANT_A,
        autocommit: bool = False,
        tx_status=TX_IDLE,
        handlers: list[tuple[str, object]] | None = None,
    ) -> None:
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.handlers = list(handlers or [])
        self.executed: list[tuple[str, object]] = []
        self.tx_depth = 0

    def cursor(self):
        return _TxStateCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        if self.info.transaction_status == TX_INERROR:
            raise psycopg.errors.InFailedSqlTransaction(
                "cannot open transaction/savepoint on aborted connection"
            )
        was_outer = self.info.transaction_status == TX_IDLE
        prev_status = self.info.transaction_status
        if was_outer:
            self.info.transaction_status = TX_INTRANS
        self.tx_depth += 1
        try:
            yield
        except BaseException:
            # Outer tx rolls back to IDLE; nested savepoint rolls back to healthy INTRANS.
            self.info.transaction_status = TX_IDLE if was_outer else prev_status
            raise
        else:
            if was_outer:
                self.info.transaction_status = TX_IDLE
        finally:
            self.tx_depth -= 1


# ── Issue #3286: str/UUID subclass & urn:uuid: canonicalization ──────────────


class Issue3286CanonicalUuidHardeningTest(unittest.TestCase):
    """#3286 [P0]: Reject str/UUID subclasses and `urn:uuid:` strictly BEFORE
    SQL or HMAC across `app.py` and `session.py`."""

    def setUp(self):
        self._env = mock.patch.dict(
            os.environ,
            {
                "SPINE_TENANT_ID": TENANT_A,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
            },
        )
        self._env.start()
        self.addCleanup(self._env.stop)

    def test_notice_words_rejects_subclass_and_urn_uuid_before_sql(self):
        conn = _TxStateConn(session_tenant=TENANT_A, autocommit=True)
        bad_tenants = (
            _CrossTenantStr(TENANT_B, claimed=TENANT_A),
            _SplitStr(TENANT_A, TENANT_B),
            _TrickyUUID(TENANT_A),
            f"urn:uuid:{TENANT_A}",
            "not-a-uuid",
        )
        for bad_t in bad_tenants:
            with self.subTest(bad_tenant=type(bad_t).__name__, val=repr(bad_t)):
                with self.assertRaises(ValueError):
                    api._notice_words(conn, bad_t, DELIVERY_ID, "notice_active", True)
                self.assertEqual(conn.executed, [], "SQL ran on invalid tenant_id")

        bad_deliveries = (
            _CrossTenantStr(DELIVERY_ID, claimed=DELIVERY_ID),
            _TrickyUUID(DELIVERY_ID),
            f"urn:uuid:{DELIVERY_ID}",
            "not-a-uuid",
        )
        for bad_d in bad_deliveries:
            with self.subTest(bad_delivery=type(bad_d).__name__, val=repr(bad_d)):
                with self.assertRaises(ValueError):
                    api._notice_words(conn, TENANT_A, bad_d, "notice_active", True)
                self.assertEqual(conn.executed, [], "SQL ran on invalid delivery_id")

    def test_record_fetch_rejects_subclass_and_urn_uuid_before_sql(self):
        conn = _TxStateConn(session_tenant=TENANT_A, autocommit=True)
        for kwargs_label, args in (
            ("tenant_subclass", (_CrossTenantStr(TENANT_B, claimed=TENANT_A), DELIVERY_ID, CARD_ID)),
            ("tenant_urn", (f"urn:uuid:{TENANT_A}", DELIVERY_ID, CARD_ID)),
            ("delivery_subclass", (TENANT_A, _CrossTenantStr(DELIVERY_ID, claimed=DELIVERY_ID), CARD_ID)),
            ("delivery_urn", (TENANT_A, f"urn:uuid:{DELIVERY_ID}", CARD_ID)),
            ("card_subclass", (TENANT_A, DELIVERY_ID, _TrickyUUID(CARD_ID))),
            ("card_urn", (TENANT_A, DELIVERY_ID, f"urn:uuid:{CARD_ID}")),
        ):
            with self.subTest(case=kwargs_label):
                with self.assertRaises(ValueError):
                    api._record_fetch(conn, *args)
                self.assertEqual(conn.executed, [], "SQL ran before canonical UUID check")

    def test_receive_ordinary_web_report_rejects_subclass_and_urn_before_sql(self):
        conn = _TxStateConn(session_tenant=TENANT_A, autocommit=True)
        for label, bad_t in (
            ("cross_tenant_str", _CrossTenantStr(TENANT_B, claimed=TENANT_A)),
            ("split_str", _SplitStr(TENANT_A, TENANT_B)),
            ("tricky_uuid", _TrickyUUID(TENANT_A)),
            ("urn_uuid", f"urn:uuid:{TENANT_A}"),
        ):
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    api._receive_ordinary_web_report(
                        conn,
                        tenant_id=bad_t,
                        content_text="Fictional hallway light flickers.",
                        reporter_ref=None,
                        occurred_at=None,
                    )
                self.assertEqual(conn.executed, [], "SQL ran before canonical tenant check")

    def test_seal_deflection_rejects_subclass_and_urn_before_conn(self):
        with mock.patch.object(api, "_conn", side_effect=_forbid_db):
            for label, t_val, r_val in (
                ("tenant_cross_str", _CrossTenantStr(TENANT_B, claimed=TENANT_A), uuid.UUID(REPORT_ID)),
                ("tenant_urn", f"urn:uuid:{TENANT_A}", uuid.UUID(REPORT_ID)),
                ("report_tricky_uuid", TENANT_A, _TrickyUUID(REPORT_ID)),
                ("report_cross_str", TENANT_A, _CrossTenantStr(REPORT_ID, claimed=REPORT_ID)),
                ("report_urn", TENANT_A, f"urn:uuid:{REPORT_ID}"),
            ):
                with self.subTest(case=label):
                    with self.assertRaises(ValueError):
                        api._seal_deflection(t_val, r_val)

    def test_resolve_operator_rejects_subclass_and_urn_before_db_and_canonicalizes(self):
        # 1. CrossTenantStr token_tenant lies about `== TENANT_A` — MUST return None before DB!
        with mock.patch.object(session, "_conn", side_effect=_forbid_db):
            for label, op_val, tid_val in (
                ("cross_tenant_tid", OPERATOR_ID, _CrossTenantStr(TENANT_B, claimed=TENANT_A)),
                ("split_tid", OPERATOR_ID, _SplitStr(TENANT_A, TENANT_B)),
                ("urn_tid", OPERATOR_ID, f"urn:uuid:{TENANT_A}"),
                ("cross_str_op", _CrossTenantStr(OPERATOR_ID, claimed=OPERATOR_ID), TENANT_A),
                ("tricky_uuid_op", _TrickyUUID(OPERATOR_ID), TENANT_A),
                ("urn_op", f"urn:uuid:{OPERATOR_ID}", TENANT_A),
                ("non_uuid_op", "not-a-uuid", TENANT_A),
            ):
                with self.subTest(case=label):
                    self.assertIsNone(session._resolve_operator(op_val, tid_val))

        # 2. Uppercase / braced plain str UUIDs canonicalize to lowercase primitive `str` for SQL.
        conn = _TxStateConn(
            session_tenant=TENANT_A,
            autocommit=True,
            handlers=[
                (
                    "FROM spine.operators o",
                    (OPERATOR_ID, "ops-fictional", "Fictional Ops", "Meridian Ridge"),
                )
            ],
        )

        @contextlib.contextmanager
        def _fake_conn():
            yield conn

        with mock.patch.object(session, "_conn", _fake_conn):
            op = session._resolve_operator(f"{{{OPERATOR_ID.upper()}}}", TENANT_A.upper())
        self.assertIsNotNone(op)
        self.assertEqual(op.operator_id, OPERATOR_ID)
        self.assertEqual(op.tenant_id, TENANT_A)
        seat_queries = [(sql, params) for sql, params in conn.executed if "FROM spine.operators o" in sql]
        self.assertEqual(len(seat_queries), 1)
        sql_params = seat_queries[0][1]
        self.assertEqual(sql_params, (TENANT_A, OPERATOR_ID))
        for p in sql_params:
            self.assertIs(type(p), str)

    def test_session_id_and_verify_token_reject_subclasses_and_urn_uuid(self):
        self.assertIsNone(session._session_id({"sid": f"urn:uuid:{OPERATOR_ID}"}))
        self.assertIsNone(
            session._session_id({"sid": _CrossTenantStr(OPERATOR_ID, claimed=OPERATOR_ID)})
        )
        tok = session.mint_token(OPERATOR_ID, TENANT_A)
        self.assertIsNone(session._verify_token(_CrossTenantStr(tok, claimed=tok)))
        with mock.patch.object(session, "_conn", side_effect=_forbid_db):
            with self.assertRaises(ValueError):
                session._session_is_open(f"urn:uuid:{OPERATOR_ID}")
            with self.assertRaises(ValueError):
                session._session_is_open(_CrossTenantStr(OPERATOR_ID, claimed=OPERATOR_ID))


# ── Issue #3283: _notice_words & _receive_ordinary_web_report tx hygiene ─────


class Issue3283TransactionHygieneTest(unittest.TestCase):
    """#3283 [P1]: No autocommit=False IDLE->INTRANS leak, savepointed
    `spine.tenants` fault recovery, and fail-closed RuntimeError on INERROR."""

    def test_notice_words_autocommit_false_idle_leaves_connection_idle(self):
        art, digest = _signed_artifact("Fictional storm shelter open in Hall B.")
        conn = _TxStateConn(
            session_tenant=TENANT_A,
            autocommit=False,
            tx_status=TX_IDLE,
            handlers=[
                ("FROM spine.tenants", (True,)),
                (
                    "FROM spine.delivery_projections",
                    (
                        NOTICE_ID,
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
        said = api._notice_words(conn, TENANT_A, DELIVERY_ID, "notice_active", True)
        self.assertEqual(said.words, "Fictional storm shelter open in Hall B.")
        self.assertTrue(said.fictional)
        self.assertEqual(
            conn.info.transaction_status,
            TX_IDLE,
            "_notice_words leaked an open INTRANS transaction on autocommit=False IDLE",
        )

    def test_notice_words_tenants_fault_rolls_back_savepoint_and_still_renders_signed_words(self):
        art, digest = _signed_artifact("Fictional gas shutoff in Science Wing.")
        for label, autocommit, start_status, end_status in (
            ("autocommit_false_idle", False, TX_IDLE, TX_IDLE),
            ("caller_intrans", False, TX_INTRANS, TX_INTRANS),
            ("autocommit_true_idle", True, TX_IDLE, TX_IDLE),
        ):
            with self.subTest(mode=label):
                conn = _TxStateConn(
                    session_tenant=TENANT_A,
                    autocommit=autocommit,
                    tx_status=start_status,
                    handlers=[
                        (
                            "FROM spine.tenants",
                            psycopg.errors.InsufficientPrivilege("permission denied for table tenants"),
                        ),
                        (
                            "FROM spine.delivery_projections",
                            (
                                NOTICE_ID,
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
                with self.assertLogs(APP_LOG, "ERROR") as logged:
                    said = api._notice_words(conn, TENANT_A, DELIVERY_ID, "notice_active", True)
                self.assertEqual(
                    said.words,
                    "Fictional gas shutoff in Science Wing.",
                    "savepoint rollback failed: spine.tenants error cascaded INERROR into _NOTICE_WORDS",
                )
                self.assertIsNone(said.withheld)
                self.assertFalse(said.fictional)
                self.assertEqual(conn.info.transaction_status, end_status)
                self.assertTrue(any("InsufficientPrivilege" in rec.getMessage() for rec in logged.records))

    def test_notice_words_and_receive_ordinary_web_report_fail_closed_on_inerror(self):
        for autocommit in (False, True):
            with self.subTest(fn="_notice_words", autocommit=autocommit):
                conn = _TxStateConn(
                    session_tenant=TENANT_A,
                    autocommit=autocommit,
                    tx_status=TX_INERROR,
                )
                with self.assertRaises(RuntimeError):
                    api._notice_words(conn, TENANT_A, DELIVERY_ID, "notice_active", True)
                self.assertEqual(conn.executed, [])

            with self.subTest(fn="_receive_ordinary_web_report", autocommit=autocommit):
                conn = _TxStateConn(
                    session_tenant=TENANT_A,
                    autocommit=autocommit,
                    tx_status=TX_INERROR,
                )
                with self.assertRaises(RuntimeError):
                    api._receive_ordinary_web_report(
                        conn,
                        tenant_id=TENANT_A,
                        content_text="Fictional hallway door won't latch.",
                        reporter_ref=None,
                        occurred_at=None,
                    )
                self.assertEqual(conn.executed, [])


# ── Issue #3284: console_queue & console_card_evidence operator.tenant_id ────


class Issue3284ConsoleTenantEnforcementTest(unittest.TestCase):
    """#3284 [P1]: `console_queue` and `console_card_evidence` enforce exact
    `WitnessedOperator` and canonical `operator.tenant_id == SPINE_TENANT_ID`."""

    def setUp(self):
        self._env = mock.patch.dict(
            os.environ,
            {"SPINE_TENANT_ID": TENANT_A, "SPINE_SESSION_SECRET": SESSION_SECRET},
        )
        self._env.start()
        self.addCleanup(self._env.stop)
        self.client = TestClient(api.app, raise_server_exceptions=False)

    def _override_operator(self, op):
        prev = api.app.dependency_overrides.copy()
        api.app.dependency_overrides[session.require_operator] = lambda: op
        self.addCleanup(lambda: (api.app.dependency_overrides.clear(), api.app.dependency_overrides.update(prev)))

    def test_cross_tenant_operator_refused_403_before_db_on_queue_and_evidence(self):
        foreign_op = session.WitnessedOperator(
            operator_id=OPERATOR_ID,
            handle="foreign-ops",
            display_name="Foreign Ops (fictional)",
            tenant_id=TENANT_B,
            campus="Other Campus",
        )
        self._override_operator(foreign_op)
        with (
            mock.patch.object(api, "_conn", side_effect=_forbid_db),
            mock.patch.object(api, "read_queue", side_effect=_forbid_db),
            mock.patch.object(api, "read_evidence", side_effect=_forbid_db),
            mock.patch.object(api.access, "seal", side_effect=_forbid_db),
        ):
            r_queue = self.client.get("/api/console/queue")
            r_evid = self.client.get(f"/api/console/cards/{CARD_ID}/evidence")
        self.assertEqual(r_queue.status_code, 403, r_queue.text)
        self.assertEqual(r_evid.status_code, 403, r_evid.text)

    def test_forged_operator_subclass_and_cross_tenant_str_refused_403(self):
        forged_subclass = _ForgedOperator(
            operator_id=OPERATOR_ID,
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        forged_str_field = session.WitnessedOperator.model_construct(
            operator_id=OPERATOR_ID,
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=_CrossTenantStr(TENANT_B, claimed=TENANT_A),
            campus="Meridian Ridge",
        )
        for label, bad_op in (
            ("subclass", forged_subclass),
            ("cross_tenant_str_field", forged_str_field),
        ):
            with self.subTest(case=label):
                self._override_operator(bad_op)
                with (
                    mock.patch.object(api, "_conn", side_effect=_forbid_db),
                    mock.patch.object(api.access, "seal", side_effect=_forbid_db),
                ):
                    r_q = self.client.get("/api/console/queue")
                    r_e = self.client.get(f"/api/console/cards/{CARD_ID}/evidence")
                self.assertEqual(r_q.status_code, 403, r_q.text)
                self.assertEqual(r_e.status_code, 403, r_e.text)

    def test_matching_operator_scopes_reads_and_seal_by_canonical_operator_tenant(self):
        matching_op = session.WitnessedOperator(
            operator_id=OPERATOR_ID,
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        self._override_operator(matching_op)
        conn = _TxStateConn(
            session_tenant=None,
            autocommit=True,
            handlers=[("FROM spine.operator_roles", (False,))],
        )
        shield_conn = _TxStateConn(
            session_tenant=TENANT_A,
            autocommit=True,
            handlers=[("FROM spine.operator_roles", (False,))],
        )

        @contextlib.contextmanager
        def _fake_conn():
            yield conn

        @contextlib.contextmanager
        def _fake_shield_conn():
            yield shield_conn

        captured_queue = {}
        captured_evid = {}
        captured_seals = []

        def _fake_read_queue(_conn, *, tenant_id):
            captured_queue["tenant_id"] = tenant_id
            return QueuePage(
                rows=[],
                total=0,
                backlog=Backlog(
                    waiting=0,
                    waiting_tripwire=0,
                    oldest_enqueued_at=None,
                    waiting_deferred=0,
                ),
            )

        def _fake_read_evidence(_conn, *, tenant_id, card_id):
            captured_evid["tenant_id"] = tenant_id
            captured_evid["card_id"] = card_id
            return []

        def _fake_seal(_cur, route, *, tenant_id, seat, **kwargs):
            captured_seals.append((route, tenant_id, seat))

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A.upper()}),
            mock.patch.object(api, "_conn", _fake_conn),
            mock.patch.object(api._console_api, "_shield_conn", _fake_shield_conn),
            mock.patch.object(api, "read_queue", side_effect=_fake_read_queue),
            mock.patch.object(api, "read_evidence", side_effect=_fake_read_evidence),
            mock.patch.object(api.access, "seal", side_effect=_fake_seal),
        ):
            rq = self.client.get("/api/console/queue")
            re_ = self.client.get(f"/api/console/cards/{CARD_ID}/evidence")

        self.assertEqual(rq.status_code, 200, rq.text)
        self.assertEqual(re_.status_code, 200, re_.text)
        self.assertEqual(captured_queue["tenant_id"], TENANT_A)
        self.assertIs(type(captured_queue["tenant_id"]), str)
        self.assertEqual(captured_evid, {"tenant_id": TENANT_A, "card_id": CARD_ID})
        self.assertEqual(len(captured_seals), 2)
        for _, sealed_tid, sealed_seat in captured_seals:
            self.assertEqual(sealed_tid, TENANT_A)
            self.assertIs(type(sealed_seat), session.WitnessedOperator)


# ── Issue #3285: validation_refused bounded error serialization ──────────────


class Issue3285ValidationErrorCapTest(unittest.TestCase):
    """#3285 [P1]: Cap serialized validation errors in `validation_refused`."""

    def setUp(self):
        self._env = mock.patch.dict(
            os.environ,
            {"SPINE_TENANT_ID": TENANT_A, "SPINE_SESSION_SECRET": SESSION_SECRET},
        )
        self._env.start()
        self.addCleanup(self._env.stop)
        self.client = TestClient(api.app, raise_server_exceptions=False)

    def test_large_extra_field_payload_is_capped_and_reports_truncation(self):
        # 250 extra keys on LoginIn (`extra="forbid"`) produces 250+ errors.
        payload = {"handle": "ops", "password": "pw"}
        for i in range(250):
            payload[f"k{i}"] = 1
        raw_req = json.dumps(payload).encode("utf-8")
        resp = self.client.post(
            "/api/console/session/login",
            content=raw_req,
            headers={"content-type": "application/json"},
        )
        self.assertEqual(resp.status_code, 422, resp.text)
        body = resp.json()
        self.assertEqual(len(body["detail"]), 20)
        self.assertTrue(body.get("truncated"))
        self.assertGreaterEqual(body.get("total_errors", 0), 250)
        self.assertLess(
            len(resp.content),
            len(raw_req),
            "422 validation refusal amplified the request payload size",
        )
        # No caller key or value is echoed.
        self.assertNotIn("k249", resp.text)

    def test_small_validation_error_preserves_exact_shape_without_truncation_keys(self):
        resp = self.client.post(
            "/api/console/session/login",
            json={"handle": "ops", "password": "pw", "extra_one": 1},
        )
        self.assertEqual(resp.status_code, 422, resp.text)
        body = resp.json()
        self.assertEqual(set(body.keys()), {"detail"})
        self.assertEqual(len(body["detail"]), 1)
        self.assertEqual(body["detail"][0]["msg"], "Invalid input.")


# ── Issue #3287: _safety_line_elevated single DB connection ──────────────────


class Issue3287SafetyLineSingleConnectionTest(unittest.TestCase):
    """#3287 [P1]: `_safety_line_elevated` opens ONE connection total and zero
    nested `psycopg.connect` calls."""

    def test_safety_line_elevated_uses_single_connection_and_no_nested_connect(self):
        for opened_row, expected in (
            ((False,), False),
            ((True,), True),
            (None, False),
        ):
            with self.subTest(opened_row=opened_row, expected=expected):
                conn_opens = 0
                active_conns = 0
                max_simultaneous = 0
                stub = _TxStateConn(
                    session_tenant=TENANT_A,
                    autocommit=True,
                    handlers=[("FROM spine.provider_health", opened_row)],
                )

                @contextlib.contextmanager
                def _counting_conn():
                    nonlocal conn_opens, active_conns, max_simultaneous
                    conn_opens += 1
                    active_conns += 1
                    max_simultaneous = max(max_simultaneous, active_conns)
                    try:
                        yield stub
                    finally:
                        active_conns -= 1

                with (
                    mock.patch.object(api, "_conn", _counting_conn),
                    mock.patch.object(api.psycopg, "connect", side_effect=_forbid_db),
                    mock.patch.object(api, "health_provider", return_value="anthropic"),
                ):
                    got = api._safety_line_elevated()
                self.assertEqual(got, expected)
                self.assertEqual(conn_opens, 1, "expected exactly 1 DB connection")
                self.assertEqual(max_simultaneous, 1, "simultaneous DB connections exceeded 1")

    def test_safety_line_elevated_fails_toward_open_on_error_and_boom_patch(self):
        with mock.patch.object(api, "_conn", side_effect=psycopg.OperationalError("down")):
            self.assertTrue(api._safety_line_elevated())

        class _Boom:
            def __init__(self, *a, **k):
                pass

            @property
            def is_open(self):
                raise RuntimeError("breaker unreadable")

        stub = _TxStateConn(session_tenant=TENANT_A, autocommit=True)

        @contextlib.contextmanager
        def _fake_conn():
            yield stub

        with (
            mock.patch.object(api, "_conn", _fake_conn),
            mock.patch.object(api, "health_provider", return_value="anthropic"),
            mock.patch.object(api, "DbProviderHealth", _Boom),
        ):
            self.assertTrue(api._safety_line_elevated())


# ── Issue #3288: single-conn require_operator + prior sid revocation ─────────


class Issue3288SessionSingleQueryAndPriorRevocationTest(unittest.TestCase):
    """#3288 [P1]: Single-connection single-query `require_operator` and
    prior-`sid` revocation on `login()` and `oidc_callback()`."""

    def setUp(self):
        self._env = mock.patch.dict(
            os.environ,
            {"SPINE_TENANT_ID": TENANT_A, "SPINE_SESSION_SECRET": SESSION_SECRET},
        )
        self._env.start()
        self.addCleanup(self._env.stop)
        self.client = TestClient(api.app, raise_server_exceptions=False)

    def test_require_operator_uses_single_conn_and_single_query_with_not_exists(self):
        live_tok = session.mint_token(OPERATOR_ID, TENANT_A)
        revoked_tok = session.mint_token(OPERATOR_ID, TENANT_A)
        revoked_sid = session._session_id(session._verify_token(revoked_tok))

        def _drive(tok: str, *, active_row: bool):
            conn_opens = 0
            domain_queries: list[tuple[str, object]] = []

            def _seat_handler(sql: str, params):
                domain_queries.append((sql, params))
                if not active_row:
                    return None
                # Enforce the SQL `NOT EXISTS (... operator_session_ends ...)` check!
                if "operator_session_ends" in sql and params and revoked_sid in params:
                    return None
                return (OPERATOR_ID, "ops-fictional", "Fictional Ops", "Meridian Ridge")

            stub = _TxStateConn(
                session_tenant=TENANT_A,
                autocommit=True,
                handlers=[("FROM spine.operators o", _seat_handler)],
            )

            @contextlib.contextmanager
            def _counting_conn():
                nonlocal conn_opens
                conn_opens += 1
                yield stub

            with mock.patch.object(session, "_conn", _counting_conn):
                try:
                    op = session.require_operator(session=tok)
                    return op, conn_opens, domain_queries
                except HTTPException as exc:
                    return exc, conn_opens, domain_queries

        # 1. Active operator + open session -> 1 conn, 1 combined SQL query.
        op_ok, opens_ok, qs_ok = _drive(live_tok, active_row=True)
        self.assertIsInstance(op_ok, session.WitnessedOperator)
        self.assertEqual(opens_ok, 1)
        self.assertEqual(len(qs_ok), 1)
        self.assertIn("NOT EXISTS", qs_ok[0][0].upper())
        self.assertIn("spine.operator_session_ends", qs_ok[0][0])

        # 2. Active operator + revoked session -> ALSO 1 conn, 1 query, 401!
        exc_rev, opens_rev, qs_rev = _drive(revoked_tok, active_row=True)
        self.assertIsInstance(exc_rev, HTTPException)
        self.assertEqual(exc_rev.status_code, 401)
        self.assertEqual(opens_rev, 1)
        self.assertEqual(len(qs_rev), 1)

        # 3. Unknown/disabled operator -> ALSO 1 conn, 1 query, 401 (no oracle!).
        exc_unk, opens_unk, qs_unk = _drive(live_tok, active_row=False)
        self.assertIsInstance(exc_unk, HTTPException)
        self.assertEqual(exc_unk.status_code, 401)
        self.assertEqual(opens_unk, 1)
        self.assertEqual(len(qs_unk), 1)

    def test_login_revokes_valid_prior_session_and_ignores_invalid_or_foreign(self):
        prior_tok = session.mint_token(OPERATOR_ID, TENANT_A)
        prior_payload = session._verify_token(prior_tok)
        prior_sid = session._session_id(prior_payload)
        foreign_tok = session.mint_token(OPERATOR_ID, TENANT_B)
        expired_tok = session.mint_token(OPERATOR_ID, TENANT_A, now=0)

        def _post_login(*, cookie: str | None, match_row: bool = True, fail_revoke: bool = False):
            revoked_rows: list[tuple] = []
            conn_opens = 0

            def _insert_end(_sql, params):
                if fail_revoke:
                    raise psycopg.OperationalError("simulated revoke write error")
                revoked_rows.append(params)
                return None

            handlers = [
                (
                    "FROM spine.operators o",
                    (OPERATOR_ID, "ops-fictional", "Fictional Ops", "Meridian Ridge")
                    if match_row
                    else None,
                ),
                ("INSERT INTO spine.operator_session_ends", _insert_end),
            ]
            stub = _TxStateConn(session_tenant=TENANT_A, autocommit=True, handlers=handlers)

            @contextlib.contextmanager
            def _counting_conn():
                nonlocal conn_opens
                conn_opens += 1
                yield stub

            self.client.cookies.clear()
            headers = {} if cookie is None else {"cookie": f"{session.SESSION_COOKIE}={cookie}"}
            with mock.patch.object(session, "_conn", _counting_conn):
                resp = self.client.post(
                    "/api/console/session/login",
                    json={"handle": "ops-fictional", "password": "fictional-password"},
                    headers=headers,
                )
            self.client.cookies.clear()
            return resp, revoked_rows, conn_opens

        # 1. Valid unexpired prior cookie for this tenant -> revoked in operator_session_ends on same conn!
        resp, revoked, opens = _post_login(cookie=prior_tok)
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertEqual(opens, 1, "prior-sid revocation should reuse the login DB connection")
        self.assertEqual(len(revoked), 1)
        self.assertEqual(revoked[0][0], prior_sid)
        self.assertEqual(revoked[0][1], TENANT_A)
        self.assertEqual(revoked[0][2], prior_payload["exp"])
        new_tok = resp.cookies.get(session.SESSION_COOKIE)
        self.assertIsNotNone(new_tok)
        self.assertNotEqual(session._session_id(session._verify_token(new_tok)), prior_sid)

        # 2. First-time login / foreign / expired / tampered cookie -> zero revocation writes.
        for label, bad_cookie in (
            ("no_cookie", None),
            ("foreign_tenant", foreign_tok),
            ("expired", expired_tok),
            ("tampered", prior_tok[:-1] + ("A" if prior_tok[-1] != "A" else "B")),
        ):
            with self.subTest(case=label):
                r, rev, _ = _post_login(cookie=bad_cookie)
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(rev, [])

        # 3. Failed login with valid prior cookie -> 401 and zero revocation writes.
        r_fail, rev_fail, _ = _post_login(cookie=prior_tok, match_row=False)
        self.assertEqual(r_fail.status_code, 401)
        self.assertEqual(rev_fail, [])

        # 4. Operational failure during prior-sid revocation -> still 200, logs class only, zero secret leak.
        with self.assertLogs(SESSION_LOG, "WARNING") as logged:
            r_err, _, _ = _post_login(cookie=prior_tok, fail_revoke=True)
        self.assertEqual(r_err.status_code, 200, r_err.text)
        joined = "\n".join(rec.getMessage() for rec in logged.records)
        self.assertIn("OperationalError", joined)
        self.assertNotIn(prior_tok, joined)
        self.assertNotIn(prior_sid, joined)
        self.assertNotIn(SESSION_SECRET, joined)

    def test_oidc_callback_revokes_valid_prior_session(self):
        prior_tok = session.mint_token(OPERATOR_ID, TENANT_A)
        prior_payload = session._verify_token(prior_tok)
        prior_sid = session._session_id(prior_payload)
        state = "fictional-state-54d1"
        nonce = "fictional-nonce-54d1"
        flow_cookie = session._mint_flow(state, nonce)
        revoked_rows: list[tuple] = []

        def _insert_end(_sql, params):
            revoked_rows.append(params)
            return None

        stub = _TxStateConn(
            session_tenant=TENANT_A,
            autocommit=True,
            handlers=[("INSERT INTO spine.operator_session_ends", _insert_end)],
        )

        @contextlib.contextmanager
        def _fake_conn():
            yield stub

        seated_op = session.WitnessedOperator(
            operator_id=OPERATOR_ID,
            handle="ops-fictional",
            display_name="Fictional Ops",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )
        fake_prov = SimpleNamespace(
            issuer="https://idp.example.edu",
            client_id="fictional-client",
            client_secret="fictional-secret",
        )
        self.client.cookies.clear()
        with (
            mock.patch.object(oidc, "provider", return_value=fake_prov),
            mock.patch.object(oidc, "discover", return_value={"issuer": "https://idp.example.edu"}),
            mock.patch.object(oidc, "exchange_code", return_value="fake-id-token"),
            mock.patch.object(oidc, "fetch_jwks", return_value=[]),
            mock.patch.object(oidc, "validate_id_token", return_value="meridian|fictional-sub"),
            mock.patch.object(session, "_resolve_by_subject", return_value=seated_op),
            mock.patch.object(session, "_conn", _fake_conn),
        ):
            resp = self.client.get(
                f"/api/console/session/oidc/callback?code=fictional-code&state={state}",
                headers={
                    "cookie": (
                        f"{session.OIDC_FLOW_COOKIE}={flow_cookie}; "
                        f"{session.SESSION_COOKIE}={prior_tok}"
                    )
                },
                follow_redirects=False,
            )
        self.client.cookies.clear()
        self.assertEqual(resp.status_code, 303, resp.text)
        self.assertEqual(len(revoked_rows), 1)
        self.assertEqual(revoked_rows[0][0], prior_sid)
        self.assertEqual(revoked_rows[0][1], TENANT_A)
        self.assertEqual(revoked_rows[0][2], prior_payload["exp"])
        new_tok = resp.cookies.get(session.SESSION_COOKIE)
        self.assertIsNotNone(new_tok)
        self.assertNotEqual(session._session_id(session._verify_token(new_tok)), prior_sid)


if __name__ == "__main__":
    unittest.main()
