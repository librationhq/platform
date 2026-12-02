"""Attack, round one, on the witness of issue 1390 (head c4a5a8a3): its
marked test refuses a cure that keeps the automatic attempt for her card.

The witness's mark says it waits for "a cure that keeps the automatic
attempt for an older card her alarm engages whose page confirms within the
clock", and its module says it asserts nothing the founder's two such cures
differ on. Its last assertion (`got["older"] == got["young"]`) requires
more: her older card's read must equal the young card's FIELD FOR FIELD,
the origin `callback_stage` included. An episode's origin is written by the
database (0146's `spine.eh_episode_guard`: a discovery writes
`discovery_only`, a staged callback `callback_stage`), and the cure that
keeps the page by hand and lets her confirmed page re-enter the automatic
ladder is not designed: its episode began as a discovery and may well
carry `discovery_only`. Under such a cure her card IS tried automatically,
and the witness still fails, so its mark never lifts for that cure (or
presses that cure to record an origin that did not happen).

The cure is SKETCHED IN THIS PROCESS ONLY, by the smallest means; no file
of the tree is edited, and the database functions are not replaced (the
page-by-hand cure cannot be built without replacing 0146's guard, a landed
migration's function, so its distinguishing trait is sketched where the
witness reads it):
  1. pass 1c's nomination reads its clock from her engagement (the card's
     latest appeal row), on the module attribute `_UNRENDERED_ENGAGED` that
     `handoff.sweep` reads at call time: her older card is not taken as
     never rendered, and her confirmed page puts it on the ladder;
  2. the seat's read of an episode (`handoff._episode`, which
     `read_card_handoff` calls by name) reports the origin `discovery_only`
     for a card made more than the clock plus four minutes ago: only her
     older card. Nothing else in the read changes.
Under both, her older card has no manual reason, reads `awaiting_human`,
and the campus's contact seam (the receiving side) was asked once for her
card's episode, as for the young card's. The witness's own body is then
run, unchanged, and must pass. On c4a5a8a3 it fails at its last assertion,
the only difference being the origin.

BORROWED BY NAME: the reviewed module's class (its database, doors, beats
and reads) and its marked test's body, run as it is. Fictional campus,
contacts and 555-01xx numbers only. Issue 1390.
"""
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_older_card_keeps_the_automatic_attempt as w  # noqa: E402
from packages.spine.triage import handoff  # noqa: E402
from packages.spine.triage.release import UNRENDERED_MINUTES  # noqa: E402

#: the witness's marked test, its body as written (the mark only flags it)
WITNESS = w.OlderCardKeepsTheAutomaticAttempt.\
    test_an_older_card_her_alarm_engages_is_tried_automatically_once_her_page_confirms

#: the sketch's clock: from her engagement (her latest appeal on the card)
_AGE = "c.created_at<=clock_timestamp()-make_interval(mins=>%s)"
_FROM_ENGAGEMENT = ("greatest(c.created_at,(SELECT max(a.created_at) FROM spine.appeals a"
                    " WHERE a.tenant_id=c.tenant_id AND a.card_id=c.card_id))"
                    "<=clock_timestamp()-make_interval(mins=>%s)")


class TheWitnessAdmitsEitherCure(w.OlderCardKeepsTheAutomaticAttempt):
    """The reviewed class's database, doors, beats and reads; none of its
    own tests run here."""

    test_a_young_card_her_alarm_engages_is_tried_automatically_once_her_page_confirms = None
    test_an_older_card_her_alarm_engages_is_tried_automatically_once_her_page_confirms = None

    def test_a_cure_that_keeps_her_automatic_attempt_with_another_origin_lifts_the_witness(self):
        if handoff._UNRENDERED_ENGAGED.count(_AGE) != 1:
            raise AssertionError("fixture: pass 1c's age clause is not where the sketch expects it")
        nomination = handoff._UNRENDERED_ENGAGED.replace(_AGE, _FROM_ENGAGEMENT)
        read = handoff._episode
        older_than = UNRENDERED_MINUTES + 4

        def episode_with_its_own_origin(cur, tenant_id, episode_id):
            public = read(cur, tenant_id, episode_id)
            old = cur.execute(
                "SELECT created_at<=clock_timestamp()-make_interval(mins=>%s) FROM spine.cards"
                " WHERE tenant_id=%s AND card_id=%s",
                (older_than, tenant_id, public["card_id"])).fetchone()[0]
            if old:
                public["origin_basis"] = "discovery_only"
            return public

        with mock.patch.object(handoff, "_UNRENDERED_ENGAGED", nomination), \
                mock.patch.object(handoff, "_episode", episode_with_its_own_origin):
            try:
                WITNESS(self)
            except AssertionError as exc:
                self.fail("the witness refuses a cure under which her older card IS tried "
                          "automatically, because it also requires the young card's origin "
                          f"and read field for field: {exc}")


if __name__ == "__main__":
    unittest.main()
