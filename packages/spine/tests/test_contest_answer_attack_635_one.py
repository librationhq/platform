"""THE ATTACK ON ISSUE #635, PART ONE: a contest of her report's handling has
its own two answers, `handling_stands` and `handling_was_wrong`, and she
reads them, not words about a notice.

Every witness drives the public entries: her report and her contest (`POST
/api/reports`, the contest holding only her receipt), the console's routes
in a signed-in fictional seat's session, the real worker's beat, and her
page (`GET /r/{receipt}`, read by a client holding only her receipt). State
is held by rows the product's own doors write; no wall clock, no sleep. Every
campus, seat and identity is fictional (`example.edu`; the fictional campus
registry's seats).
"""
import os
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

import packages.spine.tests.test_appeal_holder_answers as holder  # noqa: E402
import packages.spine.tests.test_contest_answer_true_of_handling as handling  # noqa: E402,E501
from packages.spine.tests import walk_case  # noqa: E402
from packages.spine.tests.test_journey_1_member_reports import (  # noqa: E402
    _page_texts)

T1 = holder.T1
DEAN, OPS, OKAFOR = holder.DEAN, holder.OPS, holder.OKAFOR
MARK, HELD = handling.MARK, handling.HELD
RIGHT, WRONG = handling.RIGHT, handling.WRONG
STILL_CLOSED, CORRECTED = handling.STILL_CLOSED, handling.CORRECTED
RECEIVED = ("We have your report. It is with the campus. This page will say "
            "what happens next.")
#: the four sentences this change adds, each as she reads it
FOUR = ("the way your report was handled was right",
        "the way your report was handled was wrong",
        "The person who checked what you said found that your report had "
        "been handled correctly.",
        "The person who checked what you said found that your report had "
        "been handled wrongly.")
SECOND_VERDICT = "Fictional: looked at again; the lights are the city's."


class ContestAnswerAttack635One(holder._Campus):
    """Issue #635's first slice, attacked on `_Campus`'s fictional campus."""

    def setUp(self):
        super().setUp()
        self._on_call(DEAN)

    def _beat(self):
        return handling.ContestAnswerTrueOfHandling._beat(self)

    def _handling(self, seat, aid, outcome, **extra):
        return self._answer(seat, aid, outcome, reason=handling.HANDLING_REASON,
                            **extra)

    def _reopen(self, seat, card_id):
        r = self._as(seat, "POST", f"/api/console/cards/{card_id}/reopen",
                     {"reason": handling.REOPEN_REASON})
        self.assertEqual(r.status_code, 200, r.text)

    def _base(self, card_id):
        return self._q("SELECT base FROM spine.cards WHERE tenant_id = %s "
                       "AND card_id = %s", T1, card_id)[0][0]

    def _contested(self, tag, words="This was wrong; the lights are ours."):
        mine = self._report(tag)
        self._not_campus(DEAN, mine["card_id"])
        aid = self._contest(mine, words)["appeal_id"]
        held_by = self._row(aid)[1]
        self.assertNotIn(held_by, (None, DEAN), "fixture: the holder")
        return mine, aid, held_by

    def _no_notice(self, page):
        self.assertEqual([s for s in walk_case.DRAFT_ABOUT_A_NOTICE
                          if s in page], [])
        self.assertNotIn("notice", page.lower())

    # ── 1. a contest before any decision: her page, each answer ──────────
    def test_1_a_contest_before_any_decision_reads_each_answer_whole(self):
        """She contests a report nobody has decided yet (the door admits it
        and a named human holds it). Each handling answer is admitted, as
        the decision says (neither refusal reads a live card), and her page
        is her contest with that answer, then the received status, D11 and
        D12: nothing about a notice."""
        for outcome, said in (("handling_stands", RIGHT),
                              ("handling_was_wrong", WRONG)):
            with self.subTest(outcome=outcome):
                mine = self._report(f"a1-{outcome}")
                aid = self._contest(mine, "Nobody has looked at this.")[
                    "appeal_id"]
                seat = self._row(aid)[1]
                self.assertIsNotNone(seat, "fixture: nobody holds it")
                self.assertEqual(self._base(mine["card_id"]), "received")
                r = self._handling(seat, aid, outcome)
                self.assertEqual(r.status_code, 200, r.text)
                page = self._her_page(mine["receipt"])
                self.assertEqual(_page_texts(page), [
                    handling.SAFETY, handling.TITLE, f"{HELD} {said} {MARK}",
                    f"{RECEIVED} {MARK}", f"{handling.NO_NEED} {MARK}",
                    f"{handling.D12} {MARK}", handling.SHELL])
                self._no_notice(page)

    # ── 2. a seat that may not answer never reads her card's state ───────
    def test_2_a_seat_that_may_not_answer_is_refused_before_her_card_is_read(
            self):
        """The handling refusals read her card (closed, reopened, a verdict
        error). A seat that may not answer is refused by its own seat check
        first, with the word each refusal would read: the seat she contests,
        a seat that does not hold it and each shield seat get 403 with their
        own code, never STILL_CLOSED or CORRECTED; nothing is written and
        her page does not move."""
        mine, aid, seat = self._contested("a2-closed")
        other = next(s for s in (OPS, OKAFOR) if s != seat)
        cases = [(DEAN, "contested", False), (other, "not_yours", True)] + [
            (s, "shield_seat", False) for s in holder.SHIELDS]
        for when, outcome in (("closed", "handling_was_wrong"),
                              ("reopened", "handling_stands")):
            if when == "reopened":
                self._reopen(seat, mine["card_id"])
            page, before = self._her_page(mine["receipt"]), self._written()
            for who, code, may in cases:
                with self.subTest(when=when, who=who):
                    detail = self._refused(self._handling(who, aid, outcome),
                                           403, code, seat, may)
                    for leak in (STILL_CLOSED, CORRECTED, "still closed",
                                 "reopened"):
                        self.assertNotIn(leak, detail["message"])
            self.assertEqual(self._written(), before, "a refusal wrote")
            self.assertEqual(self._her_page(mine["receipt"]), page)

    # ── 3. the sealed answer: the old answer's shape, never changed ──────
    def test_3_the_sealed_handling_answer_has_the_old_shape_and_cannot_change(
            self):
        """`appeal.answered` for a handling answer carries exactly the keys
        an old answer carries (her appeal's id, the outcome, the seat's
        reason) under the holder's own name; the row's answer cannot be
        rewritten or the appeal removed (0112), even by the owner."""
        _, old, old_by = self._contested("a3-covered")
        self.assertEqual(self._answer(old_by, old, "covered").status_code,
                         200)
        mine, new, new_by = self._contested("a3-stands")
        self.assertEqual(self._handling(new_by, new,
                                        "handling_stands").status_code, 200)
        [(old_payload,)] = self._staged(old, "appeal.answered")
        [(new_payload,)] = self._staged(new, "appeal.answered")
        self.assertEqual(sorted(new_payload), sorted(old_payload))
        self.assertEqual(
            {k: v for k, v in new_payload.items() if k != "_actor"},
            {"appeal_id": new, "outcome": "handling_stands",
             "reason": handling.HANDLING_REASON})
        self.assertEqual(new_payload.get("_actor"),
                         {"type": "human", "ref": new_by})
        page = self._her_page(mine["receipt"])
        owner = self._connection(autocommit=False)
        for sql in ("UPDATE spine.appeals SET answer_class = "
                    "'handling_was_wrong' WHERE tenant_id = %s "
                    "AND appeal_id = %s",
                    "UPDATE spine.appeals SET answer_class = 'covered' "
                    "WHERE tenant_id = %s AND appeal_id = %s",
                    "DELETE FROM spine.appeals WHERE tenant_id = %s "
                    "AND appeal_id = %s"):
            with self.subTest(sql=sql.split(" WHERE")[0]):
                with self.assertRaises(psycopg.Error):
                    owner.execute(sql, (T1, new))
                owner.rollback()
        self.assertEqual(self._row(new), ("answered", new_by,
                                          "handling_stands", new_by))
        self.assertEqual(self._her_page(mine["receipt"]), page)

    # ── 4. a campus that is not fictional reads none of the four ─────────
    def test_4_a_campus_that_is_not_fictional_reads_none_of_the_four(self):
        """On a campus that is not fictional her report is handed no
        receipt, so no contest of it exists; and her answered page, once
        its campus is no longer fictional, opens nothing: none of the four
        sentences renders there."""
        mine, aid, seat = self._contested("a4-real")
        self.assertEqual(self._handling(seat, aid,
                                        "handling_stands").status_code, 200)
        self.assertIn(RIGHT, self._her_page(mine["receipt"]))
        real = str(uuid.uuid4())
        self.conn.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, 'a4-real-campus', 'A Real-Shaped "
            "College', false)", (real,))
        os.environ["SPINE_TENANT_ID"] = real
        try:
            self.client.cookies.clear()
            r = self.client.post("/api/reports", json={
                "reporter_ref": "a4-real@example.edu",
                "content_text": "The fictional Loop Hall a4 lights are out."})
            self.assertEqual(r.status_code, 200, r.text)
            self.assertIsNone(r.json().get("receipt"), r.text)
        finally:
            os.environ["SPINE_TENANT_ID"] = T1
        # FIXTURE: no door turns a fictional campus real; the flag is
        # flipped here and put back, so the page's own gate is what is read
        self._q("UPDATE spine.tenants SET synthetic = false "
                "WHERE tenant_id = %s", T1)
        try:
            self.client.cookies.clear()
            page = self.client.get(f"/r/{mine['receipt']}").text
        finally:
            self._q("UPDATE spine.tenants SET synthetic = true "
                    "WHERE tenant_id = %s", T1)
        self.assertEqual([s for s in FOUR if s in page], [])
        self.assertNotIn(MARK, page)

    # ── 5. the finding ───────────────────────────────────────────────────
    @unittest.expectedFailure
    def test_5_a_contest_corrected_and_decided_again_keeps_a_handling_answer(
            self):
        """EXPECTED_FAILURE: #627 a contest of her report keeps a handling answer its holder may give once the holder has reopened her report for correction and the report has been decided again; today "was right" is refused (CORRECTED) and "was wrong" is refused (STILL_CLOSED, which tells the holder that reopened it that her report is still closed and to reopen it), so only the coverage answers, which speak of a notice, are left; waits for #627 to rule how such a contest is answered (a rule that reads the reopen made after her contest, or a third answer).
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py

        She contests DEAN's not-campus. Her holder finds DEAN's decision
        wrong and does what the STILL_CLOSED refusal asks: reopens it for
        correction. The beat returns it to triage as a verdict error (her
        page says that decision was wrong). Before the holder answers,
        another seat decides the report again, not the campus's. Whichever
        is true of the decision she contested, the holder can give neither
        handling answer, and STILL_CLOSED's sentence is untrue of the state
        (the report was reopened; a new decision closed it), and following
        it would tell her that the NEW decision was wrong too. Her page
        keeps no answer until a coverage word, about a notice, is given."""
        mine, aid, seat = self._contested("a5-again")
        self._reopen(seat, mine["card_id"])
        self._beat()
        self.assertEqual(self._base(mine["card_id"]), "triaged")
        self.assertIn(handling.REENTERED, self._her_page(mine["receipt"]))
        r = self._as(OPS, "POST", f"/api/console/cards/{mine['card_id']}"
                     "/not-campus", {"reason": SECOND_VERDICT})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._base(mine["card_id"]), "closed_not_campus")
        told = {}
        for outcome in ("handling_was_wrong", "handling_stands"):
            r = self._handling(seat, aid, outcome)
            told[outcome] = (r.status_code, r.json().get("detail"))
            if r.status_code == 200:
                break
        self.assertIn(200, [status for status, _ in told.values()],
                      f"no handling answer is left to the holder of her "
                      f"contest, which reopened her report for correction: "
                      f"{told}")
        page = self._her_page(mine["receipt"])
        self.assertTrue(f"{HELD} {WRONG}" in page or f"{HELD} {RIGHT}" in page)
        self._no_notice(page)


if __name__ == "__main__":
    unittest.main()
