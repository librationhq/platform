# G-19 piece 5 · §5.5 STEP 5 — THE DEDUPE.
#
# **NO DATABASE.** `dedupe_recipients` is a pure function of the rows,
# and that is the point: two doors ago a defect could not be reached
# because provoking it meant mutating ratified state. A law exercised on
# hand-built values is a law whose sabotage is cheap — and this one
# decides how many people an operator is told about, which is the number
# §5.5's magnitude-anomaly bands (>5% of the audience, >25 members) are
# measured against.
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.criteria.people import (  # noqa: E402
    Audience, Person, Recipient, dedupe, dedupe_recipients)

NOW = datetime(2026, 8, 4, 12, 0, tzinfo=timezone.utc)


def _r(member, entity="space-a", *, high_need=False, under_doubt=False,
       stale=False, source="sis.housing", relation="residence", path=None):
    return Recipient(
        member_ref=member, entity_ref=entity,
        entity_path=path or ((entity, "contains", entity),),
        relation=relation, source=source, as_of=NOW - timedelta(hours=1),
        stale=stale, high_need=high_need, declared=source == "member.declaration",
        under_doubt=under_doubt)


class Dedupe(unittest.TestCase):
    def test_ONE_PERSON_REACHED_TWICE_IS_ONE_RECIPIENT(self):
        """The duplicate a door pinned: the same member reached by a
        membership AND by their own declaration was TWO recipients, and
        §5.5's bands are counted against exactly this data."""
        people = dedupe_recipients((
            _r("member-1", "space-a"),
            _r("member-1", "asset-elevator", source="member.declaration",
               relation="I depend on this elevator"),
            _r("member-2", "space-a")))
        self.assertEqual([p.member_ref for p in people],
                         ["member-1", "member-2"])
        self.assertEqual(len(people[0].reasons), 2)

    def test_EVERY_REASON_SURVIVES_THE_MERGE_NOT_THE_FIRST_ONE_FOUND(self):
        """§5.5: each recipient carries an inclusion-reason trace. A
        merge that dropped the second answers *"why was I notified?"*
        with half the truth — and the half it kept would depend on
        iteration order."""
        people = dedupe_recipients((
            _r("member-1", "space-a", source="sis.housing"),
            _r("member-1", "space-b", source="sis.registrar",
               relation="registration"),
            _r("member-1", "asset-x", source="member.declaration")))
        self.assertEqual(len(people), 1)
        self.assertEqual([r.source for r in people[0].reasons],
                         ["sis.housing", "sis.registrar", "member.declaration"],
                         "the traces lost a reason, or lost their order — "
                         "a proof whose order depends on a dict is not "
                         "replayable")
        self.assertEqual({r.entity_ref for r in people[0].reasons},
                         {"space-a", "space-b", "asset-x"})

    def test_HIGH_NEED_SURVIVES_ANY_ORDINARY_MEMBERSHIP(self):
        """OR. §5.5 attaches `high_need` to the people most at risk. If
        an ordinary registrar row could erase a member's own declaration
        that the failure BLOCKS them, the flag would be decided by which
        row happened to come first."""
        for order in ((_r("m", high_need=True), _r("m")),
                      (_r("m"), _r("m", high_need=True))):
            with self.subTest(order=[r.high_need for r in order]):
                self.assertTrue(dedupe_recipients(order)[0].high_need)
        self.assertFalse(dedupe_recipients((_r("m"), _r("m")))[0].high_need,
                         "high_need is set for someone no reason flagged")

    def test_CERTAIN_BY_ANY_PATH_MEANS_CERTAIN(self):
        """AND. A person reached certainly by one path and at the margin
        by another is a CERTAIN inclusion. `under_doubt` is a handle an
        operator narrowing would grip — leaving it set on someone a
        ratified edge reached hands them a reason to remove a person who
        plainly belongs."""
        mixed = dedupe_recipients((_r("m", under_doubt=True), _r("m")))
        self.assertFalse(mixed[0].under_doubt)
        both = dedupe_recipients((_r("m", under_doubt=True),
                                  _r("m", under_doubt=True)))
        self.assertTrue(both[0].under_doubt,
                        "someone reached ONLY at the margin is reported as "
                        "certain — the operator loses the distinction §5.5 "
                        "gives them")

    def test_ONE_FRESH_SOURCE_MEANS_THE_PERSON_IS_NOT_A_STALENESS_ARTEFACT(self):
        """AND, for the same shape. *"This person is here only on stale
        data"* is the operator-meaningful signal; one fresh
        corroborating source answers it."""
        self.assertFalse(dedupe_recipients((_r("m", stale=True), _r("m")))[0].stale)
        self.assertTrue(dedupe_recipients((_r("m", stale=True),
                                           _r("m", stale=True)))[0].stale)

    def test_THE_ORDER_IS_THE_PERSONS_NOT_THE_DICTS(self):
        people = dedupe_recipients((_r("member-z"), _r("member-a"),
                                    _r("member-m")))
        self.assertEqual([p.member_ref for p in people],
                         ["member-a", "member-m", "member-z"])

    def test_AN_EMPTY_SET_DEDUPES_TO_NOBODY_WITHOUT_CEREMONY(self):
        """The one place a silent zero is the truth: nothing in, nobody
        out. The refusals belong at the INPUT boundary — steps 3 and 4
        already refuse an empty expansion — and duplicating them here
        would refuse a lawful assessment of a campus where genuinely
        nobody is affected, which §5.5 records as
        `no_impact_beyond_repair`."""
        self.assertEqual(dedupe_recipients(()), ())

    def test_DEDUPE_PUTS_THE_PEOPLE_ON_THE_AUDIENCE_AND_KEEPS_THE_REASONS(self):
        """The raw `recipients` STAY — they are the reasons — and
        `people` is the set the magnitude bands are measured against.
        `0006` gave `recipient_count` no comment saying which it counts,
        and §5.5's bands say ">25 MEMBERS", not ">25 membership rows"."""
        before = Audience(recipients=(_r("m"), _r("m"), _r("other")),
                          coverage_gap=(("role", None),))
        after = dedupe(before)
        self.assertEqual(len(after.recipients), 3, "the reasons were "
                                                   "discarded by the dedupe")
        self.assertEqual(len(after.people), 2)
        self.assertEqual(after.coverage_gap, (("role", None),),
                         "the dedupe dropped what steps 3 and 4 found out")

    def test_A_PERSON_IS_ONE_PERSON_ACROSS_ENTITIES_NOT_PER_ENTITY(self):
        """The same member reached through three different places is
        still one person to notify — the bands count MEMBERS."""
        people = dedupe_recipients(tuple(
            _r("member-1", f"space-{i}") for i in range(3)))
        self.assertEqual(len(people), 1)
        self.assertEqual(len(people[0].reasons), 3)


if __name__ == "__main__":
    unittest.main()
