"""THE APPEAL'S TWO CLOCKS — each failure mode named before its code
(`packages/spine/appeal_clock.py`; the campaign's decision record
STREAMS/QUESTIONS/Q-005-SUBSTITUTE-1.md, D1-D11).

**THE END-TO-END VERDICT** is `test_e2e_*`: a fictional campus whose roster is
set through `PUT /api/console/oncall/roster`, an un-anchored appeal through
the real report door after hours, then one real worker beat on the real
clock over a fake wire: one pickup page, delivered and sealed. The timed
witnesses below call the organ directly with its witness-only instant `at`,
because 0112 makes an appeal's `created_at` immutable and no witness may
backdate it; each names the failure mode it exists for:

  P1  an unpicked appeal in business hours is paged early, late or twice
      (minute 14: none; minute 15: one; minute 40: still one);
  P2  after hours the appeal waits for daylight (`at_once`: the first sweep
      pages), or `next_opening` is ignored (none after hours; none at
      opening + 14; one a microsecond past opening + 15);
  P3  an answer does not stop the pickup clock, or a console read does;
  P4  an acknowledged pickup page is escalated stale, or paged again;
  P5  a danger appeal the handoff cannot page is never paged, or paged
      twice; one the handoff pages is paged a second time by this lane;
      three more shapes (a live hold, a hold a named seat released, a
      campus that is not fictional) are each driven through a full beat;
  O1-O12  one danger appeal has more than one page after any beat, or none at
      the end, in some ordering of her render, the beats and a named seat's
      act, or a shape the handoff cannot take is left to it; each runs the
      real doors and real beats (a card's birth is the one thing moved), and
      its docstring says which door, or that no door reaches the shape;
  O13 a governed seam is in the beat and the attempt is accepted or refused,
      and her danger appeal is paged by neither lane or by both, or before
      the episode's first deadline; a named seat's act after the attempt
      leaves it unpaged;
  P6  an appeal shape escapes the clocks (anchored, un-anchored, joined,
      drained), a drained appeal's clock runs from the drain, or a collapse
      resets the origin;
  A1  an answer at 23h59m does not stop the answer clock; none at 24h01m
      leaves the appeal with its first holder, unsealed and unpaged;
  A2  a missing or inactive backup is routed to anyway; an appeal no seat
      held at receipt is not routed to the backup at step 2, or her
      receipt says a named human holds it before one does;
  A3  an overdue appeal is not counted, not re-paged once per period, or
      paged every sweep; the machine answers it; an answer does not stop it;
  A4  two workers step one appeal twice, or step an answered one;
  W1  step 2 routes to a backup a later roster revision replaced;
  W2  a campus with no window waits the business-hours clock;
  W3  a drained appeal's answer clock runs from the drain;
  W4  an answer committed inside the sweep is stepped anyway, or stops it;
  W5  an inactive backup is paged for an overdue period;
  W6  a campus with no window under `next_opening` raises on a scan it has no
      window for, and neither clock runs;
  L1  another campus's seat is paged, or the tenant guard is skipped;
  L2  an appeal opens an escalation task or touches `stale_pending`
      (checked once each test is done, for every appeal it opened);
  L3  a page or seal carries her words or a reporter ref; the organ returns
      a ref;
  L4  her receipt's rendered bytes change when the clock acts;
  L5  the holder history cannot be read from `spine.events` alone.

Construction: each test mints its own fictional campus (`_campus`) with two
seats, an on-call contact and a roster row pair, so no test's sweep reads
another's appeals; the door-driven tests use the seeded fictional campus,
or point the API at a minted one (`SPINE_TENANT_ID`).
Surfaces read: `spine.appeals`, `spine.pages`, `spine.event_staging`,
`spine.events`, the organ's return, the console's routes and her receipt's
page. First assertion expected to fail before the build: every timed test
imports the organ and errors at B (ImportError); the end-to-end test fails
by assertion (no `appeal_pickup` page; no `appeal_clock` in the beat);
the three shapes driven through a full beat are expected to error on the
beat's missing `appeal_clock` entry (not run before the build this round).

Every campus, seat, endpoint and identity here is fictional.
"""
import itertools
import json
import os
import pathlib
import sys
import threading
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock
from urllib.parse import urlencode

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import appeal  # noqa: E402
from packages.spine.paging import sweep_pages  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_governed_handoff import (  # noqa: E402
    CUTC_DESK, cutc_fake, cutc_on, cutc_ratify, cutc_until)
from packages.spine.tests.test_page_delivery import FakeWire  # noqa: E402

T1 = db_util.TENANT
SEAT, ONCALL, BACKUP, PW = "dean-rivera", "ops-lead", "r-okafor", \
    "meridian-sandbox"
AFTER_HOURS = lambda now: "after_hours"        # noqa: E731
BUSINESS_HOURS = lambda now: "business_hours"  # noqa: E731
DANGER = "There is smoke and someone is trapped in the Loop Annex elevator."
DANGER_TOO = "Fire on the Clock Hall stairs and a person cannot get out."
QUIET = "The Clock Hall north lights are out."
_N = itertools.count(1)


def _prov(time=None):
    return {"source": "member_web", "chain": "direct",
            "time": (time or datetime.now(timezone.utc)).isoformat()}


class AppealClock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        # the seeded campus's roster, through the real route (PG-1): it
        # points the on-call contact at the primary
        r = cls.client.post("/api/console/session/login",
                            json={"handle": SEAT, "password": PW})
        assert r.status_code == 200, r.text
        r = cls.client.put("/api/console/oncall/roster",
                           json={"primary_ref": ONCALL,
                                 "primary_endpoint": "+15550173",
                                 "backup_ref": BACKUP,
                                 "backup_endpoint": "+15550174"})
        assert r.status_code == 200, r.text
        cls.client.cookies.clear()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
        self.client.cookies.clear()
        from packages.spine.intake import damper
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    # ── fixtures ─────────────────────────────────────────────────────────
    def _on(self, tenant, conn=None):
        (conn or self.conn).execute(
            "SELECT set_config('app.tenant_id', %s, false)", (tenant,))

    def _q(self, sql, *params, tenant=T1):
        self._on(tenant)
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _campus(self, *, backup=True, backup_active=True, contact=True):
        """A fresh fictional campus: two seats, the on-call contact on the
        primary, and roster revision 1 (primary, and backup if asked)."""
        n = next(_N)
        tenant = f"00000000-0000-4000-8000-00000000c{n:03d}"
        primary, second = f"c{n}-primary", f"c{n}-backup"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, %s, %s, true)",
                        (tenant, f"clock-{n}", f"Clock {n} College"))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant,))
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                        "display_name, password_hash) VALUES "
                        "(%s, %s, 'Clock Primary', crypt(%s, gen_salt('bf'))),"
                        " (%s, %s, 'Clock Backup', crypt(%s, gen_salt('bf')))",
                        (tenant, primary, PW, tenant, second, PW))
            if not backup_active:
                cur.execute("UPDATE spine.operators SET active = false "
                            "WHERE tenant_id = %s AND handle = %s",
                            (tenant, second))
            if contact:
                cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                            "contact_ref) VALUES (%s, %s)", (tenant, primary))
            cur.execute("INSERT INTO spine.oncall_roster (tenant_id, "
                        "revision, slot, seat_ref, endpoint, set_by) VALUES "
                        "(%s, 1, 'primary', %s, '+15550175', 'fixture')",
                        (tenant, primary))
            if backup:
                cur.execute("INSERT INTO spine.oncall_roster (tenant_id, "
                            "revision, slot, seat_ref, endpoint, set_by) "
                            "VALUES (%s, 1, 'backup', %s, '+15550176', "
                            "'fixture')", (tenant, second))
        return tenant, primary, second

    def _open(self, tenant, words="Nobody told me the Clock Hall lift was "
              "out.", by="sam@example.edu", **kw):
        self._on(tenant)
        kw.setdefault("provenance", _prov())
        opened = appeal.open_appeal(self.conn, tenant_id=tenant, by=by,
                                    words=words, where=kw.pop("where",
                                    "Clock Hall"), when=kw.pop("when",
                                    "Monday"), **kw)
        self._law(tenant, opened["appeal_id"])
        return opened

    def _law(self, tenant, appeal_id):
        """L2 in every scenario: called for each appeal a test opens (by
        `_open`, and by the door-driven and drained paths), it registers
        `_untouched` on that appeal's card, checked once the test is done."""
        def check():
            [(card,)] = self._q("SELECT card_id FROM spine.appeals WHERE "
                                "tenant_id = %s AND appeal_id = %s", tenant,
                                appeal_id, tenant=tenant)
            self._untouched(tenant, card)
        self.addCleanup(check)

    def _origin(self, tenant, appeal_id):
        """The clock's origin as D1 defines it, read from the records: the
        earlier of the appeal's `created_at` and the `provenance.time` on
        its own staged `appeal.opened`. `_prov` stamps that time from this
        process's clock, not the database's, so a witness placed against
        `created_at` alone sits off the organ's origin by their skew."""
        [(created,)] = self._q("SELECT created_at FROM spine.appeals WHERE "
                               "tenant_id = %s AND appeal_id = %s", tenant,
                               appeal_id, tenant=tenant)
        stamps = [datetime.fromisoformat(p["provenance"]["time"])
                  for (p,) in self._q(
                      "SELECT payload FROM spine.event_staging WHERE "
                      "tenant_id = %s AND literal = 'appeal.opened' AND "
                      "payload->>'appeal_id' = %s", tenant, appeal_id,
                      tenant=tenant) if "provenance" in p]
        return min([created, *stamps])

    def _sweep(self, tenant, at, window=BUSINESS_HOURS, now=None,
               conn=None):
        from packages.spine import appeal_clock
        self._on(tenant, conn)
        return appeal_clock.sweep(conn or self.conn, tenant_id=tenant,
                                  window_at=window,
                                  now=now or datetime.now(timezone.utc),
                                  at=at)

    def _sent(self, tenant, appeal_id, kind=None):
        """Every `page.sent` this lane wrote for the appeal."""
        rows = self._q(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'page.sent' AND payload->>'appeal_id' = %s "
            "ORDER BY created_at, staging_id", tenant, appeal_id,
            tenant=tenant)
        return [p for (p,) in rows if kind is None
                or p["subject_kind"] == kind]

    def _routed(self, tenant, appeal_id):
        return [p for (p,) in self._q(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'appeal.routed' AND payload->>'appeal_id' = %s "
            "AND payload ? 'step' ORDER BY created_at", tenant, appeal_id,
            tenant=tenant)]

    def _untouched(self, tenant, card_id):
        """L2: no escalation task and no stale_pending, ever."""
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.escalation_tasks WHERE tenant_id = "
            "%s AND card_id = %s", tenant, card_id, tenant=tenant),
            [(0,)], "an appeal opened an escalation task")
        self.assertEqual(self._q(
            "SELECT stale_pending FROM spine.cards WHERE tenant_id = %s "
            "AND card_id = %s", tenant, card_id, tenant=tenant),
            [(False,)], "an appeal touched stale_pending")

    def _as(self, tenant, handle):
        os.environ["SPINE_TENANT_ID"] = tenant
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _policy(self, key, value):
        """Set a send_policy row and restore it after. `policy_key` is the
        table's primary key, so the row is updated in place
        (`test_campus_window`'s idiom); each call bumps its version twice,
        disclosed."""
        def put(v):
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.send_policy SET value = %s, "
                    "version = version + 1 WHERE policy_key = %s "
                    "RETURNING version", (json.dumps(v), key))
                self.assertEqual(cur.rowcount, 1)
        old = self._q("SELECT value FROM spine.send_policy WHERE policy_key "
                      "= %s", key)[0][0]
        put(value)
        self.addCleanup(put, old)

    # ── P1 · business hours ─────────────────────────────────────────────
    def test_p1_BUSINESS_HOURS_pages_at_minute_15_and_not_14(self):
        t, primary, _ = self._campus()
        a = self._open(t)["appeal_id"]
        o = self._origin(t, a)
        self._sweep(t, o + timedelta(minutes=14))
        self.assertEqual(self._sent(t, a, "appeal_pickup"), [],
                         "paged before the pickup clock ran out")
        out = self._sweep(t, o + timedelta(minutes=15))
        self.assertEqual(out["pickup_pages"], 1, out)
        self._sweep(t, o + timedelta(minutes=40))
        [page] = self._sent(t, a, "appeal_pickup")
        self.assertEqual((page["contact"], page["class"], page["clock"]),
                         (primary, "ordinary", "appeal_pickup"))

    # ── P2 · after hours ────────────────────────────────────────────────
    def test_p2_AFTER_HOURS_pages_on_the_first_sweep(self):
        t, _, _ = self._campus()
        a = self._open(t)["appeal_id"]
        out = self._sweep(t, self._origin(t, a) + timedelta(minutes=1),
                          window=AFTER_HOURS)
        self.assertEqual(out["pickup_pages"], 1, out)
        self.assertEqual(len(self._sent(t, a, "appeal_pickup")), 1)

    def test_p2_NEXT_OPENING_defers_the_pickup_to_the_window(self):
        self._policy("appeal_after_hours_pickup", {"rule": "next_opening"})
        t, _, _ = self._campus()
        a = self._open(t)["appeal_id"]
        o = self._origin(t, a)
        opening = (o + timedelta(hours=1)).replace(second=0, microsecond=0)

        def window(moment):
            return "business_hours" if moment >= opening else "after_hours"
        self._sweep(t, o + timedelta(minutes=30), window,
                    now=opening - timedelta(minutes=30))
        self.assertEqual(self._sent(t, a), [], "paged after hours under "
                         "next_opening")
        at = opening + timedelta(minutes=14)
        self._sweep(t, at, window, now=at)
        self.assertEqual(self._sent(t, a), [], "paged before opening + 15")
        # one microsecond past the bound: the organ subtracts two float
        # second counts (age, then opening - origin), so at exactly
        # opening + 15 about a quarter of random origins land a hair
        # under 900 s
        at = opening + timedelta(minutes=15, microseconds=1)
        self._sweep(t, at, window, now=at)
        self.assertEqual(len(self._sent(t, a, "appeal_pickup")), 1)

    def test_p2_NEXT_OPENING_an_appeal_after_the_OPENING_keeps_its_clock(self):
        """Failure mode: under `next_opening`, an appeal opened after the
        window opened has its clock counted from the opening, so it pages
        early. Construction: a window open since an hour before her appeal,
        the organ at her origin + 14 and + 15 minutes. Surfaces: her pickup
        pages. Red under the `opening > origin` term removed."""
        self._policy("appeal_after_hours_pickup", {"rule": "next_opening"})
        t, _, _ = self._campus()
        a = self._open(t)["appeal_id"]
        o = self._origin(t, a)
        opening = (o - timedelta(hours=1)).replace(second=0, microsecond=0)

        def window(moment):
            return "business_hours" if moment >= opening else "after_hours"
        at = o + timedelta(minutes=14)
        self._sweep(t, at, window, now=at)
        self.assertEqual(self._sent(t, a), [], "paged before her own 15")
        at = o + timedelta(minutes=15)
        self._sweep(t, at, window, now=at)
        self.assertEqual(len(self._sent(t, a, "appeal_pickup")), 1)

    # ── P3 · what stops it, and what does not ───────────────────────────
    def test_p3_an_ANSWER_stops_the_pickup_clock(self):
        t, primary, _ = self._campus()
        a = self._open(t)["appeal_id"]
        self._as(t, primary)
        r = self.client.post(f"/api/console/appeals/{a}/answer",
                             json={"outcome": "covered",
                                   "reason": "The notice log shows it."})
        self.assertEqual(r.status_code, 200, r.text)
        self._sweep(t, self._origin(t, a) + timedelta(minutes=15))
        self.assertEqual(self._sent(t, a), [], "an answered appeal paged")

    def test_p3_a_CONSOLE_READ_does_not_stop_it(self):
        t, primary, _ = self._campus()
        a = self._open(t)["appeal_id"]
        self._as(t, primary)
        r = self.client.get("/api/console/appeals")
        self.assertIn(a, r.text)
        self._sweep(t, self._origin(t, a) + timedelta(minutes=15))
        self.assertEqual(len(self._sent(t, a, "appeal_pickup")), 1)

    # ── P4 · an acknowledged page ───────────────────────────────────────
    def test_p4_an_ACKNOWLEDGED_pickup_page_is_not_escalated_or_repaged(self):
        t, primary, _ = self._campus()
        a = self._open(t)["appeal_id"]
        b = self._open(t, by="lee@example.edu", words="Nobody told me the "
                       "Clock Annex doors were locked.")["appeal_id"]
        self._sweep(t, self._origin(t, b) + timedelta(minutes=15))
        [pa] = self._sent(t, a, "appeal_pickup")
        [pb] = self._sent(t, b, "appeal_pickup")
        self._as(t, primary)
        r = self.client.post(
            f"/api/console/pages/{pa['page_id']}/acknowledge", json={})
        self.assertEqual(r.status_code, 200, r.text)
        # both deadlines run out (a page row's deadline is mutable; the
        # appeal's created_at is not, and is never touched)
        self._q("UPDATE spine.pages SET ack_deadline = now() - interval "
                "'1 minute' WHERE tenant_id = %s AND page_id IN (%s, %s) "
                "RETURNING page_id", t, pa["page_id"], pb["page_id"],
                tenant=t)
        self._on(t)
        sweep_pages(self.conn, tenant_id=t, window_at=AFTER_HOURS)
        stale = {p["page_id"] for (p,) in self._q(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'page.stale_escalated'", t, tenant=t)}
        self.assertEqual(stale, {pb["page_id"]},
                         "the acknowledged page was escalated stale, or the "
                         "unacknowledged one was not")
        self._sweep(t, self._origin(t, b) + timedelta(minutes=50))
        self.assertEqual(len(self._sent(t, a, "appeal_pickup")), 1)

    # ── P5 · danger ─────────────────────────────────────────────────────
    def _closed_report(self, tenant):
        from packages.spine.intake import damper
        self._on(tenant)
        r = damper.submit_report(
            self.conn, tenant_id=tenant, source_channel="member_web",
            reporter_ref="ria@example.edu", verification_tier="unverified",
            content_text="The Clock Hall east lights are out.",
            provenance=_prov())
        self.assertEqual(r["disposition"], "admitted", r)
        card = self._q("SELECT card_id::text FROM spine.reports WHERE "
                       "tenant_id = %s AND report_id = %s", tenant,
                       r["report_id"], tenant=tenant)[0][0]
        self._q("UPDATE spine.cards SET base = 'closed_not_campus' WHERE "
                "tenant_id = %s AND card_id = %s RETURNING card_id", tenant,
                card, tenant=tenant)
        return r["report_id"], card

    def test_p5_DANGER_on_a_TERMINAL_card_pages_at_once_at_2am_and_2pm(self):
        for hour, window in ((2, AFTER_HOURS), (14, BUSINESS_HOURS)):
            t, _, _ = self._campus()
            report_id, card = self._closed_report(t)
            a = self._open(t, words=DANGER, by=None,
                           report_id=report_id)["appeal_id"]
            now = datetime(2026, 10, 28, hour, 0, tzinfo=timezone.utc)
            o = self._origin(t, a)
            out = self._sweep(t, o + timedelta(seconds=30), window, now=now)
            self.assertEqual(out["danger_pages"], 1, (hour, out))
            self._sweep(t, o + timedelta(minutes=20), window, now=now)
            [page] = self._sent(t, a, "appeal_pickup")
            self.assertEqual(page["class"], "danger")
            self.assertEqual(self._q(
                "SELECT count(*) FROM spine.pages WHERE tenant_id = %s AND "
                "card_id = %s", t, card, tenant=t), [(1,)], hour)
            self._untouched(t, card)

    def test_p5_DANGER_unanchored_is_paged_by_the_HANDOFF_and_not_again(self):
        from packages.spine import worker
        t, _, _ = self._campus()
        opened = self._open(t, words=DANGER, by="kai@example.edu")
        self._on(t)
        out = worker.beat(self.conn, tenant_id=t, adapter=FakeWire(),
                          window_at=AFTER_HOURS)
        self.assertEqual(out["appeal_clock"]["danger_pages"], 0, out)
        self.assertEqual(self._q(
            "SELECT subject_kind FROM spine.pages WHERE tenant_id = %s AND "
            "card_id = %s", t, opened["card_id"], tenant=t),
            [("emergency_handoff",)],
            "the un-anchored danger appeal was not paged exactly once")
        self._sweep(t, self._origin(t, opened["appeal_id"])
                    + timedelta(minutes=20), AFTER_HOURS)
        self.assertEqual(self._sent(t, opened["appeal_id"], "appeal_pickup"),
                         [])

    def test_p5_the_SHAPES_measured_JOINED_and_LIVE_HOLD_danger(self):
        """Measured: a second person's same-words danger appeal joined to
        the first's card is not paged by the handoff for itself (one episode
        per card), so this lane pages it; an anchored danger appeal on a
        card whose hold is live (its report tripped the wire) engages nothing,
        and any episode on that card is the report's, so this lane pages
        it."""
        t, _, _ = self._campus()
        first = self._open(t, words=DANGER, by="kai@example.edu")
        joined = self._open(t, words=DANGER, by="noor@example.edu")
        self.assertEqual(joined["card_id"], first["card_id"])
        self.assertFalse(joined["collapsed"])
        from packages.spine import worker
        self._on(t)
        worker.beat(self.conn, tenant_id=t, adapter=FakeWire(),
                    window_at=AFTER_HOURS)
        self.assertEqual(self._sent(t, first["appeal_id"], "appeal_pickup"),
                         [])
        [page] = self._sent(t, joined["appeal_id"], "appeal_pickup")
        self.assertEqual(page["class"], "danger")
        # the live hold: a report whose own words tripped the wire
        from packages.spine.intake import damper
        self._on(t)
        r = damper.submit_report(
            self.conn, tenant_id=t, source_channel="member_web",
            reporter_ref="ria@example.edu", verification_tier="unverified",
            content_text="Smoke is pouring out of the Clock Hall boiler "
            "room and someone is trapped.", provenance=_prov())
        live = self._open(t, words=DANGER, by=None,
                          report_id=r["report_id"])
        self._sweep(t, self._origin(t, live["appeal_id"])
                    + timedelta(seconds=30), AFTER_HOURS)
        self.assertEqual(len(self._sent(t, live["appeal_id"],
                                        "appeal_pickup")), 1)

    def test_p5_the_SHAPES_measured_an_ANCHORED_appeal_that_ENGAGED(self):
        """Measured: an anchored danger appeal on a live card (overlay
        `none`, base not terminal) engages that card, and the card carries a
        web report and is `engaged`, which pass 1c takes once the card is past
        its clock, so the card is the handoff's. After a full beat on the
        young card no page of either kind is written; past the clock, one
        page, and it is the handoff's."""
        from packages.spine import worker
        from packages.spine.intake import damper
        t, _, _ = self._campus()
        self._on(t)
        r = damper.submit_report(
            self.conn, tenant_id=t, source_channel="member_web",
            reporter_ref="ria@example.edu", verification_tier="unverified",
            content_text="The Clock Hall north lights are out.",
            provenance=_prov())
        engaged = self._open(t, words=DANGER, by=None,
                             report_id=r["report_id"])
        self.assertEqual(self._q(
            "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND "
            "card_id = %s", t, engaged["card_id"], tenant=t), [("engaged",)])
        self._assert_young(t, engaged["card_id"])
        self._on(t)
        worker.beat(self.conn, tenant_id=t, adapter=FakeWire(),
                    window_at=AFTER_HOURS)
        self._assert_young(t, engaged["card_id"])
        self.assertEqual(self._q(
            "SELECT subject_kind FROM spine.pages WHERE tenant_id = %s AND "
            "card_id = %s", t, engaged["card_id"], tenant=t), [])
        self._age_card(t, engaged["card_id"])
        self._on(t)
        worker.beat(self.conn, tenant_id=t, adapter=FakeWire(),
                    window_at=AFTER_HOURS)
        self.assertEqual(self._q(
            "SELECT subject_kind FROM spine.pages WHERE tenant_id = %s AND "
            "card_id = %s", t, engaged["card_id"], tenant=t),
            [("emergency_handoff",)])
        self.assertEqual(self._sent(t, engaged["appeal_id"], "appeal_pickup"),
                         [])

    # ── P5 · the danger shapes, each through a full beat ────────────────
    def _beat(self, tenant):
        from packages.spine import worker
        self._on(tenant)
        return worker.beat(self.conn, tenant_id=tenant, adapter=FakeWire(),
                           window_at=AFTER_HOURS)

    def _pages_on(self, tenant, card_id, appeal_id):
        """Every page on the card, counted by subject kind, and the count
        of `appeal_pickup` pages whose subject is the appeal."""
        kinds = dict(self._q(
            "SELECT subject_kind, count(*) FROM spine.pages WHERE tenant_id "
            "= %s AND card_id = %s GROUP BY subject_kind", tenant, card_id,
            tenant=tenant))
        [(own,)] = self._q(
            "SELECT count(*) FROM spine.pages WHERE tenant_id = %s AND "
            "subject_kind = 'appeal_pickup' AND subject_id = %s", tenant,
            appeal_id, tenant=tenant)
        return kinds, own

    def _danger_report(self, tenant):
        from packages.spine.intake import damper
        self._on(tenant)
        r = damper.submit_report(
            self.conn, tenant_id=tenant, source_channel="member_web",
            reporter_ref="ria@example.edu", verification_tier="unverified",
            content_text="Smoke is pouring out of the Clock Hall boiler "
            "room and someone is trapped.", provenance=_prov())
        self.assertEqual(r["disposition"], "admitted", r)
        [(card,)] = self._q("SELECT card_id::text FROM spine.reports WHERE "
                            "tenant_id = %s AND report_id = %s", tenant,
                            r["report_id"], tenant=tenant)
        return r["report_id"], card

    def _overlay(self, tenant, card_id):
        [(overlay,)] = self._q("SELECT overlay FROM spine.cards WHERE "
                               "tenant_id = %s AND card_id = %s", tenant,
                               card_id, tenant=tenant)
        return overlay

    def test_p5_a_LIVE_HOLD_danger_appeal_is_paged_once_through_a_BEAT(self):
        """Failure mode: an anchored danger appeal on a card whose own
        report tripped the wire (the hold is live, so nothing engages
        again) is paged by neither lane, or by both. Construction: a
        danger report on a fresh fictional campus, the appeal anchored on
        it, then one full beat (the handoff first). Surfaces: the beat's
        return and errors, the card's pages by kind. Expected to fail
        before the build on the beat's missing `appeal_clock` entry."""
        t, _, _ = self._campus()
        report_id, card = self._danger_report(t)
        self.assertEqual(self._overlay(t, card), "engaged")
        live = self._open(t, words=DANGER, by=None, report_id=report_id)
        self.assertEqual(live["card_id"], card)
        out = self._beat(t)
        self.assertEqual(out["errors"], {}, out["errors"])
        self.assertEqual(out["appeal_clock"]["danger_pages"], 1,
                         out["appeal_clock"])
        self.assertEqual(self._pages_on(t, card, live["appeal_id"]),
                         ({"appeal_pickup": 1}, 1))
        [page] = self._sent(t, live["appeal_id"], "appeal_pickup")
        self.assertEqual(page["class"], "danger")

    def test_p5_a_danger_appeal_after_the_HOLD_RAN_is_paged_once(self):
        """Failure mode: an anchored danger appeal on a card whose hold a
        named seat already released is paged by neither lane, or by both.
        Construction: a danger report; its deflection rendered through
        the real route (`engaged` to `contact_attempted`); a named seat's
        `release.confirm_handoff` (to `handoff_confirmed`); then the
        appeal anchored on that report and one full beat. Surfaces: the
        beat's return and errors, the card's pages by kind. Expected to
        fail before the build on the beat's missing `appeal_clock`
        entry."""
        from packages.spine.triage.release import confirm_handoff
        t, primary, _ = self._campus()
        report_id, card = self._danger_report(t)
        os.environ["SPINE_TENANT_ID"] = t
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        r = self.client.post(f"/api/reports/{report_id}/deflection-rendered")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._overlay(t, card), "contact_attempted")
        self._on(t)
        confirm_handoff(self.conn, tenant_id=t, card_id=card,
                        actor_ref=primary, reason="Handed to the campus "
                        "police line by phone.")
        self.assertEqual(self._overlay(t, card), "handoff_confirmed")
        ran = self._open(t, words=DANGER, by=None, report_id=report_id)
        self.assertEqual(ran["card_id"], card)
        out = self._beat(t)
        self.assertEqual(out["errors"], {}, out["errors"])
        self.assertEqual(out["appeal_clock"]["danger_pages"], 1,
                         out["appeal_clock"])
        self.assertEqual(self._pages_on(t, card, ran["appeal_id"]),
                         ({"appeal_pickup": 1}, 1))
        [page] = self._sent(t, ran["appeal_id"], "appeal_pickup")
        self.assertEqual(page["class"], "danger")

    def test_p5_an_UNANCHORED_danger_appeal_off_the_FICTIONAL_campus(self):
        """Failure mode: an un-anchored danger appeal on a campus that is
        not fictional, where the handoff refuses to run, is left to the
        handoff and never paged. Construction: a fresh campus with its
        `synthetic` flag set false for the test and restored after
        (`test_appeals`' idiom), the appeal, then one full beat. Surfaces:
        the beat's errors (exactly the handoff's refusal, nothing from this
        organ), its return, the card's pages by kind. Expected to fail
        before the build on the beat's missing `appeal_clock` entry."""
        t, _, _ = self._campus()
        self._q("UPDATE spine.tenants SET synthetic = false WHERE "
                "tenant_id = %s RETURNING tenant_id", t, tenant=t)
        self.addCleanup(self._q, "UPDATE spine.tenants SET synthetic = true "
                        "WHERE tenant_id = %s RETURNING tenant_id", t,
                        tenant=t)
        opened = self._open(t, words=DANGER, by="kai@example.edu")
        out = self._beat(t)
        self.assertEqual(out["errors"], {
            "emergency_handoff": "HandoffRefused: This handoff unit serves "
                                 "the fictional enclosure only."})
        self.assertEqual(out["appeal_clock"]["danger_pages"], 1,
                         out["appeal_clock"])
        self.assertEqual(self._pages_on(t, opened["card_id"],
                                        opened["appeal_id"]),
                         ({"appeal_pickup": 1}, 1))
        [page] = self._sent(t, opened["appeal_id"], "appeal_pickup")
        self.assertEqual(page["class"], "danger")

    # ── P5 · one page per danger appeal, across every render ordering ───
    # Every witness below asserts the law after EVERY beat (`_beat_law`). The
    # reports, appeals and renders go through the real doors; only the card's
    # birth is moved, to the clock pass 1c reads (`_age_card`, the idiom of
    # `test_overlay_release`), since `created_at` on a card is not 0112's.
    def _door_report(self, tenant, words=QUIET):
        """A web report through the JSON door, on this campus: (report id,
        card id, her receipt)."""
        os.environ["SPINE_TENANT_ID"] = tenant
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={"content_text": words})
        self.assertEqual(r.status_code, 200, r.text)
        d = r.json()
        self.assertEqual(d["disposition"], "admitted", d)
        return d["report_id"], d["card_id"], d["receipt"]

    def _door_appeal(self, tenant, receipt, words=DANGER):
        """A contest through the JSON door, proved by her receipt."""
        r = self.client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": receipt}})
        self.assertEqual(r.status_code, 200, r.text)
        d = r.json()
        self.assertEqual(d["disposition"], "appealed", d)
        self._law(tenant, d["appeal_id"])
        return d["appeal_id"]

    def _render(self, report_id):
        r = self.client.post(f"/api/reports/{report_id}/deflection-rendered")
        self.assertEqual(r.status_code, 200, r.text)

    def _age_card(self, tenant, card):
        """Past pass 1c's clock: the card's birth, moved lawfully."""
        from packages.spine.triage.release import UNRENDERED_MINUTES
        self._q("UPDATE spine.cards SET created_at = now() - make_interval("
                "mins => %s) WHERE tenant_id = %s AND card_id = %s RETURNING "
                "card_id", UNRENDERED_MINUTES + 1, tenant, card,
                tenant=tenant)

    def _assert_young(self, tenant, card):
        """A slow host fails here loudly; it never greens by timing."""
        from packages.spine.triage.release import UNRENDERED_MINUTES
        [(young,)] = self._q(
            "SELECT clock_timestamp() - created_at < make_interval(mins => "
            "%s) FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            UNRENDERED_MINUTES, tenant, card, tenant=tenant)
        self.assertTrue(young, "the card aged past pass 1c's clock mid-test")

    def _beat_law(self, tenant, card, appeal_id, *, window=AFTER_HOURS,
                  episode_is_hers=True, adapter=None):
        """One full beat, then the law: no organ erred, and this danger
        appeal has at most one page. `episode_is_hers` says the card's
        `emergency_handoff` page is this appeal's (its own engagement put
        the card in discovery); where another hit did, only her own
        `appeal_pickup` counts. Returns (the beat, pages by kind)."""
        from packages.spine import worker
        self._on(tenant)
        out = worker.beat(self.conn, tenant_id=tenant,
                          adapter=FakeWire() if adapter is None else adapter,
                          window_at=window)
        self.assertEqual(out["errors"], {}, out["errors"])
        kinds, own = self._pages_on(tenant, card, appeal_id)
        count = own + (kinds.get("emergency_handoff", 0)
                       if episode_is_hers else 0)
        self.assertLessEqual(count, 1, (
            "a danger appeal was paged more than once", kinds, own))
        return out, kinds

    def test_o1_OLD_card_RENDER_then_beats_is_ONE_page_by_the_handoff(self):
        """Failure mode: an anchored danger appeal whose deflection rendered
        is paged by both lanes. Construction: a quiet web report on an aged
        card, the contest and the render through the JSON door, two beats.
        Surfaces: every beat's errors, the card's pages by kind. Expected
        to fail against the organ of round 3 on two pages at beat 2."""
        t, _, _ = self._campus()
        rid, card, receipt = self._door_report(t)
        self._age_card(t, card)
        a = self._door_appeal(t, receipt)
        self.assertEqual(self._overlay(t, card), "engaged")
        self._render(rid)
        self.assertEqual(self._overlay(t, card), "contact_attempted")
        for _ in range(2):
            self._beat_law(t, card, a)
        self.assertEqual(self._pages_on(t, card, a),
                         ({"emergency_handoff": 1}, 0))

    def test_o2_OLD_card_BEAT_then_render_is_ONE_page_by_pass_1c(self):
        """Failure mode: a beat falls between her contest and her render,
        and the two lanes both page. Construction: as O1, the render after
        the first beat, which pass 1c takes (it reads the report's card
        age). Surfaces: the first beat's discovery count, every beat's
        errors, the card's pages by kind. Expected to fail against the
        organ of round 3 at the first beat that shows both."""
        t, _, _ = self._campus()
        rid, card, receipt = self._door_report(t)
        self._age_card(t, card)
        a = self._door_appeal(t, receipt)
        out, _ = self._beat_law(t, card, a)
        self.assertEqual(out["emergency_handoff"]["discovered"], 1)
        self._render(rid)
        for _ in range(2):
            self._beat_law(t, card, a)
        self.assertEqual(self._pages_on(t, card, a),
                         ({"emergency_handoff": 1}, 0))

    def test_o3_OLD_card_NEVER_rendered_is_ONE_page_at_every_hour(self):
        """Failure mode: a page that never renders leaves the danger appeal
        with no page, or two; or the hour of day changes which. Construction:
        the O1 card with no render, once with a business-hours window and
        once after hours. Surfaces: every beat's errors, the card's pages by
        kind. Expected to fail against the organ of round 3 on two pages."""
        for window in (BUSINESS_HOURS, AFTER_HOURS):
            t, _, _ = self._campus()
            _, card, receipt = self._door_report(t)
            self._age_card(t, card)
            a = self._door_appeal(t, receipt)
            for _ in range(3):
                self._beat_law(t, card, a, window=window)
            self.assertEqual(self._pages_on(t, card, a),
                             ({"emergency_handoff": 1}, 0))

    def test_o4_YOUNG_card_NEVER_rendered_WAITS_then_ONE_page(self):
        """Failure mode: the young never-rendered card is paged early by
        this lane (and then again by the handoff), or never. Construction: a
        young card, the contest, one beat with no page of either kind (the
        handoff's own wait for her page, disclosed in the organ's docstring),
        then the card aged and two beats. Surfaces: the young guard at each
        young step, every beat's errors, pages by kind. Expected to fail
        against the organ of round 3 on a pickup page while young."""
        t, _, _ = self._campus()
        _, card, receipt = self._door_report(t)
        a = self._door_appeal(t, receipt)
        self._assert_young(t, card)
        _, kinds = self._beat_law(t, card, a)
        self._assert_young(t, card)
        self.assertEqual(kinds, {}, "paged while her page may still render")
        self._age_card(t, card)
        for _ in range(2):
            self._beat_law(t, card, a)
        self.assertEqual(self._pages_on(t, card, a),
                         ({"emergency_handoff": 1}, 0))

    def test_o5_YOUNG_card_BEAT_then_RENDER_is_ONE_page_by_pass_1(self):
        """Failure mode: her render arrives after a beat that left the young
        card alone, and both lanes page. Construction: a young card, the
        contest, a beat (no page), the render, two beats. Surfaces: the young
        guard at each young step, each beat's
        errors, the discovery count, pages by kind. Expected to fail against
        the organ of round 3 on a pickup page at the first beat."""
        t, _, _ = self._campus()
        rid, card, receipt = self._door_report(t)
        a = self._door_appeal(t, receipt)
        self._assert_young(t, card)
        _, kinds = self._beat_law(t, card, a)
        self.assertEqual(kinds, {})
        self._render(rid)
        self._assert_young(t, card)
        out, _ = self._beat_law(t, card, a)
        self.assertEqual(out["emergency_handoff"]["discovered"], 1)
        self._beat_law(t, card, a)
        self.assertEqual(self._pages_on(t, card, a),
                         ({"emergency_handoff": 1}, 0))

    def test_o6_the_RECEIPT_DOORS_contest_is_ONE_page_across_beats(self):
        """Failure mode: the contest from her link (which seals the render in
        its own request) is paged by both lanes. Construction: the real route
        `POST /r/{receipt}`, form-encoded, on an aged card, then three beats.
        Surfaces: the route's status, the overlay it leaves, every beat's
        errors, pages by kind. Expected to fail against the organ of round 3
        on two pages."""
        t, _, _ = self._campus()
        _, card, receipt = self._door_report(t)
        self._age_card(t, card)
        r = self.client.post(
            f"/r/{receipt}", content=urlencode({"why": DANGER}),
            headers={"content-type": "application/x-www-form-urlencoded"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._overlay(t, card), "contact_attempted")
        [(a,)] = self._q("SELECT appeal_id::text FROM spine.appeals WHERE "
                         "tenant_id = %s AND card_id = %s", t, card, tenant=t)
        self._law(t, a)
        for _ in range(3):
            self._beat_law(t, card, a)
        self.assertEqual(self._pages_on(t, card, a),
                         ({"emergency_handoff": 1}, 0))

    def test_o7_a_NAMED_SEAT_ends_the_hold_first_and_this_lane_pages(self):
        """Failure mode: a named seat's confirmation ends the hold before the
        handoff paged, so the handoff never will, and a deferral that reads
        only the appeal's shape leaves her danger appeal with no page. That
        act names the card, not the appeal, so it is not pickup. Construction:
        two legs on aged cards, each through the real render route and
        `release.confirm_handoff`: the confirmation before any beat; and
        after the beat that discovered the card and before the one that
        would page it. Surfaces: every beat's errors, pages by kind, the
        page's class. Against the organ of round 3 the first leg is green (it
        paged every anchored appeal) and the second fails on a pickup page at
        its first beat; the first leg's red is the row that drops the hold's
        liveness."""
        from packages.spine.triage.release import confirm_handoff
        for beat_first in (False, True):
            t, primary, _ = self._campus()
            rid, card, receipt = self._door_report(t)
            self._age_card(t, card)
            a = self._door_appeal(t, receipt)
            self._render(rid)
            if beat_first:
                out, kinds = self._beat_law(t, card, a)
                self.assertEqual(kinds, {}, "the handoff paged early: this "
                                 "leg no longer reaches the shape it names")
                self.assertEqual(out["emergency_handoff"]["discovered"], 1)
            self._on(t)
            confirm_handoff(self.conn, tenant_id=t, card_id=card,
                            actor_ref=primary, reason="Handed to the campus "
                            "police line by phone.")
            for _ in range(2):
                self._beat_law(t, card, a)
            self.assertEqual(self._pages_on(t, card, a),
                             ({"appeal_pickup": 1}, 1))
            [page] = self._sent(t, a, "appeal_pickup")
            self.assertEqual(page["class"], "danger")

    def test_o8_a_seat_confirms_AFTER_the_handoff_paged_no_second_page(self):
        """Failure mode: the hold ends after the handoff paged, and this lane
        takes the ended hold as an unpaged appeal. Construction: O1's card
        through its page, then a named seat's confirmation and a beat.
        Surfaces: every beat's errors, the overlay, pages by kind. Expected
        to fail against the organ of round 3 on two pages."""
        from packages.spine.triage.release import confirm_handoff
        t, primary, _ = self._campus()
        rid, card, receipt = self._door_report(t)
        self._age_card(t, card)
        a = self._door_appeal(t, receipt)
        self._render(rid)
        for _ in range(2):
            self._beat_law(t, card, a)
        self._on(t)
        confirm_handoff(self.conn, tenant_id=t, card_id=card,
                        actor_ref=primary, reason="Handed to the campus "
                        "police line by phone.")
        self.assertEqual(self._overlay(t, card), "handoff_confirmed")
        self._beat_law(t, card, a)
        self.assertEqual(self._pages_on(t, card, a),
                         ({"emergency_handoff": 1}, 0))

    def test_o9_a_HIT_that_is_NOT_her_own_keeps_her_page_in_this_lane(self):
        """Failure mode: the handoff's page for another hit on the card is
        taken for this appeal's. Construction: two legs through the JSON door
        on aged cards. A report whose own words tripped the wire, then a
        danger appeal: the episode is the report's, so this lane pages the
        appeal. O1's card, then a second danger appeal in other words (a hit
        steps the identity collapse aside): it engaged nothing, so this lane
        pages it, and the first still has none of this lane's. Surfaces:
        every beat's errors, pages by kind, each appeal's own pickup count.
        Expected to fail against the organ of round 3 on the second leg's
        first appeal (a pickup page beside the episode's)."""
        t, _, _ = self._campus()
        _, card, receipt = self._door_report(
            t, "Smoke is pouring out of the Clock Hall boiler room and "
            "someone is trapped.")
        self._age_card(t, card)
        self.assertEqual(self._overlay(t, card), "engaged")
        a = self._door_appeal(t, receipt)
        for _ in range(2):
            self._beat_law(t, card, a, episode_is_hers=False)
        self.assertEqual(self._pages_on(t, card, a),
                         ({"appeal_pickup": 1, "emergency_handoff": 1}, 1))
        t, _, _ = self._campus()
        rid, card, receipt = self._door_report(t)
        self._age_card(t, card)
        first = self._door_appeal(t, receipt)
        self._render(rid)
        for _ in range(2):
            self._beat_law(t, card, first)
        second = self._door_appeal(t, receipt, DANGER_TOO)
        self.assertNotEqual(second, first)
        for _ in range(2):
            self._beat_law(t, card, second, episode_is_hers=False)
        self.assertEqual(self._pages_on(t, card, second),
                         ({"appeal_pickup": 1, "emergency_handoff": 1}, 1))
        self.assertEqual(self._sent(t, first, "appeal_pickup"), [])

    def test_o10_a_card_NO_PASS_nominates_stays_this_lanes(self):
        """Failure mode: an anchored danger appeal engages a card whose report
        no pass can take (neither `member_web` nor all `member_sms`, passes 1b
        and 1c), so a deferral leaves it with no page. Construction: a report
        in each other channel 0004's CHECK names, written by the damper, and
        the appeal opened by the organ the door calls. No product route
        reaches this today, measured: `receipt_door.token`'s only callers are
        the web report's reply and the un-anchored appeal's, so no other
        channel's report has a receipt; the read keeps the lane all the same,
        for the channel that gains one. Surfaces: every beat's errors, pages
        by kind. Green against the organ of round 3, which pages every
        anchored appeal; its red is the row that drops the channel term."""
        from packages.spine.intake import damper
        for channel, tier in (("operator_console", "operator"),
                              ("coordinator_relay", "coordinator_relay"),
                              ("campus_email", "email_domain_verified"),
                              ("outage_page", "unverified"),
                              ("perception_self_report", "unverified")):
            t, _, _ = self._campus()
            self._on(t)
            r = damper.submit_report(
                self.conn, tenant_id=t, source_channel=channel,
                reporter_ref="ria@example.edu", verification_tier=tier,
                content_text=QUIET, provenance=_prov())
            self.assertEqual(r["disposition"], "admitted", r)
            opened = self._open(t, words=DANGER, by=None,
                                report_id=r["report_id"])
            card = opened["card_id"]
            self.assertEqual(self._overlay(t, card), "engaged", channel)
            self._age_card(t, card)
            for _ in range(2):
                self._beat_law(t, card, opened["appeal_id"])
            self.assertEqual(self._pages_on(t, card, opened["appeal_id"]),
                             ({"appeal_pickup": 1}, 1), channel)

    def test_o10b_an_ALL_TEXT_card_is_the_handoffs_by_pass_1b(self):
        """Failure mode: an anchored danger appeal engages a wholly texted
        card, which pass 1b takes at any age, and both lanes page.
        Construction: a `member_sms` report written by the damper, the appeal
        opened by the organ the door calls (a text gets no receipt today, so
        no door reaches this; the read keeps it right for the day one does).
        The organ swept alone first, since in a beat the handoff pages it
        before this organ reads. Surfaces: the lone sweep's pages, every
        beat's errors, pages by kind. Expected to fail against the organ of
        round 3 on two pages."""
        from packages.spine.intake import damper
        t, _, _ = self._campus()
        self._on(t)
        r = damper.submit_report(
            self.conn, tenant_id=t, source_channel="member_sms",
            reporter_ref="ria@example.edu", verification_tier="unverified",
            content_text=QUIET, provenance=_prov())
        self.assertEqual(r["disposition"], "admitted", r)
        opened = self._open(t, words=DANGER, by=None,
                            report_id=r["report_id"])
        card = opened["card_id"]
        self._sweep(t, self._origin(t, opened["appeal_id"])
                    + timedelta(seconds=30), AFTER_HOURS)
        self.assertEqual(self._sent(t, opened["appeal_id"], "appeal_pickup"),
                         [], "this lane paged a card pass 1b takes")
        for _ in range(3):
            self._beat_law(t, card, opened["appeal_id"])
        self.assertEqual(self._pages_on(t, card, opened["appeal_id"]),
                         ({"emergency_handoff": 1}, 0))

    def test_o11_the_ANSWER_clock_runs_on_a_DEFERRED_danger_appeal(self):
        """Failure mode: handing the danger page to the handoff also takes the
        appeal off the answer clock. Construction: O3's card through its page,
        then the organ at origin + 24h01m and + 48h01m. Surfaces: the organ's
        counts, the step's seal, the pages by kind, the appeal's holder.
        Expected to fail against the organ of round 3 on its pickup page."""
        t, _, second = self._campus()
        _, card, receipt = self._door_report(t)
        self._age_card(t, card)
        a = self._door_appeal(t, receipt)
        for _ in range(2):
            self._beat_law(t, card, a)
        o = self._origin(t, a)
        out = self._sweep(t, o + timedelta(hours=24, minutes=1))
        self.assertEqual((out["rerouted"], out["danger_pages"]), (1, 0), out)
        [seal] = self._routed(t, a)
        self.assertEqual((seal["step"], seal["to"]), (2, second))
        out = self._sweep(t, o + timedelta(hours=48, minutes=1))
        self.assertEqual((out["overdue"], out["danger_pages"]), (1, 0), out)
        self.assertEqual(len(self._sent(t, a, "appeal_answer")), 3)
        self.assertEqual(self._pages_on(t, card, a),
                         ({"appeal_answer": 3, "emergency_handoff": 1}, 0))

    def test_o12_a_QUEUED_anchored_danger_appeal_drained_is_ONE_page(self):
        """Failure mode: an anchored alarm past the web door's cap waits in
        the queue with no render (`submit_appeal`, the receipt door's `queued`
        skips it), then opens at the drain and is paged by both lanes or
        neither. Construction: the JSON door with the cap at zero (the reply
        says queued), the cap back, the real drain, the card aged, beats.
        Surfaces: the door's disposition, the overlay at the drain, every
        beat's errors, pages by kind. Expected to fail against the organ of
        round 3 on two pages."""
        from packages.spine.intake import damper
        t, _, _ = self._campus()
        _, card, receipt = self._door_report(t)
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            r = self.client.post("/api/reports", json={
                "content_text": DANGER, "appeal": {"receipt": receipt}})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "queued", r.text)
        self.assertEqual(self._overlay(t, card), "none")
        self._on(t)
        damper.drain_overflow(self.conn, tenant_id=t,
                              source_channel="member_web")
        self.assertEqual(self._overlay(t, card), "engaged")
        [(a,)] = self._q("SELECT appeal_id::text FROM spine.appeals WHERE "
                         "tenant_id = %s AND card_id = %s", t, card, tenant=t)
        self._law(t, a)
        self._age_card(t, card)
        for _ in range(3):
            self._beat_law(t, card, a)
        self.assertEqual(self._pages_on(t, card, a),
                         ({"emergency_handoff": 1}, 0))

    def _govern(self, tenant, *, refused=()):
        """This campus under a governed seam, as `test_governed_handoff`'s
        section C builds one: the seed's graph release and owner copied in,
        a `fake_auto` artifact ratified through the real route and folded,
        and the fake that goes in the beat's seam. Returns the fake."""
        from psycopg import sql
        for table in ("graph_releases", "graph_nodes", "graph_edges"):
            columns = [c for (c,) in self._q(
                "SELECT a.attname FROM pg_attribute a JOIN pg_class c ON "
                "c.oid = a.attrelid WHERE c.relnamespace = "
                "'spine'::regnamespace AND c.relname = %s AND a.attnum > 0 "
                "AND NOT a.attisdropped AND a.attgenerated = '' ORDER BY "
                "a.attnum", table)]
            quoted = {c: sql.Identifier(c).as_string(self.conn)
                      for c in columns}
            names = ",".join(quoted.values())
            picked = {c: "g." + quoted[c] for c in columns}
            picked["tenant_id"] = "%s::uuid"
            self.conn.execute(
                "INSERT INTO spine.{0} ({1}) SELECT {2} FROM spine.{0} g "
                "WHERE tenant_id = %s".format(
                    table, names, ",".join(picked.values())), (tenant, T1))
        self.conn.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash, active) SELECT %s, handle, display_name, "
            "password_hash, true FROM spine.operators WHERE tenant_id = %s "
            "AND handle = %s", (tenant, T1, SEAT))
        with cutc_on(self, tenant):
            cutc_ratify(self)
        self.client.cookies.clear()
        return cutc_fake(self, refused=refused)[1]

    def _attempts(self, tenant, card):
        """The card's handoff attempts, counted by outcome."""
        return dict(self._q(
            "SELECT a.outcome, count(*) FROM spine.emergency_handoff_attempts "
            "a JOIN spine.emergency_handoffs h ON h.tenant_id = a.tenant_id "
            "AND h.episode_id = a.episode_id WHERE h.tenant_id = %s AND "
            "h.card_id = %s GROUP BY a.outcome", tenant, card, tenant=tenant))

    def _assert_before_first_due(self, tenant, card):
        """A slow host fails here loudly; it never greens by timing."""
        [(early,)] = self._q(
            "SELECT clock_timestamp() < first_due_at FROM "
            "spine.emergency_handoffs WHERE tenant_id = %s AND card_id = %s",
            tenant, card, tenant=tenant)
        self.assertTrue(early, "the episode's first deadline passed mid-test")

    def test_o13_a_GOVERNED_seam_attempt_then_ONE_page(self):
        """Failure mode: a seam accepts the attempt, and the handoff then
        never pages what this lane left to it, so her danger appeal has no
        page; or both lanes page it; or a named seat's act after the attempt
        leaves it unpaged. Construction: three fictional campuses, each with
        a ratified artifact, a quiet web report, the contest and the render
        through the JSON door, and the fake in every beat's seam. The fake
        accepts on two and refuses on the third, and a named seat confirms
        on the second, before the episode's first deadline. Each waits on
        the database clock under a bound for that deadline (her render + 60
        seconds; no card's birth is moved), then beats. Surfaces: every
        beat's errors, attempts by outcome, the episode's page, pages by
        kind. Expected to fail with the deferral dropped on a pickup page at
        the first beat, and with no seam on the attempts' count."""
        from packages.spine.triage.release import confirm_handoff
        legs = []
        for leg, refused, outcome in (
                ("accepted", (), "accepted"),
                ("confirmed", (), "accepted"),
                ("refused", (CUTC_DESK["contact_ref"],), "refused")):
            t, primary, _ = self._campus()
            rid, card, receipt = self._door_report(t)
            fake = self._govern(t, refused=refused)
            a = self._door_appeal(t, receipt)
            self._render(rid)
            self.assertEqual(self._overlay(t, card), "contact_attempted")
            out, _ = self._beat_law(t, card, a, adapter=fake)
            self.assertEqual(out["emergency_handoff"]["discovered"], 1)
            out, kinds = self._beat_law(t, card, a, adapter=fake)
            self.assertEqual(out["emergency_handoff"]["entered"], 1)
            self._assert_before_first_due(t, card)
            self.assertEqual(kinds, {}, (leg, "paged before the deadline"))
            self.assertEqual(self._attempts(t, card), {outcome: 1}, leg)
            if leg == "confirmed":
                self._on(t)
                confirm_handoff(self.conn, tenant_id=t, card_id=card,
                                actor_ref=primary, reason="Handed to the "
                                "campus police line by phone.")
                self._assert_before_first_due(t, card)
            legs.append((leg, t, card, a, fake, outcome))
        for leg, t, card, a, fake, outcome in legs:
            self._on(t)
            cutc_until(self, "SELECT clock_timestamp() > first_due_at FROM "
                       "spine.emergency_handoffs WHERE tenant_id = %s AND "
                       "card_id = %s", (t, card), 120,
                       f"the first deadline of leg {leg}")
            for _ in range(3):
                self._beat_law(t, card, a, adapter=fake)
            self.assertEqual(self._attempts(t, card), {outcome: 1}, leg)
            [(paged,)] = self._q(
                "SELECT page_id IS NOT NULL FROM spine.emergency_handoffs "
                "WHERE tenant_id = %s AND card_id = %s", t, card, tenant=t)
            if leg == "confirmed":
                self.assertFalse(paged, leg)
                self.assertEqual(self._pages_on(t, card, a),
                                 ({"appeal_pickup": 1}, 1), leg)
                [page] = self._sent(t, a, "appeal_pickup")
                self.assertEqual(page["class"], "danger")
            else:
                self.assertTrue(paged, leg)
                self.assertEqual(self._pages_on(t, card, a),
                                 ({"emergency_handoff": 1}, 0), leg)

    # ── P6 · every shape, from receipt ──────────────────────────────────
    def test_p6_EVERY_SHAPE_gets_the_pickup_clock(self):
        from packages.spine.intake import damper
        t, _, _ = self._campus()
        un = self._open(t)
        joined = self._open(t, by="lee@example.edu")
        self.assertEqual(joined["card_id"], un["card_id"])
        self._on(t)
        r = damper.submit_report(
            self.conn, tenant_id=t, source_channel="member_web",
            reporter_ref="ria@example.edu", verification_tier="unverified",
            content_text="The Clock Hall west stairs are dark.",
            provenance=_prov())
        anchored = self._open(t, by=None, report_id=r["report_id"],
                              words="I was never told about the stairs.")
        last = max(self._origin(t, x["appeal_id"])
                   for x in (un, joined, anchored))
        self._sweep(t, last + timedelta(minutes=15))
        for shape in (un, joined, anchored):
            [page] = self._sent(t, shape["appeal_id"], "appeal_pickup")
            self.assertEqual(page["subject_id"], shape["appeal_id"])

    def test_p6_a_DRAINED_appeal_runs_from_RECEIPT_not_the_drain(self):
        from packages.spine.intake import damper
        t, _, _ = self._campus()
        words = "Nobody told me the Clock Court gate was shut."
        received = datetime.now(timezone.utc) - timedelta(minutes=20)
        with self.conn.cursor() as cur:
            self._on(t)
            # the queue row as the door writes it, received 20 minutes ago
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "priority) VALUES (%s, %s, %s)",
                (t, json.dumps({
                    "source_channel": "member_web",
                    "reporter_ref": "queued@example.edu",
                    "verification_tier": "unverified",
                    "content_text": words, "provenance": _prov(received),
                    "occurred_at": None,
                    "appeal": {"where": "Clock Court", "when": "Friday",
                               "report_id": None}}),
                 damper.priority_of(words)))
        self._on(t)
        damper.drain_overflow(self.conn, tenant_id=t,
                              source_channel="member_web")
        [(a, created)] = self._q("SELECT appeal_id::text, created_at FROM "
                                 "spine.appeals WHERE tenant_id = %s", t,
                                 tenant=t)
        self._law(t, a)
        self.assertGreater(created - received, timedelta(minutes=19))
        out = self._sweep(t, None)
        self.assertEqual(out["pickup_pages"], 1,
                         "the drained appeal's clock ran from the drain")
        self.assertEqual(len(self._sent(t, a, "appeal_pickup")), 1)

    def test_p6_a_COLLAPSE_never_resets_the_origin(self):
        t, _, _ = self._campus()
        a = self._open(t)
        again = self._open(t, words="And the Clock Hall stairs too.")
        self.assertTrue(again["collapsed"])
        self.assertEqual(again["appeal_id"], a["appeal_id"])
        self._sweep(t, self._origin(t, a["appeal_id"])
                    + timedelta(minutes=15))
        self.assertEqual(len(self._sent(t, a["appeal_id"],
                                        "appeal_pickup")), 1)
        self.assertEqual(self._q("SELECT count(*) FROM spine.appeals WHERE "
                                 "tenant_id = %s", t, tenant=t), [(1,)])

    # ── A1 · the answer clock ───────────────────────────────────────────
    def test_a1_an_ANSWER_at_23h59_stops_the_answer_clock(self):
        t, primary, _ = self._campus()
        a = self._open(t)["appeal_id"]
        o = self._origin(t, a)
        self._sweep(t, o + timedelta(hours=23, minutes=59))
        self._on(t)
        appeal.answer_appeal(self.conn, tenant_id=t, appeal_id=a, by=primary,
                             outcome="covered", reason="The log shows it.")
        for hours in (24.02, 100):
            self._sweep(t, o + timedelta(hours=hours))
        self.assertEqual(self._sent(t, a, "appeal_answer"), [])
        self.assertEqual(self._routed(t, a), [])

    def test_a1_none_at_24h01_REROUTES_to_the_BACKUP_sealed_and_paged(self):
        from packages.spine import page_delivery
        t, primary, second = self._campus()
        a = self._open(t)["appeal_id"]
        o = self._origin(t, a)
        out = self._sweep(t, o + timedelta(hours=24, minutes=1))
        self.assertEqual((out["rerouted"], out["no_backup"]), (1, 0), out)
        self.assertEqual(self._q("SELECT routed_to FROM spine.appeals WHERE "
                                 "tenant_id = %s AND appeal_id = %s", t, a,
                                 tenant=t), [(second,)])
        [seal] = self._routed(t, a)
        self.assertEqual(
            {k: seal[k] for k in ("appeal_id", "to", "from", "step", "clock",
                                  "_actor")},
            {"appeal_id": a, "to": second, "from": primary, "step": 2,
             "clock": "appeal_answer",
             "_actor": {"type": "system_job", "ref": "appeal_clock.sweep"}})
        self.assertEqual(datetime.fromisoformat(seal["deadline"]),
                         o + timedelta(hours=24))
        [page] = self._sent(t, a, "appeal_answer")
        self.assertEqual((page["contact"], page["step"]), (second, 2))
        self._on(t)
        page_delivery.beat(self.conn, tenant_id=t, wire=FakeWire())
        [(delivered,)] = self._q(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'page.delivery_attempted' AND "
            "payload->>'page_id' = %s", t, page["page_id"], tenant=t)
        # the honest closure until the backup's delivery lands: the backup
        # holds it and is the page's contact; the wire was the primary's
        self.assertEqual((delivered["slot"], delivered["seat_ref"]),
                         ("primary", primary))

    # ── A2 · no backup ──────────────────────────────────────────────────
    def test_a2_NO_BACKUP_and_an_INACTIVE_backup_keep_the_holder(self):
        for kw in ({"backup": False}, {"backup_active": False}):
            t, primary, _ = self._campus(**kw)
            a = self._open(t)["appeal_id"]
            out = self._sweep(t, self._origin(t, a)
                              + timedelta(hours=24, minutes=1))
            self.assertEqual((out["rerouted"], out["no_backup"]), (0, 1),
                             (kw, out))
            self.assertEqual(self._q(
                "SELECT routed_to FROM spine.appeals WHERE tenant_id = %s "
                "AND appeal_id = %s", t, a, tenant=t), [(primary,)], kw)
            [seal] = self._routed(t, a)
            self.assertEqual((seal["backup"], seal["to"]),
                             ("none_configured", primary), kw)
            [page] = self._sent(t, a, "appeal_answer")
            self.assertEqual(page["contact"], primary, kw)

    def test_a2_an_appeal_NO_SEAT_HELD_is_routed_to_the_BACKUP_at_step_2(
            self):
        """Failure mode: an appeal no seat held at receipt is never routed
        at step 2, or her receipt says a named human holds it while none
        does. Construction: a fresh fictional campus with no on-call
        contact, so the real report door opens the appeal unrouted; then
        the contact row as `_campus` writes it, and a sweep at 24h01m.
        Surfaces: the appeal row, the operators table, `appeal.receipt`
        and her receipt's page through the door, the step seal and the
        page. The sentences are the module's own `HELD` and `UNHELD`, so
        no word she reads is new. Expected to fail before the build on
        the organ's import."""
        t, primary, second = self._campus(contact=False)
        os.environ["SPINE_TENANT_ID"] = t
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        r = self.client.post("/api/reports", json={
            "reporter_ref": "una@example.edu",
            "content_text": "Nobody told me the Clock Hall lift was out.",
            "appeal": {"where": "Clock Hall", "when": "Tuesday"}}).json()
        self.assertEqual(r["words"], appeal.UNHELD, r)
        receipt, a = r["receipt"], r["appeal_id"]
        self._law(t, a)

        def row():
            return self._q("SELECT state, routed_to FROM spine.appeals "
                           "WHERE tenant_id = %s AND appeal_id = %s", t, a,
                           tenant=t)

        def said():
            self._on(t)
            with self.conn.cursor() as cur:
                return appeal.receipt(cur, tenant_id=t, appeal_id=a)
        self.assertEqual(row(), [("opened", None)])
        self.assertEqual(said(), appeal.UNHELD)
        page = self.client.get(f"/r/{receipt}").text
        self.assertIn(appeal.UNHELD, page)
        self.assertNotIn(appeal.HELD, page)
        self._q("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s) RETURNING tenant_id", t, primary, tenant=t)
        self.assertEqual(said(), appeal.UNHELD, "held before step 2")
        o = self._origin(t, a)
        out = self._sweep(t, o + timedelta(hours=24, minutes=1))
        self.assertEqual((out["rerouted"], out["no_backup"]), (1, 0), out)
        self.assertEqual(row(), [("routed", second)])
        # HELD's truth condition: the holder is an active seat here
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.operators WHERE tenant_id = %s AND "
            "handle = %s AND active", t, second, tenant=t), [(1,)])
        self.assertEqual(said(), appeal.HELD)
        self.assertIn(appeal.HELD, self.client.get(f"/r/{receipt}").text)
        [seal] = self._routed(t, a)
        self.assertEqual(
            {k: seal[k] for k in ("appeal_id", "to", "from", "step", "clock",
                                  "_actor")},
            {"appeal_id": a, "to": second, "from": None, "step": 2,
             "clock": "appeal_answer",
             "_actor": {"type": "system_job", "ref": "appeal_clock.sweep"}})
        self.assertEqual(datetime.fromisoformat(seal["deadline"]),
                         o + timedelta(hours=24))
        [page] = self._sent(t, a, "appeal_answer")
        self.assertEqual((page["contact"], page["step"]), (second, 2))

    # ── A3 · overdue ────────────────────────────────────────────────────
    def test_a3_OVERDUE_at_48h01_is_counted_listed_and_paged_per_period(self):
        t, primary, second = self._campus()
        old = self._open(t)["appeal_id"]
        newer = self._open(t, by="lee@example.edu",
                           words="Nobody told me the Clock Annex doors were "
                           "locked.")["appeal_id"]
        hold = self._open(t, words=DANGER, by="kai@example.edu")["appeal_id"]
        o = self._origin(t, old)
        out = self._sweep(t, o + timedelta(hours=48, minutes=1))
        self.assertGreaterEqual(out["overdue"], 1, out)
        self._as(t, primary)
        listed = [x["appeal_id"] for x in
                  self.client.get("/api/console/appeals").json()["appeals"]]
        self.assertEqual(listed, [hold, old, newer],
                         "an overdue appeal does not lead after live holds")

        def periods():
            return sorted((p.get("period"), p["contact"])
                          for p in self._sent(t, old, "appeal_answer")
                          if "period" in p)
        self.assertEqual(periods(), [(2, second), (2, primary)])
        self._sweep(t, o + timedelta(hours=71, minutes=59))
        self.assertEqual(len(periods()), 2, "re-paged inside one period")
        self._sweep(t, o + timedelta(hours=72, minutes=1))
        self.assertEqual(periods(), [(2, second), (2, primary),
                                     (3, second), (3, primary)])

    def test_a3_the_MACHINE_never_ANSWERS_and_an_answer_STOPS_every_clock(
            self):
        t, primary, _ = self._campus()
        a = self._open(t)["appeal_id"]
        o = self._origin(t, a)
        self._sweep(t, o + timedelta(hours=100))
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'appeal.answered' AND payload->>'appeal_id' = %s",
            t, a, tenant=t), [(0,)])
        self.assertNotEqual(self._q("SELECT state FROM spine.appeals WHERE "
                                    "tenant_id = %s AND appeal_id = %s", t, a,
                                    tenant=t)[0][0], "answered")
        before = len(self._sent(t, a))
        self._as(t, primary)
        r = self.client.post(f"/api/console/appeals/{a}/answer",
                             json={"outcome": "correctly_not_covered",
                                   "reason": "The fault was elsewhere."})
        self.assertEqual(r.status_code, 200, r.text)
        self._sweep(t, o + timedelta(hours=120))
        self.assertEqual(len(self._sent(t, a)), before,
                         "an answered appeal was paged")

    # ── A4 · the race ───────────────────────────────────────────────────
    def test_a4_two_workers_STEP_ONCE_and_an_answer_first_PREVENTS_it(self):
        t, primary, _ = self._campus()
        a = self._open(t)["appeal_id"]
        at = self._origin(t, a) + timedelta(hours=24, minutes=1)
        conns = [psycopg.connect(db_util.DSN, autocommit=True)
                 for _ in range(2)]
        for c in conns:
            self.addCleanup(c.close)
        gate, errors = threading.Barrier(2), []

        def run(c):
            try:
                gate.wait()
                self._sweep(t, at, conn=c)
            except Exception as exc:  # noqa: BLE001 — reported below
                errors.append(exc)
        threads = [threading.Thread(target=run, args=(c,)) for c in conns]
        for th in threads:
            th.start()
        for th in threads:
            th.join()
        self.assertEqual(errors, [])
        self.assertEqual(len(self._routed(t, a)), 1)
        self.assertEqual(len([p for p in self._sent(t, a, "appeal_answer")
                              if p.get("step") == 2]), 1)
        b = self._open(t, by="lee@example.edu",
                       words="Nobody told me the Clock Annex doors were "
                       "locked.")["appeal_id"]
        self._on(t)
        appeal.answer_appeal(self.conn, tenant_id=t, appeal_id=b, by=primary,
                             outcome="covered", reason="The log shows it.")
        self._sweep(t, self._origin(t, b) + timedelta(hours=24, minutes=1))
        self.assertEqual(self._routed(t, b), [])

    # ── W · four guards the doors found unbitten, and one they advised ──
    def test_w1_the_CURRENT_roster_revision_names_the_step_2_backup(self):
        """Failure mode: step 2 hands the contest to a backup a later roster
        revision replaced. Construction: revision 2 of a fresh campus's roster
        names a third, active seat (each PUT appends a revision; written here
        with the fixture's own insert), then the organ at origin + 24h01m.
        Surfaces: `routed_to`, the step's seal, the page's contact. Red under
        `max` to `min` in `_backup`."""
        t, primary, old = self._campus()
        third = old + "-new"
        self._on(t)
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                        "display_name, password_hash) VALUES (%s, %s, "
                        "'Clock Third', crypt(%s, gen_salt('bf')))",
                        (t, third, PW))
            cur.execute("INSERT INTO spine.oncall_roster (tenant_id, "
                        "revision, slot, seat_ref, endpoint, set_by) VALUES "
                        "(%s, 2, 'primary', %s, '+15550177', 'fixture'), "
                        "(%s, 2, 'backup', %s, '+15550178', 'fixture')",
                        (t, primary, t, third))
        a = self._open(t)["appeal_id"]
        out = self._sweep(t, self._origin(t, a) + timedelta(hours=24,
                                                            minutes=1))
        self.assertEqual(out["rerouted"], 1, out)
        self.assertEqual(self._q(
            "SELECT routed_to FROM spine.appeals WHERE tenant_id = %s AND "
            "appeal_id = %s", t, a, tenant=t), [(third,)],
            "step 2 routed to a superseded revision's backup")
        [seal] = self._routed(t, a)
        self.assertEqual(seal["to"], third)
        [page] = self._sent(t, a, "appeal_answer")
        self.assertEqual(page["contact"], third)

    def test_w2_a_campus_with_NO_WINDOW_is_after_hours(self):
        """Failure mode: a campus whose window does not assemble waits the
        business-hours clock, the unprotective direction. Construction: two
        fresh campuses with an ordinary appeal: the organ with `window_at`
        None at 30 s, and one real beat with `window_at=None` (the standing
        worker's call when `window.assemble_window` gives none). Surfaces:
        the organ's count, the beat's errors and count, the page. Red under
        `or "after_hours"` to `or "business_hours"`."""
        from packages.spine import worker
        t, _, _ = self._campus()
        a = self._open(t)["appeal_id"]
        out = self._sweep(t, self._origin(t, a) + timedelta(seconds=30),
                          window=None)
        self.assertEqual(out["pickup_pages"], 1, out)
        self.assertEqual(len(self._sent(t, a, "appeal_pickup")), 1)
        t, _, _ = self._campus()
        a = self._open(t)["appeal_id"]
        self._on(t)
        out = worker.beat(self.conn, tenant_id=t, adapter=FakeWire(),
                          window_at=None)
        self.assertEqual(out["errors"], {}, out["errors"])
        self.assertEqual(out["appeal_clock"]["pickup_pages"], 1,
                         out["appeal_clock"])
        self.assertEqual(len(self._sent(t, a, "appeal_pickup")), 1)

    def test_w3_a_DRAINED_appeals_ANSWER_clock_runs_from_RECEIPT(self):
        """Failure mode: a queued appeal's 24 hours start at the drain, late
        by the whole queue. Construction: the web door's own queue
        (`submit_appeal` with the cap at zero), its provenance stamped twenty
        minutes back, then `damper.drain_overflow`; the organ at receipt +
        24h01m, which is 23h41m after the drain. Surfaces: the step's count
        and seal, its deadline against receipt + 24h exactly. Red under the
        origin read as `created_at` alone."""
        from packages.spine.intake import damper
        t, _, second = self._campus()
        received = datetime.now(timezone.utc) - timedelta(minutes=20)
        self._on(t)
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            queued = appeal.submit_appeal(
                self.conn, tenant_id=t, by="queued@example.edu",
                words="Nobody told me the Clock Court gate was shut.",
                where="Clock Court", when="Friday",
                provenance=_prov(received))
        self.assertEqual(queued, {"disposition": "queued"})
        self._on(t)
        damper.drain_overflow(self.conn, tenant_id=t,
                              source_channel="member_web")
        [(a, created)] = self._q(
            "SELECT appeal_id::text, created_at FROM spine.appeals WHERE "
            "tenant_id = %s", t, tenant=t)
        self._law(t, a)
        self.assertGreater(created - received, timedelta(minutes=19))
        out = self._sweep(t, received + timedelta(hours=24, minutes=1))
        self.assertEqual(out["rerouted"], 1, (
            "the drained appeal's answer clock ran from the drain", out))
        [seal] = self._routed(t, a)
        self.assertEqual(seal["to"], second)
        self.assertEqual(datetime.fromisoformat(seal["deadline"]),
                         received + timedelta(hours=24))

    def test_w4_an_ANSWER_inside_the_sweep_is_never_STEPPED(self):
        """Failure mode: an answer commits after the sweep read the appeal and
        before step 2's row lock; the step seals and pages an answered appeal,
        or (with a backup) 0112's guard raises and stops the campus's sweep.
        Construction: a real second connection commits `answer_appeal` as the
        organ calls `_step_two` for that appeal, on two campuses (no backup; a
        backup), each with a later appeal behind it. Surfaces: the answered
        appeal's seals, pages and holder, and the later appeal's step (the
        sweep raised nothing and went on). Red under the `answered` term
        dropped from step 2's re-check."""
        from packages.spine import appeal_clock
        real = appeal_clock._step_two
        other = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(other.close)
        for backup in (False, True):
            t, primary, second = self._campus(backup=backup)
            a = self._open(t)["appeal_id"]
            later = self._open(t, words="Nobody told me the Clock Court gate "
                               "was shut.", by="lee@example.edu")["appeal_id"]

            def answered_first(conn, tenant_id, appeal_id, *rest):
                if appeal_id == a:
                    self._on(tenant_id, other)
                    appeal.answer_appeal(
                        other, tenant_id=tenant_id, appeal_id=a, by=primary,
                        outcome="covered", reason="The log shows it.")
                return real(conn, tenant_id, appeal_id, *rest)
            with mock.patch.object(appeal_clock, "_step_two", answered_first):
                out = self._sweep(t, self._origin(t, later)
                                  + timedelta(hours=24, minutes=1))
            self.assertEqual(self._routed(t, a), [],
                             ("an answered appeal was stepped", backup))
            self.assertEqual(self._sent(t, a, "appeal_answer"), [])
            self.assertEqual(self._q(
                "SELECT state, routed_to FROM spine.appeals WHERE tenant_id "
                "= %s AND appeal_id = %s", t, a, tenant=t),
                [("answered", primary)])
            self.assertEqual(
                (out["rerouted"], out["no_backup"]),
                (1, 0) if backup else (0, 1), out)
            [seal] = self._routed(t, later)
            self.assertEqual(seal["to"], second if backup else primary)

    def test_w5_an_INACTIVE_backup_is_never_paged_for_an_OVERDUE_period(self):
        """Failure mode: the overdue page goes to a seat no longer active.
        Construction: a roster whose backup seat is inactive, the organ at
        origin + 48h01m. Surfaces: the overdue count, each overdue page's
        contact. Red under the active-seat join removed from `_backup`, and
        under an overdue leg that reads the roster without it."""
        t, primary, _ = self._campus(backup_active=False)
        a = self._open(t)["appeal_id"]
        out = self._sweep(t, self._origin(t, a) + timedelta(hours=48,
                                                            minutes=1))
        self.assertEqual(out["overdue"], 1, out)
        self.assertEqual(
            sorted(p["contact"] for p in self._sent(t, a, "appeal_answer")
                   if "period" in p), [primary],
            "an overdue page went to an inactive seat")

    def test_w6_NO_WINDOW_under_NEXT_OPENING_runs_both_clocks(self):
        """Failure mode: under `next_opening`, a campus with no window has no
        window to walk back for its opening, the sweep raises, and no appeal
        on the campus runs either clock. Construction: an ordinary appeal,
        that row set, the organ with no window, at 30 minutes and at 24h01m.
        Surfaces: the organ's return, her pages. Expected to fail with the
        regime guard on the scan dropped, on a TypeError at the first sweep."""
        self._policy("appeal_after_hours_pickup", {"rule": "next_opening"})
        t, _, _ = self._campus()
        a = self._open(t)["appeal_id"]
        o = self._origin(t, a)
        out = self._sweep(t, o + timedelta(minutes=30), window=None)
        self.assertEqual(out["pickup_pages"], 0, out)
        self.assertEqual(self._sent(t, a, "appeal_pickup"), [])
        out = self._sweep(t, o + timedelta(hours=24, minutes=1), window=None)
        self.assertEqual(out["rerouted"], 1, out)

    # ── L1 · two campuses ───────────────────────────────────────────────
    def test_l1_ANOTHER_CAMPUS_is_never_paged_and_the_GUARD_runs_first(self):
        ta, pa, sa = self._campus()
        tb, pb, sb = self._campus()
        a = self._open(ta)["appeal_id"]
        b = self._open(tb)["appeal_id"]
        at = self._origin(ta, a) + timedelta(hours=48, minutes=1)
        from packages.spine import appeal_clock
        self._on(ta)
        with self.assertRaises(Exception, msg="the tenant guard did not run "
                               "before the sweep's reads"):
            appeal_clock.sweep(self.conn, tenant_id=tb, at=at)
        self._sweep(tb, at)
        self.assertEqual(self._sent(ta, a), [], "B's sweep paged A")
        self._sweep(ta, at)
        for tenant, x, seats in ((ta, a, {pa, sa}), (tb, b, {pb, sb})):
            contacts = {p["contact"] for p in self._sent(tenant, x)}
            self.assertTrue(contacts, tenant)
            self.assertLessEqual(contacts, seats,
                                 "a page named another campus's seat")
        rows = self._q("SELECT DISTINCT contact_ref FROM spine.pages WHERE "
                       "tenant_id = %s", ta, tenant=ta)
        self.assertLessEqual({r for (r,) in rows}, {pa, sa})

    def test_l1_a_campus_with_NO_CONTACT_says_so_and_pages_no_one(self):
        """Failure mode: a campus with no on-call contact raises inside the
        sweep, or pages a seat it invented. Construction: a fresh campus with
        no contact row, its appeal, the organ at origin + 24h01m. Surfaces:
        the organ's return, the appeal's pages and seals. Red under the
        early return removed. Neither clock runs on such a campus, and the
        return says so every beat: the limit is the design's, not this
        test's."""
        t, _, _ = self._campus(contact=False)
        a = self._open(t)["appeal_id"]
        out = self._sweep(t, self._origin(t, a) + timedelta(hours=24,
                                                            minutes=1))
        self.assertEqual(out["unconfigured"], "oncall_contact", out)
        self.assertEqual(self._sent(t, a), [])
        self.assertEqual(self._routed(t, a), [])

    # ── L2, L3 · no task, content-minimal, counts only ──────────────────
    def test_l3_PAGES_and_SEALS_are_CONTENT_MINIMAL_and_returns_COUNTS(self):
        t, _, _ = self._campus()
        words = "Nobody told me the Clock Hall boiler was off."
        opened = self._open(t, words=words, by="private-ref@example.edu")
        a = opened["appeal_id"]
        o = self._origin(t, a)
        outs = [self._sweep(t, o + timedelta(hours=h))
                for h in (0.3, 24.02, 48.02)]
        base = {"page_id", "subject_kind", "subject_id", "contact",
                "channel", "ack_deadline", "_actor"}
        sent = self._sent(t, a)
        self.assertEqual(len(sent), 4, sent)
        for p in sent:
            extra = set(p) - base
            self.assertIn(extra, ({"appeal_id", "clock", "step", "class"},
                                  {"appeal_id", "clock", "period", "class"}),
                          p)
        blobs = json.dumps([sent, self._routed(t, a), self._q(
            "SELECT contact_ref, subject_id::text FROM spine.pages WHERE "
            "tenant_id = %s", t, tenant=t)])
        for needle in (words, "Clock Hall boiler", "private-ref"):
            self.assertNotIn(needle, blobs)
        for out in outs:
            for value in out.values():
                self.assertIsInstance(value, int, out)
        self._untouched(t, opened["card_id"])

    # ── L4 · her receipt ────────────────────────────────────────────────
    def test_l4_her_RECEIPT_bytes_do_not_change_when_the_clock_acts(self):
        r = self.client.post("/api/reports", json={
            "reporter_ref": "rae@example.edu",
            "content_text": "Nobody told me the Meridian Hall lift was out.",
            "appeal": {"where": "Meridian Hall", "when": "Tuesday"}}).json()
        self.assertEqual(r["words"], appeal.HELD, r)
        receipt, a = r["receipt"], r["appeal_id"]
        self._law(T1, a)
        page = self.client.get(f"/r/{receipt}").text
        self.assertNotIn(receipt, page)
        o = self._origin(T1, a)
        for hours in (24.02, 48.02):
            self._sweep(T1, o + timedelta(hours=hours))
            again = self.client.get(f"/r/{receipt}").text
            self.assertNotIn(receipt, again)
            self.assertTrue(again == page, "her receipt's bytes moved")
        self.assertEqual(len(self._routed(T1, a)), 1)

    # ── L5 · the chain ──────────────────────────────────────────────────
    def test_l5_the_HOLDER_HISTORY_is_read_from_the_CHAIN_alone(self):
        from packages.spine.store.fold import fold_staging
        t, primary, second = self._campus()
        a = self._open(t)["appeal_id"]
        o = self._origin(t, a)
        self._sweep(t, o + timedelta(minutes=15))
        self._sweep(t, o + timedelta(hours=24, minutes=1))
        [pickup] = self._sent(t, a, "appeal_pickup")
        self._as(t, primary)
        self.assertEqual(self.client.post(
            f"/api/console/pages/{pickup['page_id']}/acknowledge",
            json={}).status_code, 200)
        self.assertEqual(self.client.post(
            f"/api/console/appeals/{a}/answer",
            json={"outcome": "covered", "reason": "Checked."}).status_code,
            200)
        self._on(t)
        fold_staging(self.conn, tenant_id=t)
        chain = [(lit, p.get("to"), p.get("subject_kind"))
                 for lit, p in self._q(
                     "SELECT literal, payload FROM spine.events WHERE "
                     "tenant_id = %s AND (payload->>'appeal_id' = %s OR "
                     "payload->>'page_id' = %s) ORDER BY seq", t, a,
                     pickup["page_id"], tenant=t)]
        self.assertEqual(
            [c for c in chain if c[0] != "page.sent"],
            [("appeal.opened", None, None), ("appeal.routed", primary, None),
             ("appeal.routed", second, None),
             ("page.acknowledged", None, "appeal_pickup"),
             ("appeal.answered", None, None)])
        self.assertEqual(sorted(c[2] for c in chain if c[0] == "page.sent"),
                         ["appeal_answer", "appeal_pickup"])

    # ── the documented flow, exercised for real ─────────────────────────
    def test_e2e_an_appeal_after_hours_is_PAGED_and_DELIVERED_by_one_beat(
            self):
        """One real beat on the real clock. Walks: the roster set through
        `PUT /api/console/oncall/roster` (setUpClass), the report door's
        appeal body, every organ of `worker.beat` in its order (the handoff
        first, this organ after the page lane, delivery after it) over a
        fake wire, then a second beat whose chain organ folds the seals.
        Does not walk: a real window (the seam's after-hours answer), a
        real wire, the answer clock (24 hours of real time)."""
        from packages.spine import worker
        r = self.client.post("/api/reports", json={
            "reporter_ref": "ivy@example.edu",
            "content_text": "Nobody told me the Meridian Annex was closed.",
            "appeal": {"where": "Meridian Annex", "when": "today"}}).json()
        a = r["appeal_id"]
        self._law(T1, a)
        wire = FakeWire()
        self._on(T1)
        out = worker.beat(self.conn, tenant_id=T1, adapter=wire,
                          window_at=AFTER_HOURS)
        self.assertEqual(out["errors"], {}, out["errors"])
        self.assertEqual(out.get("appeal_clock", {}).get("pickup_pages"), 1,
                         out.get("appeal_clock"))
        [page] = self._sent(T1, a, "appeal_pickup")
        self.assertEqual(page["contact"], ONCALL)
        self.assertEqual(len(self._q(
            "SELECT 1 FROM spine.event_staging WHERE tenant_id = %s AND "
            "literal = 'page.delivery_attempted' AND payload->>'page_id' = "
            "%s", T1, page["page_id"])), 1)
        self.assertTrue(any(page["page_id"] in body
                            for _, body, _ in wire.sent))
        self._on(T1)
        worker.beat(self.conn, tenant_id=T1, adapter=FakeWire(),
                    window_at=AFTER_HOURS)
        sealed = {lit for (lit,) in self._q(
            "SELECT literal FROM spine.events WHERE tenant_id = %s AND "
            "(payload->>'appeal_id' = %s OR payload->>'page_id' = %s)", T1, a,
            page["page_id"])}
        self.assertEqual(sealed, {"appeal.opened", "appeal.routed",
                                  "page.sent", "page.delivery_attempted"})


if __name__ == "__main__":
    unittest.main()
