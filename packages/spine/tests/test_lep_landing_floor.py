"""AC5-ORDER-1 · A CARD LANDED FOR LOW-CONFIDENCE LANGUAGE KEEPS ITS FLOOR.

The founder's ruling 264 of 2026-10-13 (`exchange/RULINGS_2026-10-13.md`),
as selected: "Widen 0114's signal for LEP landings" — "A card landed for
low-confidence language feeds the degraded signal, so the person who may
not read the notice's language gets the priority the floor promised. The
floor's words stand; the campaign re-measures."

THE MEASUREMENT IT ANSWERS: maker 5025's AC-5 campaign
(`exchange/session-2026-10-11-claude/floors/M-AC5-5025-report.md` §4,
mechanism 2) found every low-confidence-language card that landed on its
card deadline inverted — 32 of 32 in the graded run — because until its
pass sealed `understand.pipeline_degraded` it sat behind an earlier
ordinary card: `understand.card_landed` did not feed
`spine.card_triage_signals.degraded` (0114's header: "deliberately not
widened here").

THE FAILURE MODES, written before the cure (each test below is the named
witness of one):

  F1  The ruling's harm. An ordinary card is received first; a
      low-confidence-language card second; the second LANDS on its card
      deadline while its pass is still out. Both readers of the floor —
      `triage_order` and the operator's `console.queue` — put the LEP card
      AFTER the ordinary one, and the console says nothing floored it.
  F2  The over-widening 0114 refused, which ruling 264 leaves standing for
      every other landing: an ORDINARY card that lands is floored too —
      "flooring it would put every slow-thinking pass above real outage
      victims". A landed ordinary card must still sort by arrival, behind
      an earlier ordinary card, with `floored` false.
  F3  The over-widening the other way (doors 5111 and 5112, A1, 2026-10-13):
      the arm floors an LEP card that never LANDED — its healthy pass beat
      the card clock and sealed `understand.pipeline_completed` — which is
      the unconditional LEP hoist `order.py` refuses ("a non-degraded LEP
      card is NOT hoisted"). Both doors widened the arm's literal to `IN
      ('understand.card_landed', 'understand.pipeline_completed')` and every
      module stayed green until this witness existed.

F1 and F2 drive the real intake (`submit_report`, which seals the LEP tier
on the report at admission) and the real pass (`run_pipeline`) with a
provider that holds U1 open until the test lets go, so the card lands by
the pipeline's own deadline path and the queue is read inside the window
mechanism 2 measured: landed, pass not concluded. The card clock is
shortened to 0.2 s and the step budgets are lengthened so only the test's
release ends the pass (`test_pipeline`'s precedent for BUDGETS). F3 takes
the real intake and stages the healthy conclusion in `_seal_pipeline`'s
shape on a card in `triage_review` (`test_triage`'s `_to_triage` precedent):
no pass lands it, which is the state under test.
"""
import contextlib
import json
import pathlib
import sys
import threading
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console.queue import read_queue  # noqa: E402
from packages.spine.intake.damper import submit_report  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.order import triage_order  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402

T = db_util.TENANT
# `test_triage`'s two bodies: plain English (`normal`) and a Spanish one
# the intake's model-free heuristic tiers `lep_low_confidence`.
EN = "There is a broken door on the north side of the hall"
LEP = "Hay una puerta rota en el ala norte del edificio, ¿pueden venir?"


class LepLandingFloor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _submit(self, text, tier):
        type(self).n += 1
        out = submit_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref=f"member-{self.n}@example.edu",
            verification_tier="authenticated_member", content_text=text,
            provenance={"source": "member_web", "chain": "direct"})
        self.assertEqual(out["disposition"], "admitted")
        with self.conn.cursor() as cur:
            cur.execute("SELECT intake_priority FROM spine.reports "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (T, out["card_id"]))
            self.assertEqual(cur.fetchone()[0], tier,
                             "the premise moved: the intake tiered this "
                             "body differently")
        return out

    def _visible(self, card_id):
        """An ordinary card an operator can already see."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base = 'triage_review' "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (T, card_id))

    @contextlib.contextmanager
    def _landed(self, out):
        """The real pass on its own connection, U1 held open: yields once
        the card has LANDED on its deadline; on exit the provider refuses
        and the pass concludes."""
        release, errors = threading.Event(), []

        def held(step, prompt, on_progress):
            release.wait(60)
            raise ConnectionRefusedError("the test let go")

        def run():
            try:
                with psycopg.connect(db_util.DSN, autocommit=True) as c:
                    with c.cursor() as cur:
                        cur.execute("SELECT set_config('app.tenant_id', "
                                    "%s, false)", (T,))
                    P.run_pipeline(
                        c, tenant_id=T, card_id=out["card_id"], call=held,
                        prompts={s: f"prompt for {s}" for s in C.STEPS},
                        input_refs=[f"report:{out['report_id']}"],
                        model_for=lambda step: ("claude-haiku-4-5",
                                                "20251001"),
                        taxonomy_release="issue-taxonomy/v0",
                        health=P.ProviderHealth())
            except Exception as exc:  # noqa: BLE001 — surfaced below
                errors.append(exc)

        saved = dict(P.BUDGETS)
        P.BUDGETS.update(card_landing_seconds=0.2,
                         first_progress_seconds=60.0,
                         hard_timeout_seconds=90.0)
        worker = threading.Thread(target=run, daemon=True)
        try:
            worker.start()
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline:
                with self.conn.cursor() as cur:
                    cur.execute(
                        "SELECT count(*) FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "AND literal = 'understand.card_landed'",
                        (T, out["card_id"]))
                    if cur.fetchone()[0]:
                        break
                self.assertFalse(errors, errors)
                time.sleep(0.05)
            else:
                self.fail("the card never landed on its deadline")
            yield
        finally:
            release.set()
            worker.join(60)
            P.BUDGETS.clear()
            P.BUDGETS.update(saved)
        self.assertFalse(worker.is_alive(), "the pass never concluded")
        self.assertFalse(errors, errors)

    def _readers(self, first, second):
        """Where each reader puts the two cards, and what it says of the
        second: (triage_order indices, its `floored`, console indices,
        console `floored`)."""
        order = triage_order(self.conn, tenant_id=T)
        ids = [r["card_id"] for r in order]
        page = read_queue(self.conn, tenant_id=T)
        rows = {r.card_id: (i, r) for i, r in enumerate(page.rows)}
        return ((ids.index(first), ids.index(second)),
                order[ids.index(second)]["floored"],
                (rows[first][0], rows[second][0]),
                rows[second][1].floored)

    def test_F1_a_LANDED_LEP_card_is_NOT_behind_an_EARLIER_ordinary_one(self):
        ordinary = self._submit(EN, "normal")
        lep = self._submit(LEP, "lep_low_confidence")
        self._visible(ordinary["card_id"])
        with self._landed(lep):
            (o_first, o_lep), lifted, (q_first, q_lep), floored = \
                self._readers(ordinary["card_id"], lep["card_id"])
        self.assertLess(
            o_lep, o_first,
            "triage_order: the low-confidence-language card that LANDED "
            "on its deadline sorts behind an ordinary card received "
            "earlier — the inversion ruling 264 cures (AC-5, mechanism 2)")
        self.assertLess(
            q_lep, q_first,
            "console.queue: the operator's queue puts the landed LEP card "
            "behind an earlier ordinary card")
        self.assertTrue(lifted, "triage_order does not say the floor lifted "
                                "the landed LEP card")
        self.assertTrue(floored, "the console does not say the floor "
                                 "lifted the landed LEP card")

    def test_F2_a_LANDED_ORDINARY_card_still_sorts_by_arrival(self):
        earlier = self._submit(EN + " again", "normal")
        landed = self._submit(EN + " once more", "normal")
        self._visible(earlier["card_id"])
        with self._landed(landed):
            (o_first, o_landed), lifted, (q_first, q_landed), floored = \
                self._readers(earlier["card_id"], landed["card_id"])
        self.assertGreater(
            o_landed, o_first,
            "an ORDINARY landing floored — 0114's reasoning, which ruling "
            "264 leaves standing for every landing but an LEP one: "
            "\"flooring it would put every slow-thinking pass above real "
            "outage victims\"")
        self.assertGreater(q_landed, q_first)
        self.assertFalse(lifted)
        self.assertFalse(floored)

    def test_F3_a_NEVER_LANDED_LEP_card_is_NOT_hoisted(self):
        ordinary = self._submit(EN + " still", "normal")
        lep = self._submit(LEP + " Gracias.", "lep_low_confidence")
        self._visible(ordinary["card_id"])
        self._visible(lep["card_id"])
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, "
                "'understand.pipeline_completed', %s)",
                (T, lep["card_id"],
                 json.dumps({"steps_degraded": [], "gated_at_u1": False,
                             "needs_operator": True,
                             "_actor": {"type": "system_job",
                                        "ref": "understand.pipeline"}})))
        (o_first, o_lep), lifted, (q_first, q_lep), floored = \
            self._readers(ordinary["card_id"], lep["card_id"])
        self.assertLess(
            o_first, o_lep,
            "a never-landed LEP card was hoisted: its healthy pass beat the "
            "card clock, and ruling 264 floors a LANDING — `order.py`: \"a "
            "non-degraded LEP card is NOT hoisted\"")
        self.assertLess(q_first, q_lep)
        self.assertFalse(lifted)
        self.assertFalse(floored)


if __name__ == "__main__":
    unittest.main()
