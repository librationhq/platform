"""An emergency whose page can reach nobody is shown on the console.

A campus with no on-call contact owes the page and can send none; if no named
human has claimed the handoff either, only the four-hour clock on a waiting
card would tell anybody, and not that it is an emergency handoff. The stale
clock opens one `handoff_unpaged` task for it, once the handoff's own clock
has run out, and every page and task that goes out without it still does.

Every beat is `worker.beat` on a `spine_app` connection, and every human act is
a console route served as `spine_app`, but for the one confirmation held
uncommitted, which calls the route's own function. The owner's connection
writes fixtures and reads. All data is fictional.
"""
from __future__ import annotations

import importlib
import os
import pathlib
import sys
import unittest
from unittest import mock
from uuid import uuid4

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import escalation, worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import governed_handoff_common as gh  # noqa: E402
from packages.spine.tests import test_fold_seals_what_is_due as due  # noqa: E402
from packages.spine.triage import release  # noqa: E402

KIND = "handoff_unpaged"
CLAIMED = "handoff_unconfirmed"  # the clock on a claimer who falls silent


class AnEmergencyNobodyCanBePagedForPgTest(unittest.TestCase):
    _q = due.FoldSealsWhatIsDue._q
    _report = due.FoldSealsWhatIsDue._emergency_report
    _render_at = due.FoldSealsWhatIsDue._render_ahead

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)
        self.tid = db_util.TENANT
        self.dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        env = mock.patch.dict(os.environ, SPINE_DATABASE_URL=self.dsn)
        env.start()
        self.addCleanup(env.stop)
        self.app = self._worker()
        self.assertEqual(self.app.execute("SELECT current_user").fetchone()[0], "spine_app")

    # ── helpers ───────────────────────────────────────────────────────────
    def _worker(self):
        conn = psycopg.connect(self.dsn, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (self.tid,))
        return conn

    def _beat(self, conn=None, **kw):
        out = worker.beat(conn or self.app, tenant_id=self.tid, adapter=None,
                          claimant="fictional-untold-worker", **kw)
        self.assertEqual(out["errors"], {}, out["errors"])
        return out

    def _rendered_ago(self, seconds):
        """A web emergency whose page confirmed the guidance `seconds` ago."""
        mine = self._report()
        self._render_at(mine["report_id"], mine["card_id"], -seconds)
        return mine["card_id"]

    def _manual(self):
        """The same after two beats: overdue, and a human's to take."""
        card = self._rendered_ago(90)
        for _ in range(2):
            self._beat()
        self.assertEqual(self._marked(card), ("manual_required", "unconfigured_contact", None))
        return card

    def _night_beat(self):
        """After hours, when the page lane reads the open tasks."""
        self._beat(window_at=lambda _now: "after_hours")

    def _cadence_over(self):
        return mock.patch.object(escalation, "HANDOFF_MINUTES_PER_CONTACT", 0)

    def _on_call(self):
        self._q("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) VALUES (%s, %s)",
                self.tid, "fictional-on-call")

    def _tasks(self, card):
        return self._q("SELECT task_id::text, kind, resolved_at IS NULL FROM spine.escalation_tasks "
                       "WHERE tenant_id = %s AND card_id = %s ORDER BY opened_at", self.tid, card)

    def _kinds(self, card):
        return [kind for _task, kind, _open in self._tasks(card)]

    def _seals(self, card):
        return [payload for (payload,) in self._q(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'report.stale_escalated' ORDER BY staging_seq", self.tid, card)]

    def _marked(self, card):
        return self._q("SELECT phase, page_status, page_id FROM spine.emergency_handoffs "
                       "WHERE tenant_id = %s AND card_id = %s", self.tid, card)[0]

    def _paged(self, card):
        return [p for p in gh.cutc_pages(self) if p["card_id"] == card]

    def _pages(self, card):
        """Every page about this card, of any subject."""
        return [kind for (kind,) in self._q(
            "SELECT subject_kind FROM spine.pages WHERE tenant_id = %s AND card_id = %s "
            "ORDER BY sent_at", self.tid, card)]

    def _answer(self, task):
        answer = self.client.post(f"/api/console/stale/{task}/resolve",
                                  json={"reason": "Fictional: walked over and spoke with them."})
        self.assertEqual(answer.status_code, 200, answer.text)

    def _claim(self, card):
        episode = gh.cutc_episode(self, card)["episode_id"]
        answer = self.client.post(f"/api/console/emergency-handoffs/{episode}/claim", json={
            "request_id": str(uuid4()), "reason": "Fictional named human takes this one."})
        self.assertEqual(answer.status_code, 200, answer.text)

    def _confirm(self, card):
        answer = self.client.post(f"/api/console/cards/{card}/handoff-confirmed", json=gh.CUTC_CONFIRM)
        self.assertEqual(answer.status_code, 200, answer.text)

    # ── tests ─────────────────────────────────────────────────────────────
    def test_an_overdue_emergency_nobody_can_be_paged_for_opens_one_task_once(self):
        """Ninety seconds after the guidance, past the callback's 60 seconds
        and short of the two-minute cadence, the first beat finds it waiting
        and the console says so in that same beat. An ordinary seat reads and
        answers it, and neither later beats nor a contact saved afterwards
        opens a second one."""
        card = self._rendered_ago(90)
        out = self._beat()
        self.assertEqual(self._marked(card), ("waiting_proof", "unconfigured_contact", None))
        self.assertEqual(self._kinds(card), [KIND], "nobody was told, and no screen says so")
        self.assertEqual(out["stale"]["handoff_tasks"], 1)
        episode = gh.cutc_episode(self, card)
        [seal] = self._seals(card)
        self.assertEqual({k: seal[k] for k in ("kind", "episode_id", "handoff_from", "deadline")}, {
            "kind": KIND, "episode_id": episode["episode_id"],
            "handoff_from": self._iso(episode["origin_at"]),
            "deadline": self._iso(episode["first_due_at"])})
        self.assertEqual(self._paged(card), [], "a page was invented")

        self._beat()
        self.assertEqual(self._marked(card)[:2], ("manual_required", "unconfigured_contact"))
        self.assertEqual(self._kinds(card), [KIND], "told twice")

        gh.handoff_login(self)
        listed = self.client.get("/api/console/stale")
        self.assertEqual(listed.status_code, 200, listed.text)
        [row] = [r for r in listed.json()["tasks"] if r["card_id"] == card]
        self.assertEqual(set(row), {"task_id", "card_id", "kind", "opened_at", "age_minutes"})
        self._answer(row["task_id"])
        self._beat()
        self.assertEqual([(k, o) for _t, k, o in self._tasks(card)], [(KIND, False)],
                         "a named human's answer was undone by the next beat")

        self._on_call()
        self._beat()
        self.assertEqual(len(self._paged(card)), 1, "a contact saved later was not paged")
        self.assertEqual(self._kinds(card), [KIND])

    def _iso(self, value):
        """A row's own timestamp as the seal writes it."""
        return self._q("SELECT %s::timestamptz", value)[0][0].isoformat()

    def test_with_an_on_call_contact_it_is_a_page_and_no_task(self):
        """The control, the same on the code before."""
        self._on_call()
        card = self._rendered_ago(90)
        for _ in range(2):
            self._beat()
        self.assertEqual(len(self._paged(card)), 1)
        self.assertEqual(self._tasks(card), [])

    def test_no_task_before_the_handoffs_own_clock_has_run_out(self):
        """A manual handoff owes its page at once, but the task's words say a
        clock ran out. A callback has 60 seconds; a card with no callback has
        two minutes from its discovery."""
        fresh = self._report()
        rendered = self.client.post(f"/api/reports/{fresh['report_id']}/deflection-rendered",
                                    json={"render_token": fresh["render_token"]})
        self.assertEqual(rendered.status_code, 200, rendered.text)
        silent = self._report()["card_id"]
        self._q("UPDATE spine.cards SET created_at = now() - interval '3 minutes' "
                "WHERE tenant_id = %s AND card_id = %s", self.tid, silent)
        for _ in range(2):
            self._beat()
        for card in (fresh["card_id"], silent):
            self.assertEqual(self._marked(card), ("manual_required", "unconfigured_contact", None))
        self.assertIs(self._q("SELECT bool_and(coalesce(first_due_at, origin_at + interval '2 minutes') "
                              "> clock_timestamp()) FROM spine.emergency_handoffs WHERE tenant_id = %s",
                              self.tid)[0][0], True, "FIXTURE: two beats took longer than the clock")
        self.assertEqual((self._tasks(fresh["card_id"]), self._tasks(silent)), ([], []))
        with self._cadence_over():
            self._beat()
        self.assertEqual(self._kinds(silent), [KIND], "a card with no callback never comes due")

    def test_a_callback_dated_ahead_of_the_clock_does_not_postpone_the_task(self):
        """Her callback is dated ten minutes ahead, so its own deadline is
        eleven minutes away: the clock runs from the discovery instead."""
        card = self._rendered_ago(-600)
        for _ in range(2):
            self._beat()
        self.assertEqual(self._marked(card), ("manual_required", "unconfigured_contact", None))
        self.assertEqual(self._tasks(card), [])
        with self._cadence_over():
            self._beat()
        self.assertEqual(self._kinds(card), [KIND])

    def test_a_human_who_acts_while_the_clock_is_reading_gets_no_late_task(self):
        """The clock has read three overdue handoffs when a seat claims one
        and confirms another. Only the third is untold when its task opens."""
        claimed, confirmed, untold = (self._rendered_ago(90) for _ in range(3))
        gh.handoff_login(self)
        self._between_the_read_and_the_task(
            lambda: (self._claim(claimed), self._confirm(confirmed)), 3)
        self._beat()
        self.assertEqual((self._kinds(claimed), self._kinds(confirmed), self._kinds(untold)),
                         ([], [], [KIND]))

    def test_a_contact_saved_while_the_clock_is_reading_means_a_page_and_no_task(self):
        card = self._rendered_ago(90)
        self._between_the_read_and_the_task(self._on_call, 1)
        self._beat()
        self.assertEqual(self._tasks(card), [])
        self.assertEqual(len(self._paged(card)), 1)

    def test_found_while_the_clock_ran_ahead_she_is_still_shown_after_it_steps_back(self):
        """Her page never confirmed the guidance. The database clock runs ten
        minutes ahead when a beat finds her, then steps back. The cadence is
        set to nothing, so every real minute of waiting is already over."""
        self.addCleanup(db_util.reset_clock, self.conn, self.app)
        db_util.step_clock(600, self.conn, self.app)
        card = self._report()["card_id"]
        self._q("UPDATE spine.cards SET created_at = now() - interval '3 minutes' "
                "WHERE tenant_id = %s AND card_id = %s", self.tid, card)
        self._beat()
        self.assertEqual(self._marked(card), ("manual_required", "unconfigured_contact", None))
        self.assertEqual(self._tasks(card), [])
        db_util.step_clock(-600, self.conn, self.app)
        self.assertIs(self._q("SELECT origin_at > clock_timestamp() + interval '5 minutes' FROM "
                              "spine.emergency_handoffs WHERE tenant_id = %s AND card_id = %s",
                              self.tid, card)[0][0], True, "FIXTURE: she was not found ahead of the clock")
        with self._cadence_over():
            for _ in range(2):
                self._beat()
        self.assertEqual(self._kinds(card), [KIND],
                         "no page, no task: she is silent until the clock is back where it was")

    def test_a_card_somebody_holds_is_left_to_the_next_beat(self):
        """A confirmation is written but not committed when the clock reads
        again. The clock must neither open a task nor wait: this beat's pages
        come after it."""
        card = self._rendered_ago(90)
        other = psycopg.connect(db_util.DSN)
        self.addCleanup(other.close)
        self.app.execute("SET lock_timeout = '5s'")  # a clock that waits is an error, not a hang

        def confirm_uncommitted():
            other.execute("SELECT set_config('app.tenant_id', %s, false)", (self.tid,))
            release.confirm_handoff(other, tenant_id=self.tid, card_id=card, actor_ref="dean-rivera",
                                    reason=gh.CUTC_CONFIRM["reason"])
        real = worker.sweep_stale

        def then_commit(*args, **kwargs):
            try:
                return real(*args, **kwargs)
            finally:
                other.commit()
        with mock.patch.object(worker, "sweep_stale", then_commit):
            self._between_the_read_and_the_task(confirm_uncommitted, 1)
        self._beat()
        self.assertEqual(self._tasks(card), [])

    def test_an_answered_task_of_another_kind_does_not_silence_the_emergency(self):
        """Nobody moved her card for five hours, a seat answered that clock,
        and her handoff comes due only afterwards."""
        card = self._report()["card_id"]
        self._q("UPDATE spine.cards SET created_at = now() - interval '5 hours' "
                "WHERE tenant_id = %s AND card_id = %s", self.tid, card)
        self._beat()
        [(task, kind, _open)] = self._tasks(card)
        self.assertTrue(kind.startswith("card_waiting_"), kind)
        gh.handoff_login(self)
        self._answer(task)
        with self._cadence_over():
            self._beat()
        self.assertIn(KIND, self._kinds(card), "another clock's answered task hid the emergency")

    def test_a_handoff_that_missed_its_confirmation_gets_no_task(self):
        """DIRECT FIXTURE: the handoff is written just after her card's
        confirmation, as the worker once could. It reads unconfirmed for good,
        but the hold is over, so there is nothing left to tell."""
        card = self._rendered_ago(90)
        gh.handoff_login(self)
        self._confirm(card)
        self.app.execute("INSERT INTO spine.emergency_handoffs (tenant_id, card_id) VALUES (%s, %s)",
                         (self.tid, card))
        self._beat()
        self.assertEqual(self._marked(card)[1:], ("unconfigured_contact", None),
                         "FIXTURE: the handoff owes no page")
        self.assertNotEqual(self._marked(card)[0], "human_confirmed", "FIXTURE: the phase alone would do")
        self.assertEqual(self._tasks(card), [])

    def test_a_claimer_who_falls_silent_at_night_is_still_paged_for(self):
        """The campus saves its first contact while her task is open: she is
        paged for once. A colleague then claims her and falls silent, and the
        clock on the claim pages again. The open task adds no page. The same
        on the code before."""
        card = self._manual()
        self._on_call()
        self._night_beat()
        self.assertEqual(self._pages(card), ["emergency_handoff"])
        gh.handoff_login(self)
        self._claim(card)
        with self._cadence_over():
            for _ in range(2):
                self._night_beat()
        self.assertEqual(self._pages(card), ["emergency_handoff", "escalation_task"],
                         "her claimer fell silent and nobody was paged")

    def test_a_claimers_silence_is_recorded_and_its_answer_stands(self):
        """The same silence with nobody on call: the clock on the claim opens
        its own task and seals it, and the answer to it is not undone. The
        same on the code before."""
        card = self._manual()
        gh.handoff_login(self)
        self._claim(card)
        with self._cadence_over():
            self._beat()
            self.assertEqual(len([seal for seal in self._seals(card) if "cadence_from" in seal]), 1,
                             "nothing says that her claimer fell silent")
            [task] = [task for task, kind, is_open in self._tasks(card) if kind == CLAIMED and is_open]
            self._answer(task)
            self._beat()
        self.assertEqual([is_open for _task, kind, is_open in self._tasks(card) if kind == CLAIMED], [False])

    def test_an_emergency_already_confirmed_is_not_paged_for_its_open_task(self):
        """The same on the code before, where she has no task."""
        card = self._manual()
        gh.handoff_login(self)
        self._confirm(card)
        self._on_call()
        self._night_beat()
        self.assertEqual(self._pages(card), [])

    def test_a_standing_owner_who_did_nothing_does_not_hide_her(self):
        """A standing authority writes its owner on the handoff: no claim."""
        gh.cutc_ratify(self)
        card = self._rendered_ago(90)
        gh.handoff_fold(self)
        self._beat()
        self.assertIsNotNone(gh.cutc_episode(self, card)["owner_operator_id"], "FIXTURE: no owner")
        self.assertEqual(self._kinds(card), [KIND])

    def test_two_workers_open_one_task(self):
        """A second worker's whole beat lands between the first one's read
        and its task."""
        card = self._rendered_ago(90)
        second = self._worker()
        self._between_the_read_and_the_task(lambda: self._beat(second), 1)
        self.assertEqual((self._kinds(card), len(self._seals(card))), ([KIND], 1))

    def _between_the_read_and_the_task(self, act, expected):
        """One beat, with `act` done just after its clock's first read."""
        real, reads = escalation._untold_handoffs, []

        def read(*args, **kwargs):
            rows = real(*args, **kwargs)
            reads.append(len(rows))
            if len(reads) == 1:
                act()
            return rows
        with mock.patch.object(escalation, "_untold_handoffs", read):
            self._beat()
        self.assertEqual(reads[0], expected, "FIXTURE: the clock did not read every overdue handoff")


if __name__ == "__main__":
    unittest.main()
