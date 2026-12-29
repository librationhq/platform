"""Pages of retention clocks on real PostgreSQL, as `spine_app` with row security.

`test_retention_clock_pages` asks the route the same questions against a stand-in; this
one asks what only the database can answer: that the order of the rows is the order of
the cursor, that row security and the W6-3 filter hold on a page, that a pause or a
resume between two pages loses no clock, that the time zone of the session loses none, and
that a clock read that fails in the database leaves the transaction whole for the holds and
the access record.

Fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import os
import pathlib
import sys
import threading
import time
import unittest
from unittest import mock
from urllib.parse import quote

from fastapi.testclient import TestClient
import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import access, retention  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import session as session_mod  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T_MAIN = "00000000-0000-4000-8000-000000003917"
T_OTHER = "00000000-0000-4000-8000-000000003918"
CLOCKS, HIDDEN, OTHER_CLOCKS = 2_050, 60, 102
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
                    (HIDDEN if tid == T_MAIN else 0, CLOCKS if tid == T_MAIN else OTHER_CLOCKS))
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, card_id, implicated_refs) "
                    "SELECT %s, card_id, CASE WHEN hidden THEN ARRAY['dean-pages'] END FROM seed", (tid,))
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, report_id, card_id, source_channel, "
                    "verification_tier, content_text, provenance, intake_priority, shield_level) "
                    "SELECT %s, report_id, card_id, 'member_web', 'unverified', 'A fictional light is out.', "
                    "'{}', 'normal', CASE WHEN hidden THEN 'elevated' ELSE 'default' END FROM seed", (tid,))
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

    def _sit(self, handle: str, tid: str = T_MAIN):
        os.environ["SPINE_TENANT_ID"] = tid
        app_mod.app.dependency_overrides[session_mod.require_operator] = (
            lambda: session_mod.WitnessedOperator(
                operator_id=self.seat_ids[tid, handle], handle=handle,
                display_name=f"{handle} (fictional)", tenant_id=tid, campus="Fictional campus"))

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

    def test_clocks_of_one_instant_are_all_shown_whatever_the_time_zone_of_the_session(self):
        """The first page ends between them, in the hour that comes twice in New York. The driver gives the
        times in the zone of the session, and Python calls none of that hour equal to its instant in UTC."""
        self._sit("shield-pages", T_OTHER)
        self.admin.execute(
            "UPDATE spine.retention_clocks k SET expires_at = timestamptz '2027-11-07 05:30+00' "
            "+ least(s.n, 100) * interval '1 microsecond' FROM (SELECT clock_id, row_number() OVER (ORDER BY clock_id) n "
            "FROM spine.retention_clocks WHERE tenant_id = %s) s WHERE k.clock_id = s.clock_id", (T_OTHER,))
        dsn, shown = os.environ["SPINE_DATABASE_URL"], {}
        for zone in ("UTC", "Asia/Kolkata", "America/New_York"):
            os.environ["SPINE_DATABASE_URL"] = f"{dsn}?options=-c%20timezone%3D{zone}"
            pages = self._walk()
            clocks = [c for p in pages for c in p["clocks"]]
            self.assertEqual({p["clocks_page"]["total"] for p in pages}, {OTHER_CLOCKS})
            self.assertEqual(clocks[0]["expires_at"][10:16],
                             {"UTC": "T05:30", "Asia/Kolkata": "T11:00", "America/New_York": "T01:30"}[zone])
            shown[zone] = len({c["clock_id"] for c in clocks})
        self.assertEqual(shown, dict.fromkeys(shown, OTHER_CLOCKS))

    def test_a_look_and_a_writer_on_a_card_it_does_not_show_never_wait_for_each_other(self):
        """`route_card` takes its card FOR UPDATE. A look held a share lock on every card of the campus,
        so one slow writer stopped the screen, and the waiting screen stopped every other writer."""
        os.environ["SPINE_DATABASE_URL"] += "?options=-c%20lock_timeout%3D5s"      # fail, do not hang
        last = self._q(
            "SELECT r.card_id FROM spine.retention_clocks k JOIN spine.reports r ON k.subject_ref = 'report:' || r.report_id "
            "WHERE k.tenant_id = %s ORDER BY k.expires_at DESC LIMIT 1", (T_MAIN,))[0][0]
        free, seal = [], access.seal

        def count_then_seal(*args, **kwargs):
            for table in ("cards", "reports"):
                free.append(self._q(f"SELECT count(*) FROM (SELECT 1 FROM spine.{table} WHERE tenant_id = %s "
                                    "FOR UPDATE SKIP LOCKED) f", (T_MAIN,))[0][0])
            return seal(*args, **kwargs)

        with psycopg.connect(db_util.DSN) as writer:
            writer.execute("SELECT 1 FROM spine.cards WHERE card_id = %s FOR UPDATE", (last,))
            with mock.patch.object(access, "seal", count_then_seal):
                page = self._page()
            writer.rollback()
        self.assertTrue(page["clocks_page"]["readable"])
        self.assertEqual(free, [CLOCKS - 100 - 1, CLOCKS - 100], "only the cards and reports of the page are held")

    def _await_blocked_by(self, writer, look):
        """Until the look in the other thread waits for `writer`; it may not end before."""
        deadline = time.monotonic() + 60
        while not self._q(
                "SELECT 1 FROM pg_stat_activity WHERE usename = 'spine_app' AND %s = ANY(pg_blocking_pids(pid))",
                (writer.info.backend_pid,)):
            self.assertTrue(look.is_alive(), "the look ended without waiting for the writer")
            self.assertLess(time.monotonic(), deadline, "the look neither ended nor waited")
            time.sleep(0.05)

    def test_a_card_elevated_while_the_page_is_read_is_not_shown_and_the_new_cut_keeps_no_old_lock(self):
        """The look waits for an elevation under way, then cuts the page anew. While it waits for the card that
        came onto the page, it holds no report and no later card: cards, then reports, or two could deadlock."""
        self._sit("dean-pages", T_OTHER)
        first = self._page()
        elevated = first["clocks"][2]["card_id"]
        arrives = self._page(first["clocks_page"]["next_after"])["clocks"][0]["card_id"]
        out = []
        look = threading.Thread(target=lambda: out.append(self._page()))
        campus = {"options": f"-c app.tenant_id={T_OTHER}"}
        with psycopg.connect(db_util.DSN, **campus) as other, psycopg.connect(db_util.DSN, **campus) as writer:
            other.execute("SELECT 1 FROM spine.cards WHERE card_id = %s FOR UPDATE", (arrives,))
            writer.execute("UPDATE spine.cards SET implicated_refs = ARRAY['dean-pages'] WHERE card_id = %s", (elevated,))
            writer.execute("UPDATE spine.reports SET shield_level = 'elevated' WHERE card_id = %s", (elevated,))
            look.start()
            self._await_blocked_by(writer, look)
            writer.commit()
            self._await_blocked_by(other, look)
            reports = other.execute(
                "SELECT 1 FROM spine.reports WHERE tenant_id = %s FOR UPDATE SKIP LOCKED", (T_OTHER,)).fetchall()
            later = other.execute(
                "SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id > %s FOR UPDATE SKIP LOCKED",
                (T_OTHER, arrives)).fetchall()
            all_later = other.execute(
                "SELECT count(*) FROM spine.cards WHERE tenant_id = %s AND card_id > %s", (T_OTHER, arrives)).fetchone()[0]
        look.join(60)
        self.assertEqual((len(reports), len(later)), (OTHER_CLOCKS, all_later))
        shown = [c["card_id"] for c in out[0]["clocks"]]
        self.assertEqual((len(shown), out[0]["clocks_page"]["total"]), (100, OTHER_CLOCKS - 1))
        self.assertIn(arrives, shown)
        self.assertNotIn(elevated, shown)

    def test_a_clock_read_that_fails_in_the_database_leaves_the_rest_and_the_record(self):
        held = {"kind": "card", "card_id": self._page()["clocks"][0]["card_id"]}
        r = self.client.post(f"{URL}/legal-holds", json={"scope": held, "reason": "Fictional matter"})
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
        # The record of every later look names the card of a hold that still stands.
        lifted = self.client.post(f"{URL}/legal-holds/{r.json()['hold_id']}/lift", json={"reason": "Matter ended"})
        self.assertEqual(lifted.status_code, 200, lifted.text)


if __name__ == "__main__":
    unittest.main()
