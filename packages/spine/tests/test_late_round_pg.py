"""THE LATE ROUND OF PAGE DELIVERY: one place, one clock and one limit for the texts that must hold nobody back.

Two kinds of page wait for it: a page that could not be sent in its answering time and has no backup
(`test_held_page_still_rings_pg`), and a page of the alarm for what waits too long (`test_waiting_alarm_pg`). Each has
its own tests; these are about both at once. Live PostgreSQL 18 under `spine_app`; the emergencies wait out one real
minute. Fictional data only.
"""
from __future__ import annotations

import pathlib
import sys
import time
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import page_delivery, paging, worker  # noqa: E402
from packages.spine.notify.budget import SEND_BUDGET_SECONDS, SendBudget  # noqa: E402
from packages.spine.tests import test_held_page_still_rings_pg as held  # noqa: E402
from packages.spine.tests import test_wave_c4e_paging_w6_3_pg as c4e  # noqa: E402

PRIMARY, BACKUP, EP_PRIMARY, EP_BACKUP = held.PRIMARY, held.BACKUP, held.EP_PRIMARY, held.EP_BACKUP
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
        """Both rules know it. With a backup it is the alarm's: one text to the backup, in the round and not before.
        Without one nobody can see that it still stands, so nobody is texted, as for every page of its kind."""
        for backup in (BACKUP, None):
            with self.subTest(backup=backup):
                t = self._new_campus(backup)
                pages = self._alarm(t, 1, overdue=True)
                self._list(t, pages)
                self._freeze(t, False)
                wire = Wire()
                self.assertEqual(self._halves(t, wire), ([], pages if backup else []))
                self.assertEqual(self._halves(t, wire), ([], []))
                self.assertEqual(wire.numbers(), [EP_BACKUP] if backup else [])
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
        self._beat(t, wire)
        self.assertEqual(wire.pages()[2:], [*pages, alarm[2]])


class ThePause(_Round):
    def _pauses(self, t, wire, beats):
        """The seconds the worker's own loop waits after each of its first beats."""
        pauses = []

        def pause(seconds):
            pauses.append(seconds)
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

    def test_the_pause_is_never_below_zero(self):
        t, _pages, _alarm = self._owed(1, 1)
        self.assertEqual(self._pauses(t, Wire(takes=19.0), 2), [0, 30])

    def test_other_texts_leave_the_pause_as_it_is(self):
        t = self._new_campus()
        self._new(t, 2)
        self.assertEqual(self._pauses(t, Wire(takes=5.0), 1), [30])


if __name__ == "__main__":
    unittest.main()
