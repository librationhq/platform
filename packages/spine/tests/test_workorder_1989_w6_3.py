"""W6-3 existence-scoping witnesses for `close_work_order` and `POST /api/console/work-orders/{wo_id}/close` (#1989).

Proves both store-level defense-in-depth (`packages/spine/workorder/store.py::close_work_order`)
and route-level flat 404 (`packages/spine/api/console_api.py::console_close_work_order`):

  1. An implicated human seat on an elevated card is refused with `LookupError`
     (`WorkOrderImplicatedRefused`) in the store and flat HTTP 404
     (`_FLAT_MISS_WORK_ORDER`) at the route — byte-identical to a missing or
     cross-campus work order.
  2. Zero 409 state oracle: refusal runs BEFORE `_move`'s state CAS and BEFORE
     `_walk_to_work_done`, so `draft`, `pushed`, `push_failed`, `linked`,
     `status_synced`, and `closed` all answer flat 404 with zero DB mutation
     and zero `workorder.closed` seals.
  3. Matching is case-insensitive and whitespace-trimmed, safe on scalar `str`,
     non-`str` elements, `None`, and non-iterable values.
  4. 0038 belt: default-shield (non-elevated) cards, machine closes
     (`actor_ref=None`), and non-implicated human closes remain 100% lawful,
     including `done` advancing `resolve -> work_done`.
  5. Concurrent implication race between route pre-check and `cards FOR UPDATE`
     collapses `LookupError` to the same flat HTTP 404.
  6. Invalid bodies (bad `cause`, extra fields, invisible `note`) still answer
     422 before any DB read (zero 422 existence oracle).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import console_api  # noqa: E402
from packages.spine.api.app import app  # noqa: E402
from packages.spine.api.session import WitnessedOperator, require_operator  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.workorder.contract import Created  # noqa: E402
from packages.spine.workorder.store import (  # noqa: E402
    OwnStore,
    close_work_order,
    draft_work_order,
)

# Unclaimed fictional campus UUIDs for this module.
TENANT = "00000000-0000-4000-8000-000000001989"
RIVAL = "00000000-0000-4000-8000-00000000198a"
CARD_ID = "11111111-0000-4000-8000-000000001989"
WO_ID = "22222222-0000-4000-8000-000000001989"
PW = "meridian-sandbox"
IMPLICATED_SEAT = "seat-implicated"
CLEARED_SEAT = "ops-cleared"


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
        self._state["queries"].append((sql, params))
        if "INSERT INTO spine.event_staging" in sql:
            tenant_id, card_id, literal, payload_json = params
            self._state["seals"].append(
                (tenant_id, card_id, literal, json.loads(payload_json))
            )
            self.rowcount = 1
            self._next_row = None
            return
        result = self._state["handler"](sql, params)
        if isinstance(result, tuple) and len(result) == 2 and result[0] == "__rowcount__":
            self.rowcount = result[1]
            self._next_row = None
        else:
            self._next_row = result
            self.rowcount = 1 if result is not None else 0

    def fetchone(self):
        return self._next_row


class _FakeTx:
    def __init__(self, state):
        self._state = state

    def __enter__(self):
        self._state["tx_depth"] += 1
        return self

    def __exit__(self, exc_type, exc, tb):
        self._state["tx_depth"] -= 1
        return False


class _FakeConn:
    def __init__(self, handler):
        self.state = {
            "queries": [],
            "seals": [],
            "tx_depth": 0,
            "handler": handler,
        }

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def cursor(self):
        return _FakeCursor(self.state)

    def transaction(self):
        return _FakeTx(self.state)


def _store_conn(
    *,
    wo_present: bool = True,
    wo_state: str = "linked",
    tracks: tuple[str, str] = ("active", "acknowledged"),
    implicated_refs=None,
    elevated: bool = True,
):
    def handler(sql, params):
        if "FROM spine.work_orders" in sql and "JOIN spine.cards" in sql:
            if not wo_present:
                return None
            return (implicated_refs, elevated)
        if "FROM spine.work_orders" in sql:
            if not wo_present:
                return None
            return (CARD_ID,)
        if "FROM spine.cards" in sql:
            return (tracks[0], tracks[1], implicated_refs)
        if "FROM spine.reports" in sql:
            return (elevated,)
        if "UPDATE spine.work_orders" in sql:
            sources = params[3]
            return ("__rowcount__", 1 if wo_state in sources else 0)
        return None

    return _FakeConn(handler)


class WorkOrderCloseW63ZeroDbTest(unittest.TestCase):
    """Zero-DB proofs for W6-3 on `close_work_order` and `POST /api/console/work-orders/{wo_id}/close`."""

    def tearDown(self):
        app.dependency_overrides.clear()

    def _witnessed(self, handle: str):
        return WitnessedOperator(
            operator_id=str(uuid.uuid4()),
            tenant_id=TENANT,
            campus="meridian-w63-1989",
            handle=handle,
            display_name=handle,
        )

    def test_store_refuses_implicated_seat_across_all_states_and_causes_before_move(self):
        for wo_state in ("draft", "pushed", "push_failed", "linked", "status_synced", "closed"):
            for cause in ("done", "cancelled", "released"):
                with self.subTest(wo_state=wo_state, cause=cause):
                    conn = _store_conn(
                        wo_state=wo_state,
                        implicated_refs=[IMPLICATED_SEAT],
                        elevated=True,
                    )
                    with mock.patch("packages.spine.workorder.store.commit_action") as commit_mock:
                        with self.assertRaises(LookupError):
                            close_work_order(
                                conn,
                                tenant_id=TENANT,
                                wo_id=WO_ID,
                                cause=cause,
                                reason="attempted close",
                                actor_ref=IMPLICATED_SEAT,
                            )
                    updates = [sql for sql, _ in conn.state["queries"] if "UPDATE spine.work_orders" in sql]
                    self.assertEqual(updates, [], "implicated seat reached UPDATE / _move")
                    self.assertEqual(conn.state["seals"], [], "implicated seat staged a seal")
                    self.assertEqual(commit_mock.call_args_list, [], "implicated seat walked resolve track")

    def test_store_matching_handles_case_whitespace_scalar_str_and_non_str_elements(self):
        should_refuse = [
            ("exact", IMPLICATED_SEAT, [IMPLICATED_SEAT]),
            ("actor_upper", IMPLICATED_SEAT.upper(), [IMPLICATED_SEAT]),
            ("stored_mixed_case", IMPLICATED_SEAT, ["Seat-Implicated"]),
            ("actor_padded", f"  {IMPLICATED_SEAT}\t", [IMPLICATED_SEAT]),
            ("stored_padded", IMPLICATED_SEAT, [f"  {IMPLICATED_SEAT.upper()}  "]),
            ("scalar_str_exact", IMPLICATED_SEAT, f"  {IMPLICATED_SEAT.upper()} "),
            ("mixed_non_str_elements", IMPLICATED_SEAT, [None, 42, {"ref": IMPLICATED_SEAT}, "Seat-Implicated"]),
        ]
        for label, actor, refs in should_refuse:
            with self.subTest(refuse=label):
                conn = _store_conn(wo_state="linked", implicated_refs=refs, elevated=True)
                with mock.patch("packages.spine.workorder.store.commit_action") as commit_mock:
                    with self.assertRaises(LookupError):
                        close_work_order(
                            conn,
                            tenant_id=TENANT,
                            wo_id=WO_ID,
                            cause="done",
                            actor_ref=actor,
                        )
                self.assertEqual(conn.state["seals"], [])
                self.assertEqual(commit_mock.call_args_list, [])

        should_allow = [
            ("scalar_str_no_char_iteration", "s", IMPLICATED_SEAT),
            ("only_non_str_elements", IMPLICATED_SEAT, [None, 42, {"ref": IMPLICATED_SEAT}]),
            ("non_iterable_implicated_refs", IMPLICATED_SEAT, 12345),
            ("empty_implicated_refs", IMPLICATED_SEAT, []),
            ("none_implicated_refs", IMPLICATED_SEAT, None),
        ]
        for label, actor, refs in should_allow:
            with self.subTest(allow=label):
                conn = _store_conn(wo_state="linked", implicated_refs=refs, elevated=True)
                with mock.patch("packages.spine.workorder.store.commit_action") as commit_mock:
                    close_work_order(
                        conn,
                        tenant_id=TENANT,
                        wo_id=WO_ID,
                        cause="done",
                        actor_ref=actor,
                    )
                self.assertEqual(len(conn.state["seals"]), 1)
                self.assertEqual(conn.state["seals"][0][2], "workorder.closed")
                self.assertEqual(len(commit_mock.call_args_list), 2)

    def test_store_0038_belt_allows_default_shield_machine_and_non_implicated_human(self):
        # 1. Default-shield (non-elevated) card with implicated_refs set: allowed (0038 belt).
        default_conn = _store_conn(
            wo_state="linked",
            implicated_refs=[IMPLICATED_SEAT],
            elevated=False,
        )
        with mock.patch("packages.spine.workorder.store.commit_action") as commit_mock:
            close_work_order(
                default_conn,
                tenant_id=TENANT,
                wo_id=WO_ID,
                cause="done",
                actor_ref=IMPLICATED_SEAT,
            )
        self.assertEqual(len(default_conn.state["seals"]), 1)
        self.assertEqual(default_conn.state["seals"][0][3]["_actor"], {"type": "human", "ref": IMPLICATED_SEAT})
        self.assertEqual(len(commit_mock.call_args_list), 2)

        # 2. Machine close (actor_ref=None) on elevated card: allowed.
        machine_conn = _store_conn(
            wo_state="linked",
            implicated_refs=[IMPLICATED_SEAT],
            elevated=True,
        )
        with mock.patch("packages.spine.workorder.store.commit_action") as commit_mock:
            close_work_order(
                machine_conn,
                tenant_id=TENANT,
                wo_id=WO_ID,
                cause="done",
                actor_ref=None,
            )
        self.assertEqual(len(machine_conn.state["seals"]), 1)
        self.assertIs(machine_conn.state["seals"][0][3]["human_asserted"], False)
        self.assertEqual(len(commit_mock.call_args_list), 2)

        # 3. Non-implicated human on elevated card: allowed.
        cleared_conn = _store_conn(
            wo_state="linked",
            implicated_refs=[IMPLICATED_SEAT],
            elevated=True,
        )
        with mock.patch("packages.spine.workorder.store.commit_action") as commit_mock:
            close_work_order(
                cleared_conn,
                tenant_id=TENANT,
                wo_id=WO_ID,
                cause="done",
                actor_ref=CLEARED_SEAT,
            )
        self.assertEqual(len(cleared_conn.state["seals"]), 1)
        self.assertEqual(cleared_conn.state["seals"][0][3]["_actor"], {"type": "human", "ref": CLEARED_SEAT})
        self.assertEqual(len(commit_mock.call_args_list), 2)

    def test_route_returns_flat_404_byte_identical_to_missing_across_states_and_causes(self):
        client = TestClient(app)
        app.dependency_overrides[require_operator] = lambda: self._witnessed(IMPLICATED_SEAT)

        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}):
            # Baseline flat 404 for absent work order.
            missing_conn = _store_conn(wo_present=False)
            with mock.patch.object(console_api, "_conn", return_value=missing_conn):
                miss = client.post(
                    f"/api/console/work-orders/{WO_ID}/close",
                    json={"cause": "done"},
                )
            self.assertEqual(miss.status_code, 404)
            self.assertEqual(miss.json()["detail"], console_api._FLAT_MISS_WORK_ORDER)

            # Implicated seat across every state, cause, and handle normalization variant.
            cases = [
                ("draft", "done", [IMPLICATED_SEAT]),
                ("linked", "done", [IMPLICATED_SEAT]),
                ("status_synced", "cancelled", ["  SEAT-IMPLICATED  "]),
                ("closed", "done", [None, 7, "Seat-Implicated"]),
                ("closed", "cancelled", f" {IMPLICATED_SEAT.upper()} "),
            ]
            for wo_state, cause, refs in cases:
                with self.subTest(wo_state=wo_state, cause=cause, refs=refs):
                    conn = _store_conn(
                        wo_present=True,
                        wo_state=wo_state,
                        implicated_refs=refs,
                        elevated=True,
                    )
                    with (
                        mock.patch.object(console_api, "_conn", return_value=conn),
                        mock.patch("packages.spine.workorder.store.commit_action") as commit_mock,
                    ):
                        resp = client.post(
                            f"/api/console/work-orders/{WO_ID}/close",
                            json={"cause": cause},
                        )
                    self.assertEqual(resp.status_code, 404, resp.text)
                    self.assertEqual(
                        resp.json()["detail"],
                        miss.json()["detail"],
                        "implicated elevated WO answered differently from missing WO",
                    )
                    self.assertEqual(conn.state["seals"], [])
                    self.assertEqual(commit_mock.call_args_list, [])

    def test_route_concurrent_implication_race_maps_lookup_error_to_flat_404(self):
        client = TestClient(app)
        app.dependency_overrides[require_operator] = lambda: self._witnessed(IMPLICATED_SEAT)
        # Pre-check passes (not yet implicated), then concurrent transaction commits
        # implicated_refs before close_work_order's FOR UPDATE lock.
        conn = _store_conn(wo_present=True, wo_state="linked", implicated_refs=None, elevated=True)
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}),
            mock.patch.object(console_api, "_conn", return_value=conn),
            mock.patch.object(
                console_api,
                "close_work_order",
                side_effect=LookupError("concurrent implication"),
            ),
        ):
            resp = client.post(
                f"/api/console/work-orders/{WO_ID}/close",
                json={"cause": "done"},
            )
        self.assertEqual(resp.status_code, 404, resp.text)
        self.assertEqual(resp.json()["detail"], console_api._FLAT_MISS_WORK_ORDER)

    def test_route_invalid_body_returns_422_before_any_db_read(self):
        client = TestClient(app)
        app.dependency_overrides[require_operator] = lambda: self._witnessed(IMPLICATED_SEAT)

        def _must_not_connect():
            raise AssertionError("invalid body must be rejected before opening a DB connection")

        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}),
            mock.patch.object(console_api, "_conn", side_effect=_must_not_connect),
        ):
            for body in (
                {"cause": "finished"},
                {},
                {"cause": "done", "closed_by": CLEARED_SEAT},
                {"cause": "done", "note": "\u200b"},
                {"cause": "done", "note": "line one\nline two"},
            ):
                with self.subTest(body=body):
                    resp = client.post(
                        f"/api/console/work-orders/{WO_ID}/close",
                        json=body,
                    )
                    self.assertEqual(resp.status_code, 422, resp.text)

    def test_route_non_implicated_positive_control_and_wrong_state_409(self):
        client = TestClient(app)
        app.dependency_overrides[require_operator] = lambda: self._witnessed(CLEARED_SEAT)

        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}):
            # Linked elevated WO closed by non-implicated seat succeeds and walks resolve -> work_done.
            ok_conn = _store_conn(
                wo_present=True,
                wo_state="linked",
                implicated_refs=[IMPLICATED_SEAT],
                elevated=True,
            )
            with (
                mock.patch.object(console_api, "_conn", return_value=ok_conn),
                mock.patch("packages.spine.workorder.store.commit_action") as commit_mock,
            ):
                resp = client.post(
                    f"/api/console/work-orders/{WO_ID}/close",
                    json={"cause": "done", "note": "repaired latch"},
                )
            self.assertEqual(resp.status_code, 200, resp.text)
            self.assertEqual(
                resp.json(),
                {"wo_id": WO_ID, "state": "closed", "cause": "done", "closed_by": CLEARED_SEAT},
            )
            self.assertEqual(len(ok_conn.state["seals"]), 1)
            self.assertEqual(len(commit_mock.call_args_list), 2)

            # Already-closed WO returns 409 for authorized non-implicated operator.
            closed_conn = _store_conn(
                wo_present=True,
                wo_state="closed",
                implicated_refs=[IMPLICATED_SEAT],
                elevated=True,
            )
            with mock.patch.object(console_api, "_conn", return_value=closed_conn):
                resp_409 = client.post(
                    f"/api/console/work-orders/{WO_ID}/close",
                    json={"cause": "done"},
                )
            self.assertEqual(resp_409.status_code, 409, resp_409.text)


class WorkOrderCloseW63LivePgTest(unittest.TestCase):
    """End-to-end live PostgreSQL + FastAPI witnesses for W6-3 on work-order close (#1989)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._saved_env = {
            k: os.environ.get(k)
            for k in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")
        }
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = TENANT
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret-1989"
        cls.client = TestClient(app)

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'meridian-w63-1989', 'Meridian W63 Test College', true)",
                (TENANT,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))
            for handle, display in (
                (IMPLICATED_SEAT, "Implicated Duty Seat"),
                (CLEARED_SEAT, "Cleared Operations Seat"),
            ):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')))",
                    (TENANT, handle, display, PW),
                )

        cls.rival = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.rival.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'rival-w63-1989', 'Rival W63 Test College', true)",
                (RIVAL,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (RIVAL,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, 'rival-seat', 'Rival Seat', crypt(%s, gen_salt('bf')))",
                (RIVAL, PW),
            )

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.rival.close()
        for k, v in cls._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def _sign_in(self, handle: str):
        self.client.cookies.clear()
        r = self.client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW},
        )
        self.assertEqual(r.status_code, 200, r.text)

    def _seed_card(
        self,
        *,
        conn=None,
        tenant: str = TENANT,
        resolve: str = "acknowledged",
        implicated_refs=None,
        shields: tuple[str, ...] = ("elevated",),
    ) -> str:
        c = conn or self.conn
        with c.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, implicated_refs) "
                "VALUES (%s, 'active', %s, 'impact_assessing', %s) RETURNING card_id",
                (tenant, resolve, implicated_refs),
            )
            card_id = str(cur.fetchone()[0])
            for shield in shields:
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                    "verification_tier, shield_level, content_text, provenance, intake_priority) "
                    "VALUES (%s, %s, 'member_web', 'unverified', %s, %s, '{}'::jsonb, 'normal')",
                    (tenant, card_id, shield, "west entrance door hardware fault"),
                )
        return card_id

    def _seed_wo(
        self,
        card_id: str,
        *,
        state: str = "linked",
        conn=None,
        tenant: str = TENANT,
    ) -> str:
        c = conn or self.conn
        if state == "linked":
            wo_id, out = draft_work_order(c, tenant_id=tenant, card_id=card_id, port=OwnStore(c, tenant))
            self.assertIsInstance(out, Created)
            return wo_id
        their_ref = None if state in ("draft", "pushed", "push_failed") else f"CMMS-{uuid.uuid4().hex[:8]}"
        key = f"wo:v1:{tenant}:{card_id}:g0:{uuid.uuid4().hex[:8]}"
        sha = "0" * 64
        with c.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.work_orders "
                "(tenant_id, card_id, state, their_ref, idempotency_key, packet_sha256) "
                "VALUES (%s, %s, %s, %s, %s, %s) RETURNING wo_id",
                (tenant, card_id, state, their_ref, key, sha),
            )
            return str(cur.fetchone()[0])

    def _wo_state(self, wo_id: str, *, conn=None, tenant: str = TENANT) -> str:
        with (conn or self.conn).cursor() as cur:
            cur.execute(
                "SELECT state FROM spine.work_orders WHERE tenant_id = %s AND wo_id = %s",
                (tenant, wo_id),
            )
            return cur.fetchone()[0]

    def _card_tracks(self, card_id: str) -> tuple[str, str]:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (TENANT, card_id),
            )
            return cur.fetchone()

    def _staged_closes(self, wo_id: str) -> list[dict]:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'workorder.closed' AND payload->>'wo_id' = %s",
                (TENANT, wo_id),
            )
            return [r[0] for r in cur.fetchall()]

    def test_implicated_seat_gets_flat_404_across_all_wo_states_and_causes(self):
        self._sign_in(IMPLICATED_SEAT)
        miss = self.client.post(
            f"/api/console/work-orders/{uuid.uuid4()}/close",
            json={"cause": "done"},
        )
        rival_card = self._seed_card(conn=self.rival, tenant=RIVAL, shields=("default",))
        rival_wo = self._seed_wo(rival_card, state="linked", conn=self.rival, tenant=RIVAL)
        cross = self.client.post(
            f"/api/console/work-orders/{rival_wo}/close",
            json={"cause": "done"},
        )
        self.assertEqual((miss.status_code, cross.status_code), (404, 404))
        self.assertEqual(miss.json()["detail"], cross.json()["detail"])

        for state in ("draft", "linked", "status_synced", "closed"):
            for stored_refs in ([IMPLICATED_SEAT], [f"  {IMPLICATED_SEAT.upper()}  "]):
                card_id = self._seed_card(implicated_refs=stored_refs, shields=("elevated",))
                wo_id = self._seed_wo(card_id, state=state)
                for cause in ("done", "cancelled", "released"):
                    with self.subTest(state=state, stored_refs=stored_refs, cause=cause):
                        resp = self.client.post(
                            f"/api/console/work-orders/{wo_id}/close",
                            json={"cause": cause, "note": "attempt by implicated seat"},
                        )
                        self.assertEqual(resp.status_code, 404, resp.text)
                        self.assertEqual(
                            resp.json()["detail"],
                            miss.json()["detail"],
                            "implicated elevated WO leaked state or existence",
                        )
                        self.assertEqual(self._wo_state(wo_id), state)
                        self.assertEqual(self._card_tracks(card_id), ("active", "acknowledged"))
                        self.assertEqual(self._staged_closes(wo_id), [])

    def test_mixed_shield_card_refuses_implicated_seat_and_default_shield_allows_0038_belt(self):
        self._sign_in(IMPLICATED_SEAT)
        # Mixed card: one default report + one elevated report -> card IS elevated -> flat 404.
        mixed_card = self._seed_card(
            implicated_refs=[IMPLICATED_SEAT],
            shields=("default", "elevated"),
        )
        mixed_wo = self._seed_wo(mixed_card, state="linked")
        r_mixed = self.client.post(
            f"/api/console/work-orders/{mixed_wo}/close",
            json={"cause": "done"},
        )
        self.assertEqual(r_mixed.status_code, 404, r_mixed.text)
        self.assertEqual(r_mixed.json()["detail"], console_api._FLAT_MISS_WORK_ORDER)
        self.assertEqual(self._wo_state(mixed_wo), "linked")
        self.assertEqual(self._card_tracks(mixed_card), ("active", "acknowledged"))
        self.assertEqual(self._staged_closes(mixed_wo), [])

        # Default-only card with implicated_refs populated -> 0038 belt allows close.
        default_card = self._seed_card(
            implicated_refs=[IMPLICATED_SEAT],
            shields=("default",),
        )
        default_wo = self._seed_wo(default_card, state="linked")
        r_default = self.client.post(
            f"/api/console/work-orders/{default_wo}/close",
            json={"cause": "done", "note": "ordinary work finished"},
        )
        self.assertEqual(r_default.status_code, 200, r_default.text)
        self.assertEqual(self._wo_state(default_wo), "closed")
        self.assertEqual(self._card_tracks(default_card), ("active", "work_done"))

    def test_non_implicated_seat_closes_elevated_wo_and_walks_resolve_to_work_done(self):
        self._sign_in(CLEARED_SEAT)
        card_done = self._seed_card(implicated_refs=[IMPLICATED_SEAT], shields=("elevated",))
        wo_done = self._seed_wo(card_done, state="linked")
        r_done = self.client.post(
            f"/api/console/work-orders/{wo_done}/close",
            json={"cause": "done", "note": "hinge replaced"},
        )
        self.assertEqual(r_done.status_code, 200, r_done.text)
        self.assertEqual(
            r_done.json(),
            {"wo_id": wo_done, "state": "closed", "cause": "done", "closed_by": CLEARED_SEAT},
        )
        self.assertEqual(self._wo_state(wo_done), "closed")
        self.assertEqual(self._card_tracks(card_done), ("active", "work_done"))
        staged = self._staged_closes(wo_done)
        self.assertEqual(len(staged), 1)
        self.assertEqual(staged[0]["_actor"], {"type": "human", "ref": CLEARED_SEAT})
        self.assertNotIn("human_asserted", staged[0])
        folded = fold_staging(self.conn, tenant_id=TENANT)
        self.assertEqual(folded["quarantined"], 0, folded)

        # Cancelled closes WO without advancing resolve track.
        card_cancel = self._seed_card(implicated_refs=[IMPLICATED_SEAT], shields=("elevated",))
        wo_cancel = self._seed_wo(card_cancel, state="status_synced")
        r_cancel = self.client.post(
            f"/api/console/work-orders/{wo_cancel}/close",
            json={"cause": "cancelled", "note": "duplicate dispatch"},
        )
        self.assertEqual(r_cancel.status_code, 200, r_cancel.text)
        self.assertEqual(self._wo_state(wo_cancel), "closed")
        self.assertEqual(self._card_tracks(card_cancel), ("active", "acknowledged"))

    def test_store_defense_in_depth_and_machine_close_live_pg(self):
        card_id = self._seed_card(implicated_refs=[IMPLICATED_SEAT], shields=("elevated",))
        wo_id = self._seed_wo(card_id, state="linked")

        with self.assertRaises(LookupError):
            close_work_order(
                self.conn,
                tenant_id=TENANT,
                wo_id=wo_id,
                cause="done",
                actor_ref=f"  {IMPLICATED_SEAT.upper()} ",
            )
        self.assertEqual(self._wo_state(wo_id), "linked")
        self.assertEqual(self._card_tracks(card_id), ("active", "acknowledged"))
        self.assertEqual(self._staged_closes(wo_id), [])

        # Machine close (actor_ref=None) remains lawful on the same elevated card.
        close_work_order(
            self.conn,
            tenant_id=TENANT,
            wo_id=wo_id,
            cause="done",
            reason="automated completion",
            actor_ref=None,
        )
        self.assertEqual(self._wo_state(wo_id), "closed")
        self.assertEqual(self._card_tracks(card_id), ("active", "work_done"))
        staged = self._staged_closes(wo_id)
        self.assertEqual(len(staged), 1)
        self.assertIs(staged[0]["human_asserted"], False)

    def test_concurrent_implication_race_returns_flat_404_live_pg(self):
        self._sign_in(IMPLICATED_SEAT)
        # Card starts elevated with NO implicated_refs so the route pre-check passes.
        card_id = self._seed_card(implicated_refs=None, shields=("elevated",))
        wo_id = self._seed_wo(card_id, state="linked")

        real_close = console_api.close_work_order

        def _race_then_close(conn, **kwargs):
            # Another transaction commits implicated_refs right before close_work_order locks cards.
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.cards SET implicated_refs = %s "
                    "WHERE tenant_id = %s AND card_id = %s",
                    ([IMPLICATED_SEAT], TENANT, card_id),
                )
            return real_close(conn, **kwargs)

        with mock.patch.object(console_api, "close_work_order", side_effect=_race_then_close):
            resp = self.client.post(
                f"/api/console/work-orders/{wo_id}/close",
                json={"cause": "done"},
            )
        self.assertEqual(resp.status_code, 404, resp.text)
        self.assertEqual(resp.json()["detail"], console_api._FLAT_MISS_WORK_ORDER)
        self.assertEqual(self._wo_state(wo_id), "linked")
        self.assertEqual(self._card_tracks(card_id), ("active", "acknowledged"))
        self.assertEqual(self._staged_closes(wo_id), [])

    def test_invalid_body_returns_422_identically_for_implicated_and_missing_wo_live_pg(self):
        self._sign_in(IMPLICATED_SEAT)
        card_id = self._seed_card(implicated_refs=[IMPLICATED_SEAT], shields=("elevated",))
        wo_id = self._seed_wo(card_id, state="linked")
        missing_id = str(uuid.uuid4())
        for body in ({"cause": "bogus"}, {"cause": "done", "note": "\u200b"}):
            r_imp = self.client.post(f"/api/console/work-orders/{wo_id}/close", json=body)
            r_miss = self.client.post(f"/api/console/work-orders/{missing_id}/close", json=body)
            self.assertEqual((r_imp.status_code, r_miss.status_code), (422, 422))
        self.assertEqual(self._wo_state(wo_id), "linked")
        self.assertEqual(self._staged_closes(wo_id), [])


if __name__ == "__main__":
    unittest.main()
