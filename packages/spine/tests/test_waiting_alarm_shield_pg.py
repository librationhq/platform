"""THE SHIELD OF A PAGE THAT HAD TO LEAVE ITS CARD OUT.

The alarm for an approved notice that is not sent (`waiting_alarm.py`) names the notice's card in its page. When
somebody holds that card, the page is written without it: a page that names less, rather than none. The card may carry
an elevated report, or get one a moment later, from the very transaction that holds it. Whoever that report implicates
is never texted about the page, does not see it and cannot answer it, in either order (W6-3).

Live PostgreSQL 18 under `spine_app`. Whoever holds the card is a second connection with an open transaction. Notices
are drafted and approved by the product's own acts. Fictional data only.

Two more promises stand here because that page made them hard to keep: no pass opens the telephone line for a page
whose try the database then refuses, whatever the page is about and however that ended (`TheEnd`); and whoever asks
for a page's card reads that card, not the campus, before the tables' first ANALYZE too (`TheCost`).
"""
from __future__ import annotations

import contextlib
import itertools
import pathlib
import re
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.adapt import PyFormat, Transformer  # noqa: E402

from packages.spine import page_delivery, paging, waiting_alarm, worker  # noqa: E402
from packages.spine.console.dispatch_read import open_dispatch  # noqa: E402
from packages.spine.notify import lifecycle  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_first_text_beside_backup_pg as beside  # noqa: E402
from packages.spine.tests import test_held_page_still_rings_pg as held  # noqa: E402
from packages.spine.tests import test_wave_c4e_paging_w6_3_pg as c4e  # noqa: E402
from packages.spine.tests import test_waiting_alarm_pg as alarm  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver  # noqa: E402

PRIMARY, BACKUP, DESK, NEXT, Wire = held.PRIMARY, held.BACKUP, held.DESK, held.NEXT, held.Wire
EP_PRIMARY, EP_BACKUP = held.EP_PRIMARY, held.EP_BACKUP


class _Shield(held._Held):
    _A = alarm.WaitingAlarm       # its helpers, not its tests
    _drafted, _approve, _approved, _worker = _A._drafted, _A._approve, _A._approved, _A._worker
    _set, _unguarded, _history = _A._set, _A._unguarded, _A._history
    _waits_again = _A._waits_again

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.owner = cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.ontology = cls.owner.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' "
                                         "LIMIT 1").fetchone()[0]
        cls.owner.execute("INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) VALUES "
                          "(%s, 'graph', 'founder (fictional)', '2026-11-24', 'the shield campus')", (alarm.RELEASE,))
        cls._phone = itertools.cycle(range(100, 200))   # 555-01xx
        cls.client = c4e.TestClient(c4e.app)
        cls.addClassCleanup(cls.client.close)

    def _waiting(self, backup=BACKUP, **how):
        """(campus, notice, its card): approved six minutes ago, and nobody sends it."""
        t = self._new_campus(backup)
        self.owner.execute("INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                           "VALUES (%s, %s, %s, '{\"source\":\"synthetic fixture\",\"ingestion_run\":\"wa\"}')",
                           (t, alarm.RELEASE, self.ontology))
        seed_approver(self.owner, t, alarm.SEAT)
        return (t, *self._approved(t=t, **how))

    def _shield(self, conn, t, card, refs):
        """An elevated report on the card, and whom it implicates."""
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
        conn.execute("UPDATE spine.cards SET implicated_refs = %s WHERE tenant_id = %s AND card_id = %s",
                     (refs, t, card))
        conn.execute("INSERT INTO spine.reports (tenant_id, card_id, source_channel, verification_tier, shield_level, "
                     "content_text, provenance, intake_priority) VALUES (%s, %s, 'member_web', 'unverified', "
                     "'elevated', 'Fictional: it names a seat.', '{}'::jsonb, 'normal')", (t, card))

    @contextlib.contextmanager
    def _somebody_holds(self, t, card, *, raising=None):
        """Another connection's open transaction on the card; `raising`: it is the one that puts the shield on it and
        implicates these seats. It commits at the end."""
        with psycopg.connect(db_util.DSN) as other:
            other.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            other.execute("SELECT 1 FROM spine.cards WHERE card_id = %s FOR UPDATE", (card,))
            if raising is not None:
                self._shield(other, t, card, raising)
            yield

    def _page(self, t):
        """The alarm's one page, written without its card: (page, whom its row names)."""
        self.assertEqual(waiting_alarm.notice_not_sent(self._app_conn(t), tenant_id=t), {"paged": 1})
        [(page, card, contact)] = self.owner.execute(
            "SELECT page_id::text, card_id, contact_ref FROM spine.pages WHERE tenant_id = %s "
            "AND subject_kind = 'harm_risk_notify'", (t,)).fetchall()
        self.assertIsNone(card, "the fixture: the card was free, and the page names it")
        return page, contact

    def _written_under_a_lock(self, backup=BACKUP):
        """(campus, notice, card, page): the lock had nothing to do with a shield, and has ended."""
        t, notice, card = self._waiting(backup)
        with self._somebody_holds(t, card):
            page, _contact = self._page(t)
        return t, notice, card, page

    def _report(self, t, wire):
        return page_delivery.beat(self._app_conn(t), tenant_id=t, wire=wire)

    def _time_is_up(self, t, page):
        """Nobody answered in time."""
        self._set("pages", "sent_at", 60, "page_id", page)
        self._set("pages", "ack_deadline", 5, "page_id", page)
        self.assertEqual(paging.sweep_stale_pages(self._app_conn(t), tenant_id=t), 1)

    # ── what a seat can do in the console ──
    def _sees(self, t, who, page):
        r = self._as(t, who, "GET", "/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return page in [row["page_id"] for row in r.json()["pages"]]

    def _by_hand(self, t, who):
        r = self._as(t, who, "GET", "/api/console/pages/manual-required")
        self.assertEqual(r.status_code, 200, r.text)
        return [row["page_id"] for row in r.json()["pages"]]

    def _act(self, t, who, page, act="acknowledge", body=None):
        return self._as(t, who, "POST", f"/api/console/pages/{page}/{act}", body or {}).status_code

    def _open(self, page):
        """Nobody has answered the page, and nobody has recorded a manual path for it."""
        return self.owner.execute(
            "SELECT acked_at IS NULL AND NOT EXISTS (SELECT 1 FROM spine.page_manual_fallbacks f "
            "  WHERE f.page_id = p.page_id) FROM spine.pages p WHERE page_id = %s", (page,)).fetchone()[0]

    def _kept_from(self, t, who, page):
        self.assertFalse(self._sees(t, who, page), "the implicated seat has the page on its list")
        self.assertNotIn(page, self._by_hand(t, who), "the implicated seat has the page on its manual list")
        self.assertEqual(self._act(t, who, page), 404, "the implicated seat can answer the page")
        self.assertEqual(self._act(t, who, page, "manual-fallback", {"outcome": "attempted"}), 404)
        self.assertTrue(self._open(page))


class TheShield(_Shield):
    def test_1_a_shield_that_stood_before_the_page(self):
        """RED before the cure: the person the report implicates is texted, sees the page and answers it."""
        t, _notice, card = self._waiting()
        self._shield(self.owner, t, card, [PRIMARY])
        with self._somebody_holds(t, card):
            page, contact = self._page(t)
        self.assertEqual(contact, BACKUP, "the row names the person the report implicates")
        self._kept_from(t, PRIMARY, page)
        wire = Wire()
        self.assertEqual((self._pass(t, wire), wire.numbers()), ([page], [EP_BACKUP]))
        self.assertTrue(self._sees(t, BACKUP, page))
        self.assertEqual(self._act(t, BACKUP, page), 200)

    def test_2_a_shield_nobody_has_been_named_under_yet(self):
        """An elevated report before its routing implicates nobody by name, so it is kept from every seat."""
        t, _notice, card = self._waiting()
        self._shield(self.owner, t, card, [])
        with self._somebody_holds(t, card):
            page, contact = self._page(t)
        self.assertEqual(contact, paging.MANUAL_REQUIRED_CONTACT)
        wire = Wire()
        self.assertEqual((self._pass(t, wire), wire.opened), ([], []))
        for who in (PRIMARY, BACKUP, DESK):
            self._kept_from(t, who, page)

    def test_3_the_lock_is_the_one_that_raises_the_shield(self):
        """The order that a look at what is committed cannot see. RED before the cure, and with a cure that only looks
        whether the card is elevated: it is not, until a moment after the text."""
        t, _notice, card = self._waiting()
        wire = Wire()
        with self._somebody_holds(t, card, raising=[PRIMARY]):
            page, _contact = self._page(t)
            for _ in range(2):
                out = self._report(t, wire)
                self.assertEqual((wire.opened, out["failed"]), ([], {"CardHeld": 1}))
            self.assertEqual(self._tries(t, page), [])
            self.assertTrue(self._sees(t, DESK, page), "nobody has any sign of the page")
            self.assertEqual(self._act(t, PRIMARY, page), 503)
            self.assertTrue(self._open(page), "the implicated seat answered the page a moment before its shield")
        self._kept_from(t, PRIMARY, page)
        self.assertEqual((self._pass(t, wire), wire.numbers()), ([page], [EP_BACKUP]))
        self.assertEqual(self._act(t, BACKUP, page), 200)

    def test_3b_a_shield_that_begins_while_the_wire_is_open(self):
        """The card was free when the pass asked, and is not when the text's row is to be written."""
        t, _notice, card, page = self._written_under_a_lock()
        with contextlib.ExitStack() as later:
            wire = Wire(during=lambda: later.enter_context(self._somebody_holds(t, card, raising=[PRIMARY])))
            out = self._report(t, wire)
            self.assertEqual((wire.opened, wire.sent, out["failed"]), ([EP_PRIMARY], [], {"CardHeld": 1}))
            self.assertEqual(self._tries(t, page), [])
        self._kept_from(t, PRIMARY, page)
        self.assertEqual((self._pass(t, wire), wire.numbers()), ([page], [EP_BACKUP]))

    def test_4_a_shield_raised_after_the_text(self):
        """RED before the cure: who was texted before the report named them goes on seeing the page, and answers it."""
        for backup in (BACKUP, None):
            with self.subTest(backup=backup):
                t, _notice, card, page = self._written_under_a_lock(backup)
                wire = Wire()
                self.assertEqual((self._pass(t, wire), wire.numbers()), ([page], [EP_PRIMARY]))
                self.assertTrue(self._sees(t, PRIMARY, page))
                self._shield(self.owner, t, card, [PRIMARY])
                self._kept_from(t, PRIMARY, page)
                self._time_is_up(t, page)
                self.assertEqual(self._pass(t, wire), [page] if backup else [])
                self.assertEqual(wire.numbers()[1:], [EP_BACKUP] if backup else [])
                self._kept_from(t, PRIMARY, page)
                self.assertEqual(self._by_hand(t, DESK), [] if backup else [page])

    def test_5_a_second_text_waits_for_the_shield_too(self):
        """RED before the cure: the first text got no answer, and the second leaves while the report that names the
        same person is being filed."""
        t, _notice, card, page = self._written_under_a_lock(None)
        self.assertEqual(self._pass(t, Wire(lost=True)), [page])
        wire = Wire()
        with self._somebody_holds(t, card, raising=[PRIMARY]):
            self.assertEqual(self._pass(t, wire), [])
        self.assertEqual(self._pass(t, wire), [])
        self.assertEqual(self._tries(t, page), [("primary", 1, "unknown", PRIMARY)])

    def test_5b_no_line_is_opened_for_a_second_text_to_whom_the_report_names_by_now(self):
        """The first text got no answer, and then the report names the person who got it, or whoever has that telephone by
        now. RED if the list of second tries asks only the card in the page's row, which has none: the statement that
        writes the row refuses the try, and every pass opens the line again, for ever."""
        for named in (PRIMARY, BACKUP, NEXT):
            with self.subTest(named=named):
                t, _notice, card, page = self._written_under_a_lock(BACKUP if named == BACKUP else None)
                if named == BACKUP:
                    self.assertEqual(self._pass(t, Wire()), [page])      # the person on call has had theirs
                    self._time_is_up(t, page)
                self.assertEqual(self._pass(t, Wire(lost=True)), [page])
                had, wire = self._tries(t, page), Wire()
                self.assertEqual(had[-1][1:], (1, "unknown", PRIMARY if named == NEXT else named))
                if named == NEXT:
                    self._set_roster(t, DESK, NEXT)
                self._shield(self.owner, t, card, [named])
                self.assertEqual([self._pass(t, wire) for _ in range(3)], [[]] * 3)
                self.assertEqual((wire.opened, self._tries(t, page)), ([], had))

    def test_6_a_backup_who_is_implicated_is_neither_bound_nor_texted(self):
        """RED before the cure, both when the page's time runs out after the shield and when it did before it."""
        for bound_first in (False, True):
            with self.subTest(bound_first=bound_first):
                t, _notice, card, page = self._written_under_a_lock()
                self.assertEqual(self._pass(t, Wire()), [page])
                if not bound_first:
                    self._shield(self.owner, t, card, [BACKUP])
                self._time_is_up(t, page)
                self.assertEqual(page_delivery.escalate_due(self._app_conn(t), tenant_id=t)["escalated"],
                                 int(bound_first))
                if bound_first:
                    self._shield(self.owner, t, card, [BACKUP])
                self.assertEqual(self._pass(t, Wire()), [])
                self.assertEqual(self._by_hand(t, DESK), [page])
                self._kept_from(t, BACKUP, page)

    def test_6b_a_backup_named_between_the_silence_and_the_binding_is_not_bound(self):
        """The record of the silence says that a backup may be paged; then the report names them. RED if the binding
        asks only the card the page names: they are bound to a page they may not know of."""
        t, _notice, card, page = self._written_under_a_lock()
        wire = Wire()
        self.assertEqual(self._pass(t, wire), [page])
        self._time_is_up(t, page)
        self._shield(self.owner, t, card, [BACKUP])
        out = page_delivery.escalate_due(self._app_conn(t), tenant_id=t)
        self.assertEqual((out["escalated"], out["manual"]), (0, 1))
        for _ in range(3):
            self._pass(t, wire)
        self.assertEqual(wire.numbers(), [EP_PRIMARY])
        self.assertEqual(self._by_hand(t, DESK), [page])
        self._kept_from(t, BACKUP, page)


class TheLock(_Shield):
    def test_1_a_lock_that_does_not_end_leaves_a_sign_and_holds_nobody_else(self):
        """While the card is held no telephone rings for the page. It is on the list at once, every pass names what is
        wrong, the other pages leave, and when its time runs out it is on the manual list, lock or no lock. The first
        text leaves when the lock ends, if the notice still waits; before this it was never sent from there on."""
        for ended in (False, True):
            with self.subTest(notice_ended=ended):
                t, notice, card = self._waiting(None)
                wire = Wire()
                with self._somebody_holds(t, card):
                    page, _contact = self._page(t)
                    others = [self._seed_page_row(t, card_id=None, contact_ref=PRIMARY, subject_kind="stopped_beat")
                              for _ in range(2)]
                    self.assertEqual(self._report(t, wire)["failed"], {"CardHeld": 1})
                    self.assertCountEqual(wire.pages(), others)
                    self.assertTrue(self._sees(t, DESK, page) and self._sees(t, PRIMARY, page))
                    self._time_is_up(t, page)
                    self.assertEqual(self._pass(t, wire), [])
                    self.assertEqual(self._by_hand(t, DESK), [page])
                    self.assertEqual(self._act(t, DESK, page, "manual-fallback", {"outcome": "attempted"}), 503)
                    self.assertEqual(self._act(t, PRIMARY, page), 503)
                    self.assertTrue(self._open(page))
                    self.assertEqual(self._report(t, wire)["failed"], {"CardHeld": 1})
                if ended:
                    lifecycle.withdraw_from_approved_notice(
                        self._app_conn(t), tenant_id=t, notice_id=notice, actor_ref=alarm.SEAT,
                        reason="the power is back on")
                    waiting_alarm.notice_not_sent(self._app_conn(t), tenant_id=t)
                self.assertEqual([self._pass(t, wire) for _ in range(3)], [[] if ended else [page], [], []])
                self.assertEqual(self._act(t, DESK, page, "manual-fallback", {"outcome": "attempted"}), 200)

    def test_2_a_backup_is_bound_under_the_lock_and_texted_after_it(self):
        """And beside them the person on call, who was never tried (#502)."""
        t, _notice, card = self._waiting()
        wire = Wire()
        with self._somebody_holds(t, card):
            page, _contact = self._page(t)
            self._time_is_up(t, page)
            out = self._report(t, wire)
            self.assertEqual((out["escalated"], out["failed"], wire.pages()), (1, {"CardHeld": 1}, []))
        self.assertEqual((self._pass(t, wire), wire.numbers()), ([page, page], [EP_PRIMARY, EP_BACKUP]))

    def test_2b_a_backup_bound_under_the_lock_whom_its_report_names(self):
        """RED before the cure: the page's time runs out under the lock and the backup is bound; then the lock's
        transaction commits a report that names the backup. The person on call may be told and was never texted, and
        nobody's telephone ever rings. The same must not text anybody once the notice waits no more, nor whom the
        report names too."""
        for named, lost, ended, texted in (([BACKUP], False, False, [EP_PRIMARY]),
                                           ([BACKUP], True, False, [EP_PRIMARY] * 2),
                                           ([BACKUP], False, True, []),
                                           ([PRIMARY, BACKUP], False, False, [])):
            with self.subTest(named=named, first_text_lost=lost, notice_ended=ended):
                t, notice, card = self._waiting()
                wire = Wire(lost=lost)
                with self._somebody_holds(t, card, raising=named):
                    page, _contact = self._page(t)
                    self._time_is_up(t, page)
                    out = self._report(t, wire)
                    self.assertEqual((out["escalated"], out["failed"], wire.opened), (1, {"CardHeld": 1}, []))
                if ended:
                    lifecycle.withdraw_from_approved_notice(
                        self._app_conn(t), tenant_id=t, notice_id=notice, actor_ref=alarm.SEAT,
                        reason="the power is back on")
                    waiting_alarm.notice_not_sent(self._app_conn(t), tenant_id=t)
                for _ in range(4):
                    self._pass(t, wire)
                self.assertEqual(wire.numbers(), texted)
                for who in named:
                    self._kept_from(t, who, page)
                self.assertEqual(self._by_hand(t, DESK), [page])
                if PRIMARY not in named:
                    self.assertEqual(self._act(t, PRIMARY, page), 200)

    def test_2c_a_backup_bound_in_the_middle_of_a_pass_is_texted_once(self):
        """One worker has asked for bound backups; another binds one; the first goes on to the first texts. The person
        on call was never tried and is texted at once, beside the backup, who is texted in the next pass (#502). RED if
        either telephone rings twice for one late page."""
        t, _notice, _card, page = self._written_under_a_lock()
        wire, roster, once = Wire(), page_delivery._roster, [1]

        def another_binds_one(*asked):
            if once:
                once.pop()
                self._time_is_up(t, page)
                self.assertEqual(page_delivery.escalate_due(self._app_conn(t), tenant_id=t)["escalated"], 1)
            return roster(*asked)

        with mock.patch.object(page_delivery, "_roster", another_binds_one):
            page_delivery.deliver_due(self._app_conn(t), tenant_id=t, wire=wire)
        self.assertEqual((once, wire.numbers()), ([], [EP_PRIMARY]))
        self.assertEqual([self._pass(t, wire) for _ in range(3)], [[page], [], []])
        self.assertEqual(wire.numbers(), [EP_PRIMARY, EP_BACKUP])

    def _both_are_owed(self):
        """(campus, notice, card, page): the page's time ran out under the lock, and the lock has ended."""
        t, notice, card = self._waiting()
        with self._somebody_holds(t, card):
            page, _contact = self._page(t)
            self._time_is_up(t, page)
            out = self._report(t, Wire())
            self.assertEqual((out["escalated"], out["failed"]), (1, {"CardHeld": 1}))
        return t, notice, card, page

    def test_2d_whoever_is_named_while_either_text_is_open_is_not_texted(self):
        """Both are owed their one text. A report that names one of them begins to be filed while the text to one of
        them is open, before its row is written; it is committed at once, or after the pass. RED if the text to the
        person on call beside a bound backup, or the backup's own, does not take the card's locks, or then asks only
        the card its row names: it leaves to the person named. RED too if a later pass opens the text service for them."""
        for at_once in (False, True):
            for named, at, texted in ((PRIMARY, EP_PRIMARY, [EP_BACKUP]), (BACKUP, EP_PRIMARY, [EP_PRIMARY]),
                                      (BACKUP, EP_BACKUP, [EP_PRIMARY]), (PRIMARY, EP_BACKUP, [EP_PRIMARY, EP_BACKUP])):
                with self.subTest(at_once=at_once, named=named, while_open=at), contextlib.ExitStack() as later:
                    t, _notice, card, page = self._both_are_owed()

                    def filed():
                        later.enter_context(self._somebody_holds(t, card, raising=[named]))
                        if at_once:
                            later.close()
                    wire = beside._OneNumber(at, during=filed)
                    out = self._report(t, wire)
                    if not at_once:
                        before = [] if at == EP_PRIMARY else [EP_PRIMARY]    # the text to the person on call goes first
                        self.assertEqual((wire.numbers(), out["failed"]), (before, {"CardHeld": 2 - len(before)}))
                    later.close()
                    opened = len(wire.opened)
                    for _ in range(3):
                        self._pass(t, wire)
                    self.assertEqual(wire.numbers(), texted)
                    self.assertLessEqual(len(wire.opened) - opened, 1, "the text service was called for nothing")
                    self._kept_from(t, named, page)
                    self.assertEqual(self._act(t, BACKUP if named == PRIMARY else PRIMARY, page), 200)

    def test_2e_the_report_names_both_and_the_next_backup_is_texted(self):
        """The person on call and the bound backup are both named, so nobody is texted. A new roster replaces the backup
        alone: they get the one text, and its second try. RED if a bound backup who may not be told still counts as one:
        no telephone ever rings. RED if the list chooses the page and the text's row refuses it."""
        t, _notice, card, page = self._both_are_owed()
        self._shield(self.owner, t, card, [PRIMARY, BACKUP])
        wire = Wire(lost=True)
        self.assertEqual((self._pass(t, wire), wire.opened), ([], []))
        self._set_roster(t, DESK, PRIMARY, NEXT)
        self.assertEqual([self._pass(t, wire) for _ in range(4)], [[page], [page], [], []])
        self.assertEqual((len(wire.opened), self._tries(t, page)),
                         (2, [("backup", 1, "unknown", NEXT), ("backup", 2, "unknown", NEXT)]))
        self._kept_from(t, BACKUP, page)
        self.assertEqual(self._act(t, NEXT, page), 200)

    def test_3_a_page_whose_card_nobody_holds_is_answered_as_ever(self):
        t, _notice, _card, page = self._written_under_a_lock()
        self.assertEqual(self._pass(t, Wire()), [page])
        self.assertEqual(self._act(t, PRIMARY, page), 200)

    def test_4_a_key_that_names_no_notice_costs_no_other_page(self):
        """RED if the key is cast unasked: one odd row, and the campus has no list and no texts."""
        t = self._new_campus()
        pages = []
        for key in ("waiting:notice:not-a-uuid:bad", f"waiting:notice:{uuid.uuid4()}:x", "waiting:record"):
            episode = self.owner.execute(
                "INSERT INTO spine.harm_risk_episodes (tenant_id, signal_class, signal_kind, dedup_key, opened_at, "
                "last_observed_at) VALUES (%s, 'notify', 'notify_dead_letter_surge', %s, now(), now()) "
                "RETURNING episode_id::text", (t, key)).fetchone()[0]
            pages.append(self._seed_page_row(t, card_id=None, contact_ref=PRIMARY, subject_kind="harm_risk_notify",
                                             subject_id=episode))
        self.assertTrue(all(self._sees(t, DESK, page) for page in pages))
        self.assertCountEqual(self._pass(t, Wire()), pages)
        self.assertEqual({self._act(t, PRIMARY, page) for page in pages}, {200})

    def test_5_a_notice_under_way_that_left_one_person_out(self):
        """It reached one of two and nobody tries the other: the person on call is told as soon as the card is free,
        in time or late. RED if a notice no longer counts as waiting once its sending has begun: then no telephone
        ever rings for whoever was left out."""
        for state, late in itertools.product(("dispatching", "notice_active"), (False, True)):
            with self.subTest(state=state, late=late):
                t, notice, card = self._waiting(None, people=2, minutes=0)
                sent = _Lines()
                self._worker_beat(t, sent)
                self.assertEqual((sent.notices, sent.asked), (2, []), "the fixture: both had their text, no alarm yet")
                self._waits_again(notice, "sms", 6, people=1)
                with self._unguarded("notices"):
                    self.owner.execute("UPDATE spine.notices SET state = %s WHERE notice_id = %s", (state, notice))
                wire = Wire()
                with self._somebody_holds(t, card):
                    page, _contact = self._page(t)
                    if late:
                        self._time_is_up(t, page)
                    self.assertEqual([self._report(t, wire) for _ in range(2)][-1]["failed"], {"CardHeld": 1})
                    self.assertEqual(wire.opened, [])
                self.assertEqual([self._pass(t, wire) for _ in range(3)], [[page], [], []])
                self.assertEqual(wire.numbers(), [EP_PRIMARY])


class _Lines(Wire):
    """The page that each line was opened for. A notice's own text leaves on it too, and is counted by itself."""

    def __init__(self, **how):
        super().__init__(**how)
        self.asked, self.notices = [], 0

    def open_send(self, *, endpoint, body, client_ref):
        if "(ref " not in body:
            self.notices += 1
            return held._Open(Wire(), endpoint, body, client_ref)
        self.asked.append(held._page_of(body))
        return super().open_send(endpoint=endpoint, body=body, client_ref=client_ref)


class TheEnd(_Shield):
    """What a list chooses, the statement that writes the try's row takes: both ask the same about the page. Where they
    differ, every pass opens the telephone line, for ever, and nobody is texted."""

    _O = held.OtherPagesThatCouldNotLeave
    _page_about, _of, _close, _resolve = _O._page_about, _O._of, _O._close, _O._resolve
    _answer_the_appeal, _confirm = _O._answer_the_appeal, held.EmergencyPagesThatCouldNotLeave._confirm
    PASSES = 4

    def setUp(self):
        self._conns = {}

    def _app_conn(self, t):
        """One connection for each campus: these tests make hundreds of passes."""
        if t not in self._conns:
            self._conns[t] = super()._app_conn(t)
        return self._conns[t]

    # ── what a page can be about, and how that ends ──
    def _emergency(self, t):
        card, conn = self._seed_card(t, shield_level="default"), self._app_conn(t)
        episode = conn.execute("INSERT INTO spine.emergency_handoffs (tenant_id, card_id) VALUES (%s, %s) "
                               "RETURNING episode_id::text", (t, card)).fetchone()[0]
        [minutes] = self.owner.execute("SELECT (value->>'minutes')::int FROM spine.send_policy "
                                       "WHERE policy_key = 'oncall_page_ack' ORDER BY version DESC LIMIT 1").fetchone()
        self.assertEqual(paging._page(conn, tenant_id=t, subject_kind="emergency_handoff", subject_id=episode,
                                      card_id=card, contact_ref=PRIMARY, channel="seam", ack_minutes=minutes,
                                      extra={}), 1)
        return self._newest(t)

    def _newest(self, t):
        return self.owner.execute("SELECT page_id::text FROM spine.pages WHERE tenant_id = %s "
                                  "ORDER BY sent_at DESC LIMIT 1", (t,)).fetchone()[0]

    def _alarm(self, t, named):
        notice, card = self._approved(t=t)
        with (mock.patch.object(waiting_alarm, "PAGES_AT_ONCE", 99),
              contextlib.nullcontext() if named else self._somebody_holds(t, card)):
            self.assertEqual(waiting_alarm.notice_not_sent(self._app_conn(t), tenant_id=t), {"paged": 1})
        page = self._newest(t)
        self.assertEqual(self._of(page, "card_id"), card if named else None)
        return page

    def _record(self, t):
        """The first page is about a chain that stands, the next about an event from a day ahead: one clock each."""
        episode = self.owner.execute(
            "INSERT INTO spine.harm_risk_episodes (tenant_id, signal_class, signal_kind, dedup_key, opened_at, "
            "last_observed_at) SELECT %(t)s, 'notify', 'notify_dead_letter_surge', CASE WHEN EXISTS (SELECT 1 FROM "
            "spine.harm_risk_episodes WHERE tenant_id = %(t)s AND dedup_key = 'waiting:record') THEN 'waiting:ahead' "
            "ELSE 'waiting:record' END, now(), now() RETURNING episode_id::text", {"t": t}).fetchone()[0]
        return self._seed_page_row(t, card_id=None, contact_ref=PRIMARY, subject_kind="harm_risk_notify",
                                   subject_id=episode)

    def _counted(self, t):
        page = self._page_about(t, "record_request_unanswered", overdue=False)
        with self._unguarded("pages"):
            self.owner.execute("UPDATE spine.pages SET item_count = 1 WHERE page_id = %s", (page,))
        return page

    def _answered(self, t, page):
        """The one request that the page carries waits no more."""
        self.owner.execute("INSERT INTO spine.record_request_page_items (tenant_id, page_id, subject_id) "
                           "VALUES (%s, %s, %s)", (t, page, str(uuid.uuid4())))

    def _withdrawn(self, t, page):
        """The notice waits no more, and nobody has looked again: the clock still runs."""
        [notice] = self.owner.execute("SELECT split_part(dedup_key, ':', 3) FROM spine.harm_risk_episodes "
                                      "WHERE episode_id::text = %s", (self._of(page, "subject_id"),)).fetchone()
        lifecycle.withdraw_from_approved_notice(self._app_conn(t), tenant_id=t, notice_id=notice,
                                                actor_ref=alarm.SEAT, reason="the power is back on")

    def _clock_closed(self, t, page):
        self._set("harm_risk_episodes", "resolved_at", 0, "episode_id", self._of(page, "subject_id"))

    #: What the page is about: (how it is made, how it can end). BY HAND: every kind there is.
    def _matters(self):
        def other(kind):
            return lambda t: self._page_about(t, kind, overdue=False)
        alarm_ends = (self._withdrawn, self._clock_closed)
        return {
            "emergency_handoff": (self._emergency, (self._confirm, self._close)),
            "escalation_task": (other("escalation_task"), (self._resolve, self._close)),
            "restore_reach_high_need": (other("restore_reach_high_need"), (self._resolve,)),
            held.APPEAL_KIND: (other(held.APPEAL_KIND), (self._answer_the_appeal,)),
            "record_request_unanswered": (self._counted, (self._answered,)),
            "the alarm, without its card": (lambda t: self._alarm(t, False), alarm_ends),
            "the alarm, with its card": (lambda t: self._alarm(t, True), alarm_ends),
            "the alarm about the record": (self._record, (self._clock_closed,)),
            # Their end is not seen.
            **{kind: (other(kind), ()) for kind in (
                "fold_quarantine", "record_request_flood", "stopped_beat", "observer_silent", "harm_risk_model",
                "harm_risk_notify")}}

    #: The matters whose standing is seen, so that a page nobody could be texted about in time is texted late, too.
    LATE_TOO = ("emergency_handoff", "escalation_task", "restore_reach_high_need", held.APPEAL_KIND,
                "the alarm, without its card")

    def _campus_of_everything(self, backup):
        """(campus, {(matter, how it is to end): (page, that act)}), all unanswered and none texted."""
        t, _notice, _card = self._waiting(backup)
        waiting_alarm.notice_not_sent(self._app_conn(t), tenant_id=t)      # the fixture's own notice, out of the way
        pages = {}
        for matter, (make, ends) in self._matters().items():
            for over in (None, *ends):
                pages[matter, over and over.__name__] = (make(t), over)
        self.assertEqual({row[0] for row in self.owner.execute(
            "SELECT DISTINCT subject_kind FROM spine.pages WHERE tenant_id = %s", (t,)).fetchall()},
            {"emergency_handoff", *self._O.KINDS}, "a kind is missing")
        return t, pages

    def _overdue(self, pages):
        """An hour old, its time run out: in the row, and in the event that 0127 compares an emergency's row with."""
        with self._unguarded("pages", "event_staging"):
            self.owner.execute("UPDATE spine.pages SET sent_at = now() - interval '1 hour', "
                               "ack_deadline = now() - interval '5 minutes' WHERE page_id = ANY(%s::uuid[])", (pages,))
            self.owner.execute("UPDATE spine.event_staging SET payload = payload || jsonb_build_object('ack_deadline', "
                               "now() - interval '5 minutes') WHERE literal = 'page.sent' "
                               "AND payload->>'page_id' = ANY(%s)", (pages,))

    def _listed(self, t, pages):
        """A freeze outlasts the pages' time: each is bound to the backup or on the manual list, and nobody was texted
        since. The beat does not look at the alarm's clocks: the record stands for nobody here, only its page does."""
        self._freeze(t, True)
        with mock.patch.object(worker, "_waiting_too_long"):
            self.assertEqual(self._worker_beat(t, _Lines()), [])
        self.assertEqual(self.owner.execute(
            "SELECT count(*) FROM spine.page_deliveries WHERE page_id = ANY(%s::uuid[])",
            (pages,)).fetchone()[0], len(pages))
        self._freeze(t, False)

    def _texts(self, t, wire):
        """One pass, with room for every late page."""
        with mock.patch.object(page_delivery, "LATE_TEXTS", 99):
            self._pass(t, wire)

    def _rows(self, page):
        return self.owner.execute("SELECT count(*) FROM spine.page_delivery_attempts WHERE page_id = %s",
                                  (page,)).fetchone()[0]

    def test_1_no_line_is_opened_for_a_try_that_is_then_refused(self):
        """Every kind of page, standing and in every way its matter can end, with and without a bound backup, before
        its first text and after one that got no answer. RED if a list says yes where the row's statement says no."""
        for backup, before in itertools.product((None, BACKUP), ("no text", "a late text", "a text in time",
                                                                 "a text in time, by a clock set back")):
            t, pages = self._campus_of_everything(backup)
            every = [page for page, _over in pages.values()]
            if before.startswith("a text in time"):
                self._texts(t, _Lines(lost=True))
            if before != "a text in time":
                self._overdue(every)
                self._listed(t, every)
            if before == "a late text":
                self._texts(t, _Lines(lost=True))
            if before.endswith("set back"):
                for page in every:
                    self._set("page_delivery_attempts", "created_at", 0, "page_id", page)
            for page, over in pages.values():
                if over is not None:
                    over(t, page)
            had, wire = {page: self._rows(page) for page in every}, _Lines()
            for _ in range(self.PASSES):
                self._texts(t, wire)
            for (matter, end), (page, over) in pages.items():
                with self.subTest(matter, end=end, backup=backup, before=before):
                    lines, rows = wire.asked.count(page), self._rows(page) - had[page]
                    self.assertEqual((lines, wire.pages().count(page)), (rows, rows), "lines and texts, for its rows")
                    # A page in time: the one second text. A late one: one text to the person on call and one to the
                    # bound backup (#502), each for the first or the second time; with none bound, one if it is seen
                    # to stand.
                    late = before != "a text in time"
                    each = 1 if not late else 2 if backup else int(matter in self.LATE_TOO)
                    self.assertEqual(had[page], {"no text": 0, "a late text": each}.get(before, 1))
                    if over is not None and (late or matter in ("the alarm, without its card",
                                                                "record_request_unanswered")):
                        self.assertEqual((lines, rows), (0, 0), "it is over")
                    else:
                        self.assertEqual(rows, each, "what is still owed")

    def test_2_a_page_whose_notice_is_over_opens_no_line(self):
        """RED before the cure. The lock outlasted the page's time; its text got no answer, or none was sent yet; then
        the notice was withdrawn. With no backup, with one, and with one whom the lock's own report names. The person on
        call is owed a text beside a bound backup (#502)."""
        for backup, named, tried in ((None, [], True), (BACKUP, [BACKUP], True), (BACKUP, [], True),
                                     (BACKUP, [], False), (BACKUP, [BACKUP], False), (None, [], False)):
            with self.subTest(backup=backup, named=named, tried=tried):
                t, _notice, card = self._waiting(backup)
                with self._somebody_holds(t, card, raising=named or None):
                    page, _contact = self._page(t)
                    self._time_is_up(t, page)
                    self.assertEqual([self._report(t, Wire()) for _ in range(2)][-1]["failed"],
                                     {"CardHeld": 2 if backup else 1})
                may_be_told = 2 if backup and not named else 1
                if tried:
                    self.assertEqual(self._pass(t, Wire(lost=True)), [page] * may_be_told)
                had, wire = self._tries(t, page), Wire()
                self.assertEqual([try_[1:3] for try_ in had], [(1, "unknown")] * may_be_told if tried else [])
                self._withdrawn(t, page)
                waiting_alarm.notice_not_sent(self._app_conn(t), tenant_id=t)
                self.assertEqual([self._pass(t, wire) for _ in range(4)], [[]] * 4)
                self.assertEqual((wire.opened, self._tries(t, page)), ([], had))
                self.assertEqual(self._by_hand(t, DESK), [] if backup and not named else [page])

    def test_3_the_notice_leaves_a_moment_before_the_text_about_it(self):
        """The lock ends, the beat sends the notice, and the same beat's last pass comes to the page: its clock still
        runs, for nobody has looked again. RED if only the clock is asked."""
        for backup, long in itertools.product((None, BACKUP), (False, True)):
            with self.subTest(backup=backup, outlasts_the_pages_time=long):
                t, _notice, card = self._waiting(backup)
                with self._somebody_holds(t, card):
                    page, _contact = self._page(t)
                    if long:
                        self._time_is_up(t, page)
                        self.assertEqual([self._report(t, Wire()) for _ in range(2)][-1]["failed"],
                                         {"CardHeld": 2 if backup else 1})
                wire = _Lines()
                worker._ENDED.add(t)      # as after any beat: the alarm's pages wait for the last pass
                for _ in range(3):
                    out = worker.beat(self._app_conn(t), tenant_id=t, adapter=wire, window_at=c4e.BUSINESS_HOURS,
                                      claimant="fictional-shield")
                    self.assertNotIn("page_delivery", out["errors"], out)
                self.assertEqual((wire.notices, wire.asked, self._tries(t, page)), (1, [], []))

    def test_4_the_notice_ends_while_the_line_is_being_opened(self):
        """RED if only the lists ask, and not the statement that writes the row, under the card's lock."""
        for tried in (False, True):
            with self.subTest(tried=tried):
                t, _notice, _card, page = self._written_under_a_lock()
                if tried:
                    self.assertEqual(self._pass(t, Wire(lost=True)), [page])
                had, wire = self._tries(t, page), Wire(during=lambda: self._withdrawn(t, page))
                self.assertEqual([self._pass(t, wire) for _ in range(3)], [[]] * 3)
                self.assertEqual((len(wire.opened), self._tries(t, page)), (1, had))

    def test_5_the_page_of_an_earlier_approval(self):
        """The notice was sent back and approved again a moment ago, and nobody has looked again: the old clock still
        runs. RED if any approval of the notice will do: a text about a stop that is over."""
        t, notice, _card, page = self._written_under_a_lock()
        with self._unguarded("notices"):   # `reassess_notice`'s own move
            self.owner.execute("UPDATE spine.notices SET state = 'pending_approval', approval_id = NULL "
                               "WHERE notice_id = %s", (notice,))
        self._approve(notice, t=t, minutes=0)
        wire = Wire()
        self.assertEqual((self._pass(t, wire), wire.opened, self._open(page)), ([], [], True))


class TheCost(_Shield):
    OURS = ("notices", "harm_risk_episodes")
    ALL = (*OURS, "cards", "reports")

    def test_the_card_of_the_page_is_found_by_its_keys(self):
        """The rows that a delivery pass, the list and an answer read, on a history and on four times that history, for
        a page without its card and one that names it. RED if one of them reads every notice, card or report. (The list
        and the answer ask for elevated reports first, whatever the page names: there only the two tables that lead to
        the card are counted.)"""
        t, _notice, card, page = self._written_under_a_lock()
        self.t = t
        _draft, old = self._drafted("urgent", t=t)     # the history's card, so that `card` has its one report
        self._shield(self.owner, t, card, [DESK])     # so that every question goes all the way
        named = self._seed_page_row(t, card_id=self._seed_card(t, shield_level="default"), contact_ref=PRIMARY,
                                    subject_kind="stopped_beat")
        self._time_is_up(t, page)
        conn = self._app_conn(t)

        def passes():
            return {name: self._read(conn, tables, ask) for name, tables, ask in (
                ("a pass", self.ALL, lambda: self._undone(conn, lambda: page_delivery._deliver_due(
                    conn, tenant_id=t, wire=Wire(), wire_name="fake_held"))),
                ("the escalation", self.ALL, lambda: self._undone(
                    conn, lambda: page_delivery.escalate_due(conn, tenant_id=t))),
                ("addressed", self.ALL, lambda: paging.page_addressed_to(
                    conn, tenant_id=t, page_id=page, seat=PRIMARY)),
                ("addressed, a named card", self.ALL, lambda: paging.page_addressed_to(
                    conn, tenant_id=t, page_id=named, seat=PRIMARY)),
                ("the list", self.OURS, lambda: open_dispatch(conn, tenant_id=t, reader_seat=PRIMARY)),
                ("the answer", self.OURS, lambda: self._undone(conn, lambda: paging.acknowledge_page(
                    conn, tenant_id=t, page_id=page, actor_ref=PRIMARY))))}

        self._cases(1000)
        self._history(1000, old)
        passes()
        before = passes()
        self._cases(3000)
        self._history(3000, old)
        passes()
        after = passes()
        print(f"\nrows read, 1,000 and 4,000 finished notices: {before} {after}", flush=True)
        self.assertEqual(before, after)
        self.assertTrue(all(0 < n <= 90 for n in after.values()), after)

    #: What leads from a page to its card, to that card's reports and to the end of what the page is about: each is
    #: read by its key, whatever the campus's age.
    KEYED = ("cards", "reports", "notices", "harm_risk_episodes", "delivery_projections", "approvals",
             "escalation_tasks", "restore_reach_tasks", "appeals", "emergency_handoffs")
    #: The lists start from these; a list may read one of them whole, as before, but not once for each page.
    LISTED = ("pages", "page_deliveries", "page_delivery_attempts", "oncall_roster")

    def test_the_card_is_found_by_its_keys_before_the_first_analyze_too(self):
        """Every statement that asks for a page's card, or whether a late page stands, on 1,000 and on 3,000 finished
        cases, with the tables never analyzed and analyzed, planned for its values and once for all values. RED before
        the cure: PostgreSQL joined the question with the campus, and every card with every report where it had no
        statistics."""
        t, _notice, card, page = self._written_under_a_lock()
        self.t = t
        _draft, old = self._drafted("urgent", t=t)
        self._shield(self.owner, t, card, [DESK])
        named_card = self._seed_card(t, implicated_refs=[DESK], shield_level="elevated")
        named = self._seed_page_row(t, card_id=named_card, contact_ref=PRIMARY, subject_kind="escalation_task",
                                    subject_id=self._seed_escalation_task(t, named_card))
        conn = self._app_conn(t)
        # A try with no answer, a page past its time, and one listed before its text: every list has its page.
        self.assertCountEqual(self._pass(t, Wire(lost=True)), [page, named])
        late = self._seed_page_row(t, card_id=named_card, contact_ref=PRIMARY, subject_kind="escalation_task",
                                   subject_id=self._seed_escalation_task(t, self._seed_card(t)), manual_required=True)
        self._time_is_up(t, page)
        self._seed_page_row(t, card_id=named_card, contact_ref=PRIMARY, subject_kind="escalation_task", overdue=True)
        # Held past their time and bound to the backup: a text to each of two people (#502), so the late round asks the
        # record for its order and for the telephones that just failed.
        with self._unguarded("pages", "page_deliveries"):
            for kind in ("escalation_task", "emergency_handoff"):
                self.owner.execute(
                    "INSERT INTO spine.page_deliveries (tenant_id, page_id, sealed_cascade, roster_revision, backup_slot, "
                    "  phase, escalated_at, manual_required_at, backup_deadline, ack_minutes, ack_policy_version) "
                    "SELECT tenant_id, %s, 'backup', max(revision), 'backup', 'manual_required', now(), now(), "
                    "  now() + interval '1 minute', 1, 1 "
                    "FROM spine.oncall_roster WHERE tenant_id = %s GROUP BY tenant_id",
                    (self._seed_page_row(t, card_id=named_card, contact_ref=PRIMARY, subject_kind=kind), t))
        acts = {
            "whom a new page names": lambda: paging._non_appeal_page_recipient(
                conn.cursor(), tenant_id=t, card_id=named_card, fallback=PRIMARY),
            "the seal": lambda: paging.sweep_stale_pages(conn, tenant_id=t),
            "a pass": lambda: page_delivery._deliver_due(conn, tenant_id=t, wire=Wire(), wire_name="fake_held"),
            "the escalation": lambda: page_delivery.escalate_due(conn, tenant_id=t),
            "the list": lambda: open_dispatch(conn, tenant_id=t, reader_seat=PRIMARY),
            "the manual list": lambda: self._by_hand(t, DESK)}
        for word, one in (("without its card", page), ("with its card", named)):
            acts |= {
                f"addressed, {word}": lambda one=one: paging.page_addressed_to(
                    conn, tenant_id=t, page_id=one, seat=PRIMARY),
                f"implicated, {word}": lambda one=one: paging.page_implicates_seat(
                    conn, tenant_id=t, page_id=one, seat=DESK),
                f"the answer, {word}": lambda one=one: paging.acknowledge_page(
                    conn, tenant_id=t, page_id=one, actor_ref=PRIMARY)}
        acts["the manual record"] = lambda: page_delivery.record_manual_fallback(
            conn, tenant_id=t, page_id=late, actor_ref=PRIMARY, outcome="attempted")
        for table in (*self.KEYED, *self.LISTED):
            self.owner.execute(f"ALTER TABLE spine.{table} SET (autovacuum_enabled = false)")
        # A thousand changes of duty. RED if the late round reads every try of the campus once for each of them.
        self.owner.execute(
            "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, seat_ref, endpoint, set_by) SELECT tenant_id, "
            "revision + n, slot, seat_ref, endpoint, set_by FROM spine.oncall_roster, generate_series(1, 1000) n "
            "WHERE tenant_id = %s", (t,))
        most = {}
        for finished, more in ((1000, 1000), (3000, 2000)):
            self._cases(more)
            self._history(more, old)
            self._tried()
            # What each of them holds, with the campuses of the tests before this one.
            whole = {table: self.owner.execute(f"SELECT count(*) FROM spine.{table}").fetchone()[0]
                     for table in self.LISTED}
            for analyzed in (False, True):
                self._know(analyzed)
                for generic, (name, act) in itertools.product((False, True), acts.items()):
                    for query, read in self._each(conn, lambda: self._undone(conn, act), generic):
                        case = f"{name}, finished={finished}, analyzed={analyzed}, generic={generic}: {query[:300]}"
                        keyed = sum(read.get(table, 0) for table in self.KEYED)
                        self.assertLessEqual(keyed, 60, f"{case}: {read}")
                        for table in self.LISTED:
                            self.assertLessEqual(read.get(table, 0), 3 * (whole[table] + 60), f"{case}: {read}")
                        if name not in ("a pass", "the escalation", "the list", "the manual list", "the seal"):
                            self.assertLessEqual(sum(read.values()), 90, f"{case}: {read}")
                        most[name] = max(most.get(name, 0), keyed)
        print(f"\nthe most rows that one statement read beyond the lists' own tables: {most}", flush=True)
        self.assertEqual({name for name, n in most.items() if n == 0}, set(), "an act asked nothing")

    def _tried(self):
        """Each finished page was on the manual list and has a try with no answer."""
        with self._unguarded("page_deliveries", "page_delivery_attempts"):
            self.owner.execute(
                "INSERT INTO spine.page_deliveries (tenant_id, page_id, sealed_cascade, phase, escalated_at, "
                "  manual_required_at) SELECT tenant_id, page_id, 'none_configured', 'manual_required', ack_deadline, "
                "  ack_deadline FROM spine.pages WHERE tenant_id = %s AND acked_at IS NOT NULL ON CONFLICT DO NOTHING",
                (self.t,))
            self.owner.execute(
                "INSERT INTO spine.page_delivery_attempts (tenant_id, attempt_id, page_id, slot, try_no, "
                "  roster_revision, client_ref, wire, state, created_at, observed_at) "
                "SELECT p.tenant_id, a, p.page_id, 'primary', 1, (SELECT max(revision) FROM spine.oncall_roster "
                "  WHERE tenant_id = p.tenant_id), a, 'fake_held', 'unknown', p.sent_at, p.sent_at "
                "FROM (SELECT *, gen_random_uuid() AS a FROM spine.pages) p WHERE p.tenant_id = %s "
                "  AND p.acked_at IS NOT NULL ON CONFLICT DO NOTHING", (self.t,))

    def _know(self, analyzed):
        """What PostgreSQL knows of the tables: all, or what it knows of a table that was never analyzed."""
        for table in (*self.KEYED, *self.LISTED):
            if analyzed:
                self.owner.execute(f"VACUUM ANALYZE spine.{table}")
            else:
                self.owner.execute("DELETE FROM pg_statistic WHERE starelid = %s::regclass", (f"spine.{table}",))
                self.owner.execute("SELECT pg_clear_relation_stats('spine', %s)", (table,))

    def _each(self, conn, act, generic):
        """[(statement, {table: the rows it read})] of all that `act` asks of the campus. Not counted: the lock on the
        reports of a card that the page names, whose words are older than this alarm."""
        real, seen = psycopg.Cursor.execute, []

        def nodes(node):
            yield node
            for one in node.get("Plans", ()):
                yield from nodes(one)

        def explained(cur, query, params):
            how = "EXPLAIN (ANALYZE, FORMAT JSON) "
            if not generic:
                real(cur, how + query, params)
                return cur.fetchone()[0][0]["Plan"]
            names = re.findall(r"(?<!%)%(?:\((\w+)\))?s", query)
            order = list(dict.fromkeys(names)) if names and names[0] else range(len(names))
            values, places = [params[one] for one in order], itertools.count(1)
            text = re.sub(r"(?<!%)%(?:\((\w+)\))?s", lambda m: "$" + str(
                order.index(m[1]) + 1 if m[1] else next(places)), query).replace("%%", "%")
            known = Transformer(cur.connection)
            known.dump_sequence(values, [PyFormat.AUTO] * len(values))
            kinds = [real(cur, "SELECT format_type(%s, NULL)", (oid,)).fetchone()[0] if oid else "unknown"
                     for oid in known.types or ()]
            real(cur, "SET LOCAL plan_cache_mode = 'force_generic_plan'")
            real(cur, "PREPARE one" + (f" ({', '.join(kinds)})" if kinds else "") + " AS " + text)
            real(cur, psycopg.sql.SQL(how + "EXECUTE one") + (psycopg.sql.SQL("({})").format(
                psycopg.sql.SQL(", ").join(map(psycopg.sql.Literal, values))) if values else psycopg.sql.SQL("")))
            plan = cur.fetchone()[0][0]["Plan"]
            real(cur, "DEALLOCATE one")
            return plan

        def execute(cur, query, params=None, **kw):
            if (isinstance(query, str) and "spine." in query and "current_tenant" not in query
                    and query.startswith(("SELECT", "INSERT", "UPDATE", "WITH", "\n"))
                    and not (query.startswith("SELECT 1 FROM spine.reports") and "FOR SHARE" in query)):
                with cur.connection.transaction(force_rollback=True):
                    read = {}
                    for node in nodes(explained(cur.connection.cursor(), query, params)):
                        if "Relation Name" in node and node["Actual Loops"]:
                            read[node["Relation Name"]] = read.get(node["Relation Name"], 0) + round(
                                node["Actual Loops"] * (node["Actual Rows"] + node.get("Rows Removed by Filter", 0)
                                                        + node.get("Rows Removed by Index Recheck", 0)))
                    seen.append((" ".join(query.split()), read))
            return real(cur, query, params, **kw)

        with mock.patch.object(psycopg.Cursor, "execute", execute):
            act()
        return seen

    def _cases(self, n):
        """`n` ordinary cards, each with its report."""
        self.owner.execute(
            "WITH c AS (INSERT INTO spine.cards (tenant_id, base) SELECT %(t)s, 'received' FROM generate_series(1, %(n)s) "
            "  RETURNING card_id) "
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, verification_tier, content_text, provenance, "
            "  intake_priority) SELECT %(t)s, card_id, 'member_web', 'unverified', 'Fictional: the hall is dark.', '{}', "
            "  'normal' FROM c", {"t": self.t, "n": n})
        self.owner.execute("VACUUM ANALYZE spine.cards")     # `_history` does it for the others

    def _undone(self, conn, act):
        with conn.transaction(force_rollback=True):
            act()

    def _read(self, conn, tables, act):
        real, seen = psycopg.Cursor.execute, []

        def rows(node):
            own = node["Actual Loops"] * (
                node["Actual Rows"] + node.get("Rows Removed by Filter", 0) + node.get("Rows Removed by Index Recheck", 0)
            ) if node.get("Relation Name") in tables else 0
            return own + sum(rows(n) for n in node.get("Plans", ()))

        def execute(cur, query, params=None, **kw):
            if any("spine." + table in query for table in tables) and not query.startswith("LOCK"):
                with cur.connection.transaction(force_rollback=True):
                    probe = cur.connection.cursor()
                    real(probe, "EXPLAIN (ANALYZE, FORMAT JSON) " + query, params)
                    seen.append(rows(probe.fetchone()[0][0]["Plan"]))
            return real(cur, query, params, **kw)

        with mock.patch.object(psycopg.Cursor, "execute", execute):
            act()
        return sum(seen)


if __name__ == "__main__":
    unittest.main()
