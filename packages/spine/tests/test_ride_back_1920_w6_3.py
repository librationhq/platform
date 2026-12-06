"""W6-3 reporter-shield witness for ride-back approval (#1920, Floor 2).

Covers both the store (`packages/spine/ride_back.py::approve`) and the console
route (`POST /api/console/cards/{card_id}/ride-back`) with:
  1. Zero-DB unit tests (`RideBackW63ZeroDB`) that run without PostgreSQL.
  2. Live-PG route + store integration tests (`RideBackW63LivePG`) using the
     repo's standard `db_util` + `TestClient` harness.

All data is fictional (`555-01xx`, fixed UTC clocks, synthetic tenant).
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
import uuid
from contextlib import contextmanager, nullcontext
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402
import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import ride_back  # noqa: E402
from packages.spine.api import console_api  # noqa: E402
from packages.spine.api.app import app  # noqa: E402
from packages.spine.api.console_api import _FLAT_MISS  # noqa: E402
from packages.spine.api.session import (  # noqa: E402
    WitnessedOperator, require_operator)
from packages.spine.notify import draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000001920"
CARD_ELEVATED = "00000000-0000-4000-8000-000000001921"
CARD_ASKABLE = "00000000-0000-4000-8000-000000001922"
CARD_NON_WORK_DONE = "00000000-0000-4000-8000-000000001923"
CARD_MISSING = "00000000-0000-4000-8000-000000001929"
REPORT_ID = "00000000-0000-4000-8000-00000000192a"
APPROVAL_ID = "00000000-0000-4000-8000-00000000192b"
ASK_ID = "00000000-0000-4000-8000-00000000192c"
STAGING_ID = "00000000-0000-4000-8000-00000000192d"

RELEASE = "w6-3-ride-back-graph/v1"
ENTRANCE = "entr-w6-3-alder-north"
ENTRANCE_LABEL = "Alder Hall north entrance"
MEMBER_REF = "rb-w6-3-member"
PHONE = "+12025550192"
PW = "meridian-sandbox"
NOW = datetime(2026, 8, 1, 14, 0, tzinfo=timezone.utc)
REASON = "the reporter can verify from the entrance whether the opener holds"


class _FakeRideBackConn:
    """In-memory transactional connection double for `ride_back.approve`."""

    def __init__(self, *, cards: dict[str, dict], synthetic: bool = True):
        self.tenant = TENANT
        self.synthetic = synthetic
        self.cards = cards
        self.approvals: list[tuple] = []
        self.asks: list[tuple] = []
        self.staged: list[tuple] = []
        self.locked_cards: list[str] = []
        self.queries: list[str] = []
        self.tx_events: list[str] = []
        self.rows: list[tuple] = []
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)

    def cursor(self):
        return nullcontext(self)

    @contextmanager
    def transaction(self):
        self.info.transaction_status = TransactionStatus.INTRANS
        self.tx_events.append("begin")
        snap = (self.approvals[:], self.asks[:], self.staged[:])
        try:
            yield
        except BaseException:
            self.approvals, self.asks, self.staged = snap
            self.tx_events.append("rollback")
            raise
        else:
            self.tx_events.append("commit")
        finally:
            self.info.transaction_status = TransactionStatus.IDLE

    def execute(self, sql, args=()):
        self.queries.append(sql)
        self.rows = []
        if sql == "SELECT spine.current_tenant()":
            self.rows = [(self.tenant,)]
        elif sql.startswith("SELECT synthetic FROM spine.tenants"):
            self.rows = [(self.synthetic,)]
        elif "FROM spine.cards" in sql and "FOR UPDATE" in sql:
            assert self.info.transaction_status == TransactionStatus.INTRANS, (
                "FOR UPDATE must execute inside the approval transaction")
            tenant_id, card_id = args
            card = self.cards.get(card_id) if tenant_id == self.tenant else None
            if card is not None:
                self.locked_cards.append(card_id)
                if "implicated_refs" in sql:
                    self.rows = [(card.get("implicated_refs"),)]
                else:
                    self.rows = [(1,)]
        elif sql.startswith("SELECT base, resolve, overlay, protect FROM spine.cards"):
            tenant_id, card_id = args
            card = self.cards.get(card_id) if tenant_id == self.tenant else None
            if card is not None:
                self.rows = [(card["base"], card["resolve"],
                              card["overlay"], card["protect"])]
        elif sql.startswith("SELECT shield_level, source_channel, reporter_ref"):
            _tenant_id, card_id = args
            card = self.cards[card_id]
            self.rows = [(card["shield_level"], "member_sms", PHONE, "true")]
        elif sql.startswith("SELECT report_id FROM spine.reports"):
            self.rows = [(REPORT_ID,)]
        elif sql.startswith("SELECT a.ask_id, a.card_id"):
            self.rows = []
        elif sql.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
            self.rows = [(False,)]
        elif sql.startswith("INSERT INTO spine.approvals"):
            self.approvals.append(args)
            self.rows = [(APPROVAL_ID,)]
        elif sql.startswith("INSERT INTO spine.ride_back_asks"):
            self.asks.append(args)
            self.rows = [(ASK_ID,)]
        elif sql.startswith("INSERT INTO spine.event_staging"):
            self.staged.append(args)
            self.rows = [(STAGING_ID, NOW)]
        else:
            raise AssertionError(f"unexpected SQL in zero-DB double: {sql}")

    def fetchone(self):
        return self.rows[0] if self.rows else None

    def fetchall(self):
        return self.rows[:]


class RideBackW63ZeroDB(unittest.TestCase):
    """Zero-DB unit tests driving both `ride_back.approve` and the HTTP route."""

    def setUp(self):
        self.cards = {
            CARD_ELEVATED: {
                "base": "active",
                "resolve": "work_done",
                "overlay": "none",
                "protect": "protect_complete",
                "shield_level": "elevated",
                "implicated_refs": ["ops-lead", "ops-backup"],
            },
            CARD_ASKABLE: {
                "base": "active",
                "resolve": "work_done",
                "overlay": "none",
                "protect": "protect_complete",
                "shield_level": "default",
                "implicated_refs": ["ops-lead"],
            },
            CARD_NON_WORK_DONE: {
                "base": "triaged",
                "resolve": "none",
                "overlay": "none",
                "protect": "none",
                "shield_level": "default",
                "implicated_refs": ["ops-lead"],
            },
        }
        self._saved_tenant = os.environ.get("SPINE_TENANT_ID")
        os.environ["SPINE_TENANT_ID"] = TENANT
        self.client = TestClient(app)

    def tearDown(self):
        app.dependency_overrides.pop(require_operator, None)
        if self._saved_tenant is None:
            os.environ.pop("SPINE_TENANT_ID", None)
        else:
            os.environ["SPINE_TENANT_ID"] = self._saved_tenant

    def _as_seat(self, handle: str):
        seat = WitnessedOperator(
            operator_id="00000000-0000-4000-8000-00000000192f",
            handle=handle,
            display_name=handle,
            tenant_id=TENANT,
            campus="fictional-w6-3",
        )
        app.dependency_overrides[require_operator] = lambda: seat

    @contextmanager
    def _wired(self, conn: _FakeRideBackConn):
        @contextmanager
        def _fake_conn():
            yield conn

        with (
            patch.object(console_api, "_conn", _fake_conn),
            patch.object(
                ride_back, "leaf_and_class",
                return_value=("access.entrance", "ratified",
                              ride_back.RIDE_BACK_CLASS)),
            patch.object(
                ride_back, "leaf_class_and_source",
                return_value=("access.entrance", "ratified",
                              ride_back.RIDE_BACK_CLASS, {})),
            patch.object(ride_back, "_the_one_person",
                         return_value=MEMBER_REF),
            patch.object(
                ride_back, "_consent_why",
                return_value={(MEMBER_REF, "sms"): (True, None)}),
            patch.object(
                ride_back, "words",
                return_value=ride_back.SMS.replace("{place}", ENTRANCE_LABEL)),
        ):
            yield

    def test_route_implicated_seat_on_elevated_card_gets_flat_404_never_409_elevated(self):
        conn = _FakeRideBackConn(cards=self.cards)
        self._as_seat("ops-lead")
        with self._wired(conn):
            implicated_resp = self.client.post(
                f"/api/console/cards/{CARD_ELEVATED}/ride-back",
                json={"reason": REASON})
            missing_resp = self.client.post(
                f"/api/console/cards/{CARD_MISSING}/ride-back",
                json={"reason": REASON})

        self.assertEqual(implicated_resp.status_code, 404, implicated_resp.text)
        self.assertEqual(implicated_resp.json(), {"detail": _FLAT_MISS})
        self.assertEqual(
            (implicated_resp.status_code, implicated_resp.json()),
            (missing_resp.status_code, missing_resp.json()),
            "implicated seat response must be indistinguishable from a missing card")
        self.assertNotIn("elevated", implicated_resp.text.lower())
        self.assertEqual(conn.approvals, [])
        self.assertEqual(conn.asks, [])
        self.assertEqual(conn.staged, [])
        self.assertEqual(conn.tx_events, ["begin", "rollback", "begin", "rollback"])

    def test_store_implicated_seat_raises_lookup_error_before_askable_in_all_states(self):
        for card_id, label in (
            (CARD_ELEVATED, "elevated work_done"),
            (CARD_ASKABLE, "non-elevated askable work_done (no self-approval)"),
            (CARD_NON_WORK_DONE, "non-work_done triaged (no lifecycle leak)"),
        ):
            with self.subTest(case=label):
                conn = _FakeRideBackConn(cards=self.cards)
                with patch.object(
                    ride_back, "askable",
                    side_effect=AssertionError("askable must not run for implicated seat"),
                ):
                    with self.assertRaises(LookupError):
                        ride_back.approve(
                            conn, tenant_id=TENANT, card_id=card_id,
                            approver_ref="ops-lead", reason=REASON)
                self.assertEqual(conn.locked_cards, [card_id])
                self.assertEqual(conn.approvals, [])
                self.assertEqual(conn.asks, [])
                self.assertEqual(conn.staged, [])
                self.assertEqual(conn.tx_events, ["begin", "rollback"])

    def test_case_skewed_and_padded_handles_still_refused_as_implicated(self):
        # Uppercase / mixed-case / padded caller against lowercase implicated_refs
        for caller in ("OPS-LEAD", "Ops-Lead", "  OPS-LEAD  ", "OPS-BACKUP"):
            with self.subTest(caller=caller):
                conn = _FakeRideBackConn(cards=self.cards)
                with self.assertRaises(LookupError):
                    ride_back.approve(
                        conn, tenant_id=TENANT, card_id=CARD_ELEVATED,
                        approver_ref=caller, reason=REASON)
                self.assertEqual((conn.approvals, conn.asks, conn.staged),
                                 ([], [], []))

        # Lowercase caller against uppercase implicated_refs
        upper_cards = {
            CARD_ASKABLE: {
                **self.cards[CARD_ASKABLE],
                "implicated_refs": ["OPS-LEAD"],
            }
        }
        conn = _FakeRideBackConn(cards=upper_cards)
        self._as_seat("ops-lead")
        with self._wired(conn):
            resp = self.client.post(
                f"/api/console/cards/{CARD_ASKABLE}/ride-back",
                json={"reason": REASON})
        self.assertEqual(resp.status_code, 404, resp.text)
        self.assertEqual(resp.json(), {"detail": _FLAT_MISS})
        self.assertEqual((conn.approvals, conn.asks, conn.staged), ([], [], []))

    def test_non_implicated_operator_control_unchanged(self):
        # 1. Valid askable card -> 200 approved
        conn_ok = _FakeRideBackConn(cards=self.cards)
        self._as_seat("dean-rivera")
        with self._wired(conn_ok):
            ok_resp = self.client.post(
                f"/api/console/cards/{CARD_ASKABLE}/ride-back",
                json={"reason": REASON})
        self.assertEqual(ok_resp.status_code, 200, ok_resp.text)
        self.assertEqual(ok_resp.json(), {
            "ask_id": ASK_ID,
            "approval_id": APPROVAL_ID,
            "state": "approved",
            "approved_by": "dean-rivera",
        })
        self.assertEqual(len(conn_ok.approvals), 1)
        self.assertEqual(len(conn_ok.asks), 1)
        self.assertEqual(len(conn_ok.staged), 1)
        self.assertEqual(conn_ok.tx_events, ["begin", "commit"])

        # 2. Elevated card for non-implicated seat -> still 409 naming 'elevated'
        conn_el = _FakeRideBackConn(cards=self.cards)
        with self._wired(conn_el):
            el_resp = self.client.post(
                f"/api/console/cards/{CARD_ELEVATED}/ride-back",
                json={"reason": REASON})
        self.assertEqual(el_resp.status_code, 409, el_resp.text)
        self.assertIn("elevated", el_resp.json()["detail"])
        self.assertEqual((conn_el.approvals, conn_el.asks, conn_el.staged),
                         ([], [], []))

    def test_non_fictional_enclosure_runs_before_card_read_without_oracle(self):
        conn = _FakeRideBackConn(cards=self.cards, synthetic=False)
        self._as_seat("ops-lead")
        with self._wired(conn):
            r_imp = self.client.post(
                f"/api/console/cards/{CARD_ELEVATED}/ride-back",
                json={"reason": REASON})
            r_miss = self.client.post(
                f"/api/console/cards/{CARD_MISSING}/ride-back",
                json={"reason": REASON})
        self.assertEqual(r_imp.status_code, 409)
        self.assertIn("not_fictional", r_imp.json()["detail"])
        self.assertEqual(
            (r_imp.status_code, r_imp.json()),
            (r_miss.status_code, r_miss.json()),
            "non-fictional campus must refuse uniformly without reading cards")
        self.assertEqual(conn.locked_cards, [])


class RideBackW63LivePG(unittest.TestCase):
    """Live PostgreSQL route + store integration tests for W6-3 on ride-back."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._saved_env = {
            k: os.environ.get(k)
            for k in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID",
                      "SPINE_SESSION_SECRET")
        }
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = TENANT
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret-w6-3"
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            # Read the seeded sandbox bcrypt hash from T1, then seat our own
            # isolated synthetic tenant with ops-lead, OPS-LEAD, dean-rivera.
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (db_util.TENANT,))
            cur.execute("SELECT password_hash FROM spine.operators "
                        "WHERE tenant_id = %s AND handle = 'dean-rivera'",
                        (db_util.TENANT,))
            pw_hash = cur.fetchone()[0]
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]

            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (TENANT,))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic, timezone) VALUES (%s, 'w6-3-ride-back', "
                "'W6-3 Ride-Back Fictional College', true, 'America/New_York') "
                "ON CONFLICT DO NOTHING", (TENANT,))
            for handle, display in (
                ("dean-rivera", "Dean Rivera"),
                ("ops-lead", "Operations Lead"),
                ("OPS-LEAD", "Operations Lead Upper"),
            ):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s, %s, %s, %s) "
                    "ON CONFLICT (tenant_id, handle) DO NOTHING",
                    (TENANT, handle, display, pw_hash))

            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', "
                "'w6-3 test (fictional)', '2026-08-01', "
                "'w6-3 ride-back campus') ON CONFLICT DO NOTHING", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, %s) "
                "ON CONFLICT DO NOTHING",
                (TENANT, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"w6-3"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s, %s, %s, %s, "
                "'entrance', %s, 'asserted_fact', "
                "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (TENANT, RELEASE, cls.ontology, ENTRANCE, ENTRANCE_LABEL))
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s, %s, %s, 'role', %s, 'sis.roles', "
                "%s, %s)",
                (TENANT, MEMBER_REF, ENTRANCE, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                (TENANT, MEMBER_REF, PHONE, NOW - timedelta(hours=1), NOW))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        for k, v in cls._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        db_util.stop_db()

    def setUp(self):
        self.client.cookies.clear()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (TENANT,))

    def _sign_in(self, handle: str):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _seed_card(self, *, shield_level: str = "default",
                   implicated_refs: list[str] | None = None,
                   base: str = "active", resolve: str = "work_done",
                   protect: str = "protect_complete") -> str:
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, "
                "overlay, implicated_refs) VALUES (%s, %s, %s, %s, 'none', %s) "
                "RETURNING card_id::text",
                (TENANT, base, resolve, protect, implicated_refs))
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "shield_level, content_text, provenance, intake_priority) "
                "VALUES (%s, %s, 'member_sms', %s, 'unverified', %s, "
                "'Alder Hall north entrance opener is stuck.', "
                "'{\"endpoint_matched\": \"true\"}', 'normal')",
                (TENANT, card_id, PHONE, shield_level))
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'claim.ratified', %s)",
                (TENANT, card_id, json.dumps({
                    "issue_class": "access.entrance",
                    "_actor": {"type": "human", "ref": "dean-rivera"},
                })))
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'route.resolved', %s)",
                (TENANT, card_id, json.dumps({
                    "reached": [ENTRANCE],
                    "unknown_entities": [],
                    "graph_release": RELEASE,
                    "_actor": {"type": "system_job", "ref": "route.resolve"},
                })))
        assessed = draft._assess(
            self.conn, tenant_id=TENANT, card_id=card_id,
            entities=[ENTRANCE], now=NOW)
        self.assertEqual(assessed["recipient_count"], 1)
        return card_id

    def _counts(self, card_id: str) -> tuple[int, int, int]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.approvals "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (TENANT, card_id))
            approvals = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.ride_back_asks "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (TENANT, card_id))
            asks = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "AND literal = 'verification.class_selected'",
                        (TENANT, card_id))
            selected = cur.fetchone()[0]
        return approvals, asks, selected

    def test_route_implicated_seat_on_elevated_card_gets_flat_404(self):
        card_id = self._seed_card(
            shield_level="elevated", implicated_refs=["ops-lead"])
        self._sign_in("ops-lead")
        r = self.client.post(
            f"/api/console/cards/{card_id}/ride-back", json={"reason": REASON})
        missing = self.client.post(
            f"/api/console/cards/{uuid.uuid4()}/ride-back",
            json={"reason": REASON})

        self.assertEqual(r.status_code, 404, r.text)
        self.assertEqual(r.json(), {"detail": _FLAT_MISS})
        self.assertEqual((r.status_code, r.json()),
                         (missing.status_code, missing.json()))
        self.assertNotIn("elevated", r.text.lower())
        self.assertEqual(self._counts(card_id), (0, 0, 0))

    def test_store_implicated_seat_raises_lookup_error_even_when_askable_or_triaged(self):
        elevated = self._seed_card(
            shield_level="elevated", implicated_refs=["ops-lead"])
        askable = self._seed_card(
            shield_level="default", implicated_refs=["ops-lead"])
        triaged = self._seed_card(
            shield_level="default", implicated_refs=["ops-lead"],
            base="triaged", resolve="none", protect="none")

        for cid, label in (
            (elevated, "elevated"),
            (askable, "non-elevated askable (no self-approval)"),
            (triaged, "triaged non-work_done"),
        ):
            with self.subTest(case=label):
                with self.assertRaises(LookupError):
                    ride_back.approve(
                        self.conn, tenant_id=TENANT, card_id=cid,
                        approver_ref="ops-lead", reason=REASON)
                self.assertEqual(self._counts(cid), (0, 0, 0))

    def test_case_skewed_handle_refused_at_route_and_store(self):
        card_id = self._seed_card(
            shield_level="elevated", implicated_refs=["ops-lead"])
        self._sign_in("OPS-LEAD")
        r = self.client.post(
            f"/api/console/cards/{card_id}/ride-back", json={"reason": REASON})
        self.assertEqual(r.status_code, 404, r.text)
        self.assertEqual(r.json(), {"detail": _FLAT_MISS})
        self.assertEqual(self._counts(card_id), (0, 0, 0))

        with self.assertRaises(LookupError):
            ride_back.approve(
                self.conn, tenant_id=TENANT, card_id=card_id,
                approver_ref="OPS-LEAD", reason=REASON)
        self.assertEqual(self._counts(card_id), (0, 0, 0))

    def test_non_implicated_operator_control_succeeds_and_sees_elevated_409(self):
        askable = self._seed_card(
            shield_level="default", implicated_refs=["ops-lead"])
        elevated = self._seed_card(
            shield_level="elevated", implicated_refs=["ops-lead"])

        self._sign_in("dean-rivera")
        ok = self.client.post(
            f"/api/console/cards/{askable}/ride-back", json={"reason": REASON})
        self.assertEqual(ok.status_code, 200, ok.text)
        self.assertEqual(ok.json()["approved_by"], "dean-rivera")
        self.assertEqual(ok.json()["state"], "approved")
        self.assertEqual(self._counts(askable), (1, 1, 1))

        el = self.client.post(
            f"/api/console/cards/{elevated}/ride-back", json={"reason": REASON})
        self.assertEqual(el.status_code, 409, el.text)
        self.assertIn("elevated", el.json()["detail"])
        self.assertEqual(self._counts(elevated), (0, 0, 0))


if __name__ == "__main__":
    unittest.main()
