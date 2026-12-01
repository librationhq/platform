"""THE ATTACK ON ISSUE 844'S CHANGE, ROUND ONE: A REFUSAL SEALED AFTER THE
OPERATOR READ THE CARD IS ANSWERED UNSEEN, AND THE CARD CLOSES OVER IT.

Issue 844's title is the promise: when the last-inch sweep cannot read or
classify a notice's people, a named human is told, and the card is not closed
over them unseen. The change tells a refused notice by a follow-up of the kind
`last_inch_refused` on its card, and a later refusal on the same card (more
people on the same notice, or a second notice) RIDES that follow-up while it
is open (`notify/restore_reach.py::_tell_refusal`). One answer through
`POST /api/console/stale/{task_id}/resolve` then answers every seal against
the task, including a seal that committed after the operator's last read of
the card's holds: the route takes a reason and nothing of what she saw, and
the next beat seals nothing more because the count it reads is no larger than
the count already sealed. So the people refused after her read are never
named to anyone, and the not-campus close answers 200 over them.

The state is held open by construction: the operator's read, the beat that
seals the later refusal and her answer are three sequential steps; no timing.
Built by fixture rows, as the change's own tests build every refusal (no
product writer seals one), on the application's runtime role, through the
signed-in console and the worker's beat. Every name, number and address is
fictional (`example.edu`, 201-555-01xx).

What the tests ask, whatever the cure (the answer refused while something it
did not show rides the task, a seal that waits for the answer and then opens
its own follow-up, or another): after her answer, the refusal she never read
is still named on the card's holds read by an open follow-up, and the
not-campus close is refused.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests.test_last_inch_refused import (  # noqa: E402
    COLLEAGUE, _Campus)


class AnsweredUnseen(_Campus):

    LOGIN = "li844r1_login"

    def _named(self, card):
        """Every (notice, code, people) the card's holds read names now."""
        return [(r["notice_id"], r["code"], r["people"])
                for t in self.held(card) for r in t["refused"]]

    def test_more_people_refused_after_her_read_are_not_answered_unseen(self):
        """A live notice whose people the sealed traces cannot classify: one
        person, told. The operator reads the card: one person. One more
        person is refused on the same notice and sealed against the open
        follow-up. She answers from what she read. The person refused after
        her read must still hold the card on a console read."""
        app = self._app("li844r1-more")
        card = self.card()
        notice, _p, _refs = self.refused(card, "unclassifiable_person", 1,
                                         state="notice_active")
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        # what she reads before she answers
        self.assertEqual(self._named(card),
                         [(notice, "unclassifiable_person", 1)])
        # after her read: one more person on the notice, refused (on the
        # head its seal rides the open follow-up on this beat)
        self.ghost(notice, "after-her-read")
        self.beat(app)
        # she answers from what she read (the route takes nothing else)
        self.answer(task)
        self.beat(app)
        self.assertIn((notice, "unclassifiable_person", 2),
                      self._named(card),
                      "the person refused after the operator's read was "
                      "answered unseen: no console read names them")
        r = self.close_card(card)
        self.assertEqual(r.status_code, 409,
                         "the card closed over a person nobody was told of")

    def test_a_second_notice_refused_after_her_read_is_not_closed_over(self):
        """Two refused notices on one card. The operator reads the card: the
        first notice. The second is refused after her read and its seal
        rides the open follow-up. She answers from what she read. The second
        notice must still hold the card on a console read."""
        app = self._app("li844r1-second")
        card = self.card()
        first, _p1, _r1 = self.refused(card, "unknown_suppression_reason", 2)
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        self.assertEqual(self._named(card),
                         [(first, "unknown_suppression_reason", 2)])
        second, _p2, _r2 = self.refused(card, "unknown_suppression_reason",
                                        1, owner=COLLEAGUE)
        # on the head the second notice's seal rides the open follow-up here
        self.beat(app)
        self.answer(task)
        self.beat(app)
        self.assertIn(second, [n for n, _c, _p in self._named(card)],
                      "the notice refused after the operator's read was "
                      "answered unseen: no console read names it")
        r = self.close_card(card)
        self.assertEqual(r.status_code, 409,
                         "the card closed over a notice nobody was told of")


if __name__ == "__main__":
    unittest.main()
