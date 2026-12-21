"""A WITHHELD CORRECTION TO A DECLARED RESIDENT PAGES THE ON-CALL SEAT
(issue #560, slice 1): the paired trace, read from the receiving side.

One fictional campus (`test_living_loop.prepare_living_campus`), five
fictional residents of its hall, and two notices about the same space signed
through the routes: a CORRECTION to the first notice that names all five as
harmed, and an ordinary CONTROL notice signed after it. All five said STOP,
so both later sends are withheld from their texts. For each person the walk
compares, on the correction and on the control: her mark in that notice's
signed audience (her sealed trace, joined through `reason_refs`), her open
`endpoint_suppressed` task, and the `restore_reach_high_need` page linked to
that task. Before this change the correction carried 0/0/0 where the control
carried 1/1/1 for a resident with an active declared dependency.

The residents, each with a `residence` membership on the hall:
  * IVY: two live hall declarations differing in relation (F1, F5);
  * TESS: one hall declaration, and an email that is still live (F7);
  * LEA: no declaration when the first notice is signed; one on the hall's
    LIFT afterwards, a place that notice reached where nobody had a reason (F2);
  * REY: a hall declaration revoked after the first notice (F3);
  * JUN: declarations only on FAR, a space with no edge, and on NOOK, a space
    only a doubt-margin edge joins to the hall; the first notice reached
    neither (F4).

Every human act is a route and every machine act a worker beat. The fixture
writes are the institution's mirror (graph, memberships, contacts,
declarations, quiet hours, the on-call seat's directory row, and one
declaration on another fictional campus), the two declaration changes no
member route exists for yet, and the elapse of the control email's stagger. Acts run once in `setUpClass`; each failure is
asserted in its own test, so a reviewer can pass what holds.
"""
import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.criteria import people  # noqa: E402
from packages.spine.notify.confession import (  # noqa: E402
    confession_reach, confession_told_first)
from packages.spine.tests import db_util  # noqa: E402
# A module, not its classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_living_loop as loop  # noqa: E402

T1, NOW, HALL = loop.T1, loop.NOW, loop.HALL
LIFT = "asset-loop-hall-lift"      # inside the first notice's reach
FAR = "space-loop-far-annex"       # outside it, by construction
NOOK = "space-loop-hall-nook"      # only at the doubt margin: outside it too
#: The roster's own seat: a handle no other source names on call (not the
#: registry's `on_call` holder, not the walk's two signed-in seats), so F6
#: fails if a page goes anywhere but the seat the roster route was given.
ONCALL, EP_ONCALL = "dp560-oncall", "+12015550164"
IVY, TESS, LEA, REY, JUN = ("dp560-ivy", "dp560-tess", "dp560-lea",
                            "dp560-rey", "dp560-jun")
FIVE = (IVY, TESS, LEA, REY, JUN)
EP = {IVY: "+12015550133", TESS: "+12015550135", LEA: "+12015550136",
      REY: "+12015550137", JUN: "+12015550138"}
TESS_MAIL = "dp560-tess@example.edu"
#: A fixed far-future expiry: the confession must still stand when any later
#: reader runs this, and it is never derived from the wall clock.
EXPIRY = datetime(2099, 1, 1, tzinfo=timezone.utc)
HIGH = "restore_reach_high_need"
OTHER = "00000000-0000-4000-8000-000000000560"   # another fictional campus


class CorrectionPagesTheDeclared(unittest.TestCase):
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

    # ── the walk's own seams and reads ─────────────────────────────────
    def _db_now(self):
        """The database's own clock. R5 closes a channel by comparing
        `accepted_at` with the database's `now()` (restore_reach.py `_CLOSED`),
        so a send clock on any other clock would put each leg inside or
        outside its window (SMS 30 min, email 60 min; 0091) by accident."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            return cur.fetchone()[0]

    def _beat(self):
        """One beat of the real worker: the stub mind, both fake wires, a
        business-hours window (arm 3 pages at any hour), the fixture `now`,
        and the send clock read from the database at this step."""
        out = worker.beat(self.conn, tenant_id=T1, adapter=loop.FakeWire(),
                          email_adapter=loop.FakeMail(),
                          understanding=self._understanding(),
                          window_at=lambda now: "business_hours", now=NOW,
                          send_clock=self._db_now())
        assert out["errors"] == {}, out
        return out

    def _sql(self, query, args=()):
        with self.conn.cursor() as cur:
            cur.execute(query, args)
            return cur.fetchall() if cur.description else None

    def _approve(self, notice):
        self._sign_in()
        [(card,)] = self._sql(
            "SELECT card_id::text FROM spine.notices "
            "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == str(notice)
        )
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "the hall must be told",
                                   "rendering_hash": digest})
        assert r.status_code == 200, r.text

    def _confess(self):
        r = self.client.post(
            f"/api/console/cards/{self.card1}/confessions",
            json={"correction_event_id": self.correction_event,
                  "expiry": EXPIRY.isoformat()})
        return r.status_code, r.json()

    def _walk(self):
        cls = type(self)
        # ── the campus's mirror: LIFT inside the hall's reach, FAR outside ──
        for node, kind, label in ((LIFT, "asset", "Loop Hall lift"),
                                  (FAR, "space", "Far Annex"),
                                  (NOOK, "space", "Loop Hall nook")):
            self._sql(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (T1, loop.RELEASE, self.ontology, node, kind, label))
        self._sql(
            "INSERT INTO spine.graph_edges (tenant_id, release_id, "
            "ontology_release, edge_type, src_node, dst_node, epistemic_class, "
            "provenance, attrs) SELECT %s,%s,%s,e,%s,d,'asserted_fact',"
            "'{\"source_document\":\"plan.pdf\"}','{}' FROM (VALUES "
            "('contains',%s),('adjacent_to',%s)) v(e, d)",
            (T1, loop.RELEASE, self.ontology, HALL, LIFT, NOOK))
        for ref in FIVE:
            self._sql(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at)"
                " VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                (T1, ref, HALL, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
            for channel, endpoint in (("sms", EP[ref]),) + (
                    (("email", TESS_MAIL),) if ref == TESS else ()):
                self._sql(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref,"
                    " channel, endpoint, source, as_of, mirrored_at) VALUES "
                    "(%s,%s,%s,%s,'sis.contacts',%s,%s)",
                    (T1, ref, channel, endpoint, NOW - timedelta(hours=1),
                     NOW))
        for ref, target, kind, relation in (
                (IVY, HALL, "space", "depends on the hall's lift"),
                (IVY, HALL, "space", "uses the hall's ramp"),
                (TESS, HALL, "space", "depends on it"),
                (REY, HALL, "space", "depends on it"),
                (JUN, FAR, "space", "depends on it"),
                (JUN, NOOK, "space", "depends on it")):
            self._sql(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,%s,%s,%s)",
                (T1, ref, target, kind, relation, NOW - timedelta(days=5)))
        # Another campus, where the same member ref declares on a node of the
        # same name: a read that forgot the tenant would mark JUN (F4).
        self._sql("INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                  "synthetic) VALUES (%s,'dp560-other','Other College',true)",
                  (OTHER,))
        self._sql("INSERT INTO spine.declared_dependencies (tenant_id, "
                  "member_ref, target_ref, target_kind, relation, placed_at) "
                  "VALUES (%s,%s,%s,'space','depends on it',%s)",
                  (OTHER, JUN, HALL, NOW - timedelta(days=5)))
        # The quiet-hours window placed AWAY from every send instant of the
        # walk (the inverse of `loop._quiet_window_covering`), so the result
        # never depends on the hour the suite runs.
        local = self._db_now().astimezone(ZoneInfo(loop.CAMPUS_TZ))
        self._sql("UPDATE spine.send_policy SET value = %s "
                  "WHERE policy_key = 'quiet_hours'",
                  (json.dumps({
                      "start": (local + timedelta(hours=3)).strftime("%H:%M"),
                      "end": (local + timedelta(hours=4)).strftime("%H:%M")}),))

        # The roster's seat gets a directory row (as `test_page_delivery`'s
        # `_operator` writes one), so F9 can sign in as the seat it was sent.
        self._sql("INSERT INTO spine.operators (tenant_id, handle, "
                  "display_name, password_hash) VALUES (%s, %s, %s, "
                  "crypt(%s, gen_salt('bf')))",
                  (T1, ONCALL, f"Seat {ONCALL}", loop.PW))
        # ① the roster, ② report 1 and its signature, ③ N1 sent
        self._sign_in()
        r = self.client.put("/api/console/oncall/roster",
                            json={"primary_ref": ONCALL,
                                  "primary_endpoint": EP_ONCALL})
        assert r.status_code == 200, r.text
        cls.card1 = self._report("Loop Hall lost power and the lift is out.")
        self._beat()                              # beat 1: understand, draft N1
        cls.n1, _ = self._notice_of(cls.card1)
        self._approve(cls.n1)
        self._beat()                              # beat 2: N1 to the wire
        # ④ the two declaration changes no member route exists for yet;
        # `now()` because 0055 refuses a revocation later than the database's
        self._sql(
            "INSERT INTO spine.declared_dependencies (tenant_id, member_ref, "
            "target_ref, target_kind, relation, placed_at) VALUES "
            "(%s,%s,%s,'asset','depends on the lift',now())", (T1, LEA, LIFT))
        self._sql("UPDATE spine.declared_dependencies SET revoked_at = now() "
                  "WHERE tenant_id = %s AND member_ref = %s", (T1, REY))
        # ⑤ each resident's own STOP, through the route she would use
        for ref in FIVE:
            r = self.client.post("/webhooks/sms/inbound",
                                 json={"from_number": EP[ref], "body": "STOP"})
            assert r.json()["disposition"] == "consent", r.text
        # ⑥ the correction names all five; beat 3 seals the naming
        self._sign_in()
        approved = [e["event_id"] for e in self.client.get(
            f"/api/console/cards/{cls.card1}/ledger").json()["entries"]
            if e["literal"] == "notice.approved"][0]
        r = self.client.post(
            f"/api/console/cards/{cls.card1}/corrections",
            json={"reason": "the notice sent residents toward the closed lift",
                  "corrects_event_id": approved, "corrects_notice_id": cls.n1,
                  "harmed_recipients": list(FIVE)})
        assert r.status_code == 200, r.text
        self._beat()                              # beat 3: fold the naming
        cls.correction_event = [e["event_id"] for e in self.client.get(
            f"/api/console/cards/{cls.card1}/ledger").json()["entries"]
            if e["literal"] == "correction.issued"][0]
        # ⑦ the confession, from the second seat. F8 first: the ontology
        # rule without its `high_need_on_blocks` key, for this one POST.
        self._sign_in(loop.OTHER_SEAT)
        snapshots = ("SELECT count(*) FROM spine.impact_snapshots "
                     "WHERE tenant_id = %s AND card_id = %s")
        cls.snapshots_before = self._sql(snapshots, (T1, cls.card1))[0][0]
        real = people.expansion_rules

        def keyless(cur, release):
            rules = dict(real(cur, release))
            rules["declared_depends_on"] = {
                k: v for k, v in rules["declared_depends_on"].items()
                if k != "high_need_on_blocks"}
            return rules
        with mock.patch.object(people, "expansion_rules", keyless):
            cls.refused = self._confess()
        cls.snapshots_after = self._sql(snapshots, (T1, cls.card1))[0][0]
        cls.harm_notices_after_refusal = self._sql(
            "SELECT count(*) FROM spine.notices WHERE tenant_id = %s AND "
            "correction_event_id = %s", (T1, cls.correction_event))[0][0]
        cls.confessed = self._confess()
        cls.correction, _ = self._notice_of(cls.card1, harm=True)
        # ⑧ the control: report 2 about the same hall, its own card
        cls.card2 = self._report("Loop Hall is dark again and the lift is out.")
        self._beat()   # beat 4: the correction to the wire, its tasks, pages;
        #                and report 2 understood, N2 drafted
        cls.n2, _ = self._notice_of(cls.card2)
        self._approve(cls.n2)
        self._beat()   # beat 5: N2 to the wire (TESS's email held by the
        #                elevated stagger), its tasks and pages
        # TESS's control email: the stagger elapses (pulling a clock earlier
        # is lawful; 0075 refuses only a push-back) and beat 6 sends it, so
        # her control email is DISPATCHED and live, inside its window.
        self._sql("UPDATE spine.delivery_projections SET deferred_until = "
                  "now() - interval '1 minute' WHERE tenant_id = %s AND "
                  "notice_id = %s AND channel = 'email' AND state = 'queued'",
                  (T1, cls.n2))
        self._beat()   # beat 6: TESS's control email to the wire
        cls.pages_before = self._paged()
        # F9's act: the on-call seat acknowledges IVY's correction page
        self._sign_in(ONCALL)
        cls.acked = [self.client.post(f"/api/console/pages/{p[0]}/acknowledge",
                                      json={}).json()
                     for p in self._pages(cls.correction, IVY)]
        self._beat()   # beat 7: the further beat, which must page nothing new
        cls.escalations = self.client.get("/api/console/escalations").json()

    def _mark(self, notice):
        """`{member_ref: (declared, high_need)}` from the notice's SIGNED
        audience: its sealed traces, joined through `reason_refs`."""
        return {m: (d, h) for m, d, h in self._sql(
            "SELECT m.member_ref, bool_or((t->>'declared')::boolean), "
            "  bool_or((t->>'high_need')::boolean) "
            "FROM spine.notices n JOIN spine.approvals a "
            "  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
            "JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id "
            "  AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
            "CROSS JOIN LATERAL jsonb_array_elements(s.inclusion_traces) t "
            "CROSS JOIN LATERAL jsonb_array_elements_text("
            "  coalesce(t->'reason_refs', '[]'::jsonb)) r(ref) "
            "JOIN (SELECT membership_id AS ref_id, member_ref "
            "      FROM spine.memberships WHERE tenant_id = %(t)s UNION ALL "
            "      SELECT dep_id, member_ref FROM spine.declared_dependencies "
            "      WHERE tenant_id = %(t)s) m ON m.ref_id = r.ref::uuid "
            "WHERE n.tenant_id = %(t)s AND n.notice_id = %(n)s "
            "GROUP BY m.member_ref", {"t": T1, "n": notice})}

    def _traces(self, notice, member):
        """Her sealed traces in the notice's signed audience, whole."""
        return [t for (t,) in self._sql(
            "SELECT t FROM spine.notices n JOIN spine.approvals a "
            "  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
            "JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id "
            "  AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
            "CROSS JOIN LATERAL jsonb_array_elements(s.inclusion_traces) t "
            "WHERE n.notice_id = %(n)s AND EXISTS (SELECT 1 FROM "
            "  jsonb_array_elements_text(t->'reason_refs') r(ref) JOIN "
            "  spine.memberships m ON m.membership_id = r.ref::uuid "
            "  WHERE m.tenant_id = %(t)s AND m.member_ref = %(m)s)",
            {"t": T1, "n": notice, "m": member})]

    def _tasks(self, notice, member):
        return self._sql(
            "SELECT task_id::text, reason, high_need FROM "
            "spine.restore_reach_tasks WHERE tenant_id = %s AND notice_id = %s"
            " AND member_ref = %s AND resolved_at IS NULL ORDER BY task_id",
            (T1, notice, member))

    def _pages(self, notice, member=None):
        """The high-need pages linked to this notice's (or her) tasks."""
        return self._sql(
            "SELECT p.page_id::text, p.subject_id::text, p.contact_ref, "
            "  to_jsonb(p) FROM spine.pages p JOIN spine.restore_reach_tasks r"
            "  ON r.tenant_id = p.tenant_id AND r.task_id = p.subject_id "
            "WHERE p.tenant_id = %s AND p.subject_kind = %s "
            "  AND r.notice_id = %s AND (%s::text IS NULL OR r.member_ref = %s)"
            " ORDER BY p.page_id", (T1, HIGH, notice, member, member))

    def _paged(self):
        return [p[:2] for n in (self.correction, self.n2)
                for p in self._pages(n)]

    def _row(self, notice, member, channel):
        return self._sql(
            "SELECT state, detail, accepted_at, now() FROM "
            "spine.delivery_projections WHERE tenant_id = %s AND notice_id = %s"
            " AND recipient_ref = %s AND channel = %s",
            (T1, notice, member, channel))

    def _trace(self, notice, member):
        """(mark, high-need suppressed tasks, pages on them) for her."""
        mark = int(self._mark(notice).get(member, (False, False))[1])
        tasks = [t for t in self._tasks(notice, member)
                 if t[1] == "endpoint_suppressed" and t[2]]
        pages = [p for p in self._pages(notice, member)
                 if p[1] in {t[0] for t in tasks}]
        return mark, len(tasks), len(pages)

    def _assert_paired(self, member, want):
        self.assertEqual(
            {"correction": self._trace(self.correction, member),
             "control": self._trace(self.n2, member)},
            {"correction": want, "control": want},
            f"{member}: (mark, high-need endpoint_suppressed tasks, pages)")

    def _assert_owed_ordinary(self, member):
        for notice in (self.correction, self.n2):
            self.assertEqual(self._trace(notice, member), (0, 0, 0), notice)
            self.assertEqual([t[1:] for t in self._tasks(notice, member)],
                             [("endpoint_suppressed", False)],
                             f"{member} is not still owed on {notice}")

    # ── preconditions of the walk itself ───────────────────────────────
    def test_the_walk_is_what_it_claims(self):
        [(seeds,)] = self._sql(
            "SELECT s.seeds FROM spine.notices n JOIN spine.approvals a "
            "ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
            "JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id AND "
            "s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
            "WHERE n.notice_id = %s", (self.n1,))
        self.assertIn(HALL, seeds)
        self.assertNotIn(FAR, seeds)
        self.assertNotIn(NOOK, seeds)
        self.assertEqual(self._sql("SELECT count(*) FROM spine.memberships "
                                   "WHERE entity_ref = %s", (LIFT,)), [(0,)])
        self.assertNotEqual(self.card2, self.card1)
        self.assertEqual(self._sql(
            "SELECT count(*) FROM spine.delivery_projections WHERE notice_id ="
            " ANY(%s::uuid[]) AND detail LIKE 'held for quiet hours%%'",
            ([self.correction, self.n2],)), [(0,)], "a row was held")

    def test_the_confession_keeps_its_lineage_and_its_borrowed_context(self):
        sealed = {n: rest for n, *rest in self._sql(
            "SELECT n.notice_id::text, s.seeds IS NULL, s.harm_correction, "
            "  s.threshold_versions FROM spine.notices n JOIN spine.approvals"
            " a ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id"
            " JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id AND "
            "s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
            "WHERE n.notice_id = ANY(%s::uuid[])", ([self.n1, self.correction],))}
        self.assertEqual(sealed[self.correction][:2], [True, True],
                         "the confession sealed seeds or left its lineage")
        self.assertEqual(sealed[self.correction][2], sealed[self.n1][2],
                         "the borrowed threshold context moved")

    def test_her_sealed_trace_on_the_correction_is_the_controls(self):
        """Statement 6: a person who gains a declaration reason is sealed
        on the correction exactly as the ordinary engine seals her, reason
        for reason (refs, order, count, edge types, flags). Only those three:
        a membership-only person's `stale` differs already on main, because
        the mint measures a membership's age on the wall clock and the
        ordinary engine on the beat's `now` (a fixture date in the past)."""
        for ref in (IVY, TESS, LEA):
            self.assertEqual(self._traces(self.correction, ref),
                             self._traces(self.n2, ref), ref)

    # ── F1 · the correction drops the mark (IVY) ───────────────────────
    def test_F1_a_declared_resident_withheld_a_correction_is_PAGED_as_on_the_control(self):  # noqa: E501
        self.assertEqual(self._row(self.n2, IVY, "sms")[0][:2],
                         ("endpoint_suppressed", "opted_out"),
                         "the control was not withheld from her")
        self._assert_paired(IVY, (1, 1, 1))
        listed = [(e["notice_id"], e["member_ref"], e["high_need"])
                  for e in self.escalations["escalations"]]
        self.assertIn((self.correction, IVY, True), listed)

    # ── F2 · declared after N1, on a place nobody had a reason (LEA) ───
    def test_F2_a_declaration_placed_AFTER_the_notice_on_a_reached_place_counts(self):  # noqa: E501
        self.assertEqual(self._mark(self.n1)[LEA], (False, False),
                         "her first-notice trace already had a declaration")
        self._assert_paired(LEA, (1, 1, 1))

    # ── F3 · a revoked declaration is not chased (REY) ─────────────────
    def test_F3_a_REVOKED_declaration_stays_ordinary_and_still_owed(self):
        self._assert_owed_ordinary(REY)

    # ── F4 · no over-marking by place (JUN on FAR) ─────────────────────
    def test_F4_a_declaration_on_a_place_the_notice_never_reached_stays_ordinary(self):  # noqa: E501
        self._assert_owed_ordinary(JUN)

    # ── F5 · one person, one task, one page (IVY's two declarations) ───
    def test_F5_two_declarations_are_ONE_person_ONE_task_ONE_page(self):
        [(count,)] = self._sql(
            "SELECT s.recipient_count FROM spine.notices n JOIN "
            "spine.approvals a ON a.tenant_id = n.tenant_id AND a.approval_id"
            " = n.approval_id JOIN spine.impact_snapshots s ON s.tenant_id = "
            "n.tenant_id AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid"
            " WHERE n.notice_id = %s", (self.correction,))
        self.assertEqual(count, 5)
        self.assertEqual(len(self._tasks(self.correction, IVY)), 1)
        self.assertEqual(len(self._pages(self.correction, IVY)), 1)
        self.assertTrue(self.pages_before, "nothing was paged at all")
        self.assertEqual(self._paged(), self.pages_before,
                         "the further beat paged a task again")

    # ── F6 · the right seat, and no person in the page ─────────────────
    def test_F6_the_page_goes_to_the_rostered_primary_and_names_nobody(self):
        pages = self._pages(self.correction, IVY)
        self.assertEqual(len(pages), 1, "no page exists for her task")
        [(_, _, contact, row)] = pages
        self.assertEqual(contact, ONCALL)
        self.assertNotIn("member_ref", row)
        for ref in FIVE:
            self.assertNotIn(ref, json.dumps(row))

    # ── F7 · a second live channel (TESS): R1 on the correction only ───
    def test_F7_a_live_email_waits_on_the_control_and_is_PAGED_at_once_on_the_correction(self):  # noqa: E501
        self.assertEqual(self._trace(self.correction, TESS), (1, 1, 1))
        self.assertEqual(self._trace(self.n2, TESS), (1, 0, 0))
        self.assertEqual(self._tasks(self.n2, TESS), [])
        [(state, _, accepted, db_now)] = self._row(self.n2, TESS, "email")
        self.assertEqual(state, "dispatched")
        self.assertLess(db_now - accepted, timedelta(minutes=60),
                        "her control email is no longer inside its window")

    # ── F8 · the new refusal, before anything is sealed ────────────────
    def test_F8_a_release_without_high_need_on_blocks_is_REFUSED_before_the_seal(self):  # noqa: E501
        status, body = self.refused
        self.assertEqual(status, 409, body)
        self.assertIn("high_need_on_blocks", body["detail"])
        self.assertEqual(self.snapshots_after, self.snapshots_before,
                         "the refusal left an orphan snapshot")
        self.assertEqual(self.harm_notices_after_refusal, 0)
        self.assertEqual(self.confessed[0], 200, self.confessed[1])

    # ── F9 · the page, a human's act and her reach stay three facts ────
    def test_F9_an_ACKNOWLEDGED_page_neither_closes_her_task_nor_reaches_her(self):  # noqa: E501
        pages = self._pages(self.correction, IVY)
        self.assertEqual(len(pages), 1, "no page exists to acknowledge")
        self.assertEqual(self.acked, [{"page_id": pages[0][0],
                                       "acknowledged_by": ONCALL}])
        self.assertEqual(len(self._tasks(self.correction, IVY)), 1,
                         "the acknowledgement closed her task")
        tally = confession_reach(self.conn, tenant_id=T1,
                                 notice_id=self.correction)
        self.assertEqual(tally["harmed"][IVY]["outcome"], "suppressed")
        self.assertFalse(confession_told_first(
            self.conn, tenant_id=T1, notice_id=self.correction)["told_first"])


if __name__ == "__main__":
    unittest.main()
