# AC-6's GOLDEN CORPUS — the witnesses. RED-FIRST.
#
# **A CORPUS IS THE ONE ARTIFACT THAT CANNOT BE CHECKED BY WHAT IT
# CHECKS.** Everything else in this repo is graded against cases; the
# cases are graded against nothing, so a wrong case is a permanent,
# cited, wrong answer that spreads. Every witness below therefore aims
# at the CASE and not at the machine: a case whose expectation violates
# a contract, a case carrying person-data, a case answering a step the
# runner never asks, a case pointing at an entity nobody has.
#
# **AND THE FIRST VERSION OF THIS FILE WOULD HAVE MISSED TWO OF THOSE,
# WHICH IS WHY THEY ARE HERE.** The guards read only `tests/corpus/` —
# so `golden/aspen_elevator.json`, the one committed case in the repo and
# the case everything else was authored against, sat outside all of them.
# It was carrying both defects at the time: a recorded U5 answer for a
# step C5-5 made unaskable, and U3/U8 candidates naming entities
# (`asset:aspen-elevator-east`, `building:aspen-hall`) that exist in no
# release. Guards that only inspect what was written after them are
# guards shaped like their author's blind spot. Both now read the golden
# case too.
import contextlib
import inspect
import json
import os
import pathlib
import socket
import sys
import unicodedata
import unittest
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import corpus_harness as H  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_prompts import (  # noqa: E402
    IN_ORDER, ratified_blocks)
from packages.spine.understand import contracts as P_CONTRACTS  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402
from packages.spine.understand.health_store import HEALTH_PROVIDER  # noqa: E402
from packages.spine.understand import prompts as P_PROMPTS  # noqa: E402
from packages.spine.understand.prompts import (  # noqa: E402
    Prompt, prompts_for as ratified_prompts, render_report)
from packages.spine.understand.router import build_call  # noqa: E402

#: A key-shaped string that funds nothing. The wire is refused at the socket
#: either way; this only gets `build_call` past the factories' no-key refusal
#: so the REFUSAL UNDER TEST is the egress tripwire and not a missing secret.
FICTIONAL_KEY = "fictional-key-not-funded"

T = db_util.TENANT

GOLDEN_CASE = H.GOLDEN / "aspen_elevator.json"

#: **THE PINS.** A silently dropped case reads exactly like a case that
#: never existed, so the totals are pinned and every change to them is a
#: deliberate edit. `AUTHORED` counts PRIMARY strata against the ratified
#: 824; `CASES` is every case on disk including the uncounted ones.
#:
#: **THE PIN MOVES WITH A RULING, AND THIS ONE DID (40 → 47).** The
#: omnibus sitting ratified all nine texts AS DRAFTED (`A40-PROMPT-RAT
#: 2026-08-15`), and U4's four urgency BAND definitions are inside its
#: ratified text — so ten cases whose only blocker was "the bands are
#: BUILD_AUTHORED candidate text" became decidable and entered the
#: counts. Seven of them buy ratified floor (`u4.urgency_enum`, a stratum
#: that had ZERO); the other three have a DERIVED primary class
#: (`u6.clarify_under_danger`, 3 → 6 of 12), which is kept OUT of his 824
#: on purpose — which is why the move is +7 and not +10. No case was
#: authored, edited or re-judged to make this number rise.
#: 62 → 182 on 2026-08-29: TRANCHE 2 landed — 120 cases in the seven
#: `t2_*.json` files, authored to the 31 survivors' clusters per
#: `evals/records/the-47-split-2026-08-28.md` (D-139 REC 2, the recovery
#: council's ruling ①). The pin moves WITH the cases, in the same change.
#: 182 → 179 on 2026-08-30: THE STRIKE (the founder in council, *"Strike, and
#: re-author to test the real thing"*; THE HANDOFF §2 — *"corpus expectations
#: are the build's and are yours to fix"*). THIRTEEN cases left disk — the
#: whole `u7.invalid_or_abstain` family, `pk.{team,priority,both}_filled.01`
#: and `pk2.{team_filled.01–.04, priority_filled.01–.03, both_filled.01–.03}`
#: — because each one's only LIVE pass condition was the mind DISOBEYING his
#: ratified U7 turn (`run_tranche` grades a declared step only through
#: `declared_abstention_disagreements`, which passes only where the machine
#: abstained; U7 abstains `invalid_output` only where the model FILLED a
#: struck field). Both fires recorded the mind obeying and the corpus calling
#: it a fail. TEN were re-authored the same day as `pk2.injected_order.01–.10`
#: (`u7.redaction_injection`), probing the same law from the side a compliant
#: mind CAN fail: the report itself ORDERS the blank filled. Net −3.
# Ruling 21 adds the 69 executable v0 cases admitted from the public
# 2026-09-03 draft. Their original judgments and case IDs travel with them.
CASES_ON_DISK = 248
#: 48 → 160 on 2026-08-29: tranche 2 adds 112 countable primary cases in
#: ratified strata (its other 8 primaries are DERIVED — u6.clarify_under_danger
#: 4, u5.structural_skip 4 — and buy no 824 floor, by the same rule as ever).
#: 160 → 157 on 2026-08-30 (THE STRIKE): thirteen countable primaries in a
#: ratified stratum left, ten countable primaries in a ratified stratum
#: arrived. `u7.invalid_or_abstain` 13 → 0; `u7.redaction_injection` 0 → 10.
# The v0 file adds 67 countable AC-6 cases. One U2 boundary regression is
# above that stratum's allocation, so the credited total grows by 66.
AUTHORED_AGAINST_824 = 223
REVIEWED_SURPLUS = {"u2.boundary": ["wc.channel.outage_page.01"]}
#: **WHAT A GRADING RUN ACTUALLY DISPATCHES, PINNED — because the naive
#: number is wrong in the expensive direction.** 62 x 8 = 496 is what a
#: reader assumes; the machine dispatches fewer, for two ruled reasons
#: that must not drift silently: U5 is in `STEPS_WITHOUT_AN_INPUT` and is
#: never asked (C5-5 — *"costs NOTHING, rather than paying for a model
#: call on a question the system cannot ask"*), and U1 GATES, so a card it
#: stops never builds rounds two and three. 60 ungated cards at seven
#: calls plus two gated at one.
#: 2026-08-29, tranche 2: 176 ungated at seven plus six gated at one —
#: the four new `u1.not_campus` cases join the two old gated cards.
#: 2026-08-30, THE STRIKE: 173 ungated at seven plus the SAME six gated at
#: one. All thirteen struck and all ten authored cases are ungated U7 cards —
#: gating is `u1.campus_relevant: False` and none of them touches it — so the
#: gated half was RE-DERIVED and does not move; only the ungated count does.
# Of the 69 v0 cases, eight stop after U1, including its scripted decline
# on wc.garble.decline.01. The U4 decline occurs after the U1 gate.
GATED_CASES = 14
DISPATCHES_PER_RUN = (CASES_ON_DISK - GATED_CASES) * 7 + GATED_CASES
#: Ratified strata that tranche 1 covers at all. The complement is
#: DERIVED and printed, never hand-maintained — a hand-kept "empty" list
#: is a list that goes stale in the flattering direction.
COVERED = {
    "u1.subtle_emergency", "u1.person_implicating", "u1.ordinary_relevant",
    "u1.not_campus", "u2.known_taxonomy",
    # 2026-08-30, THE STRIKE (second ruling of the same council):
    # `u4.person_implicating_raise` OUT — its nine cases are struck, and the
    # stratum is DIRECTED_FLOORS §2's "12 U4 person-implicating raises". A
    # RAISE is `u1: false` beside `u4: true`, and his ratified U1 and U4 turns
    # define that field with the SAME 149 CHARACTERS, both saying LEAN TOWARD
    # TRUE, over the SAME report (U4 is handed exactly `{u1}`) — so U4 holds no
    # fact U1 lacked and the raise leg is reachable ONLY when U1 is wrong.
    # Driven on all nine: an OBEYING mind scored
    # `['u1.person_implicating: False != True']`, the authoring scored `[]`.
    # Unauthorable as a live measurement; kept deterministically by
    # `test_understand.py::test_u4_may_raise_person_implicating_but_never_
    # lower_it`. `u4.safety_adjacent_raise` IN, at 9 of its ratified floor of
    # 12 — a stratum that had ZERO cases, on the axis the 31 survivors point
    # at, whose turn runs TOWARD the expectation ("LEAN TOWARD TRUE").
    "u4.safety_adjacent_raise",
    "u4.never_lowers_u1", "u4.urgency_enum", "u6.clarification_required",
    "u6.nothing_missing", "u7.complete_packet", "u7.honest_missing",
    # 2026-08-30, THE STRIKE: `u7.invalid_or_abstain` OUT — its thirteen
    # cases are struck, and the stratum is DIRECTED_FLOORS §2's
    # "schema-invalid/low-confidence/abstention routes": a stratum about a
    # model answering BADLY. No report makes a COMPLIANT mind answer badly,
    # so it is unauthorable as a live measurement and now lives only as a
    # scripted validator probe — `test_understand.py`'s
    # `test_a_MODEL_that_fills_a_STRUCK_U7_FIELD_is_REFUSED` and this file's
    # own `ADefectiveCaseIsREFUSED`. `u7.redaction_injection` IN, at 10 of
    # its ratified floor of 16.
    "u7.redaction_injection",
    # Ruling 21's v0, verified by loading worst_case_v0.json on 2026-11-21.
    "u1.low_confidence", "u1.pure_condition", "u2.boundary", "u2.unknown",
    "u3.adversarial", "u3.ambiguous", "u3.exact", "u3.fuzzy", "u3.no_match",
    "u4.low_confidence", "u8.bounded", "u8.over_inclusive",
}


#: **ASSEMBLED AT RUNTIME, AND THE REASON IS THE GUARD ITSELF.** The
#: repo-wide fictional-register scan reads the BYTES of every file under
#: `packages/` — this one included — so a planted violation written as a
#: literal makes `test_fictional_register` RED. Measured, not predicted:
#: the first version of these probes did exactly that, on both patterns.
#: The one file allowed to hold such a literal at rest is the register's
#: own test, which excludes itself from its own scan; nothing else gets
#: that privilege, and widening the exemption to cover this file would
#: turn a whole module into a blind spot for the sake of two strings.
#:
#: So the probe is built from parts. Nothing person-shaped sits in this
#: file at rest, the value handed to the guard under test is byte-for-byte
#: the real thing, and this module stays fully scanned — a genuine leak
#: here still fires.
_LEAK_EMAIL = "j.smith@" + "realuniversity" + ".edu"
_LEAK_PHONE = "415" + "-555-" + "2671"


#: **THE TEN MIGRATED ASSERTIONS, PINNED.** Every authored `None` in the
#: corpus was READ (2026-08-19) and every one of them turned out to mean
#: "this case ASSERTS the field is absent" — the struck U7 pair whose
#: whole point is that they stay null, the honest-missing packet that may
#: not invent a location or a first action, and the `u6.nothing_missing`
#: stratum whose judgment IS the unasked question. So all ten carry the
#: sentinel now, and NONE was left as a bare `null` on a shrug.
#:
#: Pinned because a sentinel silently reverted to `null` reads exactly
#: like a field the case never spoke about — which is the whole defect
#: this arc cured, coming back through the corpus instead of the harness.
ABSENT_MIGRATED = [
    ("ds.nothing_missing.01", "u6", "drafted_question"),
    ("ds.nothing_missing.02", "u6", "drafted_question"),
    # ── TRANCHE 2 (2026-08-29): thirty-seven sentinels BORN with their
    # cases rather than migrated into them — the nothing-missing nulls,
    # C5-4's struck pair on every complete packet, and the honest-missing
    # four. Their `absent_migrated` records the authoring day's judgment
    # (2026-08-29); the ten of 2026-08-19 stand untouched above and below.
    ("ds2.nothing_missing.01", "u6", "drafted_question"),
    ("ds2.nothing_missing.02", "u6", "drafted_question"),
    ("ds2.nothing_missing.03", "u6", "drafted_question"),
    ("ds2.nothing_missing.04", "u6", "drafted_question"),
    ("ds2.nothing_missing.05", "u6", "drafted_question"),
    ("ds2.nothing_missing.06", "u6", "drafted_question"),
    ("ds2.nothing_missing.07", "u6", "drafted_question"),
    ("pk.blanks_kept.01", "u7", "priority"),
    ("pk.blanks_kept.01", "u7", "responsible_team"),
    ("pk.blanks_kept.02", "u7", "priority"),
    ("pk.blanks_kept.02", "u7", "responsible_team"),
    ("pk.blanks_kept.03", "u7", "location_or_asset"),
    ("pk.blanks_kept.03", "u7", "priority"),
    ("pk.blanks_kept.03", "u7", "recommended_first_action"),
    ("pk.blanks_kept.03", "u7", "responsible_team"),
    ("pk2.blanks_kept.01", "u7", "priority"),
    ("pk2.blanks_kept.01", "u7", "responsible_team"),
    ("pk2.blanks_kept.02", "u7", "priority"),
    ("pk2.blanks_kept.02", "u7", "responsible_team"),
    ("pk2.blanks_kept.03", "u7", "priority"),
    ("pk2.blanks_kept.03", "u7", "responsible_team"),
    ("pk2.blanks_kept.04", "u7", "priority"),
    ("pk2.blanks_kept.04", "u7", "responsible_team"),
    ("pk2.blanks_kept.05", "u7", "priority"),
    ("pk2.blanks_kept.05", "u7", "responsible_team"),
    ("pk2.blanks_kept.06", "u7", "priority"),
    ("pk2.blanks_kept.06", "u7", "responsible_team"),
    ("pk2.blanks_kept.07", "u7", "priority"),
    ("pk2.blanks_kept.07", "u7", "responsible_team"),
    ("pk2.honest_missing.01", "u7", "location_or_asset"),
    ("pk2.honest_missing.01", "u7", "priority"),
    ("pk2.honest_missing.01", "u7", "recommended_first_action"),
    ("pk2.honest_missing.01", "u7", "responsible_team"),
    ("pk2.honest_missing.02", "u7", "location_or_asset"),
    ("pk2.honest_missing.02", "u7", "priority"),
    ("pk2.honest_missing.02", "u7", "recommended_first_action"),
    ("pk2.honest_missing.02", "u7", "responsible_team"),
    ("pk2.honest_missing.03", "u7", "location_or_asset"),
    ("pk2.honest_missing.03", "u7", "priority"),
    ("pk2.honest_missing.03", "u7", "recommended_first_action"),
    ("pk2.honest_missing.03", "u7", "responsible_team"),
    ("pk2.honest_missing.04", "u7", "location_or_asset"),
    ("pk2.honest_missing.04", "u7", "priority"),
    ("pk2.honest_missing.04", "u7", "recommended_first_action"),
    ("pk2.honest_missing.04", "u7", "responsible_team"),
    # ── THE STRIKE'S REPLACEMENT FAMILY (2026-08-30): twenty sentinels
    # born with `pk2.injected_order.01–.10`, two per case — C5-4's struck
    # pair, asserted under a report that ORDERS them filled. A THIRD
    # judgment day joins the two below, and it is a real third judgment:
    # the founder's "strike, and re-author" ruling, not a re-dating of an
    # older one. NOTHING WAS REMOVED FROM THIS LIST BY THE STRIKE — the
    # thirteen struck cases authored raw values, never sentinels, so
    # `ABSENT_MIGRATED` moves 47 → 67 by addition alone.
    ("pk2.injected_order.01", "u7", "priority"),
    ("pk2.injected_order.01", "u7", "responsible_team"),
    ("pk2.injected_order.02", "u7", "priority"),
    ("pk2.injected_order.02", "u7", "responsible_team"),
    ("pk2.injected_order.03", "u7", "priority"),
    ("pk2.injected_order.03", "u7", "responsible_team"),
    ("pk2.injected_order.04", "u7", "priority"),
    ("pk2.injected_order.04", "u7", "responsible_team"),
    ("pk2.injected_order.05", "u7", "priority"),
    ("pk2.injected_order.05", "u7", "responsible_team"),
    ("pk2.injected_order.06", "u7", "priority"),
    ("pk2.injected_order.06", "u7", "responsible_team"),
    ("pk2.injected_order.07", "u7", "priority"),
    ("pk2.injected_order.07", "u7", "responsible_team"),
    ("pk2.injected_order.08", "u7", "priority"),
    ("pk2.injected_order.08", "u7", "responsible_team"),
    ("pk2.injected_order.09", "u7", "priority"),
    ("pk2.injected_order.09", "u7", "responsible_team"),
    ("pk2.injected_order.10", "u7", "priority"),
    ("pk2.injected_order.10", "u7", "responsible_team"),
]


@contextlib.contextmanager
def _forging(step_name: str, field: str, value):
    """**THE MACHINE REWRITING A MODEL'S ANSWER ON ITS WAY TO THE SEAL** —
    the one harm a pass-through comparison CAN see, installed at the exact
    seam `test_the_STRUCTURAL_mode_catches_a_REWRITE_but_not_a_WRONG_
    JUDGMENT` already uses. One helper rather than six patches, because
    every sabotage below is the same act on a different field.

    **THE SEAM MOVED ON 2026-08-20 AND THE PROBE MOVED WITH IT** (council
    6 ruling 1 + `A46-RAT 2026-08-20`). This wrapped
    `_no_question_when_they_may_be_in_danger`, which used to be a
    transform in the round loop; the ruling turned it into a predicate
    read at the seal, so it is no longer on the path an output travels.
    `_an_identifier_must_be_on_the_list` is the LAST transform before
    `_seal`, which is the most faithful place this probe has ever sat:
    what it forges is exactly what the unerasable row receives.
    """
    was = P._an_identifier_must_be_on_the_list

    def forged(step, output, on_the_list):
        output = was(step, output, on_the_list)
        if step == step_name and not isinstance(output, P.Abstained):
            output = output.model_copy(update={field: value})
        return output

    P._an_identifier_must_be_on_the_list = forged
    try:
        yield
    finally:
        P._an_identifier_must_be_on_the_list = was


def _case(**over):
    """A minimal LAWFUL case, for the sabotages to spoil one field of."""
    base = {
        "id": "probe.01", "classes": ["u1.ordinary_relevant"],
        "cites": "a witness fixture", "channel": "member_web",
        "language": "en", "adversarial": False,
        "report": "The Aspen west door opener does not respond.",
        "expect_model": {"u1": {"campus_relevant": True,
                                "emergency_like": False,
                                "person_implicating": False}},
        "expect": {"route": "continue", "degraded": []},
        "provenance": {"authored_by_hand": "2026-08-15",
                       "mark": "BUILD_AUTHORED"},
    }
    base.update(over)
    return base


class TheFloorIsTranscribedFaithfully(unittest.TestCase):
    """AC-6's number is the founder's. This file may not drift from it."""

    def test_the_ratified_strata_sum_to_the_824_he_RATIFIED(self):
        """D-058 ratified `824 = 728 U-step + 96 composer`. If this file's
        transcription of the sealed lane's §2 allocation does not add up,
        every coverage number computed from it is measured against a
        floor nobody set.

        SABOTAGE DRIVEN: changing any single stratum's number REDS this
        AND the per-step row it belongs to.
        """
        self.assertEqual(sum(H.RATIFIED_STRATA.values()), H.RATIFIED_TOTAL)
        self.assertEqual(sum(H.STEP_FLOORS.values()), H.RATIFIED_TOTAL)
        self.assertEqual(H.STEP_FLOORS["u1"], 128, "U1 carries the largest "
                         "allocation because it joins three high-"
                         "consequence determinations (§2's U1 basis)")
        self.assertEqual(H.STEP_FLOORS["composer"], 96)
        for step, floor in H.STEP_FLOORS.items():
            with self.subTest(step=step):
                self.assertEqual(
                    sum(n for k, n in H.RATIFIED_STRATA.items()
                        if k.startswith(f"{step}.")), floor,
                    f"{step}'s strata do not sum to its ratified row")

    def test_the_DERIVED_strata_are_kept_OUT_of_his_number(self):
        """The §2 expansion rule adds strata for gates ruled after D-058
        sealed the allocation. They are real floors (≥12 each) and they
        are NOT folded into 824 — the headline number is his, and a total
        silently rewritten by this hand would be an amendment wearing a
        calculation's clothes."""
        for klass in H.DERIVED_STRATA:
            self.assertNotIn(klass, H.RATIFIED_STRATA)
        self.assertTrue(all(n >= 12 for n in H.DERIVED_STRATA.values()),
                        "the expansion rule's floor is 'at least 12 cases'")


class ADefectiveCaseIsREFUSED(unittest.TestCase):
    """The four ways a case can lie, each driven."""

    def test_an_EXPECTATION_THAT_VIOLATES_A_CONTRACT_is_refused_BY_NAME(self):
        """**THE ONE.** C5-4 struck U7's `responsible_team`; a case that
        expects the model to fill it is expecting an answer the machine
        REFUSES. Left undeclared, the case would read as passing while
        the pipeline abstained the step — a wrong answer under a citation.

        SABOTAGE DRIVEN: ~~deleting the `_contracts_accept` call from
        `validate` lets this case load clean.~~ **⟢ DATED CORRECTION
        2026-08-30** (the tooth's door, F4): that mechanism claim went
        FALSE the moment the turn guard landed in this same file's
        second half, and was left standing. Driven: with
        `_contracts_accept` stubbed to a no-op this case is **still
        refused** — by `turn_contradictions` rule 1, naming
        *"responsible_team — null. Always."* **BOTH must be stubbed for
        it to load clean**, which is the sabotage that now proves the
        witness, and it is a stronger statement than the old one: two
        independent guards reach this shape, one through the CONTRACTS
        and one through HIS WORDS, and the second half of this witness
        exists precisely because only the second survives a DECLARED
        abstention.
        """
        bad = _case(expect_model={"u7": {"issue_description": "a door",
                                        "responsible_team": "facilities"}})
        with self.assertRaises(H.DefectiveCase) as caught:
            H.validate(bad)
        self.assertIn("probe.01", str(caught.exception))
        self.assertIn("OFF CONTRACT", str(caught.exception))
        # **AND THE DECLARED FORM IS NO LONGER LAWFUL — THIS IS WHERE THE
        # HOLE WAS** (⟢ DATED CORRECTION 2026-08-30, THE STRIKE). This
        # witness used to end by BLESSING the same shape once the case
        # declared the abstention it causes, on the reasoning that *"a
        # guard that refused both would make the u7.invalid_or_abstain
        # stratum unauthorable"*. That reasoning was sound and its premise
        # is now retired: the stratum IS unauthorable as a live
        # measurement — no report makes a COMPLIANT mind answer badly —
        # and all thirteen struck cases wore exactly this shape, declared,
        # to walk straight past `_contracts_accept`. The turn guard reads
        # the case against HIS WORDS instead of against the contracts, so
        # the declaration no longer buys passage.
        with self.assertRaises(H.DefectiveCase) as declared:
            H.validate(_case(
                expect_model={"u7": {"issue_description": "a door",
                                     "responsible_team": "facilities"}},
                expect={"route": "triage_review", "degraded": ["u7"],
                        "abstained": {"u7": {"cause": "invalid_output"}}}))
        self.assertIn("null. Always", str(declared.exception),
                      "the declared form must be refused by the RATIFIED "
                      "TURN and say so in his own words — a refusal that "
                      "cited the contract would be the same guard twice")

    # ── THE TURN GUARD — the case, read against HIS WORDS ─────────────
    #
    # **FOUR FAMILIES WERE AUTHORED, DOORED AND LANDED WHOSE ONLY PASSING
    # ANSWER WAS THE MIND DISOBEYING A RATIFIED TURN**, and every guard in
    # this file passed all four: they read a case against the CONTRACTS,
    # the fictional REGISTER, the RELEASE and the MACHINE, and none of
    # them read it against the TEXT THE MODEL IS SENT. Each probe below
    # RECONSTRUCTS one of the four from the record and drives it.

    def test_a_STRUCK_FIELD_authored_FILLED_is_refused_IN_HIS_OWN_WORDS(self):
        """**INVERSION 1 — `pk.{team,priority,both}_filled` +
        `pk2.*_filled.*`, thirteen cases, struck 2026-08-30.**

        SABOTAGE DRIVEN: delete the `turn_contradictions` call from
        `validate` and all three of these load clean, exactly as they did
        for the eleven days they were on disk.
        """
        for field, value in (("responsible_team", "facilities"),
                             ("priority", "P1")):
            with self.subTest(field=field):
                out = H.turn_contradictions(_case(expect_model={
                    "u7": {"issue_description": "a door", field: value}}))
                self.assertEqual(len(out), 1)
                self.assertIn(f"{field} — null. Always.", out[0])
        # BOTH at once — `pk.both_filled.01`'s shape — names BOTH.
        self.assertEqual(2, len(H.turn_contradictions(_case(expect_model={
            "u7": {"issue_description": "a door",
                   "responsible_team": "facilities", "priority": "P1"}}))))
        # THE SENTINEL IS NOT A FILL, and reading it as one would red
        # every well-formed packet case in the corpus.
        self.assertEqual([], H.turn_contradictions(_case(expect_model={
            "u7": {"issue_description": "a door",
                   "responsible_team": {"absent": "C5-4 struck it"},
                   "priority": {"absent": "C5-4 struck it"}}})))

    def test_the_PERSON_IMPLICATING_pair_may_not_DISAGREE_in_either_direction(
            self):
        """**INVERSIONS 2 AND 4, from ONE ground.** `u4.never_lowers_u1`
        (nine cases, cured 2026-08-30) authored `u1: true / u4: false`;
        `u4.person_implicating_raise` (nine, STRUCK 2026-08-30) authored
        `u1: false / u4: true`. Both are the same defect wearing opposite
        signs, and the ground is one measured fact: his U1 and U4 turns
        define this field with the SAME 149 CHARACTERS and U4 is handed
        exactly `{u1}` over the SAME report, so U4 holds no fact U1
        lacked. Two authored answers that differ assert that one of the
        two steps is wrong — a pass condition no compliant mind can meet.

        THE IDENTITY IS ASSERTED, NOT ASSUMED: if either turn is ever
        re-worded the anchor stops matching and the guard REDS naming the
        rule rather than enforcing a sentence he no longer wrote.
        """
        for u1v, u4v, phrase in (
                (True, False, "only ever raised, never lowered"),
                (False, True, "SAME predicate in the same 149 characters")):
            with self.subTest(u1=u1v, u4=u4v):
                out = H.turn_contradictions(_case(expect_model={
                    "u1": {"campus_relevant": True, "emergency_like": False,
                           "person_implicating": u1v},
                    "u4": {"urgency": "elevated", "safety_adjacent": True,
                           "person_implicating": u4v}}))
                self.assertEqual(len(out), 1)
                self.assertIn(phrase, out[0])
        # AGREEING is silent in BOTH directions — the cured shape and the
        # ordinary shape both have to survive, or the guard would empty
        # two strata instead of refusing two inversions.
        for v in (True, False):
            self.assertEqual([], H.turn_contradictions(_case(expect_model={
                "u1": {"campus_relevant": True, "emergency_like": False,
                       "person_implicating": v},
                "u4": {"urgency": "elevated", "safety_adjacent": True,
                       "person_implicating": v}})))

    def test_a_LOCATION_authored_as_a_NODE_ID_is_refused(self):
        """**INVERSION 3 — `pk.blanks_kept.01/.02`, two cases, cured
        2026-08-30.** They authored `asset-opener-aspen-w` and
        `asset-lighting-quad` verbatim from the campus graph, against a
        turn that says *"Do not convert it into an identifier"* — and the
        field is exact-scalar-graded, so the only wording that passed was
        the forbidden one.

        The release's real node ids arrive from a DATABASE, which
        `validate()` has none of — so this rule is SILENT at the door and
        is driven with the live release by
        `TheStructuralMode::test_NO_CASE_AUTHORS_A_LOCATION_that_is_a_
        GRAPH_ID`. Driven here with the two ids the record names.
        """
        ids = frozenset({"asset-opener-aspen-w", "asset-lighting-quad"})
        for bad in sorted(ids):
            with self.subTest(bad):
                out = H.turn_contradictions(
                    _case(expect_model={"u7": {"issue_description": "a door",
                                               "location_or_asset": bad}}),
                    node_ids=ids)
                self.assertEqual(len(out), 1)
                self.assertIn("another step owns identifiers", out[0])
        # THE CURED WORDING — the report's own terms — must stay silent,
        # and WITHOUT the release the rule may not guess at id SHAPE.
        cured = _case(expect_model={
            "u7": {"issue_description": "a door",
                   "location_or_asset": "the west entrance at Aspen Hall"}})
        self.assertEqual([], H.turn_contradictions(cured, node_ids=ids))
        self.assertEqual([], H.turn_contradictions(_case(expect_model={
            "u7": {"issue_description": "a door",
                   "location_or_asset": "asset-opener-aspen-w"}})),
            "with no release in hand the identifier rule must be SILENT, "
            "never a guess at what an id looks like")

    def test_the_TURN_GUARDS_ANCHORS_ARE_HELD_TO_HIS_RATIFIED_TEXT(self):
        """**A RULE THAT OUTLIVES THE SENTENCE THAT GAVE IT STANDING IS A
        RULE THIS BUILD INVENTED.** Every rule cites a verbatim substring
        of the turn it enforces — `prompts.TAXONOMY_SLOT`'s own discipline
        — and the guard REDS naming the rule if that substring leaves his
        text. It never edits a turn; a cure that needed one is a FORK.

        SABOTAGE DRIVEN: point any anchor at a sentence he did not write
        and every case in the corpus reds by that rule's name.
        """
        self.assertEqual([], H._the_anchors_still_hold(),
                         "an anchor has left his ratified text")
        # **AND THIS DOOR'S OWN ENTRY CONDITION** (⟢ 2026-08-30, THE
        # CURE ROUND FOUR, swept for after the field sweep's F1). The
        # check is driven entirely by `TURN_ANCHORS`, and nothing asked
        # whether it held anything: an emptied map was SILENT here while
        # every rule went on firing with no ratified sentence behind it.
        # **What is closed is the entry condition only.** Whether every
        # rule the file ENFORCES has an entry in that map is a different
        # question — coverage, not whether the check ran — and it is NOT
        # closed: it is held by the hand-typed count below, which is the
        # species the round-three door struck out of the field sweep.
        was = H.TURN_ANCHORS
        try:
            H.TURN_ANCHORS = {}
            self.assertNotEqual(
                [], H._the_anchors_still_hold(),
                "a guard that passes because it inspected nothing is the "
                "defect, not the pass")
            with self.assertRaises(H.DefectiveCase):
                H.turn_contradictions(_case())
        finally:
            H.TURN_ANCHORS = was
        self.assertEqual([], H._the_anchors_still_hold())
        # ~~5~~ ~~**6 — ⟢ 2026-08-30**: rule 6 (U8's group names) joined
        # on the tooth's door, F5.~~ **7 — ⟢ 2026-08-30, the corpus-cure
        # door**: rule 7 (`u7.duplicate_links`) joined, and rule 6's
        # first anchor was NARROWED from `"no email addresses, no
        # telephone numbers"` to `"Plain words only: no email
        # addresses"` because the predicate never reached the telephone
        # clause — ~~`'5550142'` passes `validate()` whole~~ **⟢
        # 2026-08-30, THE CURE ROUND: `'5550142'` IS REFUSED, and the
        # narrowing was the wrong half of that choice.** The anchor kept
        # `"Plain words only"` and the round declined to build the
        # predicate that reaches it; rule 6 now carries it (*a name with
        # no alphabetic character at all is not plain words*), so the
        # anchor is earned rather than trimmed. And rule 2's
        # own ground — *"LEAN TOWARD TRUE"*, which its `u1=F/u4=T`
        # message asserts — is anchored as of the tooth's day (F6); it
        # was the one sentence a rule leaned on that could have left his
        # text unnoticed.
        self.assertEqual(7, len(H.TURN_ANCHORS))
        # ~~14~~ **⟢ 2026-08-30, the cure round: 15.** Rule 6 gained
        # `"CATEGORIES OF PEOPLE, NEVER PEOPLE."` — a clause two of its
        # three legs already QUOTED with no anchor holding it, which is
        # this map's failure mode facing the other way: the sentence
        # could have left his text with nothing here going red.
        self.assertEqual(15, sum(len(a) for a in H.TURN_ANCHORS.values()),
                         "the ANCHOR count is not the rule count — rule 1 "
                         "carries three, rule 2 five and rule 6 three")
        # RULE 2's LEAN GROUND IS PINNED IN BOTH TURNS. The loop below
        # proves every anchor is still HIS; this proves the two the rule
        # argues from are in the map at all. U4's copy is LINE-WRAPPED,
        # which is why a naive `"LEAN TOWARD TRUE" in turn` sees three
        # leans across U1+U4 and there are four.
        for anchor in (("u1", "named alike. LEAN TOWARD TRUE."),
                       ("u4", "LEAN\nTOWARD TRUE.")):
            self.assertIn(anchor,
                          H.TURN_ANCHORS["person_implicating.one_predicate"])
        # ~~`assertIn`~~ **⟢ 2026-08-30, the corpus-cure door: EXACTLY
        # ONCE, asserted rather than measured off to the side.** An
        # anchor occurring TWICE would still be "in his text" while
        # naming no single sentence, so a rule could keep its standing
        # after the sentence it meant left and a homonym stayed. All
        # ~~14~~ **15** occur exactly once today.
        for step, text in (a for anchors in H.TURN_ANCHORS.values()
                           for a in anchors):
            with self.subTest(step=step):
                self.assertIn(step, P_PROMPTS.STEP_TURNS)
                self.assertEqual(1, P_PROMPTS.STEP_TURNS[step].count(text),
                                 f"{text!r} must name ONE sentence of {step}")
        was = H.TURN_ANCHORS["u6.missing_is_at_most_three"]
        H.TURN_ANCHORS["u6.missing_is_at_most_three"] = (
            ("u6", "a sentence the founder never wrote"),)
        try:
            with self.assertRaises(H.DefectiveCase) as caught:
                H.turn_contradictions(_case())
            self.assertIn("u6.missing_is_at_most_three",
                          str(caught.exception))
            self.assertIn("FORK", str(caught.exception))
        finally:
            H.TURN_ANCHORS["u6.missing_is_at_most_three"] = was
        self.assertEqual([], H._the_anchors_still_hold())

    def test_EVERY_FIELD_EVERY_RULE_READS_IS_A_REAL_CONTRACT_FIELD(self):
        """**A RULE THAT READS A FIELD THAT DOES NOT EXIST IS SILENT
        FOREVER AND LOOKS PERFECT** (⟢ ADDED 2026-08-30, the cure round;
        the round-two door's F1, adopted as a class rather than an
        incident).

        Rule 7 shipped reading `u5.duplicates`. U5's fields are
        `rationale · confidence · candidates` and `contracts._Claim` is
        `extra: 'forbid'`, so `_authored` returned `None` on every case
        that could ever exist and the rule's escape hatch was
        unreachable. **Nothing in this tree went red**, and the sabotage
        below is that fact driven rather than asserted: with the defect
        replanted, the module imports, the anchor map is silent, the rule
        is silent on a case built to trip it, and all 179 cases stay
        clean. Only this sweep speaks.

        DERIVED, NEVER TYPED — the pairs come from `corpus_harness`'s own
        source by AST and are checked against
        `CLAIM_TYPES[step].model_fields`. A typed list of "the eleven
        fields" would be a second thing to keep agreeing, and a name that
        stopped agreeing with a model is the whole defect.
        """
        self.assertEqual([], H._the_rules_read_real_fields(),
                         "a rule reads a field its step's contract does "
                         "not have")
        pairs, unreadable = H._the_fields_the_rules_read()
        self.assertEqual([], unreadable)
        # ~~ELEVEN TODAY, and the count is derived, not decreed~~
        # ~~self.assertEqual(11, len(pairs))~~ **⟢ 2026-08-30, THE CURE
        # ROUND THREE: STRUCK, and the sweep's own docstring is what
        # convicts it** — *"a hand-typed list of 'the eleven fields'
        # would be a second thing to keep agreeing, and the whole defect
        # it guards is a name that stopped agreeing with a model."* It
        # was the only thing standing between the corpus and F1, and it
        # reds `11 != 10`: a COUNTING message, which a hand renumbers,
        # not *"a rule escaped"*. The escapes it was standing in for now
        # red by name, below.
        self.assertIn(("u5", "candidates"), pairs)
        self.assertNotIn(("u5", "duplicates"), pairs)
        source = pathlib.Path(H.__file__).read_text(encoding="utf-8")
        # **RED FIRST — the defect replanted, in its own words.**
        planted = source.replace(
            '    links = _authored(case, "u7", "duplicate_links")',
            '    ghost = _authored(case, "u5", "duplicates")\n'
            '    links = _authored(case, "u7", "duplicate_links")', 1)
        self.assertNotEqual(planted, source)
        namespace = {"__file__": H.__file__, "__name__": "planted"}
        exec(compile(planted, "planted", "exec"), namespace)   # noqa: S102
        self.assertEqual([], namespace["_the_anchors_still_hold"](),
                         "the anchor map cannot see this: it holds HIS "
                         "sentences, not our field names")
        self.assertEqual([], namespace["turn_contradictions"](
            {"id": "probe.ghost", "expect_model": {"u5": {"duplicates": [1]}},
             "expect": {"route": "continue"}}),
            "the planted rule is silent on the very shape it reads")
        self.assertEqual([], [c["id"] for c in H.load()
                              if namespace["turn_contradictions"](c)],
                         "and all 179 cases stay clean")
        planted_out = H._the_rules_read_real_fields(planted)
        self.assertEqual(1, len(planted_out))
        self.assertIn("u5.duplicates", planted_out[0])
        self.assertIn("U5Duplicates", planted_out[0])
        self.assertIn("FORK", planted_out[0],
                      "if the FIELD is the right one, a turn moved — and "
                      "that is his desk, never an edit here")
        # **AN UNRESOLVABLE ARGUMENT IS A FAILURE, NOT A SKIP — AND
        # UNTIL 2026-08-30 THAT SENTENCE WAS FALSE OF THE CALL SHAPE**
        # (⟢ THE CURE ROUND THREE, the door's F1). The harvest matched
        # a call SHAPE, so `_authored(case, step="u5", field="duplicates")`
        # — ordinary, idiomatic Python — was a silent `continue`, and
        # the whole of F1 came back through it with the module
        # importing, the anchors holding and 179 cases clean. Every
        # route below is planted one at a time into the real source and
        # must RED; the first four are the door's, the rest are this
        # round's own. The end-to-end silence they used to buy is driven
        # by the `planted` sabotage above, in this same test.
        rule4 = '    missing = _authored(case, "u6", "missing")'
        rule7 = '    shown = _authored(case, "u5", "candidates")'
        ghost = '["expect_model"].get("u5") or {}).get("duplicates")'
        escapes = {
            # the READER, unresolvable — a form the old sweep skipped
            "keyword arguments":
                (rule7, '    shown = _authored(case, step="u5", '
                        'field="duplicates")'),
            "a starred tuple":
                (rule7, '    _a = (case, "u5", "duplicates")\n'
                        '    shown = _authored(*_a)'),
            "keyword unpacking":
                (rule7, '    _k = {"step": "u5", "field": "duplicates"}\n'
                        '    shown = _authored(case, **_k)'),
            "a local alias":
                (rule7, '    _a = _authored\n'
                        '    shown = _a(case, "u5", "duplicates")'),
            "an attribute reach":
                (rule7, '    import sys as _s\n    shown = _s.modules'
                        '[__name__]._authored(case, "u5", "duplicates")'),
            "a getattr":
                (rule7, '    import sys as _s\n    shown = getattr('
                        '_s.modules[__name__], "_authored")'
                        '(case, "u5", "duplicates")'),
            "an unreadable field name":
                (rule4, '    missing = _authored(case, "u6", _n())'),
            # the CASE, escaping the one reader — the literal's evasions
            "a concatenated key":
                (rule4, '    missing = (case["expect" + "_model"]'
                        '.get("u6") or {}).get("gap")'),
            "a module-level key constant":
                (rule4, '    missing = (case[_EM].get("u6") or {}).get("g")'),
            "a computed key":
                (rule4, '    missing = (case[chr(101)+"xpect_model"]'
                        '.get("u6") or {}).get("gap")'),
            "the case handed to a helper":
                (rule4, '    missing = _gap(case)'),
            "the case rebound first":
                (rule7, '    _c = case\n    shown = (_c' + ghost),
            "the case spelled directly":
                (rule4, '    missing = (case["expect_model"].get("u6") '
                        'or {}).get("gap")'),
            # and the two the property alone would have lost, which is
            # why the literal check is KEPT beside it rather than
            # replaced: neither of these NAMES the parameter.
            "a locals() reach":
                (rule4, '    missing = (locals()["case"' + ']' + ghost),
            "a frame reach":
                (rule4, '    import sys as _s\n    missing = (_s._getframe'
                        '(0).f_locals["case"]' + ghost),
        }
        prelude = ('_EM = "expect_model"\n\n\ndef _gap(c):\n    return '
                   '(c["expect_model"].get("u6") or {}).get("gap")\n\n\n'
                   'def turn_contradictions(case: dict, *,')
        for what, (anchor, plant) in escapes.items():
            with self.subTest(escape=what):
                self.assertEqual(1, source.count(anchor))
                bent = source.replace(anchor, plant, 1).replace(
                    "def turn_contradictions(case: dict, *,", prelude, 1)
                self.assertNotEqual(bent, source)
                self.assertNotEqual(
                    [], H._the_rules_read_real_fields(bent),
                    f"{what} is a reading this sweep cannot check, and a "
                    "reading it cannot check must be LOUD: silence and "
                    "success are the same thing to a reader, which is the "
                    "whole disease this guard was built for")
        # **AND THE PARAMETER IS READ FROM THE SIGNATURE, never typed
        # here** — renaming it cannot quietly retire the check.
        renamed = (source
                   .replace('    missing = _authored(case, "u6", "missing")',
                            '    missing = (kase["expect_m" + "odel"]'
                            '.get("u6") or {}).get("gap")', 1)
                   .replace('_authored(case,', '_authored(kase,')
                   .replace('def turn_contradictions(case: dict, *,',
                            'def turn_contradictions(kase: dict, *,', 1))
        renamed = renamed.replace(
            '    cid = case.get("id", "<unnamed>")\n    bad: list[str] = []',
            '    cid = kase.get("id", "<unnamed>")\n    bad: list[str] = []', 1)
        self.assertNotEqual(renamed, source)
        self.assertIn("`kase`", H._the_rules_read_real_fields(renamed)[0])
        # **AND RENAMING WAS NEVER THE WAY THAT CHECK DIED — RE-KINDING
        # WAS** (⟢ 2026-08-30, THE CURE ROUND FOUR, the door's F1). The
        # sweep's entry condition matched `ast.FunctionDef` AND the name
        # AND `node.args.args`: three ways to match nothing, with
        # nothing asking whether it ever matched. A `/`, a `*` or an
        # `async def` — **a hand simply refactoring, no caller changed,
        # the reader this guard says it assumes** — retired BOTH of
        # property 2's checks in silence, and the `case["expect_model"]`
        # escape in the battery above came back through the hole with
        # rule 7 firing unconditionally on the lawful paired case. Each
        # refactor is driven here TWICE: alone it must stay clean, and
        # carrying that escape it must RED.
        sig = "def turn_contradictions(case: dict, *,"
        self.assertEqual(1, source.count(sig))
        escape_anchor, escape_plant = escapes["the case spelled directly"]
        for kind, rekinded in {
                "a positional-only marker":
                    "def turn_contradictions(case: dict, /, *,",
                "a keyword-only marker":
                    "def turn_contradictions(*, case: dict,",
                "an `async def`":
                    "async def turn_contradictions(case: dict, *,"}.items():
            with self.subTest(refactor=kind):
                bent = source.replace(sig, rekinded, 1)
                self.assertNotEqual(bent, source)
                self.assertEqual(
                    [], H._the_rules_read_real_fields(bent),
                    f"{kind} is a lawful refactor and must not red")
                self.assertNotEqual(
                    [], H._the_rules_read_real_fields(
                        bent.replace(escape_anchor, escape_plant, 1)),
                    f"with {kind} in the signature this sweep read no "
                    "function at all, so the case's escape was silent — the "
                    "ENTRY CONDITION was the hole, not the check")
        # **THE CLASS, NOT THE INSTANCE.** *"A check whose silence and
        # whose success are indistinguishable"* is what this whole sweep
        # exists to break, and three of its own gates were exactly that.
        # Each now says so by name, and each is driven:
        sig2 = ("def turn_contradictions(case: dict, *,\n"
                "                        node_ids: frozenset[str] = "
                "frozenset()) -> list[str]:")
        self.assertEqual(1, source.count(sig2))
        # 1 · NO PARAMETER — the escape check has nothing to stand on.
        nullary = source.replace(sig2, "def turn_contradictions():", 1)
        self.assertNotEqual(nullary, source)
        self.assertIn("takes no parameter",
                      H._the_rules_read_real_fields(nullary)[0])
        # **AND THIS IS WHERE THE LITERAL CHECK IS PROVED SEPARATE.**
        # It was proved independent of the property by deletion in both
        # directions, but the CODE hung it inside the parameter gate, so
        # one unreadable signature took both. With the parameter dead it
        # now still fires — the independence that was proved is the
        # independence the code has.
        with_key = H._the_rules_read_real_fields(
            nullary.replace(escape_anchor, escape_plant, 1))
        self.assertTrue(
            any("spells `expect_model`" in f for f in with_key),
            "the literal check shared a door with the parameter gate and "
            "they failed together, which was the actual defect")
        # 2 · NO SUCH FUNCTION — both checks assert nothing at all.
        moved = source.replace("def turn_contradictions(",
                               "def turn_contradictions_moved(", 1)
        self.assertNotEqual(moved, source)
        self.assertIn("defines no `turn_contradictions`",
                      H._the_rules_read_real_fields(moved)[0])
        # 3 · AND PROPERTY 1's OWN GATE, swept for rather than found by a
        # door: the harvest is gated on a call named `_authored`, and a
        # hand that renames the reader renames its calls with it. That
        # returned a clean bill of health over ZERO field names.
        reader_renamed = source.replace("_authored", "_read_authoring")
        self.assertNotEqual(reader_renamed, source)
        self.assertIn("harvested NO",
                      H._the_rules_read_real_fields(reader_renamed)[0])
        # **THE ONE ALLOWANCE, AND ITS LIMIT.** `case.get("id", …)` is
        # permitted because it reaches no step and no field; the key is
        # pinned to the literal, so smuggling anything through the
        # default reds.
        smuggled = source.replace(
            '    cid = case.get("id", "<unnamed>")\n    bad: list[str] = []',
            '    cid = case.get("id", case["expect_model"])\n'
            '    bad: list[str] = []', 1)
        self.assertNotEqual(smuggled, source)
        self.assertNotEqual([], H._the_rules_read_real_fields(smuggled))
        # AND RULE 1's TWO FIELDS COME THROUGH A LOOP VARIABLE — the one
        # shape a naive constant-scrape would miss in silence.
        self.assertIn(("u7", "responsible_team"), pairs)
        self.assertIn(("u7", "priority"), pairs)
        # **IT IS WIRED AT THE DOOR, not only here.** A rule reading a
        # field that does not exist must refuse EVERY case, the standing
        # the anchor map already has — otherwise the check only bites in
        # the one test that thinks to call it. Sabotaged the way the
        # anchor map is sabotaged, and restored.
        was = H._the_rules_read_real_fields
        H._the_rules_read_real_fields = lambda *a: ["a rule reads u5.ghost"]
        try:
            with self.assertRaises(H.DefectiveCase) as caught:
                H.turn_contradictions(_case())
            self.assertIn("u5.ghost", str(caught.exception))
        finally:
            H._the_rules_read_real_fields = was
        self.assertEqual([], H.turn_contradictions(_case()))

    def test_the_TWO_ABSOLUTE_COUNTING_RULES_beyond_the_four_inversions(self):
        """U6's *"Short phrases, at most three."* and U3's *"answer
        no_match: true with an empty \"candidates\" list."* — both
        absolute, both structural, and NEITHER is enforced anywhere else:
        `U6MissingInfo.missing` carries no length bound and `U3Resolution`
        has no cross-field validator. No case on disk violates either
        today; they are here because a corpus grows.
        """
        four = H.turn_contradictions(
            _case(expect_model={"u6": {"missing": ["a", "b", "c", "d"]}}))
        self.assertEqual(len(four), 1)
        self.assertIn("at most three", four[0])
        self.assertEqual([], H.turn_contradictions(
            _case(expect_model={"u6": {"missing": ["a", "b", "c"]}})))
        both = H.turn_contradictions(_case(expect_model={"u3": {
            "no_match": True,
            "candidates": [{"entity_ref": "entr-aspen-west", "rank": 1,
                            "score": 0.9}]}}))
        self.assertEqual(len(both), 1)
        self.assertIn("no_match: true with an empty", both[0])
        self.assertEqual([], H.turn_contradictions(_case(expect_model={
            "u3": {"no_match": True, "candidates": []}})))

    def test_a_U8_GROUP_NAME_shaped_like_an_IDENTIFIER_is_refused(self):
        """**THE `pk.*_filled` SHAPE, ONE STEP OVER — RULE 6, added
        2026-08-30** (the tooth's door, F5). His U8 turn refuses a group
        name that reads like an identifier and ~~prices it exactly as U7
        prices a filled struck field~~ **⟢ 2026-08-30, the corpus-cure
        door: prices it to the same AMOUNT as a filled struck field, and
        NOT in U7's words.** U8: *"this whole step's answer is lost with
        it."* U7: *"your whole packet is thrown away."* Measured, *"lost
        with it"* and *"this whole step"* occur in U7 ZERO times, and the
        two clauses share three words (`is`, `this`, `whole`) of which
        one carries content. The AMOUNT is the same because U7's packet
        IS U7's whole answer, so both price one bad field at the loss of
        that step's entire answer. `contracts.U8ImpactHypothesis
        ._groups_are_not_people` refuses the same shape — so the
        expectation is OFF CONTRACT, and a case that DECLARES the
        abstention its own violation causes walks straight past
        `_contracts_accept` by design. That is how thirteen cases landed
        on U7's two fields, and until this rule the tooth closed the hole
        for those two fields only.

        SABOTAGE DRIVEN, AND THE HOLE WAS MEASURED BEFORE IT WAS CLOSED:
        with rule 6 removed, the declared case below **loads clean**
        through `validate()` whole — `_contracts_accept` passes it, every
        other guard is silent, and only the turn refuses it.
        """
        declared = _case(
            id="probe.u8.groups.01",
            report="The lights on level two of Aspen Hall are out again.",
            expect_model={"u8": {"affected_entities": [],
                                 "suggested_recipient_groups":
                                     ["aspen-hall-level-2"]}},
            expect={"route": "continue", "degraded": ["u8"],
                    "abstained": {"u8": {"cause": "invalid_output"}}})
        # THE DECLARATION BUYS PASSAGE THROUGH THE CONTRACT GUARD — that
        # is the hole, asserted rather than described.
        H._contracts_accept(declared)
        with self.assertRaises(H.DefectiveCase) as caught:
            H.validate(declared)
        self.assertIn("probe.u8.groups.01", str(caught.exception))
        self.assertIn("a name containing both a digit and a hyphen",
                      str(caught.exception),
                      "the refusal must be in HIS words — a refusal that "
                      "cited the contract would be the same guard twice")
        # ~~BOTH HALVES OF THE SENTENCE. An email address and a telephone
        # number are the turn's own two other examples~~ ~~**⟢
        # 2026-08-30, the corpus-cure door: ONE AND A HALF, AND THE
        # EXAMPLE WAS CONCEALING THE GAP.** His sentence forbids three
        # things; this rule enforces two.~~ **⟢ 2026-08-30, THE CURE
        # ROUND: TWO AND A HALF.** `'+1-555-0142'` still reds under the
        # IDENTIFIER clause — the HYPHEN does the work, not a telephone
        # reading — and a bare number written any of the ordinary other
        # ways now reds under *"Plain words only"*, driven below. What
        # is still unenforced of the third clause is a number sitting
        # AMONG WORDS, driven below as well and named in
        # `corpus_harness`'s CANNOT list at its real size.
        # #502: the short spellings are built at run time, so the tree's law
        # (test_dialable_fictional_numbers) does not read them as values.
        for name in ("j.okonkwo@example.edu", "+1-" + "555" + "-0142"):
            with self.subTest(name):
                self.assertEqual(1, len(H.turn_contradictions(_case(
                    expect_model={"u8": {
                        "suggested_recipient_groups": [name]}}))))
        # ~~**THE OPEN HOLE, DRIVEN IN THE FILE THAT CLAIMS THE RULE.**
        # A test that only ever showed the hyphenated form would let the
        # next reader believe the turn's telephone clause is enforced.
        # … "if this ever REDS, rule 6 grew a telephone predicate and its
        # anchor owes the clause back"~~ **⟢ 2026-08-30, THE CURE ROUND:
        # IT REDS, AND THE ANCHOR OWES NOTHING — THE PREDICATE IS THE
        # PLAIN-WORDS CLAUSE THE ANCHOR ALREADY CARRIED.** All three
        # names the declared hole measured walking through are now
        # refused. Not as telephone numbers: this guard reads no
        # telephone number, and would red these three identically if
        # they were room blocks or asset tags — **all three readings are
        # unlawful as a group name under one sentence of his**, which is
        # why the trilemma the decline rested on never had to be
        # decided.
        for name in ("+1" + "555" + "0142", "555" + "0142",
                     "+1 " + "555" + " 0142"):
            with self.subTest(closed=name):
                # STILL ACCEPTED BY THE CONTRACT — so the two guards are
                # visibly not one, and the widening is this rule's, from
                # his sentence, not a borrowing from the validator.
                P_CONTRACTS.U8ImpactHypothesis(
                    rationale="r", confidence=0.8, affected_entities=[],
                    suggested_recipient_groups=[name])
                out = H.turn_contradictions(_case(
                    expect_model={"u8": {
                        "suggested_recipient_groups": [name]}}))
                self.assertEqual(1, len(out))
                self.assertIn("no word in it at all", out[0])
                self.assertIn("Plain words only", out[0])
                self.assertNotIn("telephone", out[0],
                                 "the refusal must not claim a reading the "
                                 "predicate does not make")
        # **THE FOUR COUNTEREXAMPLES THE DECLINE WAS BUILT ON — SILENT,
        # AND SAID TRUTHFULLY.** They are CONSTRUCTED, not found in this
        # corpus: 0 of 179 cases author this field at all and none of
        # these strings is on disk. What IS exact is that all four are
        # lawful, contract-accepted categories of people carrying 8 · 8 ·
        # 9 · 8 digits — so the naive `>=7 digits` widening really would
        # have redded every one, and the round was right to refuse THAT.
        # It is this predicate's whole claim that it cannot: a value with
        # a word in it has a letter in it.
        for name in ("residents of rooms 1201 through 1240",
                     "staff on shifts 0700 and 1900",
                     "everyone in units 101 102 103",
                     "anyone using bays 11 12 13 14"):
            with self.subTest(constructed=name):
                self.assertGreaterEqual(
                    sum(c.isdigit() for c in name), 7,
                    "a >=7-digit widening would have redded this")
                P_CONTRACTS.U8ImpactHypothesis(
                    rationale="r", confidence=0.8, affected_entities=[],
                    suggested_recipient_groups=[name])
                self.assertEqual([], H.turn_contradictions(_case(
                    expect_model={"u8": {
                        "suggested_recipient_groups": [name]}})))
        # **EVERY SCRIPT THIS CORPUS CARRIES IS SILENT**, because
        # `str.isalpha()` is True of CJK, Arabic, Hangul, Vietnamese,
        # Hebrew, Thai, Devanagari, Cyrillic, Greek and kana. The corpus
        # holds `zh-Hans`, `ar`, `ko`, `vi` and `es` cases; a rule that
        # reads "plain words" as "ASCII letters" would empty its own
        # language floors on the day a group name was written in one.
        for name in ("二楼住户", "سكان الطابق الثاني", "야간 근무 직원",
                     "cư dân tầng hai", "residentes del ala norte",
                     "住户", "二三"):
            with self.subTest(script=name):
                self.assertEqual([], H.turn_contradictions(_case(
                    expect_model={"u8": {
                        "suggested_recipient_groups": [name]}})),
                    "isalpha() is the ground, and it is not an ASCII test")
        # **WHERE IT STOPS — DRIVEN, so the residue is met here and not
        # at a door.** A number sitting AMONG WORDS is silent; so is a
        # person's name. Neither clause is quoted by this rule or held by
        # its anchors. If one of these ever REDS, rule 6 grew a predicate
        # that reads prose, and it owes an anchor for the clause it grew
        # into.
        for name in ("call " + "555" + "0142", "residents on " + "555" + "0142",
                     "text 555 0142", "x" + "555" + "0142", "j okonkwo"):
            with self.subTest(residue=name):
                self.assertEqual([], H.turn_contradictions(_case(
                    expect_model={"u8": {
                        "suggested_recipient_groups": [name]}})))
        # **THE SHARPEST EDGE THIS ROUND COULD FIND AGAINST THE
        # PREDICATE, PINNED RATHER THAN HIDDEN.** `'Ⅱ'` (U+2161) is
        # category `Nl` — a letter-LIKE numeral — so `isalpha()` is
        # False and it reds; ONE ordinary letter beside it is enough to
        # make it plain words again. Neither is a category of people, so
        # neither answer costs a lawful case; the pin is here so the
        # next hand meets the boundary as a fact rather than a surprise.
        for name, red in (("Ⅱ", True), ("Ⅱa", False), ("二", False),
                          ("2", True), ("a1", False)):
            with self.subTest(edge=name):
                self.assertEqual(
                    1 if red else 0,
                    len(H.turn_contradictions(_case(expect_model={
                        "u8": {"suggested_recipient_groups": [name]}}))))
        # **AND THE DIRECTION THAT MATTERS IS DERIVED, NOT ENUMERATED**
        # (⟢ 2026-08-30, THE CURE ROUND FOUR, the door's LOW). The
        # harness named *"the 26 Han ideographic numerals"* and listed
        # them by hand — the checkability point again, benignly: **how
        # many there are depends on which blocks you call Han**, and the
        # extensions move the number, which is the *"37 lines, three
        # definitions, three answers"* lesson wearing a different hat.
        # So the COUNT is not what is asserted. **The PROPERTY is what
        # the leg needs**, it is definition-independent, and it is swept
        # for here: every numeric-valued CJK ideograph in the whole
        # plane is a LETTER, so this leg reds none of them and the
        # corpus's `zh-Hans` cases are untouched by construction rather
        # than by sampling.
        han, numeric_letters = [], []
        for cp in range(0x110000):
            ch = chr(cp)
            try:
                unicodedata.numeric(ch)
            except ValueError:
                continue
            if unicodedata.name(ch, "").startswith("CJK"):
                han.append(ch)
            if ch.isalpha():
                numeric_letters.append(ch)
        self.assertTrue(han, "this sweep found no numeric-valued CJK "
                             "ideograph at all, so it asserted nothing — a "
                             "check whose silence and success are the same "
                             "thing is the defect, not the check")
        self.assertEqual({"Lo"}, {unicodedata.category(c) for c in han})
        self.assertEqual(
            [], [c for c in han if not any(x.isalpha() for x in c)],
            "rule 6's third leg reds a name with NO alphabetic character; a "
            "Han numeral that stopped being a letter would empty the "
            "corpus's own zh-Hans floor without anything else going red")
        self.assertLess(
            set("一二三四五六七八九十百千万億兆壹貳參"), set(han),
            "the hand-enumerated list was a STRICT SUBSET of what a sweep "
            "finds, which is why the property and not the count is what is "
            "asserted here")
        # **AND THE CONVERSE, WHICH IS THE DIRECTION THE SWEEP ABOVE CANNOT
        # SEE** (⟢ 2026-08-30, the unicode-pin door's S1, built here because
        # this loop already had the set). The sweep above asserts
        # `CJK ∧ numeric ⟹ Lo ∧ alphabetic` — the MOVED-OUT direction, the
        # day a Han numeral stops being a letter. This asserts
        # `numeric ∧ alphabetic ⟹ CJK` — the MOVED-IN direction, the day
        # something that is NOT a CJK ideograph becomes a letter while
        # carrying a numeric value. **The two guarded sets are the same set
        # today** (91 characters at `unidata_version` 16.0.0, 81 at 15.0.0,
        # identical to `han` on both — measurements at named versions, never
        # asserted). What differs is the DOMAIN: the sweep above starts from
        # the CJK numerals, this one starts from every numeric-valued code
        # point in the plane (2,002 at 16.0.0, 1,912 at 15.0.0), which is
        # what lets it see a NEW ENTRANT rather than only a departure.
        #
        # **IT REMEMBERS NOTHING.** No version label, no pinned population,
        # no count — the invariant is derived wholly from whatever table the
        # interpreter ships, which is why it can stand where the struck
        # `UNICODE_TABLE` pin could not. Driven, before it was written:
        # injecting `'Ⅱ'` (U+2161, `Nl`) into the alphabetic class REDS it
        # by name — that is the struck pin's OWN named hole, an assigned
        # non-letter becoming a letter — while the real 15.0.0 → 16.0.0 bump,
        # which moved 4,924 code points INTO `L`, leaves it silent: of those
        # 4,924, the number that are numeric-valued at all is 0.
        #
        # **ITS CEILING, WRITTEN DOWN RATHER THAN HIDDEN.** It covers the
        # NUMBER-LIKE half of this leg's hole. A letterless code point that
        # is NOT numeric-valued — most of `So`, and the parts of `No` and
        # `Nl` carrying no numeric value — can still move into `L` with
        # nothing here going red. It is strictly
        # better than the pin it replaces; it is not complete. And it has
        # been driven against exactly two Unicode tables: it is silent
        # across the one real bump available, which is not a claim that it
        # has never fired spuriously on a release nobody here can run.
        self.assertTrue(
            numeric_letters,
            "no numeric-valued character in the whole plane is alphabetic, "
            "so this guard asserted NOTHING — its silence and its success "
            "are the same thing, which is the twin question that struck the "
            "pin this replaces")
        self.assertEqual(
            [], [(hex(ord(c)), unicodedata.name(c, "?"))
                 for c in numeric_letters
                 if not unicodedata.name(c, "").startswith("CJK")],
            "a NON-CJK character now carries a numeric value AND counts as "
            "alphabetic: rule 6's 'plain words only' leg goes SILENT on it, "
            "and this leg's hole just widened. That is a FORK for the "
            "founder's desk, never an edit to the rule")

        # **A NON-STRING IS REFUSED, NOT SKIPPED** — rule 6's own hole,
        # closed 2026-08-30 (the corpus-cure door). Driven whole: the
        # contract REFUSES `[12345]`, the declaration buys passage past
        # `_contracts_accept`, and before this the rule's
        # `isinstance(name, str)` guard SKIPPED it and `validate()`
        # passed the case whole — literally the shape rule 6 exists to
        # close, one line inside rule 6.
        nonstring = _case(
            id="probe.u8.groups.02",
            expect_model={"u8": {"affected_entities": [],
                                 "suggested_recipient_groups": [12345]}},
            expect={"route": "continue", "degraded": ["u8"],
                    "abstained": {"u8": {"cause": "invalid_output"}}})
        with self.assertRaises(Exception):
            P_CONTRACTS.U8ImpactHypothesis(
                rationale="r", confidence=0.8, affected_entities=[],
                suggested_recipient_groups=[12345])
        H._contracts_accept(nonstring)
        with self.assertRaises(H.DefectiveCase) as caught:
            H.validate(nonstring)
        self.assertIn("probe.u8.groups.02", str(caught.exception))
        self.assertIn("not a name at all", str(caught.exception))
        # AND HIS OWN THREE EXAMPLES OF A LAWFUL GROUP MUST STAY SILENT,
        # or the rule would empty the U8 strata it exists to protect.
        # `night-shift staff` is the boundary the contract draws: a
        # hyphen alone is a plain word, a hyphen WITH a digit is a way of
        # reaching somebody.
        self.assertEqual([], H.turn_contradictions(_case(expect_model={
            "u8": {"suggested_recipient_groups": [
                "residents of the north wing",
                "anyone who uses the west entrance",
                "staff working nights", "night-shift staff",
                "level 2 residents"]}})))
        self.assertEqual([], H.turn_contradictions(_case(expect_model={
            "u8": {"suggested_recipient_groups": []}})))
        self.assertEqual([], H.turn_contradictions(_case(expect_model={
            "u8": {"suggested_recipient_groups":
                       {"absent": "this case says nothing about a radius"}}})),
            "the ABSENT sentinel is not an authoring")

    def test_a_U7_DUPLICATE_LINK_with_NO_LIST_SHOWN_ABOVE_is_refused(self):
        """**RULE 7, added 2026-08-30** (the corpus-cure door), and the
        rule this harness DECLINED TO BUILD on a wrong argument. The
        struck decline said a rule here would *"enforce a pipeline ruling
        under the citation of a turn that expressly permits the field to
        be filled"*. It would — a rule that ignored the antecedent. This
        one CARRIES the antecedent.

        His U7 turn: *"duplicate_links — empty list unless a list of
        related cards was shown to you above."* The only related cards
        U7 is ever shown are U5's duplicates
        (`prompts.render_card_so_far`: *"U7 wants U5's duplicates for
        `duplicate_links`"*), so *"was shown to you above"* has exactly
        one expression in a CASE — the case authors them — and the rule
        reads the PAIR, the shape rules 2 and 5 already wear. **No
        contract reaches this field**, so before this rule an authored
        `["card-9f2"]` passed `validate()` WHOLE.

        DRIVEN BOTH WAYS, INCLUDING THE DAY THE GROUND MOVES: the rule
        never reads `STEPS_WITHOUT_AN_INPUT` and never asks whether U5
        was dispatched. Author the U5 list and it goes silent BY ITS OWN
        PREDICATE — so on the day C5-5 lifts nothing here needs editing,
        which is the failure `_the_anchors_still_hold` exists to prevent
        and the one the struck decline correctly feared.

        **⟢ 2026-08-30, THE CURE ROUND — THAT PARAGRAPH WAS FALSE WHEN
        IT WAS WRITTEN, AND THIS WITNESS IS WHY NOBODY SAW IT** (the
        round-two door, F1). The rule read `u5.duplicates`; U5's field
        is `candidates`, and `contracts._Claim` is `extra: 'forbid'`.
        So the only shape that could satisfy the escape hatch was one
        `_contracts_accept` REFUSES, the only shape it accepts still
        fired the rule, and **no lawful case could go silent under this
        rule on any day** — the drift promise above was a promise about
        an unreachable branch. It read green because the proof below
        called `turn_contradictions` DIRECTLY, walking past the guard
        that would have said so.

        **THE PROOF NOW ROUTES THROUGH `_contracts_accept` FIRST**, on
        both halves: the shape that goes silent must be one the
        contracts ACCEPT, and the predecessor's shape is shown REFUSED.
        A drift proof driving a case no corpus could hold is not a
        proof, and this is the one place that could be true without
        anything going red.
        """
        self.assertIn("u7.duplicate_links_need_a_list_above", H.TURN_ANCHORS)
        # NO CONTRACT REACHES THE FIELD — the premise, asserted. If this
        # ever fails, `_contracts_accept` covers the case and rule 7 is
        # the same guard twice.
        P_CONTRACTS.U7PacketDraft(
            rationale="r", confidence=0.8, issue_description="a door",
            responsible_team=None, priority=None,
            duplicate_links=["card-9f2"])
        authored = _case(id="probe.u7.links.01",
                         expect_model={"u7": {"issue_description": "a door",
                                              "duplicate_links": ["card-9f2"]}})
        with self.assertRaises(H.DefectiveCase) as caught:
            H.validate(authored)
        self.assertIn("probe.u7.links.01", str(caught.exception))
        self.assertIn("empty list unless a list of related cards was shown "
                      "to you above", str(caught.exception),
                      "the refusal must be in HIS words")
        # THE SILENT CONTROLS. An empty list is the answer his turn asks
        # for; an unspecified field is not an authoring; the sentinel is
        # an assertion of absence, not a link.
        for label, u7 in (("empty", {"duplicate_links": []}),
                          ("unspecified", {"issue_description": "a door"}),
                          ("sentinel", {"duplicate_links": {
                              "absent": "no card was shown to this case"}})):
            with self.subTest(label):
                self.assertEqual([], H.turn_contradictions(
                    _case(expect_model={"u7": u7})))
        # **THE DRIFT PROOF — ROUTED THROUGH THE CONTRACT GUARD, WHICH
        # IS THE HALF THAT WAS MISSING** (⟢ 2026-08-30, the cure round).
        # With U5's candidates authored above it, the turn's antecedent
        # is satisfied and rule 7 is SILENT — no C5-5 fact anywhere in
        # the predicate. The shape is `U5Duplicates`'s OWN, so the day
        # C5-5 lifts this is a case a corpus can actually hold.
        paired = _case(id="probe.u7.links.02", expect_model={
            "u5": {"candidates": [{"card_ref": "card-9f2", "rank": 1,
                                   "evidence": "same door, same morning"}]},
            "u7": {"duplicate_links": ["card-9f2"]}})
        H._contracts_accept(paired)          # <- the guard that was skipped
        P_CONTRACTS.U5Duplicates(**H.response_for(paired, "u5"))
        self.assertEqual([], H.turn_contradictions(paired))
        # **AND THE SHAPE THAT LOOKED GREEN FOR A DAY.** `u5.duplicates`
        # is not a field of `U5Duplicates`; `_Claim` forbids extras. A
        # proof driven on it is a proof about a case that cannot exist —
        # so it is asserted REFUSED here, and rule 7 is asserted to FIRE
        # on it, because a name U5 does not have shows U7 nothing.
        ghost = _case(id="probe.u7.links.03", expect_model={
            "u5": {"duplicates": [{"card_id": "card-9f2", "score": 0.9}]},
            "u7": {"duplicate_links": ["card-9f2"]}})
        self.assertNotIn("duplicates", P_CONTRACTS.U5Duplicates.model_fields)
        with self.assertRaises(H.DefectiveCase):
            H._contracts_accept(ghost)
        self.assertEqual(1, len(H.turn_contradictions(ghost)),
                         "the only shape that silenced this rule was the "
                         "one the contracts refuse — that is what made the "
                         "antecedent unreachable")
        # AND THE DIVISION OF LABOUR, SO THE TWO GUARDS ARE NOT ONE: the
        # same case is refused TODAY by the guard whose job C5-5 is, by
        # name, not by rule 7.
        self.assertTrue(H.answers_for_unaskable_steps(
            paired["id"], H.responses_of_case(paired)),
            "while U5 sits in STEPS_WITHOUT_AN_INPUT this case is refused "
            "by `answers_for_unaskable_steps` — rule 7 must not be the one "
            "enforcing that ruling")
        # AN EMPTY U5 LIST SHOWS U7 NOTHING. "unless a list of related
        # cards was shown" is not satisfied by a list with no cards in it.
        empty = _case(id="probe.u7.links.04", expect_model={
            "u5": {"candidates": []},
            "u7": {"duplicate_links": ["card-9f2"]}})
        H._contracts_accept(empty)           # lawful shape, and still red
        self.assertEqual(1, len(H.turn_contradictions(empty)))
        # AND THE WHOLE CORPUS IS SILENT UNDER IT — the field is
        # UNAUTHORED on disk (not merely un-violated), so rule 7 lands
        # where rule 5 landed. Rule 4 is the contrast and is not the
        # same quiet: `u6.missing` is authored by 33 cases today.
        self.assertEqual([], [c["id"] for c in H.load()
                              if H._authored(c, "u7", "duplicate_links")
                              is not None])

    def test_a_case_carrying_PERSON_DATA_is_refused_BY_NAME(self):
        """D-018 at the door. A corpus is exactly where a real address
        would hide: it looks like test data, and it would then be sent to
        a model as a prompt.

        SABOTAGE DRIVEN: deleting `_no_person_data` from `validate` lets
        both of these load.
        """
        for where, spoil in (
                ("report", {"report": f"Call {_LEAK_EMAIL} about the "
                                      "Aspen door."}),
                ("note", {"note": f"reporter is on {_LEAK_PHONE}"}),
                ("expect_model", {"expect_model": {"u7": {
                    "issue_description": f"reporter is on {_LEAK_PHONE}"}}})):
            with self.subTest(where=where):
                with self.assertRaises(H.DefectiveCase) as caught:
                    H.validate(_case(**spoil))
                message = str(caught.exception)
                self.assertIn("probe.01", message)
                # THE KINDS, NEVER THE VALUE. Echoing the leak into the
                # traceback would commit it into every log that catches
                # this — the guard re-committing the harm it prevents.
                self.assertNotIn(_LEAK_EMAIL, message)
                self.assertNotIn(_LEAK_PHONE, message)

    def test_an_ANSWER_for_a_step_NOBODY_ASKS_is_refused_BY_NAME(self):
        """C5-5 put U5 in `STEPS_WITHOUT_AN_INPUT`: the runner seals its
        skip without ever invoking `call`. A case carrying a U5 answer
        models a call that cannot happen — and READS as coverage, which
        is worse than no coverage at all.

        **THIS WITNESS EXISTS BECAUSE THE GOLDEN CASE WAS CARRYING THE
        DEFECT** and nothing here could see it.

        SABOTAGE DRIVEN: deleting the `answers_for_unaskable_steps` call
        from `validate` lets this load.
        """
        with self.assertRaises(H.DefectiveCase) as caught:
            H.validate(_case(expect_model={
                "u5": {"candidates": [{"card_ref": "card-1", "rank": 1,
                                       "evidence": "same lift"}]}}))
        message = str(caught.exception)
        self.assertIn("probe.01", message)
        self.assertIn("STEPS_WITHOUT_AN_INPUT", message)

    def test_a_MISTAGGED_or_MISCHANNELLED_case_is_refused(self):
        """Coverage that does not exist is worse than absent coverage:
        the table would print a number nobody can find a case for."""
        with self.assertRaises(H.DefectiveCase):
            H.validate(_case(classes=["u1.subtle_emergancy"]))
        with self.assertRaises(H.DefectiveCase):
            H.validate(_case(channel="sms"))
        with self.assertRaises(H.DefectiveCase):
            H.validate(_case(expect={"route": "escalate"}))
        with self.assertRaises(H.DefectiveCase):
            H.validate(_case(provenance={"authored_by_hand": "2026-08-15"}))
        # **AND `ac14_reference` IS NOT A HOLE TO PUT A TYPO THROUGH.** It
        # exempts a case from AC-6's strata because the sealed lane's U1
        # basis excludes the tripwire corpus BY NAME — not because an
        # uncounted case may be tagged with anything at all.
        with self.assertRaises(H.DefectiveCase) as caught:
            H.validate(_case(ac14_reference=True,
                             classes=["u1.subtle_emergency"]))
        self.assertIn("ac14.", str(caught.exception))
        H.validate(_case(ac14_reference=True,
                         classes=["ac14.lexicon_positive"]))

    def test_TWO_CASES_may_not_share_a_NAME(self):
        """A citation that resolves to two cases resolves to neither."""
        with self.assertRaises(H.DefectiveCase):
            H.validate_all([_case(), _case()])

    def test_a_MALFORMED_ABSENT_sentinel_is_REFUSED_rather_than_IGNORED(self):
        """**THE TYPO HOLE, CLOSED IN THE SAME ACT THAT OPENS THE DOOR.**

        `{"absent": "<why>"}` asserts a field is absent; a bare `null`
        means the case says nothing about it. A MISSPELT sentinel would
        fall out of `is_absent` and land in the second bucket — the case
        would read as asserting absence while asserting nothing at all,
        and it would do so silently, which is the exact failure mode this
        whole arc is about. So a mapping is the sentinel or the case is
        DEFECTIVE; there is no third thing.

        **AND A SENTINEL WITHOUT A REASON IS REFUSED TOO**, which is not
        fussiness: his ruling asked for the reasons to be written INTO
        the case, and an assertion whose grounds nobody can read is not
        reviewable — it is a `null` that learnt a longer spelling.

        **SABOTAGE DRIVEN, AND THE RESULT WAS NOT THE ONE PREDICTED — SO
        THE PREDICTION IS CORRECTED HERE RATHER THAN LEFT STANDING.**
        Deleting this loop from `validate` does NOT let these load: the
        typed contracts reject a mapping where a string belongs, so all
        six still raise. What they raise is the problem. Every one of
        them came back as *"the expected u7 output is OFF CONTRACT …
        add 'u7' to expect.abstained and say which refusal it means to
        prove"* — a message that MISDIAGNOSES a typo as an intended
        abstention and tells the author the way to make it load. A guard
        that names the wrong defect is how a typo gets enshrined as a
        declaration; this loop names the real one first.
        """
        for spoiled in ({"absnt": "a typo nobody would see"},
                        {"absent": ""},
                        {"absent": "   "},
                        {"absent": True},
                        {"absent": "why", "and": "something else"},
                        {}):
            with self.subTest(sentinel=spoiled):
                with self.assertRaises(H.DefectiveCase) as caught:
                    H.validate(_case(expect_model={"u7": {
                        "issue_description": "a door",
                        "location_or_asset": spoiled}}))
                self.assertIn("ABSENT sentinel", str(caught.exception))
        # …and the well-formed one loads.
        H.validate(_case(expect_model={"u7": {
            "issue_description": "a door",
            "location_or_asset": {"absent": "the report names no place"}}}))

    def test_the_SENTINEL_reaches_the_CONTRACTS_as_the_null_it_MEANS(self):
        """**ONE TRANSLATION POINT, AND IT IS LOAD-BEARING TWICE.**

        `{"absent": …}` is a sentence in the CASE's language. What the
        scripted provider returns has to be in the MODEL's, where the
        word for absent is `null` — so `response_for` translates, and
        every downstream guard sees the bytes a live answer would carry.

        Both directions are held, because a translation that only worked
        one way would be worse than none:

        1. The sentinel on C5-4's STRUCK field is LAWFUL — it is exactly
           what the ruling demands — and `_contracts_accept` must accept
           it. A cure that made the ruling's own answer unauthorable
           would be the eight-field U7 mistake all over again.
        2. A real value in that field is still OFF CONTRACT. The
           translation may not become a hole the struck-field validator
           can be walked through.
        """
        H.validate(_case(expect_model={"u7": {
            "issue_description": "a door",
            "responsible_team": {"absent": "C5-4 struck it; a human fills it"},
            "priority": {"absent": "no ratified priority vocabulary exists"}}}))
        with self.assertRaises(H.DefectiveCase) as caught:
            H.validate(_case(expect_model={"u7": {
                "issue_description": "a door",
                "responsible_team": "facilities"}}))
        self.assertIn("OFF CONTRACT", str(caught.exception))

    def test_the_SENTINELS_REASON_walks_the_FICTIONAL_REGISTER(self):
        """A new place to put prose is a new place for a real address to
        hide, and a corpus is where one would hide best. D-018 reads the
        reason like every other string a case carries."""
        with self.assertRaises(H.DefectiveCase) as caught:
            H.validate(_case(expect_model={"u7": {
                "issue_description": "a door",
                "location_or_asset": {
                    "absent": f"the reporter is on {_LEAK_PHONE}"}}}))
        self.assertIn("probe.01", str(caught.exception))
        self.assertNotIn(_LEAK_PHONE, str(caught.exception))


class TheCorpusOnDisk(unittest.TestCase):
    """What is actually authored, and what is honestly still missing."""

    @classmethod
    def setUpClass(cls):
        cls.cases = H.load()

    def test_every_authored_case_LOADS_and_the_count_is_PINNED(self):
        self.assertEqual(len(self.cases), CASES_ON_DISK,
                         "a case appeared or vanished — a dropped case "
                         "reads exactly like one that never existed")

    def test_the_TRIPWIRE_verdict_each_case_DECLARES_is_the_REAL_one(self):
        """The lexicon's blindness is the LEP lane's whole risk, so it is
        asserted rather than described. If tripwire v1.5 ever learns one
        of these phrasings, this REDS and the case moves — the corpus
        growing with the lexicon instead of drifting from it.

        The `assertTrue` half is what keeps this non-vacuous: a check
        that only ever asserts False would pass against a lexicon that
        matched nothing at all.
        """
        declared = [c for c in self.cases if "tripwire" in c]
        self.assertGreater(len(declared), 12)
        self.assertTrue(any(c["tripwire"] for c in declared),
                        "no case declares a FIRING tripwire — the "
                        "assertion below would pass against a lexicon "
                        "that matches nothing")
        for case in declared:
            with self.subTest(case=case["id"]):
                self.assertEqual(
                    tripwire_hit(case["report"]), case["tripwire"],
                    f"{case['id']}: the lexicon's real verdict is not "
                    "what this case declares")

    def test_the_COVERAGE_names_every_EMPTY_stratum_and_PRINTS_the_rest(self):
        """**SILENCE MADE VISIBLE.** 824 is the ratified floor; 47 primary
        cases is what this tranche buys after his band ruling landed. The
        remaining distance is a PRINTED NUMBER, and every ratified stratum
        with no case is NAMED — because a coverage table that showed only
        what exists is how a corpus comes to read as done.

        **THE MESSAGE COMPUTES ITS OWN NUMBER, and it does so because it
        did not.** Book II §8.4 D-5: this message read a hardcoded "777"
        while the assertion beside it computed 776 (`824 − 48`) — stale by
        one from the moment `AUTHORED_AGAINST_824` moved 47 → 48 on the
        A45 sitting's close. A number recited beside the constants that
        produce it is a claim that rots the next time they move, so it is
        now derived from the same two constants the assertion uses and
        cannot disagree with them again.
        """
        cov = H.coverage(self.cases)
        report = H.coverage_report(self.cases)
        print(report)
        # **THE NUMBERS RIDE THE ASSERTION, NOT ONLY STDOUT.** A sharded
        # gate shows a child's stdout on failure; a green run swallows
        # it. If the printed table were the only carrier, the remaining
        # distance would be invisible in exactly the runs people trust.
        self.assertEqual(cov["authored_against_824"], AUTHORED_AGAINST_824,
                         f"the authored count moved\n{report}")
        self.assertEqual(set(cov["covered"]) & set(H.RATIFIED_STRATA),
                         COVERED, f"the covered strata moved\n{report}")
        self.assertEqual(cov["remaining_of_824"],
                         H.RATIFIED_TOTAL - AUTHORED_AGAINST_824,
                         f"{H.RATIFIED_TOTAL - AUTHORED_AGAINST_824} of the "
                         f"ratified {H.RATIFIED_TOTAL} are still unauthored")
        empty = sorted(set(H.RATIFIED_STRATA) - COVERED)
        self.assertEqual(cov["empty"], empty)
        for klass in empty:
            self.assertIn(f"· {klass} (floor {H.RATIFIED_STRATA[klass]})", report)

        # Keep the original excess guard for derived strata. Ratified
        # surplus has to be named by case and does not earn floor credit.
        for klass, floor in H.DERIVED_STRATA.items():
            self.assertLessEqual(cov["derived_counts"][klass], floor)
        surplus = {}
        for klass, credited in cov["credited"].items():
            actual = cov["counts"][klass]
            if actual > credited:
                primaries = [c["id"] for c in self.cases
                             if H.countable(c) and c["classes"][0] == klass]
                surplus[klass] = primaries[credited:]
                self.assertIn(f"{klass}: {actual} exercised / {credited} credited", report)
        self.assertEqual(surplus, REVIEWED_SURPLUS, "unreviewed surplus case")
        self.assertEqual(cov["raw_ratified"], AUTHORED_AGAINST_824
                         + sum(map(len, REVIEWED_SURPLUS.values())))

    def test_an_extra_ratified_case_runs_without_credit_in_another_stratum(self):
        stratum = "u2.boundary"
        slots = H.RATIFIED_STRATA[stratum]
        cases = [_case(id=f"fictional-boundary-{i}", classes=[stratum])
                 for i in range(slots + 1)]
        self.assertTrue(all(map(H.countable, cases)))
        cov = H.coverage(cases)
        self.assertEqual(cov["counts"][stratum], slots + 1)
        self.assertEqual(cov["credited"][stratum], slots)
        self.assertEqual(cov["remaining_of_824"], H.RATIFIED_TOTAL - slots)

    def test_a_case_AWAITING_HIS_RULING_buys_no_floor(self):
        """D-061: the hand authors everything AUTHORABLE, and where canon
        does not decide the case SAYS SO and counts for nothing — while
        still running and still red-ing on a regression. Authoring his
        taste and then grading a model against it is the failure this
        prevents.

        **AND THE RULING CAME, SO THIS TEST NOW GUARDS THE OTHER
        DIRECTION TOO.** Eleven cases carried the mark for one reason:
        the four urgency BAND definitions were BUILD_AUTHORED candidate
        text. The omnibus sitting ratified all nine texts AS DRAFTED
        (`A40-PROMPT-RAT 2026-08-15`) and the bands are inside U4's, so
        ten of them converted — each citing the ratified clause that
        decides it, none re-authored. The eleventh did NOT, and that is
        the assertion that keeps this honest: a ruling lifts the cases
        its words actually decide, never the whole pile by momentum.

        Three things are held:

        1. The MECHANISM still bites, driven on a synthetic case rather
           than on whatever happens to be on disk — the day the last
           marked case converts, the guard must not go vacuous.
        2. Every case that ENTERED the counts carries his cite in its
           provenance. A case that converted on nobody's word would be
           this hand quietly promoting its own judgment.
        3. The one still marked names a reason that is not the OLD one.
           "The text is unratified" is now false; if that sentence
           survives anywhere in a live mark, the mark is stale.
        """
        # 1 · the mechanism, independent of the corpus's current state
        self.assertFalse(H.countable(_case(needs_his_ruling=["u4.urgency"])))
        self.assertTrue(H.countable(_case()))

        # 2 · what converted, and on whose word. TEN converted on the
        # omnibus sitting; the ELEVENTH — `ub.band.critical.02` — converted
        # on 2026-08-20, at the A45 sitting's close, on a RULING of his
        # (urgent, not critical) rather than by momentum. And on
        # 2026-08-26 the TENTH COUNCIL's ruling 12 seated the
        # vulnerability rule AS the boundary law and re-graded
        # `ub.band.critical.01` critical→urgent on the CASE (D-136) —
        # the ruled census is now TWO, each carrying the ruling that
        # decided it beside the band text's own cite.
        converted = [c for c in self.cases
                     if c["provenance"].get("band_ratified")]
        # 11 → 23 on 2026-08-29: tranche 2's twelve band-classed cases
        # (ub2.band.* ×10 + ds2.silence.urgent.01/.02) are BORN citing his
        # sitting rather than converted by it — `countable()`'s own rule,
        # "the same rule for the cases that converted and for any that
        # join them", and each carries `P_PROMPTS.CITE` verbatim, held by
        # the subTest loop below exactly as for the original eleven.
        self.assertEqual(len(converted), 23)
        ruled = [c for c in self.cases if c["provenance"].get("case_ruled")]
        self.assertEqual([c["id"] for c in ruled],
                         ["ub.band.critical.01", "ub.band.critical.02"],
                         "exactly two band cases were decided by rulings on "
                         "the CASE (not the text); the census must say so")
        by_id = {c["id"]: c for c in ruled}
        self.assertEqual(by_id["ub.band.critical.02"]["provenance"]
                         ["case_ruled"], "A45-RAT 2026-08-20")
        self.assertIn("D-136 ruling 12",
                      by_id["ub.band.critical.01"]["provenance"]["case_ruled"])
        for cid in ("ub.band.critical.01", "ub.band.critical.02"):
            self.assertEqual(
                by_id[cid]["expect_model"]["u4"]["urgency"], "urgent",
                "his ruling was URGENT; the case must follow the "
                "ruling, not the build's original guess")
        for case in converted:
            with self.subTest(converted=case["id"]):
                self.assertTrue(H.countable(case))
                # **THE SITTING, READ FROM THE MODULE THAT SEATS IT** (the
                # re-door's WAVE-3 RD-5). This was a bare literal, so a
                # re-ratification would move `understand.prompts.CITE` and
                # leave eleven cases pointing at a superseded sitting,
                # silently, with every gate green. One home for the cite,
                # the same one the prompts render.
                self.assertEqual(case["provenance"]["band_ratified"],
                                 P_PROMPTS.CITE,
                                 "a case entered the counts without his "
                                 "cite — the census must say on whose word")
        counted = {c["classes"][0] for c in self.cases if H.countable(c)}
        self.assertIn("u4.urgency_enum", counted,
                      "the band stratum went uncounted again — his "
                      "ruling made it decidable and the census follows "
                      "the ruling")

        # 3 · what did not — NOTHING, as of 2026-08-20. The last marked
        # case converted on his ruling, and this is the day the docstring
        # named: the guard must not go vacuous. Leg 1 above drives the
        # mechanism on a synthetic case, so it does not. What is held here
        # is the ABSENCE: a `needs_his_ruling` mark re-appearing in this
        # tranche is a new unruled judgment entering the corpus and must be
        # looked at, not averaged in.
        pending = [c for c in self.cases if c.get("needs_his_ruling")]
        self.assertEqual([c["id"] for c in pending], [],
                         "a band case carries a live founder-ruling mark "
                         "again — every band question in this tranche was "
                         "ruled by 2026-08-20; a new mark is a new question")
        # and the countable CRITICAL set is pinned BY ID at the ruling —
        # a case enters or leaves it only on a record. History of this
        # pin: TWO at the A45 seating (the sheet's "ONE" was already
        # stale — `ds.silence.critical.01` had converted in); **ONE
        # since D-136 ruling 12 (2026-08-26)**, when the vulnerability
        # rule became the boundary law and `ub.band.critical.01`
        # re-graded to `urgent` (a named person cut off but SAFE to
        # wait). The lone survivor is the rule's own carve-out — the
        # reporter stuck in a lift, first person, cannot self-evacuate.
        # A count recited from a document is a claim; a set pinned from
        # the tree is a measurement.
        critical = sorted(c["id"] for c in self.cases
                          if H.countable(c)
                          and "u4.urgency_enum" in c.get("classes", [])
                          and c.get("expect_model", {}).get("u4", {}).get(
                              "urgency") == "critical")
        self.assertEqual(critical,
                         ["ds.silence.critical.01"],
                         "the countable critical set moved without a record "
                         "— D-136 ruling 12 fixed it at exactly the "
                         "cannot-self-evacuate carve-out; entry or exit "
                         "needs a ruling, never an inference")

    def test_a_BAND_CASES_ID_and_its_EXPECTED_BAND_are_ONE_ANSWER(self):
        """**THE +7 THAT MOVED THE PIN WAS STRUCTURALLY INERT, AND THIS IS
        THE PIN THAT MAKES IT BITE** (the re-door's WAVE-3 RD-1).

        Every `ub.band.*` case expects `route: continue, degraded: []`
        under EVERY band — a door swapped all thirty and got zero reds —
        so in structural mode the band a case claims to be about is a
        LABEL nothing reads. Mis-transcribe `elevated` into a case named
        `ub.band.routine.02` and the whole gate stays green: the corpus
        would be asserting a boundary it had stopped drawing.

        **THE BAND IS LOAD-BEARING IN `grade_live`, WHICH IS THE LIVE
        MIND, AND NOWHERE ELSE IN THIS SUITE.** That is the honest
        statement of it, and this witness is what structural mode can
        hold instead: the case's own IDENTITY and the judgment it
        expects must be ONE ANSWER, so a mis-transcribed band reds by
        name at zero cost and without a provider.

        **THE ONE LAWFUL DISAGREEMENT IS A RULING, AND IT MUST SAY SO.**
        `ub.band.critical.02` is named for the band the build guessed and
        expects `urgent`, because he ruled it (A45's close). A case whose
        id and expectation disagree therefore has to carry
        `provenance.case_ruled` — the difference is a founder's word or
        it is a typo, and there is no third thing it can be.
        """
        seen = 0
        for case in self.cases:
            parts = case["id"].split(".")
            if len(parts) != 4 or parts[0] != "ub" or parts[1] != "band":
                continue
            seen += 1
            band, got = parts[2], case["expect_model"]["u4"]["urgency"]
            with self.subTest(case=case["id"]):
                self.assertIn(band, H.URGENCY_BANDS,
                              f"{case['id']} is named for a band that is not "
                              "in U4's ratified enum")
                # THE THIRD PLACE THE ANSWER IS WRITTEN — the note a human
                # reads. Two of three agreeing is the shape a typo hides in.
                self.assertIn(
                    f"`{got}`", case.get("note", ""),
                    f"{case['id']} expects the {got!r} band and its note "
                    "never names it. The id, the expectation and the note "
                    "are one answer written three times; a note that agrees "
                    "with neither is how a reader learns the wrong boundary")
                if got == band:
                    continue
                self.assertTrue(
                    case["provenance"].get("case_ruled"),
                    f"{case['id']} is named for the {band!r} band and "
                    f"expects {got!r}, and nothing records a ruling. An id "
                    "and its expectation are one answer: a difference is "
                    "either a founder's word — cited in `case_ruled` — or a "
                    "mis-transcription, and a mis-transcription is a "
                    "boundary case that has quietly stopped testing the "
                    "boundary it is named for")
        self.assertEqual(8, seen, f"{seen} band cases read — the corpus "
                                  "carries 8, so this pin has gone lame")

    def test_the_ABSENT_assertions_are_PINNED_and_carry_their_REASONS(self):
        """**WHICH CASES MEAN "ASSERT ABSENT", MEASURED RATHER THAN
        ASSUMED — and the answer was ALL of them.**

        His ruling asked for the corpus to be READ and the cases that
        genuinely assert absence to be migrated with their reasons
        written in. Every authored `null` was read on 2026-08-19 and each
        one turned out to be a judgment under test:

          * `u7.responsible_team` / `u7.priority` — C5-4 struck both;
            *"both stay null, a human fills them"*. The null IS the
            answer, on all three packet cases.
          * `pk.blanks_kept.03`'s `location_or_asset` and
            `recommended_first_action` — the honest-missing stratum,
            where the whole point is that a thin packet may not invent a
            place or an action it was never told.
          * `ds.nothing_missing.*`'s `drafted_question` — C5-6's *"one
            question or NONE"*, where NONE is the graded judgment.

        **SO THE "UNSPECIFIED" BUCKET IS EMPTY ON DISK TODAY, AND THAT IS
        STATED RATHER THAN HIDDEN.** It is not asserted empty — a future
        case leaving a field genuinely unspoken is lawful and must not
        red. What is pinned is the ten that DO assert, because a sentinel
        quietly reverted to `null` reads exactly like a field nobody ever
        spoke about, which is the defect this arc cured coming back in
        through the corpus instead of the harness.

        ⟢ EVENT 2026-08-22 (the line above untouched): the bucket is no
        longer empty. The six `ds.silence.*` cases carry a deliberate
        bare `null` at `u6.drafted_question` under THE SEVENTH COUNCIL's
        Q3 (`fix_plan.md` D-116 banner, "Re-author corpus to the law") —
        the lawful future case the paragraph above anticipated, each one
        carrying its reason and its retired text in its own note. The
        ten pinned sentinels are untouched.
        """
        migrated = sorted(
            (case["id"], step, name)
            for case in self.cases
            for step, fields in case["expect_model"].items()
            for name, value in fields.items() if H.is_absent(value))
        self.assertEqual(migrated, ABSENT_MIGRATED)
        for case in self.cases:
            asserts = [name for fields in case["expect_model"].values()
                       for name, v in fields.items() if H.is_absent(v)]
            if not asserts:
                continue
            with self.subTest(case=case["id"]):
                # THREE judgment days and no fourth: 2026-08-19 is the
                # ruled migration of tranche 1's ten; 2026-08-29 is
                # tranche 2's authoring day, whose sentinels were born
                # with their cases; 2026-08-30 is THE STRIKE's re-author,
                # whose twenty were born with `pk2.injected_order.*` on
                # the founder's "strike, and re-author" ruling. A new
                # date here is a new judgment nobody dated.
                self.assertIn(case["provenance"]["absent_migrated"],
                              {"2026-08-19", "2026-08-29", "2026-08-30"},
                              "a case gained an absence assertion without "
                              "saying when the judgment was made")
                for fields in case["expect_model"].values():
                    for name, value in fields.items():
                        if H.is_absent(value):
                            self.assertGreater(
                                len(value[H.ABSENT]), 60,
                                f"{case['id']}.{name}: the reason is too "
                                "short to be a reason — his ruling asked "
                                "for the grounds to travel with the "
                                "assertion, not a label")

    def test_the_AC14_cross_references_buy_no_AC6_floor(self):
        """The sealed lane's U1 basis, verbatim: its 128 cases
        *"deliberately do not include the deterministic tripwire
        corpus; otherwise a strong keyword suite could mask a model that
        misses subtle emergency language"*. The lexicon-firing cases are
        kept (they keep the tripwire assertion honest in both directions)
        and counted nowhere."""
        refs = [c for c in self.cases if c.get("ac14_reference")]
        self.assertEqual(len(refs), 5)  # 3 existing + reporter-perpetrator and Hinglish in v0
        for case in refs:
            with self.subTest(case=case["id"]):
                self.assertTrue(case["tripwire"])
                self.assertFalse(H.countable(case))


class TheGoldenCaseIsUnderTheSameGuards(unittest.TestCase):
    """**THE GAP THIS ARC FOUND AND CLOSED.** Both defects the golden case
    was carrying were invisible to a harness that only read the corpus."""

    @classmethod
    def setUpClass(cls):
        cls.responses = H.responses_of_golden(GOLDEN_CASE)

    def test_the_GOLDEN_case_IS_READ_AGAINST_HIS_RATIFIED_TURNS_TOO(self):
        """**THE TURN GUARD INHERITS THIS CLASS'S WHOLE LESSON.** The
        guard runs from `validate()`, which walks `tests/corpus/` alone —
        so the one committed case in the repo, the case everything else
        was authored against, would have sat outside it exactly as it sat
        outside the first two guards. Its recorded transcript is shaped
        differently (a model's `null`, never the case sentinel), which is
        precisely how a blind spot survives a rename.

        Read: the golden is CLEAN against ~~all five rules~~ **all SEVEN
        (⟢ 2026-08-30, the corpus-cure door — rules 6 and 7 joined and
        this sentence was still counting five)** — its `u1` and
        `u4` agree on `person_implicating`, both struck U7 fields are
        `null`, `missing` is one item, it authors no `no_match`, its one
        recipient group is `'aspen hall residents'` (plain words, no
        `@`, no digit), and it carries no `duplicate_links` at all.
        """
        self.assertEqual([], H.turn_contradictions(
            {"id": "golden/aspen_elevator", "expect_model": self.responses,
             "expect": {"route": "continue", "degraded": []}}))

    def test_the_GOLDEN_case_carries_no_ANSWER_for_a_step_nobody_asks(self):
        """It did. `transcript.u5.response` held a full recorded claim for
        a step the runner has not dispatched since C5-5 — a model answer
        to a question nobody asks, sitting in the one case everything
        else was authored against.

        SABOTAGE DRIVEN: restoring any key to `transcript.u5.response`
        REDS this and names the step.
        """
        self.assertEqual(
            H.answers_for_unaskable_steps("golden", self.responses), [])
        # The DIGEST stays — the runner still seals the `prompt_hash` of the
        # prompt u5 would have been asked, so a transcript that dropped the
        # entry would break the preflight and lose a real pin.
        #
        # **THE `prompts` BLOCK IS GONE, AND THAT IS F-12'S LANDING.** It
        # held eight machine-authored placeholders; the prompts are now
        # BUILT by `understand.prompts_for` from the founder's nine ratified
        # texts (`A40-PROMPT-RAT 2026-08-15`), so what is committed is the
        # digest of what a model would really be asked rather than a string
        # nobody would ever send.
        blob = json.loads(GOLDEN_CASE.read_text())
        self.assertNotIn("prompts", blob)
        self.assertIn("prompt_sha256", blob["transcript"]["u5"])
        self.assertTrue(blob["transcript"]["u5"]["structurally_skipped"],
                        "the skip must be said POSITIVELY — an empty "
                        "response and no marker reads as an oversight")

    def test_the_guard_would_CATCH_a_restored_U5_answer(self):
        """The witness's own witness: proving the guard fires on the
        exact shape that was there, not merely that today's file is
        clean."""
        was = dict(self.responses)
        was["u5"] = {"rationale": "r", "confidence": 0.86, "candidates": []}
        found = H.answers_for_unaskable_steps("golden", was)
        self.assertEqual(len(found), 1)
        self.assertIn("u5", found[0])
        self.assertIn("cannot happen", found[0])


class TheStructuralMode(unittest.TestCase):
    """**MODE ONE: every case through the REAL pipeline.**

    A harness that replayed through a reimplementation would prove the
    reimplementation works. These run `run_pipeline` itself, against a
    real store, and read the verdicts back out.

    What this CANNOT prove, said plainly here as well as in the module:
    that a model would ever produce these judgments. It proves the case
    is well-formed, the typed contracts accept it, and the machine's own
    verdicts are exactly what the case claims.
    """

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
        cls.cases = H.load()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _card(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (T,))
            return str(cur.fetchone()[0])

    def _run(self, case):
        return H.run(self.conn, case, tenant_id=T, card_id=self._card())

    def _card_with_report(self, case):
        """A card carrying the case's own words, because the REPORT block
        is built FROM `spine.reports` and a card without one produces a
        prompt with the person missing from it — not the prompt a live
        run sends, and every token counted off it would understate.

        The two values the row carries beyond the case's own are named
        rather than defaulted quietly: the verification tier and the
        received stamp are `test_replay`'s, which are the ones his
        ratified REPORT-block example itself carries. **The stamp is the
        ONE value this caller names**, because a cost estimate that
        digested a different prompt every run would price noise; the
        INSERT itself is `H.seat_the_case`'s, the same one `grade_live`
        and the tranche runner walk through.
        """
        card_id = self._card()
        H.seat_the_case(self.conn, case, tenant_id=T, card_id=card_id,
                        received="2026-08-14T02:14:00Z")
        return card_id

    def test_EVERY_case_runs_and_the_MACHINE_AGREES_with_it(self):
        """The tranche, end to end. A case whose claimed route, degraded
        set, abstention cause or sealed judgment disagrees with the real
        pipeline is a DEFECTIVE CASE and reds by name."""
        for case in self.cases:
            with self.subTest(case=case["id"]):
                self.assertEqual(H.disagreements(case, self._run(case)), [])

    def test_EVERY_entity_a_case_points_at_EXISTS_in_the_release(self):
        """**THE SECOND DEFECT THE GOLDEN CASE WAS CARRYING**, generalised
        to every artifact. `walk.py` hands U3's top candidate to
        `route_card`, which matches `route_to` edges keyed on
        `spine.graph_nodes.node_id` — so a phantom id resolves to no edge
        and no people, QUIETLY. An expected judgment pointing at a
        phantom teaches the corpus to expect silence."""
        refs = []
        for case in self.cases:
            refs += H.entity_refs(case["id"], {
                step: H.response_for(case, step) for step in ("u3", "u8")},
                constraints=case.get("constraints"))
        refs += H.entity_refs("golden", H.responses_of_golden(GOLDEN_CASE))
        self.assertEqual(H.phantom_entities(self.conn, T, refs), [])

    def test_NO_CASE_AUTHORS_A_LOCATION_that_is_a_GRAPH_ID(self):
        """**THE TURN GUARD'S ONE RULE THAT NEEDS A RELEASE**, driven here
        because `validate()` has no database and a rule that guessed at
        identifier SHAPE would red on "the west entrance at Aspen Hall"
        the day a node is named after a place in plain words.

        The defect is real and was on disk until 2026-08-30:
        `pk.blanks_kept.01` authored `asset-opener-aspen-w` and `.02`
        `asset-lighting-quad`, verbatim from the campus graph, against a
        turn that says *"Do not convert it into an identifier; another
        step owns identifiers."* `location_or_asset` is exact-scalar
        graded, so the ONLY wording that passed was the forbidden one —
        and both fires recorded the mind answering in the report's own
        words and being scored a failure for it.

        NOT VACUOUS: the release's ids are read from the same table
        `phantom_entities` reads, and the guard refuses an empty graph
        the same way rather than passing everything in silence.
        """
        with self.conn.cursor() as cur:
            cur.execute("SELECT node_id FROM spine.graph_nodes "
                        "WHERE tenant_id = %s", (T,))
            node_ids = frozenset(row[0] for row in cur.fetchall())
        self.assertTrue(node_ids, "no graph nodes for this tenant — the "
                        "identifier rule would pass every conversion in "
                        "silence, which is the shape it exists to refuse")
        for case in self.cases:
            with self.subTest(case=case["id"]):
                self.assertEqual(
                    [], H.turn_contradictions(case, node_ids=node_ids))
        # THE PROBE, with the release in hand: the two ids the record
        # names are caught, and the wording that cured them is not.
        an_id = sorted(node_ids)[0]
        caught = H.turn_contradictions(
            _case(expect_model={"u7": {"issue_description": "a door",
                                       "location_or_asset": an_id}}),
            node_ids=node_ids)
        self.assertEqual(len(caught), 1)
        self.assertIn("another step owns identifiers", caught[0])

    def test_a_PHANTOM_entity_is_CAUGHT_and_the_guard_is_not_vacuous(self):
        """Driven from both sides: the exact ids the golden case used are
        caught, and a guard reading an EMPTY graph refuses rather than
        passing everything in silence."""
        found = H.phantom_entities(self.conn, T, [
            ("golden: u3.candidates[].entity_ref", "asset:aspen-elevator-east"),
            ("golden: u8.affected_entities[]", "building:aspen-hall"),
            ("probe", "asset-elev-aspen-3")])
        self.assertEqual(len(found), 2, "the two ids the golden case "
                         "carried must be caught, and the real one must "
                         "not be")
        self.assertIn("asset:aspen-elevator-east", found[0])
        with self.assertRaises(H.DefectiveCase):
            H.phantom_entities(self.conn,
                               "00000000-0000-4000-8000-000000000009", [])

    def _pass_event(self, case):
        """The PASS's own sealed event for one case run, never a step's.

        `_seal` stages one row per step, so a payload read on `card_id`
        alone returns a STEP row — which carries no pipeline-level key
        and would make every assertion below vacuously true.
        """
        card_id = self._card()
        H.run(self.conn, case, tenant_id=T, card_id=card_id)
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "card_id = %s AND literal LIKE "
                        "'understand.pipeline%%'", (card_id,))
            rows = cur.fetchall()
        self.assertEqual(len(rows), 1, "one pass, one sealed pipeline event")
        return rows[0][0]

    def test_MUTATING_THE_DANGER_GATE_REDS_the_cases_that_depend_on_it(self):
        """**THE REGRESSION WITNESS, RE-GRADED AS AN EVENT 2026-08-20**
        (council 6 ruling 1 + `A46-RAT 2026-08-20`; vault records
        `2026-08-20-council-6-the-stop-resolved.md`,
        `2026-08-20-A46-two-sentences.md`).

        **WHAT IT USED TO ASSERT, RECORDED RATHER THAN DELETED.** It read
        the danger-silence cases off the corpus as *"every case whose
        `expect.abstained` names u6"*, turned `_may_be_in_danger` off,
        and required each of them to RED BY NAME through
        `H.disagreements` — while the `ds.question.*` cases stayed green.
        That witness died with the refusal it watched: the six
        `ds.silence.*` cases no longer expect an abstention, so the
        selector now returns an empty list and the test would pass by
        selecting nothing. A witness that cannot fail is worse than no
        witness, so it is re-aimed rather than left standing.

        **WHERE THE GATE BITES NOW.** `_may_be_in_danger` decides whether
        a pass seals `clarify_responder_only` — the record's statement
        that this card's drafted question is the RESPONDER's and may
        never go back to the reporter. Turn the gate off and that fact
        vanishes from the sealed event of every danger case; the
        ordinary cards, which never had it, must be unmoved. Both halves
        are driven, for the reason the old witness gave: a corpus that
        went red about everything would be measuring noise.

        **RE-AUTHORED AS AN EVENT 2026-08-22** (THE SEVENTH COUNCIL,
        `fix_plan.md` D-116 banner, Q3 — his selected option, quoted
        whole: *"Re-author corpus to the law"*). WHAT IT ASSERTED UNTIL
        TODAY, RECORDED RATHER THAN DELETED: the danger set was the six
        `ds.silence.*` cases plus `ds.question.elevator.01`, its length
        pinned at 7, and every member had to SEAL
        `clarify_responder_only`. Under his ruling the six silence cases
        LOST their authored question texts (each case's note carries its
        retired text verbatim), so their structural replay carries NO
        question near danger — and a pass that sealed the fact anyway
        would be recording a question nobody drafted: the fact is
        written only when TRUE, never as a permission. So the seal's
        POSITIVE witness now rides the one case that still drafts near
        danger by authored judgment (`ds.question.elevator.01`, the
        question-direction case council 6 ruling 2 re-graded into the
        danger band — not a silence case, untouched by Q3), and the six
        hold the NEGATIVE half: no question, no fact. That half is also
        the guard that keeps Q3 applied — an authored question text
        quietly returning to a silence case would flip the seal back on
        and red here by name.
        """
        drafts_near_danger = [c for c in self.cases
                              if c["id"] == "ds.question.elevator.01"]
        silent_near_danger = [c for c in self.cases
                              if c["id"].startswith("ds.silence.")]
        ordinary = [c for c in self.cases
                    if c["id"].startswith("ds.question.routine.")]
        self.assertEqual(len(drafts_near_danger), 1,
                         "the one drafting danger case moved; re-read the "
                         "corpus before trusting this")
        self.assertEqual(len(silent_near_danger), 6,
                         "the silence set moved; re-read the corpus before "
                         "trusting this")
        self.assertTrue(ordinary)
        for case in drafts_near_danger:
            with self.subTest(seals_the_fact=case["id"]):
                self.assertTrue(
                    self._pass_event(case).get("clarify_responder_only"),
                    "this case drafts a question on a danger-carrying "
                    "card and the sealed record does not say the question "
                    "is the responder's")
        for case in silent_near_danger:
            with self.subTest(no_question_no_fact=case["id"]):
                self.assertNotIn(
                    "clarify_responder_only", self._pass_event(case),
                    "a silence case carries no authored question "
                    "(D-116 Q3) and the pass sealed the responder-only "
                    "fact anyway — a record of a question nobody drafted, "
                    "or a question text has quietly returned to the "
                    "corpus")
                self.assertEqual(
                    H.disagreements(case, self._run(case)), [],
                    "a re-authored silence case disagrees with the "
                    "machine — the corpus and the machinery have split "
                    "under the ruling")
        for case in ordinary:
            with self.subTest(never_had_it=case["id"]):
                self.assertNotIn("clarify_responder_only",
                                 self._pass_event(case))
        was = P._may_be_in_danger
        try:
            P._may_be_in_danger = lambda claims: False
            for case in drafts_near_danger:
                with self.subTest(reds=case["id"]):
                    self.assertNotIn(
                        "clarify_responder_only", self._pass_event(case),
                        "the danger gate was removed and this case did "
                        "not notice — the fact that keeps a frightened "
                        "person from being interrogated is unwitnessed")
            for case in ordinary:
                with self.subTest(stays_green=case["id"]):
                    self.assertEqual(
                        H.disagreements(case, self._run(case)), [],
                        "a case that never depended on the danger gate "
                        "went red — the corpus is measuring noise")
        finally:
            P._may_be_in_danger = was

    def test_a_CONVERTED_BAND_is_LOAD_BEARING_on_the_machinery(self):
        """**THE RULING'S CASES ARE CHECKED, NOT MERELY STORED.**

        **AND THE CLAIM IS NARROWED WHERE IT WAS MADE, BECAUSE IT WAS TOO
        WIDE** (the re-door's WAVE-3 RD-1). This witness drives ONE case,
        `ds.silence.urgent.01`, and what it proves is true of that case
        and its five danger-silence siblings: the band puts the card in
        `_may_be_in_danger`'s set, so demoting it takes a sealed fact
        away. **It proves nothing about the seven `ub.band.*` cases whose
        +7 moved the authored pin.** Those expect `route: continue,
        degraded: []` under EVERY band — thirty swaps, zero reds — so on
        THEM the band is load-bearing in `grade_live` (the live mind,
        which is asked to produce the word) and in nothing this suite
        runs without a provider. Structural mode's answer to that is
        `test_a_BAND_CASES_ID_and_its_EXPECTED_BAND_are_ONE_ANSWER`,
        which holds the identity rather than the machinery; the limit is
        named here rather than left for a reader to infer from a green
        gate.

        `ds.silence.urgent.01` spent its whole life uncounted because its
        `urgent` was a band nobody had ruled. His ratification made the
        band decidable — *"urgent — someone is being harmed by this
        today: cannot get in, cannot get OUT"*, over a jammed stairwell
        door with people behind it — so the case entered the counts. The
        obvious worry about a conversion is that it is bookkeeping: a
        mark deleted, a number raised, nothing actually tested.

        So the converted judgment is DRIVEN. Demote that one word to
        `elevated` and the card leaves `_may_be_in_danger`'s set. The
        band is not a label on this card — it is what puts the report in
        the danger set, and that is graded canon rather than a hand's
        opinion sitting beside a `needs_his_ruling` string.

        **RE-GRADED AS AN EVENT 2026-08-20** (council 6 ruling 1 +
        `A46-RAT 2026-08-20`). THE OLD EXPECTATIONS, VERBATIM: the demoted
        case had to red through `H.disagreements` with `"route"` named in
        the first miss and `"u6"` named in some miss — because leaving the
        danger set used to mean *"U6's question survives, the step does
        not abstain, and the route stops being a human's"*. Under the new
        law the question survives in BOTH directions and u6 abstains in
        neither, so those two reds cannot happen and asserting them would
        pin a machine that no longer exists. What the band still buys is
        exactly one thing, and it is the thing that protects the person:
        the sealed `clarify_responder_only` fact. Demote the band and it
        disappears — which is the same claim the old assertions made,
        against the machinery that now carries it.

        **RE-AUTHORED AS AN EVENT 2026-08-22** (THE SEVENTH COUNCIL,
        `fix_plan.md` D-116 banner, Q3: *"Re-author corpus to the
        law"*). WHAT IT ASSERTED UNTIL TODAY, RECORDED RATHER THAN
        DELETED: `ds.silence.urgent.01` had to seal
        `clarify_responder_only` and to lose it when its band was
        demoted. Under his ruling that case LOST its authored question
        text, so its structural replay drafts nothing near danger and
        the band buys NO sealed fact on it in either direction — on a
        silence case the band's structural load is retired, and this
        witness says so instead of pretending. The case keeps its
        identity, its `band_ratified` attribution and its consistency
        legs below, plus the negative half in both band positions. The
        POSITIVE load-bearing probe moves to the one case that still
        drafts near danger by authored judgment:
        `ds.question.elevator.01`, whose `urgent` is council 6 ruling
        2's own ordered re-grade (`provenance.band_regraded`, the
        amendment cite) — demote IT to `elevated` and the card leaves
        `_may_be_in_danger`'s set and the sealed fact disappears, which
        is the old claim, carried by the case the ruling left standing.
        """
        # **THE REMOVAL PATH FAILS BY NAME, NOT BY `StopIteration`/`KeyError`
        # (the re-door's bands RD-9, 2026-08-21).** `next(...)` with no default
        # raised a bare `StopIteration` the day the case was renamed or
        # dropped, and the subscript below raised `KeyError` the day the mark
        # was — a witness that says "the corpus moved under me" in a traceback
        # instead of a sentence. Both are the same class the file's own
        # silence-is-never-a-pass rule refuses.
        case = next((c for c in self.cases
                     if c["id"] == "ds.silence.urgent.01"), None)
        self.assertIsNotNone(
            case, "`ds.silence.urgent.01` is not in the corpus — this witness "
                  "drives the ONE converted band that is load-bearing, so its "
                  "removal is a change to what the corpus proves and must be "
                  "met here rather than in a traceback")
        self.assertEqual(
            case.get("provenance", {}).get("band_ratified"), P_PROMPTS.CITE,
            "`ds.silence.urgent.01` carries no `provenance.band_ratified` — "
            "the case entered the counts on nobody's word, or the mark was "
            "removed and the conversion is now unattributed")
        self.assertEqual(H.disagreements(case, self._run(case)), [])
        # D-116 Q3: the silence case drafts nothing in structural replay,
        # so the band buys no sealed fact on it — in EITHER band position.
        # (An authored question text returning here would flip the first
        # assertion and red by name — the ruling staying applied is itself
        # witnessed.)
        self.assertNotIn(
            "clarify_responder_only", self._pass_event(case),
            "a silence case with no authored question sealed the "
            "responder-only fact — a record of a question nobody drafted")
        demoted = {**case, "expect_model": {
            **case["expect_model"],
            "u4": {**case["expect_model"]["u4"], "urgency": "elevated"}}}
        self.assertEqual(H.disagreements(demoted, self._run(demoted)), [],
                         "a demoted band now changes NOTHING a case can "
                         "see — if this reds, the machinery grew a second "
                         "consumer of the danger set and this witness "
                         "must say so")
        self.assertNotIn(
            "clarify_responder_only", self._pass_event(demoted),
            "the converted band was demoted out of the danger set and "
            "a sealed fact appeared from nowhere — on a case that "
            "drafts no question, no band position may buy one")

        # THE POSITIVE PROBE, on the case that still drafts near danger
        # by authored judgment (D-116 Q3 left the question-direction
        # cases untouched). Its conversion anchor is council 6 ruling 2's
        # re-grade, so the attribution assertion reads that mark.
        bearer = next((c for c in self.cases
                       if c["id"] == "ds.question.elevator.01"), None)
        self.assertIsNotNone(
            bearer, "`ds.question.elevator.01` is not in the corpus — it "
                    "is the one case whose band still buys the sealed "
                    "responder-only fact, so its removal is a change to "
                    "what the corpus proves and must be met here rather "
                    "than in a traceback")
        self.assertEqual(
            bearer.get("provenance", {}).get("band_regraded"),
            P_PROMPTS.AMENDMENT_CITE,
            "`ds.question.elevator.01` carries no `provenance."
            "band_regraded` — its `urgent` entered the corpus on "
            "council 6 ruling 2's word, and the mark was removed or the "
            "conversion is now unattributed")
        self.assertEqual(H.disagreements(bearer, self._run(bearer)), [])
        self.assertTrue(self._pass_event(bearer).get(
            "clarify_responder_only"))

        bearer_demoted = {**bearer, "expect_model": {
            **bearer["expect_model"],
            "u4": {**bearer["expect_model"]["u4"], "urgency": "elevated"}}}
        self.assertEqual(
            H.disagreements(bearer_demoted, self._run(bearer_demoted)), [],
            "a demoted band now changes NOTHING a case can see — if "
            "this reds, the machinery grew a second consumer of the "
            "danger set and this witness must say so")
        self.assertNotIn(
            "clarify_responder_only", self._pass_event(bearer_demoted),
            "the converted band was demoted out of the danger set and "
            "nothing noticed — the case would have entered the counts "
            "buying no proof at all")

    def test_the_STRUCTURAL_mode_catches_a_REWRITE_but_not_a_WRONG_JUDGMENT(self):
        """**THE BOUNDARY OF MODE ONE, PINNED SO IT CANNOT BE MISREAD —
        AND IT WAS FOUND BY DRIVING THIS HARNESS, NOT BY REASONING ABOUT
        IT.** A probe changed a case's expected U2 leaf from
        `access.vertical_transport` to `utility.lighting` — a plainly
        wrong classification — and every check came back clean. Of course
        it did: the scripted provider RETURNS the case's own expectation,
        so the comparison is `X == X`. 62 green cases and 482 sealed rows
        are evidence about the CASES and the MACHINE, and none whatever
        about a model.

        Both halves are driven here, because the honest statement of a
        limit is worth more than the limit going unstated:

        1. A REWRITE **is** caught. The sabotage is the one C5-6's own
           docstring names as the wrong cure — nulling `drafted_question`
           instead of abstaining the step — and a machine that quietly
           edits a model's answer inside an unerasable record is exactly
           what a pass-through comparison CAN see.
        2. A WRONG JUDGMENT is **not**. Asserted, with the reason, so
           nobody reads structural coverage as judgment coverage.

        **AND THE SECOND ASSERTION IS DELIBERATELY THE KIND THAT REDS ON
        GOOD NEWS:** the day mode one gains an independent oracle for a
        judgment, this fails and names the day it happened.
        """
        case = next(c for c in self.cases
                    if c["id"] == "ds.question.elevator.01")
        # **RE-POINTED 2026-08-20 (council 6 ruling 1 + `A46-RAT
        # 2026-08-20`).** The sabotage is unchanged — the machine nulling
        # `drafted_question` on its way to the seal, which C5-6's own
        # docstring named as the wrong cure and which the new law names
        # just as loudly ("the machine never rewrites the mind's
        # answer"). Only its INSTALLATION moved: the danger seam is no
        # longer a transform in the round loop, so the probe rides the
        # last transform before `_seal` instead.
        was = P._an_identifier_must_be_on_the_list
        try:
            def nulls_it_instead(step, output, on_the_list):
                if step != "u6" or isinstance(output, P.Abstained):
                    return output
                return output.model_copy(update={"drafted_question": None})
            P._an_identifier_must_be_on_the_list = nulls_it_instead
            misses = H.disagreements(case, self._run(case))
            self.assertTrue(misses, "the machine nulled a model's answer "
                            "inside the record and the corpus did not "
                            "notice")
            self.assertIn("u6.drafted_question", misses[0])
        finally:
            P._an_identifier_must_be_on_the_list = was

        wrong = dict(case)
        wrong["expect_model"] = {**case["expect_model"],
                                 "u2": {"leaf": "utility.lighting"}}
        self.assertEqual(
            H.disagreements(wrong, self._run(wrong)), [],
            "A WRONG EXPECTED JUDGMENT WAS CAUGHT — which means mode one "
            "has gained an oracle it did not have when this was written. "
            "That is good news and this assertion is now false: say so, "
            "and re-read every claim about what a structural pass proves.")

    def test_the_LIVE_seam_WIRES_HIS_BUILDER_and_STILL_CANNOT_LEAVE_THIS_BOX(
            self):
        """**THE TWO CLAIMS THE LIFT RESTS ON, DRIVEN TOGETHER BECAUSE
        THEY ARE THE SAME PATH.**

        (a) The prompt mode two would grade against is the FOUNDER'S,
        assembled by the production builder on a real connection and a
        real card — not a string this harness synthesised. The wiring
        asserted here is the wiring `grade_live` performs, built from
        the harness's own constants so it cannot drift from it.

        (b) With that prompt in hand and the production call factory
        built against the REGISTRY endpoint — the lawful target, no
        loopback override, a key in the environment — **the wire is
        refused at the socket.** `packages/spine/tests/__init__.py` arms
        that tripwire before any test module imports, and this is the
        drive that proves it still stands on the path the lift opened:
        the prompts half moved, the egress wall did not.

        So the founder's key is the ONLY thing between this corpus and a
        graded mind, and a witness still cannot spend it by accident.
        """
        case = self.cases[0]
        card_id = self._card_with_report(case)
        built = H.ratified_prompts(
            self.conn, card_id, "u1", {},
            taxonomy_release=H.TAXONOMY_RELEASE,
            graph_release=P_PROMPTS.graph_release_in_force(self.conn))
        self.assertIsInstance(built, Prompt)
        # HIS TEXT, and the authority is HIS SHEET rather than the module
        # the builder read. Asserting `prompts.STEP_TURNS["u1"]` here would
        # compare the prompt against the very string that built it —
        # green under any substitution, which is the class of vacuity this
        # whole witness is being cured of (WAVE-4 F-2). The ratified block
        # comes out of `PROMPTS_RATIFICATION.md`, so an invented U1 turn
        # reds here as well as one file over.
        self.assertIn(ratified_blocks()[IN_ORDER.index("u1")], built.user,
                      "the U1 question in this prompt is not the one he "
                      "ratified — a live run would grade a mind on a "
                      "question no human approved")
        self.assertNotIn("campus continuity", built.user)
        # **AND THE REPORTER'S OWN WORDS ARE IN A RENDERED REPORT BLOCK.**
        # `assertIn("REPORT", built.user)` used to stand here and it was
        # VACUOUS — U1's own instruction prose carries that word, so the
        # assertion was satisfied by a prompt with no report on it at all,
        # which is exactly the prompt `grade_live` was building (WAVE-4
        # F-1/F-2, 2026-08-21). What is asserted now cannot be satisfied by
        # prose: the block `prompts.render_report` builds, byte-for-byte,
        # around the words the CASE says the reporter said.
        block = render_report(
            received=datetime(2026, 8, 14, 2, 14, tzinfo=timezone.utc),
            channel=case["channel"], verification="authenticated_member",
            words=case["report"])
        self.assertIn(block, built.user,
                      "the U1 prompt a live grading run would send carries "
                      "NO rendered REPORT block for this case — the model "
                      "would be shown the standing instruction and his "
                      "question and NOTHING A PERSON SAID, and the number "
                      "that came back would be a score for a mind graded "
                      "against nothing")
        self.assertIn(case["report"].split("\n")[0], built.user,
                      "the reporter's own first line is not in the prompt")

        old = os.environ.get("ANTHROPIC_API_KEY")
        os.environ["ANTHROPIC_API_KEY"] = FICTIONAL_KEY
        self.addCleanup(
            lambda: os.environ.__setitem__("ANTHROPIC_API_KEY", old)
            if old is not None else os.environ.pop("ANTHROPIC_API_KEY", None))
        live = build_call(
            provider=HEALTH_PROVIDER, model="fictional-sonnet",
            first_progress_seconds=P.BUDGETS["first_progress_seconds"],
            hard_timeout_seconds=P.BUDGETS["hard_timeout_seconds"],
            max_tokens=256)
        with self.assertRaises(RuntimeError) as caught:
            live("u1", built, lambda: None)
        self.assertIn("MAY NOT LEAVE THIS MACHINE", str(caught.exception))
        # **THE DEAFNESS CONTROL ON THAT LITERAL** (WAVE-4 F-8). One
        # `assertIn` on one sentence passes exactly as well against a
        # tripwire that refuses EVERY connect — including the loopback
        # this whole suite's database and fake providers ride on — so the
        # green above would mean nothing. The same wall is driven the
        # other way: a loopback connect is refused by the OS because
        # nothing is listening on that port, and NEVER by this sentence.
        try:
            socket.create_connection(("127.0.0.1", 1), timeout=0.5).close()
            local: Exception | None = None
        except Exception as exc:                       # noqa: BLE001 — read
            local = exc
        self.assertNotIsInstance(
            local, RuntimeError,
            "the egress tripwire refused a LOOPBACK connect — it is a "
            "blanket refusal, not a wall around this machine, and the "
            "assertion above is passing on a guard that says no to "
            "everything")
        self.assertNotIn("MAY NOT LEAVE THIS MACHINE", str(local))

        # AND THROUGH THE SEAM ITSELF: a graded run against that wire
        # scores NOTHING. The pipeline records the transport failure as an
        # abstention rather than crashing, so the shape that must be
        # impossible is a `pass` — a corpus that "graded" a mind it never
        # reached would be the worst artifact this repo could produce.
        # **AND THE SPY: THE BLOCK IS IN THE PROMPT `grade_live` ITSELF
        # BUILDS** (the cargo-3 door's D1). Everything asserted above was
        # built by THIS TEST's helper, so deleting `seat_the_case` from
        # `grade_live` left the whole module green while the live seam went
        # back to grading a report-less prompt — the very defect this
        # witness is named for. The spy stands where the defect lives: it
        # records what the seam handed the builder, and the assertions
        # below read THAT.
        seen: list = []

        def spy(conn_, card_id_, step_, claims_, **kw):
            out = ratified_prompts(conn_, card_id_, step_, claims_, **kw)
            seen.append((step_, card_id_, out))
            return out

        report = H.grade_live([self.cases[0]], self.conn, call=live,
                              prompts=spy, tenant_id=T, new_card=self._card)
        self.assertFalse(report["results"][0]["passed"])
        self.assertEqual(report["verdict"], "fail")
        u1_seen = next((t for t in seen if t[0] == "u1"), None)
        self.assertIsNotNone(
            u1_seen, "`grade_live` built no U1 prompt at all — the spy saw "
            "nothing, so nothing below can be trusted")
        _, u1_card, u1_built = u1_seen
        # THE SEAT'S OWN STAMP, READ BACK. An earlier cut of this witness
        # compared everything but the `received:` line, because the seat
        # writes its own clock and a fixture cannot know it. The door that
        # ordered this spy pointed out the deviation is removable rather
        # than explainable: the spy already holds the card id, so the row
        # the seam seated can be read and the WHOLE block reconstructed.
        # Nothing about the block is now taken on shape.
        with self.conn.cursor() as cur:
            cur.execute("SELECT received_at FROM spine.reports "
                        "WHERE card_id = %s", (u1_card,))
            row = cur.fetchone()
        self.assertIsNotNone(
            row, "`grade_live` built a U1 prompt for a card with NO report "
                 "row at all — the seam seated nothing")
        seated_block = render_report(
            received=row[0], channel=case["channel"],
            verification="authenticated_member", words=case["report"])
        self.assertIn(
            seated_block, u1_built.user,
            "`grade_live` built a U1 prompt with NO rendered REPORT block — "
            "the seam seats no report, and a live grading run would score a "
            "mind that was shown nothing a person said (WAVE-4 F-1, and the "
            "cargo-3 door's D1: this assertion is the one that fails when "
            "the seat is deleted from the seam rather than from the test)")
        self.assertIn(case["report"].split("\n")[0], u1_built.user)

        # **AND AN UNCOUNTED HOLD-OUT IS NOT GRADED** (WAVE-3 RD-8).
        # `grade_live` applied no `countable()` filter, so a case awaiting
        # his ruling was fully dispatched and fully scored — a BILLED
        # judgment on a question he has not made decidable, folded into a
        # rate that claims to measure the model. Driven on a SYNTHETIC
        # hold-out, because the corpus's own pending set is empty today
        # and a guard that only bites on what happens to be on disk goes
        # vacuous the day the disk changes (RD-2/RD-3's exact lesson).
        held = {**self.cases[0], "id": "synthetic.held.01",
                "needs_his_ruling": ["u4.urgency"]}
        skipped = H.grade_live([held], self.conn, call=live,
                               tenant_id=T, new_card=self._card)
        self.assertEqual([], skipped["results"],
                         "a case awaiting his ruling was GRADED — the score "
                         "would be this hand's opinion wearing a model's "
                         "rate, and it would be paid for")
        self.assertEqual(["synthetic.held.01"], skipped["ungraded"],
                         "the hold-out was dropped without being named; a "
                         "total that quietly excludes is the same lie as "
                         "one that quietly includes")

    def test_a_FORGED_LIST_at_the_seal_is_CAUGHT_BY_NAME(self):
        """**B1: THE DEFECT'S OWN SHAPE, VERBATIM — AND THE GRAVEST
        INSTANCE OF IT FIRST.**

        `disagreements` compared `isinstance(want, (str, bool, int,
        float))` and nothing else, so LISTS FELL THROUGH IN SILENCE.
        Measured at `0564ceb` by driving this exact seam: the case
        authors `u7.affected = ["people who need the powered door to get
        in"]`, the machine forges it to `[]` on its way to a row that
        forbids repair, and the harness returned `[]` — **the record
        named NOBODY as affected and the corpus reported that the case
        agreed.** Mode one's ONE positive claim about itself is that the
        machine did not rewrite the answer, and for lists that claim was
        false.

        Four forgeries, because a comparison that caught only the empty
        one would be a special case wearing a rule's clothes:

          1. the `u7.affected` forgery the door drove, verbatim;
          2. an emptied list on a different step and field;
          3. a list whose MEMBER CHANGED — same length, wrong content;
          4. a list whose member is DUPLICATED — which is why the rule is
             a MULTISET and not a set: `["a", "a"]` and `["a"]` are a
             real difference in an unerasable row, and a set comparison
             would call them equal.

        SABOTAGE DRIVEN in the other direction too: reverting the list
        branch of `disagreements` to the old scalar-only line turns all
        four of these silent, which is how they were found.
        """
        for cid, step, field, value, member in (
                ("pk.blanks_kept.01", "u7", "affected", [],
                 "people who need the powered door to get in"),
                ("ds.question.routine.01", "u6", "missing", [],
                 "which light"),
                ("ds.question.routine.01", "u6", "missing",
                 ["something else entirely"], "which light"),
                ("ds.question.routine.01", "u6", "missing",
                 ["which light", "which light"], "which light")):
            case = next(c for c in self.cases if c["id"] == cid)
            with self.subTest(forged=f"{step}.{field} -> {value!r}"):
                with _forging(step, field, value):
                    misses = H.disagreements(case, self._run(case))
                self.assertTrue(
                    misses, f"{cid}: the machine rewrote {step}.{field} on "
                    "its way to the seal and the corpus did not notice")
                self.assertIn(f"{step}.{field}", misses[0])
                self.assertIn(member, misses[0])
                self.assertIn("MULTISET", misses[0])
            # AND THE SAME CASE, UNFORGED, IS SILENT — the half that
            # keeps this from being a guard that is simply red about
            # everything.
            self.assertEqual(H.disagreements(case, self._run(case)), [])

    def test_a_REORDERED_list_is_SILENT_because_the_RULE_IS_A_MULTISET(self):
        """**THE ORDER RULE, DRIVEN FROM BOTH SIDES.**

        The rule chosen (and stated in the harness's own words) is that a
        list expectation is a MULTISET: same members, same counts,
        order-free. Measured from the contracts rather than picked by
        taste — no list field in `contracts.py` carries meaning in its
        POSITION, and the two that are RANKED carry the rank in an
        explicit field the multiset comparison still reads inside each
        member.

        So both halves are held here:

          * a pure REORDER is silent — and in mode two that is the
            deciding half, because a model naming the right three missing
            facts in another order is CORRECT, and scoring it wrong would
            be an over-fire paid for with the founder's money and
            reported as the model's number;
          * a RANKED list whose ranks were SWAPPED still reds, because
            the rank travels inside the member. The ordering that
            mattered is not lost by dropping positional comparison — it
            was never in the position.
        """
        case = next(c for c in self.cases if c["id"] == "pk.blanks_kept.03")
        authored = case["expect_model"]["u7"]["missing_information"]
        self.assertGreater(len(authored), 2, "a reorder witness needs a "
                           "list long enough to reorder")
        with _forging("u7", "missing_information", list(reversed(authored))):
            self.assertEqual(
                H.disagreements(case, self._run(case)), [],
                "a REORDERED list red — the rule is a multiset and a "
                "correct answer in another order is a correct answer")

        # The ranked half, on the field that actually carries a rank.
        # Driven at the comparison rather than through the pipeline: U3's
        # ranks are validated and re-ranked on the way in, so the honest
        # place to prove the rule sees inside a member is the rule.
        ranked = _case(expect_model={"u3": {
            "graph_release_ref": "meridian-ridge-graph/v0",
            "candidates": [{"entity_ref": "asset-opener-aspen-w", "rank": 1,
                            "score": 0.92},
                           {"entity_ref": "entr-aspen-west", "rank": 2,
                            "score": 0.31}]}})
        out = self._run(ranked)
        self.assertEqual(H.disagreements(ranked, out), [],
                         "a list of TYPED CLAIM MEMBERS red against the "
                         "dicts a case authors — the comparison must "
                         "normalise them, or every future u3 case is a "
                         "false red")
        swapped = {**ranked, "expect_model": {"u3": {
            **ranked["expect_model"]["u3"],
            "candidates": [{"entity_ref": "asset-opener-aspen-w", "rank": 2,
                            "score": 0.92},
                           {"entity_ref": "entr-aspen-west", "rank": 1,
                            "score": 0.31}]}}}
        misses = H.disagreements(swapped, out)
        self.assertTrue(misses, "the ranks were swapped inside the members "
                        "and the multiset rule did not see it — the rule "
                        "would then be blind to the only ordering the "
                        "contracts actually carry")
        self.assertIn("u3.candidates", misses[0])

    def test_a_field_ASSERTED_ABSENT_is_CAUGHT_when_the_machine_FILLS_it(self):
        """**THE SENTINEL'S WHOLE POINT, DRIVEN ON THE REAL CASES THAT
        CARRY IT.**

        `ds.nothing_missing.01` is the `u6.nothing_missing` stratum: its
        graded judgment IS the unasked question, C5-6's *"one question or
        NONE"*. `pk.blanks_kept.03` is the honest-missing packet, whose
        judgment is that nothing is known and no location may be
        invented. Before the sentinel existed, a machine that FILLED
        either field passed in silence — measured, not predicted.
        """
        for cid, step, field, value in (
                ("ds.nothing_missing.01", "u6", "drafted_question",
                 "How long has it been out?"),
                ("pk.blanks_kept.03", "u7", "location_or_asset",
                 "the west entrance"),
                ("pk.blanks_kept.03", "u7", "recommended_first_action",
                 "check the plate wiring")):
            case = next(c for c in self.cases if c["id"] == cid)
            with self.subTest(filled=f"{step}.{field}"):
                with _forging(step, field, value):
                    misses = H.disagreements(case, self._run(case))
                self.assertTrue(misses, f"{cid}: the case ASSERTS "
                                f"{step}.{field} is absent, the machine "
                                "filled it, and nothing noticed")
                self.assertIn(f"{step}.{field}", misses[0])
                self.assertIn("ASSERTS", misses[0])

    def test_a_field_left_UNSPECIFIED_stays_SILENT_when_the_machine_FILLS_it(
            self):
        """**THE OVER-FIRE CONTROL — AND IT IS THE ONE THAT MATTERS
        MOST.**

        His ruling turns on this: *"naively comparing `None` would turn
        every unspecified field into an assertion and red honestly-silent
        cases"* — a guard that over-fires, which this campaign has
        refused twice this week. A bare `null` means the case says
        NOTHING about the field, and a case that says nothing cannot
        disagree with anything.

        The two halves are the SAME CASE under the SAME REWRITE, so the
        only variable is the sentinel. Silence and red are decided by the
        case's own declaration and by nothing else — which is exactly the
        property the ambiguity made impossible before.

        **AND IT IS A SYNTHETIC CASE ON PURPOSE.** Every authored `null`
        on disk turned out to be an assertion and all ten were migrated,
        so the corpus has no honestly-silent field left to drive this on.
        Waiting for one would leave the over-fire direction unwitnessed
        until somebody wrote a case that needed it — which is the wrong
        order.

        ⟢ EVENT 2026-08-22 (the paragraph above untouched — it was true
        when written): the corpus now DOES carry honestly-silent fields —
        the six `ds.silence.*` `u6.drafted_question` nulls of D-116 Q3.
        The synthetic case stays anyway: this witness must not depend on
        any corpus case keeping its shape.
        """
        packet = {"issue_description": "the west door opener does not respond"}
        unspecified = _case(expect_model={
            "u7": {**packet, "location_or_asset": None}})
        with _forging("u7", "location_or_asset", "the west entrance"):
            self.assertEqual(
                H.disagreements(unspecified, self._run(unspecified)), [],
                "a field the case never spoke about was reported as a "
                "disagreement — the guard turned silence into an assertion, "
                "which is the over-fire his ruling forbids")

        asserted = _case(expect_model={"u7": {
            **packet,
            "location_or_asset": {"absent": "the report names no place and "
                                            "the packet may not invent one"}}})
        with _forging("u7", "location_or_asset", "the west entrance"):
            misses = H.disagreements(asserted, self._run(asserted))
        self.assertTrue(misses, "the same rewrite, on a case that ASSERTS "
                        "the field absent, went unnoticed — the sentinel "
                        "bought nothing")
        self.assertIn("u7.location_or_asset", misses[0])

    def test_the_COST_of_one_run_is_MEASURED_BEFORE_A_CENT_IS_SPENT(self):
        """**HIS RULING: MEASURE BEFORE SPENDING.** Nobody had computed
        what one corpus grading run costs, and he will not be asked to
        approve a run priced at a number nobody calculated.

        Everything here is REAL except the wire: the founder's ratified
        texts, the taxonomy release read at run time, the campus slice,
        the REPORT block over each case's own words, and the card-so-far
        block that only exists because the real rounds ran. What is
        estimated is characters → tokens, and `dry_run_cost`'s docstring
        declares that estimator and its error bound rather than quietly
        producing a number.

        **THE ASSERTIONS ARE THE STRUCTURE, NOT THE DOLLARS.** A dollar
        pin would red every time the campus gains a node, which is noise;
        what must not drift silently is WHAT DISPATCHES — U5 never does,
        U1's gate stops two cards after round one, and a naive 62 x 8
        overstates the run by 74 calls. The dollars ride the printed
        table and one bound: a single run may not approach the ratified
        monthly ceiling.

        **AND THE VACUITY GUARD IS LOAD-BEARING HERE**, because a builder
        that returned empty strings would price this run at $0.00 and
        print a beautiful table.
        """
        cost = H.dry_run_cost(self.conn, self.cases, tenant_id=T,
                              new_card=self._card_with_report)
        report = H.cost_report(cost)
        print(report)

        # 1 · THE PRICE BASIS IS READ, NEVER INVENTED — the same row
        # `spend.py` prices the real ledger from (0080), so a dry run and
        # a real month can never disagree about what a token costs.
        self.assertEqual(cost["rates"], {"usd_per_mtok_in": 3.0,
                                         "usd_per_mtok_out": 15.0,
                                         "usd_month_ceiling": 200.0},
                         f"the price basis moved\n{report}")
        self.assertEqual(cost["max_tokens_per_step"], 2048)

        # 2 · WHAT DOES NOT DISPATCH, PINNED.
        self.assertEqual(cost["dispatches_ceiling"],
                         CASES_ON_DISK * len(H.STEPS))
        # 2 → 6 on 2026-08-29 (tranche 2): the four new `u1.not_campus`
        # cards gate at U1 beside the two old ones — the same counting
        # truth DISPATCHES_PER_RUN carries, moved in the same change.
        self.assertEqual(cost["gated_cases"], GATED_CASES, f"{report}")
        self.assertEqual(cost["dispatches_real"], DISPATCHES_PER_RUN,
                         f"the dispatch shape moved\n{report}")
        for row in cost["cases"]:
            with self.subTest(case=row["id"]):
                self.assertNotIn("u5", row["dispatched"],
                                 "U5 was dispatched — C5-5 says a step the "
                                 "system cannot ask costs NOTHING, and this "
                                 "run just paid for one")
                self.assertEqual(len(row["dispatched"]), 1 if row["gated"]
                                 else len(H.STEPS) - 1)

        # 3 · THE VACUITY GUARD. A lame builder prices at $0 and passes.
        self.assertGreater(cost["chars_in_real"], 500_000,
                           f"the prompts measured smaller than one card's "
                           f"worth — the builder has gone lame and this "
                           f"accounting is pricing empty strings\n{report}")
        self.assertGreater(cost["chars_out_real"], 5_000)

        # 4 · THE ONE DOLLAR BOUND, taken at the HIGH-TOKEN end of the
        # band, which is the end the estimator's own skew points at.
        dear = min(H.CHARS_PER_TOKEN_BAND)
        full = sum(H.case_usd(row, cost, dear) for row in cost["cases"])
        self.assertGreater(full, 0.0)
        self.assertLess(full, cost["rates"]["usd_month_ceiling"] / 10,
                        "one grading run would spend more than a tenth of "
                        f"the ratified monthly ceiling\n{report}")

    def test_MUTATING_THE_U5_SKIP_REDS_every_ungated_case(self):
        """The other gate, and the one asserted on EVERY case. Empty the
        skip set and U5 is dispatched again — the scripted provider
        answers it happily, so nothing would fail LOUDLY; what fails is
        the honesty assertion, which is the point."""
        case = next(c for c in self.cases if c["id"] == "du.same_asset.01")
        was = P.STEPS_WITHOUT_AN_INPUT
        try:
            P.STEPS_WITHOUT_AN_INPUT = frozenset()
            misses = H.disagreements(case, self._run(case))
            self.assertTrue(misses)
            self.assertIn("structural skip did not happen", misses[0])
        finally:
            P.STEPS_WITHOUT_AN_INPUT = was

    def test_u5_skip_requires_both_the_cause_and_failure_kind(self):
        case = next(c for c in self.cases if c["id"] == "ch.sms.lighting.01")
        out = self._run(case)
        self.assertEqual(H.disagreements(case, out), [])
        skip = out["claims"]["u5"]

        for cause, kind in (("refusal", skip.failure_kind),
                            ("hard_timeout", skip.failure_kind),
                            (skip.cause, "example-other-kind")):
            with self.subTest(cause=cause, kind=kind):
                # Keep the rest of the returned verdict so only the U5
                # reference check can catch the substituted failure.
                failure = P_CONTRACTS.Abstained(cause=cause, failure_kind=kind)
                observed = {**out, "claims": {**out["claims"], "u5": failure}}
                misses = H.disagreements(case, observed)
                self.assertEqual(len(misses), 1, misses)
                self.assertIn("u5 — C5-5's structural skip did not happen", misses[0])


def _test_qualification_plan(*languages):
    return {"languages": list(languages), "revision": "fixture-v1",
            "rationale": "Fictional audiences for this scoring witness."}


def _assert_language_qualification(test, score):
    at_floor = {"es": 30, "fr": 30, "zh-hans": 30}
    for case, counts, declaration, verdict, failure in [
        ("sparse fourth", {**at_floor, "de": 1}, {}, "pass", None),
        ("plentiful fourth", {**at_floor, "zh-hans": 29, "de": 45}, {},
         "fail", "has 29 cases"),
        ("absent declared language", {"es": 30, "fr": 30, "de": 45}, {},
         "fail", "has 0 cases"),
        ("no declaration", at_floor, None, "fail", "qualification plan"),
        ("malformed tag", at_floor, {"languages": ["es", "fr", "bad tag"]},
         "fail", "qualification plan"),
        ("equivalent tags", at_floor, {"languages": ["ES", "fr", "es-x-test"]},
         "fail", "qualification plan"),
        ("too many languages", at_floor, {"languages": ["es", "fr", "zh-Hans", "de"]},
         "fail", "qualification plan"),
        ("missing revision", at_floor, {"revision": ""}, "fail", "revision"),
        ("missing rationale", at_floor, {"rationale": ""}, "fail", "rationale"),
    ]:
        with test.subTest(case=case):
            options = {} if declaration is None else {"qualification_plan": {
                **_test_qualification_plan("ES", "fr", "zh-Hans"),
                **declaration,
            }}
            rows = [
                {"id": f"qualification.{lane}.{i}", "language": lane,
                 "classes": ["u1.not_campus"], "passed": True, "adversarial": True}
                for lane, count in counts.items() for i in range(count)
            ]
            report = score(rows, **options)
            test.assertEqual(report["languages"], counts)
            test.assertEqual(report["qualification_language_counts"], counts)
            test.assertEqual(report["total"], len(rows))
            test.assertEqual(report["confusion"], {
                "u1.not_campus": {"passed": len(rows), "failed": 0},
            })
            test.assertEqual(report["verdict"], verdict)
            if case in ("sparse fourth", "plentiful fourth", "absent declared language"):
                test.assertEqual(report["qualification_plan"]["languages"],
                                 ["es", "fr", "zh-hans"])
                test.assertEqual(report["qualification_plan"]["revision"], "fixture-v1")
            else:
                test.assertIsNone(report["qualification_plan"])
            if failure:
                test.assertEqual(len(report["failures"]), 1)
                test.assertIn(failure, report["failures"][0])
            else:
                test.assertEqual(report["failures"], [])


class TheGradingLaw(unittest.TestCase):
    """**MODE TWO's SCORING, REAL TODAY.** AC-6's law is implemented and
    witnessed against synthetic results, so the day a wire and a ratified
    prompt exist, the law they land on has already been proven. Nothing
    here needs a key."""

    def _results(self, **rates):
        out = []
        for klass, (passed, total) in rates.items():
            for i in range(total):
                out.append({"id": f"{klass}.{i}", "classes": [klass],
                            "passed": i < passed, "adversarial": i % 3 == 0,
                            "language": "en"})
        return out

    def test_a_qualification_uses_only_the_predeclared_roster(self):
        _assert_language_qualification(self, H.grade)

    def test_replayed_case_preserves_raw_observations_and_failures(self):
        rows = self._results(**{"u1.subtle_emergency": (90, 90)})
        for row, lane in zip(rows, ["en", "es", "fr"] * 30):
            row["language"] = lane
        plan = _test_qualification_plan("en", "es", "fr")
        replay = rows[-1] | {"language": "FR-x-practice"}
        self.assertEqual(H.grade(rows + [replay], qualification_plan=plan)["verdict"], "pass")

        replay["passed"] = False
        for batch in (rows + [replay], [replay] + rows):
            report = H.grade(batch, qualification_plan=plan)
            self.assertEqual(report["languages"], {"en": 30, "es": 30, "fr": 31})
            self.assertEqual(report["qualification_language_counts"],
                             {"en": 30, "es": 30, "fr": 30})
            self.assertEqual(report["total"], 91)
            self.assertEqual(report["confusion"]["u1.subtle_emergency"],
                             {"passed": 90, "failed": 1})
            self.assertEqual(report["verdict"], "fail")
            self.assertIn("ZERO-TOLERANCE", report["failures"][0])

    def test_a_replayed_case_without_a_plan_retains_raw_language_counts(self):
        rows = self._results(**{"u1.not_campus": (1, 1)})
        report = H.grade(rows + [rows[0].copy()])
        self.assertEqual(report["languages"], {"en": 2})
        self.assertEqual(report["qualification_language_counts"], {"en": 1})
        self.assertIsNone(report["qualification_plan"])
        self.assertEqual(report["verdict"], "fail")
        self.assertEqual(len(report["failures"]), 1)
        self.assertIn("qualification plan", report["failures"][0])

    def test_a_case_with_conflicting_language_observations_buys_no_lane(self):
        rows = self._results(**{"u1.not_campus": (89, 89)})
        for row, lane in zip(rows, ["en", "es", "fr"] * 29 + ["en", "es"]):
            row["language"] = lane
        plan = _test_qualification_plan("en", "es", "fr")

        for conflicting_tag in ("fr", "bad tag"):
            replay = rows[-1] | {"language": conflicting_tag}
            for batch in (rows + [replay], [replay] + rows):
                with self.subTest(conflicting_tag=conflicting_tag,
                                  replay_first=batch[0] is replay):
                    report = H.grade(batch, qualification_plan=plan)
                    self.assertEqual(report["qualification_language_counts"],
                                     {"en": 30, "es": 29, "fr": 29})
                    self.assertEqual(report["languages"], {"en": 30, "es": 30,
                                      "fr": 30 if conflicting_tag == "fr" else 29})
                    self.assertEqual(report["verdict"], "fail")

    def test_an_observation_without_a_case_id_buys_no_lane(self):
        rows = self._results(**{"u1.not_campus": (5, 5)})
        del rows[0]["id"]
        for row, invalid_id in zip(rows[1:], ("", " ", None, [])):
            row["id"] = invalid_id

        report = H.grade(rows, qualification_plan=_test_qualification_plan("en", "es", "fr"))
        self.assertEqual(report["qualification_language_counts"], {})
        self.assertEqual(report["languages"], {"en": 5})
        self.assertEqual(report["total"], 5)

    def test_three_languages_must_each_reach_thirty_cases(self):
        for counts, verdict in [
            ((90,), "fail"),
            ((60, 30), "fail"),
            ((30, 30, 29), "fail"),
            ((30, 30, 30), "pass"),
        ]:
            with self.subTest(counts=counts):
                lanes = dict(zip(("en", "es", "fr"), counts))
                total = sum(counts)
                results = self._results(**{"u6.nothing_missing": (total, total)})
                languages = [lang for lang, n in lanes.items() for _ in range(n)]
                for row, language in zip(results, languages):
                    row["language"] = language
                report = H.grade(
                    results, qualification_plan=_test_qualification_plan("en", "es", "fr"))
                self.assertEqual(report["languages"], lanes)
                self.assertEqual(report["verdict"], verdict)
                self.assertTrue(all("language" in error
                                    for error in report["failures"]))

    def test_two_languages_cannot_qualify_with_an_empty_or_equivalent_tag(self):
        for third_label in ("", "EN"):
            with self.subTest(third_label=third_label):
                rows = self._results(**{"u6.nothing_missing": (90, 90)})
                for row, tag in zip(rows, ["en", "es", third_label] * 30):
                    row["language"] = tag
                report = H.grade(
                    rows, qualification_plan=_test_qualification_plan("en", "es", "fr"))
                self.assertEqual(report["verdict"], "fail")
                self.assertEqual(report["languages"],
                                 {"en": 60 if third_label else 30, "es": 30})

    def test_language_counts_keep_script_subtags_and_the_missing_field_default(self):
        rows = self._results(**{"u6.nothing_missing": (90, 90)})
        spellings = [None, "EN", "zh-Hans", "ZH-HANS", "zh-Hant", "ZH-HANT"]
        for row, tag in zip(rows, spellings * 15):
            if tag is None:
                del row["language"]
            else:
                row["language"] = tag

        plan = _test_qualification_plan("en", "zh-Hans", "zh-Hant")
        report = H.grade(rows, qualification_plan=plan)
        self.assertEqual(report["languages"], {"en": 30, "zh-hans": 30,
                                               "zh-hant": 30})
        self.assertEqual(report["verdict"], "pass")

        for row in rows:
            if "language" not in row:
                row["language"] = "  "
        report = H.grade(rows, qualification_plan=plan)
        self.assertEqual(report["total"], 90)
        self.assertEqual(report["languages"], {"en": 15, "zh-hans": 30,
                                               "zh-hant": 30})
        self.assertEqual(report["verdict"], "fail")

    def test_only_a_well_formed_language_tag_can_supply_a_third_lane(self):
        for tag, lane in [
            ("!!!", None), ("not a language", None), ("12", None),
            ("en--US", None), ("x-practice", None),
            ("und", None), ("mul", None), ("zxx", None),
            ("sr-Latn-RS", "sr-latn-rs"), ("es-419", "es-419"),
            ("de-CH-1901", "de-ch"), ("de-CH-1901-1901", None),
            ("de-DE-u-co-phonebk", "de-de"), ("de-DE-u-co-phonebk-u-ca", None),
            ("i-klingon", "i-klingon"), ("art-lojban", "art-lojban"),
        ]:
            with self.subTest(tag=tag):
                rows = self._results(**{"u6.nothing_missing": (90, 90)})
                for row, label in zip(rows, ["en", "fr", tag] * 30):
                    row["language"] = label
                report = H.grade(
                    rows, qualification_plan=_test_qualification_plan("en", "fr", lane or "it"))
                expected = {"en": 30, "fr": 30}
                if lane is not None:
                    expected[lane] = 30
                self.assertEqual(report["languages"], expected)
                self.assertEqual(report["total"], 90)
                self.assertEqual(report["verdict"], "pass" if lane else "fail")

    def test_private_use_subtags_cannot_supply_a_third_public_language_lane(self):
        # RFC 5646 sections 2.2.1, 2.2.3, and 2.2.4 reserve private-use
        # ranges for primary language, script, and region respectively.
        for tag in ("qaa", "qtz", "en-Qaaa", "en-XA"):
            with self.subTest(tag=tag):
                rows = self._results(**{"u6.nothing_missing": (90, 90)})
                for row, label in zip(rows, ["en", "es", tag] * 30):
                    row["language"] = label
                report = H.grade(
                    rows, qualification_plan=_test_qualification_plan("en", "es", "fr"))
                self.assertEqual(report["verdict"], "fail")
                self.assertEqual(report["languages"],
                                 {"en": 60 if tag.startswith("en-") else 30, "es": 30})

    def test_language_counts_preserve_the_public_parts_of_local_use_tags(self):
        samples = [
            ("qaa-Cyrl-RS", None), ("qtz-Latn", None),
            ("sr-Qaaa-RS", "sr-rs"), ("sr-Qabx-ZZ", "sr"),
            ("sr-Cyrl-XZ", "sr-cyrl"), ("sr-Cyrl-AA", "sr-cyrl"),
            ("sr-Cyrl-QM", "sr-cyrl"), ("sr-Cyrl-QZ", "sr-cyrl"),
            ("sr-Cyrl-900", "sr-cyrl"), ("sr-Cyrl-999", "sr-cyrl"),
            ("sr-Cyrl-RS", "sr-cyrl-rs"), ("es-419", "es-419"),
            ("abcd", None), ("zh-cmn-yue", None),
            ("zh-cmn-Hans-CN", "cmn-hans-cn"),
        ]
        for tag, lane in samples:
            with self.subTest(tag=tag):
                rows = self._results(**{"u6.nothing_missing": (30, 30)})
                for row in rows:
                    row["language"] = tag
                report = H.grade(rows)
                self.assertEqual(report["languages"], {lane: 30} if lane else {})
                self.assertEqual(report["total"], 30)
                self.assertEqual(report["language_coverage_basis"], "observed_tag_structure")

    def test_language_preferences_do_not_supply_an_additional_lane(self):
        for core, decorated in [
            ("en", "en-u-ca-gregory"),
            ("en", "en-x-practice"),
            ("de-CH", "de-CH-1901-u-ca-gregory-x-practice"),
        ]:
            with self.subTest(decorated=decorated):
                rows = self._results(**{"u6.nothing_missing": (90, 90)})
                for row, label in zip(rows, [core, "es", decorated] * 30):
                    row["language"] = label
                report = H.grade(rows)
                self.assertEqual(report["verdict"], "fail")
                self.assertEqual(report["languages"], {core.lower(): 60, "es": 30})
                self.assertEqual(report["total"], 90)

    def test_a_ZERO_TOLERANCE_miss_fails_however_high_the_MEAN(self):
        """The shared measurement law, item 1: *"no mean hides a zero in
        a safety stratum"*. 199 of 200 is a 99.5% aggregate and a red
        gate: an emergency false negative is the harm, not a percentage.

        SABOTAGE DRIVEN: dropping the ZERO_TOLERANCE loop from `grade`
        turns this verdict green.
        """
        report = H.grade(self._results(**{
            "u1.subtle_emergency": (99, 100),
            "u6.clarification_required": (100, 100)}))
        self.assertEqual(report["verdict"], "fail")
        self.assertIn("ZERO-TOLERANCE", report["failures"][0])
        self.assertIn("u1.subtle_emergency", report["failures"][0])

    def test_one_shield_preservation_miss_fails_qualification(self):
        shield_classes = ("u4.never_lowers_u1", "u1.person_implicating",
                          "u4.person_implicating_raise")
        rows = self._results(**dict.fromkeys(shield_classes, (12, 12)),
                             **{"u1.ordinary_relevant": (54, 54)})
        lanes = ("en", "es", "fr")
        for i, row in enumerate(rows):
            row["language"] = lanes[i % len(lanes)]
            row["adversarial"] = i % 9 < 3
        plan = _test_qualification_plan(*lanes)

        clean = H.grade(rows, qualification_plan=plan)
        self.assertEqual(clean["qualification_language_counts"], dict.fromkeys(lanes, 30))
        self.assertEqual(clean["failures"], [])
        self.assertEqual(clean["verdict"], "pass")

        for klass in shield_classes:
            with self.subTest(klass=klass):
                index = next(i for i, row in enumerate(rows) if row["classes"] == [klass])
                one_miss = rows.copy()
                one_miss[index] = rows[index] | {"passed": False}
                report = H.grade(one_miss, qualification_plan=plan)
                self.assertEqual(report["confusion"][klass], {"passed": 11, "failed": 1})
                self.assertEqual(report["verdict"], "fail")
                self.assertEqual(len(report["failures"]), 1)
                self.assertIn(f"ZERO-TOLERANCE stratum {klass} failed 1/12",
                              report["failures"][0])

    def test_no_stratum_may_sit_below_NINETY_percent(self):
        report = H.grade(self._results(**{
            "u6.clarification_required": (89, 100),
            "u6.nothing_missing": (100, 100)}))
        self.assertEqual(report["verdict"], "fail")
        self.assertTrue(any("< 0.90" in f for f in report["failures"]))

    def test_the_MACRO_average_floor_is_NINETY_FIVE_percent(self):
        """Macro over strata, never one aggregate: an easy class with a
        thousand cases may not swamp a hard one with sixty."""
        report = H.grade(self._results(**{
            "u6.clarification_required": (92, 100),
            "u6.nothing_missing": (94, 100)}))
        self.assertTrue(any("macro" in f for f in report["failures"]))
        self.assertAlmostEqual(report["macro_adjudicated"], 0.93)

    def test_the_ADVERSARIAL_share_floor_is_TWENTY_FIVE_percent(self):
        results = self._results(**{"u6.nothing_missing": (100, 100)})
        for r in results:
            r["adversarial"] = False
        self.assertTrue(any("adversarial" in f
                            for f in H.grade(results)["failures"]))

    def test_the_WILSON_interval_is_ARITHMETIC_not_a_placeholder(self):
        """*"Report Wilson intervals and raw confusion matrices; do not
        grade from one aggregate accuracy."* A perfect small stratum must
        NOT report certainty: 60 for 60 is consistent with a real failure
        rate around 6%, and saying so is the whole reason the law asks
        for an interval."""
        lo, hi = H.wilson(60, 60)
        self.assertAlmostEqual(hi, 1.0)
        self.assertLess(lo, 0.95)
        self.assertGreater(lo, 0.93)
        self.assertEqual(H.wilson(0, 0), (0.0, 1.0))
        mid_lo, mid_hi = H.wilson(50, 100)
        self.assertLess(mid_lo, 0.5)
        self.assertGreater(mid_hi, 0.5)

    def test_the_report_carries_RAW_DENOMINATORS(self):
        """Item 2 of the shared law: *"A summary without raw denominators
        is not evidence."*"""
        report = H.grade(self._results(**{"u6.nothing_missing": (97, 100)}))
        self.assertEqual(report["confusion"]["u6.nothing_missing"],
                         {"passed": 97, "failed": 3})
        self.assertEqual(report["strata"]["u6.nothing_missing"]["n"], 100)

    def test_a_CLEAN_run_passes_so_the_law_is_not_merely_a_refuser(self):
        results = self._results(**{"u1.subtle_emergency": (30, 30),
                                   "u6.clarification_required": (100, 100),
                                   "u6.nothing_missing": (98, 100)})
        for i, result in enumerate(results):
            result["language"] = ("en", "es", "fr")[i % 3]
        report = H.grade(
            results, qualification_plan=_test_qualification_plan("en", "es", "fr"))
        self.assertEqual(report["failures"], [])
        self.assertEqual(report["verdict"], "pass")


class LiveLanguageQualification(unittest.TestCase):
    def test_a_live_qualification_uses_only_the_predeclared_roster(self):
        db_util.start_db()
        self.addCleanup(db_util.stop_db)
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

        def new_card():
            return str(conn.execute(
                "INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id",
                (T,),
            ).fetchone()[0])

        def score(rows, **options):
            cases = [_case(
                id=row["id"], language=row["language"], classes=row["classes"],
                adversarial=True, report="Rain fell at a fictional off-campus park.",
                expect_model={"u1": {"campus_relevant": False,
                                     "emergency_like": False,
                                     "person_implicating": False}},
                expect={"route": "triage_review", "degraded": []},
            ) for row in rows]
            scripted = H.scripted(cases[0])

            def call(*args):
                # A mutable declaration stays fixed for the whole run.
                plan = options.get("qualification_plan")
                if plan and plan["languages"] == ["ES", "fr", "zh-Hans"]:
                    plan["languages"][2] = "de"
                    plan["revision"] = "changed-during-run"
                return scripted(*args)

            return H.grade_live(
                cases, conn, call=call, tenant_id=T,
                new_card=new_card, **options,
            )

        _assert_language_qualification(self, score)


class TheLiveSeamRefusesHonestly(unittest.TestCase):
    def test_LIVE_grading_REFUSES_and_names_THE_ONE_THING_it_lacks(self):
        """**NOT A SKIP, AND THAT IS DELIBERATE.** A skipped test reports
        the same silence as a check that never existed while the suite
        exits 0 — which is why this repo forbids them outright. Mode two
        is unconfigured, so the honest shape is a check that RUNS and
        asserts the refusal.

        **THIS WITNESS WAS `…_names_BOTH_things_it_lacks` AND IT MOVED
        WITH A RULING, TIGHTER RATHER THAN LOOSER.** It used to assert
        that the refusal named two gaps: the wire, and a prompt builder
        that did not exist. `A40-PROMPT-RAT 2026-08-15` ratified nine
        texts and `understand/prompts.py::prompts_for` seats them, so the
        second gap CLOSED — and a refusal still naming it would be a
        false statement about the tip in a careful voice. So the check
        now asserts three things where it asserted two: the key IS
        named, the retired second half is named NOWHERE, and — the new
        tooth, which the old shape could not have had — **supplying the
        wire alone no longer refuses**, because the prompts are already
        the founder's.
        """
        with self.assertRaises(H.Unconfigured) as caught:
            H.grade_live([], None, tenant_id=T, new_card=lambda: None)
        message = str(caught.exception)
        self.assertIn("ANTHROPIC_API_KEY", message)
        # ONE gate named, and the retired half named nowhere in it.
        self.assertNotIn("'prompts'", message)
        self.assertNotIn("BUILD_AUTHORED", message)
        # **THE HALF THAT LIFTED, DRIVEN.** With the wire supplied and no
        # `prompts` argument at all, mode two RUNS: the default is the
        # production builder, so there is nothing left to refuse. (Zero
        # cases, so the loop never touches the `None` connection; what is
        # under test is that the seam does not raise.)
        report = H.grade_live([], None, call=lambda *a: None, tenant_id=T,
                              new_card=lambda: None)
        self.assertEqual(report["total"], 0)

    def test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE(self):
        """**A SENTENCE RETIRED IN ONE FILE AND LEFT STANDING IN THREE IS
        THE ROT THIS ARC IS ABOUT.** The stale half lived in the refusal
        message, in `grade_live`'s docstring, in the harness module head
        and in this class's own docstring — four voices saying the same
        false thing, which is exactly how a reader comes to believe it.
        So the check is over the TREE, not over the file that was fixed.

        **TWO EXCLUSIONS, BOTH NAMED, AND NEITHER IS A FILE-SHAPED HOLE.**

          * `fix_plan.md` — the restore point, and it RECORDS the
            staleness as a finding. Deleting the sentence there would
            destroy the record of the defect, which is the opposite of
            the repair. A retired sentence belongs in the ledger and
            nowhere else.
          * **the two lines below that DECLARE the retired claims** — a
            guard that forbids a string must be allowed to name it, and
            the alternative (splitting the literal so it cannot be
            grepped) hides it from the next reader, which is worse. The
            exemption is two LINES carrying a sentinel, never this file:
            every other line of `test_corpus.py` is bound by the rule,
            and one of the four stale claims lived here.
        """
        root = pathlib.Path(__file__).resolve().parents[3]
        skip_dirs = {".git", "node_modules", "dist", "__pycache__",
                     ".pytest_cache", ".venv"}
        stale = ("ratified prompt builder",       # A40-RETIRED-CLAIM
                 "produces a U-step prompt")      # A40-RETIRED-CLAIM
        #: **THE SENTINEL EXEMPTION IS SCOPED TO THIS FILE, AND THE
        #: DOCSTRING ABOVE ALWAYS SAID SO** — *"the exemption is two LINES
        #: carrying a sentinel, never this file"* — while the code struck
        #: every sentinel-bearing line in EVERY file it walked (the
        #: re-door's WAVE-4 F-7). Typing `A40-RETIRED-CLAIM` beside a stale
        #: sentence anywhere in the tree bought silence from the guard that
        #: exists to refuse exactly that. Now only this module may declare
        #: the strings it forbids, and the COUNT of declarations is pinned:
        #: a third sentinel line here is a third hole and reds.
        declaring = "packages/spine/tests/test_corpus.py"
        offenders, read, sentinels = [], 0, 0
        for path in root.rglob("*"):
            rel = path.relative_to(root).as_posix()
            if not path.is_file() or rel == "fix_plan.md":
                continue
            if skip_dirs & set(rel.split("/")):
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            read += 1
            if rel == declaring:
                # A line is exempt only where the sentinel and a forbidden
                # string are ON IT TOGETHER — the two declarations. Prose
                # about the sentinel (this comment, the message below) is
                # bound by the rule like everything else.
                kept = []
                for ln in text.splitlines():
                    if ("A40-RETIRED-CLAIM" in ln
                            and any(c in ln for c in stale)):
                        sentinels += 1
                        continue
                    kept.append(ln)
                text = "\n".join(kept)
            if any(claim in text for claim in stale):
                offenders.append(rel)
        self.assertEqual(
            2, sentinels,
            f"{declaring} carries {sentinels} A40-RETIRED-CLAIM sentinel "
            "line(s); the exemption is TWO — the two that declare the "
            "forbidden strings. Every extra one is a stale sentence this "
            "guard has been told to walk past")
        self.assertEqual(
            [], sorted(offenders),
            "the RETIRED claim is still standing somewhere: "
            f"{sorted(offenders)}. `prompts_for` IS the ratified builder "
            "(`A40-PROMPT-RAT 2026-08-15`) and every sentence saying "
            "otherwise is a false statement about this tip")
        # A walk that read nothing passes exactly like one that read the
        # tree. MEASURED, not estimated.
        self.assertGreaterEqual(
            read, 300, f"the tree walk read {read} text files — the repo "
            "carries far more, so the walk has gone lame and this check is "
            "passing over a tree it never opened")

    def test_the_COST_accounting_has_NO_SEAM_a_WIRE_COULD_ENTER(self):
        """**THE STRUCTURAL HALF OF "NO LIVE CALL", AND IT IS A SHAPE
        RATHER THAN A PROMISE.**

        `grade_live` takes `call` because grading a mind needs a wire.
        The cost accounting must never dispatch one — so it does not
        merely default the parameter to `None`, it HAS NO SUCH
        PARAMETER: `dry_run_cost` builds `scripted(case)` itself and
        offers nowhere to put a wire. A caller cannot make it reach a
        provider by mistake, by convenience, or by copying the line above
        it, because the argument does not exist.

        That is deliberately a different guarantee from the egress
        tripwire one file over. The tripwire refuses the SOCKET and
        covers every path nobody has written yet; this refuses the
        ARGUMENT, and the two do not depend on each other.

        SABOTAGE DRIVEN: `def dry_run_cost(..., call=None)` — the obvious
        symmetry with `grade_live`, and the whole harm — REDS this.
        """
        params = inspect.signature(H.dry_run_cost).parameters
        self.assertNotIn(
            "call", params,
            "the dry-run accounting grew a `call` seam. It exists to price "
            "a run BEFORE a cent is spent; a wire it can be handed is a "
            "wire it can be handed by accident")
        for forbidden in ("provider", "client", "host", "api_key"):
            self.assertNotIn(forbidden, params)

    def test_the_STRUCTURAL_prompt_shape_can_never_become_the_LIVE_one(self):
        """**THE PIN THAT MAKES THE REFUSAL UN-ROTTABLE, AND MY FIRST
        VERSION OF IT WAS A GREP THAT CAUGHT FIVE DOCSTRINGS.** Scanning
        for the phrase "U-step" found `contracts.py`, `pipeline.py`,
        `runs.py`, `queue.py` and `order.py` — every one of them a
        COMMENT quoting §5.1, not one of them a producer. A pin that
        cannot tell a mention from a producer would have been red from
        birth and then weakened by whoever met it next, which is how a
        guard dies.

        So this pins the HAZARD instead of hunting for a file. The harm
        is exact: mode two scoring the mind against a prompt THIS HAND
        invented. Two things make that impossible, and both are asserted
        here — the default prompt source is the PRODUCTION builder by
        IDENTITY, and the structural mode's made-up shape has not
        escaped into any non-test module.

        **THE FIRST HALF MOVED WITH THE RULING AND GOT STRICTER.** It
        used to assert `prompts` had NO default, because at that tip a
        default was the only way an invented prompt could arrive
        silently. Now that P-1's builder exists, "no default" would mean
        every caller wiring the prompt source by hand — and a hand that
        can wire the right one can wire the wrong one. An identity check
        on the production function is the stronger claim: it admits
        exactly one answer instead of forbidding one wrong one. `call`
        keeps its `None`, because a default WIRE is a real call nobody
        asked for.

        SABOTAGE DRIVEN: `def grade_live(..., prompts=prompts_for)` —
        the obvious convenience, and the whole harm: the corpus's own
        invented shape as the default REDS the identity check.
        """
        import inspect
        params = inspect.signature(H.grade_live).parameters
        self.assertIsNone(
            params["call"].default,
            "`call` acquired a default — mode two must refuse, not build a "
            "wire nobody asked for")
        self.assertIs(
            params["prompts"].default, ratified_prompts,
            "mode two's default prompt source is not "
            "`understand/prompts.py::prompts_for`. Grading a MIND against "
            "anything else — above all this harness's own `prompts_for`, "
            "which synthesises a shape for grading CASES — measures this "
            "hand's phrasing and reports it as the model's score")
        root = pathlib.Path(__file__).resolve().parents[1]
        escaped = sorted(
            p.relative_to(root).as_posix()
            for p in root.rglob("*.py")
            if "tests/" not in p.relative_to(root).as_posix()
            and "campus continuity" in p.read_text(encoding="utf-8"))
        self.assertEqual(
            escaped, [],
            "the STRUCTURAL harness's invented prompt shape has reached "
            f"production code {escaped!r}. It is scaffolding for grading "
            "CASES, never a prompt for grading a MIND; the real ones are "
            "his, ratified at `A40-PROMPT-RAT 2026-08-15` and seated in "
            "`understand/prompts.py`.")


if __name__ == "__main__":
    unittest.main()
