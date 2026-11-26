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
#   F4  a policy added after the card was routed moves the stored clock;
#   F5  two seats in one route, one governed and one not: the ungoverned
#       owner borrows its governed backup's (looser) policy;
#   F6  the deadline is computed from the wall clock, not the passed clock;
#   F7  a different stored value passes because the test compares loosely
#       (a float 30.0 for 30, a deadline off by a second, a naive timestamp);
#   F8  the record names a policy hop that was never walked (or omits one
#       that was), so the reason sealed for the clock is false;
#   F9  the ungoverned seat is refused (routing_exception) instead of
#       routed: the alternative not chosen.
#
# All fixtures are fictional seats and assets added to the fictional
# campus's release in force, in this class's own database.
import pathlib
import sys
import unittest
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
CLASS = "access.entrance"

#: The decided clock, written here as plain numbers rather than imported
#: from the product: a test that reads the product's own constant passes
#: whatever the constant says.
TIGHTEST_ACK = timedelta(seconds=300)
TIGHTEST_SLA_MINUTES = 30

UNGOVERNED_SEAT = "seat-zz-ungoverned-kiosk-desk"
UNGOVERNED_ASSET = "asset-zz-ungoverned-kiosk"
NORMAL_ONLY_SEAT = "seat-zz-normal-only-desk"
NORMAL_ONLY_POLICY = "policy-zz-normal-only"
NORMAL_ONLY_ASSET = "asset-zz-normal-only-gate"
BORROW_OWNER = "seat-zz-ungoverned-with-backup"
BORROW_BACKUP = "seat-zz-governed-backup"
LOOSE_POLICY = "policy-zz-loose"
BORROW_ASSET = "asset-zz-two-seat-bollard"
LATER_SEAT = "seat-zz-governed-later-desk"
LATER_ASSET = "asset-zz-governed-later-sign"

_PROV = Jsonb({"source_document": "issue-956-witness", "page": 0,
               "ingestion_run": "issue-956"})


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
                (UNGOVERNED_ASSET, "asset", {}),
                (UNGOVERNED_SEAT, "duty_seat", {}),
                (NORMAL_ONLY_ASSET, "asset", {}),
                (NORMAL_ONLY_SEAT, "duty_seat", {}),
                # A policy that names ONE urgency only (F2, F3). Its numbers
                # differ from the tightest clock and from every seeded
                # policy, so a value borrowed from anywhere else is visible.
                (NORMAL_ONLY_POLICY, "escalation_policy",
                 {"ack_minutes": {"normal": 60},
                  "sla_minutes": {"normal": 600}}),
                (BORROW_ASSET, "asset", {}),
                (BORROW_OWNER, "duty_seat", {}),
                (BORROW_BACKUP, "duty_seat", {}),
                # A policy LOOSER than the tightest clock for every urgency
                # a report can carry (F4, F5).
                (LOOSE_POLICY, "escalation_policy",
                 {"ack_minutes": {"emergency": 120, "urgent": 120,
                                  "normal": 120},
                  "sla_minutes": {"emergency": 2880, "urgent": 2880,
                                  "normal": 2880}}),
                (LATER_ASSET, "asset", {}),
                (LATER_SEAT, "duty_seat", {}),
            ]
            for node_id, node_type, attrs in nodes:
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, attrs) "
                    "VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                    (T1, cls.release, cls.ontology, node_id, node_type,
                     node_id, _PROV, Jsonb(attrs)))
            edges = [
                ("route_to", UNGOVERNED_ASSET, UNGOVERNED_SEAT,
                 {"issue_class": CLASS}),
                ("route_to", NORMAL_ONLY_ASSET, NORMAL_ONLY_SEAT,
                 {"issue_class": CLASS}),
                ("governed_by", NORMAL_ONLY_SEAT, NORMAL_ONLY_POLICY, {}),
                ("route_to", BORROW_ASSET, BORROW_OWNER,
                 {"issue_class": CLASS}),
                ("backup_to", BORROW_OWNER, BORROW_BACKUP, {}),
                ("governed_by", BORROW_BACKUP, LOOSE_POLICY, {}),
                ("route_to", LATER_ASSET, LATER_SEAT,
                 {"issue_class": CLASS}),
            ]
            for edge in edges:
                cls._edge(cur, *edge)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    @classmethod
    def _edge(cls, cur, edge_type, src, dst, attrs):
        cur.execute(
            "INSERT INTO spine.graph_edges (tenant_id, release_id, "
            "ontology_release, edge_type, src_node, dst_node, "
            "epistemic_class, provenance, attrs) "
            "VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
            (T1, cls.release, cls.ontology, edge_type, src, dst, _PROV,
             Jsonb(attrs)))

    # -- the public entry, and what it stored ------------------------------

    def _route(self, asset, urgency, now=NOW):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        out = route_card(self.conn, tenant_id=T1, card_id=card,
                         issue_class=CLASS, entities=[asset],
                         urgency=urgency, calendar_window="business_hours",
                         now=now)
        return card, out

    def _stored(self, card):
        """The card's state and its staged records, read back from the
        database — never the value `route_card` returned."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve, protect FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s", (T1, card))
            state = cur.fetchone()
            cur.execute("SELECT literal, payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "ORDER BY created_at", (T1, card))
            events = cur.fetchall()
        return state, events

    def _assert_routed(self, card, out, *, owner, policy_hop, now,
                       ack, sla_minutes):
        """Each stored fact asserted on its own. `policy_hop` is the
        `(seat, 'governed_by', policy)` step the record must carry, or
        None when it must carry no `governed_by` step at all."""
        state, events = self._stored(card)
        with self.subTest("routed, not refused"):
            self.assertIsInstance(out, Assignment)
        with self.subTest("card state: owner assigned"):
            self.assertEqual(state, ("active", "owner_assigned",
                                     "impact_assessing"))
        with self.subTest("exactly one staged record, route.resolved"):
            self.assertEqual([lit for lit, _ in events], ["route.resolved"])
        if not events or events[0][0] != "route.resolved":
            self.fail(f"no route.resolved record was staged: {events!r}")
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
        """F9, F8, F6, F7 on issue 956's first case. `urgent` is an
        urgency every seeded policy names, so the only reason for the
        fallback here is the missing policy."""
        card, out = self._route(UNGOVERNED_ASSET, "urgent")
        self._assert_routed(card, out, owner=UNGOVERNED_SEAT,
                            policy_hop=None, now=NOW, ack=TIGHTEST_ACK,
                            sla_minutes=TIGHTEST_SLA_MINUTES)

    def test_a_governed_seat_whose_policy_OMITS_the_urgency_keeps_the_TIGHTEST_clock(self):
        """F2, on issue 956's second case: the policy names `normal` only,
        and the report is an `emergency`. The policy hop IS recorded,
        because the seat is governed; the clock is still the tightest."""
        card, out = self._route(NORMAL_ONLY_ASSET, "emergency")
        self._assert_routed(
            card, out, owner=NORMAL_ONLY_SEAT,
            policy_hop=(NORMAL_ONLY_SEAT, "governed_by", NORMAL_ONLY_POLICY),
            now=NOW, ack=TIGHTEST_ACK, sla_minutes=TIGHTEST_SLA_MINUTES)

    # -- the neighbours that make the two cases mean something -------------

    def test_the_same_governed_seat_with_its_urgency_NAMED_gets_its_policy_clock(self):
        """F3: the fallback is for an absent policy or an absent urgency,
        never a blanket. Without this, a resolver that always returned
        the tightest clock would pass both cases above."""
        card, out = self._route(NORMAL_ONLY_ASSET, "normal")
        self._assert_routed(
            card, out, owner=NORMAL_ONLY_SEAT,
            policy_hop=(NORMAL_ONLY_SEAT, "governed_by", NORMAL_ONLY_POLICY),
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
        card, out = self._route(UNGOVERNED_ASSET, "normal")
        _state, events = self._stored(card)
        payload = events[0][1]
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

    def test_a_policy_added_AFTER_routing_does_not_move_the_stored_clock(self):
        """F4. What main does, held: the clock is sealed at routing. A
        policy that later governs the seat changes the clock of the NEXT
        routing only; the card already routed keeps its stored deadline,
        duration and path, and its state."""
        card, out = self._route(LATER_ASSET, "urgent")
        first = self._assert_routed(
            card, out, owner=LATER_SEAT, policy_hop=None, now=NOW,
            ack=TIGHTEST_ACK, sla_minutes=TIGHTEST_SLA_MINUTES)
        before = self._stored(card)

        with self.conn.cursor() as cur:
            self._edge(cur, "governed_by", LATER_SEAT, LOOSE_POLICY, {})

        with self.subTest("the routed card's stored record is unchanged"):
            self.assertEqual(self._stored(card), before)
            self.assertEqual(self._stored(card)[1][0][1], first)
        later = NOW + timedelta(days=2, hours=5)
        card2, out2 = self._route(LATER_ASSET, "urgent", now=later)
        self._assert_routed(
            card2, out2, owner=LATER_SEAT,
            policy_hop=(LATER_SEAT, "governed_by", LOOSE_POLICY),
            now=later, ack=timedelta(minutes=120), sla_minutes=2880)

    def test_the_deadline_counts_from_the_PASSED_clock_at_two_instants(self):
        """F6: two routings of the same ungoverned seat at two passed
        clocks, seventeen days apart and both long before the wall clock;
        each deadline is its own passed clock plus 300 seconds."""
        for now in (NOW, NOW + timedelta(days=17, hours=3, minutes=7)):
            with self.subTest(now=now.isoformat()):
                card, out = self._route(UNGOVERNED_ASSET, "emergency",
                                        now=now)
                self._assert_routed(card, out, owner=UNGOVERNED_SEAT,
                                    policy_hop=None, now=now,
                                    ack=TIGHTEST_ACK,
                                    sla_minutes=TIGHTEST_SLA_MINUTES)


if __name__ == "__main__":
    unittest.main()
