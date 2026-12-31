"""THE PERSON ON CALL WHO WAS NEVER TRIED IS TEXTED BESIDE THE BACKUP (#502, decided on 26 November 2026).

A send freeze, or a text service that cannot be reached, holds a page past its answering time, and the page is bound to
the campus's backup. "A page whose primary on-call was never tried is sent to the primary when the wire returns, beside
whatever the backup already got." With no backup bound, that is `test_held_page_still_rings_pg`; the late round both
people's texts wait for is `test_late_round_pg`. Every text is asked first whether its page may still be tried, and
whether this telephone already had its one (`test_no_fewer_texts_pg`). Live PostgreSQL 18 under `spine_app`;
emergency pages wait out one real minute, since 0127 lets nobody move their deadline.

Fictional data only (`555-01xx`, fictional seat handles).
"""
from __future__ import annotations

import contextlib
import functools
import itertools
import json
import pathlib
import re
import sys
import unittest
import uuid
from unittest import mock

import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import harm_risk_paging, page_delivery, paging, waiting_alarm  # noqa: E402
from packages.spine.escalation import APPEAL_KIND  # noqa: E402
from packages.spine.notify.provider import SendRefused  # noqa: E402
from packages.spine.tests import test_held_page_still_rings_pg as held  # noqa: E402
from packages.spine.tests import test_late_round_pg as rounds  # noqa: E402

PRIMARY, BACKUP, DESK, NEXT = held.PRIMARY, held.BACKUP, held.DESK, held.NEXT
ON_CALL, SECOND = held.EP_PRIMARY, held.EP_BACKUP
LATE, Wire = held.LATE, held.Wire
THIRD = "+12015550183"     # the telephone of the next person on call


class _Refused(held._Open):
    def send(self):
        super().send()
        no = SendRefused("fictional: refused")
        no.for_one_recipient = self.wire.fails == "no good"
        raise no


class _OneNumber(Wire):
    """Every text is answered at once, but one number's `fails`: `lost`, it hangs for 20 s and no answer comes;
    `dies`, the worker dies before the request leaves; `no good`, the service says so of the number; `refused`, it
    says no and not why, as for somebody who has unsubscribed. `during` runs once, while that number's text is open.
    `at`: when each text was opened, on the wire's clock."""

    def __init__(self, number=None, fails=None, *, takes=0.25, during=None):
        super().__init__(takes=takes)
        self.number, self.fails, self.quick, self.meanwhile, self.at = number, fails, takes, during, []

    def open_send(self, *, endpoint, body, client_ref):
        this = endpoint == self.number
        self.lost, self.dies = this and self.fails == "lost", this and self.fails == "dies"
        self.takes = 20.0 if self.lost else self.quick
        if this:
            self.during, self.meanwhile = self.meanwhile, None
        self.at.append((self.clock, held._page_of(body)))
        opened = super().open_send(endpoint=endpoint, body=body, client_ref=client_ref)
        return _Refused(self, endpoint, body, client_ref) if this and self.fails in ("no good", "refused") else opened


def _rows_first(word):
    """PostgreSQL may return the rows of a statement that names no order in any order. With this cursor those of a
    statement about the tries of pages come with the ones that hold `word` first: by force, not by chance."""
    class Rows(psycopg.Cursor):
        free = False

        def execute(self, query, *args, **kwargs):
            outer, inner = str(query), None
            while outer != inner:       # what stands in brackets orders nothing here
                outer, inner = re.sub(r"\([^()]*\)", "", outer), outer
            self.free = "spine.page_delivery_attempts" in str(query) and "ORDER BY" not in outer
            return super().execute(query, *args, **kwargs)

        def fetchall(self):
            rows = super().fetchall()
            return sorted(rows, key=lambda row: word not in map(str, row)) if self.free else rows

    return Rows


class _Beside(rounds._Round):
    _wait_out, _emergency_reported = rounds.TheOrder._wait_out, rounds.ThePause._emergency_reported
    rows = psycopg.Cursor

    def setUp(self):
        super().setUp()
        # A class takes minutes. Its campuses' records wait meanwhile, and its freezes stand: the pages about that are not
        # looked at here.
        self.enterContext(mock.patch.object(waiting_alarm, "RECORD_MINUTES", 1000))
        self.enterContext(mock.patch.object(harm_risk_paging, "evaluate_notify_send_freeze", return_value=[]))

    def _app_conn(self, tenant):
        conn = super()._app_conn(tenant)
        conn.cursor_factory = self.rows
        return conn

    @contextlib.contextmanager
    def _one_minute_to_answer(self):
        """The policy of the pages written here; 0127 lets nobody move an emergency's deadline afterwards."""
        [policy] = self.owner.execute("SELECT value::text FROM spine.send_policy "
                                      "WHERE policy_key = 'oncall_page_ack'").fetchone()
        put = "UPDATE spine.send_policy SET value = %s::jsonb WHERE policy_key = 'oncall_page_ack'"
        self.owner.execute(put, ('{"minutes": 1}',))
        try:
            yield
        finally:
            self.owner.execute(put, (policy,))

    def _pages_of(self, t):
        return [page for page, in self.owner.execute(
            "SELECT page_id::text FROM spine.pages WHERE tenant_id = %s ORDER BY sent_at, page_id", (t,)).fetchall()]


    def _on_call(self, t, primary, number, backup, backups_number):
        """A new roster in which everybody keeps their own telephone."""
        r = self._as(t, DESK, "PUT", "/api/console/oncall/roster", {
            "primary_ref": primary, "primary_endpoint": number, "backup_ref": backup,
            "backup_endpoint": backups_number})
        self.assertEqual(r.status_code, 200, r.text)

    def _tried_minutes_ago(self, t, slot, minutes):
        """When the tries in this place were made, however long this class takes."""
        self.owner.execute("UPDATE spine.page_delivery_attempts SET created_at = now() - %s * interval '1 minute' "
                           "WHERE tenant_id = %s AND slot = %s", (minutes, t, slot))


class AnEmergencyNobodyCouldBeToldOf(_Beside):
    def test_1_the_person_on_call_and_the_backup_are_each_texted_once(self):
        """The whole way, through the real worker: it finds the report, writes the page and cannot send it; the
        answering time passes; texts go out again. RED without the cure: only the backup is ever texted, and the person
        on call, who was never tried, hears nothing."""
        made = {}
        with self._one_minute_to_answer():
            for held_by in ("a freeze", "a text service that is away"):
                t = self._new_campus(BACKUP)
                if held_by == "a freeze":
                    self._freeze(t, True)
                blocked = Wire(down=held_by != "a freeze")
                self._emergency_reported(t)
                self.assertEqual(self._worker_beat(t, blocked), [])
                [page] = self._pages_of(t)
                made[held_by] = (t, page, blocked)
        self._wait_out([page for _t, page, _w in made.values()])
        for held_by, (t, page, blocked) in made.items():
            with self.subTest(held_by):
                self.assertEqual(self._worker_beat(t, blocked), [])
                self.assertEqual(self._asked_for_by_hand(t), [page], "the manual path is asked for, as before")
                if held_by == "a freeze":
                    self._freeze(t, False)
                wire = Wire()
                self.assertEqual([self._worker_beat(t, wire) for _ in range(3)], [[ON_CALL, SECOND], [], []])
                self.assertEqual(self._tries(t, page), [("primary", 1, "accepted", PRIMARY),
                                                        ("backup", 1, "accepted", BACKUP)])
                self.assertEqual(self._asked_for_by_hand(t), [page], "the texts took the manual path away")
                self._acknowledge(t, page, PRIMARY)
                self.assertEqual(self._worker_beat(t, wire), [])


class ManyEmergenciesNobodyCouldBeToldOf(_Beside):
    """More of them than one round texts. The backup is bound to each."""

    _emergency, _confirm = rounds.TheOrder._emergency, held.EmergencyPagesThatCouldNotLeave._confirm
    MANY = LATE + 2
    CAMPUSES = {"quick": MANY, "five seconds a text": MANY, "on call hangs": MANY, "on call hangs, five seconds": MANY,
                "backup hangs": MANY, "on call no good": 4, "all hang": 2, "beyond the five": LATE + 4,
                "tried in time": 1, "killed between the two": 1, "on call refused": MANY, "refused once": MANY,
                "one silent, twelve held": 13, "all silent": LATE + 1, "confirmed": 1,
                "failed long ago": 3, "both failed": 3, "failed, one number left": 3,
                "failed without an answer, one number left": 3, "no answer from either": 2, "number corrected": 2,
                "the alarm behind them": 2, "no backup yet": 1, "replaced before the second try": 1,
                "replaced while it is open": 1, "on call, the same number": 1, "in both places": 1}

    def _held(self, name):
        """(campus, its emergencies, the oldest first), held past their time by a freeze that is lifted now. All are
        built once: they share one real minute."""
        cls = type(self)
        if not hasattr(cls, "_made"):
            cls._made = made = {}
            # One connection for each campus: a test closes its own at its end, and the server has 150.
            self._app_conn = functools.cache(self._app_conn)
            for campus, count in self.CAMPUSES.items():
                t = self._new_campus(None if campus == "no backup yet" else BACKUP)
                if "failed" in campus:
                    old = self._page_about(t)
                    self._list(t, [old])
                    self._freeze(t, False)
                    for number in ((SECOND, ON_CALL) if campus == "both failed" else (ON_CALL,)):
                        self._beats(t, _OneNumber(number, "lost" if "answer" in campus else "refused"), 1)
                    self._acknowledge(t, old, BACKUP)
                made[campus] = (t, [self._emergency(t)])
                if campus == "tried in time":
                    self.assertEqual(self._worker_beat(t, Wire(lost=True)), [ON_CALL] * 2)
                if campus in ("one silent, twelve held", "confirmed"):
                    self.assertEqual(self._worker_beat(t, Wire()), [ON_CALL])
                made[campus][1].extend(self._emergency(t) for _ in range(1, count))
                if campus == "all silent":
                    self.assertEqual(self._worker_beat(t, Wire()), [ON_CALL] * count)
                self._freeze(t, True)
            self._wait_out([page for _t, pages in made.values() for page in pages])
            del self._app_conn
        t, pages = cls._made[name]
        self.assertEqual(self._worker_beat(t, Wire()), [])
        self.assertCountEqual(self._asked_for_by_hand(t), pages)
        self._freeze(t, False)
        return t, pages

    def _beats(self, t, wire, n):
        """[(number, page)] of each of the next beats."""
        beats = []
        for _ in range(n):
            before = len(wire.sent)
            self._worker_beat(t, wire)
            beats.append(list(zip(wire.numbers()[before:], wire.pages()[before:])))
        return beats

    def _a_minute_passes(self, t):
        for table, stamps in (("page_delivery_attempts", ("created_at",)),
                              ("page_deliveries", ("escalated_at", "manual_required_at", "backup_deadline"))):
            self.owner.execute(f"UPDATE spine.{table} SET " + ", ".join(f"{at} = {at} - interval '1 minute'" for at in stamps)
                               + " WHERE tenant_id = %s", (t,))

    def test_2_no_first_text_waits_behind_a_second_persons(self):
        """RED if a page's two texts follow each other, or if the backups go by age: the emergencies at the end would
        wait although nobody was told of them. RED if a refused text counts as told: the backup, now the only one who
        can hear of that emergency, would wait behind the younger ones."""
        t, pages = self._held("quick")
        call, backup = [(ON_CALL, page) for page in pages], [(SECOND, page) for page in pages]
        self.assertEqual(self._beats(t, _OneNumber(), 3), [
            call[:LATE] + backup[LATE:] + backup[:LATE], call[LATE:], []])

        t, pages = self._held("five seconds a text")
        wire = _OneNumber(takes=5.0)
        beats = self._beats(t, wire, 5)
        self.assertEqual([len(beat) for beat in beats], [4, 4, 4, 2, 0], "one limit of 20 s for all of them")
        self.assertCountEqual(sum(beats, []), list(itertools.product((ON_CALL, SECOND), pages)))
        told = set()
        for page in wire.pages():
            self.assertFalse(page in told and set(pages) - told, "a second text left before somebody's first")
            told.add(page)

        t, pages = self._held("on call no good")
        call, backup = [(ON_CALL, page) for page in pages], [(SECOND, page) for page in pages]
        self.assertEqual(self._beats(t, _OneNumber(ON_CALL, "no good", takes=5.0), 3), [
            [call[0], backup[0], call[1], backup[1]], backup[2:] + call[2:], []])

    def test_3_a_number_that_hangs_keeps_the_other_person_waiting_for_one_beat(self):
        """One text that hangs is a whole round. RED if the same number is tried first again in the next beat: with a
        dead telephone on call the backup would hear of each emergency one beat after the other. RED if a text that got
        no answer counts as told: the oldest emergency would wait behind all the others. RED if a backup's text takes
        one of the five places: the seven here leave the person on call theirs."""
        t, pages = self._held("on call hangs")
        backup = [(SECOND, page) for page in pages]
        self.assertEqual(self._beats(t, _OneNumber(ON_CALL, "lost"), 2),
                         [[(ON_CALL, pages[0])], backup + [(ON_CALL, pages[1])]])

        t, pages = self._held("on call hangs, five seconds")
        backup = [(SECOND, page) for page in pages]
        self.assertEqual(self._beats(t, _OneNumber(ON_CALL, "lost", takes=5.0), 3),
                         [[(ON_CALL, pages[0])], backup[:4], backup[4:] + [(ON_CALL, pages[1])]])

        t, pages = self._held("backup hangs")
        first, second = self._beats(t, _OneNumber(SECOND, "lost"), 2)
        self.assertEqual(first, [(ON_CALL, page) for page in pages[:LATE]] + [(SECOND, pages[LATE])])
        self.assertEqual(second, [(ON_CALL, page) for page in pages[LATE:]] + [(SECOND, pages[0])])

    def test_4_a_new_emergency_is_texted_at_the_start_of_the_next_beat(self):
        """The service takes every text and never answers. The emergency arises in the first text of the round. RED if
        the round goes on after a text that hangs, or if its time is not taken out of the pause."""
        t, pages = self._held("all hang")
        new, card = _OneNumber(ON_CALL, "lost"), []
        new.meanwhile = lambda: card.append(self._emergency_reported(t))
        self.assertEqual(rounds.ThePause._pauses(self, t, new, 2, moves=True)[0], 10.0)
        [page] = set(self._pages_of(t)) - set(pages)
        self.assertEqual(new.at[:2], [(0.0, pages[0]), (30.0, page)])

    def test_5_who_was_not_reached_in_the_first_round_still_is(self):
        """The sixth emergency and those after it: the backup got the first text. RED if that text, or a colleague who
        takes the emergency over, costs the person on call theirs; RED if they are texted after somebody answered the
        page or confirmed that the person is in care."""
        t, pages = self._held("beyond the five")
        taken, answered, confirmed, late = pages[LATE:]
        wire = _OneNumber()
        [first] = self._beats(t, wire, 1)
        self.assertEqual({page for number, page in first if number == SECOND}, set(pages))
        episode = self.owner.execute("SELECT subject_id::text FROM spine.pages WHERE page_id = %s",
                                     (taken,)).fetchone()[0]
        r = self._as(t, DESK, "POST", f"/api/console/emergency-handoffs/{episode}/claim",
                     {"request_id": str(uuid.uuid4()), "reason": "Fictional: I am with them now."})
        self.assertEqual(r.status_code, 200, r.text)
        self._acknowledge(t, answered, BACKUP)
        self._confirm(t, confirmed)
        self.assertEqual(self._beats(t, wire, 2), [[(ON_CALL, taken), (ON_CALL, late)], []])
        self._acknowledge(t, late, BACKUP)

    def test_6_a_try_in_time_was_a_try_and_a_dead_worker_costs_nobody_a_text(self):
        """RED if tries that got no answer before the freeze count as none. RED if a worker that dies between the two
        people's texts loses the second one, or sends the first one again."""
        t, [page] = self._held("tried in time")
        wire = Wire()
        self.assertEqual([self._worker_beat(t, wire) for _ in range(2)], [[SECOND], []])
        self.assertEqual(wire.opened, [SECOND], "the text service was called for nothing")
        t, [page] = self._held("killed between the two")
        wire = _OneNumber(SECOND, "dies")
        with self.assertRaises(held.Crash):
            self._worker_beat(t, wire)
        self.assertEqual(wire.numbers(), [ON_CALL])
        held.OtherPagesThatCouldNotLeave._lease_over(self, t)
        self.assertEqual([self._worker_beat(t, Wire()) for _ in range(3)], [[SECOND], [], []])

    def test_15_a_number_that_is_refused_keeps_the_other_person_waiting_for_one_beat(self):
        """A refusal that takes its time and does not say that the number is no good ends the beat's texts, as one that
        hangs does. RED if only a text without an answer sends its number behind the others: the backup would hear of
        one emergency a beat. RED if the number stays behind once it took a text again."""
        t, pages = self._held("on call refused")
        backup = [(SECOND, page) for page in pages]
        self.assertEqual(self._beats(t, _OneNumber(ON_CALL, "refused"), 2),
                         [[(ON_CALL, pages[0])], backup + [(ON_CALL, pages[1])]])

        t, pages = self._held("refused once")
        call, backup = [(ON_CALL, page) for page in pages], [(SECOND, page) for page in pages]
        self.assertEqual(self._beats(t, _OneNumber(ON_CALL, "refused"), 1), [call[:1]])
        new = self._page_about(t, "stopped_beat", overdue=False)
        self.assertEqual(self._beats(t, _OneNumber(), 3), [
            [(ON_CALL, new), backup[0], *call[1:1 + LATE], backup[-1], *backup[1:-1]], call[1 + LATE:], []])

    def test_16_an_emergency_nobody_has_heard_of_goes_before_one_nobody_answered(self):
        """The oldest emergency was texted in time and nobody answered; then a freeze held twelve more. RED if the text
        to its backup goes by its age: at 5 s a text it takes the place of somebody's first."""
        t, pages = self._held("one silent, twelve held")
        texts = [(ON_CALL, page) for page in pages[1:]] + [(SECOND, page) for page in pages]
        self.assertEqual(self._beats(t, _OneNumber(takes=5.0), 7), [texts[n:n + 4] for n in range(0, 28, 4)])

        # The backup's telephone hangs for four beats. RED if its second try about one of them goes before the first
        # about another: both tries about the oldest would be spent before it works again.
        t, pages = self._held("all silent")
        backup = [(SECOND, page) for page in pages]
        self.assertEqual(self._beats(t, _OneNumber(SECOND, "lost"), 4), [[text] for text in backup[:4]])
        self.assertEqual(self._beats(t, _OneNumber(), 2), [backup[4:] + backup[:4], []])

    def test_17_a_number_that_failed_waits_for_some_minutes_and_two_take_turns(self):
        """RED if a refusal of long ago still counts: the person on call, whose telephone works, would wait for the
        backup's, which hangs. RED if of two numbers that failed the one that hangs now is tried first again."""
        t, pages = self._held("failed long ago")
        self._tried_minutes_ago(t, "primary", 6)
        self.assertEqual(self._beats(t, _OneNumber(SECOND, "lost"), 1),
                         [[*((ON_CALL, page) for page in pages), (SECOND, pages[0])]])

        t, pages = self._held("both failed")
        self._tried_minutes_ago(t, "primary", 2)     # so the person on call's telephone failed first
        self._tried_minutes_ago(t, "backup", 1)
        backup = [(SECOND, page) for page in pages]
        self.assertEqual(self._beats(t, _OneNumber(ON_CALL, "lost"), 2),
                         [[(ON_CALL, pages[0])], [*backup, (ON_CALL, pages[1])]])

    def test_26_an_emergency_with_one_number_left_does_not_wait_because_it_was_refused(self):
        """The report of the oldest names its backup, so only the person on call can hear of it, whose number was refused
        a minute ago. RED if it waits behind every text to the backup about the others: with a slow service for beats.
        RED if a number that gave no answer goes in front too: it may hang again, and that is a whole beat."""
        for name, first in (("failed, one number left", 0), ("failed without an answer, one number left", 2)):
            t, pages = self._held(name)
            self._tried_minutes_ago(t, "primary", 1)
            with self.subTest(name):
                self.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
                self.owner.execute("UPDATE spine.reports r SET shield_level = 'elevated' FROM spine.pages p "
                                   "WHERE p.page_id = %s AND r.tenant_id = p.tenant_id AND r.card_id = p.card_id", (pages[0],))
                self.owner.execute("UPDATE spine.cards c SET implicated_refs = %s FROM spine.pages p WHERE p.page_id = %s "
                                   "AND c.tenant_id = p.tenant_id AND c.card_id = p.card_id", ([BACKUP], pages[0]))
                texts = [(SECOND, page) for page in pages[1:]]
                texts.insert(first, (ON_CALL, pages[0]))
                self.assertEqual(self._beats(t, _OneNumber(), 2),
                                 [[*texts, *((ON_CALL, page) for page in pages[1:])], []])

    def test_18_nobody_is_texted_about_an_emergency_a_named_human_confirmed(self):
        """The person on call was texted in time and silent; the backup is bound while texts are held; then somebody
        confirms that the person is in care. RED if that is asked only about a page nobody was texted about."""
        t, [page] = self._held("confirmed")
        self._confirm(t, page)
        wire = Wire()
        self.assertEqual([self._worker_beat(t, wire) for _ in range(2)], [[], []])
        self.assertEqual(wire.opened, [], "the text service was called for nothing")

    def test_20_who_is_texted_never_hangs_on_the_order_of_the_databases_rows(self):
        """Neither telephone answered about the oldest emergency; then the person on call's works again. RED if their
        second try has no turn where the row of the backup's comes first: they would hear a beat later of the oldest
        emergency than of a younger one. RED if of two other pages the younger one's second try goes first where its
        row does."""
        with self.subTest("two people, one page"):
            t, [old, young] = self._held("no answer from either")
            for number in (ON_CALL, SECOND):
                self.assertEqual(self._beats(t, _OneNumber(number, "lost"), 1), [[(number, old)]])
            self.rows = _rows_first("backup")
            self.assertEqual(self._beats(t, _OneNumber(SECOND, "lost"), 1),
                             [[(ON_CALL, old), (ON_CALL, young), (SECOND, young)]])
        with self.subTest("one person, two pages"):
            t = self._new_campus(BACKUP)
            old, young = [self._page_about(t, "stopped_beat", overdue=False) for _ in range(2)]
            self.rows = _rows_first(young)
            self.assertEqual(self._beats(t, Wire(lost=True), 1), [[(ON_CALL, old), (ON_CALL, young)] * 2])

    def test_21_a_backup_whose_number_was_corrected_hears_on_the_right_one(self):
        """The backup is bound while texts are held. Then the roster gets their right number, and they go on call. The
        old number still takes every text, as one that is somebody else's by now would. RED if a text about an emergency
        goes there. (About another kind of page both are texted: `test_7`, "the backup is on call".)"""
        t, pages = self._held("number corrected")
        self._on_call(t, BACKUP, THIRD, PRIMARY, ON_CALL)
        self.assertEqual(self._beats(t, _OneNumber(), 2), [[(THIRD, page) for page in pages], []])

    def test_25_a_replaced_number_has_its_second_try_but_no_first_text(self):
        """The person on call has heard of the emergency. As the backup's first text is being opened, the roster gives them
        another number: RED if only the choice of pages asks, and not the intent. A text to the old number that got no
        answer before that has its one second try there, as about every other kind of page."""
        t, [page] = self._held("replaced while it is open")
        wire = _OneNumber(SECOND, during=lambda: self._on_call(t, PRIMARY, ON_CALL, BACKUP, THIRD))
        self.assertEqual((self._beats(t, wire, 2), wire.opened), ([[(ON_CALL, page)], []], [ON_CALL, SECOND]))
        t, [page] = self._held("replaced before the second try")
        self.assertEqual(self._beats(t, _OneNumber(SECOND, "lost"), 1), [[(ON_CALL, page), (SECOND, page)]])
        self._on_call(t, PRIMARY, ON_CALL, BACKUP, THIRD)
        self.assertEqual(self._beats(t, _OneNumber(), 2), [[(SECOND, page)], []])

    def test_27_the_bound_backup_is_on_call_by_now(self):
        """On the telephone the page is bound to: RED if a second line is opened to it, for a text that never leaves. Or in
        both places under two numbers, written straight into the table, for the console refuses it: RED if the bound number
        has to be their only one, for then nobody is texted."""
        for name, now, rung in (("on call, the same number", ((BACKUP, SECOND), (NEXT, ON_CALL)), [SECOND]),
                                ("in both places", ((BACKUP, THIRD), (BACKUP, SECOND)), [THIRD, SECOND])):
            with self.subTest(name):
                t, [page] = self._held(name)
                for slot, (who, number) in zip(("primary", "backup"), now):
                    self.owner.execute(
                        "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, seat_ref, endpoint, set_by) "
                        "VALUES (%s, 2, %s, %s, %s, %s)", (t, slot, who, number, DESK))
                wire = _OneNumber()
                self.assertEqual(self._beats(t, wire, 2), [[(number, page) for number in rung], []])
                self.assertEqual(wire.opened, rung)

    def test_22_a_telephone_that_just_failed_holds_back_no_text_to_another(self):
        """The person on call does not answer, the backup does; behind the emergencies wait another page and one of the
        alarm. RED if the kind of page goes before the telephone that works: the backup would hear of the alarm once
        every other text to the silent telephone was tried twice, here in beat 7."""
        t, pages = self._held("the alarm behind them")
        other, [alarm] = self._page_about(t), self._alarm(t, overdue=True)
        self._list(t, [other, alarm])
        self._freeze(t, False)
        self.assertEqual(self._beats(t, _OneNumber(ON_CALL, "lost"), 2), [
            [(SECOND, other), (ON_CALL, pages[0])],
            [*((SECOND, page) for page in [*pages, alarm]), (ON_CALL, pages[1])]])

        # A minute later that telephone works again. RED if an emergency the backup has heard of still waits behind a
        # page of the alarm: with many of those and a slow service the person on call would hear of it rounds later.
        self._a_minute_passes(t)
        [younger] = self._alarm(t, overdue=True)
        self._list(t, [younger])
        self._freeze(t, False)
        [beat] = self._beats(t, _OneNumber(), 1)
        self.assertEqual(beat[:3], [*((ON_CALL, page) for page in pages), (SECOND, younger)])

        # An emergency nobody has heard of waits for no other page. RED if it does once its only telephone has failed.
        t, [alone] = self._held("no backup yet")
        new = self._page_about(t, "stopped_beat", overdue=False)
        self.assertEqual(self._beats(t, _OneNumber(ON_CALL, "refused"), 1), [[(ON_CALL, new)]])
        self._set_roster(t, DESK, PRIMARY, BACKUP)
        [alarm] = self._alarm(t, overdue=True)
        self._list(t, [alarm])
        self._freeze(t, False)
        self.assertEqual(self._beats(t, _OneNumber(), 1), [[(ON_CALL, alone), (SECOND, alarm), (ON_CALL, alarm)]])


class OtherPagesBesideTheBackup(_Beside):
    """The same rule for every kind of page (`test_held_page_still_rings_pg` texts each kind once). The deadlines of
    these may be set in the past, so nothing waits. Their backup is texted where it always was, before the round."""

    _O = held.OtherPagesThatCouldNotLeave
    _one, _of, _works_here, _lease_over = _O._one, _O._of, _O._works_here, _O._lease_over
    _resolve, _close, _answer_the_appeal = _O._resolve, _O._close, _O._answer_the_appeal

    def _shield(self, t, who):
        self.owner.execute("INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                           "VALUES (%s, %s, 'shield_officer', NULL, 'fixture-beside')", (t, who))

    def _name_in_the_report(self, t, who):
        self.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
        self.owner.execute("UPDATE spine.reports SET shield_level = 'elevated' WHERE tenant_id = %s", (t,))
        self.owner.execute("UPDATE spine.cards SET implicated_refs = %s WHERE tenant_id = %s", ([who], t))

    def _backups_time_over(self, page):
        self.owner.execute("UPDATE spine.page_deliveries SET escalated_at = escalated_at - interval '2 hours', "
                           "backup_deadline = backup_deadline - interval '2 hours' WHERE page_id = %s", (page,))

    def test_7_who_is_texted_beside_the_backup(self):
        """The person on call NOW, if they may be texted about it, and never one telephone twice. The backup who is on
        call by now, on the duty telephone, is texted on both: RED if one person counts as one telephone."""
        both, only = [("backup", BACKUP), ("primary", PRIMARY)], [("backup", BACKUP)]

        def the_backups_telephone(t):
            self._on_call(t, NEXT, SECOND, DESK, ON_CALL)
        for name, change, texted, numbers in (
                ("nothing changed", lambda t: None, both, [SECOND, ON_CALL]),
                ("somebody else is on call", lambda t: self._set_roster(t, DESK, NEXT, BACKUP),
                 [("backup", BACKUP), ("primary", NEXT)], [SECOND, ON_CALL]),
                ("no longer works here", lambda t: self._works_here(t, PRIMARY, False), only, [SECOND]),
                ("has a shield seat", lambda t: self._shield(t, PRIMARY), only, [SECOND]),
                ("is named in the report", lambda t: self._name_in_the_report(t, PRIMARY), only, [SECOND]),
                ("the backup is on call", lambda t: self._set_roster(t, DESK, BACKUP, NEXT),
                 [("backup", BACKUP), ("primary", BACKUP)], [SECOND, ON_CALL]),
                ("the backup's telephone is on call", the_backups_telephone, only, [SECOND]),
                ("it is, and the backup left", lambda t: (the_backups_telephone(t), self._works_here(t, BACKUP, False)),
                 [("primary", NEXT)], [SECOND])):
            with self.subTest(name):
                t, page = self._one(backup=BACKUP)
                change(t)
                wire = Wire()
                self.assertEqual([self._worker_beat(t, wire) for _ in range(3)], [numbers, [], []])
                self.assertEqual([(slot, who) for slot, _n, _state, who in self._tries(t, page)], texted)
                self.assertEqual(len(wire.opened), len(texted), "the text service was called for nothing")
                if name == "it is, and the backup left":     # back again, and that telephone had its text
                    self._works_here(t, BACKUP, True)
                    self.assertEqual(self._worker_beat(t, wire), [])
                self._acknowledge(t, page, texted[-1][1])

    def test_8_one_telephone_is_not_texted_twice_when_the_backup_comes_back(self):
        """The backup's telephone went over to the next person on call while the backup is away. As that person's text is
        open, the backup is back and another worker texts them, on the same telephone. RED if only the choice of pages
        asks who had their text, and not the intent under the page's lock."""
        t, page = self._one(backup=BACKUP)
        self._on_call(t, NEXT, SECOND, DESK, ON_CALL)
        self._works_here(t, BACKUP, False)
        second = Wire()

        def back():
            self._works_here(t, BACKUP, True)
            self._worker_beat(t, second)
        wire = Wire(during=back)
        for _ in range(3):
            self._worker_beat(t, wire)
        self.assertEqual((wire.opened, wire.numbers(), second.numbers()), ([SECOND], [], [SECOND]))
        self.assertEqual([(slot, who) for slot, _n, _s, who in self._tries(t, page)], [("backup", BACKUP)])

    def test_9_the_one_second_try_never_becomes_a_third(self):
        """The person on call's text gets no answer, or the worker dies with it, twice in a row in every mixture. RED
        if anything but the record counts their tries. The backup's is not repeated by any of it. The backup's own time
        is over: RED if the second try is refused because the page is by then asked for by hand."""
        for fails in itertools.product(("lost", "dies"), repeat=2):
            with self.subTest(fails):
                t, page = self._one("stopped_beat", backup=BACKUP)
                self._backups_time_over(page)
                refs, seconds, left = [], 0, list(fails)
                for _ in range(7):     # a pass that finds a dead worker's text leaves its second try to the next
                    wire = _OneNumber(ON_CALL, left[0] if left else None)
                    with contextlib.suppress(held.Crash):
                        self._pass(t, wire)
                    del left[:wire.opened.count(ON_CALL)]
                    refs += [ref for number, _body, ref in wire.sent if number == ON_CALL]
                    seconds += wire.numbers().count(SECOND)
                    self._lease_over(t)
                self.assertEqual((left, len(refs), len(set(refs)) <= 1, seconds), ([], fails.count("lost"), True, 1))
                self.assertCountEqual([try_[:3] for try_ in self._tries(t, page)], [
                    ("backup", 1, "accepted"), ("primary", 1, "unknown"), ("primary", 2, "unknown")])

    def test_10_two_workers_text_each_of_them_once(self):
        """The second beats the campus while the first has the person on call's text open."""
        t, page = self._one(backup=BACKUP)
        second = Wire()
        first = _OneNumber(ON_CALL, during=lambda: self._worker_beat(t, second))
        self._worker_beat(t, first)
        self.assertEqual((first.numbers(), second.numbers(), len(self._tries(t, page))), ([SECOND], [ON_CALL], 2))

    def test_11_what_is_settled_while_their_text_is_open_stops_it(self):
        """RED if the intent asks nothing for the person on call beside a backup."""
        for over in (self._resolve, self._close, lambda t, page: self._acknowledge(t, page, BACKUP)):
            with self.subTest(over.__name__):
                t, page = self._one(backup=BACKUP)
                wire = _OneNumber(ON_CALL, during=lambda: over(t, page))
                self.assertEqual([self._worker_beat(t, wire) for _ in range(2)], [[SECOND], []])
                self.assertEqual(wire.opened, [SECOND, ON_CALL])

    def test_12_a_manual_try_that_reached_nobody_silences_neither(self):
        """It is no answer (ruling 339): both are still texted, also after the backup's own time has run out."""
        t = self._new_campus(BACKUP)
        page = self._page_about(t)
        self._list(t, [page])
        self._backups_time_over(page)
        self.assertEqual(self._worker_beat(t, Wire()), [])
        r = self._as(t, DESK, "POST", f"/api/console/pages/{page}/manual-fallback", {"outcome": "attempted"})
        self.assertEqual(r.status_code, 200, r.text)
        self._freeze(t, False)
        self.assertEqual([self._worker_beat(t, Wire()) for _ in range(2)], [[SECOND, ON_CALL], []])

    def test_13_the_order_of_the_kinds_stays(self):
        """New pages, then the late emergencies, then the other late pages, the alarm's last. RED if a page that only
        one person can be told of waits behind the second text for another page of its kind."""
        t = self._new_campus(BACKUP)
        bound = [self._page_about(t) for _ in range(2)]
        self._list(t, bound)
        self._freeze(t, False)
        self._set_roster(t, DESK, PRIMARY)
        alone = self._page_about(t)
        self._list(t, [alone])
        self._freeze(t, False)
        [alarm], [new] = self._alarm(t), self._new(t)
        wire = Wire()
        first, last = self._halves(t, wire)
        self.assertEqual((first, last), ([*bound, new], [alone, *bound, alarm]))

    def test_14_a_page_the_backup_was_texted_about_in_time_was_not_held(self):
        """The person on call may not be texted about it, so the backup was, at once. RED if the backup's text does not
        count once nobody answers: each pass would then open the text service for whoever is on call by then."""
        t = self._new_campus(BACKUP)
        self._shield(t, PRIMARY)
        page = self._page_about(t, overdue=False)
        self.assertEqual(self._worker_beat(t, Wire()), [SECOND])
        self._set_roster(t, DESK, NEXT, BACKUP)
        self._time_over(page)
        wire = Wire()
        self.assertEqual([self._worker_beat(t, wire) for _ in range(3)], [[], [], []])
        self.assertEqual((wire.opened, self._of(page, "stale_sealed_at") is None), ([], False))

    def _time_over(self, page):
        self.owner.execute("UPDATE spine.pages SET ack_deadline = now() - interval '1 minute' WHERE page_id = %s", (page,))

    def test_23_one_telephone_in_both_places_gets_no_third_text(self):
        """The next person on call has the backup's telephone, and it gives no answer: one text and one second try, not
        one of each for each place. RED if a text counts as none while it is on its way (the worker died with it), if a
        second try counts as none, or if each place has a second try of its own."""
        def shared():
            t, _page = self._one(backup=BACKUP)
            self._on_call(t, NEXT, SECOND, DESK, ON_CALL)
            return t
        with self.subTest("on its way"):
            t = shared()
            with self.assertRaises(held.Crash):
                self._worker_beat(t, _OneNumber(SECOND, "dies"))
            wire = Wire()
            self.assertEqual((self._worker_beat(t, wire), wire.opened), ([], []))
            self._lease_over(t)
            self.assertEqual([self._worker_beat(t, wire) for _ in range(2)], [[SECOND], []])
        with self.subTest("both tries in one place"):
            t, wire = shared(), _OneNumber(SECOND, "lost")
            self.assertEqual([self._worker_beat(t, wire) for _ in range(3)], [[SECOND], [SECOND], []])
        with self.subTest("a try in each"):
            t, wire = shared(), _OneNumber(SECOND, "lost")
            self.assertEqual(self._worker_beat(t, wire), [SECOND])
            self._works_here(t, BACKUP, False)
            self.assertEqual(self._worker_beat(t, wire), [SECOND])
            self._works_here(t, BACKUP, True)
            self.assertEqual([self._worker_beat(t, wire) for _ in range(2)], [[], []])

    def test_24_pages_that_cannot_be_texted_take_no_place_of_the_five(self):
        """The backup had their text about six pages while the person on call was away. For five of them the text to the
        person on call raises an error each time. RED if the backup's text counts as theirs: the five places of the
        round would be gone, in every round, and they would never hear of the sixth."""
        t = self._new_campus(BACKUP)
        pages = [self._page_about(t) for _ in range(LATE + 1)]
        self._list(t, pages)
        self._freeze(t, False)
        self._works_here(t, PRIMARY, False)
        self.assertEqual(self._worker_beat(t, Wire()), [SECOND] * len(pages))
        self._works_here(t, PRIMARY, True)
        wire = Wire(fault=pages[:LATE])
        with self.assertRaises(RuntimeError):
            self._pass(t, wire)
        self.assertEqual(wire.pages(), pages[LATE:])

    def _appeal_against(self, t, who):
        """The page of an unanswered appeal that contests what `who` did on its card."""
        card = self._seed_card(t, shield_level="default")
        self.owner.execute("INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                           "VALUES (%s, %s, 'claim.ratified', %s)",
                           (t, card, json.dumps({"_actor": {"type": "human", "ref": who}})))
        [appeal] = self.owner.execute(
            "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns) VALUES (%s, %s, "
            "'member-fictional-beside', '{\"report_id\": \"none\"}') RETURNING appeal_id::text", (t, card)).fetchone()
        return self._seed_page_row(t, card_id=card, contact_ref=PRIMARY, subject_kind=APPEAL_KIND, subject_id=appeal,
                                   overdue=True)

    def test_28_the_backups_telephone_is_somebody_elses_by_now_who_may_not_be_told(self):
        """It belongs to the post, and the next backup has it: named in the report, no longer working there, or the one
        whom the appeal is about. RED if a first or a second text to the bound backup rings with them, or if the text
        service is called for it in vain, pass after pass; or, when the duty changes while it is being opened, if only
        the choice of pages asks."""
        self._app_conn = functools.cache(self._app_conn)     # one for each campus: the server has 150

        def named(t):
            self._name_in_the_report(t, NEXT)
        for (kind, write, may_not), when in itertools.product((
                ("a task", self._page_about, named),
                ("a stopped beat", lambda t: self._page_about(t, "stopped_beat"),
                 lambda t: self._works_here(t, NEXT, False)),
                ("an appeal", lambda t: self._appeal_against(t, NEXT), lambda t: None),
                ("an appeal, its report names them", lambda t: self._page_about(t, APPEAL_KIND), named)),
                ("first", "second", "open")):
            with self.subTest(kind, when=when):
                t = self._new_campus(BACKUP)
                page, first = write(t), Wire(lost=True)
                self._list(t, [page])
                self._freeze(t, False)
                if when == "second":
                    self._pass(t, first)

                def duty_changes():
                    self._set_roster(t, DESK, PRIMARY, NEXT)
                    may_not(t)
                wire = Wire(during=duty_changes if when == "open" else None)
                if when != "open":
                    duty_changes()
                self.assertEqual([self._pass(t, wire) for _ in range(3)], [[page], [], []])
                self.assertEqual((first.numbers(), wire.opened), ([SECOND, ON_CALL] * (when == "second"),
                                                                  [SECOND] * (when == "open") + [ON_CALL]))
                self._backups_time_over(page)
                self.assertEqual((self._pass(t, wire), self._asked_for_by_hand(t)), ([], [page]))

    def _in_both_places(self, t, *two):
        """One telephone in both places, written straight into the table, for the console refuses it."""
        for slot, who in zip(("primary", "backup"), two, strict=True):
            self.owner.execute(
                "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, seat_ref, endpoint, set_by) SELECT %(t)s, "
                "max(revision) + (%(slot)s = 'primary')::int, %(slot)s, %(who)s, %(number)s, %(who)s "
                "FROM spine.oncall_roster WHERE tenant_id = %(t)s", {"t": t, "slot": slot, "who": who, "number": SECOND})

    def test_29_one_of_the_two_who_share_that_telephone_may_be_told(self):
        """The report names one of the two. RED if the bound backup's first or second text is lost for that."""
        t, page = self._one(backup=BACKUP)
        self._in_both_places(t, NEXT, DESK)
        self._name_in_the_report(t, NEXT)
        wire = Wire(lost=True)
        self.assertEqual([self._pass(t, wire) for _ in range(3)], [[page], [page], []])
        self.assertEqual(wire.opened, [SECOND] * 2)

    def test_30_a_later_holder_hears_only_of_what_still_stands(self):
        """The person on call had their text in time and is silent. The backup's is owed, and that telephone changes
        hands twice; the report names NEXT. RED if a later holder is rung about what is over; if the text is lost while
        it stands, or where the end is not seen; if it is lost although the number is the bound backup's again, or
        nobody's, for those it leaves whatever came of the matter; or if any but the holders of now are asked."""
        self._app_conn = functools.cache(self._app_conn)     # one for each campus: the server has 150

        def has(who):
            return lambda t: self._set_roster(t, DESK, PRIMARY, who)

        def nobody(t):
            self._on_call(t, PRIMARY, ON_CALL, DESK, THIRD)

        def on_call(t):
            self._on_call(t, NEXT, SECOND, DESK, ON_CALL)
        task, need, over = "escalation_task", "restore_reach_high_need", self._resolve
        for (name, kind, ends, now, rings), tried in itertools.product((
                ("stands", task, None, has(DESK), True),
                ("its end is not seen", "stopped_beat", None, has(DESK), True),
                ("a task is over", task, over, has(DESK), False),
                ("a person in need was reached", need, over, has(DESK), False),
                ("an appeal is answered", APPEAL_KIND, self._answer_the_appeal, has(DESK), False),
                ("over, the bound backup's again", task, over, has(BACKUP), True),
                ("over, theirs and another's", task, over, lambda t: self._in_both_places(t, DESK, BACKUP), True),
                ("over, nobody's", task, over, nobody, True),
                ("stands, the one named had it before", task, None, lambda t: (has(DESK)(t), has(NEXT)(t)), False),
                ("stands, the one named is on call", task, None, on_call, False)), (False, True)):
            with self.subTest(name, tried=tried):
                t = self._new_campus(BACKUP)
                page, first, wire = self._page_about(t, kind, overdue=False), Wire(lost=True), Wire()
                self.assertEqual(self._pass(t, Wire()), [page])
                self._time_over(page)
                self._list(t, [page])
                self._freeze(t, False)
                if tried:
                    self.assertEqual((self._pass(t, first), first.numbers()), ([page], [SECOND]))
                has(NEXT)(t)
                if kind != "stopped_beat":
                    self._name_in_the_report(t, NEXT)
                if ends:
                    ends(t, page)
                now(t)
                self.assertEqual([self._pass(t, wire) for _ in range(2)], [[page] * rings, []])
                self.assertEqual(wire.opened, [SECOND] * rings)


if __name__ == "__main__":
    unittest.main()
