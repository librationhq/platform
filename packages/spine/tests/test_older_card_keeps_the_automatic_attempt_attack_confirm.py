"""Attack on the witness of issue 1390, confirm round (head 7a61eb54): a cure
that reads pass 1c's clock from her engagement turns this change's reviewer
module red.

The change lands two modules and says its witness "does not choose between
the two cures that keep the automatic attempt" and that its mark "lifts when
a cure that keeps the automatic attempt lands in triage/handoff.py". The
first cure the founder may choose (the clock runs from her engagement)
must rewrite the age clause of pass 1c's nomination,
`handoff._UNRENDERED_ENGAGED`: its comparand is the card's
birth, `c.created_at<=clock_timestamp()-make_interval(mins=>%s)`. The
second module this change lands,
`test_older_card_keeps_the_automatic_attempt_attack_r1.py`, refuses to run
unless that exact text is in the nomination (its lines 71-72: "fixture:
pass 1c's age clause is not where the sketch expects it"), and it carries
no mark. So under that cure the witness's mark lifts, as intended, and the
change's other module FAILS: the cure that restores her automatic attempt
goes red on a module only its author may edit, while the second cure (which
leaves pass 1c's clause as it is) stays green. The change's tests choose
between the cures.

The cure is SKETCHED IN THIS PROCESS ONLY: pass 1c's nomination reads its
clock from her engagement (her latest appeal on the card, else the card's
birth), on the module attribute `handoff.sweep` reads at call time. No file
of the tree is edited. Each module of this change is then loaded and run
whole, as the suite runs it, each class on its own database (its own
`start_db`). This test asserts that none of them FAILS or ERRORS under the
cure, and, as its premise, that the witness's own older-card test does not
fail under it (its mark lifts: the sketch is a cure). A module this change
no longer carries is not run. If a cure has already landed (the birth clause
is gone), nothing is sketched and the modules run as they are.

Fictional campus, contacts and 555-01xx numbers only, through the modules
it runs. Issue 1390.
"""
import importlib.util
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

# imported, not only loaded by name: `road/suite.py` reads imports to tell a module that reaches a
# database from one that does not, and this one runs the witness's database classes
from packages.spine.tests import test_older_card_keeps_the_automatic_attempt as w  # noqa: E402
from packages.spine.triage import handoff  # noqa: E402

#: the two modules this change lands
WITNESS = w.__name__
CHANGE = (WITNESS, WITNESS + "_attack_r1")
#: the witness's older-card test
OLDER = "test_an_older_card_her_alarm_engages_is_tried_automatically_once_her_page_confirms"

#: pass 1c's age clause on main: the clock from the card's birth
BIRTH = "c.created_at<=clock_timestamp()-make_interval(mins=>%s)"
#: the sketched cure: the clock from her engagement, else the card's birth
ENGAGEMENT = ("coalesce((SELECT max(a.created_at) FROM spine.appeals a WHERE a.tenant_id=c.tenant_id"
              " AND a.card_id=c.card_id),c.created_at)<=clock_timestamp()-make_interval(mins=>%s)")


class ACureFromHerEngagementLeavesThisChangeGreen(unittest.TestCase):
    """No database of its own: it runs the change's modules, each of which
    builds its own."""

    def test_every_module_of_this_change_passes_when_the_clock_runs_from_her_engagement(self):
        nomination = handoff._UNRENDERED_ENGAGED
        found = nomination.count(BIRTH)
        if found > 1:
            raise AssertionError("fixture: pass 1c's birth clause is spelled more than once")
        cured = nomination.replace(BIRTH, ENGAGEMENT) if found == 1 else nomination
        result = unittest.TestResult()
        ran = []
        with mock.patch.object(handoff, "_UNRENDERED_ENGAGED", cured):
            for name in CHANGE:
                if importlib.util.find_spec(name) is None:
                    continue
                ran.append(name)
                unittest.defaultTestLoader.loadTestsFromName(name).run(result)
        if WITNESS not in ran:
            raise AssertionError("fixture: the witness module is not in the tree")
        broken = [(test.id(), trace.strip().splitlines()[-1])
                  for test, trace in result.failures + result.errors]
        held = [test.id() for test, _ in result.expectedFailures]
        if any(test.endswith(OLDER) for test, _ in broken) or any(test.endswith(OLDER) for test in held):
            raise AssertionError("fixture: the sketch is not a cure: the witness's older-card test "
                                 f"still fails under it ({broken}, {held})")
        lifted = [test.id().rsplit(".", 1)[-1] for test in result.unexpectedSuccesses]
        self.assertEqual(
            broken, [],
            "under a cure that reads pass 1c's clock from her engagement, a module this change lands "
            f"fails: the change's tests refuse that cure (ran {result.testsRun} tests of {ran}; "
            f"the mark lifted for {lifted})")


if __name__ == "__main__":
    unittest.main()
