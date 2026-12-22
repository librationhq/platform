"""Red-first witness for [P0] #2597: Ruling-140 shield-seat separation,
active-operator enforcement, and 0107/0109 single-line plain-text validation
on ``escalation.resolve_stale_task`` and ``POST /api/console/stale/{task_id}/resolve``.

Contains two test classes:
1. ``EscalationShieldSeparationOfflineTest`` — zero-DB contract & FastAPI
   ``TestClient`` suite proving every refusal and positive control without
   needing PostgreSQL.
2. ``EscalationShieldSeparationPgTest`` — live PG18 ``spine_app`` +
   ``FORCE ROW LEVEL SECURITY`` + real ``TestClient(app)`` operator sessions
   proving end-to-end refusal with zero mutation to ``spine.escalation_tasks``
   or ``spine.cards.stale_pending`` and clean resolution by an active
   non-shield operator.

All fixtures use fictional data only (``@example.edu``, ``555-01xx``).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
from contextlib import contextmanager
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402
from pydantic import ValidationError  # noqa: E402

from packages.spine import roles  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import console_api  # noqa: E402
from packages.spine.api.session import WitnessedOperator, require_operator  # noqa: E402
from packages.spine.escalation import resolve_stale_task  # noqa: E402
from packages.spine.reasons import require_visible_single_line  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402


TENANT_ID = db_util.TENANT
CARD_ID = "11111111-1111-4111-8111-111111112597"
TASK_ID = "22222222-2222-4222-8222-222222222597"
PW = "meridian-sandbox"

OP_DEAN_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa2591"
OP_SHIELD_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa2592"
OP_BACKUP_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa2593"
OP_INACTIVE_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa2594"

VALID_REASON = "Fictional: reviewed the stalled card at the operations desk."

BIDI_CONTROLS = {
    "LRE": "\u202a",
    "RLE": "\u202b",
    "PDF": "\u202c",
    "LRO": "\u202d",
    "RLO": "\u202e",
    "LRI": "\u2066",
    "RLI": "\u2067",
    "FSI": "\u2068",
    "PDI": "\u2069",
}

BAD_REASONS_SINGLE_LINE = {
    "newline": "handled\nsecond line",
    "carriage_return": "handled\rsecond line",
    "tab": "handled\tat desk",
    "ansi_esc": "handled\x1b[31mred",
    "nul": "handled\x00tail",
    "del": "handled\x7ftail",
    "c1_nel": "handled\x85tail",
    "line_sep": "handled\u2028tail",
    "para_sep": "handled\u2029tail",
    "lone_surrogate_hi": "handled\ud800tail",
    "lone_surrogate_lo": "handled\udffftail",
    **{f"bidi_{k}": f"handled{v}reversed" for k, v in BIDI_CONTROLS.items()},
}

BAD_REASONS_INVISIBLE = {
    "empty": "",
    "spaces": "   ",
    "zwsp": "\u200b",
    "zwj": "\u200d",
    "bom": "\ufeff",
    "ideographic_space": "\u3000",
}

BAD_ACTORS = {
    "none": None,
    "int": 42,
    "list": ["dean-rivera"],
    "bytes": b"dean-rivera",
    "empty": "",
    "spaces": "   ",
    "zwsp": "\u200b",
    "leading_space": " dean-rivera",
    "trailing_space": "dean-rivera ",
    "embedded_space": "dean rivera",
    "newline": "dean-rivera\n",
    "carriage_return": "dean-rivera\r",
    "tab": "dean\trivera",
    "ansi_esc": "dean\x1b[31m",
    "nul": "dean\x00rivera",
    "bidi_rlo": "dean\u202erivera",
    "lone_surrogate": "dean\ud800rivera",
    "invisible_suffix": "dean-rivera\u200b",
    "combining_grapheme_joiner": "dean-rivera\u034f",
    "overlong_65": "a" * 65,
}


def _witnessed(handle: str, operator_id: str) -> WitnessedOperator:
    return WitnessedOperator(
        operator_id=operator_id,
        handle=handle,
        display_name=f"Fictional {handle}",
        tenant_id=TENANT_ID,
        campus="meridian-ridge",
    )


def _default_directory() -> dict[str, dict]:
    return {
        "dean-rivera": {"operator_id": OP_DEAN_ID, "active": True, "shield": False},
        "shield-officer": {"operator_id": OP_SHIELD_ID, "active": True, "shield": True},
        "shield-backup": {"operator_id": OP_BACKUP_ID, "active": True, "shield": True},
        "fictional-retired": {"operator_id": OP_INACTIVE_ID, "active": False, "shield": False},
    }


class _FakeCursor:
    def __init__(self, state):
        self._state = state
        self.rowcount = 0
        self._next_row = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self._state["queries"].append((sql, params, self._state["tx_depth"]))
        upper = " ".join(sql.split()).upper()
        if (
            upper.startswith("INSERT INTO ")
            or upper.startswith("UPDATE ")
            or upper.startswith("DELETE ")
        ):
            self._state["writes"].append((sql, params))
        self._next_row = self._state["handler"](sql, params, self._state)
        self.rowcount = 1 if self._next_row is not None else 0
        return self

    def fetchone(self):
        return self._next_row


class _FakeTx:
    def __init__(self, state, conn):
        self._state = state
        self._conn = conn

    def __enter__(self):
        self._state["tx_depth"] += 1
        self._conn.info.transaction_status = TransactionStatus.INTRANS
        return self

    def __exit__(self, exc_type, exc, tb):
        self._state["tx_depth"] -= 1
        if self._state["tx_depth"] == 0:
            self._conn.info.transaction_status = TransactionStatus.IDLE
        return False


class _FakeConn:
    def __init__(self, handler):
        self.closed = False
        self.autocommit = True
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self.state = {
            "queries": [],
            "writes": [],
            "tx_depth": 0,
            "handler": handler,
        }

    def cursor(self):
        return _FakeCursor(self.state)

    def transaction(self):
        return _FakeTx(self.state, self)


def _make_fake_conn(
    directory: dict | None = None,
    *,
    session_tenant: str | None = TENANT_ID,
    isolation: str = "read committed",
    task_open: bool = True,
) -> _FakeConn:
    dir_map = _default_directory() if directory is None else directory
    task_state = {"open": task_open, "resolved_by": None, "resolution_note": None, "stale_pending": True}

    def handler(sql, params, state):
        compact = " ".join(sql.split())
        if compact == "SELECT spine.current_tenant()":
            return (session_tenant,)
        if compact == "SHOW transaction_isolation":
            return (isolation,)
        if compact.startswith("LOCK TABLE "):
            return None
        if "FROM spine.operator_roles" in compact and "FROM spine.operators" not in compact:
            handle = params.get("h") if isinstance(params, dict) else params[-1]
            entry = dir_map.get(handle)
            return (bool(entry and entry["shield"]),)
        if "FROM spine.operators" in compact:
            handle = params.get("h") if isinstance(params, dict) else params[-1]
            entry = dir_map.get(handle)
            if entry is None:
                return None
            return (entry["active"],)
        if compact.startswith("SELECT card_id FROM spine.escalation_tasks"):
            return (CARD_ID,) if task_state["open"] else None
        if compact.startswith("UPDATE spine.escalation_tasks"):
            if not task_state["open"]:
                return None
            actor_ref, reason, _tid, _task_id = params
            task_state["open"] = False
            task_state["resolved_by"] = actor_ref
            task_state["resolution_note"] = reason
            return (CARD_ID,)
        if compact.startswith("SELECT pg_advisory_xact_lock"):
            return (None,)
        if compact.startswith("SELECT 1 FROM spine.cards"):
            return (1,)
        if compact.startswith("UPDATE spine.cards c SET stale_pending = false"):
            task_state["stale_pending"] = False
            return None
        raise AssertionError(f"Unexpected SQL in fake conn: {compact!r}")

    conn = _FakeConn(handler)
    conn.state["task_state"] = task_state
    return conn


class EscalationShieldSeparationOfflineTest(unittest.TestCase):
    """Zero-DB contract + FastAPI TestClient proofs for [P0] #2597."""

    def test_store_refuses_shield_seats_with_permission_error_and_zero_writes(self):
        for seat in ("shield-officer", "shield-backup"):
            with self.subTest(seat=seat):
                conn = _make_fake_conn()
                with self.assertRaises(PermissionError) as ctx:
                    resolve_stale_task(
                        conn,
                        tenant_id=TENANT_ID,
                        task_id=TASK_ID,
                        actor_ref=seat,
                        reason=VALID_REASON,
                    )
                self.assertIsInstance(ctx.exception, roles.ShieldSeatRefused)
                self.assertEqual(conn.state["writes"], [])
                self.assertTrue(conn.state["task_state"]["open"])
                self.assertTrue(conn.state["task_state"]["stale_pending"])
                sqls = [" ".join(q[0].split()) for q in conn.state["queries"]]
                self.assertTrue(
                    any("FROM spine.operators" in s and "FOR SHARE" in s for s in sqls),
                    f"expected locked spine.operators read, got {sqls}",
                )
                self.assertIn(
                    "LOCK TABLE spine.operator_roles IN SHARE MODE",
                    sqls,
                    f"expected operator_roles SHARE lock, got {sqls}",
                )

    def test_store_refuses_inactive_and_unknown_operators_with_zero_writes(self):
        for handle in ("fictional-retired", "fictional-ghost"):
            with self.subTest(handle=handle):
                conn = _make_fake_conn()
                with self.assertRaises(ValueError):
                    resolve_stale_task(
                        conn,
                        tenant_id=TENANT_ID,
                        task_id=TASK_ID,
                        actor_ref=handle,
                        reason=VALID_REASON,
                    )
                self.assertEqual(conn.state["writes"], [])
                self.assertTrue(conn.state["task_state"]["open"])
                self.assertTrue(conn.state["task_state"]["stale_pending"])
                if handle == "fictional-ghost":
                    sqls = [" ".join(q[0].split()) for q in conn.state["queries"]]
                    self.assertNotIn(
                        "LOCK TABLE spine.operator_roles IN SHARE MODE",
                        sqls,
                        "unknown handle must fail before locking spine.operator_roles",
                    )

    def test_store_refuses_non_read_committed_isolation_and_bad_tenant(self):
        for iso in ("repeatable read", "serializable"):
            with self.subTest(isolation=iso):
                conn = _make_fake_conn(isolation=iso)
                with self.assertRaises(ValueError):
                    resolve_stale_task(
                        conn,
                        tenant_id=TENANT_ID,
                        task_id=TASK_ID,
                        actor_ref="dean-rivera",
                        reason=VALID_REASON,
                    )
                self.assertEqual(conn.state["writes"], [])
        for bad_tenant in (None, "00000000-0000-4000-8000-000000009999"):
            with self.subTest(session_tenant=bad_tenant):
                conn = _make_fake_conn(session_tenant=bad_tenant)
                with self.assertRaises(ValueError):
                    resolve_stale_task(
                        conn,
                        tenant_id=TENANT_ID,
                        task_id=TASK_ID,
                        actor_ref="dean-rivera",
                        reason=VALID_REASON,
                    )
                self.assertEqual(conn.state["writes"], [])

    def test_store_refuses_invalid_actor_ref_before_touching_db(self):
        for label, bad_actor in BAD_ACTORS.items():
            with self.subTest(actor=label):
                conn = _make_fake_conn()
                with self.assertRaises(ValueError):
                    resolve_stale_task(
                        conn,
                        tenant_id=TENANT_ID,
                        task_id=TASK_ID,
                        actor_ref=bad_actor,
                        reason=VALID_REASON,
                    )
                # Issue #3293: tenancy runs first; invalid actor_ref fails before
                # any operator/role lookup or write.
                self.assertEqual(
                    [q[0] for q in conn.state["queries"]],
                    ["SELECT spine.current_tenant()"],
                )
                self.assertEqual(conn.state["writes"], [])

    def test_store_refuses_invalid_reason_before_touching_db(self):
        bad_reasons = {
            "none": None,
            "int": 123,
            "list": ["handled"],
            "bytes": b"handled",
            **BAD_REASONS_INVISIBLE,
            **BAD_REASONS_SINGLE_LINE,
        }
        for label, bad_reason in bad_reasons.items():
            with self.subTest(reason=label):
                conn = _make_fake_conn()
                with self.assertRaises(ValueError):
                    resolve_stale_task(
                        conn,
                        tenant_id=TENANT_ID,
                        task_id=TASK_ID,
                        actor_ref="dean-rivera",
                        reason=bad_reason,
                    )
                self.assertEqual(conn.state["writes"], [])
                sqls = [" ".join(q[0].split()) for q in conn.state["queries"]]
                self.assertFalse(
                    any(s.startswith("UPDATE spine.escalation_tasks") for s in sqls),
                    f"invalid reason must fail before UPDATE, got {sqls}",
                )

    def test_store_refuses_str_subclasses_for_reason_and_actor(self):
        class MyStr(str):
            pass

        class EvilIterStr(str):
            def __iter__(self):
                return iter("visible")

        class EvilEncodeStr(str):
            def encode(self, encoding="utf-8", errors="strict"):
                return b"clean"

        for label, bad_reason in (
            ("MyStr", MyStr("ok")),
            ("EvilIterStr", EvilIterStr("   ")),
            ("EvilEncodeStr", EvilEncodeStr("ok\ud800bad")),
        ):
            with self.subTest(reason_subclass=label):
                with self.assertRaises(ValueError):
                    require_visible_single_line(bad_reason)
                conn = _make_fake_conn()
                with self.assertRaises(ValueError):
                    resolve_stale_task(
                        conn,
                        tenant_id=TENANT_ID,
                        task_id=TASK_ID,
                        actor_ref="dean-rivera",
                        reason=bad_reason,
                    )
                self.assertEqual(conn.state["writes"], [])
                sqls = [" ".join(q[0].split()) for q in conn.state["queries"]]
                self.assertFalse(
                    any(s.startswith("UPDATE spine.escalation_tasks") for s in sqls),
                    f"invalid reason must fail before UPDATE, got {sqls}",
                )

        with self.subTest(actor_subclass="MyStr"):
            conn = _make_fake_conn()
            with self.assertRaises(ValueError):
                resolve_stale_task(
                    conn,
                    tenant_id=TENANT_ID,
                    task_id=TASK_ID,
                    actor_ref=MyStr("dean-rivera"),
                    reason=VALID_REASON,
                )
            # Issue #3293: tenancy runs first; invalid actor_ref fails before
            # any operator/role lookup or write.
            self.assertEqual(
                [q[0] for q in conn.state["queries"]],
                ["SELECT spine.current_tenant()"],
            )
            self.assertEqual(conn.state["writes"], [])

    def test_store_admits_active_non_shield_operator_and_preserves_zwsp_in_visible_line(self):
        for label, reason in (
            ("plain", VALID_REASON),
            ("visible_plus_zwsp", "Fictional: handled at desk\u200b"),
        ):
            with self.subTest(case=label):
                conn = _make_fake_conn()
                resolve_stale_task(
                    conn,
                    tenant_id=TENANT_ID,
                    task_id=TASK_ID,
                    actor_ref="dean-rivera",
                    reason=reason,
                )
                self.assertFalse(conn.state["task_state"]["open"])
                self.assertEqual(conn.state["task_state"]["resolved_by"], "dean-rivera")
                self.assertEqual(conn.state["task_state"]["resolution_note"], reason)
                self.assertFalse(conn.state["task_state"]["stale_pending"])

    def test_stale_resolve_model_enforces_0107_0109_single_line(self):
        for label, bad_reason in BAD_REASONS_SINGLE_LINE.items():
            with self.subTest(reason=label):
                with self.assertRaises(ValidationError):
                    console_api.StaleResolveIn.model_validate({"reason": bad_reason})
        ok = console_api.StaleResolveIn.model_validate({"reason": VALID_REASON})
        self.assertEqual(ok.reason, VALID_REASON)

    def test_http_route_refuses_shield_seats_with_403_and_zero_writes(self):
        for seat, op_id in (
            ("shield-officer", OP_SHIELD_ID),
            ("shield-backup", OP_BACKUP_ID),
        ):
            with self.subTest(seat=seat, boundary="route_gate"):
                conn = _make_fake_conn()

                @contextmanager
                def fake_conn():
                    yield conn

                op = _witnessed(seat, op_id)
                app_mod.app.dependency_overrides[require_operator] = lambda _op=op: _op
                try:
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                            mock.patch.object(console_api, "_conn", fake_conn), \
                            mock.patch.object(console_api, "_shield_conn", fake_conn):
                        client = TestClient(app_mod.app)
                        resp = client.post(
                            f"/api/console/stale/{TASK_ID}/resolve",
                            json={"reason": VALID_REASON},
                        )
                finally:
                    app_mod.app.dependency_overrides.pop(require_operator, None)
                self.assertEqual(resp.status_code, 403, resp.text)
                self.assertEqual(resp.json()["detail"]["code"], "shield_seat")
                self.assertEqual(conn.state["writes"], [])
                self.assertTrue(conn.state["task_state"]["open"])

            with self.subTest(seat=seat, boundary="store_race_fallback"):
                conn = _make_fake_conn()

                @contextmanager
                def fake_conn():
                    yield conn

                op = _witnessed(seat, op_id)
                app_mod.app.dependency_overrides[require_operator] = lambda _op=op: _op
                try:
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                            mock.patch.object(console_api, "_conn", fake_conn), \
                            mock.patch.object(console_api, "_shield_conn", fake_conn), \
                            mock.patch.object(console_api, "_forbid_shield_seat", lambda *a, **kw: None):
                        client = TestClient(app_mod.app)
                        resp = client.post(
                            f"/api/console/stale/{TASK_ID}/resolve",
                            json={"reason": VALID_REASON},
                        )
                finally:
                    app_mod.app.dependency_overrides.pop(require_operator, None)
                self.assertEqual(resp.status_code, 403, resp.text)
                self.assertEqual(resp.json()["detail"]["code"], "shield_seat")
                self.assertEqual(conn.state["writes"], [])
                self.assertTrue(conn.state["task_state"]["open"])

    def test_http_route_refuses_controls_bidi_surrogates_and_invisible_reasons_with_422(self):
        op = _witnessed("dean-rivera", OP_DEAN_ID)
        all_bad = {**BAD_REASONS_SINGLE_LINE, **BAD_REASONS_INVISIBLE}
        for label, bad_reason in all_bad.items():
            with self.subTest(reason=label):
                opened = []

                @contextmanager
                def fail_if_opened():
                    opened.append(True)
                    yield _make_fake_conn()

                @contextmanager
                def fake_shield_conn():
                    yield _make_fake_conn()

                app_mod.app.dependency_overrides[require_operator] = lambda _op=op: _op
                try:
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                            mock.patch.object(console_api, "_conn", fail_if_opened), \
                            mock.patch.object(console_api, "_shield_conn", fake_shield_conn):
                        client = TestClient(app_mod.app)
                        resp = client.post(
                            f"/api/console/stale/{TASK_ID}/resolve",
                            content=json.dumps({"reason": bad_reason}).encode(),
                            headers={"content-type": "application/json"},
                        )
                finally:
                    app_mod.app.dependency_overrides.pop(require_operator, None)
                self.assertEqual(resp.status_code, 422, f"{label}: {resp.text}")
                self.assertEqual(opened, [], f"DB connection opened on refused {label}")

    def test_http_route_admits_active_non_shield_operator_with_200(self):
        conn = _make_fake_conn()

        @contextmanager
        def fake_conn():
            yield conn

        op = _witnessed("dean-rivera", OP_DEAN_ID)
        app_mod.app.dependency_overrides[require_operator] = lambda _op=op: _op
        try:
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                    mock.patch.object(console_api, "_conn", fake_conn), \
                    mock.patch.object(console_api, "_shield_conn", fake_conn):
                client = TestClient(app_mod.app)
                resp = client.post(
                    f"/api/console/stale/{TASK_ID}/resolve",
                    json={"reason": VALID_REASON},
                )
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertEqual(resp.json(), {"resolved": True, "task_id": TASK_ID})
        self.assertFalse(conn.state["task_state"]["open"])
        self.assertEqual(conn.state["task_state"]["resolved_by"], "dean-rivera")
        self.assertEqual(conn.state["task_state"]["resolution_note"], VALID_REASON)
        self.assertFalse(conn.state["task_state"]["stale_pending"])


def _app_conn(tenant_id: str | None = TENANT_ID):
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=True)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


class EscalationShieldSeparationPgTest(unittest.TestCase):
    """Live PG18 ``spine_app`` + ``FORCE RLS`` + FastAPI ``TestClient`` witness."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.env_patch = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": db_util.DSN,
                "SPINE_TENANT_ID": TENANT_ID,
                "SPINE_SESSION_SECRET": "fictional-p0-2597-session-secret",
            },
        )
        cls.env_patch.start()
        cls.client = TestClient(app_mod.app)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_ID,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES (%s, 'fictional-retired-2597', "
                "'Fictional Retired Seat', crypt(%s, gen_salt('bf')), false) "
                "ON CONFLICT (tenant_id, handle) DO UPDATE SET active = false",
                (TENANT_ID, PW),
            )

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        cls.su_conn.close()
        cls.env_patch.stop()
        db_util.stop_db()

    def _login(self, handle: str) -> None:
        self.client.cookies.clear()
        resp = self.client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW},
        )
        self.assertEqual(resp.status_code, 200, resp.text)

    def _seed_open_task(self, conn) -> tuple[str, str]:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, stale_pending) "
                "VALUES (%s, 'triage_review', true) RETURNING card_id::text",
                (TENANT_ID,),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
                "VALUES (%s, %s, 'card_waiting_triage_review') "
                "RETURNING task_id::text",
                (TENANT_ID, card_id),
            )
            task_id = cur.fetchone()[0]
        return card_id, task_id

    def _snapshot(self, conn, card_id: str, task_id: str):
        with conn.cursor() as cur:
            cur.execute(
                "SELECT resolved_at, resolved_by, resolution_note "
                "FROM spine.escalation_tasks WHERE tenant_id = %s AND task_id = %s",
                (TENANT_ID, task_id),
            )
            task_row = cur.fetchone()
            cur.execute(
                "SELECT stale_pending FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT_ID, card_id),
            )
            stale_pending = cur.fetchone()[0]
        return task_row, stale_pending

    def test_pg_shield_inactive_invalid_text_refused_and_active_operator_succeeds(self):
        conn = _app_conn(TENANT_ID)
        try:
            self.assertEqual(conn.execute("SELECT current_user").fetchone(), ("spine_app",))
            card_id, task_id = self._seed_open_task(conn)

            # 1. Shield seats refused at direct store (PermissionError) and HTTP (403)
            for seat in ("shield-officer", "shield-backup"):
                with self.subTest(shield_store=seat):
                    with self.assertRaises(PermissionError) as ctx:
                        resolve_stale_task(
                            conn,
                            tenant_id=TENANT_ID,
                            task_id=task_id,
                            actor_ref=seat,
                            reason=VALID_REASON,
                        )
                    self.assertIsInstance(ctx.exception, roles.ShieldSeatRefused)
                    self.assertEqual(
                        self._snapshot(conn, card_id, task_id),
                        ((None, None, None), True),
                    )
                with self.subTest(shield_http=seat):
                    self._login(seat)
                    resp = self.client.post(
                        f"/api/console/stale/{task_id}/resolve",
                        json={"reason": VALID_REASON},
                    )
                    self.assertEqual(resp.status_code, 403, resp.text)
                    self.assertEqual(resp.json()["detail"]["code"], "shield_seat")
                    self.assertEqual(
                        self._snapshot(conn, card_id, task_id),
                        ((None, None, None), True),
                    )

            # 2. Inactive and unknown operators refused at direct store with zero mutation
            for bad_op in ("fictional-retired-2597", "fictional-ghost-2597"):
                with self.subTest(operator=bad_op):
                    with self.assertRaises(ValueError):
                        resolve_stale_task(
                            conn,
                            tenant_id=TENANT_ID,
                            task_id=task_id,
                            actor_ref=bad_op,
                            reason=VALID_REASON,
                        )
                    self.assertEqual(
                        self._snapshot(conn, card_id, task_id),
                        ((None, None, None), True),
                    )

            # 3. Non-canonical actor_ref & 0107/0109-violating reasons refused (store + HTTP)
            for label in ("leading_space", "newline", "ansi_esc", "bidi_rlo", "nul", "lone_surrogate", "none", "int"):
                with self.subTest(store_bad_actor=label):
                    with self.assertRaises(ValueError):
                        resolve_stale_task(
                            conn,
                            tenant_id=TENANT_ID,
                            task_id=task_id,
                            actor_ref=BAD_ACTORS[label],
                            reason=VALID_REASON,
                        )
                    self.assertEqual(
                        self._snapshot(conn, card_id, task_id),
                        ((None, None, None), True),
                    )

            self._login("dean-rivera")
            for label in ("newline", "carriage_return", "tab", "ansi_esc", "nul", "bidi_RLO", "lone_surrogate_hi"):
                bad_reason = BAD_REASONS_SINGLE_LINE[label]
                with self.subTest(store_bad_reason=label):
                    with self.assertRaises(ValueError):
                        resolve_stale_task(
                            conn,
                            tenant_id=TENANT_ID,
                            task_id=task_id,
                            actor_ref="dean-rivera",
                            reason=bad_reason,
                        )
                    self.assertEqual(
                        self._snapshot(conn, card_id, task_id),
                        ((None, None, None), True),
                    )
                with self.subTest(http_bad_reason=label):
                    resp = self.client.post(
                        f"/api/console/stale/{task_id}/resolve",
                        content=json.dumps({"reason": bad_reason}).encode(),
                        headers={"content-type": "application/json"},
                    )
                    self.assertEqual(resp.status_code, 422, f"{label}: {resp.text}")
                    self.assertEqual(
                        self._snapshot(conn, card_id, task_id),
                        ((None, None, None), True),
                    )

            # 4. REPEATABLE READ transaction refused (cannot hide concurrent shield grants)
            with self.subTest(isolation="repeatable_read"):
                rr_conn = _app_conn(TENANT_ID)
                try:
                    rr_conn.autocommit = False
                    rr_conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
                    with self.assertRaises(ValueError):
                        resolve_stale_task(
                            rr_conn,
                            tenant_id=TENANT_ID,
                            task_id=task_id,
                            actor_ref="dean-rivera",
                            reason=VALID_REASON,
                        )
                    rr_conn.rollback()
                finally:
                    rr_conn.close()
                self.assertEqual(
                    self._snapshot(conn, card_id, task_id),
                    ((None, None, None), True),
                )

            # 5. Terminal close still blocked while task remains open
            blocked = self.client.post(
                f"/api/console/cards/{card_id}/not-campus",
                json={"reason": "Fictional: checking stale_blocks_terminals hold."},
            )
            self.assertEqual(blocked.status_code, 409, blocked.text)

            # 6. Positive control over HTTP: active non-shield operator resolves cleanly
            ok = self.client.post(
                f"/api/console/stale/{task_id}/resolve",
                json={"reason": VALID_REASON},
            )
            self.assertEqual(ok.status_code, 200, ok.text)
            self.assertEqual(ok.json(), {"resolved": True, "task_id": task_id})
            (resolved_at, resolved_by, resolution_note), stale_pending = self._snapshot(
                conn, card_id, task_id
            )
            self.assertIsNotNone(resolved_at)
            self.assertEqual(resolved_by, "dean-rivera")
            self.assertEqual(resolution_note, VALID_REASON)
            self.assertFalse(stale_pending)

            # 7. Positive control at direct store on spine_app + FORCE RLS
            card2, task2 = self._seed_open_task(conn)
            resolve_stale_task(
                conn,
                tenant_id=TENANT_ID,
                task_id=task2,
                actor_ref="dean-rivera",
                reason="Fictional: resolved directly by active operator.",
            )
            (r2_at, r2_by, r2_note), s2 = self._snapshot(conn, card2, task2)
            self.assertIsNotNone(r2_at)
            self.assertEqual(r2_by, "dean-rivera")
            self.assertEqual(r2_note, "Fictional: resolved directly by active operator.")
            self.assertFalse(s2)
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()
