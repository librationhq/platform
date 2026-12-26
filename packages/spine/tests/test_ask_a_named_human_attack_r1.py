"""ANYONE CAN ASK A NAMED HUMAN: the attack, round one (issue #528, slice 0).

Each test drives a public entry (her pages holding no cookie, the shield
seats' console routes) into a state a person can reach, and fails on what
that state does to her. No test waits on the machine.

Every identity, campus, seat, word and number here is fictional. Failure
messages carry labels and sentences of the product, never a token or salt.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_ask_a_named_human as base  # noqa: E402

OFFICER, BACKUP = base.OFFICER, base.BACKUP
AFTER_HOURS, BUSINESS = base.AFTER_HOURS, base.BUSINESS
WORDS = base.WORDS
_sentence = base._sentence


def _close_flood(test, flood_id, answer_all, handle=BACKUP):
    test._sign_in(handle)
    r = test.client.post(
        f"/api/console/record-requests/floods/{flood_id}/end",
        json={"answer_all_not_a_record_request": answer_all})
    test.client.cookies.clear()
    test.assertEqual(r.status_code, 200, r.text)
    return r


def _flood_then_her(test, tag, her_words):
    """Twenty junk questions, the twenty-first opens a flood episode, then
    her own genuine question, which the episode marks."""
    junk = test._flood(21, tag)
    opener = junk[20][1]
    token, rid, _ = test._asked(her_words)
    test.assertEqual(test._row(rid, "flood_of::text")[0], opener,
                     "fixture: the episode did not mark her request")
    return opener, token, rid


# ── R1-5: a stranger who types her words reads her request's state ─────────
class FoldOracle(base._Door):

    def test_R1_5_a_stranger_who_types_her_words_reads_nothing_of_her_request(self):  # noqa: E501
        """She asks; the officer passes her request to the backup ("it may
        concern me"), or answers it `proofing_needed`. Within the hour a
        stranger, holding no link of hers, types the same words: his
        request folds into hers, and his own page, at the moment he files,
        reads her request's state (passed on, or an interim answer) where a
        fresh request reads N-10. So anyone who can guess her words learns
        that she asked within the hour and what the officer did with it,
        and keeps learning it as her request moves."""
        for act, said in (("pass", "N-11"), ("proofing_needed", "A-1")):
            with self.subTest(act=act):
                words = f"{WORDS} (the stranger types these too, {act})"
                _mine, rid, _ = self._asked(words)
                if act == "pass":
                    self.assertEqual(self._pass(rid).status_code, 200)
                else:
                    self.assertEqual(self._answer(rid, act).status_code, 200)
                theirs, _trid, _ = self._asked(words)
                page = self._her(theirs)
                self.assertEqual(
                    (_sentence("N-10") in page, _sentence(said) in page),
                    (True, False),
                    f"the stranger's fresh request reads {said} at once: "
                    "the state of another person's request with these words")


# ── R1-6: the bulk answer overwrites a seat's own answer to her ────────────
class BulkOverHerAnswer(base._Flooding):

    def test_R1_6_the_bulk_answer_never_overwrites_a_seats_answer_to_her(self):  # noqa: E501
        """Her genuine question is marked by a flood episode. The officer
        reads it and answers it herself, `proofing_needed`: her page tells
        her to call the office and confirm who she is. The backup then
        closes the episode with the bulk answer, which the panel offers as
        "answer every marked request" and counts her among the unanswered
        (`final_class IS NULL`). The bulk answer gives her the final
        `not_a_record_request`: her page now says this page is not for
        her question, a seat's own reading of it is overwritten for ever
        (a final class is written once), and she can only ask again."""
        opener, token, rid = _flood_then_her(
            self, "bulk", f"{WORDS} (read and answered inside a flood)")
        self.assertEqual(self._answer(rid, "proofing_needed").status_code,
                         200)
        self.assertIn(_sentence("A-1"), self._her(token))
        _close_flood(self, opener, answer_all=True)
        page = self._her(token)
        self.assertEqual(
            (self._row(rid, "final_class")[0], _sentence("A-1") in page,
             _sentence("A-4") in page),
            (None, True, False),
            "the bulk answer to a flood overwrote the officer's own answer "
            "to her with not_a_record_request")


if __name__ == "__main__":
    unittest.main()
