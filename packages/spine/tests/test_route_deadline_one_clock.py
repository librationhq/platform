# Issue 1055 · a routed card's acknowledgement deadline is sealed on one
# clock and was enforced on another.
#
# Routing seals the deadline as the beat's clock plus the policy's
# acknowledgement minutes (`route/resolve.py`); the stale sweep's routed arm
# compared it with the DATABASE's clock (`escalation.py`). When the two
# differ, the on-call was paged on the routing beat itself for work nobody
# had had time to see, or not paged when the window had passed.
#
# Every test here drives the worker's real beat (`worker.beat`) with the
# clock PASSED IN, on a fictional campus of its own: a named human ratifies
# a card, one beat routes it, and later beats on the same passed clock
# sweep it. What is read back is what a stranger could check: the beat's
# own report, the open clocks the console lists (`GET /api/console/stale`,
# signed in), the escalation task and the page rows in the store.
#
# **THE WAYS IT CAN FAIL, NAMED BEFORE THE TESTS:**
#   F1  the passed clock is BEHIND the database's: the sealed deadline is
#       already behind the database's clock when the card is routed, so the
#       routing beat's own sweep lists it overdue and the on-call is paged
#       for work nobody has had time to see;
#   F2  the passed clock is AHEAD of the database's: the window passes on
#       the beat's clock and the sweep, reading the database's, lists
#       nothing and pages nobody;
#   F3  the boundary moves: listed before the window has passed (at the
#       sealed instant itself, which ruling 74 does not call "passed"), or
#       not listed one microsecond after it;
#   F4  the page goes more than once for one overdue card (a later beat on
#       the same seam pages it again), or the sweep opens a second task;
#   F5  the started worker (no clock passed in: the beat reads the wall
#       clock) stops paging a card whose window has passed, or pages one
#       whose window is still ahead;
#   F6  the sweep reads the passed clock for the deadline but seals a
#       different deadline in the escalation than the one routing sealed;
#   F7  the cure reaches too far: a card routed BY HAND carries no sealed
#       deadline and is clocked by its birth age, which the database
#       stamped; measured on the passed clock instead, a beat ahead of the
#       database's makes a fresh card look hours old;
#   F8  the passed clock loses its UTC offset (or its microseconds) on the
#       way to the comparison, so a campus clock behind UTC is read hours
#       early or late.
#   F9  (round two) a started worker's beat hands its sweep no clock and
#       the database's stands in again: on a host whose clock differs from
#       the database server's, the routing beat pages the on-call (the
#       issue's own case, in the supported way of running). The started
#       sweep reading the clock of its beat's START, so a deadline that
#       passes while the beat runs waits one more beat, is the attack's
#       witness (`test_route_deadline_one_clock_attack_1055.py`).
#   F7 also covers the arms beside the routed one (round two): the waiting
#       card's birth age and an assignment's deadline stay on the
#       database's clock whatever clock the beat is passed.
#
# The clocks are offsets from the database's own clock, read at the start
# of each test (thirty days either side), so no test depends on the date it
# runs on. The window is the campus's own fictional policy (20 minutes for
# `urgent`), not the provisional fallback, so a deadline counted from the
# fallback is visible.
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.ratify import ratify  # noqa: E402

SEAT = "dean-oyelaran"
PW = "meridian-sandbox"
ONCALL = "oncall-1055"
CLASS = "access.entrance"
ASSET = "asset-zz-1055-north-gate"
DESK = "seat-zz-1055-gate-desk"
POLICY = "policy-zz-1055-gate"
#: The campus policy's window for the band ratified below, written here as a
#: plain number: a test that reads the product's own value passes whatever
#: the value says.
WINDOW = timedelta(minutes=20)
BAND = "urgent"
ROUTED_KIND = "card_waiting_owner_assigned"
TICK = timedelta(microseconds=1)
#: A campus clock seven hours behind UTC (F8).
OFFSET = timezone(timedelta(hours=-7))

_PROV = Jsonb({"source_document": "issue-1055-witness", "page": 0,
               "ingestion_run": "issue-1055"})


def _after_hours(_moment):
    """The campus window seam, passed in: always after hours, so the page
    lane's sending arm runs on every beat and only the clock decides."""
    return "after_hours"


class RouteDeadlineOneClock(unittest.TestCase):
    """Routing and the stale sweep read one clock: the beat's."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (db_util.TENANT,))
            cur.execute(
                "SELECT ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
                (db_util.TENANT,))
            cls.ontology = cur.fetchone()[0]
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    # -- a fictional campus of its own, per test ---------------------------

    def setUp(self):
        """One campus per test, so a beat in one test never routes, sweeps
        or pages another test's card."""
        n = uuid.uuid4().hex[:12]
        self.tenant = str(uuid.UUID(f"00000000-0000-4000-8000-{n}"))
        release = f"zz-witness-1055-{n}/v1"
        os.environ["SPINE_TENANT_ID"] = self.tenant
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, 'Witness campus 1055', true)",
                (self.tenant, f"zz-witness-1055-{n}"))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (self.tenant,))
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', "
                "'issue-1055-witness', '2026-08-01', 'fictional')",
                (release,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,'{}')",
                (self.tenant, release, self.ontology))
            for node_id, node_type, attrs in (
                    (ASSET, "asset", {}),
                    (DESK, "duty_seat", {}),
                    (POLICY, "escalation_policy",
                     {"ack_minutes": {BAND: 20}, "sla_minutes": {BAND: 240}})):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                    (self.tenant, release, self.ontology, node_id,
                     node_type, node_id, _PROV, Jsonb(attrs)))
            for edge_type, src, dst, attrs in (
                    ("route_to", ASSET, DESK, {"issue_class": CLASS}),
                    ("governed_by", DESK, POLICY, {})):
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                    (self.tenant, release, self.ontology, edge_type, src,
                     dst, _PROV, Jsonb(attrs)))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES "
                "(%s, %s, 'Dean Oyelaran', crypt(%s, gen_salt('bf')))",
                (self.tenant, SEAT, PW))
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, %s)", (self.tenant, ONCALL))
            cur.execute("SELECT now()")
            self.db_now = cur.fetchone()[0]

    # -- the public entries -------------------------------------------------

    def _ratified_card(self):
        """A card a named human ratified: the ratified organ routes it on
        the next beat."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triage_review') RETURNING card_id",
                        (self.tenant,))
            card = str(cur.fetchone()[0])
        ratify(self.conn, tenant_id=self.tenant, card_id=card,
               issue_class=CLASS, entity_ref=ASSET, urgency=BAND,
               safety_adjacent=False, actor_ref=SEAT,
               reason="the north gate will not open for the ramp")
        return card

    def _beat(self, now=None):
        """ONE beat of the real worker on this campus, the clock passed in
        (or, with `now` omitted, read by the beat itself as a started
        worker reads it). No organ may report an error."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (self.tenant,))
        out = worker.beat(self.conn, tenant_id=self.tenant,
                          window_at=_after_hours, now=now)
        self.assertEqual(out["errors"], {}, out)
        return out

    def _listed(self, card):
        """The open clocks the console lists for this card, read by a
        signed-in seat at the public route."""
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text[:300])
        r = self.client.get("/api/console/stale")
        self.assertEqual(r.status_code, 200, r.text[:300])
        return [t["kind"] for t in r.json()["tasks"] if t["card_id"] == card]

    def _pages(self, card):
        """Every page written about this card's escalation tasks."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT p.page_id, t.kind FROM spine.pages p "
                "JOIN spine.escalation_tasks t ON t.tenant_id = p.tenant_id "
                "  AND t.task_id = p.subject_id "
                "WHERE p.tenant_id = %s AND p.card_id = %s "
                "  AND p.subject_kind = 'escalation_task'",
                (self.tenant, card))
            return cur.fetchall()

    def _sealed_deadline(self, card):
        """The `ack_deadline` routing sealed: the newest `route.resolved`,
        the one the sweep's routed arm reads."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'route.resolved' "
                "ORDER BY created_at DESC, staging_seq DESC LIMIT 1",
                (self.tenant, card))
            row = cur.fetchone()
        self.assertIsNotNone(row, "the card was not routed")
        return datetime.fromisoformat(row[0]["ack_deadline"])

    def _escalations(self, card):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'report.stale_escalated' "
                "AND payload->>'kind' = %s", (self.tenant, card, ROUTED_KIND))
            return [r[0] for r in cur.fetchall()]

    def _card_state(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve, stale_pending FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (self.tenant, card))
            return cur.fetchone()

    def _route_on(self, t0):
        """Ratify a card and route it on the beat whose clock is `t0`;
        return the card, the routing beat's report and the sealed deadline,
        which must be `t0` plus the campus's window."""
        card = self._ratified_card()
        b0 = self._beat(now=t0)
        self.assertEqual(b0["ratified"]["routed"], 1, b0["ratified"])
        self.assertEqual(self._card_state(card)[:2],
                         ("active", "owner_assigned"))
        deadline = self._sealed_deadline(card)
        self.assertEqual(deadline - t0, WINDOW,
                         "the deadline is not the passed clock plus the "
                         "campus's window")
        return card, b0, deadline

    def _assert_quiet(self, card, out, when):
        """Not overdue on this beat: no routed task, nothing listed, the
        card's waiting axis down, and no page."""
        with self.subTest(f"{when}: the sweep opened no routed task"):
            self.assertEqual(out["stale"]["routed_tasks"], 0, out["stale"])
        with self.subTest(f"{when}: the console lists no open clock"):
            self.assertEqual(self._listed(card), [])
        with self.subTest(f"{when}: the card is not marked waiting"):
            self.assertFalse(self._card_state(card)[2])
        with self.subTest(f"{when}: nobody was paged"):
            self.assertEqual(self._pages(card), [])
            self.assertEqual(out["page"]["pages_sent"], 0, out["page"])

    def _assert_overdue_once(self, card, out, deadline, when):
        """Overdue on this beat: one routed task, listed, sealed with the
        deadline routing sealed, and one page."""
        with self.subTest(f"{when}: the sweep opened the routed task"):
            self.assertEqual(out["stale"]["routed_tasks"], 1, out["stale"])
        with self.subTest(f"{when}: the console lists it"):
            self.assertEqual(self._listed(card), [ROUTED_KIND])
        with self.subTest(f"{when}: its seal names the deadline routing "
                          "sealed (F6)"):
            [payload] = self._escalations(card)
            self.assertEqual(payload["clock"], "ack_deadline", payload)
            self.assertEqual(datetime.fromisoformat(payload["deadline"]),
                             deadline)
        with self.subTest(f"{when}: the on-call is paged once"):
            self.assertEqual(out["page"]["pages_sent"], 1, out["page"])
            self.assertEqual([k for _, k in self._pages(card)],
                             [ROUTED_KIND])

    # -- F1, F3, F4: a passed clock behind the database's -------------------

    def test_a_card_routed_on_a_clock_BEHIND_the_databases_is_not_overdue_until_its_window_passes_on_that_clock(self):
        t0 = self.db_now - timedelta(days=30)
        card, b0, deadline = self._route_on(t0)
        self._assert_quiet(card, b0, "the routing beat")
        self._assert_quiet(card, self._beat(now=deadline - TICK),
                           "a microsecond before the deadline")
        self._assert_quiet(card, self._beat(now=deadline),
                           "at the deadline itself")
        self._assert_overdue_once(card, self._beat(now=deadline + TICK),
                                  deadline, "a microsecond past the deadline")
        later = self._beat(now=deadline + timedelta(minutes=45))
        with self.subTest("a later beat pages nobody again (F4)"):
            self.assertEqual(later["stale"]["routed_tasks"], 0)
            self.assertEqual(later["page"]["pages_sent"], 0, later["page"])
            self.assertEqual(len(self._pages(card)), 1)
            self.assertEqual(self._listed(card), [ROUTED_KIND])

    # -- F2, F3: a passed clock ahead of the database's ---------------------

    def test_a_card_routed_on_a_clock_AHEAD_of_the_databases_is_overdue_once_its_window_passes_on_that_clock(self):
        """The passed clock here carries a UTC offset other than zero (F8):
        the instant, not its wall-clock reading, is what is compared."""
        t0 = (self.db_now + timedelta(days=30)).astimezone(OFFSET)
        card, b0, deadline = self._route_on(t0)
        self._assert_quiet(card, b0, "the routing beat")
        self._assert_quiet(card, self._beat(now=deadline),
                           "at the deadline itself")
        self._assert_overdue_once(card, self._beat(now=deadline + TICK),
                                  deadline, "a microsecond past the deadline")

    # -- F8: the instant, across a repeated local hour ------------------------

    def test_a_deadline_in_a_REPEATED_local_hour_is_read_as_its_instant(self):
        """F8 where an offset can be lost and found again wrongly: the
        database session's time zone is a campus zone, and the deadline
        falls in the hour its clocks repeat when summer time ends (the
        first 01:30 of 2 November 2025 in America/Los_Angeles, at -07:00).
        A clock that went through that zone's local time would come back an
        hour late (-08:00) and call the card overdue on its routing beat."""
        summer = timezone(timedelta(hours=-7))
        t0 = datetime(2025, 11, 2, 1, 10, tzinfo=summer)
        with self.conn.cursor() as cur:
            cur.execute("SET TIME ZONE 'America/Los_Angeles'")
        try:
            card, b0, deadline = self._route_on(t0)
            self.assertEqual(deadline.utcoffset(), timedelta(hours=-7))
            self._assert_quiet(card, b0, "the routing beat")
            self._assert_quiet(card, self._beat(now=deadline),
                               "at the deadline itself")
            self._assert_overdue_once(card, self._beat(now=deadline + TICK),
                                      deadline,
                                      "a microsecond past the deadline")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("RESET TIME ZONE")

    # -- F5: the started worker, which passes no clock ----------------------

    def test_a_STARTED_beat_that_passes_no_clock_pages_a_card_whose_window_has_passed(self):
        """A started worker's beat reads the wall clock. A card whose
        deadline is behind it is listed and paged once."""
        card, b0, deadline = self._route_on(self.db_now - timedelta(days=30))
        self._assert_quiet(card, b0, "the routing beat")
        self._assert_overdue_once(card, self._beat(), deadline,
                                  "a started beat")

    def test_a_STARTED_beat_that_passes_no_clock_does_not_page_a_card_whose_window_is_ahead(self):
        card, b0, _ = self._route_on(self.db_now + timedelta(days=30))
        self._assert_quiet(card, self._beat(), "a started beat")

    def test_a_STARTED_worker_on_a_host_clock_BEHIND_the_databases_pages_at_the_window_on_that_clock(self):
        """F9: a started worker passes no clock, so every clock it reads is
        its host's. Here the host's clock is thirty days behind the database
        server's (`worker.datetime` replaced as `test_confession_told_first`
        replaces it: the one thing injected). Routing seals the deadline on
        the host's clock, and the started sweep must compare it with the
        host's clock too: the routing beat pages nobody, and the first
        started beat past the window pages once."""
        host = [self.db_now - timedelta(days=30)]

        class HostClock(datetime):
            @classmethod
            def now(cls, tz=None):
                if tz is None:
                    raise AssertionError("the worker read a naive clock")
                return host[0].astimezone(tz)

        card = self._ratified_card()
        with mock.patch.object(worker, "datetime", HostClock):
            b0 = self._beat()
            self.assertEqual(b0["ratified"]["routed"], 1, b0["ratified"])
            deadline = self._sealed_deadline(card)
            self.assertEqual(deadline - host[0], WINDOW,
                             "the deadline is not the host's clock plus the "
                             "campus's window")
            self._assert_quiet(card, b0, "the routing beat")
            host[0] = deadline
            self._assert_quiet(card, self._beat(),
                               "a started beat at the deadline itself")
            host[0] = deadline + TICK
            self._assert_overdue_once(card, self._beat(), deadline,
                                      "a started beat a microsecond past it")

    # -- F7: what no routing sealed stays on the clock that stamped it ------

    def test_a_card_a_named_human_ROUTED_BY_HAND_keeps_its_birth_age_on_the_databases_clock(self):
        """A card routed by hand carries no sealed deadline (ruling 74's
        second clause): its 240-minute row counts its birth age, which the
        database stamped, on the database's clock. A beat whose passed clock
        is thirty days ahead does not make it four hours old."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'routing_exception') RETURNING card_id",
                        (self.tenant,))
            card = str(cur.fetchone()[0])
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text[:300])
        r = self.client.post(f"/api/console/cards/{card}/route",
                             json={"owner_ref": DESK,
                                   "reason": "the gate desk holds it"})
        self.assertEqual(r.status_code, 200, r.text[:300])
        self.assertEqual(self._card_state(card)[:2],
                         ("active", "owner_assigned"))
        for offset in (timedelta(days=30), -timedelta(days=30)):
            self._assert_quiet(card, self._beat(now=self.db_now + offset),
                               f"a beat {offset} from the database's clock")

    def test_the_arms_BESIDE_the_routed_one_keep_the_databases_clock(self):
        """F7, round two: the passed clock reaches the routed arm's sealed
        deadline and nothing else. A card nobody has moved (born `received`
        a moment ago) and a routed card a seat assigned through the console
        to a seat, with 45 minutes to acknowledge, are not overdue on a beat
        whose passed clock is thirty days ahead of the database's: the first is
        clocked by its birth age, the second by the assignment's own
        deadline, and the database stamped or holds both."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'received') RETURNING card_id", (self.tenant,))
            waiting = str(cur.fetchone()[0])
        card, _, _ = self._route_on(self.db_now)
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text[:300])
        r = self.client.post(f"/api/console/cards/{card}/assign",
                             json={"assignee_ref": SEAT,
                                   "ack_minutes": 45})
        self.assertEqual(r.status_code, 200, r.text[:300])
        out = self._beat(now=self.db_now + timedelta(days=30))
        with self.subTest("the waiting card's birth age"):
            self.assertEqual(out["stale"]["card_tasks"], 0, out["stale"])
            self.assertEqual(self._listed(waiting), [])
        with self.subTest("the assignment's deadline"):
            self.assertEqual(out["stale"]["ack_tasks"], 0, out["stale"])
            self.assertEqual(out["stale"]["routed_tasks"], 0, out["stale"])
            self.assertEqual(self._listed(card), [])
        with self.subTest("nobody was paged"):
            self.assertEqual(self._pages(waiting) + self._pages(card), [])
            self.assertEqual(out["page"]["pages_sent"], 0, out["page"])


if __name__ == "__main__":
    unittest.main()
