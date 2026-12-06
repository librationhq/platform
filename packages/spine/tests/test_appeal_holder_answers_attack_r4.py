"""THE ATTACK ON #806 (issue #651 composed with the completion walk, #640),
round four, by a reviewer who built none of it.

Round four judges one delta: the walk's step 4b.1 now asserts that nobody
holds her contest of card B, because every seat in the routing order acted on
B before she contested it, and a fifth seat with no role, outside the routing
order, takes the contest over (4b) and answers it (4b.2). This module puts
the same shape on the change's own fictional campus (`_Campus` of
`test_appeal_holder_answers`), through the same public entries, and asks
what the walk does not reach: what she sees and what the clock does while
nobody holds her contest (the brief's point 3), and whether any active seat
of the campus, with no role, may take over and answer a contest that is
already held (point 2).

Every witness drives the public entries: her report and her contest
(`POST /api/reports`, the contest with her receipt), the console's routes in
a signed-in fictional seat's session, the worker's beat, and her page
(`GET /r/{receipt}`, holding only her receipt). Every identity, campus, seat
and endpoint here is fictional (the fictional campus registry's seats;
`example.edu`; `555-01xx`).
"""
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_appeal_holder_answers as base  # noqa: E402

T1, PW = base.T1, base.PW
DEAN, OPS, OKAFOR = base.DEAN, base.OPS, base.OKAFOR
HELD, UNHELD = base.HELD, base.UNHELD
#: the walk's fifth seat, on this campus: an active seat with no role and no
#: on-call contact, so no routing order reaches it (`appeal._route`)
SECOND = "r4-second-look"


class _WithAFifthSeat(base._Campus):
    """The change's fictional campus, and one more active seat that holds no
    role (FIXTURE: the seat's row, as the walk's `_seed` and the change's
    own F1 seat one)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.conn.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, %s, 'R4 Second Look', "
            "crypt(%s, gen_salt('bf')))", (T1, SECOND, PW))

    def _every_seat_in_the_order_contested(self, tag):
        """The walk's 4b.1 shape: the on-call contact (OPS), the registry's
        campus-wide on-call (OKAFOR) and its campus-wide approver (DEAN)
        each acted on her card before she contested it. OPS closes her
        report through its route; OKAFOR's and DEAN's approvals are staged
        as `notify/compose.py::record_approval` stages them (the change's
        own F2 fixture)."""
        self._on_call(OPS)
        mine = self._report(tag)
        self._not_campus(OPS, mine["card_id"])
        for seat in (OKAFOR, DEAN):
            self._stage_act(mine["card_id"], "notice.approved",
                            {"notice_id": str(uuid.uuid4())},
                            {"type": "human", "ref": seat})
        contest = self._contest(mine)
        return mine, contest

    def _clock_runs_out_after_hours(self, aid):
        """Her clock runs out (its start moved earlier: the one direction
        0142's guard allows, as the change's F2 and H1 move it) and one beat
        of the worker runs after hours with the fictional pager."""
        from packages.spine import worker
        self._q("UPDATE spine.appeal_clocks SET started_at = started_at - "
                "interval '300 minutes' WHERE tenant_id = %s AND "
                "appeal_id = %s", T1, aid)
        wire = base.FakeWire()
        out = worker.beat(self.conn, tenant_id=T1, adapter=wire,
                          window_at=lambda now: "after_hours")
        for organ in ("appeal_clock", "page", "page_delivery"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return wire

    def _pages_for(self, aid, seat=DEAN):
        """The pages for her contest, as a seat's own lane reads them
        (`GET /api/console/dispatch`)."""
        r = self._as(seat, "GET", "/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return [p for p in r.json()["pages"]
                if p["subject_kind"] == "appeal_unanswered"
                and p["subject_id"] == aid]

    def _stale_for(self, aid, seat=OKAFOR):
        r = self._as(seat, "GET", "/api/console/stale")
        self.assertEqual(r.status_code, 200, r.text)
        return [t for t in r.json()["tasks"] if t.get("appeal_id") == aid]


class Unheld(_WithAFifthSeat):
    """The brief's point 3: her contest while nobody holds it."""

    def test_R4_1_nobody_holds_it_her_page_is_true_the_clock_pages_a_named_human_and_the_fifth_seat_answers(self):  # noqa: E501
        mine, contest = self._every_seat_in_the_order_contested("r4-unheld")
        aid = contest["appeal_id"]
        # the door's own reply to her contest, and the record
        self.assertEqual(contest["words"], UNHELD, contest)
        self.assertEqual(self._row(aid)[:2], ("opened", None))
        self.assertEqual(self._staged(aid, "appeal.routed"), [])
        # her page: only that she contested; no handle of any seat, no answer
        page = self._her_page(mine["receipt"])
        self.assertIn(UNHELD, page)
        self.assertNotIn(HELD, page)
        self.assertNotIn("Answered:", page)
        for seat in (OPS, OKAFOR, DEAN, SECOND):
            self.assertNotIn(seat, page, f"her page names the seat {seat}")
        # each seat's own read
        seen = {seat: (lambda a: (a["held_by"], a["this_seat"]["code"],
                                  a["this_seat"]["may_take_over"]))(
                    self._listed(seat, aid))
                for seat in (OPS, OKAFOR, DEAN, SECOND)}
        self.assertEqual(seen, {OPS: (None, "contested", False),
                                OKAFOR: (None, "contested", False),
                                DEAN: (None, "contested", False),
                                SECOND: (None, "not_held", True)})
        # what she can do meanwhile: say it again through her receipt. The
        # door's reply never tells her a named human holds it (whether it
        # folds into this contest or opens its own is #809's, not pinned)
        again = self._contest(mine, "Still wrong, and nobody has looked.")
        self.assertEqual(again["words"], UNHELD, again)
        page = self._her_page(mine["receipt"])
        self.assertNotIn(HELD, page)
        self.assertNotIn("Answered:", page)
        # her clock runs out: it escalates, held by nobody, and a named
        # human is paged at the fictional pager
        wire = self._clock_runs_out_after_hours(aid)
        self.assertEqual([t["held_by"] for t in self._stale_for(aid)], [None])
        [paged] = self._pages_for(aid)
        self.assertTrue(paged["contact_ref"], paged)
        self.assertTrue([m for m in wire.sent if paged["page_id"] in m[1]],
                        f"the pager holds no page for her contest: {wire.sent}")
        print(f"\n--- R4-1: her unheld contest was paged to "
              f"{paged['contact_ref']}; that seat's own read: "
              f"{self._listed(paged['contact_ref'], aid)['this_seat']}",
              file=sys.stderr)
        # her page did not move with the clock
        self.assertEqual(self._her_page(mine["receipt"]), page)
        # the fifth seat takes it over with its reason and answers it; her
        # page then shows it held, then the answer, and her clock ends
        r = self._take(SECOND, aid)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json(), {"appeal_id": aid, "held_by": SECOND,
                                    "taken_from": None})
        self.assertIn(HELD, self._her_page(mine["receipt"]))
        self.assertEqual([t["held_by"] for t in self._stale_for(aid)],
                         [SECOND])
        r = self._answer(SECOND, aid, "should_have_been")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIn("Answered: you should have been covered",
                      self._her_page(mine["receipt"]))
        self.assertEqual(self._stale_for(aid), [],
                         "the holder's answer did not end her escalation")

    # (issue #730: ~~@unittest.expectedFailure~~ and the mark's two lines
    # below removed: `paging._appeal_page_recipient` selects an active,
    # non-shield, non-contested seat so an unanswered contest is never paged
    # only to a seat she contests when an eligible seat exists)
    def test_R4_2_the_human_paged_for_her_unheld_contest_may_act_on_it(self):
        """With the appeal clock, the page for an unanswered contest reaches
        a seat that may take it over or answer it, never only a seat she
        contests when an eligible seat exists on the campus, and a contested
        primary cannot acknowledge and silence that page.
        """
        mine, contest = self._every_seat_in_the_order_contested("r4-paged")
        aid = contest["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("opened", None))
        self._clock_runs_out_after_hours(aid)
        [paged] = self._pages_for(aid)
        told = self._listed(paged["contact_ref"], aid)["this_seat"]
        self.assertTrue(told["may_take_over"] or told["may_answer"],
                        f"her unheld contest was paged to "
                        f"{paged['contact_ref']}, a seat she contests: "
                        f"{told}")
        refused = self._as(
            OPS, "POST", f"/api/console/pages/{paged['page_id']}/acknowledge",
            {})
        self.assertEqual(refused.status_code, 403, refused.text)
        self.assertEqual([p["page_id"] for p in self._pages_for(aid)],
                         [paged["page_id"]])
        acked = self._as(
            paged["contact_ref"], "POST",
            f"/api/console/pages/{paged['page_id']}/acknowledge", {})
        self.assertEqual(acked.status_code, 200, acked.text)
        self.assertEqual(self._pages_for(aid), [])

    def test_R4_2b_unanswered_contest_page_skips_contested_on_call_and_falls_back_when_no_eligible_seat_exists(self):  # noqa: E501
        """Issue #730 regressions:
        (a) when the on-call primary is contested and the roster names an
            eligible backup matching `contact_ref`, SMS delivery hits
            `EP_BACKUP` (not `EP_PRIMARY`), seals `slot='backup'` with the
            backup seat, refuses ack by the contested primary (403), and
            escalates directly to `manual_required` on timeout;
        (b) on a primary-only roster where the on-call is contested and the
            appeal is held by an eligible seat, the page names that holder
            (`may_answer=True`), refuses ack by the contested primary (403),
            and admits ack by the holder (200);
        (c) when every non-shield seat on the campus is contested, paging
            falls back to an active non-shield seat rather than dropping the
            page or paging a shield seat (even if `oncall_contacts` names a
            shield seat)."""
        from packages.spine import worker

        with self.subTest(case="contested_primary_with_backup_delivers_backup"):
            self._on_call(OPS, OKAFOR)
            mine = self._report("r4-2b-backup")
            self._not_campus(OPS, mine["card_id"])
            aid = self._contest(mine)["appeal_id"]
            self.assertEqual(self._row(aid)[:2], ("routed", OKAFOR))
            wire = self._clock_runs_out_after_hours(aid)
            [paged] = self._pages_for(aid)
            self.assertEqual(paged["contact_ref"], OKAFOR)
            told = self._listed(paged["contact_ref"], aid)["this_seat"]
            self.assertTrue(told["may_answer"], told)
            reached = [m for m in wire.sent if paged["page_id"] in m[1]]
            self.assertEqual([m[0] for m in reached], [base.EP_BACKUP],
                             f"page did not reach backup endpoint: {wire.sent}")
            sealed = [p for (p,) in self._q(
                "SELECT payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'page.delivery_attempted' "
                "AND payload->>'page_id' = %s", T1, paged["page_id"])]
            self.assertEqual(len(sealed), 1, sealed)
            self.assertEqual((sealed[0]["slot"], sealed[0]["seat_ref"]),
                             ("backup", OKAFOR), sealed[0])
            refused = self._as(
                OPS, "POST",
                f"/api/console/pages/{paged['page_id']}/acknowledge", {})
            self.assertEqual(refused.status_code, 403, refused.text)
            self.assertEqual([p["page_id"] for p in self._pages_for(aid)],
                             [paged["page_id"]])
            # Timeout after direct-to-backup escalates directly to
            # manual_required rather than re-entering backup phase.
            self._q("UPDATE spine.pages SET ack_deadline = now() - "
                    "interval '1 minute' WHERE tenant_id = %s AND "
                    "page_id = %s", T1, paged["page_id"])
            wire2 = base.FakeWire()
            out2 = worker.beat(self.conn, tenant_id=T1, adapter=wire2,
                               window_at=lambda now: "after_hours")
            self.assertEqual(out2["errors"], {}, out2["errors"])
            self.assertEqual(
                self._q("SELECT phase, roster_revision FROM "
                        "spine.page_deliveries WHERE tenant_id = %s "
                        "AND page_id = %s", T1, paged["page_id"]),
                [("manual_required", None)])
            self.assertEqual(
                [m for m in wire2.sent if paged["page_id"] in m[1]], [],
                "direct-to-backup page re-attempted backup on timeout")
            acked = self._as(
                OKAFOR, "POST",
                f"/api/console/pages/{paged['page_id']}/acknowledge", {})
            self.assertEqual(acked.status_code, 200, acked.text)
            self.assertEqual(self._pages_for(aid), [])

        with self.subTest(case="contested_on_call_primary_only_pages_holder"):
            self._on_call(OPS)
            mine = self._report("r4-2b-holder")
            self._not_campus(OPS, mine["card_id"])
            aid = self._contest(mine)["appeal_id"]
            self.assertEqual(self._row(aid)[:2], ("routed", OKAFOR))
            self._clock_runs_out_after_hours(aid)
            [paged] = self._pages_for(aid)
            self.assertEqual(paged["contact_ref"], OKAFOR)
            told = self._listed(paged["contact_ref"], aid)["this_seat"]
            self.assertTrue(told["may_answer"], told)
            refused = self._as(
                OPS, "POST",
                f"/api/console/pages/{paged['page_id']}/acknowledge", {})
            self.assertEqual(refused.status_code, 403, refused.text)
            self.assertEqual([p["page_id"] for p in self._pages_for(aid)],
                             [paged["page_id"]])
            acked = self._as(
                OKAFOR, "POST",
                f"/api/console/pages/{paged['page_id']}/acknowledge", {})
            self.assertEqual(acked.status_code, 200, acked.text)
            self.assertEqual(self._pages_for(aid), [])

        with self.subTest(case="all_ordinary_seats_contested_fallback"):
            self._on_call(OPS)
            mine = self._report("r4-2b-fallback")
            self._not_campus(OPS, mine["card_id"])
            for seat in (OKAFOR, DEAN, SECOND):
                self._stage_act(mine["card_id"], "notice.approved",
                                {"notice_id": str(uuid.uuid4())},
                                {"type": "human", "ref": seat})
            aid = self._contest(mine)["appeal_id"]
            self.assertEqual(self._row(aid)[:2], ("opened", None))
            self._clock_runs_out_after_hours(aid)
            [paged] = self._pages_for(aid)
            self.assertEqual(paged["contact_ref"], OPS)
            self.assertNotIn(paged["contact_ref"], base.SHIELDS)

        with self.subTest(case="shield_on_call_never_paged_when_all_contested"):
            self._on_call(base.SHIELDS[0])
            mine = self._report("r4-2b-shield-fallback")
            self._not_campus(OPS, mine["card_id"])
            for seat in (OKAFOR, DEAN, SECOND):
                self._stage_act(mine["card_id"], "notice.approved",
                                {"notice_id": str(uuid.uuid4())},
                                {"type": "human", "ref": seat})
            aid = self._contest(mine)["appeal_id"]
            self.assertEqual(self._row(aid)[:2], ("opened", None))
            self._clock_runs_out_after_hours(aid)
            [paged] = self._pages_for(aid)
            self.assertNotIn(paged["contact_ref"], base.SHIELDS)
            self.assertEqual(paged["contact_ref"], OKAFOR)


class AnySeatTakesOver(_WithAFifthSeat):
    """The brief's point 2: the fifth seat holds no role and no right of its
    own. Any active seat of the campus she does not contest takes over and
    answers any contest, held or not: #651's "the first seat that is not
    contested takes it", with "Whether taking an appeal over needs a right
    of its own, as approval does (#636), is not decided here" (its Scope).
    This witnesses the ruled behaviour; it is not a finding."""

    def test_R4_3_a_seat_with_no_role_takes_a_held_contest_from_its_holder_and_answers_it(self):  # noqa: E501
        self._on_call(OPS)
        mine = self._report("r4-any-seat")
        contest = self._contest(mine)
        aid = contest["appeal_id"]
        self.assertEqual((contest["words"], self._row(aid)[:2]),
                         (HELD, ("routed", OPS)))
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.operator_roles WHERE tenant_id = %s "
            "AND handle = %s", T1, SECOND), [(0,)], "fixture: a role")
        page = self._her_page(mine["receipt"])
        r = self._take(SECOND, aid)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json(), {"appeal_id": aid, "held_by": SECOND,
                                    "taken_from": OPS})
        self.assertEqual(self._staged(aid, "appeal.routed")[-1][0], {
            "appeal_id": aid, "to": SECOND, "from": OPS,
            "reason": base.TAKE, "_actor": {"type": "human", "ref": SECOND}})
        self.assertEqual(self._her_page(mine["receipt"]), page,
                         "a take-over of a held contest changed her page")
        self._refused(self._answer(OPS, aid), 403, "not_yours", SECOND, True)
        r = self._answer(SECOND, aid)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._row(aid), ("answered", SECOND, "covered",
                                          SECOND))
        self.assertIn("Answered: you were covered",
                      self._her_page(mine["receipt"]))


class AppealPageClockSafety(unittest.TestCase):
    """Zero-DB contract test: `_page` and `_appeal_page_recipient` never
    fetch `spine.appeals.created_at` into Python, so appeals carrying
    non-Python-representable timestamps (BC dates, `-infinity`) never crash
    psycopg's datetime deserialization and silence the campus."""

    def test_page_and_appeal_recipient_keep_created_at_strictly_inside_sql(
            self):
        from datetime import datetime, timezone
        from packages.spine import paging
        from packages.spine.escalation import APPEAL_KIND

        tenant = "00000000-0000-4000-8000-000000000001"
        appeal_id = str(uuid.uuid4())
        card_id = str(uuid.uuid4())
        page_id = uuid.uuid4()
        deadline = datetime(2026, 12, 6, 1, 0, tzinfo=timezone.utc)

        class _Conn:
            def __init__(self, rows):
                self._rows = list(rows)
                self.queries = []

            def transaction(self):
                return self

            def cursor(self):
                return self

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def execute(self, sql, params=None):
                self.queries.append((sql, params))

            def fetchone(self):
                return self._rows.pop(0)

        conn = _Conn([
            (1,),
            (SECOND,),
            (page_id, deadline),
        ])
        sent = paging._page(
            conn, tenant_id=tenant, subject_kind=APPEAL_KIND,
            subject_id=appeal_id, card_id=card_id, contact_ref=OPS,
            channel="seam", ack_minutes=15, extra={"kind": APPEAL_KIND})
        self.assertEqual(sent, 1)
        lock_sql, _ = conn.queries[0]
        recipient_sql, recipient_params = conn.queries[1]
        self.assertNotIn("created_at", lock_sql,
                         "_page must never select created_at into Python")
        self.assertIn("FOR SHARE", lock_sql)
        self.assertIn(") SELECT o.handle FROM candidate ", recipient_sql)
        self.assertIn("ap.created_at", recipient_sql)
        self.assertEqual(set(recipient_params),
                         {"t", "appeal", "non_contested"})
        self.assertEqual(conn.queries[2][1][4], SECOND)


if __name__ == "__main__":
    unittest.main()
