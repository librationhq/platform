"""ANYONE CAN ASK A NAMED HUMAN: the attack, round one (issue #528, slice 0).

Each test drives a public entry (her pages holding no cookie, the shield
seats' console routes, the worker's beat with the window passed in) into a
state a person can reach, and fails on what that state does to her. A clock
runs out by moving her request's start earlier through the owner
connection, the one direction the guard admits (the maker's own seam); no
test waits on the machine. A seat that has left is `active` false on
`spine.operators` (0092; `roles.py`: "a seat that has left holds nothing"),
as the appeal holder's tests make one leave.

Every identity, campus, seat, word and number here is fictional. Failure
messages carry labels and sentences of the product, never a token or salt.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_ask_a_named_human as base  # noqa: E402

T1 = base.T1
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


# ── R1-1: a closed flood leaves the requests it marked with no page ever ───
class ClosedFlood(base._Flooding):

    def test_R1_1_a_request_a_closed_flood_marked_is_paged_when_nobody_answers(self):  # noqa: E501
        """Twenty-one junk questions in an hour open a flood episode (anyone
        can send them: there is no identity). Her genuine question, filed
        next, is marked. A seat closes the episode without the bulk answer
        (to go through the marked set one by one) and nobody answers her.
        Her clock runs out; after hours the page lane runs. A request that
        no flood marked is paged here (`Clock.test_the_clock_reroutes...`);
        hers is not: the record arm skips every marked request
        (`r.flood_of IS NULL`), and the flood arm skips a closed episode
        (`flood_closed_at IS NULL`). Nobody is ever paged for her, while her
        page says she was passed to a second person."""
        _opener, token, rid = _flood_then_her(
            self, "closed", f"{WORDS} (asked inside a flood)")
        _close_flood(self, _opener, answer_all=False)
        self._age(rid, 241)
        wire = base.FakeWire()
        out = self._beat(AFTER_HOURS, wire)
        self.assertEqual(out["record_request_clock"], {"escalated": 1})
        self.assertIn(_sentence("N-11"), self._her(token))
        paged = self._q(
            "SELECT count(*) FROM spine.pages WHERE tenant_id = %s AND "
            "subject_id = %s", T1, self._subject(rid))[0][0]
        self.assertEqual(
            paged, 1,
            "her request, marked by a flood episode a seat has since closed, "
            "is escalated and unanswered after hours, and nobody is paged "
            "for it, on this beat or any later one")


# ── R1-2: a pass to a backup who has left; no shield seat at all ───────────
class NoSecondPerson(base._Door):

    def _leave(self, handle):
        self._q("UPDATE spine.operators SET active = false WHERE "
                "tenant_id = %s AND handle = %s", T1, handle)
        self.addCleanup(self._q, "UPDATE spine.operators SET active = true "
                        "WHERE tenant_id = %s AND handle = %s", T1, handle)

    def test_R1_2_a_pass_to_a_backup_who_has_left_leaves_her_with_nobody(self):  # noqa: E501
        """The backup's seat has left (`active` false). The officer passes
        her request ("it may concern me"): the pass is admitted, her page
        says a second person has it, and the officer can no longer answer
        it (the pass never returns). No active seat holds the backup's role,
        so no named human can ever answer her, and no clock moves it: the
        clock escalates only a request nobody passed or answered, toward the
        same absent backup."""
        token, rid, _ = self._asked(f"{WORDS} (the backup has left)")
        self._leave(BACKUP)
        passed = self._pass(rid)
        page = self._her(token)
        answered = self._answer(rid, "not_proved")
        self.assertIsNotNone(
            self._row(rid, "final_class")[0],
            f"the pass answered {passed.status_code} with no active backup, "
            f"her page then said {_sentence('N-11')!r} "
            f"({_sentence('N-11') in page}), and the officer's answer was "
            f"refused {answered.status_code}: no seat can answer her")

    def test_R1_3_with_no_shield_seat_her_page_never_says_a_person_has_it(self):  # noqa: E501
        """Both shield seats have left. She asks; nobody on the campus can
        read or answer her request (every other seat gets 403). Her page
        tells her that a person at the campus has her question."""
        self._leave(OFFICER)
        self._leave(BACKUP)
        token, _rid, _ = self._asked(f"{WORDS} (no shield seat)")
        self.assertNotIn(
            _sentence("N-10"), self._her(token),
            "her page says a person at the campus has her question, and no "
            "active seat holds the shield officer's or the backup's role")


# ── R1-4: a long question as a browser sends it is refused, silently ───────
class LongQuestion(base._Door):

    def test_R1_4_a_question_the_form_admits_is_filed_as_a_browser_sends_it(self):  # noqa: E501
        """The form's textarea admits 2,000 characters, counting a line
        break as one (the textarea's API value), and a browser submits each
        line break as CR LF (the form's newline normalization). Her
        question of 2,000 characters in ten paragraphs therefore arrives as
        2,009 and is refused 422, and the refused page re-shows the same
        form with her words and no sentence saying why: pressing again
        refuses again."""
        line = "Fictional detail about Loop Hall and what I was told there. "
        text = "\n".join([line * 3] * 10)
        text = (text + "x" * 2000)[:2000]
        self.assertEqual((len(text), text.count("\n")), (2000, 9),
                         "fixture: 2,000 characters with nine line breaks")
        sent = text.replace("\n", "\r\n")
        self.client.cookies.clear()
        r = self.client.post("/ask", data={"words": sent})
        self.assertEqual(
            (r.status_code, len(base.LINK.findall(r.text))), (200, 1),
            "a question her own form admitted is refused when the browser "
            "sends its line breaks as CR LF, and the page says nothing of "
            "why")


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
