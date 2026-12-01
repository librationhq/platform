"""THE ATTACK ON ISSUE 844'S CHANGE, THE CONFIRM ROUND: TWO WAYS THE CARD
STILL CLOSES OVER PEOPLE NOBODY WAS TOLD OF.

(1) `SomeoneNewAtTheSameCount`: a resident refused after the answer, in place
of one who was reached, is told to nobody, because the count is no larger.
(2) `AnsweredAndClosedInOneBreath`: a refusal that rode the follow-up after
the operator's read is asked again only on the next beat, so an answer and a
close with no beat between close the card over it (round one's finding,
cured only when a beat runs between them).

Issue 844's title is the promise: when the last-inch sweep cannot read or
classify a notice's people, a named human is told, and the card is not closed
over them unseen.

(1) The change decides whether to tell a human again by a COUNT
(`notify/restore_reach.py::_tell_refusal`): once the follow-up a (notice,
code) opened is answered, a later beat writes nothing for it unless MORE
people are refused than that seal says. The refused people are the notice's
candidates at that beat, and on a live notice that set moves: the resident
the operator was told of is reached (her mail is delivered), and another
resident of the same hall, signed on the same notice, whose text is sent
later and fails, is refused in her place. The count is the same, so nothing
is sealed and no console read names the notice; a named human resolves the
notice, and the not-campus close answers 200 over a resident nobody was told
of, who may be high-need.

(2) The cure of round one's finding (a seal that rode the follow-up is asked
again on a follow-up of its own) acts only on the NEXT beat. Between her
answer and that beat nothing holds the card: an operator who answers and then
closes, as one act, closes it over the notice she never read, and the close
says nothing of it. The follow-up the next beat opens lands on a closed card.

The state is held open by construction: the beats, her answer, the reach,
the new refusal, the resolve and the close are sequential steps; no timing.
Built by fixture rows, as the change's own tests build every refusal (no
product writer seals one), on the application's runtime role, through the
signed-in console and the worker's beat. Every name, number and address is
fictional (`example.edu`, 201-555-01xx).

What the tests ask, whatever the cure: (1) after the notice ends, a resident
refused whom no human was told of is named on the card's holds read by an
open follow-up, and the not-campus close is refused; (2) the close in one
breath is refused, or says what it closes over (issue 844's own done-when).
"""
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests.test_last_inch_refused import (  # noqa: E402
    COLLEAGUE, T, UNRULED, _Campus, _phone)


class SomeoneNewAtTheSameCount(_Campus):

    LOGIN = "li844r2_login"

    def _named(self, card):
        """Every (notice, code, people) the card's holds read names now."""
        return [(r["notice_id"], r["code"], r["people"])
                for t in self.held(card) for r in t["refused"]]

    def _two_residents_one_sent(self, card, code):
        """A live notice over a hall of two residents, both signed on it,
        refused on `code`; only the first's text is on the wire yet (rows
        are minted as the dispatch goes). Returns the notice, the first
        resident and the second, with the second's number."""
        real = self.people
        later = {}

        def two_signed_one_sent(_n):
            node, refs = real(2)
            later["ref"], later["phone"] = refs[1], _phone(self._n * 6 + 1)
            return node, refs[:1]
        with mock.patch.object(self, "people", two_signed_one_sent):
            notice, people, refs = self.refused(card, code, 1,
                                                state="notice_active")
        self.assertEqual(people, 1)
        return notice, refs[0], later["ref"], later["phone"]

    def _reached(self, notice, ref):
        """`ref`'s mail on `notice` is delivered: she is reached."""
        self._q("INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state) VALUES "
                "(%s,%s,%s,'email','li844r2-mail@example.edu',"
                "'carrier_delivered')", (T, notice, ref))

    def _swap(self, code, state, detail):
        app = self._app(f"li844r2-{code[:12]}")
        card = self.card()
        notice, first, second, phone = self._two_residents_one_sent(card,
                                                                    code)
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        # what she is told, and answers
        self.assertEqual(self._named(card), [(notice, code, 1)])
        self.assertEqual(self.answer(task).status_code, 200)
        # the resident she was told of is reached; the other resident's
        # text goes out now and is refused the same way
        self._reached(notice, first)
        self._q("INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, detail) "
                "VALUES (%s,%s,%s,'sms',%s,%s,%s)",
                (T, notice, second, phone, state, detail))
        self.beat(app)
        # the incident is over and a named human says so
        r = self.client().post(f"/api/console/notices/{notice}/resolve",
                               json={"reason": "the water is back on"})
        self.assertEqual(r.status_code, 200, r.text)
        self.beat(app)
        self.assertIn(notice, [n for n, _c, _p in self._named(card)],
                      "a resident refused after the answer, in place of "
                      "one reached, was told to nobody: no console read "
                      "names the notice")
        r = self.close_card(card)
        self.assertEqual(r.status_code, 409,
                         "the card closed over a resident nobody was told of")

    def test_a_resident_the_traces_cannot_classify_refused_after_the_answer_is_told(
            self):
        """The need arm: the notice's sealed traces cannot classify its
        people (a trace without its `high_need` key)."""
        self._swap("unclassifiable_person", "failed", None)

    def test_a_resident_with_a_suppression_word_nobody_ruled_is_told(self):
        """The suppression arm: each resident's text is suppressed with a
        word nobody ruled."""
        self._swap("unknown_suppression_reason", "endpoint_suppressed",
                   UNRULED)


class AnsweredAndClosedInOneBreath(_Campus):
    """Round one's finding, cured only when a beat runs between the answer
    and the close. The cure asks a seal that rode the follow-up again on the
    NEXT beat; until then nothing holds the card, so the operator who answers
    and then closes the card, as one act, closes it over the refusal she
    never read. The next beat's follow-up then lands on a closed card: no
    axis, no web list, and in business hours nobody is paged."""

    LOGIN = "li844r2b_login"

    def _named(self, card):
        return [(r["notice_id"], r["code"], r["people"])
                for t in self.held(card) for r in t["refused"]]

    def test_a_second_notice_refused_after_her_read_holds_her_close(self):
        """Two refused notices on one card. The operator reads the card:
        the first notice. The second is refused after her read and rides
        the open follow-up. She answers from what she read and closes the
        card, with no beat between: the close must be refused, or say what
        it closes over."""
        app = self._app("li844r2-breath")
        card = self.card()
        code = "unknown_suppression_reason"
        first, _p1, _r1 = self.refused(card, code, 2)
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        # what she reads before she answers
        self.assertEqual(self._named(card), [(first, code, 2)])
        second, _p2, _r2 = self.refused(card, code, 1, owner=COLLEAGUE)
        self.beat(app)                        # the second rides the task
        self.assertEqual(self.answer(task).status_code, 200)
        r = self.close_card(card)             # the same breath
        if r.status_code == 200:
            self.assertIn(second, r.text,
                          "the card closed over a notice refused after her "
                          "read, and the close does not say so")
        else:
            self.assertEqual(r.status_code, 409, r.text)


if __name__ == "__main__":
    unittest.main()
