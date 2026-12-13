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
        # her clock runs out: it escalates, held by nobody, and her page
        # addresses the eligible fifth seat on dispatch
        wire = self._clock_runs_out_after_hours(aid)
        self.assertEqual([t["held_by"] for t in self._stale_for(aid)], [None])
        [paged] = self._pages_for(aid)
        self.assertEqual(paged["contact_ref"], SECOND, paged)
        # (issue #730: ~~self.assertTrue([m for m in wire.sent ...])~~:
        # this campus's primary-only roster names only contested OPS, so SMS
        # to the contested primary is suppressed and delivery moves directly
        # to manual_required while dispatch addresses eligible SECOND)
        self.assertEqual([m for m in wire.sent if paged["page_id"] in m[1]],
                         [], f"contested primary was texted: {wire.sent}")
        self.assertEqual(
            self._q("SELECT phase FROM spine.page_deliveries "
                    "WHERE tenant_id = %s AND page_id = %s",
                    T1, paged["page_id"]),
            [("manual_required",)])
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
        wire = self._clock_runs_out_after_hours(aid)
        [paged] = self._pages_for(aid)
        told = self._listed(paged["contact_ref"], aid)["this_seat"]
        self.assertTrue(told["may_take_over"] or told["may_answer"],
                        f"her unheld contest was paged to "
                        f"{paged['contact_ref']}, a seat she contests: "
                        f"{told}")
        self.assertEqual([m for m in wire.sent if paged["page_id"] in m[1]],
                         [], f"contested primary was texted: {wire.sent}")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.page_delivery_attempts "
                    "WHERE tenant_id = %s AND page_id = %s",
                    T1, paged["page_id"]), [(0,)])
        self.assertEqual(
            self._q("SELECT phase FROM spine.page_deliveries "
                    "WHERE tenant_id = %s AND page_id = %s",
                    T1, paged["page_id"]), [("manual_required",)])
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
        (a) contested primary with eligible backup matching `contact_ref`
            delivers SMS to `EP_BACKUP`, seals `slot='backup'`, blocks ack
            by contested primary (403), and escalates directly to
            `manual_required` on timeout;
        (b) contested primary with eligible backup while a DIFFERENT seat
            holds the appeal (`contact_ref != backup_ref`) still delivers
            SMS to `EP_BACKUP` (never contested primary);
        (c) primary-only contested roster suppresses SMS to contested
            primary, moves directly to `manual_required`, blocks ack by
            contested primary (403), and admits ack by eligible holder (200);
        (d) when every non-shield seat is contested, suppresses SMS to
            blocked seats, moves directly to `manual_required`, and never
            pages a shield seat even if `oncall_contacts` names one;
        (e) when an eligible primary times out and the roster backup is
            contested, a shield seat, or inactive, escalation skips backup
            and transitions directly to `manual_required` with zero SMS to
            the blocked backup."""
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

        with self.subTest(
                case="contested_primary_eligible_backup_different_holder"):
            self._on_call(OPS, DEAN)
            mine = self._report("r4-2b-diff-holder")
            self._not_campus(OPS, mine["card_id"])
            aid = self._contest(mine)["appeal_id"]
            self.assertEqual(self._take(OKAFOR, aid).status_code, 200)
            self.assertEqual(self._row(aid)[:2], ("routed", OKAFOR))
            wire = self._clock_runs_out_after_hours(aid)
            [paged] = self._pages_for(aid)
            self.assertEqual(paged["contact_ref"], OKAFOR)
            reached = [m for m in wire.sent if paged["page_id"] in m[1]]
            self.assertEqual([m[0] for m in reached], [base.EP_BACKUP],
                             f"page texted contested primary: {wire.sent}")
            sealed = [p for (p,) in self._q(
                "SELECT payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'page.delivery_attempted' "
                "AND payload->>'page_id' = %s", T1, paged["page_id"])]
            self.assertEqual([(p["slot"], p["seat_ref"]) for p in sealed],
                             [("backup", DEAN)])
            self.assertEqual(
                self._as(OPS, "POST",
                         f"/api/console/pages/{paged['page_id']}/acknowledge",
                         {}).status_code, 403)
            self.assertEqual(
                self._as(DEAN, "POST",
                         f"/api/console/pages/{paged['page_id']}/acknowledge",
                         {}).status_code, 200)

        with self.subTest(case="contested_on_call_primary_only_pages_holder"):
            self._on_call(OPS)
            mine = self._report("r4-2b-holder")
            self._not_campus(OPS, mine["card_id"])
            aid = self._contest(mine)["appeal_id"]
            self.assertEqual(self._row(aid)[:2], ("routed", OKAFOR))
            wire = self._clock_runs_out_after_hours(aid)
            [paged] = self._pages_for(aid)
            self.assertEqual(paged["contact_ref"], OKAFOR)
            told = self._listed(paged["contact_ref"], aid)["this_seat"]
            self.assertTrue(told["may_answer"], told)
            self.assertEqual([m for m in wire.sent if paged["page_id"] in m[1]],
                             [], f"contested primary was texted: {wire.sent}")
            self.assertEqual(
                self._q("SELECT count(*) FROM spine.page_delivery_attempts "
                        "WHERE tenant_id = %s AND page_id = %s",
                        T1, paged["page_id"]), [(0,)])
            self.assertEqual(
                self._q("SELECT phase FROM spine.page_deliveries "
                        "WHERE tenant_id = %s AND page_id = %s",
                        T1, paged["page_id"]), [("manual_required",)])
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
            wire = self._clock_runs_out_after_hours(aid)
            [paged] = self._pages_for(aid)
            self.assertEqual(paged["contact_ref"], OPS)
            self.assertNotIn(paged["contact_ref"], base.SHIELDS)
            self.assertEqual([m for m in wire.sent if paged["page_id"] in m[1]],
                             [], f"contested primary was texted: {wire.sent}")
            self.assertEqual(
                self._q("SELECT count(*) FROM spine.page_delivery_attempts "
                        "WHERE tenant_id = %s AND page_id = %s",
                        T1, paged["page_id"]), [(0,)])
            self.assertEqual(
                self._q("SELECT phase FROM spine.page_deliveries "
                        "WHERE tenant_id = %s AND page_id = %s",
                        T1, paged["page_id"]), [("manual_required",)])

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
            wire = self._clock_runs_out_after_hours(aid)
            [paged] = self._pages_for(aid)
            self.assertNotIn(paged["contact_ref"], base.SHIELDS)
            self.assertEqual(paged["contact_ref"], OKAFOR)
            self.assertEqual([m for m in wire.sent if paged["page_id"] in m[1]],
                             [], f"shield primary was texted: {wire.sent}")
            self.assertEqual(
                self._q("SELECT count(*) FROM spine.page_delivery_attempts "
                        "WHERE tenant_id = %s AND page_id = %s",
                        T1, paged["page_id"]), [(0,)])
            self.assertEqual(
                self._q("SELECT phase FROM spine.page_deliveries "
                        "WHERE tenant_id = %s AND page_id = %s",
                        T1, paged["page_id"]), [("manual_required",)])

        for kind, backup_seat in (("contested_backup", DEAN),
                                  ("shield_backup", base.SHIELDS[0]),
                                  ("inactive_backup", DEAN)):
            with self.subTest(case=f"eligible_primary_timeout_skips_{kind}"):
                self._on_call(OPS, backup_seat)
                mine = self._report(f"r4-2b-{kind}")
                if kind == "contested_backup":
                    self._not_campus(DEAN, mine["card_id"])
                elif kind == "inactive_backup":
                    self._q("UPDATE spine.operators SET active = false WHERE "
                            "tenant_id = %s AND handle = %s", T1, DEAN)
                    self.addCleanup(
                        self._q, "UPDATE spine.operators SET active = true "
                        "WHERE tenant_id = %s AND handle = %s", T1, DEAN)
                aid = self._contest(mine)["appeal_id"]
                self.assertEqual(self._row(aid)[:2], ("routed", OPS))
                wire1 = self._clock_runs_out_after_hours(aid)
                [paged] = self._pages_for(aid, seat=OPS)
                self.assertEqual(
                    [m[0] for m in wire1.sent if paged["page_id"] in m[1]],
                    [base.EP_PRIMARY])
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
                    f"blocked {kind} was texted on timeout: {wire2.sent}")
                if kind == "inactive_backup":
                    self._q("UPDATE spine.operators SET active = true WHERE "
                            "tenant_id = %s AND handle = %s", T1, DEAN)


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
                self._last_sql = ""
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
                self._last_sql = sql
                self.queries.append((sql, params))

            def fetchone(self):
                if "SELECT implicated_refs FROM spine.cards" in self._last_sql:
                    return (None,)
                return self._rows.pop(0)

            def fetchall(self):
                return [self._rows.pop(0)]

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
        lock_sql, _ = next(
            (q, p) for q, p in conn.queries if "FROM spine.appeals" in q)
        recipient_sql, recipient_params = next(
            (q, p) for q, p in conn.queries
            if "SELECT o.handle FROM candidate" in q)
        insert_sql, insert_params = next(
            (q, p) for q, p in conn.queries if "INSERT INTO spine.pages" in q)
        self.assertNotIn("created_at", lock_sql,
                         "_page must never select created_at into Python")
        self.assertIn("FOR SHARE", lock_sql)
        self.assertIn(") SELECT o.handle FROM candidate ", recipient_sql)
        self.assertIn("ap.created_at", recipient_sql)
        self.assertEqual(set(recipient_params),
                         {"t", "appeal", "non_contested"})
        self.assertEqual(insert_params[4], SECOND)

    def test_repeat_alarm_fold_and_non_adverse_acts_contract(self):
        """Finding 1 (#669 + #809, R2 P1): `_same_words(hit=True)` does not
        apply `_acted_after_appeal_sql`; calm folding ignores ONLY
        `card.reopened` (for #669's `test_B2`) and already-contested seats,
        while breaking fold after emergency-hold release acts
        (`redirect.contact_attempted`, `redirect.handoff_confirmed`) and
        disposition acts (`report.dispositioned`)."""
        from unittest import mock
        from packages.spine import appeal
        from packages.spine.intake import damper

        tenant = "00000000-0000-4000-8000-000000000001"
        rep = str(uuid.uuid4())
        card = str(uuid.uuid4())

        class _Cur:
            connection = None

            def __init__(self):
                self.calls = []

            def execute(self, sql, params=None):
                self.calls.append((sql, params))

            def fetchall(self):
                return []

        self.assertEqual(appeal._NON_FOLD_BREAKING_ACTS,
                         frozenset({"card.reopened"}))
        with mock.patch.object(damper, "record_content_key", return_value=2):
            hit_cur = _Cur()
            appeal._same_words(hit_cur, tenant, "k", rep, True, card, False)
            hit_sql, hit_params = hit_cur.calls[0]
            self.assertNotIn("fold_ignored", hit_sql)
            self.assertNotIn("non_contested", hit_params)

            calm_cur = _Cur()
            appeal._same_words(calm_cur, tenant, "k", rep, False, card, False)
            calm_sql, calm_params = calm_cur.calls[0]
            self.assertIn("fold_ignored", calm_sql)
            self.assertIn("WHERE NOT EXISTS", calm_sql)
            self.assertIn("card.reopened", calm_params["fold_ignored"])
            for lit in ("redirect.contact_attempted",
                        "redirect.handoff_confirmed",
                        "report.dispositioned"):
                self.assertNotIn(lit, appeal._NON_FOLD_BREAKING_ACTS)
                self.assertNotIn(lit, calm_params["fold_ignored"])

    def test_deliver_due_and_escalation_block_contested_or_shield_roster_seats(
            self):
        """Findings 2 & 3 (#730): `deliver_due` routes to eligible backup
        even when `contact_ref != backup_seat`, suppresses SMS and enters
        `manual_required` when no roster seat is eligible, and `_cascade` /
        `_escalate_one` verify backup seat eligibility strictly inside SQL."""
        from unittest import mock
        from packages.spine import page_delivery, paging
        from packages.spine.escalation import APPEAL_KIND

        tenant = "00000000-0000-4000-8000-000000000001"
        pid = str(uuid.uuid4())
        aid = str(uuid.uuid4())
        card = str(uuid.uuid4())

        class _Conn:
            def __init__(self, ones=None, alls=None, *, primary_row=None):
                self._ones = list(ones or [])
                self._alls = list(alls or [])
                self._primary_row = primary_row
                self._last_sql = ""
                self.calls = []

            def transaction(self):
                return self

            def cursor(self):
                return self

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def execute(self, sql, params=None):
                self._last_sql = sql
                self.calls.append((sql, params))

            def fetchone(self):
                if "spine.current_tenant()" in self._last_sql:
                    return (tenant,)
                if "SELECT card_id FROM spine.pages" in self._last_sql:
                    return (card,)
                if "SELECT implicated_refs FROM spine.cards" in self._last_sql:
                    return (None,)
                if (self._primary_row is not None
                        and "SELECT r.revision, r.seat_ref, r.endpoint"
                        in self._last_sql):
                    return self._primary_row
                return self._ones.pop(0)

            def fetchall(self):
                if "c.implicated_refs IS NOT NULL" in self._last_sql:
                    return []
                return self._alls.pop(0)

        # (a) Contested primary + eligible backup while contact_ref is a
        # different holder (OKAFOR != DEAN) -> delivers to EP_BACKUP.
        wire = base.FakeWire()
        c_backup = _Conn(
            primary_row=(2, OPS, base.EP_PRIMARY),
            ones=[
                (DEAN, base.EP_BACKUP),             # _roster_backup
                (None, None),                       # _lock_page
                (uuid.uuid4(),),                    # INSERT attempt RETURNING
                (pid, "backup", 1, "fake", 2),      # _settle UPDATE
                (card, DEAN),                       # _settle SELECT
            ],
            alls=[[], [], [], [(pid, APPEAL_KIND, OKAFOR, False, True)]],
        )
        with mock.patch.object(page_delivery, "send_frozen",
                               return_value=(False, False)):
            out = page_delivery.deliver_due(c_backup, tenant_id=tenant,
                                            wire=wire)
        self.assertEqual((out["sent"], out["accepted"]), (1, 1), out)
        self.assertEqual([m[0] for m in wire.sent], [base.EP_BACKUP])

        # (b) No eligible roster seat (e.g. primary-only contested or shield
        # primary) -> zero SMS, transitions directly to manual_required.
        wire_none = base.FakeWire()
        c_none = _Conn(
            primary_row=(2, OPS, base.EP_PRIMARY),
            ones=[
                None,                       # _roster_backup
                (None, None),               # _lock_page in _manual_unroutable
                (pid,),                     # INSERT manual_required RETURNING
            ],
            alls=[[], [], [], [(pid, APPEAL_KIND, SECOND, False, False)]],
        )
        with mock.patch.object(page_delivery, "send_frozen",
                               return_value=(False, False)), \
                mock.patch.object(page_delivery, "assert_session_tenant"):
            out_none = page_delivery.deliver_due(
                c_none, tenant_id=tenant, wire=wire_none)
        self.assertEqual((out_none["sent"], out_none["manual"]), (0, 1),
                         out_none)
        self.assertEqual(wire_none.sent, [])

        # (c) _cascade for APPEAL_KIND checks backup eligibility inside SQL.
        c_cas = _Conn(ones=[None])
        self.assertEqual(
            paging._cascade(c_cas, tenant, subject_kind=APPEAL_KIND,
                            subject_id=aid),
            "none_configured")
        self.assertIn("spine.appeals ap", c_cas.calls[0][0])
        self.assertIn("shield_officer", c_cas.calls[0][0])

        # (d) _escalate_one for APPEAL_KIND skips blocked backup -> manual.
        c_esc = _Conn(
            ones=[
                (None, "2026-12-06T00:00:00Z"),  # _lock_page
                (APPEAL_KIND, aid, False),       # page_meta
                None,                            # eligible backup -> None
                (pid,),                          # INSERT manual_required
            ],
            alls=[[("backup",)]],
        )
        with mock.patch.object(page_delivery, "assert_session_tenant"):
            self.assertEqual(page_delivery._escalate_one(c_esc, tenant, pid),
                             "manual")
        roster_sql = next(
            q for q, _ in c_esc.calls
            if q.startswith("SELECT r.revision, r.seat_ref FROM spine.oncall_roster r"))
        self.assertIn("spine.appeals ap", roster_sql)

    def test_direct_to_backup_stale_cascade_and_blank_backup_endpoint_fallback(
            self):
        """R2 P2 hardening (#730):
        (a) `paging.sweep_pages` passes `page_id` to `_cascade` so a timed-out
        direct-to-backup appeal page excludes already-targeted backup seats and
        seals `"cascade": "none_configured"` truthfully;
        (b) `page_delivery.deliver_due` falls back to an eligible primary when
        the backup slot's endpoint is blank even if `contact_ref == backup`."""
        from datetime import datetime, timezone
        import json
        from unittest import mock
        from packages.spine import page_delivery, paging
        from packages.spine.escalation import APPEAL_KIND

        tenant = "00000000-0000-4000-8000-000000000001"
        pid = uuid.uuid4()
        aid = str(uuid.uuid4())
        card = str(uuid.uuid4())
        deadline = datetime(2026, 12, 6, 1, 0, tzinfo=timezone.utc)

        class _Conn:
            def __init__(self, ones=None, alls=None, *, primary_row=None):
                self._ones = list(ones or [])
                self._alls = list(alls or [])
                self._primary_row = primary_row
                self._last_sql = ""
                self.calls = []

            def transaction(self):
                return self

            def cursor(self):
                return self

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def execute(self, sql, params=None):
                self._last_sql = sql
                self.calls.append((sql, params))

            def fetchone(self):
                if "spine.current_tenant()" in self._last_sql:
                    return (tenant,)
                if "SELECT card_id FROM spine.pages" in self._last_sql:
                    return (card,)
                if "SELECT implicated_refs FROM spine.cards" in self._last_sql:
                    return (None,)
                if (self._primary_row is not None
                        and "SELECT r.revision, r.seat_ref, r.endpoint"
                        in self._last_sql):
                    return self._primary_row
                return self._ones.pop(0)

            def fetchall(self):
                if "c.implicated_refs IS NOT NULL" in self._last_sql:
                    return []
                return self._alls.pop(0)

        # (a) sweep_pages passes page_id to _cascade, which checks both
        # page_delivery_attempts (slot = 'backup') and pages.contact_ref.
        with self.subTest(case="direct_to_backup_stale_cascade"):
            c_sweep = _Conn(
                ones=[
                    ({"minutes": 15},),  # _ack_minutes
                    (pid,),              # UPDATE spine.pages RETURNING page_id
                    None,                # _cascade -> already on backup -> None
                    None,                # oncall_contacts -> stop after stale
                ],
                alls=[[(pid, APPEAL_KIND, aid, card, deadline)]],
            )
            with mock.patch.object(paging, "assert_session_tenant"):
                out = paging.sweep_pages(
                    c_sweep, tenant_id=tenant,
                    window_at=lambda now: "after_hours", now=deadline)
            self.assertEqual(out["stale_pages"], 1, out)
            cascade_sql, cascade_params = c_sweep.calls[3]
            self.assertIn("spine.page_delivery_attempts", cascade_sql)
            self.assertIn("a.slot = 'backup'", cascade_sql)
            self.assertIn("p.contact_ref = r.seat_ref", cascade_sql)
            self.assertEqual(cascade_params["page_id"], pid)
            staged_payload = json.loads(c_sweep.calls[4][1][3])
            self.assertEqual(staged_payload["cascade"], "none_configured")

        # (b) Blank backup_endpoint + eligible primary + contact_ref == backup
        # routes to primary rather than falling through to manual_required.
        with self.subTest(case="blank_backup_endpoint_falls_back_to_primary"):
            wire = base.FakeWire()
            c_blank = _Conn(
                primary_row=(2, OPS, base.EP_PRIMARY),
                ones=[
                    (DEAN, "   "),                        # _roster_backup
                    (None, None),                         # _lock_page
                    (uuid.uuid4(),),                      # INSERT attempt
                    (str(pid), "primary", 1, "fake", 2),  # _settle UPDATE
                    (card, OPS),                          # _settle SELECT
                ],
                alls=[[], [], [], [(str(pid), APPEAL_KIND, DEAN, True, True)]],
            )
            with mock.patch.object(page_delivery, "send_frozen",
                                   return_value=(False, False)):
                out_blank = page_delivery.deliver_due(
                    c_blank, tenant_id=tenant, wire=wire,
                    judgment=page_delivery.Judgment(clock=lambda: 0.0))
            self.assertEqual((out_blank["sent"], out_blank["accepted"],
                              out_blank["manual"]), (1, 1, 0), out_blank)
            self.assertEqual([m[0] for m in wire.sent], [base.EP_PRIMARY])


if __name__ == "__main__":
    unittest.main()
