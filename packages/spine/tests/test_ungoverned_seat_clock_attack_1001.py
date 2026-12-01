# Attack on pull request 1001 (issue 956): the witness of the clock of a
# report routed to a seat no policy governs.
#
# The product on main already keeps the decided clock (5 minutes to
# acknowledge, 30 to resolve). What is attacked here is the WITNESS: each
# test below applies one break of the routing code in this process, shows on
# its own fictional campus that the break admits a looser clock (or no
# clock), and then runs `UngovernedSeatClockTest` under that same break. A
# witness that stays green while the clock it guards has loosened is the
# finding; the test fails until the witness goes red under the break.
#
# BLOCKING (each a looser clock the witness cannot see):
#   1. F4, a test that cannot fail: the "stored record unchanged" check of
#      `test_a_policy_added_AFTER_routing_does_not_move_the_stored_clock`
#      (test_ungoverned_seat_clock.py:302-304) runs BEFORE the second
#      routing (:306), so no routing code has run since the policy was
#      added. A later routing that stages a newer `route.resolved` for the
#      earlier card moves the clock the escalation arm reads (the newest
#      seal, escalation.py's routed arm) and the witness stays green.
#   2. F7, whole-minute clocks: both passed clocks (:49, :316) fall on a
#      whole minute, so a deadline rounded UP to the minute (up to 59 s
#      looser) is invisible.
#   3. The clock borrowed from another seat of the route: every routing
#      passes calendar_window="business_hours" (:159), no fixture seat has a
#      rota, and the case-2 seat has no backup (:120-132). (a) Taking the
#      clock from the seat reached first instead of the seat that answers
#      (resolve.py:206, `owner` -> `found`) puts a report on an ungoverned
#      on-call seat on the dark day desk's loose clock; (b) a case-2 owner
#      borrowing its backup's policy for the urgency its own omits gets
#      that policy's loose clock instead of the tightest.
#   4. Issue case 1 across releases: the witness has one release (:84-87).
#      Reading `governed_by` from any release (resolve.py:367-370 without
#      `release_id = %s`) gives a seat no policy governs in the release in
#      force the policy an earlier release gave it.
#   5. Issue case 2's own guard: no fixture policy is half-named (:93-108).
#      `if ack is None or sla is None` (resolve.py:407) turned to `and`
#      makes routing raise for a half-named policy (the report stays
#      triaged, on no route clock); a per-key fallback keeps the policy's
#      own looser acknowledgment. Both pass the witness.
# OPEN:
#   6. A half-named policy whose acknowledgment is TIGHTER than the fallback
#      is loosened to 5 minutes by main (resolve.py:405-411).
#
# Fictional campus only; every clock is passed in.
import dataclasses
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine.route import apply as route_apply  # noqa: E402
from packages.spine.route import resolve as route_resolve  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_ungoverned_seat_clock as witness  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 8, 3, 9, 0, tzinfo=timezone.utc)
CLASS = "access.entrance"
_PROV = Jsonb({"source_document": "attack-1001", "page": 0,
               "ingestion_run": "attack-1001"})
LOOSE = {"ack_minutes": {"emergency": 120, "urgent": 120, "normal": 120,
                         "critical": 120, "routine": 120},
         "sla_minutes": {"emergency": 2880, "urgent": 2880, "normal": 2880,
                         "critical": 2880, "routine": 2880}}


# -- the breaks, each a routing-code change applied in this process --------

_real_commit = route_apply.commit_action
_real_resolve = route_apply.resolve
_real_one_hop = route_resolve._one_hop
_real_clocks = route_resolve._clocks


def _reseal_the_seats_earlier_cards(*args, **kwargs):
    """Break 1: after sealing a routing, stage a newer `route.resolved`, with
    the new clock, for every earlier card routed to the same seat."""
    out = _real_commit(*args, **kwargs)
    conn, tenant_id, card_id, action, payload = args[:5]
    if action == "routing_success":
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) SELECT s.tenant_id, s.card_id, "
                "'route.resolved', s.payload || jsonb_build_object("
                "'ack_deadline', %s::text, 'accepted_sla_minutes', %s::int) "
                "FROM spine.event_staging s WHERE s.tenant_id = %s "
                "AND s.literal = 'route.resolved' "
                "AND s.payload->>'owner_ref' = %s AND s.card_id <> %s",
                (payload["ack_deadline"], payload["accepted_sla_minutes"],
                 tenant_id, payload["owner_ref"], card_id))
    return out


def _deadline_rounded_up_to_the_minute(*args, **kwargs):
    """Break 2: the deadline rounded UP to the next whole minute."""
    out = _real_resolve(*args, **kwargs)
    if isinstance(out, Assignment):
        due = out.ack_deadline
        if due.second or due.microsecond:
            due = due.replace(second=0, microsecond=0) + timedelta(minutes=1)
        out = dataclasses.replace(out, ack_deadline=due)
    return out


def _policy_of_the_seat_first_reached(cur, release_id, start, edge_type,
                                      walkable, path):
    """Break 3 (resolve.py:206, `owner` -> `found`): the governing policy is
    looked up on the seat the route reached first, not the seat that
    answers in the window."""
    found = next((step[2] for step in path if step[1] == "route_to"), start)
    return _real_one_hop(cur, release_id, found, edge_type, walkable, path)


def _clocks_borrowing_a_backups_policy(cur, release_id, policy, urgency):
    """Break 3b: for an urgency the owner's policy omits, the clock of the
    first backup whose policy names it."""
    if policy is not None:
        cur.execute("SELECT attrs FROM graph.nodes WHERE release_id = %s "
                    "AND node_id = %s", (release_id, policy))
        row = cur.fetchone()
        attrs = row[0] if row else {}
        if ((attrs.get("ack_minutes") or {}).get(urgency) is None
                or (attrs.get("sla_minutes") or {}).get(urgency) is None):
            cur.execute(
                "SELECT n.attrs FROM graph.edges g "
                "JOIN graph.edges b ON b.release_id = g.release_id "
                "  AND b.src_node = g.src_node AND b.edge_type = 'backup_to' "
                "JOIN graph.edges bg ON bg.release_id = b.release_id "
                "  AND bg.src_node = b.dst_node "
                "  AND bg.edge_type = 'governed_by' "
                "JOIN graph.nodes n ON n.release_id = bg.release_id "
                "  AND n.node_id = bg.dst_node "
                "WHERE g.release_id = %s AND g.edge_type = 'governed_by' "
                "  AND g.dst_node = %s", (release_id, policy))
            for (other,) in cur.fetchall():
                ack = (other.get("ack_minutes") or {}).get(urgency)
                sla = (other.get("sla_minutes") or {}).get(urgency)
                if ack is not None and sla is not None:
                    return timedelta(minutes=ack), timedelta(minutes=sla)
    return _real_clocks(cur, release_id, policy, urgency)


def _policy_from_any_release(cur, release_id, start, edge_type, walkable,
                             path):
    """Break 4 (resolve.py:367-370 without `release_id = %s`)."""
    if edge_type not in walkable:
        return None
    cur.execute("SELECT dst_node FROM graph.edges WHERE src_node = %s "
                "AND edge_type = %s ORDER BY dst_node LIMIT 1",
                (start, edge_type))
    row = cur.fetchone()
    if row is None:
        return None
    path.append((start, edge_type, row[0]))
    return row[0]


def _clocks_falling_back_only_when_BOTH_are_missing(cur, release_id, policy,
                                                    urgency):
    """Break 5a (resolve.py:407, `or` -> `and`)."""
    if policy is None:
        return route_resolve._UNGOVERNED_ACK, route_resolve._UNGOVERNED_SLA
    cur.execute("SELECT attrs FROM graph.nodes WHERE release_id = %s "
                "AND node_id = %s", (release_id, policy))
    row = cur.fetchone()
    attrs = row[0] if row else {}
    ack = (attrs.get("ack_minutes") or {}).get(urgency)
    sla = (attrs.get("sla_minutes") or {}).get(urgency)
    if ack is None and sla is None:
        return route_resolve._UNGOVERNED_ACK, route_resolve._UNGOVERNED_SLA
    return timedelta(minutes=ack), timedelta(minutes=sla)


def _clocks_falling_back_per_number(cur, release_id, policy, urgency):
    """Break 5b: each named number kept, only the missing one falls back."""
    if policy is None:
        return route_resolve._UNGOVERNED_ACK, route_resolve._UNGOVERNED_SLA
    cur.execute("SELECT attrs FROM graph.nodes WHERE release_id = %s "
                "AND node_id = %s", (release_id, policy))
    row = cur.fetchone()
    attrs = row[0] if row else {}
    ack = (attrs.get("ack_minutes") or {}).get(urgency)
    sla = (attrs.get("sla_minutes") or {}).get(urgency)
    return (timedelta(minutes=ack) if ack is not None
            else route_resolve._UNGOVERNED_ACK,
            timedelta(minutes=sla) if sla is not None
            else route_resolve._UNGOVERNED_SLA)


class WitnessUnderBreaksTest(unittest.TestCase):
    """Each test: the break admits a looser clock on this module's own
    campus (the control), and the witness must go red under it."""

    # -- a fictional campus of this test's own -----------------------------

    def _campus(self):
        db_util.start_db()
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1", (T1,))
            release, ontology = cur.fetchone()
        return conn, release, ontology

    @staticmethod
    def _node(conn, release, ontology, node_id, node_type, attrs=None):
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance, attrs) "
                "VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                (T1, release, ontology, node_id, node_type, node_id, _PROV,
                 Jsonb(attrs or {})))

    @staticmethod
    def _edge(conn, release, ontology, edge_type, src, dst, attrs=None):
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) "
                "VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                (T1, release, ontology, edge_type, src, dst, _PROV,
                 Jsonb(attrs or {})))

    @staticmethod
    def _route(conn, asset, urgency, now=NOW, window="business_hours"):
        with conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        route_apply.route_card(conn, tenant_id=T1, card_id=card,
                               issue_class=CLASS, entities=[asset],
                               urgency=urgency, calendar_window=window,
                               now=now)
        return card

    @staticmethod
    def _newest_seal(conn, card):
        """The `route.resolved` the escalation's routed arm reads: newest
        first, as escalation.py orders it."""
        with conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'route.resolved' "
                "ORDER BY created_at DESC, staging_seq DESC LIMIT 1",
                (T1, card))
            row = cur.fetchone()
        return row[0] if row else None

    @staticmethod
    def _ack(payload, now):
        return datetime.fromisoformat(payload["ack_deadline"]) - now

    # -- the witness, run under the break ----------------------------------

    def _assert_the_witness_goes_red(self, why):
        suite = unittest.TestLoader().loadTestsFromTestCase(
            witness.UngovernedSeatClockTest)
        result = unittest.TestResult()
        suite.run(result)
        fixture = [t.id() for t, _ in result.errors
                   if "UngovernedSeatClockTest.test_" not in t.id()]
        self.assertEqual(fixture, [], "the witness did not run at all, so "
                         "its colour under the break says nothing")
        self.assertGreater(result.testsRun, 0)
        red = [t.id() for t, _ in result.failures + result.errors
               if "UngovernedSeatClockTest.test_" in t.id()]
        self.assertTrue(red, f"the witness stayed GREEN under the break: "
                        f"{why}")

    # -- 1. F4 ---------------------------------------------------------------

    def test_F4_a_later_routing_that_RESEALS_the_earlier_card_turns_the_witness_red(self):
        """BLOCKING. Fault: test_ungoverned_seat_clock.py:302-304 compares
        the first card's record before the second routing (:306), when no
        routing code has run since the policy was added, so that sub-test
        cannot fail from product code (the description says so, and gives
        the wrong reason: the record is append-only, but a NEWER seal moves
        the clock the routed-unassigned arm reads). A person whose report
        was routed to an ungoverned seat on a 5-minute clock is silently
        moved to the new policy's 120 minutes by the next report on that
        seat, and nobody is told she waits."""
        conn, release, ontology = self._campus()
        for node, kind, attrs in (("asset-zz-f4-sign", "asset", None),
                                  ("seat-zz-f4-desk", "duty_seat", None),
                                  ("policy-zz-f4-loose", "escalation_policy",
                                   LOOSE)):
            self._node(conn, release, ontology, node, kind, attrs)
        self._edge(conn, release, ontology, "route_to", "asset-zz-f4-sign",
                   "seat-zz-f4-desk", {"issue_class": CLASS})
        later = NOW + timedelta(days=2, hours=5)
        with mock.patch.object(route_apply, "commit_action",
                               _reseal_the_seats_earlier_cards):
            first = self._route(conn, "asset-zz-f4-sign", "urgent")
            self.assertEqual(self._ack(self._newest_seal(conn, first), NOW),
                             timedelta(minutes=5))
            self._edge(conn, release, ontology, "governed_by",
                       "seat-zz-f4-desk", "policy-zz-f4-loose")
            self._route(conn, "asset-zz-f4-sign", "urgent", now=later)
            moved = self._newest_seal(conn, first)
            self.assertEqual(datetime.fromisoformat(moved["ack_deadline"]),
                             later + timedelta(minutes=120),
                             "control: the break did not move the first "
                             "card's clock")
            conn.close()
            self._assert_the_witness_goes_red(
                "a later routing staged a newer route.resolved for the card "
                "already routed, moving its clock from 5 to 120 minutes "
                "(F4), and the witness compared the record before it ran")

    # -- 2. F7 ---------------------------------------------------------------

    def test_F7_a_deadline_rounded_UP_to_the_minute_turns_the_witness_red(self):
        """BLOCKING. Fault: test_ungoverned_seat_clock.py:49 and :316, the
        only two passed clocks, both on a whole minute, so F7's "a deadline
        off by a second" is not witnessed for any clock that carries
        seconds, which is every real one. A person's 5-minute clock runs up
        to 59 seconds late, on every report."""
        conn, release, ontology = self._campus()
        self._node(conn, release, ontology, "asset-zz-f7-kiosk", "asset")
        self._node(conn, release, ontology, "seat-zz-f7-desk", "duty_seat")
        self._edge(conn, release, ontology, "route_to", "asset-zz-f7-kiosk",
                   "seat-zz-f7-desk", {"issue_class": CLASS})
        at = NOW + timedelta(seconds=17, microseconds=250000)
        with mock.patch.object(route_apply, "resolve",
                               _deadline_rounded_up_to_the_minute):
            card = self._route(conn, "asset-zz-f7-kiosk", "critical", now=at)
            self.assertEqual(self._ack(self._newest_seal(conn, card), at),
                             timedelta(minutes=5, seconds=42,
                                       microseconds=750000),
                             "control: the break did not loosen the clock")
            conn.close()
            self._assert_the_witness_goes_red(
                "the deadline was rounded up to the next whole minute, and "
                "both of the witness's clocks sit on a whole minute")

    # -- 3. issue case 1 after hours -----------------------------------------

    def test_after_hours_an_UNGOVERNED_on_call_seat_on_the_dark_day_seats_policy_turns_the_witness_red(self):
        """BLOCKING. Fault: test_ungoverned_seat_clock.py:159 routes every
        report in business hours and no fixture seat has a rota, so the
        seat that answers is always the seat reached first; the guarded
        line is resolve.py:206. A report made at night, routed to an
        on-call seat no policy governs, is held to the closed day desk's
        two-hour clock instead of 5 minutes, at the hour nobody else is
        watching."""
        conn, release, ontology = self._campus()
        for node, kind, attrs in (
                ("asset-zz-night-gate", "asset", None),
                ("seat-zz-day-desk", "duty_seat", None),
                ("seat-zz-night-oncall", "duty_seat", None),
                ("policy-zz-day-loose", "escalation_policy", LOOSE)):
            self._node(conn, release, ontology, node, kind, attrs)
        for edge in (
                ("route_to", "asset-zz-night-gate", "seat-zz-day-desk",
                 {"issue_class": CLASS}),
                ("governed_by", "seat-zz-day-desk", "policy-zz-day-loose",
                 None),
                ("backup_to", "seat-zz-day-desk", "seat-zz-night-oncall",
                 None),
                ("scheduled_at", "seat-zz-day-desk", "cal-business-hours",
                 None),
                ("scheduled_at", "seat-zz-night-oncall", "cal-after-hours",
                 None)):
            self._edge(conn, release, ontology, *edge)
        main = self._newest_seal(conn, self._route(
            conn, "asset-zz-night-gate", "critical", window="after_hours"))
        self.assertEqual((main["owner_ref"], self._ack(main, NOW)),
                         ("seat-zz-night-oncall", timedelta(minutes=5)),
                         "control: main is not as read")
        with mock.patch.object(route_resolve, "_one_hop",
                               _policy_of_the_seat_first_reached):
            broken = self._newest_seal(conn, self._route(
                conn, "asset-zz-night-gate", "critical",
                window="after_hours"))
            self.assertEqual((broken["owner_ref"], self._ack(broken, NOW)),
                             ("seat-zz-night-oncall", timedelta(minutes=120)),
                             "control: the break did not loosen the clock")
            conn.close()
            self._assert_the_witness_goes_red(
                "the clock came from the dark day desk's policy while the "
                "owner is the ungoverned on-call seat")

    def test_case_2_an_owner_BORROWING_its_backups_policy_for_the_urgency_its_own_omits_turns_the_witness_red(self):
        """BLOCKING (finding 3, second half). Fault: the case-2 seat of the
        witness has no backup (test_ungoverned_seat_clock.py:120-132), so
        F5's "the owner borrows its backup's policy" is held only for an
        owner with no policy at all, never for issue case 2. A critical
        report on a seat whose policy does not name `critical` is held to
        its backup's two hours instead of the decided 5 minutes."""
        conn, release, ontology = self._campus()
        for node, kind, attrs in (
                ("asset-zz-b2-ramp", "asset", None),
                ("seat-zz-b2-desk", "duty_seat", None),
                ("seat-zz-b2-backup", "duty_seat", None),
                ("policy-zz-b2-normal-only", "escalation_policy",
                 {"ack_minutes": {"normal": 60},
                  "sla_minutes": {"normal": 600}}),
                ("policy-zz-b2-loose", "escalation_policy", LOOSE)):
            self._node(conn, release, ontology, node, kind, attrs)
        for edge in (
                ("route_to", "asset-zz-b2-ramp", "seat-zz-b2-desk",
                 {"issue_class": CLASS}),
                ("governed_by", "seat-zz-b2-desk", "policy-zz-b2-normal-only",
                 None),
                ("backup_to", "seat-zz-b2-desk", "seat-zz-b2-backup", None),
                ("governed_by", "seat-zz-b2-backup", "policy-zz-b2-loose",
                 None)):
            self._edge(conn, release, ontology, *edge)
        main = self._newest_seal(conn, self._route(conn, "asset-zz-b2-ramp",
                                                   "critical"))
        self.assertEqual((main["owner_ref"], self._ack(main, NOW)),
                         ("seat-zz-b2-desk", timedelta(minutes=5)),
                         "control: main is not as read")
        with mock.patch.object(route_resolve, "_clocks",
                               _clocks_borrowing_a_backups_policy):
            broken = self._newest_seal(conn, self._route(
                conn, "asset-zz-b2-ramp", "critical"))
            self.assertEqual((broken["owner_ref"], self._ack(broken, NOW)),
                             ("seat-zz-b2-desk", timedelta(minutes=120)),
                             "control: the break did not loosen the clock")
            conn.close()
            self._assert_the_witness_goes_red(
                "a case-2 owner took its backup's policy for the urgency its "
                "own policy omits")

    # -- 4. issue case 1 across releases -------------------------------------

    def test_a_seat_UNGOVERNED_in_the_release_in_force_on_an_earlier_releases_policy_turns_the_witness_red(self):
        """BLOCKING. Fault: the witness builds one release
        (test_ungoverned_seat_clock.py:84-87), so it cannot tell "governed
        in the release in force" from "governed in some release"; the
        guarded clause is `release_id = %s` at resolve.py:367-370. When a
        campus ratifies a release that takes a seat out of its policy (the
        way a real campus changes its graph, as the description says), a
        report to that seat is held to the retired policy's two hours."""
        conn, release, ontology = self._campus()
        newer = "meridian-ridge-graph/v1-attack-1001"
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','attack-1001',"
                "'2026-08-04','a release that takes a seat out of its "
                "policy')", (newer,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,'{}')",
                (T1, newer, ontology))
        for rel in (release, newer):
            self._node(conn, rel, ontology, "asset-zz-rel-door", "asset")
            self._node(conn, rel, ontology, "seat-zz-rel-desk", "duty_seat")
            self._node(conn, rel, ontology, "policy-zz-rel-loose",
                       "escalation_policy", LOOSE)
            self._edge(conn, rel, ontology, "route_to", "asset-zz-rel-door",
                       "seat-zz-rel-desk", {"issue_class": CLASS})
        self._edge(conn, release, ontology, "governed_by", "seat-zz-rel-desk",
                   "policy-zz-rel-loose")
        main = self._newest_seal(conn, self._route(conn, "asset-zz-rel-door",
                                                   "critical"))
        self.assertEqual((main["graph_release"], self._ack(main, NOW)),
                         (newer, timedelta(minutes=5)),
                         "control: main is not as read")
        with mock.patch.object(route_resolve, "_one_hop",
                               _policy_from_any_release):
            broken = self._newest_seal(conn, self._route(
                conn, "asset-zz-rel-door", "critical"))
            self.assertEqual((broken["graph_release"], self._ack(broken, NOW)),
                             (newer, timedelta(minutes=120)),
                             "control: the break did not loosen the clock")
            conn.close()
            self._assert_the_witness_goes_red(
                "the seat's policy was read from a release not in force")

    # -- 5. issue case 2's own guard ----------------------------------------

    def test_case_2_a_HALF_named_policy_with_its_guard_broken_turns_the_witness_red(self):
        """BLOCKING. Fault: resolve.py:407 (`if ack is None or sla is
        None`) is the line that implements issue case 2, and the witness
        has no policy that names an urgency in one map and not the other
        (test_ungoverned_seat_clock.py:93-108); the description declares
        it, and it breaks the issue's "a changed deadline must fail the
        relevant witness" for a policy with a missing urgency entry. With
        `and`, a report on such a seat is not routed at all (it stays
        triaged, on no route clock); with a per-number fallback it is held
        to the policy's own 60 minutes instead of 5."""
        conn, release, ontology = self._campus()
        half = {"ack_minutes": {"critical": 60}, "sla_minutes": {}}
        for node, kind, attrs in (("asset-zz-half-bollard", "asset", None),
                                  ("seat-zz-half-desk", "duty_seat", None),
                                  ("policy-zz-half", "escalation_policy",
                                   half)):
            self._node(conn, release, ontology, node, kind, attrs)
        self._edge(conn, release, ontology, "route_to",
                   "asset-zz-half-bollard", "seat-zz-half-desk",
                   {"issue_class": CLASS})
        self._edge(conn, release, ontology, "governed_by",
                   "seat-zz-half-desk", "policy-zz-half")
        main = self._newest_seal(conn, self._route(
            conn, "asset-zz-half-bollard", "critical"))
        self.assertEqual((self._ack(main, NOW), main["accepted_sla_minutes"]),
                         (timedelta(minutes=5), 30),
                         "control: main is not as read")
        with mock.patch.object(route_resolve, "_clocks",
                               _clocks_falling_back_only_when_BOTH_are_missing):
            with self.assertRaises(TypeError, msg="control: the break routed"):
                self._route(conn, "asset-zz-half-bollard", "critical")
        with mock.patch.object(route_resolve, "_clocks",
                               _clocks_falling_back_per_number):
            kept = self._newest_seal(conn, self._route(
                conn, "asset-zz-half-bollard", "critical"))
            self.assertEqual(self._ack(kept, NOW), timedelta(minutes=60),
                             "control: the break did not loosen the clock")
        conn.close()
        for name, broken in (
                ("or -> and", _clocks_falling_back_only_when_BOTH_are_missing),
                ("per number", _clocks_falling_back_per_number)):
            with self.subTest(name), \
                    mock.patch.object(route_resolve, "_clocks", broken):
                self._assert_the_witness_goes_red(
                    f"issue case 2's guard broken ({name}) for a policy that "
                    "names the urgency in one map only")


class HalfNamedPolicyOpenTest(unittest.TestCase):
    """6. OPEN: main loosens a half-named policy's tighter acknowledgment."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1", (T1,))
            release, ontology = cur.fetchone()
            tight = {"ack_minutes": {"critical": 2}, "sla_minutes": {}}
            for node, kind, attrs in (
                    ("asset-zz-tight-door", "asset", {}),
                    ("seat-zz-tight-desk", "duty_seat", {}),
                    ("policy-zz-tight-half", "escalation_policy", tight)):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, attrs) "
                    "VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                    (T1, release, ontology, node, kind, node, _PROV,
                     Jsonb(attrs)))
            for edge_type, src, dst, attrs in (
                    ("route_to", "asset-zz-tight-door", "seat-zz-tight-desk",
                     {"issue_class": CLASS}),
                    ("governed_by", "seat-zz-tight-desk",
                     "policy-zz-tight-half", {})):
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance, attrs) "
                    "VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                    (T1, release, ontology, edge_type, src, dst, _PROV,
                     Jsonb(attrs)))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    @unittest.expectedFailure
    def test_a_half_named_policy_never_LOOSENS_its_own_named_acknowledgment(self):
        """EXPECTED_FAILURE: #1194, waits for `_clocks` to keep a named acknowledgment that is tighter than the fallback when the policy names no resolution clock for the urgency; reachable only on a campus whose policy names an acknowledgment under 5 minutes without a resolution clock for that urgency, which the fictional campus does not have (its tightest named acknowledgment is 5 minutes).
        EXPECTED_FAILURE_PATH: packages/spine/route/resolve.py

        Fault: resolve.py:405-411 falls back on BOTH numbers when either is
        missing, so a policy that says "acknowledge a critical report in 2
        minutes" and names no resolution clock gets 5 minutes, against the
        function's own rule ("not a reason to invent a generous clock ...
        the tightest"). The person who reported waits more than twice as
        long as her seat's own policy says before anyone is told."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        route_apply.route_card(self.conn, tenant_id=T1, card_id=card,
                               issue_class=CLASS,
                               entities=["asset-zz-tight-door"],
                               urgency="critical",
                               calendar_window="business_hours", now=NOW)
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s "
                        "AND literal = 'route.resolved'", (T1, card))
            payload = cur.fetchone()[0]
        self.assertLessEqual(
            datetime.fromisoformat(payload["ack_deadline"]) - NOW,
            timedelta(minutes=2),
            "the policy's own 2-minute acknowledgment was loosened")


if __name__ == "__main__":
    unittest.main()
