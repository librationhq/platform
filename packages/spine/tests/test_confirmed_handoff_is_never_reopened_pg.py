"""A handoff a person has confirmed is never written again as unconfirmed (#1845).

The worker lists cards with a live emergency hold, then writes each handoff in
its own transaction. A seat may confirm in between. PostgreSQL required; all
data is fictional. Each test names the one-line change that must turn it red.
"""
from __future__ import annotations

import importlib
import threading
import time
import unittest
from unittest import mock

from packages.spine import worker
from packages.spine.tests import db_util
from packages.spine.tests import governed_handoff_common as gh
from packages.spine.tests.governed_handoff_races_common import cutc_app
from packages.spine.triage import handoff
from packages.spine.triage.release import confirm_handoff

BOUND = 30


class _Undo(Exception):
    """The confirmation's transaction is rolled back."""


class ConfirmedHandoffIsNeverReopenedPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)
        gh.handoff_login(self)
        self.tid = db_util.TENANT

    def _app(self):
        conn = cutc_app(self.tid)
        self.addCleanup(conn.close)
        return conn

    def _beat(self, fake=None, conn=None):
        out = worker.beat(conn or self._app(), tenant_id=self.tid, adapter=fake,
                          claimant="fictional-confirmed-worker")
        return gh.cutc_organ(out)

    def _oncall(self):
        self.conn.execute("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) VALUES (%s, %s)",
                          (self.tid, "fictional-on-call"))

    def _confirm(self, card):
        done = self.client.post(f"/api/console/cards/{card}/handoff-confirmed", json=gh.CUTC_CONFIRM)
        self.assertEqual(done.status_code, 200, done.text)

    def _phase(self, card):
        found = gh.cutc_episode(self, card)
        return found and found["phase"]

    def _paged(self, card):
        return sum(p["card_id"] == card for p in gh.cutc_pages(self))

    def _wait_blocked(self, waiter, blocker):
        """True once the server shows `waiter` waiting on `blocker`'s lock."""
        deadline = time.monotonic() + BOUND
        while time.monotonic() < deadline:
            if self.conn.execute("SELECT %s = ANY(pg_blocking_pids(%s))",
                                 (blocker.info.backend_pid, waiter.info.backend_pid)).fetchone()[0]:
                return True
            time.sleep(0.02)
        return False

    def _thread(self, act):
        box = {}

        def run():
            try:
                box["out"] = act()
            except Exception as exc:  # noqa: BLE001 — the test asserts on it
                box["raised"] = f"{type(exc).__name__}: {exc}"
        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        return thread, box

    def _beat_behind_a_confirmation(self, card, *, undo):
        """One beat whose discovery waits for a confirmation still in flight,
        which then commits or rolls back. Only the organ's 250 ms lock wait is
        widened, so that a slow machine cannot turn the wait into a timeout."""
        real = handoff._pre

        def patient(cur, tenant_id):
            real(cur, tenant_id)
            cur.execute("SET LOCAL lock_timeout = '30s'")
            cur.execute("SET LOCAL statement_timeout = '60s'")
        seat, organ = self._app(), self._app()
        with mock.patch.object(handoff, "_pre", patient):
            try:
                with seat.transaction():
                    confirm_handoff(seat, tenant_id=self.tid, card_id=card, actor_ref="dean-rivera",
                                    reason=gh.CUTC_CONFIRM["reason"])
                    thread, box = self._thread(lambda: self._beat(conn=organ))
                    waited = self._wait_blocked(organ, seat)
                    if undo:
                        raise _Undo
            except _Undo:
                pass
            thread.join(BOUND)
        self.assertFalse(thread.is_alive(), "bound reached: the beat did not end")
        self.assertTrue(waited, "FIXTURE: the discovery never waited on the confirmation")
        self.assertNotIn("raised", box)
        return box["out"]

    def test_a_confirmation_between_the_listing_and_the_write_leaves_no_handoff_and_no_page(self):
        """RED when: `_discover`'s statement loses its `c.overlay IN (...)` clause."""
        self._oncall()
        _, card = gh.cutc_card(self)
        real, found = handoff._discover, []

        def confirmed_first(conn, tenant, picked, out):
            if picked == card and not found:
                found.append(picked)
                self._confirm(card)
            return real(conn, tenant, picked, out)
        with mock.patch.object(handoff, "_discover", confirmed_first):
            organs = [self._beat(), self._beat()]
        self.assertEqual(found, [card], "FIXTURE: the organ did not list the card")
        self.assertEqual((gh.cutc_episodes(self), self._paged(card)), (0, 0), organs)
        self.assertEqual([(o["discovered"], o["failures"]) for o in organs], [(0, [])] * 2)

    def test_a_confirmation_in_flight_that_commits_leaves_no_handoff_and_no_page(self):
        """RED when: `FOR UPDATE` is deleted from `_discover`'s statement. The
        hold is then read before the wait, and the guard's own lock comes after."""
        self._oncall()
        _, card = gh.cutc_card(self)
        organ = self._beat_behind_a_confirmation(card, undo=False)
        self.assertEqual((gh.cutc_episodes(self), self._paged(card)), (0, 0), organ)
        self.assertEqual((organ["discovered"], organ["contention"], organ["failures"]), (0, 0, []))

    def test_a_confirmation_in_flight_that_is_rolled_back_silences_nothing(self):
        """RED when: `FOR UPDATE` in `_discover` becomes `FOR UPDATE SKIP LOCKED`
        (the card is passed over instead of waited for)."""
        self._oncall()
        _, card = gh.cutc_card(self)
        organ = self._beat_behind_a_confirmation(card, undo=True)
        self.assertEqual((organ["discovered"], self._phase(card), self._paged(card)),
                         (1, "manual_required", 1), organ)

    def test_a_confirmation_that_waits_on_the_discovery_closes_its_handoff(self):
        """RED when: 'contact_attempted' is dropped from `_discover`'s list of
        live holds; or, in the store, when `eh_existing_fact_mirror` no longer
        moves the episode to `human_confirmed`. Green before the fix too."""
        self._oncall()
        _, card = gh.cutc_card(self)
        organ, seat, out = self._app(), self._app(), {"discovered": 0}
        with organ.transaction():
            handoff._discover(organ, self.tid, card, out)
            thread, box = self._thread(lambda: confirm_handoff(
                seat, tenant_id=self.tid, card_id=card, actor_ref="dean-rivera",
                reason=gh.CUTC_CONFIRM["reason"]))
            waited = self._wait_blocked(seat, organ)
        thread.join(BOUND)
        self.assertFalse(thread.is_alive(), "bound reached: the confirmation did not end")
        self.assertTrue(waited, "FIXTURE: the confirmation never waited on the discovery")
        self.assertEqual((out["discovered"], box), (1, {"out": None}))
        self.assertEqual(gh.cutc_operations(self, card), ["discovered", "human_confirmed"])
        self._beat()
        self.assertEqual((self._phase(card), self._paged(card)), ("human_confirmed", 0))


if __name__ == "__main__":
    unittest.main()
