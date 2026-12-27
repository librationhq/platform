"""A PAGE THAT COULD NOT BE SENT IN TIME IS STILL TEXTED (issues #935 and #2271).

A send freeze, or a text service that cannot be reached, holds a page. If it lasts longer than the page's answering
time, the page is recorded as unanswered and put on the console's manual list, although nobody was ever texted. Before
this change that was the end of it: the telephone of the person on call never rang, not even once sending was possible
again. Live PostgreSQL 18 under `spine_app`; emergency pages wait out one real minute, since 0127 lets nobody move
their deadline.

Fictional data only (`555-01xx`, fictional seat handles).
"""
from __future__ import annotations

import json
import pathlib
import sys
import time
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import page_delivery, paging, worker  # noqa: E402
from packages.spine.escalation import APPEAL_KIND  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendNotAttempted  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_wave_c4e_paging_w6_3_pg as c4e  # noqa: E402
from packages.spine.triage import release  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402

PRIMARY, BACKUP, DESK, NEXT = c4e.SEAT_PRIMARY, c4e.SEAT_BACKUP, c4e.SEAT_DESK, c4e.SEAT_OTHER
EP_PRIMARY, EP_BACKUP = c4e.EP_PRIMARY, c4e.EP_BACKUP
#: BY HAND: how many held pages with no backup bound one beat texts at most, in the last of its two passes.
LATE = 5


class Crash(BaseException):
    """The worker dying after the intent is written, before anything leaves."""


class Wire:
    """A text service that opens first, as the shipped one does. `down`: it cannot be reached. `during` runs once,
    while the first send is open and before its intent is written. `dies`: the worker dies with the request unsent.
    `lost`: the request left and no answer came. `breaks`: it left and then something nobody expected was raised.
    `fault`: pages whose text cannot even be opened, for a reason nobody expected. `takes`: the seconds each request
    takes, on `clock`, which the worker reads and nothing else moves."""

    wire = "fake_held"

    def __init__(self, *, down=False, during=None, dies=False, lost=False, breaks=False, fault=(), takes=0.0):
        self.down, self.during, self.dies, self.lost = down, during, dies, lost
        self.breaks, self.fault, self.takes, self.clock = breaks, fault, takes, 0.0
        self.opened, self.sent = [], []

    def open_send(self, *, endpoint, body, client_ref):
        self.opened.append(endpoint)
        during, self.during = self.during, None
        if during is not None:
            during()
        if self.down:
            raise SendNotAttempted("fictional: the provider could not be reached")
        if _page_of(body) in self.fault:
            raise ValueError("fictional: a fault of the seam")
        return _Open(self, endpoint, body, client_ref)

    def numbers(self):
        return [endpoint for endpoint, _b, _r in self.sent]

    def pages(self):
        return [_page_of(body) for _e, body, _r in self.sent]


class _Open:
    def __init__(self, wire, *call):
        self.wire, self.call = wire, call

    def send(self):
        if self.wire.dies:
            raise Crash()
        self.wire.sent.append(self.call)
        self.wire.clock += self.wire.takes
        if self.wire.lost:
            raise SendAmbiguous("fictional: no answer came")
        if self.wire.breaks:
            raise ValueError("fictional: a fault of the seam")
        return "SM-" + self.call[2][:8]

    def close(self):
        pass


def _page_of(body):
    return body.rsplit("(ref ", 1)[1].split(")", 1)[0]


class _Held(unittest.TestCase):
    _C = c4e.WaveC4EPagingW63LivePGTest       # its helpers, not its tests
    _campus, _app_conn, _at, _as, _set_roster = _C._campus, _C._app_conn, _C._at, _C._as, _C._set_roster
    _seed_card, _seed_page_row = _C._seed_card, _C._seed_page_row
    _seed_escalation_task, _seed_high_need_task = _C._seed_escalation_task, _C._seed_high_need_task

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.client = c4e.TestClient(c4e.app)
        cls.addClassCleanup(cls.client.close)

    def _new_campus(self, backup=None):
        t, _ = self._campus((PRIMARY, BACKUP, DESK, NEXT))
        self.owner.execute("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) VALUES (%s, %s)", (t, PRIMARY))
        self._set_roster(t, DESK, PRIMARY, backup)
        return t

    def _freeze(self, tenant, frozen):
        set_freeze(self._app_conn(tenant), actor_ref=DESK, reason="Fictional: a drill.", frozen=frozen,
                   tenant_id=tenant)

    def _every_model_call_fails(self):
        self.addCleanup(self.owner.execute, "DELETE FROM spine.provider_health")
        health = DbProviderHealth(lambda: psycopg.connect(db_util.DSN, autocommit=True), provider="anthropic")
        for _ in range(4):
            health.record(ok=False, latency_ms=25000)
        self.assertTrue(health.is_open)

    def _worker_beat(self, tenant, wire):
        """One beat of the real worker; the numbers it texted."""
        before = len(wire.sent)
        out = worker.beat(self._app_conn(tenant), tenant_id=tenant, adapter=wire, window_at=c4e.BUSINESS_HOURS,
                          claimant="fictional-held",
                          send_budget=SendBudget(SEND_BUDGET_SECONDS, clock=lambda: wire.clock))
        for organ in ("emergency_handoff", "page", "page_delivery"):
            self.assertNotIn(organ, out["errors"], out)
        return wire.numbers()[before:]

    def _halves(self, tenant, wire):
        """One beat of the real worker: the pages texted in its first delivery pass, and in its last."""
        lane, marks = worker._page_lane, [len(wire.sent)]

        def between(*args, **kw):
            marks.append(len(wire.sent))
            return lane(*args, **kw)
        with mock.patch.object(worker, "_page_lane", between):
            self._worker_beat(tenant, wire)
        return wire.pages()[marks[0]:marks[1]], wire.pages()[marks[1]:]

    def _pass(self, tenant, wire):
        """A delivery pass by itself, which is a last one; the pages it texted."""
        before = len(wire.sent)
        page_delivery.beat(self._app_conn(tenant), tenant_id=tenant, wire=wire,
                           judgment=page_delivery.Judgment(clock=lambda: wire.clock))
        return wire.pages()[before:]

    def _tries(self, tenant, page):
        """[(slot, try, state, who)]"""
        return self.owner.execute(
            "SELECT a.slot, a.try_no, a.state, r.seat_ref FROM spine.page_delivery_attempts a "
            "JOIN spine.oncall_roster r ON r.tenant_id = a.tenant_id AND r.revision = a.roster_revision "
            "  AND r.slot = a.slot WHERE a.tenant_id = %s AND a.page_id = %s ORDER BY a.created_at, a.try_no",
            (tenant, page)).fetchall()

    def _asked_for_by_hand(self, tenant):
        """The pages the console lists as waiting for the manual path."""
        r = self._as(tenant, DESK, "GET", "/api/console/pages/manual-required")
        self.assertEqual(r.status_code, 200, r.text)
        return [p["page_id"] for p in r.json()["pages"]]

    def _owed_to(self, page):
        """(number, seat): the backup the page is bound to, or else the person on call."""
        [bound] = self.owner.execute("SELECT roster_revision IS NOT NULL FROM spine.page_deliveries "
                                     "WHERE page_id = %s", (page,)).fetchone()
        return (EP_BACKUP, BACKUP) if bound else (EP_PRIMARY, PRIMARY)

    def _acknowledge(self, tenant, page, who):
        r = self._as(tenant, who, "POST", f"/api/console/pages/{page}/acknowledge", {})
        self.assertEqual(r.status_code, 200, r.text)


class EmergencyPagesThatCouldNotLeave(_Held):
    """The whole way, through the real worker: an emergency nobody was told of."""

    NAMES = ("freeze", "service down", "freeze, backup", "service down, backup", "confirmed", "confirmed, backup",
             "confirmed at the last moment", "answered", "first in line")

    def _held(self, name):
        """(campus, page) of an emergency page that nobody was texted and that stands on the manual list. All are
        built once: the deadline is the real clock's, under a one-minute policy put back at once. The roster names
        a backup only where the name says so."""
        cls = type(self)
        if not hasattr(cls, "_made"):
            cls._made = self._build()
        return cls._made[name]

    def _build(self):
        clock = self.owner.execute("SELECT value::text FROM spine.send_policy "
                                   "WHERE policy_key = 'oncall_page_ack'").fetchone()[0]
        put = "UPDATE spine.send_policy SET value = %s::jsonb WHERE policy_key = 'oncall_page_ack'"
        made = {}
        self.owner.execute(put, ('{"minutes": 1}',))
        try:
            for name in self.NAMES:
                t = self._new_campus(BACKUP if "backup" in name else None)
                if name.startswith("first in line"):
                    for _ in range(LATE + 2):
                        older = self._seed_card(t, shield_level="default")
                        self._seed_page_row(t, card_id=older, contact_ref=PRIMARY, subject_kind="escalation_task",
                                            subject_id=self._seed_escalation_task(t, older), overdue=True)
                card, machine = self._seed_card(t, shield_level="default"), self._app_conn(t)
                episode = machine.execute(
                    "INSERT INTO spine.emergency_handoffs (tenant_id, card_id) VALUES (%s, %s) "
                    "RETURNING episode_id::text", (t, card)).fetchone()[0]
                self.assertEqual(paging._page(
                    machine, tenant_id=t, subject_kind="emergency_handoff", subject_id=episode, card_id=card,
                    contact_ref=PRIMARY, channel="seam", ack_minutes=1, extra={}), 1)
                made[name] = (t, self.owner.execute(
                    "SELECT page_id::text FROM spine.pages WHERE tenant_id = %s AND subject_id = %s",
                    (t, episode)).fetchone()[0])
        finally:
            self.owner.execute(put, (clock,))
        blocked = {}
        for name, (t, _page) in made.items():
            if not name.startswith("service"):
                self._freeze(t, True)
            blocked[name] = Wire(down=name.startswith("service"))
            self.assertEqual(self._worker_beat(t, blocked[name]), [])
        bound = time.monotonic() + 120
        while not self.owner.execute(
                "SELECT bool_and(ack_deadline < clock_timestamp()) FROM spine.pages WHERE page_id = ANY(%s::uuid[])",
                ([page for _t, page in made.values()],)).fetchone()[0]:
            self.assertLess(time.monotonic(), bound, "a deadline never passed")
            time.sleep(0.5)
        for name, (t, page) in made.items():
            self.assertEqual(self._worker_beat(t, blocked[name]), [])
            self.assertIn(page, self._asked_for_by_hand(t), "the manual path is asked for, as before")
        return made

    def _confirm(self, tenant, page):
        [card] = self.owner.execute("SELECT card_id::text FROM spine.pages WHERE page_id = %s", (page,)).fetchone()
        self.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
        for overlay in ("engaged", "contact_attempted"):
            self.owner.execute("UPDATE spine.cards SET overlay = %s WHERE tenant_id = %s AND card_id = %s",
                               (overlay, tenant, card))
        release.confirm_handoff(self._app_conn(tenant), tenant_id=tenant, card_id=card, actor_ref=DESK,
                                reason="Fictional: they are with the counsellor.")

    def test_1_the_person_on_call_is_texted_once_when_sending_is_possible_again(self):
        """RED on main for both ways in: nobody is texted, ever."""
        for name in ("freeze", "service down", "freeze, backup", "service down, backup"):
            t, page = self._held(name)
            with self.subTest(name):
                if name.startswith("freeze"):
                    self._freeze(t, False)
                wire = Wire()
                number, seat = self._owed_to(page)
                self.assertEqual([self._worker_beat(t, wire) for _ in range(3)], [[number], [], []])
                self.assertEqual(self._asked_for_by_hand(t), [page], "the text took the manual path away")
                self._acknowledge(t, page, seat)
                self.assertEqual(self._worker_beat(t, wire), [])

    def test_2_nobody_is_texted_about_an_emergency_a_human_has_confirmed(self):
        """RED if a held page's try asks nothing about its emergency: the freeze is lifted after a named human
        confirmed that the person is in care, and a telephone rings for it all the same."""
        for name in ("confirmed", "confirmed, backup"):
            t, page = self._held(name)
            with self.subTest(name):
                self._confirm(t, page)
                self._freeze(t, False)
                wire = Wire()
                self.assertEqual([self._worker_beat(t, wire) for _ in range(2)], [[], []])
                self.assertEqual(wire.opened, [], "the text service was called for nothing")
                self.assertEqual(self._asked_for_by_hand(t), [page])

    def test_3_a_confirmation_while_the_text_is_being_opened_stops_it(self):
        """RED if only the choice of pages asks, and not the intent under the page's lock."""
        t, page = self._held("confirmed at the last moment")
        self._freeze(t, False)
        wire = Wire(during=lambda: self._confirm(t, page))
        self.assertEqual([self._worker_beat(t, wire) for _ in range(2)], [[], []])
        self.assertEqual((wire.opened, self._tries(t, page)), ([EP_PRIMARY], []))

    def test_4_nobody_is_texted_after_an_answer(self):
        t, page = self._held("answered")
        self._acknowledge(t, page, PRIMARY)
        self._freeze(t, False)
        wire = Wire()
        self.assertEqual([self._worker_beat(t, wire) for _ in range(2)], [[], []])
        self.assertEqual(wire.opened, [])

    def test_5_new_pages_go_first_and_then_the_emergency_before_older_held_pages(self):
        """RED if a new page waits for a held one, or if the held pages go by age alone: there are more of them than
        one pass texts."""
        t, page = self._held("first in line")
        self._freeze(t, False)
        new = [self._seed_page_row(t, card_id=None, contact_ref=PRIMARY, subject_kind="stopped_beat")
               for _ in range(2)]
        texted = self._pass(t, Wire())
        self.assertEqual((set(texted[:2]), texted[2], len(texted)), (set(new), page, LATE + 2))


class OtherPagesThatCouldNotLeave(_Held):
    """The same for every other kind of page. Their deadlines may be set in the past, so nothing waits."""

    KINDS = ("escalation_task", "restore_reach_high_need", APPEAL_KIND, "fold_quarantine", "record_request_unanswered",
             "record_request_flood", "stopped_beat", "observer_silent", "harm_risk_model", "harm_risk_notify")
    #: BY HAND: the kinds whose end is seen, so that a text long after the page was written is still true.
    SEEN = ("escalation_task", "restore_reach_high_need", APPEAL_KIND)

    def _page_about(self, t, kind="escalation_task", *, overdue=True, card=None):
        """An unanswered page and the thing it is about; card-free kinds have no card."""
        subject = None
        if kind in ("escalation_task", "restore_reach_high_need", APPEAL_KIND):
            card = card or self._seed_card(t, shield_level="default")
        if kind == "escalation_task":
            subject = self._seed_escalation_task(t, card)
        elif kind == "restore_reach_high_need":
            subject = self._seed_high_need_task(t, card)
        elif kind == APPEAL_KIND:
            subject = self.owner.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns) "
                "VALUES (%s, %s, 'member-fictional-held', '{}'::jsonb) RETURNING appeal_id::text",
                (t, card)).fetchone()[0]
        return self._seed_page_row(t, card_id=card, contact_ref=PRIMARY, subject_kind=kind, subject_id=subject,
                                   overdue=overdue)

    def _list(self, t, pages):
        """The freeze outlasts the answering time: every page is put on the manual list or bound to the backup, and
        nobody was texted."""
        self._freeze(t, True)
        wire = Wire()
        self.assertEqual(self._worker_beat(t, wire), [])
        self.assertEqual(self.owner.execute(
            "SELECT count(*) FROM spine.page_deliveries WHERE tenant_id = %s AND page_id = ANY(%s::uuid[])",
            (t, pages)).fetchone()[0], len(pages))

    def _one(self, kind="escalation_task", backup=None):
        """(campus, page): held past its time under a freeze that is lifted again."""
        t = self._new_campus(backup)
        page = self._page_about(t, kind)
        self._list(t, [page])
        self._freeze(t, False)
        return t, page

    def _of(self, page, column):
        return self.owner.execute(f"SELECT {column}::text FROM spine.pages WHERE page_id = %s",
                                  (page,)).fetchone()[0]

    def _close(self, t, page):
        self.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
        for change in ("spine.audiences SET status = 'served'", "spine.cards SET base = 'closed_not_campus'"):
            self.owner.execute(f"UPDATE {change} WHERE tenant_id = %s AND card_id = %s",
                               (t, self._of(page, "card_id")))

    def _resolve(self, t, page):
        for table, word in (("escalation_tasks", "resolution_note"), ("restore_reach_tasks", "resolved_reason")):
            self.owner.execute(
                f"UPDATE spine.{table} SET resolved_at = now(), resolved_by = %s, {word} = 'Fictional: they were met.' "
                "WHERE tenant_id = %s AND task_id = %s", (DESK, t, self._of(page, "subject_id")))

    def _answer_the_appeal(self, t, page):
        appeal = self._of(page, "subject_id")
        self.owner.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
            "VALUES (%s, %s, 'appeal.answered', %s::jsonb)",
            (t, self._of(page, "card_id"), json.dumps(
                {"appeal_id": appeal, "outcome": "covered", "reason": "Fictional: the notice reached her building.",
                 "_actor": {"type": "human", "ref": DESK}})))
        self.owner.execute("UPDATE spine.appeals SET state = 'answered', answer_class = 'covered', answered_by = %s "
                           "WHERE tenant_id = %s AND appeal_id = %s", (DESK, t, appeal))

    def _works_here(self, t, who, active):
        self.owner.execute("UPDATE spine.operators SET active = %s WHERE tenant_id = %s AND handle = %s",
                           (active, t, who))

    def _lease_over(self, t):
        self.owner.execute("UPDATE spine.page_delivery_attempts SET lease_until = now() - interval '1 second' "
                           "WHERE tenant_id = %s AND state = 'submitting'", (t,))

    # ── who is texted, and once ─────────────────────────────────────────

    def test_1_the_first_text_leaves_for_the_kinds_whose_end_is_seen(self):
        """A stopped beat may be back and a freeze's own page is about a freeze that is over: with no backup bound
        those stay listed and untexted, as before. A bound backup gets every kind, as before."""
        for backup, texted, slot, who in ((None, self.SEEN, "primary", PRIMARY),
                                          (BACKUP, self.KINDS, "backup", BACKUP)):
            with self.subTest(backup=backup):
                t = self._new_campus(backup)
                pages = {kind: self._page_about(t, kind) for kind in self.KINDS}
                self._list(t, list(pages.values()))
                self._freeze(t, False)
                wire = Wire()
                for _ in range(4):
                    self._worker_beat(t, wire)
                self.assertEqual({kind: self._tries(t, page) for kind, page in pages.items()},
                                 {kind: [(slot, 1, "accepted", who)] if kind in texted else [] for kind in self.KINDS})
                self.assertCountEqual(wire.pages(), [pages[kind] for kind in texted])
                self.assertEqual(len(wire.opened), len(texted), "the text service was called for nothing")
                if backup is None:
                    self.assertLessEqual(set(pages.values()), set(self._asked_for_by_hand(t)))

    def test_2_the_text_goes_to_the_person_on_the_roster_now(self):
        """They can answer it, although the page was written for the person before them."""
        t, page = self._one()
        self._set_roster(t, DESK, NEXT)
        self.assertEqual(self._worker_beat(t, Wire()), [EP_PRIMARY])
        self.assertEqual(self._tries(t, page), [("primary", 1, "accepted", NEXT)])
        self._acknowledge(t, page, NEXT)

    def test_3_the_same_rule_chooses_the_person_as_at_every_first_text(self):
        """A person named in the report itself, or no longer working there, is never texted about it."""
        t, page = self._one()
        self._set_roster(t, DESK, PRIMARY, BACKUP)
        self._works_here(t, PRIMARY, False)
        self.assertEqual(self._worker_beat(t, Wire()), [EP_BACKUP])
        self.assertEqual(self._tries(t, page), [("backup", 1, "accepted", BACKUP)])
        with self.subTest("nobody may be texted"):
            t, page = self._one()
            self._works_here(t, PRIMARY, False)
            wire = Wire()
            with mock.patch.object(page_delivery, "_manual_unroutable_appeal", side_effect=AssertionError("asked")):
                self.assertEqual(self._worker_beat(t, wire), [])   # it stands on the manual list already
            self.assertEqual((wire.opened, self._asked_for_by_hand(t)), ([], [page]))

    def test_4_with_a_backup_bound_only_the_backup_is_texted(self):
        """As before this change (`test_page_delivery` W36d); the person on call is not texted beside them."""
        t, page = self._one(backup=BACKUP)
        self.assertEqual([self._worker_beat(t, Wire()) for _ in range(3)], [[EP_BACKUP], [], []])
        self.assertEqual(self._tries(t, page), [("backup", 1, "accepted", BACKUP)])
        with self.subTest("one who no longer works here"):
            # Nobody is texted, as before: the manual path is what is left (test_wave_c4e test_2). RED if every pass
            # opens the text service for it all the same.
            t, page = self._one(backup=BACKUP)
            self._works_here(t, BACKUP, False)
            wire = Wire()
            self.assertEqual([self._worker_beat(t, wire) for _ in range(2)], [[], []])
            self.assertEqual((wire.opened, self._tries(t, page)), ([], []))
        with self.subTest("the order"):
            # The order of the listing, as before. RED if a page that was texted in time goes before the held one.
            t = self._new_campus(BACKUP)
            in_time = self._page_about(t, overdue=False)
            self.assertEqual(self._worker_beat(t, Wire()), [EP_PRIMARY])
            held = self._page_about(t)
            self._list(t, [held])
            self.owner.execute("UPDATE spine.pages SET ack_deadline = now() - interval '1 minute' WHERE page_id = %s",
                               (in_time,))
            self.assertEqual(self._worker_beat(t, Wire()), [])
            self._freeze(t, False)
            self.assertEqual(self._pass(t, Wire()), [held, in_time])

    def test_5_a_page_listed_while_its_first_text_is_being_opened_is_still_texted_once(self):
        """The answering time runs out in that very moment. RED if the intent refuses every listed page (nobody is
        ever texted), or if it does not ask whether a backup is bound (two people are), or which kind it is."""
        for kind, backup, texted in (("escalation_task", None, [EP_PRIMARY]), ("escalation_task", BACKUP, [EP_BACKUP]),
                                     ("stopped_beat", None, []), ("stopped_beat", BACKUP, [EP_BACKUP])):
            with self.subTest(kind=kind, backup=backup):
                t = self._new_campus(backup)
                page = self._page_about(t, kind)

                def runs_out():
                    conn = self._app_conn(t)
                    self.assertEqual(paging.sweep_stale_pages(conn, tenant_id=t), 1)
                    page_delivery.escalate_due(conn, tenant_id=t)
                wire = Wire(during=runs_out)
                for _ in range(3):
                    self._pass(t, wire)
                self.assertEqual((wire.opened[0], wire.numbers()), (EP_PRIMARY, texted))
                self.assertEqual(len(self._tries(t, page)), len(texted))

    def test_6_a_page_that_was_texted_in_time_is_not_texted_again(self):
        """RED if being on the manual list is enough: its first text was sent before it got there."""
        t = self._new_campus()
        page = self._page_about(t, overdue=False)
        self.assertEqual(self._worker_beat(t, Wire()), [EP_PRIMARY])
        self.owner.execute("UPDATE spine.pages SET ack_deadline = now() - interval '1 minute' WHERE page_id = %s",
                           (page,))
        self.assertEqual([self._worker_beat(t, Wire()) for _ in range(3)], [[], [], []])
        self.assertEqual(self._asked_for_by_hand(t), [page])

    def test_17_the_pass_that_lists_a_page_leaves_its_text_to_the_next(self):
        """Nothing stops a text here: the worker itself stood still past the answering time. RED if the page is never
        texted; the one pass between is `test_batch53c_seats_guards_pg`'s rule."""
        t = self._new_campus()
        page = self._page_about(t)
        self.assertEqual(paging.sweep_stale_pages(self._app_conn(t), tenant_id=t), 1)
        wire = Wire()
        self.assertEqual([self._pass(t, wire) for _ in range(3)], [[], [page], []])
        self.assertEqual((wire.numbers(), self._asked_for_by_hand(t)), ([EP_PRIMARY], [page]))

    # ── when it is over ─────────────────────────────────────────────────

    def test_7_nobody_is_texted_about_what_is_already_settled(self):
        """RED if a held page's try asks nothing about what the page is about."""
        for kind, over in (("escalation_task", self._resolve), ("escalation_task", self._close),
                           ("restore_reach_high_need", self._resolve), (APPEAL_KIND, self._answer_the_appeal),
                           (None, lambda t, page: self._acknowledge(t, page, PRIMARY))):
            for backup in (None, BACKUP):
                with self.subTest(kind=kind, over=getattr(over, "__name__", "answered"), backup=backup):
                    t, page = self._one(kind or "escalation_task", backup)
                    over(t, page)
                    wire = Wire()
                    self.assertEqual([self._worker_beat(t, wire) for _ in range(2)], [[], []])
                    self.assertEqual((wire.opened, self._tries(t, page)), ([], []))

    def test_8_a_closed_report_silences_neither_an_appeal_nor_a_person_never_reached(self):
        """RED if every page dies with its card: an appeal is about a closed report, and a person who needs more
        help and was never reached is still not reached."""
        for kind in (APPEAL_KIND, "restore_reach_high_need"):
            with self.subTest(kind):
                t, page = self._one(kind)
                self._close(t, page)
                self.assertEqual([self._worker_beat(t, Wire()) for _ in range(2)], [[EP_PRIMARY], []])
                self.assertEqual(self._tries(t, page), [("primary", 1, "accepted", PRIMARY)])

    def test_9_what_is_settled_while_the_text_is_being_opened_stops_it(self):
        """RED if only the choice of pages asks, and not the intent under the page's lock."""
        for over in (self._resolve, self._close, lambda t, page: self._acknowledge(t, page, PRIMARY)):
            for backup in (None, BACKUP):
                with self.subTest(over=over.__name__, backup=backup):
                    t, page = self._one(backup=backup)
                    wire = Wire(during=lambda: over(t, page))
                    self.assertEqual([self._worker_beat(t, wire) for _ in range(2)], [[], []])
                    self.assertEqual((len(wire.opened), self._tries(t, page)), (1, []))

    # ── a crash, a lost answer, two workers ─────────────────────────────

    def test_10_a_worker_that_dies_before_the_text_leaves_costs_nobody_the_text(self):
        """The intent is written and nothing left. RED if the one re-send stops at the manual list."""
        t, page = self._one()
        with self.assertRaises(Crash):
            self._pass(t, Wire(dies=True))
        self.assertEqual(self._tries(t, page), [("primary", 1, "submitting", PRIMARY)])
        wire = Wire()
        self.assertEqual(self._worker_beat(t, wire), [], "its lease still runs: another worker may be sending it")
        self._lease_over(t)
        self.assertEqual([self._worker_beat(t, wire) for _ in range(3)], [[EP_PRIMARY], [], []])
        self.assertEqual(self._tries(t, page), [("primary", 1, "unknown", PRIMARY),
                                                ("primary", 2, "accepted", PRIMARY)])
        self.assertEqual(wire.sent[0][2], self.owner.execute(
            "SELECT attempt_id::text FROM spine.page_delivery_attempts WHERE page_id = %s AND try_no = 1",
            (page,)).fetchone()[0], "the service cannot tell it is the same text")

    def test_11_a_lost_answer_is_tried_once_more_and_no_third_time(self):
        t, page = self._one()
        self.assertEqual([self._worker_beat(t, Wire(lost=True)) for _ in range(4)], [[EP_PRIMARY]] * 2 + [[], []])
        self.assertEqual([try_[1:3] for try_ in self._tries(t, page)], [(1, "unknown"), (2, "unknown")])
        with self.subTest("nor once it is settled"):
            t, page = self._one()
            self.assertEqual(self._pass(t, Wire(lost=True)), [page])
            self._resolve(t, page)
            wire = Wire()
            self.assertEqual([self._worker_beat(t, wire) for _ in range(2)], [[], []])
            self.assertEqual(wire.opened, [], "the text service was called for nothing")

    def test_12_two_workers_at_once_send_one_text(self):
        """The second beats the campus while the first has the text open."""
        for backup in (None, BACKUP):
            with self.subTest(backup=backup):
                t, page = self._one(backup=backup)
                second = Wire()
                first = Wire(during=lambda: self._worker_beat(t, second))
                self._worker_beat(t, first)
                self.assertEqual((first.sent, second.pages()), ([], [page]))
                self.assertEqual(len(self._tries(t, page)), 1)
        with self.subTest("each would text somebody else"):
            t, page = self._one()
            self._set_roster(t, DESK, PRIMARY, BACKUP)
            second = Wire()

            def during():
                self._works_here(t, PRIMARY, False)
                self._worker_beat(t, second)
                self._works_here(t, PRIMARY, True)
            first = Wire(during=during)
            self._worker_beat(t, first)
            self.assertEqual((first.opened, first.sent, second.numbers()), ([EP_PRIMARY], [], [EP_BACKUP]))

    # ── many at once ────────────────────────────────────────────────────

    def test_13_a_long_freeze_over_many_pages_ends_in_no_storm(self):
        """Two more than two passes hold. A page written since then does not wait behind them. With a backup bound all
        leave in the first pass, as before this change: RED if anybody is told later than that."""
        for backup in (None, BACKUP):
            with self.subTest(backup=backup):
                t = self._new_campus(backup)
                held = [self._page_about(t) for _ in range(2 * LATE + 2)]
                self._list(t, held)
                self._freeze(t, False)
                fresh = [self._page_about(t, "fold_quarantine", overdue=False) for _ in range(LATE + 1)]
                wire = Wire()
                passes = [self._pass(t, wire) for _ in range(4)]
                self.assertEqual([len(p) for p in passes], [LATE + len(fresh), LATE, 2, 0] if backup is None else
                                 [len(held) + len(fresh), 0, 0, 0])
                self.assertLessEqual(set(fresh), set(passes[0][:len(fresh)] if backup is None else passes[0]))
                self.assertCountEqual(wire.pages(), held + fresh)

        with self.subTest("each text leaves and then breaks something"):
            t = self._new_campus()
            self._list(t, [self._page_about(t) for _ in range(LATE + 1)])
            self._freeze(t, False)
            wire = Wire(breaks=True)
            with self.assertRaises(RuntimeError):
                self._pass(t, wire)
            self.assertEqual(len(wire.sent), LATE)

    def test_14_a_page_that_cannot_be_texted_stops_no_other_page(self):
        """RED if a fault ends the pass, or if a page that cannot be texted uses up a place of the pass: the
        faulty pages are the oldest, and as many as one pass texts. The fault is still the pass's error."""
        for where in ("the text service", "the record"):
            with self.subTest(where):
                t = self._new_campus()
                bad = [self._page_about(t) for _ in range(LATE)]
                good = [self._page_about(t) for _ in range(2)]
                self._list(t, bad + good)
                self._freeze(t, False)
                fresh = self._page_about(t, "fold_quarantine", overdue=False)
                wire = Wire(fault=bad if where == "the text service" else ())
                if where == "the record":
                    self._refuse_the_record_of(bad)
                with self.assertRaises((RuntimeError, psycopg.Error)):
                    self._pass(t, wire)
                self.assertCountEqual(wire.pages(), good + [fresh])
                self.assertEqual({page: self._tries(t, page) for page in bad}, {page: [] for page in bad})

    def _refuse_the_record_of(self, pages):
        name = "fictional_refusal_" + uuid.uuid4().hex[:8]
        listed = ",".join(f"'{uuid.UUID(page)}'" for page in pages)
        self.owner.execute(
            f"CREATE FUNCTION spine.{name}() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN "
            f"IF NEW.page_id IN ({listed}) THEN RAISE EXCEPTION 'fictional: not written'; END IF; RETURN NEW; END $$")
        self.owner.execute(f"CREATE TRIGGER {name} BEFORE INSERT ON spine.page_delivery_attempts "
                           f"FOR EACH ROW EXECUTE FUNCTION spine.{name}()")
        self.addCleanup(self.owner.execute, f"DROP FUNCTION spine.{name}() CASCADE")

        with self.subTest("the re-send"):
            t = self._new_campus()
            bad = self._page_about(t)
            self._list(t, [bad])
            self._freeze(t, False)
            self.assertEqual(self._pass(t, Wire(lost=True)), [bad])
            good = self._page_about(t)
            self._list(t, [good])
            self._freeze(t, False)
            fresh = self._page_about(t, "fold_quarantine", overdue=False)
            wire = Wire(fault=[bad])
            with self.assertRaises(RuntimeError):
                self._pass(t, wire)
            self.assertEqual(wire.pages(), [fresh, good])

    def test_15_a_new_page_that_cannot_be_texted_stops_no_held_page(self):
        t = self._new_campus()
        held = self._page_about(t)
        self._list(t, [held])
        self._freeze(t, False)
        fresh = self._page_about(t, "fold_quarantine", overdue=False)
        wire = Wire(fault=[fresh])
        with self.assertRaises(RuntimeError):
            self._pass(t, wire)
        self.assertEqual(wire.pages(), [held])

    def test_16_a_standing_freeze_opens_the_text_service_for_no_held_page(self):
        """RED if the choice of pages forgets the freeze: every held page would cost a call at every pass."""
        t = self._new_campus()
        self._list(t, [self._page_about(t)])
        wire = Wire()
        out = page_delivery.beat(self._app_conn(t), tenant_id=t, wire=wire)
        self.assertEqual((wire.opened, out["frozen"], out["held"]), ([], "campus", 0))

    def test_18_a_new_page_waits_for_no_second_try_of_a_held_one(self):
        """An unanswered text ends the beat for every other page (#946). RED if a held page's re-send goes first."""
        t, page = self._one()
        self.assertEqual(self._pass(t, Wire(lost=True)), [page])
        new = self._page_about(t, overdue=False)
        self.assertEqual(self._pass(t, Wire()), [new, page])

    def test_19_a_wall_is_met_once_in_a_pass_for_all_held_pages(self):
        """The text service cannot be reached, or a freeze is thrown while the pass runs. RED if every held page
        opens the service again. The new pages are each tried, as before; nobody's text is lost."""
        for wall in ("service down", "freeze"):
            with self.subTest(wall):
                t = self._new_campus()
                held = [self._page_about(t) for _ in range(LATE)]
                self._list(t, held)
                self._freeze(t, False)
                if wall == "freeze":
                    wire = Wire(during=lambda: self._freeze(t, True))
                    self.assertEqual((self._pass(t, wire), len(wire.opened)), ([], 1))
                    self._freeze(t, False)
                new = [self._page_about(t, overdue=False) for _ in range(2)]
                if wall == "service down":
                    wire = Wire(down=True)
                    self.assertEqual([self._pass(t, wire) for _ in range(2)], [[], []])
                    self.assertEqual(len(wire.opened), 2 * (len(new) + 1))
                self.assertCountEqual(self._pass(t, Wire()), new + held)

    def test_20_a_danger_found_in_the_middle_of_a_beat_waits_for_no_held_page(self):
        """The service takes every text and never answers, which ends the beat's texts (#946). Between the two passes
        the worker finds that every model call fails, and pages somebody. RED if a held page is tried in the first
        pass: that new page would then get no try in this beat, and it always got one."""
        for held in (1, LATE):
            t = self._new_campus()
            pages = [self._page_about(t) for _ in range(held)]
            self._list(t, pages)
            self._freeze(t, False)
            self._every_model_call_fails()
            wire = Wire(lost=True, takes=10.0)
            beats = [self._halves(t, wire) for _ in range(3)]
            [danger] = self.owner.execute("SELECT page_id::text FROM spine.pages WHERE tenant_id = %s "
                                          "AND subject_kind = 'harm_risk_model'", (t,)).fetchone()
            self.owner.execute("DELETE FROM spine.provider_health")
            with self.subTest("the new page: its try at once, its second in the next beat", held=held):
                self.assertEqual(beats[:2], [([], [danger]), ([danger], [])])
            with self.subTest("then the held ones", held=held):
                self.assertEqual((beats[2][0], len(beats[2][1])), ([], 1))
                self.assertIn(beats[2][1][0], pages)

    def test_21_the_first_pass_of_a_beat_sends_what_it_always_sent_and_no_more(self):
        """RED if a held page is tried in it, or if a bound backup, or the second try of a page that was texted in time,
        now waits for the last pass."""
        for backup in (None, BACKUP):
            with self.subTest(backup=backup):
                t, page = self._one(backup=backup)
                self.assertEqual(self._halves(t, Wire()), ([], [page]) if backup is None else ([page], []))
        with self.subTest("a second try"):
            t = self._new_campus()
            page = self._page_about(t, overdue=False)
            self.assertEqual(self._pass(t, Wire(lost=True)), [page])
            self.assertEqual(self._halves(t, Wire()), ([page], []))
        with self.subTest("a held page's second try"):
            t, page = self._one()
            self.assertEqual(self._pass(t, Wire(lost=True)), [page])
            self.assertEqual(self._halves(t, Wire()), ([], [page]))

    def test_22_a_slow_service_ends_the_turn_of_the_held_pages(self):
        """It answers each text after 19 seconds. RED if only their number bounds them: five would hold the codes
        members wait for, and the next beat, for a minute and a half. What a new page takes is not counted."""
        t = self._new_campus()
        held = [self._page_about(t) for _ in range(LATE)]
        self._list(t, held)
        self._freeze(t, False)
        new = self._page_about(t, overdue=False)
        wire = Wire(takes=19.0)
        self.assertEqual([len(self._pass(t, wire)) for _ in range(4)], [1 + 2, 2, 1, 0])
        self.assertEqual((wire.pages()[0], sorted(wire.pages())), (new, sorted(held + [new])))


if __name__ == "__main__":
    unittest.main()
