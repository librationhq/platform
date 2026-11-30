# Issue 956 · the clock of a report routed to a seat no policy governs.
#
# **WHAT IS DECIDED (26 November 2026, under the founder's standing
# delegation, recorded on issue 956):** a report routed to a seat that no
# routing policy governs keeps the TIGHTEST clock, 5 minutes to acknowledge
# and 30 to resolve; so does a report routed to a governed seat whose policy
# omits the report's urgency. Both numbers are provisional under ruling 209.
# The alternative, refusing to route, was not chosen.
#
# Every test here drives `route_card`, the route's public entry, with the
# clock PASSED IN, and reads what was stored: the card's state and the
# staged `route.resolved` record. Each fact (owner, policy hop, deadline,
# duration) is its own sub-test, so one wrong value never hides another.
#
# **THE WAYS IT CAN FAIL, NAMED BEFORE THE TESTS:**
#   F1  the fallback is looser than the tightest policy clock on the campus;
#   F2  a governed seat whose policy names OTHER urgencies only gets a clock
#       other than the tightest (or the policy's clock for another urgency);
#   F3  the fallback is applied to a governed seat whose urgency IS named;
#   F4  a policy added after the card was routed moves the stored clock,
#       including through a LATER routing that seals the earlier card anew;
#   F5  the clock is borrowed from another seat of the route: an ungoverned
#       owner takes its governed backup's policy; a case-2 owner takes its
#       backup's policy for the urgency its own omits; after hours, the
#       ungoverned on-call seat that answers takes the policy of the closed
#       day desk the route reached first;
#   F6  the deadline is computed from the wall clock, not the passed clock;
#   F7  a different stored value passes because the test compares loosely
#       (a float 30.0 for 30, a deadline off by a second or rounded to the
#       minute, a naive timestamp);
#   F8  the record names a policy hop that was never walked (or omits one
#       that was), so the reason sealed for the clock is false;
#   F9  the ungoverned seat is refused (routing_exception), or routing
#       raises and leaves the card triaged, instead of routing it;
#   F10 the governing policy is read from a release that is not in force,
#       so a seat a newer release took out of its policy keeps the old clock;
#   F11 a HALF-named policy (an acknowledgment for the urgency and no
#       resolution, or the reverse) keeps its named looser number, or makes
#       routing fail, instead of falling back to the tightest pair.
#
# **URGENCIES.** A report carries one of the bands `routine`, `elevated`,
# `urgent`, `critical` (`triage/ratify.py::URGENCIES`); every routing here
# uses one of them. The fixture policies name bands too. The seeded campus's
# policies name `emergency`, `urgent` and `normal` (their own vocabulary);
# they are read here only by the campus relation (F1), as numbers.
#
# Fixtures are fictional seats, assets and policies added to the fictional
# campus's release in force, in this class's own database; F10's case is a
# second fictional campus (its own tenant) with two releases, so that the
# first campus's release in force stays the one every other test reads.
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine.route.apply import route_card  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
#: Far from any wall clock this suite runs at, on purpose (F6).
NOW = datetime(2026, 8, 3, 9, 0, tzinfo=timezone.utc)
#: A passed clock that carries seconds AND microseconds (F7): a deadline
#: rounded or truncated to the second or the minute differs from it.
ODD = datetime(2026, 8, 20, 12, 7, 41, 523917, tzinfo=timezone.utc)
CLASS = "access.entrance"

#: The decided clock, written here as plain numbers rather than imported
#: from the product: a test that reads the product's own constant passes
#: whatever the constant says.
TIGHTEST_ACK = timedelta(seconds=300)
TIGHTEST_SLA_MINUTES = 30

BANDS = ("routine", "elevated", "urgent", "critical")
#: Looser than the tightest clock for each band a report can carry.
LOOSE_ATTRS = {"ack_minutes": {b: 120 for b in BANDS},
               "sla_minutes": {b: 2880 for b in BANDS}}

UNGOVERNED_SEAT = "seat-zz-ungoverned-kiosk-desk"
UNGOVERNED_ASSET = "asset-zz-ungoverned-kiosk"
ROUTINE_ONLY_SEAT = "seat-zz-routine-only-desk"
ROUTINE_ONLY_POLICY = "policy-zz-routine-only"
ROUTINE_ONLY_ASSET = "asset-zz-routine-only-gate"
ROUTINE_ONLY_BACKUP = "seat-zz-routine-only-backup"
BORROW_OWNER = "seat-zz-ungoverned-with-backup"
BORROW_BACKUP = "seat-zz-governed-backup"
LOOSE_POLICY = "policy-zz-loose"
BORROW_ASSET = "asset-zz-two-seat-bollard"
LATER_SEAT = "seat-zz-governed-later-desk"
LATER_ASSET = "asset-zz-governed-later-sign"
DAY_DESK = "seat-zz-day-desk"
NIGHT_ONCALL = "seat-zz-night-oncall"
NIGHT_ASSET = "asset-zz-night-gate"
ACK_ONLY_SEAT = "seat-zz-ack-only-desk"
ACK_ONLY_POLICY = "policy-zz-ack-only-for-critical"
ACK_ONLY_ASSET = "asset-zz-ack-only-ramp"
SLA_ONLY_SEAT = "seat-zz-sla-only-desk"
SLA_ONLY_POLICY = "policy-zz-sla-only-for-critical"
SLA_ONLY_ASSET = "asset-zz-sla-only-ramp"

#: F10's own fictional campus.
T2 = str(uuid.UUID("00000000-0000-4000-8000-000000000956"))
OLD_RELEASE = "zz-witness-956-graph/v1"
NEW_RELEASE = "zz-witness-956-graph/v2"
RETIRED_SEAT = "seat-zz-retired-policy-desk"
RETIRED_POLICY = "policy-zz-retired"
RETIRED_ASSET = "asset-zz-retired-policy-door"

_PROV = Jsonb({"source_document": "issue-956-witness", "page": 0,
               "ingestion_run": "issue-956"})


def _node(cur, tenant, release, ontology, node_id, node_type, attrs=None):
    cur.execute(
        "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
        "ontology_release, node_id, node_type, label, epistemic_class, "
        "provenance, attrs) VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
        (tenant, release, ontology, node_id, node_type, node_id, _PROV,
         Jsonb(attrs or {})))


def _edge(cur, tenant, release, ontology, edge_type, src, dst, attrs=None):
    cur.execute(
        "INSERT INTO spine.graph_edges (tenant_id, release_id, "
        "ontology_release, edge_type, src_node, dst_node, epistemic_class, "
        "provenance, attrs) VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
        (tenant, release, ontology, edge_type, src, dst, _PROV,
         Jsonb(attrs or {})))


class UngovernedSeatClockTest(unittest.TestCase):
    """Issue 956's two cases, and their neighbours, through `route_card`."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1", (T1,))
            cls.release, cls.ontology = cur.fetchone()
            nodes = [
                (UNGOVERNED_ASSET, "asset", None),
                (UNGOVERNED_SEAT, "duty_seat", None),
                (ROUTINE_ONLY_ASSET, "asset", None),
                (ROUTINE_ONLY_SEAT, "duty_seat", None),
                (ROUTINE_ONLY_BACKUP, "duty_seat", None),
                # A policy that names ONE band only (F2, F3). Its numbers
                # differ from the tightest clock and from every seeded
                # policy, so a value borrowed from anywhere else is visible.
                (ROUTINE_ONLY_POLICY, "escalation_policy",
                 {"ack_minutes": {"routine": 60},
                  "sla_minutes": {"routine": 600}}),
                (BORROW_ASSET, "asset", None),
                (BORROW_OWNER, "duty_seat", None),
                (BORROW_BACKUP, "duty_seat", None),
                # A policy LOOSER than the tightest clock for each band a
                # report can carry (F4, F5).
                (LOOSE_POLICY, "escalation_policy", LOOSE_ATTRS),
                (LATER_ASSET, "asset", None),
                (LATER_SEAT, "duty_seat", None),
                (NIGHT_ASSET, "asset", None),
                (DAY_DESK, "duty_seat", None),
                (NIGHT_ONCALL, "duty_seat", None),
                # HALF-named for `critical` (F11): each names `routine`
                # whole, and for `critical` one number only, looser than
                # the tightest pair.
                (ACK_ONLY_ASSET, "asset", None),
                (ACK_ONLY_SEAT, "duty_seat", None),
                (ACK_ONLY_POLICY, "escalation_policy",
                 {"ack_minutes": {"routine": 240, "critical": 60},
                  "sla_minutes": {"routine": 2880}}),
                (SLA_ONLY_ASSET, "asset", None),
                (SLA_ONLY_SEAT, "duty_seat", None),
                (SLA_ONLY_POLICY, "escalation_policy",
                 {"ack_minutes": {"routine": 240},
                  "sla_minutes": {"routine": 2880, "critical": 600}}),
            ]
            for node_id, node_type, attrs in nodes:
                _node(cur, T1, cls.release, cls.ontology, node_id, node_type,
                      attrs)
            edges = [
                ("route_to", UNGOVERNED_ASSET, UNGOVERNED_SEAT,
                 {"issue_class": CLASS}),
                ("route_to", ROUTINE_ONLY_ASSET, ROUTINE_ONLY_SEAT,
                 {"issue_class": CLASS}),
                ("governed_by", ROUTINE_ONLY_SEAT, ROUTINE_ONLY_POLICY, None),
                # Case 2's seat has a backup whose policy DOES name every
                # band, loosely (F5, case 2).
                ("backup_to", ROUTINE_ONLY_SEAT, ROUTINE_ONLY_BACKUP, None),
                ("governed_by", ROUTINE_ONLY_BACKUP, LOOSE_POLICY, None),
                ("route_to", BORROW_ASSET, BORROW_OWNER,
                 {"issue_class": CLASS}),
                ("backup_to", BORROW_OWNER, BORROW_BACKUP, None),
                ("governed_by", BORROW_BACKUP, LOOSE_POLICY, None),
                ("route_to", LATER_ASSET, LATER_SEAT,
                 {"issue_class": CLASS}),
                # After hours (F5): the route reaches a governed DAY desk
                # with a loose policy and a business-hours rota; its backup
                # is an on-call seat no policy governs, on the night rota.
                ("route_to", NIGHT_ASSET, DAY_DESK, {"issue_class": CLASS}),
                ("governed_by", DAY_DESK, LOOSE_POLICY, None),
                ("backup_to", DAY_DESK, NIGHT_ONCALL, None),
                ("scheduled_at", DAY_DESK, "cal-business-hours", None),
                ("scheduled_at", NIGHT_ONCALL, "cal-after-hours", None),
                ("route_to", ACK_ONLY_ASSET, ACK_ONLY_SEAT,
                 {"issue_class": CLASS}),
                ("governed_by", ACK_ONLY_SEAT, ACK_ONLY_POLICY, None),
                ("route_to", SLA_ONLY_ASSET, SLA_ONLY_SEAT,
                 {"issue_class": CLASS}),
                ("governed_by", SLA_ONLY_SEAT, SLA_ONLY_POLICY, None),
            ]
            for edge_type, src, dst, attrs in edges:
                _edge(cur, T1, cls.release, cls.ontology, edge_type, src,
                      dst, attrs)
        cls._second_campus()

    @classmethod
    def _second_campus(cls):
        """F10: a fictional campus of its own with two ratified releases.
        In the OLDER one a seat is governed by a loose policy; the NEWER
        one, in force, keeps the seat and the policy node and takes the
        seat out of the policy."""
        cls.conn2 = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn2.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'zz-witness-956', "
                "'Witness campus 956', true)", (T2,))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            for release, ratified in ((OLD_RELEASE, "2026-08-01"),
                                      (NEW_RELEASE, "2026-08-02")):
                cur.execute(
                    "INSERT INTO spine.releases (release_id, kind, "
                    "ratified_by, ratified_at, note) VALUES "
                    "(%s, 'graph', 'issue-956-witness', %s, 'fictional')",
                    (release, ratified))
                cur.execute(
                    "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                    "ontology_release, compiled_from) VALUES (%s,%s,%s,'{}')",
                    (T2, release, cls.ontology))
                _node(cur, T2, release, cls.ontology, RETIRED_ASSET, "asset")
                _node(cur, T2, release, cls.ontology, RETIRED_SEAT,
                      "duty_seat")
                _node(cur, T2, release, cls.ontology, RETIRED_POLICY,
                      "escalation_policy", LOOSE_ATTRS)
                _edge(cur, T2, release, cls.ontology, "route_to",
                      RETIRED_ASSET, RETIRED_SEAT, {"issue_class": CLASS})
            _edge(cur, T2, OLD_RELEASE, cls.ontology, "governed_by",
                  RETIRED_SEAT, RETIRED_POLICY)

    @classmethod
    def tearDownClass(cls):
        cls.conn2.close()
        cls.conn.close()

    # -- the public entry, and what it stored ------------------------------

    def _route(self, asset, urgency, now=NOW, window="business_hours",
               conn=None, tenant=T1):
        """`route_card` as a caller meets it. An exception it raises is
        RETURNED, so the sub-tests below say what it left behind (F9, F11)
        instead of stopping at the first."""
        conn = conn or self.conn
        with conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triaged') RETURNING card_id", (tenant,))
            card = str(cur.fetchone()[0])
        try:
            out = route_card(conn, tenant_id=tenant, card_id=card,
                             issue_class=CLASS, entities=[asset],
                             urgency=urgency, calendar_window=window,
                             now=now)
        except Exception as exc:  # noqa: BLE001 — reported by the sub-tests
            out = exc
        return card, out

    def _stored(self, card, conn=None, tenant=T1):
        """The card's state and its staged records, read back from the
        database — never the value `route_card` returned — in the order
        the store gives them."""
        conn = conn or self.conn
        with conn.cursor() as cur:
            cur.execute("SELECT base, resolve, protect FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (tenant, card))
            state = cur.fetchone()
            cur.execute("SELECT literal, payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "ORDER BY created_at, staging_seq", (tenant, card))
            events = cur.fetchall()
        return state, events

    def _newest_seal(self, card, conn=None, tenant=T1):
        """The `route.resolved` the escalation's routed arm reads: the
        newest (`escalation.py`, `ORDER BY created_at DESC, staging_seq
        DESC`)."""
        conn = conn or self.conn
        with conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'route.resolved' "
                "ORDER BY created_at DESC, staging_seq DESC LIMIT 1",
                (tenant, card))
            row = cur.fetchone()
        return row[0] if row else None

    def _assert_routed(self, card, out, *, owner, policy_hop, now,
                       ack, sla_minutes, conn=None, tenant=T1):
        """Each stored fact asserted on its own. `policy_hop` is the
        `(seat, 'governed_by', policy)` step the record must carry, or
        None when it must carry no `governed_by` step at all."""
        state, events = self._stored(card, conn, tenant)
        with self.subTest("routed, not refused and not raised"):
            self.assertIsInstance(out, Assignment)
        with self.subTest("card state: owner assigned"):
            self.assertEqual(state, ("active", "owner_assigned",
                                     "impact_assessing"))
        with self.subTest("exactly one staged record, route.resolved"):
            self.assertEqual([lit for lit, _ in events], ["route.resolved"])
        if not events or events[0][0] != "route.resolved":
            self.fail(f"no route.resolved record was staged: {events!r}; "
                      f"route_card gave {out!r}")
        payload = events[0][1]
        with self.subTest("owner"):
            self.assertEqual(payload.get("owner_ref"), owner)
        governed = [step for step in payload.get("rule_path", [])
                    if step[1] == "governed_by"]
        with self.subTest("policy hop"):
            if policy_hop is None:
                self.assertEqual(
                    governed, [],
                    "the record names a governing policy for a seat no "
                    "policy governs, so the reason sealed for its clock "
                    "is false")
            else:
                self.assertEqual(governed, [list(policy_hop)])
        want_deadline = now + ack
        with self.subTest("ack deadline: the exact stored text"):
            self.assertEqual(payload.get("ack_deadline"),
                             want_deadline.isoformat())
        with self.subTest("ack deadline: the instant, counted from the "
                          "passed clock"):
            got = datetime.fromisoformat(payload["ack_deadline"])
            self.assertIsNotNone(got.tzinfo, "a deadline without a zone")
            self.assertEqual(got - now, ack)
        with self.subTest("resolution duration: an int, exactly"):
            got = payload.get("accepted_sla_minutes")
            self.assertIs(type(got), int, f"stored as {got!r}")
            self.assertEqual(got, sla_minutes)
        return payload

    # -- issue 956's two cases ---------------------------------------------

    def test_a_seat_NO_policy_governs_keeps_the_TIGHTEST_clock(self):
        """F9, F8, F6, F7 on issue 956's first case. `urgent` is the band
        every seeded policy names, so the only reason for the fallback here
        is the missing policy."""
        card, out = self._route(UNGOVERNED_ASSET, "urgent")
        self._assert_routed(card, out, owner=UNGOVERNED_SEAT,
                            policy_hop=None, now=NOW, ack=TIGHTEST_ACK,
                            sla_minutes=TIGHTEST_SLA_MINUTES)

    def test_a_governed_seat_whose_policy_OMITS_the_urgency_keeps_the_TIGHTEST_clock(self):
        """F2, and F5 for case 2, on issue 956's second case: the policy
        names `routine` only, the report is `critical`, and the seat's
        backup is governed by a policy that DOES name `critical`, loosely.
        The owner's policy hop is recorded, because the seat is governed;
        the clock is still the tightest, not the backup's."""
        card, out = self._route(ROUTINE_ONLY_ASSET, "critical")
        payload = self._assert_routed(
            card, out, owner=ROUTINE_ONLY_SEAT,
            policy_hop=(ROUTINE_ONLY_SEAT, "governed_by", ROUTINE_ONLY_POLICY),
            now=NOW, ack=TIGHTEST_ACK, sla_minutes=TIGHTEST_SLA_MINUTES)
        with self.subTest("the backup is the seat with the loose policy"):
            self.assertEqual(payload.get("backups"), [ROUTINE_ONLY_BACKUP])

    # -- the neighbours that make the two cases mean something -------------

    def test_the_same_governed_seat_with_its_urgency_NAMED_gets_its_policy_clock(self):
        """F3: the fallback is for an absent policy or an absent urgency,
        never a blanket. Without this, a resolver that always returned
        the tightest clock would pass both cases above."""
        card, out = self._route(ROUTINE_ONLY_ASSET, "routine")
        self._assert_routed(
            card, out, owner=ROUTINE_ONLY_SEAT,
            policy_hop=(ROUTINE_ONLY_SEAT, "governed_by", ROUTINE_ONLY_POLICY),
            now=NOW, ack=timedelta(minutes=60), sla_minutes=600)

    def test_the_fallback_is_NO_LOOSER_than_the_tightest_policy_clock_on_the_campus(self):
        """F1, as a relation the campus's own policies decide: whatever the
        campus's tightest configured clock is, a report on a seat no policy
        governs is never watched more slowly than that."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT attrs FROM graph.nodes WHERE release_id = %s "
                "AND node_type = 'escalation_policy'", (self.release,))
            policies = [r[0] for r in cur.fetchall()]
        acks = [v for p in policies for v in (p.get("ack_minutes") or {}).values()]
        slas = [v for p in policies for v in (p.get("sla_minutes") or {}).values()]
        self.assertTrue(acks and slas,
                        "the campus has no policy clock to compare with, so "
                        "this relation would hold vacuously")
        card, out = self._route(UNGOVERNED_ASSET, "routine")
        payload = self._newest_seal(card)
        self.assertIsNotNone(payload, f"not routed: {out!r}")
        with self.subTest("acknowledgment"):
            self.assertLessEqual(
                datetime.fromisoformat(payload["ack_deadline"]) - NOW,
                timedelta(minutes=min(acks)))
        with self.subTest("resolution"):
            self.assertLessEqual(payload["accepted_sla_minutes"], min(slas))

    def test_an_ungoverned_owner_does_NOT_borrow_its_governed_backups_policy(self):
        """F5: two seats in one route. The owner has no policy; its backup
        has a loose one. The clock is the owner's (the tightest), and the
        record names no governing policy for the owner."""
        card, out = self._route(BORROW_ASSET, "urgent")
        payload = self._assert_routed(
            card, out, owner=BORROW_OWNER, policy_hop=None, now=NOW,
            ack=TIGHTEST_ACK, sla_minutes=TIGHTEST_SLA_MINUTES)
        with self.subTest("the backup is the governed seat"):
            self.assertEqual(payload.get("backups"), [BORROW_BACKUP])

    def test_after_hours_the_UNGOVERNED_on_call_seat_that_answers_keeps_the_TIGHTEST_clock(self):
        """F5 after hours, through the route's calendar seam (the window is
        passed in, never read from a clock). At night the governed day desk
        the route reaches first is dark, and the on-call seat that answers
        has no policy: the report gets 5 and 30, not the day desk's 120 and
        2880, and the record names no governing policy. In business hours
        the same route stops at the day desk and gets its policy's clock,
        which shows the day desk's numbers would be visible here."""
        card, out = self._route(NIGHT_ASSET, "critical", now=ODD,
                                window="after_hours")
        payload = self._assert_routed(
            card, out, owner=NIGHT_ONCALL, policy_hop=None, now=ODD,
            ack=TIGHTEST_ACK, sla_minutes=TIGHTEST_SLA_MINUTES)
        with self.subTest("the fall from the dark day desk is recorded"):
            self.assertIn([DAY_DESK, "backup_to", NIGHT_ONCALL],
                          payload.get("rule_path", []))
        card, out = self._route(NIGHT_ASSET, "critical", now=ODD,
                                window="business_hours")
        self._assert_routed(
            card, out, owner=DAY_DESK,
            policy_hop=(DAY_DESK, "governed_by", LOOSE_POLICY), now=ODD,
            ack=timedelta(minutes=120), sla_minutes=2880)

    def test_a_policy_added_AFTER_routing_does_not_move_the_stored_clock(self):
        """F4. What main does, held: the clock is sealed at routing. A
        policy that later governs the seat changes the clock of the NEXT
        routing only. The card already routed keeps its stored records,
        its newest `route.resolved` (the one escalation reads) and its
        state, read AFTER the next routing has run, so a routing that seals
        the earlier card anew is seen."""
        card, out = self._route(LATER_ASSET, "urgent")
        first = self._assert_routed(
            card, out, owner=LATER_SEAT, policy_hop=None, now=NOW,
            ack=TIGHTEST_ACK, sla_minutes=TIGHTEST_SLA_MINUTES)
        before = self._stored(card)

        with self.conn.cursor() as cur:
            _edge(cur, T1, self.release, self.ontology, "governed_by",
                  LATER_SEAT, LOOSE_POLICY)

        later = NOW + timedelta(days=2, hours=5, seconds=13,
                                microseconds=271)
        card2, out2 = self._route(LATER_ASSET, "urgent", now=later)
        self._assert_routed(
            card2, out2, owner=LATER_SEAT,
            policy_hop=(LATER_SEAT, "governed_by", LOOSE_POLICY),
            now=later, ack=timedelta(minutes=120), sla_minutes=2880)
        with self.subTest("after the next routing: the first card's "
                          "records and state are unchanged"):
            self.assertEqual(self._stored(card), before)
        with self.subTest("after the next routing: the first card's newest "
                          "route.resolved is the one sealed at its routing"):
            self.assertEqual(self._newest_seal(card), first)

    def test_the_deadline_counts_from_the_PASSED_clock_at_two_instants(self):
        """F6 and F7: two routings of the same ungoverned seat at two passed
        clocks, seventeen days apart and both long before the wall clock;
        the second carries seconds and microseconds. Each deadline is its
        own passed clock plus exactly 300 seconds, to the microsecond."""
        for now in (NOW, ODD):
            with self.subTest(now=now.isoformat()):
                card, out = self._route(UNGOVERNED_ASSET, "elevated",
                                        now=now)
                self._assert_routed(card, out, owner=UNGOVERNED_SEAT,
                                    policy_hop=None, now=now,
                                    ack=TIGHTEST_ACK,
                                    sla_minutes=TIGHTEST_SLA_MINUTES)

    def test_a_HALF_named_policy_for_the_urgency_keeps_the_TIGHTEST_clock(self):
        """F11, issue case 2's own guard. One policy names an acknowledgment
        for `critical` and no resolution; its mirror names a resolution and
        no acknowledgment. Each named number is looser than the tightest
        pair, so falling back on both is the protective direction here: a
        `critical` report on either seat is routed, on 5 and 30, with the
        seat's policy hop recorded. (A named number TIGHTER than the
        fallback is the reviewer's open finding on pull request 1001, not
        held here.)"""
        for asset, seat, policy in (
                (ACK_ONLY_ASSET, ACK_ONLY_SEAT, ACK_ONLY_POLICY),
                (SLA_ONLY_ASSET, SLA_ONLY_SEAT, SLA_ONLY_POLICY)):
            with self.subTest(policy=policy):
                card, out = self._route(asset, "critical", now=ODD)
                self._assert_routed(
                    card, out, owner=seat,
                    policy_hop=(seat, "governed_by", policy), now=ODD,
                    ack=TIGHTEST_ACK, sla_minutes=TIGHTEST_SLA_MINUTES)

    def test_a_seat_a_NEWER_release_took_out_of_its_policy_keeps_the_TIGHTEST_clock(self):
        """F10, on a fictional campus of its own. The older release governs
        the seat with a loose policy; the release in force (the newer) keeps
        the seat and the policy node and drops the `governed_by` edge. A
        report routed under the release in force gets 5 and 30, names no
        governing policy, and records the release it routed on."""
        card, out = self._route(RETIRED_ASSET, "critical", now=ODD,
                                conn=self.conn2, tenant=T2)
        payload = self._assert_routed(
            card, out, owner=RETIRED_SEAT, policy_hop=None, now=ODD,
            ack=TIGHTEST_ACK, sla_minutes=TIGHTEST_SLA_MINUTES,
            conn=self.conn2, tenant=T2)
        with self.subTest("routed on the release in force"):
            self.assertEqual(payload.get("graph_release"), NEW_RELEASE)


if __name__ == "__main__":
    unittest.main()
