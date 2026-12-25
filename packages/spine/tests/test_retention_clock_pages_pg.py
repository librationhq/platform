"""Pages of retention clocks on real PostgreSQL, as `spine_app` with row security.

`test_retention_clock_pages` asks the route the same questions against a stand-in; this
one asks what only the database can answer: that the order of the rows is the order of
the cursor, that row security and the W6-3 filter hold on a page, that a pause or a
resume between two pages loses no clock, and that a clock read that fails in the database
leaves the transaction whole for the holds and the access record.

Fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import os
import pathlib
import sys
import unittest
from unittest import mock
from urllib.parse import quote

from fastapi.testclient import TestClient
import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import retention  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import session as session_mod  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T_MAIN = "00000000-0000-4000-8000-000000003917"
T_OTHER = "00000000-0000-4000-8000-000000003918"
CLOCKS, HIDDEN = 2_050, 60
URL = "/api/console/retention"


class RetentionClockPagesPg(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        cls.seat_ids = {}
        with cls.admin.cursor() as cur:
            for tid, slug in ((T_MAIN, "clock-pages-main"), (T_OTHER, "clock-pages-other")):
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, %s, %s, true)", (tid, slug, f"{slug} (synthetic)"))
                for handle, role in (("dean-pages", "approver"), ("shield-pages", "shield_officer")):
                    cur.execute(
                        "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                        "VALUES (%s, %s, %s, crypt('fictional', gen_salt('bf'))) RETURNING operator_id",
                        (tid, handle, f"{handle} (fictional)"))
                    cls.seat_ids[tid, handle] = str(cur.fetchone()[0])
                    cur.execute(
                        "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                        "VALUES (%s, %s, %s, NULL, 'test:clock-pages')", (tid, handle, role))
                # One report and one card to a clock, seven clocks to an expiry, a microsecond apart;
                # the first cards of the main campus name its dean and are hidden from that seat.
                cur.execute(
                    "CREATE TEMP TABLE seed AS SELECT n, gen_random_uuid() AS card_id, "
                    "gen_random_uuid() AS report_id, n <= %s AS hidden FROM generate_series(1, %s) n",
                    (HIDDEN if tid == T_MAIN else 0, CLOCKS if tid == T_MAIN else 5))
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, card_id, implicated_refs) "
                    "SELECT %s, card_id, CASE WHEN hidden THEN ARRAY['dean-pages'] END FROM seed", (tid,))
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, report_id, card_id, source_channel, "
                    "verification_tier, content_text, provenance, shield_level) "
                    "SELECT %s, report_id, card_id, 'member_web', 'unverified', 'A fictional light is out.', "
                    "'{}', CASE WHEN hidden THEN 'elevated' ELSE 'default' END FROM seed", (tid,))
                cur.execute(
                    "INSERT INTO spine.retention_clocks (tenant_id, subject_ref, data_class, policy_ref, expires_at) "
                    "SELECT %s, 'report:' || report_id, 'report_content', 'pages-30d', "
                    "timestamptz '2027-01-01 00:00+00' + (n %% 293) * interval '1 microsecond' FROM seed", (tid,))
                cur.execute("DROP TABLE seed")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_MAIN,))
            cur.execute("ANALYZE spine.retention_clocks, spine.reports, spine.cards")
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'clock-pages-test'")
        cls.addClassCleanup(cls._revoke_app_login)

    @classmethod
    def _revoke_app_login(cls):
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def setUp(self):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL":
                f"postgresql://spine_app:clock-pages-test@127.0.0.1:{db_util.PORT}/postgres",
            "SPINE_TENANT_ID": T_MAIN,
            "SPINE_SESSION_SECRET": "fictional-session-secret-pages",
        })
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(app_mod.app.dependency_overrides.clear)
        self.client = TestClient(app_mod.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)
        self._sit("shield-pages")

    def _sit(self, handle: str):
        app_mod.app.dependency_overrides[session_mod.require_operator] = (
            lambda: session_mod.WitnessedOperator(
                operator_id=self.seat_ids[T_MAIN, handle], handle=handle,
                display_name=f"{handle} (fictional)", tenant_id=T_MAIN, campus="Fictional campus"))

    def _q(self, sql, params=()):
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_MAIN,))
            cur.execute(sql, params)
            return cur.fetchall()

    def _page(self, after="", keep=None):
        r = self.client.get(f"{URL}?clocks_after={quote(after, safe='')}" + (f"&keep_clock={keep}" if keep else ""))
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _walk(self, between=lambda n, page: None):
        pages, after = [], ""
        while after is not None:
            pages.append(self._page(after))
            after = pages[-1]["clocks_page"]["next_after"]
            between(len(pages), pages[-1])
        return pages

    def test_every_clock_of_a_campus_past_one_access_record_once_in_the_order_of_the_database(self):
        self.assertEqual(self.client.get(URL).status_code, 500, "one look at all of them still does not fit")
        order = [str(r[0]) for r in self._q(
            "SELECT clock_id FROM spine.retention_clocks WHERE tenant_id = %s ORDER BY expires_at, clock_id", (T_MAIN,))]
        pages = self._walk()
        self.assertEqual([c["clock_id"] for p in pages for c in p["clocks"]], order)
        self.assertEqual({p["clocks_page"]["total"] for p in pages}, {CLOCKS})

    def test_an_implicated_seat_gets_full_pages_a_total_without_the_hidden_and_a_true_record(self):
        self._sit("dean-pages")
        hidden = {str(r[0]) for r in self._q(
            "SELECT card_id FROM spine.cards WHERE tenant_id = %s AND implicated_refs IS NOT NULL", (T_MAIN,))}
        self.assertEqual(len(hidden), HIDDEN)
        before = self._q("SELECT clock_timestamp()")[0][0]
        pages = self._walk()
        self.assertEqual({p["clocks_page"]["total"] for p in pages}, {CLOCKS - HIDDEN})
        self.assertEqual({len(p["clocks"]) for p in pages[:-1]}, {100})
        self.assertFalse(hidden & {c["card_id"] for p in pages for c in p["clocks"]})
        sealed = self._q(
            "SELECT payload->'subjects' FROM spine.event_staging WHERE tenant_id = %s AND created_at > %s "
            "AND literal = 'access.member_view' ORDER BY created_at", (T_MAIN, before))
        self.assertEqual([s[0] for s in sealed], [
            {"card": sorted(c["card_id"] for c in p["clocks"]),
             "report": sorted(c["report_id"] for c in p["clocks"])} for p in pages])

    def test_a_pause_and_a_resume_between_two_pages_lose_no_clock(self):
        acted = {}

        def between(n, page):
            if n == 1:
                acted["clock"] = page["clocks"][40]["clock_id"]
                r = self.client.post(f"{URL}/clocks/{acted['clock']}/pause", json={"cause": "hold", "reason": "Review"})
                self.assertEqual(r.status_code, 200, r.text)
                again = next(c for c in self._page()["clocks"] if c["clock_id"] == acted["clock"])
                self.assertEqual((again["state"], len(again["open_pauses"])), ("paused", 1))
            if n == 2:
                r = self.client.post(f"{URL}/clocks/{acted['clock']}/resume", json={"reason": "Review ended"})
                self.assertEqual(r.status_code, 200, r.text)
                kept = self._page(keep=acted["clock"])["clocks_page"]["kept"]
                self.assertEqual((kept["clock_id"], kept["state"]), (acted["clock"], "running"))

        walked = [c["clock_id"] for p in self._walk(between) for c in p["clocks"]]
        self.assertEqual(len(set(walked)), CLOCKS)
        self.assertEqual([i for i in set(walked) if walked.count(i) > 1], [acted["clock"]],
                         "the resumed clock is met again at its new place, and no other")

    def test_a_clock_read_that_fails_in_the_database_leaves_the_rest_and_the_record(self):
        r = self.client.post(f"{URL}/legal-holds", json={"scope": {"kind": "tenant"}, "reason": "Fictional matter"})
        self.assertEqual(r.status_code, 200, r.text)
        before = self._q("SELECT clock_timestamp()")[0][0]

        def fail(conn, **_asked):
            with conn.transaction():
                conn.execute("SELECT 1 / 0")

        with mock.patch.object(retention, "page_retention_clocks", fail):
            body = self._page()
        self.assertFalse(body["clocks_page"]["readable"])
        self.assertIn(r.json()["hold_id"], {h["hold_id"] for h in body["legal_holds"]})
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.event_staging WHERE created_at > %s "
            "AND literal = 'access.member_view'", (before,))[0][0], 1)


if __name__ == "__main__":
    unittest.main()
