"""THE SHIELD OF A PAGE THAT HAD TO LEAVE ITS CARD OUT.

The alarm for an approved notice that is not sent (`waiting_alarm.py`) names the notice's card in its page. When
somebody holds that card, the page is written without it: a page that names less, rather than none. The card may carry
an elevated report, or get one a moment later, from the very transaction that holds it. Whoever that report implicates
is never texted about the page, does not see it and cannot answer it, in either order (W6-3).

Live PostgreSQL 18 under `spine_app`. Whoever holds the card is a second connection with an open transaction. Notices
are drafted and approved by the product's own acts. Fictional data only.
"""
from __future__ import annotations

import contextlib
import itertools
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import page_delivery, paging, waiting_alarm  # noqa: E402
from packages.spine.console.dispatch_read import open_dispatch  # noqa: E402
from packages.spine.notify import lifecycle  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_held_page_still_rings_pg as held  # noqa: E402
from packages.spine.tests import test_wave_c4e_paging_w6_3_pg as c4e  # noqa: E402
from packages.spine.tests import test_waiting_alarm_pg as alarm  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver  # noqa: E402

PRIMARY, BACKUP, DESK, Wire = held.PRIMARY, held.BACKUP, held.DESK, held.Wire
EP_PRIMARY, EP_BACKUP = held.EP_PRIMARY, held.EP_BACKUP


class _Shield(held._Held):
    _A = alarm.WaitingAlarm       # its helpers, not its tests
    _drafted, _approve, _approved, _worker = _A._drafted, _A._approve, _A._approved, _A._worker
    _set, _unguarded, _history = _A._set, _A._unguarded, _A._history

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

    def _waiting(self, backup=BACKUP):
        """(campus, notice, its card): approved six minutes ago, and nobody sends it."""
        t = self._new_campus(backup)
        self.owner.execute("INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                           "VALUES (%s, %s, %s, '{\"source\":\"synthetic fixture\",\"ingestion_run\":\"wa\"}')",
                           (t, alarm.RELEASE, self.ontology))
        seed_approver(self.owner, t, alarm.SEAT)
        return (t, *self._approved(t=t))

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
        t, _notice, card = self._waiting()
        wire = Wire()
        with self._somebody_holds(t, card):
            page, _contact = self._page(t)
            self._time_is_up(t, page)
            out = self._report(t, wire)
            self.assertEqual((out["escalated"], out["failed"], wire.pages()), (1, {"CardHeld": 1}, []))
        self.assertEqual((self._pass(t, wire), wire.numbers()), ([page], [EP_BACKUP]))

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

    def test_2c_a_bound_backup_who_may_be_told_is_texted_alone(self):
        """One worker has asked for bound backups; another binds one; the first goes on to the first texts. RED if any
        bound backup lets the person on call be texted: two telephones ring for one late page."""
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
        self.assertEqual((once, wire.numbers()), ([], []))
        self.assertEqual([self._pass(t, wire) for _ in range(3)], [[page], [], []])
        self.assertEqual(wire.numbers(), [EP_BACKUP])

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
