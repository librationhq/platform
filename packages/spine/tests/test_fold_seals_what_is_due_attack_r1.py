"""THE ATTACK ON THE FOLD THAT SEALS ONLY WHAT IS DUE (issue #482, slice W;
pull request #893), round one, by a reviewer who built none of it.

`store/fold.py::fold_staging` now seals a staged row only when its moment is
at or before the fold transaction's own start. Each witness here drives the
product's own entries (her report and her render through her door, the
console's ratification route, her contest with her receipt, the seats' routes
in a signed-in fictional seat's session, the worker's beat with the governed
handoff's own fake seam). A state is held by an injected wait on a named
event, by a moment the fixture names, or by a lock, never by the machine's
speed; where a fixture writes a moment a clock that ran ahead would have
given, it says so and writes it as the owner, as the change's own D2 does.

  A1  the campus's handoff authority, ratified through the console's route in
      a transaction that began after a held fold's: the held fold must not
      seal it, so its proof is `sealed` (not `refused` for good) and her
      callback still goes on the automatic path. Passing witness of a
      property the change cures and leaves unwitnessed (0127's
      `eh_artifact_proof`, the twin of D1).
  A2  her callback, staged with a moment a clock that ran ahead gave it: the
      fold now leaves it waiting, and nothing reaches her or a human while it
      waits (OPEN: a clock that steps back).
  B1  #806's K13, the witness of a moment ahead for #813, must fail on the
      defect its mark names, never on its own fixture (the table's
      expected-failure line: this change reaches the condition K13 waits for).
  B2  K13's construction re-bound to the order this change seals: the seat
      that answered her first contest still holds and answers her second once
      the clock passes, and the chain now seals its acts after her second
      contest, so the record shows it as lawful (OPEN: #877).

Every identity, campus, seat and endpoint is fictional (`example.edu`,
`555-01xx`, the fictional campus registry's seats).
"""
import importlib
import json
import threading
import unittest
from uuid import uuid4

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests import test_appeal_holder_answers as base
from packages.spine.tests import test_governed_handoff as gh

#: How long any one step may take before the test calls the fixture broken.
BOUND = 60
#: The fold's chain-head lock, its first read inside its transaction.
_HEAD_LOCK = "SELECT head_seq, head_hash FROM spine.chain_state"
ONCALL = "fictional-due-attack-oncall"
#: How far ahead of the database's clock A2's fixture dates her render (a
#: clock that ran ten minutes ahead, then stepped back).
AHEAD_SECONDS = 600
#: How far ahead B2's fixture dates one row of her first contest; the steps
#: between it and her second contest take a few seconds, and the fixture says
#: so when they do not fit.
B2_AHEAD_SECONDS = 30
#: #806's witness of a moment ahead (#813), run whole by B1.
K13 = ("packages.spine.tests.test_appeal_holder_answers_attack.RoundThree."
       "test_K13_a_staged_moment_ahead_that_the_clock_then_passes_frees_the_"
       "seat_that_answered_her_first_contest")


class _HeldAfterItsHeadLock:
    """An injected seam: a cursor class for the FOLD's own connection only.
    After the fold locks its campus's chain head its transaction (and so its
    `recorded_at`) has begun; the seam signals `paused` and waits on `go`
    before the fold reads the staged rows."""

    def __init__(self):
        self.paused, self.go = threading.Event(), threading.Event()
        seam = self

        class Cursor(psycopg.Cursor):
            def execute(self, query, params=None, **kw):
                out = super().execute(query, params, **kw)
                if isinstance(query, str) and query.startswith(_HEAD_LOCK):
                    seam.began = self.connection.execute(
                        "SELECT now()").fetchone()[0]
                    seam.paused.set()
                    if not seam.go.wait(BOUND):
                        raise AssertionError("fixture: the fold was never "
                                             "released")
                return out
        self.cursor = Cursor


class DueAttack(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def _q(self, sql, *params):
        cur = self.conn.execute(sql, params or None)
        return cur.fetchall() if cur.description else None

    def _held_fold(self, during):
        """The real fold on its own connection, held after its chain-head
        lock while `during()` runs; returns (fold's report, its start)."""
        from packages.spine.store.fold import fold_staging
        seam, box = _HeldAfterItsHeadLock(), {}

        def fold():
            with psycopg.connect(db_util.DSN, autocommit=True,
                                 cursor_factory=seam.cursor) as f:
                f.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (db_util.TENANT,))
                box["out"] = fold_staging(f, tenant_id=db_util.TENANT)
        held = threading.Thread(target=fold, daemon=True)
        held.start()
        self.addCleanup(seam.go.set)
        self.assertTrue(seam.paused.wait(BOUND), "fixture: the fold never began")
        try:
            during()
        finally:
            seam.go.set()
        held.join(BOUND)
        self.assertFalse(held.is_alive(), "fixture: the held fold never ended")
        self.assertIn("out", box, "fixture: the held fold raised")
        return box["out"], seam.began

    def _proof(self, artifact_id):
        [(proof,)] = self._q(
            "SELECT spine.eh_artifact_proof(x) FROM "
            "spine.emergency_handoff_artifacts x WHERE x.tenant_id = %s "
            "AND x.artifact_id = %s", db_util.TENANT, artifact_id)
        return proof

    def _her_reach(self, card):
        """What has reached her or a human for her card: the episode, its
        attempts, the handoff pages, and the console's read of her card."""
        episode = gh.cutc_episode(self, card)
        attempts = gh.cutc_attempts(self, card)
        pages = self._q("SELECT contact_ref FROM spine.pages WHERE tenant_id = %s "
                        "AND subject_kind = 'emergency_handoff'", db_util.TENANT)
        console = self.client.get(f"/api/console/cards/{card}/emergency-handoff")
        seen = (console.json().get("eligibility")
                if console.status_code == 200 else console.status_code)
        return episode, attempts, pages, seen

    # ── A1 ────────────────────────────────────────────────────────────────
    def test_A1_the_campus_authority_ratified_inside_the_fold_s_window_keeps_her_callback_automatic(self):  # noqa: E501
        """The campus's handoff authority is ratified through the console's
        own route while a fold is held after its chain-head lock, so the
        ratification's transaction began after the fold's and commits before
        the fold reads. Then her emergency report and her render through her
        door, and two beats of the worker with the governed handoff's own
        fake seam. PROPERTY: an authority ratified while a fold runs is
        sealed by a fold that began after it, so 0127's `eh_artifact_proof`
        reads `sealed`, never `refused` for good, and her confirmed callback
        goes on the automatic path with no manual page. (On the fold that
        sealed rows dated after its own start, the held fold seals the
        ratification with a `recorded_at` earlier than its staged moment, the
        proof is refused for good, and every callback on the campus waits in
        `waiting_proof` with no automatic contact until a human ratifies
        again.)"""
        _path, fake = gh.cutc_fake(self)
        self._q("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)", db_util.TENANT, ONCALL)
        # the campus's chain head exists, as on every campus after its first
        # beat (a campus's FIRST fold inserts the head, whose foreign key
        # holds the campus row, and the ratification's lock on that row
        # waits out its own 250 ms: measured, a 503 with nothing written)
        gh.handoff_fold(self)
        box = {}

        def ratify():
            box["artifact"] = gh.cutc_ratify(self, fold=False)
        held_out, began = self._held_fold(ratify)
        artifact = box["artifact"]["artifact_id"]
        [(staged_at,)] = self._q(
            "SELECT created_at FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'emergency_handoff.artifact_ratified' "
            "AND payload->>'artifact_id' = %s", db_util.TENANT, artifact)
        self.assertGreater(staged_at, began, "fixture: the ratification was not "
                           "dated after the held fold began")
        proof_after_held = self._proof(artifact)
        _report, card = gh.handoff_web(self)
        beats = [gh.cutc_beat(self, fake, "fictional-due-attack-a1")
                 for _ in range(2)]
        proof = self._proof(artifact)
        episode, attempts, pages, seen = self._her_reach(card)
        said = (f"held fold {held_out} began {began}; ratification staged "
                f"{staged_at}; proof after the held fold {proof_after_held}, "
                f"after the beats {proof}; episode "
                f"{episode and (episode['phase'], episode['manual_reason'])}; "
                f"attempts {len(attempts)}; pages {pages}; console {seen}; "
                f"beats' errors {[b['errors'] for b in beats]}")
        print("A1:", said, flush=True)
        self.assertEqual(proof, "sealed", "the campus's authority was sealed "
                         "by a fold that began before it was ratified: " + said)
        self.assertEqual((episode and episode["manual_reason"], pages), (None, []),
                         "her callback went manual: " + said)
        self.assertNotEqual(episode and episode["phase"], "waiting_proof",
                            "her callback waits on a refused authority: " + said)
        self.assertTrue(attempts, "no automatic contact was made: " + said)

    # ── A2 ────────────────────────────────────────────────────────────────
    def _render_dated_ahead(self, report, card, seconds):
        """FIXTURE (a clock that ran ahead at her render, then stepped back):
        her render's own writes, in one transaction and in the route's order
        (`api/app.py::_seal_deflection`: the card locked, the deflection
        staged, the card moved to `contact_attempted`, her contact attempt
        staged), by the owner, with the moment that transaction's clock gave
        named `seconds` past the database's clock now."""
        payload = json.dumps({"surface": "member_web", "report_ref": report,
                              "_actor": {"type": "system_job",
                                         "ref": "member_web_surface"}})
        with psycopg.connect(db_util.DSN) as w:
            w.execute("SELECT set_config('app.tenant_id', %s, false)",
                      (db_util.TENANT,))
            [(at,)] = w.execute("SELECT clock_timestamp() + make_interval("
                                "secs => %s)", (seconds,)).fetchall()
            w.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                      "AND card_id = %s FOR UPDATE", (db_util.TENANT, card))
            w.execute("INSERT INTO spine.event_staging (tenant_id, card_id, "
                      "literal, payload, created_at) VALUES (%s, %s, "
                      "'redirect.deflection_sealed', %s, %s)",
                      (db_util.TENANT, card, payload, at))
            moved = w.execute("UPDATE spine.cards SET overlay = "
                              "'contact_attempted' WHERE tenant_id = %s "
                              "AND card_id = %s AND overlay = 'engaged'",
                              (db_util.TENANT, card)).rowcount
            w.execute("INSERT INTO spine.event_staging (tenant_id, card_id, "
                      "literal, payload, created_at) VALUES (%s, %s, "
                      "'redirect.contact_attempted', %s, %s)",
                      (db_util.TENANT, card, payload, at))
            w.commit()
        self.assertEqual(moved, 1, "fixture: her card was not engaged")
        return at

    @unittest.expectedFailure
    def test_A2_her_callback_dated_ahead_of_the_clock_reaches_her_contact_or_a_human(self):  # noqa: E501
        """OPEN (under a condition nobody has said we support: a database
        clock that ran ahead and stepped back, #877's ground). The campus's
        authority is ratified and sealed; her emergency report through her
        door; her render staged with the moment a clock ten minutes ahead
        gave it; three beats of the worker with the governed handoff's own
        fake seam. The fold now leaves her callback waiting until the clock
        reaches its moment, and 0127 dates her first deadline and her ladder
        from that same moment (`first_due_at`, `next_due_at`), so for ten
        minutes no automatic contact is made, no page is owed, and the
        console reads her as waiting for the fold. On the fold that sealed
        rows dated after its own start, the same render was sealed at once
        and classed `source_incompatible`: a false record, but a manual
        episode and an on-call page in the second beat. PROPERTY: her
        confirmed emergency callback is never left with neither its
        automatic contact nor a human paged; the smallest honest signal is a
        page owed now for a callback whose moment the clock has not reached
        (0127 already names `clock_uncertain`), or the fold's own count of
        the rows it left waiting where a human sees it.
        EXPECTED_FAILURE: #TBD-ahead-callback-silent (beside #877), a callback whose staged moment is ahead of the database's clock is paged to a human or contacted while it waits for its fold
        EXPECTED_FAILURE_PATH: packages/spine/triage/handoff.py
        EXPECTED_FAILURE_PATH: packages/spine/store/fold.py
        """
        gh.cutc_ratify(self)            # the real route, then the real fold
        _path, fake = gh.cutc_fake(self)
        self._q("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)", db_util.TENANT, ONCALL)
        label = uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))
        r = self.client.post("/api/reports", json={
            "content_text": "There is a fire near the fictional library " + label})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIs(r.json()["emergency_redirect"], True,
                      "fixture: her report is not an emergency redirect")
        report, card = r.json()["report_id"], r.json()["card_id"]
        at = self._render_dated_ahead(report, card, AHEAD_SECONDS)
        beats = [gh.cutc_beat(self, fake, "fictional-due-attack-a2")
                 for _ in range(3)]
        [(status, origin, folded)] = self._q(
            "SELECT spine.eh_predecessor(%s, %s)->>'status', "
            "spine.eh_predecessor(%s, %s)->>'origin_at', bool_or(s.folded) "
            "FROM spine.event_staging s WHERE s.tenant_id = %s "
            "AND s.card_id = %s AND s.literal = 'redirect.contact_attempted'",
            db_util.TENANT, card, db_util.TENANT, card, db_util.TENANT, card)
        episode, attempts, pages, seen = self._her_reach(card)
        said = (f"her render dated {at}; predecessor {status} origin {origin}; "
                f"her callback folded {folded}; episode "
                f"{episode and (episode['phase'], episode['manual_reason'], episode['first_due_at'])}; "  # noqa: E501
                f"attempts {len(attempts)}; pages {pages}; console {seen}; "
                f"beats' chain {[b.get('chain') for b in beats]}; errors "
                f"{[b['errors'] for b in beats]}")
        print("A2:", said, flush=True)
        reached = bool(attempts) or bool(pages) or (
            episode is not None and episode["phase"] == "manual_required")
        self.assertTrue(reached, "her confirmed emergency callback reached "
                        "neither its automatic contact nor a human: " + said)


class MomentAheadOfHerContest(base._Campus):
    """B2: #806's K13, re-bound to the order this change seals."""

    @unittest.expectedFailure
    def test_B2_the_seat_that_answered_her_first_contest_answers_her_second_and_the_chain_calls_it_lawful(self):  # noqa: E501
        """OPEN (under a condition nobody has said we support: a staged
        moment ahead of the database's clock, as a clock that ran ahead
        leaves; #877). K13's construction: one row of her first contest is
        staged ahead of the clock; dean-rivera takes that contest over and
        answers it, both acts dragged to that moment (#806's
        `_stage_under_the_lock`), staged BEFORE her second contest opens;
        the worker's fold runs; she contests again while the moment is still
        ahead, so routing skips dean-rivera. This change's fold leaves his
        acts waiting and seals her second contest's opening first; after the
        clock passes the moment it seals his acts AFTER her second contest.
        The reading (by the moment) and the chain now agree, which is the
        condition K13's mark waits for, and dean-rivera, the seat that
        answered her first contest, still takes her second over and answers
        it, while the chain a stranger reads shows his answer to her first
        contest after her second contest opened: the violation no longer
        shows in the record. PROPERTY: the seat that answered her first
        contest neither holds nor answers her second.
        EXPECTED_FAILURE: #877 and #813, the seat that answered her first contest neither holds nor answers her second when a clock that ran ahead dated its acts
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        EXPECTED_FAILURE_PATH: packages/spine/store/fold.py
        """
        dean, ops, okafor = base.DEAN, base.OPS, base.OKAFOR
        self._on_call(ops)
        mine = self._report("w-b2-ahead")
        card = mine["card_id"]
        first = self._contest(mine, "The first look was wrong.")["appeal_id"]
        # FIXTURE: one row of her first contest staged ahead of the clock, in
        # the shape the appeal clock stages its seal, by the owner as a clock
        # that ran ahead would have left it (K13's own fixture)
        [(ahead,)] = self._q(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, 'report.stale_escalated', "
            "%s, clock_timestamp() + make_interval(secs => %s)) "
            "RETURNING created_at", base.T1, card, json.dumps({
                "kind": "appeal_unanswered", "appeal_id": first,
                "clock_minutes": 60, "clock_version": "fictional",
                "routed_to": ops,
                "_actor": {"type": "system_job", "ref": "escalation.sweep"}}),
            B2_AHEAD_SECONDS)
        self.assertEqual(self._take(dean, first).status_code, 200)
        self.assertEqual(self._answer(dean, first).status_code, 200)
        [(his_seq, his_at)] = self._q(
            "SELECT max(staging_seq), max(created_at) FROM spine.event_staging "
            "WHERE tenant_id = %s AND payload->>'appeal_id' = %s "
            "AND payload->'_actor'->>'ref' = %s", base.T1, first, dean)
        self._fold()                      # the beat after his answer
        self._not_campus(ops, card)
        self._stage_act(card, "notice.approved", {"notice_id": str(uuid4())},
                        {"type": "human", "ref": okafor})
        again = self._contest(mine, "And the second look too.")["appeal_id"]
        [(her_seq, her_at)] = self._q(
            "SELECT staging_seq, created_at FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'appeal.opened' "
            "AND payload->>'appeal_id' = %s", base.T1, again)
        self.assertLess(his_seq, her_seq, "fixture: his answer was not staged "
                        "before her second contest")
        self.assertLess(her_at, ahead, "fixture: the clock passed the moment "
                        "before her second contest opened")
        self.assertEqual(self._row(again)[:2], ("opened", None),
                         "fixture: routing did not skip dean-rivera")
        self._q("SELECT pg_sleep_until(%s)", ahead)   # the named instant
        self._fold()
        [(chain_after,)] = self._q(
            "SELECT x.seq > o.seq FROM spine.events x, spine.events o "
            "WHERE x.tenant_id = %s AND x.literal = 'appeal.answered' "
            "AND x.payload->>'appeal_id' = %s AND x.actor_ref = %s "
            "AND o.tenant_id = %s AND o.literal = 'appeal.opened' "
            "AND o.payload->>'appeal_id' = %s", base.T1, first, dean, base.T1,
            again)
        took = self._take(dean, again)
        answered = self._answer(dean, again)
        print(f"B2: his acts staged at seq {his_seq} dated {his_at}; her "
              f"second contest staged at seq {her_seq} dated {her_at}; the "
              f"chain seals his answer to her first contest after her second "
              f"contest: {chain_after}; he took her second over "
              f"{took.status_code} and answered it {answered.status_code}",
              flush=True)
        self.assertFalse(
            took.status_code == 200 or answered.status_code == 200,
            "the seat that answered her first contest took over "
            f"({took.status_code}) and answered ({answered.status_code}) her "
            "second once the clock passed the moment its acts were dated; the "
            f"chain seals his first answer after her second contest: "
            f"{chain_after}")


class WitnessOfAMomentAhead(unittest.TestCase):
    """B1: the table's expected-failure line, run."""

    def test_B1_k13_fails_on_the_defect_its_mark_names_never_on_its_own_fixture(self):  # noqa: E501
        """#806's K13 (`test_appeal_holder_answers_attack.py`) is #813's
        witness of a staged moment ahead of the clock, marked as an expected
        failure that waits for "a staged act whose recorded moment was ahead
        of the clock is read in the order the chain sealed it". This change
        makes the chain seal such an act only after the clock passes its
        moment, in the reading's order, so it reaches that condition; K13
        then fails on its own fixture ("fixture: the chain does not seal her
        first contest's answer before her second contest"), and the suite
        reads green while the defect it names (the seat that answered her
        first contest answers her second) is witnessed by nothing. Run
        whole, in its own class's database, here. PROPERTY (the property
        this rests on: K13's fixture assertions are the ones whose message
        begins "fixture:"): a deferred defect's witness fails on the defect
        its mark names, never on its own fixture."""
        suite = unittest.defaultTestLoader.loadTestsFromName(K13)
        result = unittest.TestResult()
        suite.run(result)
        reasons = [tb.strip().splitlines()[-1] for _t, tb in result.expectedFailures]
        print(f"B1: K13 ran {result.testsRun}; expected failures {reasons}; "
              f"failures {len(result.failures)}; errors {len(result.errors)}; "
              f"unexpected successes {len(result.unexpectedSuccesses)}",
              flush=True)
        self.assertEqual((result.testsRun, len(result.errors),
                          len(result.failures)), (1, 0, 0),
                         f"K13 did not run as a marked test: {result.errors} "
                         f"{result.failures}")
        for reason in reasons:
            self.assertNotIn("fixture:", reason,
                             "#813's witness of a moment ahead fails on its own "
                             "fixture, not on the defect its mark names: "
                             + reason)


if __name__ == "__main__":
    unittest.main()
