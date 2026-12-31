"""THE LATE ROUND OF PAGE DELIVERY: one place, one clock and one limit for the texts that must hold nobody back.

Three kinds of page wait for it: a page that could not be sent in its answering time and has no backup
(`test_held_page_still_rings_pg`), a page of the alarm for what waits too long (`test_waiting_alarm_pg`), and an
emergency's page that nobody answered, for the backup it is bound to (`LateRoundTest` in
`test_post3358_escalation_paging_55j_53q`). Each has its own tests; these are about more than one at once. Live
PostgreSQL 18 under `spine_app`; the emergencies wait out one real minute. Fictional data only.
"""
from __future__ import annotations

import contextlib
import functools
import itertools
import os
import pathlib
import sys
import threading
import time
import types
import unittest
import uuid
from datetime import timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import page_delivery, paging, worker  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_held_page_still_rings_pg as held  # noqa: E402
from packages.spine.tests import test_wave_c4e_paging_w6_3_pg as c4e  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402
from packages.spine.triage import handoff  # noqa: E402

PRIMARY, BACKUP, EP_PRIMARY, EP_BACKUP = held.PRIMARY, held.BACKUP, held.EP_PRIMARY, held.EP_BACKUP
DESK = held.DESK
LATE, Wire = held.LATE, held.Wire


class _Round(held._Held):
    _O = held.OtherPagesThatCouldNotLeave       # its helpers, not its tests
    _page_about, _list = _O._page_about, _O._list

    def _alarm(self, t, n=1, *, overdue=False):
        """So many pages of the alarm for what waits too long; what they are about is over by now."""
        pages = []
        for _ in range(n):
            episode = self.owner.execute(
                "INSERT INTO spine.harm_risk_episodes (tenant_id, signal_class, signal_kind, dedup_key, opened_at, "
                "last_observed_at, resolved_at) VALUES (%s, 'notify', 'notify_dead_letter_surge', %s, now(), now(), "
                "now()) RETURNING episode_id::text", (t, f"waiting:notice:{uuid.uuid4()}:{uuid.uuid4()}")).fetchone()[0]
            pages.append(self._seed_page_row(t, card_id=None, contact_ref=PRIMARY, subject_kind="harm_risk_notify",
                                             subject_id=episode, overdue=overdue))
        return pages

    def _owed(self, n, alarm, backup=None):
        """A campus whose freeze is lifted over `n` held pages, with `alarm` pages of the alarm: (campus, both)."""
        t = self._new_campus(backup)
        pages = [self._page_about(t) for _ in range(n)]
        self._list(t, pages)
        self._freeze(t, False)
        return t, pages, self._alarm(t, alarm)

    def _new(self, t, n=1):
        return [self._page_about(t, "stopped_beat", overdue=False) for _ in range(n)]

    def _beat(self, t, wire):
        """One beat of the real worker: what page delivery reports."""
        out = worker.beat(self._app_conn(t), tenant_id=t, adapter=wire, window_at=c4e.BUSINESS_HOURS,
                          claimant="fictional-late",
                          send_budget=SendBudget(SEND_BUDGET_SECONDS, clock=lambda: wire.clock))
        self.assertNotIn("page_delivery", out["errors"], out)
        return out["page_delivery"]


class TheOrder(_Round):
    def _emergency(self, t):
        """An emergency's page with one minute to answer; 0127 lets nobody move its deadline."""
        policy = self.owner.execute("SELECT value::text FROM spine.send_policy "
                                    "WHERE policy_key = 'oncall_page_ack'").fetchone()[0]
        put = "UPDATE spine.send_policy SET value = %s::jsonb WHERE policy_key = 'oncall_page_ack'"
        self.owner.execute(put, ('{"minutes": 1}',))
        try:
            card, machine = self._seed_card(t, shield_level="default"), self._app_conn(t)
            episode = machine.execute("INSERT INTO spine.emergency_handoffs (tenant_id, card_id) VALUES (%s, %s) "
                                      "RETURNING episode_id::text", (t, card)).fetchone()[0]
            self.assertEqual(paging._page(
                machine, tenant_id=t, subject_kind="emergency_handoff", subject_id=episode, card_id=card,
                contact_ref=PRIMARY, channel="seam", ack_minutes=1, extra={}), 1)
        finally:
            self.owner.execute(put, (policy,))
        return self.owner.execute("SELECT page_id::text FROM spine.pages WHERE tenant_id = %s AND subject_id = %s",
                                  (t, episode)).fetchone()[0]

    def _wait_out(self, pages):
        bound = time.monotonic() + 120
        while not self.owner.execute("SELECT bool_and(ack_deadline < clock_timestamp()) FROM spine.pages "
                                     "WHERE page_id = ANY(%s::uuid[])", (pages,)).fetchone()[0]:
            self.assertLess(time.monotonic(), bound, "a deadline never passed")
            time.sleep(0.5)

    def test_the_new_page_then_the_oldest_emergency_then_the_rest(self):
        """Two emergencies nobody was told of. The older one's text could not be opened; the younger one's left and
        got no answer, so it stands on another list, for its second try. RED if the lists follow each other: the older
        emergency would wait behind the younger one's second text."""
        t = self._new_campus()
        older, younger = emergencies = [self._emergency(t) for _ in range(2)]
        self._wait_out(emergencies)
        other = self._page_about(t)
        self._list(t, emergencies + [other])
        self._freeze(t, False)
        wire = Wire(fault=[older, other], lost=True)
        with self.assertRaises(RuntimeError):
            self._pass(t, wire)
        self.assertEqual(wire.pages(), [younger])
        [alarm], [new] = self._alarm(t), self._new(t)
        self.assertEqual(self._pass(t, Wire()), [new, older, younger, other, alarm])
        self.assertEqual(self._pass(t, Wire()), [])

    def test_an_emergency_bound_to_the_backup_and_a_held_one_go_by_age(self):
        """The older one went unanswered under a freeze while the roster named no backup, the younger one after it did.
        They stand on two lists. RED if the backups' list goes first, or if the bound one leaves in the first pass. Of
        the younger one the person on call, who was never tried, is texted too (#502), and first. A page of another kind
        waits for all of them, and the alarm's for every other."""
        t = self._new_campus()
        older, other = self._emergency(t), self._page_about(t)
        self._wait_out([older])
        self._list(t, [older, other])
        self._set_roster(t, DESK, PRIMARY, BACKUP)
        younger = self._emergency(t)
        self._wait_out([younger])
        self.assertEqual(self._worker_beat(t, Wire()), [])
        self.assertEqual([len(self._owed_to(page)) for page in (older, younger)], [1, 2])
        [alarm] = self._alarm(t)
        self._freeze(t, False)
        wire = Wire()
        self.assertEqual(self._halves(t, wire), ([], [older, younger, younger, other, alarm]))
        self.assertEqual(wire.numbers(), [EP_PRIMARY, EP_PRIMARY, EP_BACKUP, EP_PRIMARY, EP_PRIMARY])

    def test_the_first_text_about_a_new_emergency_never_waits_whoever_it_goes_to(self):
        """The report names the person on call, so the backup is the first to hear. RED if that text waits for the late
        round, as one to a backup bound after a silence does: behind every other text of the beat."""
        t = self._new_campus()
        other = self._page_about(t)
        self._list(t, [other])
        self._set_roster(t, DESK, PRIMARY, BACKUP)
        self._freeze(t, False)
        new = self._emergency(t)
        self.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
        self.owner.execute("UPDATE spine.reports r SET shield_level = 'elevated' FROM spine.pages p "
                           "WHERE p.page_id = %s AND r.tenant_id = p.tenant_id AND r.card_id = p.card_id", (new,))
        self.owner.execute("UPDATE spine.cards c SET implicated_refs = %s FROM spine.pages p WHERE p.page_id = %s "
                           "AND c.tenant_id = p.tenant_id AND c.card_id = p.card_id", ([PRIMARY], new))
        [last] = self._new(t)
        wire = Wire()
        self.assertEqual(self._halves(t, wire), ([new, last], [other]))
        self.assertEqual(wire.numbers(), [EP_BACKUP, EP_PRIMARY, EP_PRIMARY])

    def test_a_second_try_about_an_emergency_goes_where_the_first_one_went(self):
        """A text gets no answer, then the roster gives that person another number, and every telephone answers again.
        RED if the second try is dropped for that: no telephone ever rings about this emergency again."""
        def corrected(t):
            r = self._as(t, DESK, "PUT", "/api/console/oncall/roster",
                         {"primary_ref": PRIMARY, "primary_endpoint": held.EP_NOW})
            self.assertEqual(r.status_code, 200, r.text)

        def exchanged(t):               # the two change places, and the telephones stay with the posts
            self._set_roster(t, DESK, BACKUP, PRIMARY)
        late = self._new_campus(BACKUP)
        page_of_late = self._emergency(late)
        for change, backup in ((corrected, None), (exchanged, BACKUP)):
            with self.subTest("in time", change=change.__name__):
                t = self._new_campus(backup)
                page = self._emergency(t)
                self.assertEqual(self._pass(t, Wire(lost=True)), [page])
                change(t)
                wire = Wire()
                self.assertEqual([self._pass(t, wire) for _ in range(2)], [[page], []])
                self.assertEqual(wire.numbers(), [EP_PRIMARY])
        with self.subTest("after its time, to each of the two"):
            self._wait_out([page_of_late])
            self._list(late, [page_of_late])
            self._freeze(late, False)
            for wire in (Wire(lost=True), Wire()):
                self.assertEqual(self._pass(late, wire), [page_of_late] * 2)
                self.assertEqual(wire.numbers(), [EP_PRIMARY, EP_BACKUP])
                exchanged(late)
            self.assertEqual(self._pass(late, Wire()), [])

    def test_a_second_try_never_rings_with_somebody_the_report_names(self):
        """The first text got no answer. Then the two change places, the telephones stay with the posts, and the report
        names the one who has that telephone by now. RED if it rings, or if the text service is called for it in vain,
        pass after pass; or, when they are named while it is being opened, if only the choice of pages asks."""
        for opened in ([], [EP_PRIMARY]):
            with self.subTest(opened=opened):
                t = self._new_campus(BACKUP)
                page = self._emergency(t)
                self.assertEqual(self._pass(t, Wire(lost=True)), [page])
                self._set_roster(t, DESK, BACKUP, PRIMARY)
                named = functools.partial(held.EmergencyPagesThatCouldNotLeave._named, self, t, BACKUP)
                if not opened:
                    named()
                wire = Wire(during=named)
                self.assertEqual([self._pass(t, wire) for _ in range(2)], [[], []])
                self.assertEqual(wire.opened, opened)

    def test_a_second_try_about_a_confirmed_emergency_rings_with_nobody_new(self):
        """The first text got no answer, and a human confirmed the emergency in the answering time. RED if whoever has
        that telephone by now is told of it, or if the second try is lost to the person whose telephone it still is."""
        for now, texted in ((BACKUP, []), (PRIMARY, [EP_PRIMARY])):
            with self.subTest(now=now):
                t = self._new_campus(BACKUP)
                page, wire = self._emergency(t), Wire()
                self.assertEqual(self._pass(t, Wire(lost=True)), [page])
                held.EmergencyPagesThatCouldNotLeave._confirm(self, t, page)
                self._set_roster(t, DESK, now)
                for _ in range(2):
                    self._pass(t, wire)
                self.assertEqual((wire.opened, wire.numbers()), (texted, texted))


class TheRound(_Round):
    def test_five_held_pages_are_the_limit_of_the_held_pages_alone(self):
        """RED if the limit of five ends the round: the alarm's pages would wait until the last held one has left."""
        t, pages, alarm = self._owed(LATE + 2, 2)
        first = self._pass(t, Wire())
        self.assertEqual((len(set(first[:LATE]) & set(pages)), first[LATE:]), (LATE, alarm))
        self.assertCountEqual(first[:LATE] + self._pass(t, Wire()), pages)

    def test_all_of_them_share_twenty_seconds(self):
        """A service that answers after 5 s. RED if each kind has a limit of its own: the next beat's first text would
        wait for both. What the round does not reach is counted, and leaves in the next beat."""
        t, pages, alarm = self._owed(2, 4)
        wire = Wire(takes=5.0)
        out = self._beat(t, wire)
        self.assertEqual((set(wire.pages()[:2]), wire.pages()[2:]), (set(pages), alarm[:2]))
        self.assertEqual((out["accepted"], out["not_attempted"], out["late_seconds"]), (4, 2, 20.0))
        out = self._beat(t, wire)
        self.assertEqual((wire.pages()[4:], out["accepted"], out.get("not_attempted", 0), out["late_seconds"]),
                         (alarm[2:], 2, 0, 10.0))

    def test_what_other_pages_take_is_not_the_rounds(self):
        t = self._new_campus()
        self._new(t, 5)
        out = self._beat(t, Wire(takes=5.0))
        self.assertEqual((out["accepted"], "late_seconds" in out), (5, False))
        self._new(t, 5)
        [alarm] = self._alarm(t)
        wire = Wire(takes=5.0)
        out = self._beat(t, wire)
        self.assertEqual((wire.pages()[5:], out["late_seconds"]), ([alarm], 5.0))

    def test_a_text_that_hangs_ends_it_for_all_of_them(self):
        """One finding for the whole beat (#946): RED if the alarm's pages try the service again after a held page's
        text got no answer. The next beat starts with the new page."""
        t, pages, alarm = self._owed(2, 3)
        wire = Wire(lost=True, takes=10.0)
        out = self._beat(t, wire)
        self.assertEqual((len(wire.opened), out["unknown"], out["not_attempted"]), (1, 1, 1 + 3))
        self.assertIn(wire.pages()[0], pages)
        [new] = self._new(t)
        self._beat(t, wire)
        self.assertEqual(wire.pages()[1:], [new])
        out = self._beat(t, Wire(lost=True, takes=10.0))
        self.assertEqual(out["unknown"], 1, "the new page's second try, and nothing after it")

    def test_a_wall_is_met_once_for_all_of_them(self):
        """The service cannot be reached: one call for the whole round, however many wait. RED if every page of the
        alarm calls again. The new page has its call in both passes, as before."""
        for wall in ("service down", "freeze"):
            with self.subTest(wall):
                t, pages, alarm = self._owed(3, 3)
                wire = Wire(down=True) if wall == "service down" else Wire(during=lambda: self._freeze(t, True))
                new = self._new(t) if wall == "service down" else []
                out = self._beat(t, wire)
                self.assertEqual((wire.pages(), len(wire.opened)), ([], 2 * len(new) + 1))
                self.assertEqual(out["not_attempted" if new else "held"], 2 * len(new) + 6)
                if wall == "freeze":
                    self._freeze(t, False)
                self.assertCountEqual(self._pass(t, Wire()), new + pages + alarm)

    def test_a_page_of_the_alarm_that_was_held_past_its_time(self):
        """Both rules know it. With a backup it is the alarm's: one text to the person on call, who was never tried
        (#502), and one to the backup, in the round and not before. Without one nobody can see that it still stands, so
        nobody is texted, as for every page of its kind."""
        for backup in (BACKUP, None):
            with self.subTest(backup=backup):
                t = self._new_campus(backup)
                pages = self._alarm(t, 1, overdue=True)
                self._list(t, pages)
                self._freeze(t, False)
                wire = Wire()
                self.assertEqual(self._halves(t, wire), ([], pages * 2 if backup else []))
                self.assertEqual(self._halves(t, wire), ([], []))
                self.assertEqual(wire.numbers(), [EP_PRIMARY, EP_BACKUP] if backup else [])
                self.assertEqual(self._asked_for_by_hand(t), [] if backup else pages)

    def test_a_page_that_cannot_be_texted_stops_no_other(self):
        """RED if a fault of one of the alarm's pages is raised at once: those behind it would never leave."""
        t, pages, alarm = self._owed(2, 3)
        wire = Wire(fault=[pages[0], alarm[0]])
        with self.assertRaises(RuntimeError):
            self._pass(t, wire)
        self.assertEqual(wire.pages(), [pages[1], *alarm[1:]])

    def test_a_call_outside_a_beat_has_the_round(self):
        """The watch that looks after a worker which has stopped calls page delivery itself."""
        for call in (page_delivery.beat, page_delivery.deliver_due):
            with self.subTest(call.__name__):
                t, pages, alarm = self._owed(1, 2)
                [new], wire = self._new(t), Wire()
                out = call(self._app_conn(t), tenant_id=t, wire=wire)
                self.assertEqual(wire.pages(), [new, *pages, *alarm])
                self.assertGreaterEqual(out["late_seconds"], 0)

    def test_after_a_beat_that_did_not_end(self):
        """The alarm's pages leave at the end of the first pass, the held one waits for the last. It is one round: RED
        if each pass has twenty seconds of its own, for a new page could then wait a minute and more."""
        t, pages, alarm = self._owed(1, 3)
        [new] = self._new(t)
        worker._ENDED.discard(t)
        self.assertEqual(self._halves(t, Wire(takes=1.0)), ([new, *alarm], pages))

        t, pages, alarm = self._owed(1, 3)
        worker._ENDED.discard(t)
        wire = Wire(takes=19.0)
        out = self._beat(t, wire)
        self.assertEqual((wire.pages(), out["late_seconds"], out["not_attempted"]), (alarm[:2], 38.0, 1 + 2))
        self.assertEqual(out["late_first_pass"], 38.0)
        self._beat(t, wire)
        self.assertEqual(wire.pages()[2:], [*pages, alarm[2]])


class ThePlaces(_Round):
    """The five places of the held pages are for texts, not for tries that came to nothing."""
    _emergency, _wait_out = TheOrder._emergency, TheOrder._wait_out
    _lease_over = held.OtherPagesThatCouldNotLeave._lease_over

    @contextlib.contextmanager
    def _no_second_try(self, pages):
        """The database refuses the row of a second try about one of these."""
        name = "late_" + uuid.uuid4().hex[:8]
        listed = ",".join(f"'{uuid.UUID(page)}'" for page in pages)
        self.owner.execute(
            f"CREATE FUNCTION spine.{name}() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN "
            f"IF NEW.try_no = 2 AND NEW.page_id IN ({listed}) THEN RAISE EXCEPTION 'refused by the test'; END IF; "
            "RETURN NEW; END $$")
        self.owner.execute(f"CREATE TRIGGER {name} BEFORE INSERT ON spine.page_delivery_attempts "
                           f"FOR EACH ROW EXECUTE FUNCTION spine.{name}()")
        try:
            yield
        finally:
            self.owner.execute(f"DROP FUNCTION spine.{name}() CASCADE")

    def test_second_tries_that_fail_take_no_place(self):
        """Six emergencies whose second text fails in every pass, by the wire or by the database, with one emergency
        before them, one behind them and another page after all. RED if a page's first try passes for its second: the
        failing ones take all five places, pass after pass, and nobody hears of those behind them."""
        campuses = {}
        for way in ("the wire", "the database"):
            t = self._new_campus()
            campuses[way] = t, [self._emergency(t) for _ in range(LATE + 3)]
        self._wait_out([page for _t, pages in campuses.values() for page in pages])
        for way, (t, emergencies) in campuses.items():
            with self.subTest(way):
                front, *failing, behind = emergencies
                other = self._page_about(t)
                self._list(t, [*emergencies, other])
                self._freeze(t, False)
                with mock.patch.object(page_delivery, "LATE_TEXTS", 99), self.assertRaises(RuntimeError):
                    self._pass(t, Wire(fault=[front, behind, other], lost=True))
                self.assertEqual({len(self._tries(t, page)) for page in failing}, {1})
                by_wire = way == "the wire"
                wire = Wire(fault=failing if by_wire else ())
                with contextlib.nullcontext() if by_wire else self._no_second_try(failing):
                    for _ in range(3):
                        with self.assertRaises(RuntimeError if by_wire else psycopg.errors.RaiseException):
                            self._pass(t, wire)
                        self.assertEqual(wire.pages(), [front, behind, other])
                # The fault is gone. A second text that leaves does take a place.
                self.assertEqual([self._pass(t, Wire()) for _ in range(3)], [failing[:LATE], failing[LATE:], []])

    def test_a_text_that_is_not_written_takes_no_place(self):
        """Two of seven held pages are answered while their text is being opened: no row is written and nothing leaves.
        RED if a try that was never recorded takes one of the five places: two pages wait for the next beat."""
        t, pages, _alarm = self._owed(LATE + 2, 0)
        wire, answered = Wire(), []
        open_send = wire.open_send

        def answered_meanwhile(**call):
            opened = open_send(**call)
            if len(answered) < 2:
                answered.append(held._page_of(call["body"]))
                self._acknowledge(t, answered[-1], PRIMARY)
            return opened
        wire.open_send = answered_meanwhile
        texted = self._pass(t, wire)
        self.assertEqual((len(texted), sorted(texted + answered)), (LATE, sorted(pages)))

    def test_a_text_whose_end_another_worker_writes_has_its_place(self):
        """The answer takes so long that the try's time runs out, and another worker writes its end. RED if only an
        end this worker wrote is counted: more than five texts leave in one pass."""
        t, pages, _alarm = self._owed(LATE + 2, 0)

        def the_other_worker():
            self._lease_over(t)
            page_delivery.deliver_due(self._app_conn(t), tenant_id=t, wire=Wire(down=True))
        wire = Wire()
        open_send = wire.open_send

        def slow(**call):
            opened = open_send(**call)
            send = opened.send

            def and_then():
                answer = send()
                the_other_worker()
                return answer
            opened.send = and_then
            return opened
        wire.open_send = slow
        texted = self._pass(t, wire)
        self.assertEqual({state for page in texted for _s, _n, state, _w in self._tries(t, page)}, {"unknown"})
        self.assertEqual(len(texted), LATE)


class TheClock(_Round):
    """Whether a page was texted before its time ran out is told by two stamps of two transactions."""
    _emergency, _wait_out = TheOrder._emergency, TheOrder._wait_out

    def _overtaken(self, first, second):
        """`first` runs on its own thread and connection, and stops when its transaction has begun and it is about to
        take the page's lock; `second` runs to its end; then `first` goes on."""
        real, began, go_on, mine, errors = page_delivery._lock_page, threading.Event(), threading.Event(), [], []

        def lock_page(*args):
            if threading.get_ident() in mine and not began.is_set():
                began.set()
                go_on.wait(60)
            return real(*args)

        def run():
            mine.append(threading.get_ident())
            try:
                first()
            except BaseException as exc:  # noqa: BLE001 - told below
                errors.append(exc)
        thread = threading.Thread(target=run)
        with mock.patch.object(page_delivery, "_lock_page", lock_page):
            thread.start()
            try:
                self.assertTrue(began.wait(60), errors)
                second()
            finally:
                go_on.set()
                thread.join(60)
        self.assertEqual((errors, thread.is_alive()), ([], False))

    def _stale(self):
        t = self._new_campus()
        page = self._page_about(t)
        self.assertEqual(paging.sweep_stale_pages(self._app_conn(t), tenant_id=t), 1)
        return t, page, self._app_conn(t), self._app_conn(t)

    def _texted_in_time(self, page):
        return self.owner.execute("SELECT a.created_at < d.escalated_at FROM spine.page_delivery_attempts a "
                                  "JOIN spine.page_deliveries d ON d.page_id = a.page_id WHERE a.page_id = %s",
                                  (page,)).fetchone()[0]

    def test_a_text_before_the_escalation_is_not_late(self):
        """The escalation's transaction began first and wrote last. RED if its stamp is its beginning: the page that
        was texted in time counts as one nobody was told of, and is texted again after its time."""
        t, page, one, two = self._stale()
        wire = Wire(lost=True)
        self._overtaken(lambda: page_delivery.escalate_due(one, tenant_id=t),
                        lambda: page_delivery.deliver_due(two, tenant_id=t, wire=wire))
        self.assertEqual((wire.pages(), self._asked_for_by_hand(t)), ([page], [page]))
        self.assertTrue(self._texted_in_time(page))
        self.assertEqual([self._pass(t, Wire()) for _ in range(2)], [[], []])

    def test_an_emergency_texted_before_it_was_bound_to_the_backup_is_not_late(self):
        """The same for the row that binds an emergency to the backup and asks for the manual path in one. RED if its
        stamp is its beginning: the person on call, who was texted in time, is texted again beside the backup."""
        t = self._new_campus(BACKUP)
        page = self._emergency(t)
        self._wait_out([page])
        one, two = self._app_conn(t), self._app_conn(t)
        handoff.sweep(one, tenant_id=t, fake=None, claimant="fictional-late")
        wire = Wire()
        self._overtaken(lambda: page_delivery.escalate_due(one, tenant_id=t),
                        lambda: page_delivery.deliver_due(two, tenant_id=t, wire=wire))
        self.assertEqual((wire.pages(), self._asked_for_by_hand(t)), ([page], [page]))
        self.assertTrue(self._texted_in_time(page))
        self.assertEqual([self._pass(t, wire) for _ in range(2)], [[page], []])
        self.assertEqual(wire.numbers(), [held.EP_PRIMARY, held.EP_BACKUP])

    def test_a_text_after_the_escalation_is_late(self):
        """The text's transaction began first and wrote last. RED if its stamp is its beginning: the late page's text
        that got no answer counts as one sent in time, and its second never leaves."""
        t, page, one, two = self._stale()
        wire = Wire(lost=True)
        self._overtaken(lambda: page_delivery.deliver_due(one, tenant_id=t, wire=wire),
                        lambda: page_delivery.escalate_due(two, tenant_id=t))
        self.assertEqual((wire.pages(), self._asked_for_by_hand(t)), ([page], [page]))
        self.assertFalse(self._texted_in_time(page))
        self.assertEqual([self._pass(t, Wire()) for _ in range(2)], [[page], []])


class ThePause(_Round):
    def _pauses(self, t, wire, beats, *, moves=False):
        """The seconds the worker's own loop waits after each of its first beats. `moves`: on the wire's clock."""
        pauses = []

        def pause(seconds):
            pauses.append(seconds)
            wire.clock += seconds if moves else 0
            return len(pauses) == beats
        with mock.patch.object(worker, "_sleep_unless_stopped", pause), \
                mock.patch.object(worker, "_connect", lambda *_a: self._app_conn(t)):
            worker.run_forever("postgresql://fictional.example.edu/db", tenant_id=t, adapter=wire,
                               window_at=c4e.BUSINESS_HOURS, claimant="fictional-late",
                               send_budget=SendBudget(SEND_BUDGET_SECONDS, clock=lambda: wire.clock))
        return pauses

    def test_the_round_comes_out_of_the_pause(self):
        """RED if the worker waits its whole interval after a late round: an emergency that arises in the round would
        wait that much longer for its first text than with no late page."""
        t, _pages, _alarm = self._owed(3, 3)
        self.assertEqual(self._pauses(t, Wire(takes=5.0), 3), [10.0, 20.0, 30])

    def test_an_error_in_the_same_pass_leaves_it_out_too(self):
        """RED if the error is all that is left of the pass: the seconds of its round stay in the pause, and an
        emergency that arises in the round waits for both."""
        t, _pages, _alarm = self._owed(3, 0)
        self.assertEqual(self._pauses(t, Wire(takes=5.0, fault=self._new(t)), 1), [15.0])
        t, pages, _alarm = self._owed(3, 0)
        self.assertEqual(self._pauses(t, Wire(takes=5.0, fault=pages[:1]), 1), [20.0], "a late page's own error")

    def test_an_error_about_the_world_leaves_the_beat(self):
        """The worker then takes a new connection (#3475). RED if a late page's error only stands in the beat's report,
        with the seconds of its round: every later beat would go on with the connection that is sick."""
        t, _pages, _alarm = self._owed(1, 0)
        for error in (psycopg.errors.InternalError_, psycopg.errors.ReadOnlySqlTransaction, OSError):
            with self.subTest(error.__name__), self.assertRaises(error), \
                    mock.patch.object(page_delivery, "_page_body", side_effect=error("fictional")):
                self._beat(t, Wire())

    def test_the_pause_is_never_below_zero(self):
        t, _pages, _alarm = self._owed(1, 1)
        self.assertEqual(self._pauses(t, Wire(takes=19.0), 2), [0, 30])

    def test_other_texts_leave_the_pause_as_it_is(self):
        t = self._new_campus()
        self._new(t, 2)
        self.assertEqual(self._pauses(t, Wire(takes=5.0), 1), [30])

    def _emergency_reported(self, t):
        """A report that the first gate took for an emergency. The worker finds it at the start of its next beat."""
        self.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
        card = self.owner.execute("INSERT INTO spine.cards (tenant_id, base, overlay) VALUES (%s, 'received', "
                                  "'contact_attempted') RETURNING card_id", (t,)).fetchone()[0]
        self.owner.execute(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, verification_tier, content_text, "
            "provenance, intake_priority) VALUES (%s, %s, 'member_web', 'unverified', 'Fictional: smoke in the hall', '{}', "
            "'tripwire_lexicon')", (t, card))
        return card

    def test_a_new_emergency_does_not_wait_longer_for_the_first_pass(self):
        """The beat after one that did not end, five pages of the alarm. The emergency arises as the first of them is
        texted, and its page is written at the start of the NEXT beat. RED if the first pass's seconds stay in the pause
        although no notice is cut: 50 s and 68 s."""
        for takes, waits in ((5.0, 30.0), (19.0, 38.0)):
            with self.subTest(takes=takes):
                t, card, texted = self._new_campus(), [], {}
                self._alarm(t, 5)
                worker._ENDED.discard(t)
                wire = Wire(takes=takes, during=lambda t=t, card=card: card.append(self._emergency_reported(t)))
                open_send = wire.open_send

                def noted(*, endpoint, body, client_ref, wire=wire, open_send=open_send, texted=texted):
                    texted.setdefault(held._page_of(body), wire.clock)
                    return open_send(endpoint=endpoint, body=body, client_ref=client_ref)
                wire.open_send = noted
                self._pauses(t, wire, 2, moves=True)
                page = self.owner.execute("SELECT page_id::text FROM spine.pages WHERE tenant_id = %s AND card_id = %s",
                                          (t, card[0])).fetchone()[0]
                self.assertEqual(texted[page], waits)

    def test_the_question_about_a_cut_notice(self):
        """It is asked only when the round began in the first pass. RED if every beat asks, or if a question that fails
        shortens the pause: nobody knows then whether a notice stands cut."""
        t, _pages, _alarm = self._owed(1, 1)
        with mock.patch.object(worker, "_a_notice_stands_cut", side_effect=RuntimeError("fictional")) as asked:
            self.assertEqual((self._pauses(t, Wire(takes=5.0), 1), asked.call_count), ([20.0], 0))
            self._alarm(t)
            worker._ENDED.discard(t)
            with self.assertLogs("packages.spine.worker", "WARNING"):
                self.assertEqual((self._pauses(t, Wire(takes=5.0), 1), asked.call_count), ([30], 1))


class ANoticeCutInTheMiddle(unittest.TestCase):
    """The real loop on a virtual clock: a text and a pause move it, and nothing else does."""

    def setUp(self):
        self.addCleanup(db_util.stop_db)
        db_util.start_db()
        self.enterContext(mock.patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN, SPINE_TENANT_ID=wc.T1,
                                          SPINE_SESSION_SECRET="test-session-secret"))
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        self.client = TestClient(app)
        self.owner = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.owner.close)
        # A database of its own, so the campus's 99 numbers begin again: one process of the suite shares them out.
        self.enterContext(mock.patch.object(wc, "_numbers", itertools.count(101)))

    def _the_alarm_rings(self):
        episode = self.owner.execute(
            "INSERT INTO spine.harm_risk_episodes (tenant_id, signal_class, signal_kind, dedup_key, opened_at, "
            "last_observed_at, resolved_at) VALUES (%s, 'notify', 'notify_dead_letter_surge', %s, now(), now(), now()) "
            "RETURNING episode_id", (wc.T1, f"waiting:notice:{uuid.uuid4()}:{uuid.uuid4()}")).fetchone()[0]
        self.owner.execute(
            "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, contact_ref, channel, ack_deadline) "
            "VALUES (%s, 'harm_risk_notify', %s, %s, 'seam', now() + interval '9 hours')", (wc.T1, episode, wc.ONCALL))

    def test_a_human_can_end_it_although_the_alarm_was_texted_first(self):
        """The connection is lost after the first of ten texts. The next beat texts the alarm's page in its first pass,
        and only then the notice's people. RED if the pause is shorter by that text while the notice stands cut: its
        rows have not stood still for a whole minute when the beat after that begins, so it stays cut and nobody can say
        "it is over"."""
        ontology = wc.open_release(self.owner)
        wc.set_roster(self.client)
        notice, _ = wc.drafted(self.owner, ontology, {f"{wc.letters()}{c}": {} for c in "abcdefghij"})
        wc.approve(self.client, notice)
        start, case = wc.db_now(self.owner), self
        self.now, texts, pauses = 0.0, [], []

        class Service:
            wire = "fake"

            def send(self, *, endpoint, body, client_ref):
                case.now += 10.5
                texts.append(endpoint)
                return f"SM{len(texts):032x}"

        def clock():                                    # the send budget asks it before each person
            if len(texts) == 1 and not lost:
                lost.append(True)
                self._the_alarm_rings()
                self.owner.execute(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE pid <> pg_backend_pid() "
                    "AND datname = current_database() AND backend_type = 'client backend'")
            return self.now

        def pause(seconds):
            pauses.append(seconds)
            self.now += seconds
            return len(pauses) == 3
        lost, virtual = [], types.SimpleNamespace(**{**vars(time), "monotonic": lambda: self.now})
        with mock.patch.object(worker, "wall_clock", lambda: start + timedelta(seconds=self.now)), \
                mock.patch.object(worker, "time", virtual), \
                mock.patch.object(worker, "SendBudget", functools.partial(SendBudget, clock=clock)), \
                mock.patch.object(worker, "_sleep_unless_stopped", pause), \
                self.assertLogs("packages.spine.worker", "WARNING"):
            worker.run_forever(db_util.DSN, tenant_id=wc.T1, adapter=Service())
        self.assertEqual([n for n, endpoint in enumerate(texts) if endpoint == wc.EP_ONCALL], [1])
        self.assertIn("queued", {state for state, *_ in wc.rows(self.owner, notice).values()})
        wc.sign_in(self.client)
        answer = self.client.post(f"/api/console/notices/{notice}/resolve", json={"reason": "the outage is over"})
        self.assertEqual(answer.status_code, 200, answer.text[:200])
        self.assertEqual(pauses, [worker.BACKOFF_SECONDS, worker.BEAT_SECONDS, worker.BEAT_SECONDS])


if __name__ == "__main__":
    unittest.main()
