"""THE ATTACK ON THE FOLD THAT SEALS ONLY WHAT IS DUE (issue #482, slice W;
pull request #893), round two, by a reviewer who built none of the change.
(Round one's module, `test_fold_seals_what_is_due_attack_r1.py`, is this
reviewer's own work and is not judged here.)

Round two attacks decision A: a callback dated ahead of the database's clock
is handed to the on-call (`manual_required / clock_uncertain`) by the
handoff organ's pass 1e (`triage/handoff.py`, `_AHEAD`, `_ahead`) and the
migration that widens 0127's `eh_episode_guard` by one condition.

Each witness drives the product's own entries: her report and her render
through her door (or, where her render must carry a moment a clock that ran
ahead gave it, the route's own writes by the owner, the change's own
fixture), the console's routes in a signed-in fictional seat's session, and
the worker's beat or its handoff organ with the governed handoff's own fake
seam. A state is held by a named event on an injected cursor, never by the
machine's speed.

  G2  the widened guard still refuses `clock_uncertain` for a callback that
      only waits for its fold, its origin in the past (passing; the
      property no witness of the change holds).
  C1  a seat claims her episode while her callback is ahead: the next beat
      hands it to the on-call, once, and the claiming seat stays its owner.
  C2  a seat confirms her handoff while her callback is ahead: nothing moves
      it and no page is written.
  C3  the organ dies after the move and before its page: the next beat pages
      exactly once.
  C4  no on-call contact, then one is configured: the next beat pages.
  C5  a seat confirms her handoff between pass 1e's nomination and its
      write: the pass writes nothing and records no refusal.
  F1  D7 run under a product whose pass 1e moves nothing (decision A
      absent): its failure must name the product, never "fixture".
  F2  D6 run under a product whose pass 1e moves in the beat that
      discovered her episode: its failure must name the product, never
      "fixture".

Every identity, campus, seat and endpoint is fictional (`example.edu`,
`555-01xx`, the fictional campus registry's seats).
"""
import importlib
import threading
import unittest
from unittest import mock
from uuid import uuid4

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests import test_fold_seals_what_is_due as due
from packages.spine.tests import test_governed_handoff as gh

#: How long any one step may take before the test calls the fixture broken.
BOUND = 60
#: Her callback's lead in C1-C5: ten minutes, so no step here outlasts it.
AHEAD = 600
_MOVE = "UPDATE spine.emergency_handoffs SET phase='manual_required'"
_D6 = ("packages.spine.tests.test_fold_seals_what_is_due.FoldSealsWhatIsDue."
       "test_D6_a_callback_ahead_by_less_than_one_beat_is_never_manual")
_D7 = ("packages.spine.tests.test_fold_seals_what_is_due.FoldSealsWhatIsDue."
       "test_D7_once_the_clock_passes_her_callback_seals_and_the_human_keeps_it")


def _handoff():
    return importlib.import_module("packages.spine.triage.handoff")


class DecisionA(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    # the change's own fixtures and reads, borrowed unchanged
    _q = due.FoldSealsWhatIsDue._q
    _emergency_report = due.FoldSealsWhatIsDue._emergency_report
    _render_ahead = due.FoldSealsWhatIsDue._render_ahead
    _campus_with_her_callback_ahead = (
        due.FoldSealsWhatIsDue._campus_with_her_callback_ahead)
    _state = due.FoldSealsWhatIsDue._state

    def _beat(self, fake, name):
        return gh.cutc_beat(self, fake, f"fictional-due-r2-{name}")

    def _seam_connection(self, cursor):
        conn = psycopg.connect(db_util.DSN, autocommit=True, cursor_factory=cursor)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (db_util.TENANT,))
        return conn

    # ── G2 ────────────────────────────────────────────────────────────────
    def test_G2_the_guard_refuses_clock_uncertain_for_a_callback_that_only_waits_for_its_fold(self):  # noqa: E501
        """The campus's authority ratified and sealed; her report and her
        render through her door, not yet folded; her episode discovered by
        the application's role (`SET LOCAL ROLE spine_app`): it waits for
        its fold, its callback-stage origin in the past. PROPERTY: the
        guard the migration widened admits `manual_required /
        clock_uncertain` only while the origin is ahead of the clock, so a
        callback that only waits for its fold (the window case this slice
        cures) is refused that move by any writer, the application's role
        included."""
        gh.cutc_ratify(self)
        _report, card = gh.handoff_web(self)
        with self.conn.transaction():
            self.conn.execute("SET LOCAL ROLE spine_app")
            [(episode,)] = self.conn.execute(
                "INSERT INTO spine.emergency_handoffs (tenant_id, card_id) "
                "VALUES (%s, %s) RETURNING episode_id",
                (db_util.TENANT, card)).fetchall()
        [(phase, basis, past)] = self._q(
            "SELECT phase, origin_basis, origin_at < clock_timestamp() FROM "
            "spine.emergency_handoffs WHERE tenant_id = %s AND episode_id = %s",
            db_util.TENANT, episode)
        self.assertEqual((phase, basis, past), ("waiting_proof", "callback_stage",
                                                True),
                         "fixture: her episode does not wait for its fold with "
                         "a past origin")
        refused = None
        try:
            with self.conn.transaction():
                self.conn.execute("SET LOCAL ROLE spine_app")
                self.conn.execute(
                    "UPDATE spine.emergency_handoffs SET phase = "
                    "'manual_required', manual_reason = 'clock_uncertain' "
                    "WHERE tenant_id = %s AND episode_id = %s",
                    (db_util.TENANT, episode))
        except psycopg.Error as exc:
            refused = (exc.sqlstate, exc.diag.constraint_name)
        print(f"G2: episode {phase} {basis}, origin past {past}; the move "
              f"refused {refused}", flush=True)
        self.assertEqual(refused, ("23514", "eh_episode_transition"),
                         "the guard handed a callback that only waits for its "
                         f"fold to a human as a doubted clock: {refused}")

    # ── C1 ────────────────────────────────────────────────────────────────
    def test_C1_a_claimed_episode_with_her_callback_ahead_is_handed_over_and_keeps_its_owner(self):  # noqa: E501
        """Her callback ten minutes ahead; beat 1 discovers her episode; a
        seat (dean-rivera) claims it through the console's route; beat 2.
        PROPERTY: a claim does not hide her from the move: the episode is
        `manual_required / clock_uncertain`, exactly one page is written,
        and the claiming seat is still its owner."""
        fake, card, _at = self._campus_with_her_callback_ahead(AHEAD)
        self._beat(fake, "c1-1")
        episode = gh.cutc_episode(self, card)
        self.assertEqual(episode["phase"], "waiting_proof", f"fixture: {episode}")
        gh.handoff_login(self)
        claimed = self.client.post(
            f"/api/console/emergency-handoffs/{episode['episode_id']}/claim",
            json={"request_id": str(uuid4()),
                  "reason": "Fictional seat takes this task."})
        self.assertEqual(claimed.status_code, 200, f"fixture: {claimed.text}")
        [(dean,)] = self._q("SELECT operator_id FROM spine.operators WHERE "
                            "tenant_id = %s AND handle = 'dean-rivera'",
                            db_util.TENANT)
        s2 = self._state(card, self._beat(fake, "c1-2"))
        after = gh.cutc_episode(self, card)
        print(f"C1: beat 2 {s2}; owner {after['owner_operator_id']}", flush=True)
        self.assertEqual((s2["phase"], s2["reason"], s2["pages"], s2["page_sent"],
                          s2["attempts"]),
                         ("manual_required", "clock_uncertain", 1, 1, 0),
                         f"a claimed episode with her callback ahead: {s2}")
        self.assertEqual(after["owner_operator_id"], str(dean),
                         "the move dropped the seat that claimed her episode")

    # ── C2 ────────────────────────────────────────────────────────────────
    def test_C2_a_confirmed_handoff_with_her_callback_ahead_is_never_moved_or_paged(self):  # noqa: E501
        """Her callback ten minutes ahead; beat 1 discovers her episode; a
        seat confirms her handoff through the console's route (the person
        reached the emergency channel); beats 2 and 3. PROPERTY: nothing
        moves a confirmed episode, and nobody is paged for it."""
        fake, card, _at = self._campus_with_her_callback_ahead(AHEAD)
        self._beat(fake, "c2-1")
        gh.handoff_login(self)
        done = self.client.post(f"/api/console/cards/{card}/handoff-confirmed",
                                json={"reason": "Fictional named handoff verified."})
        self.assertEqual(done.status_code, 200, f"fixture: {done.text}")
        states = [self._state(card, self._beat(fake, f"c2-{n}")) for n in (2, 3)]
        print(f"C2: {states}", flush=True)
        self.assertEqual([(s["phase"], s["pages"], s["organ_manual"],
                           s["organ_failures"]) for s in states],
                         [("human_confirmed", 0, {}, [])] * 2,
                         f"a confirmed handoff was moved or paged: {states}")

    # ── C3 ────────────────────────────────────────────────────────────────
    def test_C3_the_organ_dying_after_the_move_and_before_its_page_still_pages_once(self):  # noqa: E501
        """Her callback ten minutes ahead; beat 1 discovers her episode. The
        handoff organ then runs on a connection that is closed by an
        injected cursor at its first statement after the move's UPDATE (so
        the move has committed and its page has not been written): the
        organ dies. Then two ordinary beats. PROPERTY: the move stands and
        she is paged exactly once by the beats that follow."""
        fake, card, _at = self._campus_with_her_callback_ahead(AHEAD)
        self._beat(fake, "c3-1")
        seen = {"moved": False}

        class Dies(psycopg.Cursor):
            def execute(self, query, params=None, **kw):
                if seen["moved"]:
                    self.connection.close()
                    raise psycopg.OperationalError("fixture: the organ died")
                out = super().execute(query, params, **kw)
                if isinstance(query, str) and query.startswith(_MOVE):
                    seen["moved"] = True
                return out
        dying = self._seam_connection(Dies)
        # the next read finds its connection gone (the product wraps that
        # read's error in its own tenancy refusal): the organ ends there
        with self.assertRaises(Exception):
            _handoff().sweep(dying, tenant_id=db_util.TENANT, fake=fake,
                             claimant="fictional-due-r2-c3-dies")
        self.assertTrue(seen["moved"] and dying.closed,
                        "fixture: the organ never moved her episode and died")
        between = gh.cutc_episode(self, card)
        self.assertEqual((between["phase"], between["page_id"]),
                         ("manual_required", None),
                         f"fixture: the move did not stand alone: {between}")
        states = [self._state(card, self._beat(fake, f"c3-{n}")) for n in (2, 3)]
        print(f"C3: between {between['phase']} page {between['page_id']}; "
              f"then {states}", flush=True)
        self.assertEqual([(s["phase"], s["reason"], s["pages"], s["page_sent"])
                          for s in states],
                         [("manual_required", "clock_uncertain", 1, 1)] * 2,
                         f"the page owed after the organ died: {states}")

    # ── C4 ────────────────────────────────────────────────────────────────
    def test_C4_a_contact_configured_later_pages_the_episode_handed_over(self):  # noqa: E501
        """No on-call contact: two beats leave her episode `manual_required
        / clock_uncertain` and `unconfigured_contact` with no page (the
        change's D8). Then the campus configures one; one beat. PROPERTY:
        the human the campus names later is paged for her, once."""
        fake, card, _at = self._campus_with_her_callback_ahead(AHEAD,
                                                               oncall=False)
        for n in (1, 2):
            s2 = self._state(card, self._beat(fake, f"c4-{n}"))
        self.assertEqual((s2["phase"], s2["page_status"], s2["pages"]),
                         ("manual_required", "unconfigured_contact", 0),
                         f"fixture: {s2}")
        self._q("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)", db_util.TENANT, due.ONCALL)
        s3 = self._state(card, self._beat(fake, "c4-3"))
        print(f"C4: before {s2}; after a contact {s3}", flush=True)
        self.assertEqual((s3["phase"], s3["page_status"], s3["pages"],
                          s3["page_sent"]),
                         ("manual_required", "recorded_seam", 1, 1),
                         f"a contact configured later did not page her: {s3}")

    # ── C5 ────────────────────────────────────────────────────────────────
    def test_C5_a_confirmation_between_the_pass_s_nomination_and_its_write_is_read_under_the_locks(self):  # noqa: E501
        """Her callback ten minutes ahead; beat 1 discovers her episode. The
        handoff organ then runs on a connection whose injected cursor holds
        it right after pass 1e's nomination (her episode nominated), while
        a seat confirms her handoff through the console's route; then it is
        released. PROPERTY: the pass acts on what it re-reads under 0127's
        locks, never on its nomination: it writes nothing for a confirmed
        episode and records no refusal of it."""
        fake, card, _at = self._campus_with_her_callback_ahead(AHEAD)
        self._beat(fake, "c5-1")
        H = _handoff()
        nominated, go = threading.Event(), threading.Event()

        class Held(psycopg.Cursor):
            def execute(self, query, params=None, **kw):
                out = super().execute(query, params, **kw)
                if query == H._AHEAD and not nominated.is_set():
                    box["nominated"] = self.rowcount
                    nominated.set()
                    if not go.wait(BOUND):
                        raise AssertionError("fixture: the organ was never released")
                return out
        box = {}
        held = self._seam_connection(Held)

        def organ():
            box["out"] = H.sweep(held, tenant_id=db_util.TENANT, fake=fake,
                                 claimant="fictional-due-r2-c5")
        run = threading.Thread(target=organ, daemon=True)
        run.start()
        self.addCleanup(go.set)
        self.assertTrue(nominated.wait(BOUND), "fixture: pass 1e never nominated")
        self.assertEqual(box["nominated"], 1, "fixture: pass 1e did not nominate "
                         "her episode alone")
        gh.handoff_login(self)
        done = self.client.post(f"/api/console/cards/{card}/handoff-confirmed",
                                json={"reason": "Fictional named handoff verified."})
        go.set()
        run.join(BOUND)
        self.assertFalse(run.is_alive(), "fixture: the organ never ended")
        self.assertEqual(done.status_code, 200, f"fixture: {done.text}")
        self.assertIn("out", box, "fixture: the organ raised")
        out = box["out"]
        episode = gh.cutc_episode(self, card)
        print(f"C5: organ manual {out['manual']} failures {out['failures']}; "
              f"episode {episode['phase']}", flush=True)
        self.assertEqual((episode["phase"], out["manual"], out["failures"]),
                         ("human_confirmed", {}, []),
                         "the pass acted on its nomination, not on what it "
                         f"re-read: {out['manual']} {out['failures']}")


class FixtureNamesOnlyTheRunner(unittest.TestCase):
    """F1, F2: a witness of a promise may fail honestly on a slow runner; it
    may not tell its reader that a broken product is its fixture or a slow
    runner. Each runs one of the change's witnesses whole, in its own
    class's database, under a broken product built here in-process (the
    handoff module's own pass replaced; no product file is touched)."""

    def _run(self, test_id):
        suite = unittest.defaultTestLoader.loadTestsFromName(test_id)
        result = unittest.TestResult()
        suite.run(result)
        caught = result.failures + result.errors
        said = [tb.split("AssertionError", 1)[-1].strip()
                for _t, tb in caught]
        return result, said

    def test_F1_d7_calls_a_product_without_pass_1e_a_broken_product_never_its_fixture(self):  # noqa: E501
        """The broken product: pass 1e moves nothing (decision A absent; the
        change's own break `guard_arm_removed` has the same effect). D7
        then fails: its callback dated twenty seconds ahead is never handed
        to the on-call. PROPERTY (the property this rests on: the change's
        witnesses mark a fixture's own failure by a message that begins
        "fixture:"): the failure names the product, never the fixture."""
        H = _handoff()
        with mock.patch.object(H, "_ahead", lambda *_a, **_k: None):
            result, said = self._run(_D7)
        print(f"F1: D7 ran {result.testsRun}; caught {len(said)}; said "
              f"{[s[-260:] for s in said]}", flush=True)
        self.assertEqual((result.testsRun, len(said)), (1, 1),
                         "D7 did not catch a product with no pass 1e")
        self.assertNotIn("fixture:", said[0],
                         "D7 told its reader a broken product (no pass 1e) is "
                         "its fixture: " + said[0][-400:])

    def test_F2_d6_calls_a_pass_that_moves_before_a_beat_a_broken_product_never_its_fixture(self):  # noqa: E501
        """The broken product: pass 1e moves her episode in the beat that
        discovered it (its `last_observed_at` condition dropped, at the
        nomination and at the re-read; the change's own break
        `pass_before_beat` has the same effect). D6 then fails: a callback
        eight seconds ahead is handed to a human at once. PROPERTY (as
        F1's): the failure names the product, never the fixture."""
        H = _handoff()
        nominate = H._AHEAD.replace(" AND h.last_observed_at<%s",
                                    " AND (h.last_observed_at<%s OR true)")
        self.assertNotEqual(nominate, H._AHEAD, "fixture: the pass's text moved")

        def early(conn, t, ep, began, out):
            with conn.transaction(), conn.cursor() as cur:
                H._pre(cur, t)
                H._rows(cur, t, ep)
                if cur.execute(
                        "SELECT 1 FROM spine.emergency_handoffs h WHERE "
                        "h.tenant_id=%s AND h.episode_id=%s AND h.phase IN "
                        "('waiting_proof','queued') AND "
                        "h.origin_basis='callback_stage' AND "
                        "h.origin_at>clock_timestamp()", (t, ep)).fetchone():
                    H._manual(cur, t, ep, "clock_uncertain", out)
        with mock.patch.object(H, "_AHEAD", nominate), \
                mock.patch.object(H, "_ahead", early):
            result, said = self._run(_D6)
        print(f"F2: D6 ran {result.testsRun}; caught {len(said)}; said "
              f"{[s[-260:] for s in said]}", flush=True)
        self.assertEqual((result.testsRun, len(said)), (1, 1),
                         "D6 did not catch a pass that moves before a beat")
        self.assertNotIn("fixture:", said[0],
                         "D6 told its reader a broken product (a pass that "
                         "moves before a beat has passed) is its fixture: "
                         + said[0][-400:])


if __name__ == "__main__":
    unittest.main()
