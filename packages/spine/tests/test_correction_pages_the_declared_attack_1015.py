"""THE ATTACK ON #1015 (issue #560, slice 1), round two: four declared
residents the pull request's own walk does not build, each marked, tasked and
paged on the correction exactly as on the ordinary control.

  * BEA lives in the hall and is also registered somewhere else;
  * COL is registered elsewhere only and declared on the hall's lift, so
    none of her memberships lies on a place the corrected notice reached;
  * OLA lives in a room the hall `contains`;
  * DEE declared a lift two edges from the seed.

A WITNESS, NOT A FINDING. Round one's finding (the description promised that
her correction trace equals the control's) was cured by narrowing the
description; the test that showed it is withdrawn, because the remaining
difference (the mint records every current membership of a NAMED person
with an empty path, `notify/confession.py` steps 2 and 3, unchanged from
main) is main's stated design for a named inclusion and no reader that
decides a task or a page reads it. What stays is that witness: COL and
DEE are the two cases #1015's own module cannot tell apart from a mint that
re-expands to one edge only, or that marks a declared person only when one
of her memberships lies on a reached place (both breaks leave its twelve
tests green and turn this one red).

Every human act is a route and every machine act a worker beat; the fixture
writes are the institution's mirror (graph, memberships, contacts,
declarations, quiet hours). Acts run once in `setUpClass`.
"""
import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# A module, not its classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_living_loop as loop  # noqa: E402

T1, NOW, HALL = loop.T1, loop.NOW, loop.HALL
ROOM = "space-a1015-hall-room"     # inside the hall: `contains`
LIFT = "asset-a1015-hall-lift"     # inside the hall: `contains`
WING = "space-a1015-hall-wing"     # inside the hall: `contains`
WLIFT = "asset-a1015-wing-lift"    # inside the wing: two edges from the seed
ELSE = "space-a1015-elsewhere"     # no edge: the corrected notice never reached it
ONCALL, EP_ONCALL = "a1015-oncall", "+12015550164"
BEA, COL, OLA, DEE = "a1015-bea", "a1015-col", "a1015-ola", "a1015-dee"
THREE = (BEA, COL, OLA)
FOUR = THREE + (DEE,)
EP = {BEA: "+12015550195", COL: "+12015550196", OLA: "+12015550194",
      DEE: "+12015550197"}
#: A fixed far-future expiry, never derived from the wall clock.
EXPIRY = datetime(2099, 1, 1, tzinfo=timezone.utc)


class DeclaredResidentsTheWalkDoesNotBuild(unittest.TestCase):
    maxDiff = None
    _sign_in = loop.LivingLoop._sign_in
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _understanding = loop.LivingLoop._understanding

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)
        try:
            cls._walk(cls())
        except BaseException:
            cls.conn.close()
            db_util.stop_db()
            raise

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _sql(self, query, args=()):
        with self.conn.cursor() as cur:
            cur.execute(query, args)
            return cur.fetchall() if cur.description else None

    def _db_now(self):
        """The database's own clock, for the send clock only: R5 closes a
        channel by comparing `accepted_at` with the database's `now()`."""
        return self._sql("SELECT now()")[0][0]

    def _beat(self):
        out = worker.beat(self.conn, tenant_id=T1, adapter=loop.FakeWire(),
                          email_adapter=loop.FakeMail(),
                          understanding=self._understanding(),
                          window_at=lambda now: "business_hours", now=NOW,
                          send_clock=self._db_now())
        assert out["errors"] == {}, out
        return out

    def _approve(self, notice):
        self._sign_in()
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "the hall must be told"})
        assert r.status_code == 200, r.text

    def _event(self, card, literal):
        return [e["event_id"] for e in self.client.get(
            f"/api/console/cards/{card}/ledger").json()["entries"]
            if e["literal"] == literal][0]

    def _walk(self):
        cls = type(self)
        for node, kind in ((ROOM, "space"), (LIFT, "asset"), (WING, "space"),
                           (WLIFT, "asset"), (ELSE, "space")):
            self._sql(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class,"
                " provenance) VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (T1, loop.RELEASE, self.ontology, node, kind, node))
        for src, dst in ((HALL, ROOM), (HALL, LIFT), (HALL, WING),
                         (WING, WLIFT)):
            self._sql(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES (%s,%s,%s,"
                "'contains',%s,%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}','{}')",
                (T1, loop.RELEASE, self.ontology, src, dst))
        for ref, place, relation in ((BEA, HALL, "residence"),
                                     (BEA, ELSE, "registration"),
                                     (COL, ELSE, "registration"),
                                     (OLA, ROOM, "residence"),
                                     (DEE, HALL, "residence")):
            self._sql(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at)"
                " VALUES (%s,%s,%s,%s,%s,'sis.housing',%s,%s)",
                (T1, ref, place, relation, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
        for ref, target, kind in ((BEA, HALL, "space"), (COL, LIFT, "asset"),
                                  (OLA, HALL, "space"), (DEE, WLIFT, "asset")):
            self._sql(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,%s,'depends on it',%s)",
                (T1, ref, target, kind, NOW - timedelta(days=5)))
        for ref in FOUR:
            self._sql(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,%s,'sms',%s,'sis.contacts',%s,%s)",
                (T1, ref, EP[ref], NOW - timedelta(hours=1), NOW))
        # Quiet hours placed AWAY from every send instant of the walk, so
        # the result never depends on the hour the suite runs.
        local = self._db_now().astimezone(ZoneInfo(loop.CAMPUS_TZ))
        self._sql("UPDATE spine.send_policy SET value = %s "
                  "WHERE policy_key = 'quiet_hours'",
                  (json.dumps({
                      "start": (local + timedelta(hours=3)).strftime("%H:%M"),
                      "end": (local + timedelta(hours=4)).strftime("%H:%M")}),))
        self._sign_in()
        r = self.client.put("/api/console/oncall/roster",
                            json={"primary_ref": ONCALL,
                                  "primary_endpoint": EP_ONCALL})
        assert r.status_code == 200, r.text
        cls.card1 = self._report("Loop Hall lost power and the lift is out.")
        self._beat()                              # understand, draft N1
        cls.n1, _ = self._notice_of(cls.card1)
        self._approve(cls.n1)
        self._beat()                              # N1 to the wire
        for ref in FOUR:                          # her own STOP
            r = self.client.post("/webhooks/sms/inbound",
                                 json={"from_number": EP[ref], "body": "STOP"})
            assert r.json()["disposition"] == "consent", r.text
        self._sign_in()
        r = self.client.post(
            f"/api/console/cards/{cls.card1}/corrections",
            json={"reason": "the notice sent residents toward the closed lift",
                  "corrects_event_id": self._event(cls.card1,
                                                   "notice.approved"),
                  "corrects_notice_id": cls.n1,
                  "harmed_recipients": list(FOUR)})
        assert r.status_code == 200, r.text
        self._beat()                              # fold the naming
        self._sign_in(loop.OTHER_SEAT)
        r = self.client.post(
            f"/api/console/cards/{cls.card1}/confessions",
            json={"correction_event_id": self._event(cls.card1,
                                                     "correction.issued"),
                  "expiry": EXPIRY.isoformat()})
        assert r.status_code == 200, r.text
        cls.correction, _ = self._notice_of(cls.card1, harm=True)
        cls.card2 = self._report("Loop Hall is dark again and the lift is out.")
        self._beat()          # the correction to the wire; N2 drafted
        cls.n2, _ = self._notice_of(cls.card2)
        self._approve(cls.n2)
        self._beat()          # the control to the wire, its tasks and pages
        self._beat()          # one more: tasks and pages settled

    def _traces(self, notice, member):
        """Her sealed traces in the notice's SIGNED audience, whole: joined
        through `reason_refs` to her membership OR her declaration rows."""
        return [t for (t,) in self._sql(
            "SELECT t FROM spine.notices n JOIN spine.approvals a "
            "  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
            "JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id "
            "  AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
            "CROSS JOIN LATERAL jsonb_array_elements(s.inclusion_traces) t "
            "WHERE n.tenant_id = %(t)s AND n.notice_id = %(n)s AND EXISTS ("
            "  SELECT 1 FROM jsonb_array_elements_text(t->'reason_refs') r(ref)"
            "  JOIN (SELECT membership_id AS id, member_ref FROM "
            "        spine.memberships WHERE tenant_id = %(t)s UNION ALL "
            "        SELECT dep_id, member_ref FROM spine.declared_dependencies"
            "        WHERE tenant_id = %(t)s) m ON m.id = r.ref::uuid "
            "  WHERE m.member_ref = %(m)s)",
            {"t": T1, "n": notice, "m": member})]

    def _received(self, notice, member):
        """(mark, open high-need tasks, high-need pages on them) for her."""
        [mark] = [t["high_need"] for t in self._traces(notice, member)] or [0]
        tasks = [t for (t,) in self._sql(
            "SELECT task_id FROM spine.restore_reach_tasks WHERE tenant_id = "
            "%s AND notice_id = %s AND member_ref = %s AND high_need AND "
            "resolved_at IS NULL", (T1, notice, member))]
        [(pages,)] = self._sql(
            "SELECT count(*) FROM spine.pages WHERE tenant_id = %s AND "
            "subject_kind = 'restore_reach_high_need' AND subject_id = "
            "ANY(%s::uuid[])", (T1, [str(t) for t in tasks]))
        return int(mark), len(tasks), pages

    def test_four_declared_residents_are_marked_tasked_and_paged_as_on_the_control(self):  # noqa: E501
        """What #1015 keeps for these four: the correction gives each of
        them (mark, open high-need task, page on it) = (1, 1, 1), exactly
        as the control does."""
        self.assertEqual(
            {ref: (self._received(self.correction, ref),
                   self._received(self.n2, ref)) for ref in FOUR},
            {ref: ((1, 1, 1), (1, 1, 1)) for ref in FOUR})


if __name__ == "__main__":
    unittest.main()
