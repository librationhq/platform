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
T1 = "00000000-0000-4000-8000-000000000001"
CARD = "00000000-0000-4000-8000-00000000e001"


def _aud(**kw):
    """An audience that names its assessment. `dedupe()` refuses one
    that does not — a person-set spliced from two cards would tell an
    operator how many people a CAMPUS has, not how many this failure
    reached."""
    kw.setdefault("tenant_id", T1)
    kw.setdefault("card_id", CARD)
    return Audience(**kw)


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
        before = _aud(recipients=(_r("m"), _r("m"), _r("other")),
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


    # ── what a door found the first version could not say ────────────
    def test_NOT_COMPUTED_AND_NOBODY_ARE_DIFFERENT_ANSWERS(self):
        """**The silent zero §5.5 forbids, in the one field a sealed
        `recipient_count` must come from.** With `people` defaulting to
        `()`, an audience straight out of step 3 and a genuinely empty
        campus were byte-identical — and `impact_snapshots` is
        INSERT-only with an ENABLE ALWAYS trigger, so a wrong count
        would be immutable. This file had already cured exactly this for
        `entities_without_people` one field up."""
        raw = _aud(recipients=(_r("m"),))
        self.assertIsNone(raw.people, "an un-deduped audience claims to "
                                      "have a recipient set")
        self.assertEqual(dedupe(_aud(recipients=())).people, (),
                         "a genuinely empty campus is indistinguishable "
                         "from one nobody has assessed")

    def test_A_LATER_REASON_INVALIDATES_THE_DEDUPED_SET(self):
        """A door ran `dedupe()` and then a step-4-shaped `replace()`
        and `people` stayed silently STALE — missing exactly the
        declaration holder, the `high_need` class §5.5 calls the people
        most at risk. Step 4 sets it back to `None`, and `None` is now
        distinguishable from "nobody"."""
        from dataclasses import replace as _replace
        done = dedupe(_aud(recipients=(_r("m-1"),)))
        self.assertEqual(len(done.people), 1)
        later = _replace(done, recipients=done.recipients + (_r("m-2"),),
                         people=None)
        self.assertIsNone(later.people,
                          "a mutation of the reasons left a deduped set "
                          "that no longer matches them")
        self.assertEqual(len(dedupe(later).people), 2)

    def test_A_CASE_SKEWED_MEMBER_REF_IS_A_NAMED_PHANTOM(self):
        """`AB1234` from the registrar and `ab1234` from the member's own
        declaration deduped to TWO people — one phantom — inflating the
        count the >5%/>25 bands measure and splitting the `high_need`
        holder off from their membership row. Named, never folded:
        folding would silently change who is notified."""
        got = dedupe(_aud(recipients=(
            _r("AB1234"), _r("ab1234", source="member.declaration"),
            _r("cd5678"))))
        self.assertEqual(len(got.people), 3, "the refs were folded — that "
                                             "is a normalization rule "
                                             "nobody ratified")
        self.assertEqual(got.possible_member_ref_case_mismatch,
                         ("AB1234", "ab1234"))
        self.assertEqual(
            dedupe(_aud(recipients=(_r("cd5678"),))
                   ).possible_member_ref_case_mismatch, (),
            "every audience reports skew, so the field says nothing")

    def test_DEDUPE_PRESERVES_EVERY_FIELD_IT_DOES_NOT_OWN(self):
        """**DERIVED OVER THE DATACLASS, NOT A LIST I MAINTAIN.** A door
        sabotaged `dedupe()` into dropping `truncated_at_depth`,
        `unknown_seeds`, `stale_sources` and four more — and survived,
        because the only preservation witness checked ONE field. The
        author had fought a whole door to make those narrowings ride
        through step 3; step 5 is the next consumer."""
        import dataclasses
        owns = {"people", "possible_member_ref_case_mismatch"}
        before = _aud(
            recipients=(_r("m"),), coverage_gap=(("role", None),),
            stale_sources=("sis.batch",), freshness_threshold_seconds=99,
            entities_without_people=("hallway",),
            possible_ref_case_mismatch=("Space-A",),
            entities_whose_declarations_were_all_revoked=("asset-x",),
            entities_whose_people_were_all_excluded=("space-y",),
            truncated_at_depth=True, unfollowed=("space-beyond",),
            unknown_seeds=("space-typo",),
            # C5-9's widening rides the same rail as step 1's
            # narrowings. Set here rather than left to default so the
            # derived guard exercises it — an empty tuple compared to an
            # empty tuple is a subTest that passes over nothing.
            included_without_named_relation=("space-unnamed",),
            release_id="rel/v1",
            ontology_release="ont/v1", rules_applied=(("contains", "fwd"),))
        after = dedupe(before)
        for f in dataclasses.fields(Audience):
            if f.name in owns:
                continue
            with self.subTest(field=f.name):
                self.assertEqual(getattr(after, f.name),
                                 getattr(before, f.name),
                                 f"dedupe dropped {f.name} — §5.5's "
                                 "visible narrowings must survive their "
                                 "next consumer")

    def test_AN_AUDIENCE_THAT_NAMES_NO_ASSESSMENT_IS_REFUSED(self):
        """A door found `Person` tenant- and card-BLIND: `resolve_people`
        requires a card precisely to bind the read to a card context,
        and **the binding did not survive into the value**, so a caller
        could concatenate two assessments of two different incidents and
        dedupe them into one person-set with no guard at all."""
        with self.assertRaises(ValueError) as caught:
            dedupe(Audience(recipients=(_r("m"),)))
        self.assertIn("card", str(caught.exception))
        with self.assertRaises(ValueError):
            dedupe(Audience(recipients=(_r("m"),), card_id=CARD))
        # …and a bound one works, or "refuses everything" would pass.
        self.assertEqual(len(dedupe(_aud(recipients=(_r("m"),))).people), 1)

    def test_THE_CONJUNCTION_NO_SINGLE_REASON_SUPPORTS_IS_NAMED(self):
        """**The door's own construction.** Reason A: reached CERTAINLY
        on stale housing. Reason B: a FRESH row whose entity came in
        through a doubt edge. Each AND is individually true — some
        reason was certain, some was fresh — but read together they say
        *"certainly here, on fresh data"*, which **no single reason
        supports**. No existing test set two flags on two reasons."""
        mixed = dedupe_recipients((
            _r("m", stale=True),                 # certain, stale
            _r("m", under_doubt=True)))          # fresh, at the margin
        self.assertFalse(mixed[0].under_doubt, "the per-axis reading "
                                               "changed")
        self.assertFalse(mixed[0].stale, "the per-axis reading changed")
        self.assertFalse(
            mixed[0].corroborated_by_one_reason,
            "the summary claims a clean single path where none exists — "
            "an operator reads a fabricated conjunction out of a sealed "
            "trace")
        # …and ONE clean reason is corroboration, or the flag is a
        # constant wearing a fact's clothes.
        self.assertTrue(dedupe_recipients((_r("m", stale=True), _r("m")))[0]
                        .corroborated_by_one_reason)

    def test_A_MEMBER_WHO_ASKED_TO_BE_TOLD_IS_VISIBLE_ON_THE_PERSON(self):
        """The one flag of four not promoted. `Recipient`'s own docstring
        says an operator narrowing must see *"a member who asked to be
        told is not the same fact as a registrar row"* — a surface built
        on `Person`'s fields could not."""
        p = dedupe_recipients((_r("m"), _r("m", source="member.declaration")))
        self.assertTrue(p[0].declared)
        self.assertFalse(dedupe_recipients((_r("m"),))[0].declared)


if __name__ == "__main__":
    unittest.main()
