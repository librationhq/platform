# THE WIRE · THE NINE RATIFIED TEXTS, AND THE BUILDER THAT ASSEMBLES THEM.
#
# **THE GUARD IS THE POINT, AND IT IS THE A35 LEXICON-GUARD PATTERN AIMED AT
# THE GRAVEST PROSE IN THE REPO.** `PROMPTS_RATIFICATION.md` carries ten
# fenced `text` blocks the founder ratified on 2026-08-15 — the standing
# instruction, the REPORT block's shape, and the eight step turns. This
# module re-extracts every one of them from the sheet and holds
# `understand/prompts.py`'s strings BYTE-EQUAL to what he ruled.
#
# Without it a ratification means nothing one commit later, and it would fail
# SILENTLY: the model would be asked a question he never approved, the answer
# would route a real person's report, and `spine.ai_runs` would seal the
# digest of the drifted string into a row that forbids repair. Nothing else
# in this repo could notice — the pipeline validates the ANSWER's shape and
# has no opinion whatever about the question.
#
# What each class asserts, and why each is a different failure:
#
#   1. THE TEXTS — every string byte-equal to its block, and the set TOTAL
#      (exactly ten, in the sheet's own order). A word changed here goes RED
#      naming the text; a block ADDED to the sheet with no seat in code goes
#      RED too, because a ratified text nothing carries is a ruling that
#      never landed.
#   2. THE SLOTS — the two bracketed spans he ratified AS SLOTS are still
#      literal substrings of their texts, and the assembled prompt carries
#      NO bracket. A slot that silently stopped matching would ship the
#      literal words "[the 37 words of issue-taxonomy/v0…]" to a model.
#   3. THE SHAPE — `render_report` reproduces `REPORT_BLOCK_EXAMPLE` byte
#      for byte from the golden case's own four values. A stored template
#      nothing renders is a shape free to drift from the prompt it claims
#      to describe.
#   4. THE SLICE (F-7) — the campus list is the 12 place/asset nodes of the
#      graph release in force, never routing's furniture, and the
#      NAMEABLE/FURNITURE partition is TOTAL over the ratified ontology's
#      entity types.
#   5. THE ASSEMBLY (P-1) — per step, with the card so far rendered as
#      CLAIMS and its prose withheld.
import datetime
import hashlib
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import prompts as P  # noqa: E402
from packages.spine.understand.contracts import (  # noqa: E402
    Abstained, STEPS, U1Relevance, U3Resolution, U5Duplicates)
from packages.spine.understand.runs import Prompt  # noqa: E402

#: "the caller said nothing" vs "the caller said no release" — a
#: `None` graph release is a real answer (an unseeded campus), so the
#: helper below needs a sentinel to tell the two apart.
_UNSET = object()


class _RollBack(Exception):
    """Raised to unwind a control that must leave nothing behind."""


def _first_listed_id(user_turn: str) -> str:
    """The first `node_id` out of the campus list a prompt actually pasted.

    `render_campus_list` writes `  <node_id> · <label>` under the release
    id, so this reads what the MODEL was shown rather than what the test
    thinks the campus is — which is the whole point of the witnesses that
    use it.
    """
    for line in user_turn.splitlines():
        if line.startswith("  ") and " · " in line:
            return line.strip().split(" · ", 1)[0]
    raise AssertionError("the prompt pasted no campus list at all")


T = db_util.TENANT
REPO = pathlib.Path(__file__).resolve().parents[3]
SHEET = REPO / "PROMPTS_RATIFICATION.md"

#: The sheet's ten `text` blocks, in document order, named. The ORDER is the
#: pin: §2's standing instruction, the user-turn REPORT shape, then §3's
#: eight in the DAG's own order.
IN_ORDER = ("standing_instruction", "report_block") + STEPS

#: The twelve ids the sheet names as *"the node ids a report could name"*,
#: measured from migration 0032 rather than trusted from the prose.
THE_TWELVE = (
    "asset-elev-aspen-3", "asset-hvac-cedar", "asset-lighting-quad",
    "asset-opener-aspen-w", "bldg-aspen", "bldg-cedar", "campus-meridian",
    "entr-aspen-west", "floor-aspen-2", "route-quad-crossing",
    "space-aspen-lobby", "zone-north")


def ratified_blocks() -> list[str]:
    """The sheet's fenced `text` blocks, verbatim, in document order."""
    return re.findall(r"^```text\n(.*?)^```$", SHEET.read_text(),
                      re.S | re.M)


def superseded_turn(step: str) -> str:
    """A RETIRED turn, whole, out of the sheet's §6 amendment record.

    **THE FENCE IS DIFFERENT ON PURPOSE.** `ratified_blocks` reads
    ```` ```text ```` and pins the count at ten; a superseded turn is
    HISTORY, never a ratified text, so it is fenced ```` ```superseded-u4
    ```` / ```` ```superseded-u6 ```` and no string in `prompts.py` may
    equal it. It is kept because history is only re-buildable from its own
    bytes: `test_replay`'s golden transcript was recorded on 2026-08-15
    against these, and a replay against today's prompts would be a replay
    of an answer to a question nobody asked.
    """
    found = re.findall(rf"^```superseded-{step}\n(.*?)^```$",
                       SHEET.read_text(), re.S | re.M)
    if len(found) != 1:
        raise AssertionError(
            f"PROMPTS_RATIFICATION.md carries {len(found)} superseded "
            f"blocks for {step!r}, not one — the amendment record is "
            "append-only and every retired turn keeps exactly one")
    return found[0]


class TheRatifiedTextsMayNotDrift(unittest.TestCase):
    """His words, held to his sheet. No container, no network."""

    def test_every_text_is_BYTE_EQUAL_to_the_block_he_ratified(self):
        blocks = ratified_blocks()
        self.assertEqual(
            len(blocks), len(IN_ORDER),
            "PROMPTS_RATIFICATION.md carries a different number of ratified "
            "texts than the code seats. A block ADDED to the sheet with no "
            "seat is a ruling that never landed; one REMOVED is a text the "
            "code still sends")
        for name, block in zip(IN_ORDER, blocks):
            with self.subTest(text=name):
                self.assertEqual(
                    P.RATIFIED_TEXTS[name], block,
                    f"THE RATIFIED TEXT {name!r} HAS DRIFTED FROM THE SHEET. "
                    "These words are the founder's (A40-PROMPT-RAT "
                    "2026-08-15) and a machine may not edit them: the prompt "
                    "is what a model is TOLD about a real person's report. "
                    "Change PROMPTS_RATIFICATION.md by his hand and re-seat "
                    "the module in the same act, or restore the text")

    def test_the_module_carries_HIS_CITE_and_the_sheet_carries_it_too(self):
        """An uncited prompt has no standing (the sheet's own law 3).

        **MOVED IN THE SAME ACT AS A46 (2026-08-20).** An AMENDED text
        needs the amending sitting's cite as much as a ratified one needs
        its own: a reader of U6 who found only `A40-PROMPT-RAT
        2026-08-15` beside it would be reading the 2026-08-15 words'
        authority over a paragraph the founder ruled on five days later.
        """
        self.assertEqual(P.CITE, "A40-PROMPT-RAT 2026-08-15")
        self.assertIn(P.CITE, SHEET.read_text())
        self.assertEqual(P.AMENDMENT_CITE, "A46-RAT 2026-08-20")
        self.assertIn(P.AMENDMENT_CITE, SHEET.read_text())

    def test_the_domain_is_TOTAL_no_text_is_carried_that_he_never_ruled(self):
        self.assertEqual(sorted(P.RATIFIED_TEXTS), sorted(IN_ORDER))
        self.assertEqual(sorted(P.STEP_TURNS), sorted(STEPS),
                         "every U-step needs a text; the runner builds and "
                         "HASHES all eight on the spend-ceiling path, and "
                         "u5's is hashed on every card that passes")

    def test_the_two_SLOTS_still_match_their_texts(self):
        """A slot that stopped matching would ship its own brackets."""
        self.assertIn(P.TAXONOMY_SLOT, P.STEP_TURNS["u2"])
        self.assertIn(P.GRAPH_SLOT, P.STEP_TURNS["u3"])

    def test_render_report_REPRODUCES_his_block_byte_for_byte(self):
        """The shape is not a stored string — it is what the renderer emits.

        Given the golden case's own four values, `render_report` must
        produce `REPORT_BLOCK_EXAMPLE` exactly. This is what stops the
        constant and the renderer drifting into two different shapes, one
        of which nobody reads.
        """
        got = P.render_report(
            received=datetime.datetime(2026, 8, 14, 2, 14, 0,
                                       tzinfo=datetime.timezone.utc),
            channel="member_web", verification="authenticated_member",
            words="The east elevator in Aspen Hall is not moving and a "
                  "person using a\nwheelchair is waiting on the third floor.")
        self.assertEqual(got, P.REPORT_BLOCK_EXAMPLE)

    def test_the_standing_instruction_is_the_SYSTEM_turn_and_not_the_users(self):
        """C5-3/F-1's whole point: the injection boundary is structural.

        A builder that folded the standing instruction into the user turn
        would put Libration's rules in the same block as a report that may
        be talking about them — and `prompt_hash` length-frames each half,
        so the sealed pin would not even record which was which.
        """
        self.assertNotIn(P.STANDING_INSTRUCTION[:60],
                         "".join(P.STEP_TURNS.values()))


class TheA46SentencesAreTheFoundersOwnBytes(unittest.TestCase):
    """**THE A35 PRECEDENT, AIMED AT AN AMENDMENT.** `A46-RAT 2026-08-20`
    seats ONE SENTENCE of the founder's into each of two ratified turns.
    The class above holds the code equal to the SHEET; nothing held the
    sheet equal to THE RECORD HE RULED IN — so a hand could have re-worded
    his sentence in both places at once and every guard would have stayed
    green while the mind was told something he never said.

    **THE RECORD IS PINNED AS BYTES, NOT READ, AND THAT IS DELIBERATE.**
    The authority lives in the vault
    (`~/Work/Libration Docs/1_Truth/decisions/2026-08-20-A46-two-sentences.md`,
    sha256 `4b0ed0834420827119b37bbb69d2dd51dab506e0badead7ed1e9fa88db6f511f`)
    — outside this repo and absent from CI. A test that read it would be
    green on one machine and error on the runner, which is a guard that
    protects nothing. So his two blocks are transcribed below WITH the
    record's digest beside them: a reader can re-verify the transcription
    against the vault in one command, and the suite holds the shipped
    prompt to the transcription on every run.

    **WHITESPACE IS NORMALISED ON BOTH SIDES, AND ONLY WHITESPACE.** The
    record's blockquote is hard-wrapped at the vault's width and the
    prompt is hard-wrapped at the module's; the pin is his WORDS and his
    punctuation, joined by single spaces. A changed word, a changed dash,
    a dropped clause or a re-ordered sentence still reds.
    """

    #: His U6 sentence — council 6 ruling 1, ratified verbatim.
    A46_U6 = ("Always draft the single most useful clarifying question for "
              "the responder's packet — even when danger means it must "
              "never be sent to the reporter. The question travels with the "
              "card to the human who is coming; it never goes back to the "
              "person who may be in danger.")
    #: His U4 sentence — council 6 ruling 2, ratified verbatim.
    A46_U4 = ("Containment or blocked egress where the person is safe to "
              "wait is URGENT; it is CRITICAL only when the person cannot "
              "self-evacuate from a confining or hazardous position — "
              "trapped inside, smoke, a medical sign — because critical "
              "must keep meaning NOW.")

    @staticmethod
    def _flat(text: str) -> str:
        return " ".join(text.split())

    def test_each_RATIFIED_SENTENCE_is_SEATED_in_its_own_turn(self):
        for step, sentence in (("u6", self.A46_U6), ("u4", self.A46_U4)):
            with self.subTest(turn=step):
                self.assertIn(
                    self._flat(sentence), self._flat(P.STEP_TURNS[step]),
                    f"THE FOUNDER'S {step.upper()} SENTENCE IS NOT IN THE "
                    "SHIPPED TURN, or is not his bytes any more (A46-RAT "
                    "2026-08-20). These words were ratified by his "
                    "selection; a machine may not re-word them, and a "
                    "prompt that lost them asks the mind the question the "
                    "sixth council retired")

    def test_the_RETIRED_ORDER_is_GONE_from_the_shipped_U6_turn(self):
        """Ruling 1 SUPERSEDES the A40 danger paragraph, and a superseded
        order left in the same text would be an instruction the mind must
        choose between: draft it, or null it. Both cannot be law."""
        flat = self._flat(P.STEP_TURNS["u6"])
        self.assertNotIn("drafted_question MUST be null", flat)
        self.assertNotIn("ASK NOTHING WHEN THEY MAY BE IN DANGER", flat)

    def test_NULL_STAYS_LAWFUL_because_ds_nothing_missing_grades_it(self):
        """*"One question or NONE"* survives the amendment. `null` is the
        judgment two corpus cases exist to grade (`ds.nothing_missing.*`),
        and a turn that read as "always produce a question" would order a
        needless second trouble for someone who already did us a
        kindness."""
        self.assertIn("null if you have nothing worth asking",
                      self._flat(P.STEP_TURNS["u6"]))

    def test_the_SHEETS_A46_ROWS_carry_the_REAL_old_and_new_DIGESTS(self):
        """**THE AMENDMENT ROW IS CHECKED, NOT MERELY WRITTEN.** The sheet
        records an old→new digest per amended turn and keeps the retired
        text whole in a `superseded-*` fence. Both halves are load-bearing:
        the NEW digest is what ships, and the OLD one is what
        `test_replay`'s golden transcript was recorded against — a
        transcript is only replayable against the exact bytes it was
        recorded from, so a superseded block that drifted would take the
        golden set with it."""
        sheet = SHEET.read_text()
        for step in ("u4", "u6"):
            with self.subTest(turn=step):
                new = hashlib.sha256(
                    P.STEP_TURNS[step].encode()).hexdigest()
                old = hashlib.sha256(
                    superseded_turn(step).encode()).hexdigest()
                self.assertIn(new, sheet, f"the A46 row for {step} does not "
                              "carry the digest of the text that SHIPS")
                self.assertIn(old, sheet, f"the A46 row for {step} does not "
                              "carry the digest of the text it RETIRED")
                self.assertNotEqual(old, new)


class TheGraphSliceReadsTheReleaseInForce(unittest.TestCase):
    """F-7 — the reader nothing in `packages/` had."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def test_the_release_in_force_is_the_GRAPH_release_not_the_ontology(self):
        """The committed golden echoed `synthetic-campus-ontology/v0` — the
        ONTOLOGY id — where the graph release is `meridian-ridge-graph/v0`.
        Two release ids one line apart in 0032, and nothing told them
        apart."""
        self.assertEqual(P.graph_release_in_force(self.conn),
                         "meridian-ridge-graph/v0")

    def test_the_slice_is_TWELVE_of_the_TWENTY_TWO_seeded_nodes(self):
        """His sheet says twelve; 0032 seeds twenty-two. The other ten are
        duty seats, escalation policies and calendar windows — routing's
        furniture, never a thing a report names, and never a line in a
        prompt that invites a model to name one."""
        release = P.graph_release_in_force(self.conn)
        nodes = P.campus_list(self.conn, release)
        self.assertEqual([n for n, _ in nodes], list(THE_TWELVE))
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM graph.nodes WHERE release_id=%s",
                        (release,))
            self.assertEqual(cur.fetchone()[0], 22)

    def test_no_DUTY_SEAT_reaches_a_prompt(self):
        """The sharpest half of the exclusion: every seat node carries a
        `contact` and a `phone` in its attrs. A campus list that included
        seats would paste a contact route into the one place §5.2 says a
        model may never go — and `member_ref`, the ontology's PERSON type,
        is excluded by the same allow-list."""
        rendered = P.render_campus_list(
            "meridian-ridge-graph/v0",
            P.campus_list(self.conn, "meridian-ridge-graph/v0"))
        for furniture in ("seat-", "policy-", "cal-"):
            self.assertNotIn(furniture, rendered)

    def test_the_partition_is_TOTAL_over_the_ratified_ontology(self):
        """**AN EXCLUSION SHRINKS A DOMAIN, SO BOTH HALVES ARE PINNED.**
        A release that mints an entity type goes RED here naming it, rather
        than being silently absent from every U3 prompt on the campus (a
        thing a report can name that the model is told does not exist) or
        silently present in one (a person, if the type is people-shaped)."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT name FROM spine.ontology_types "
                        "WHERE release_id = 'synthetic-campus-ontology/v0' "
                        "  AND kind = 'entity'")
            types = {r[0] for r in cur.fetchall()}
        self.assertEqual(
            sorted(types - (P.NAMEABLE | P.FURNITURE)), [],
            "the ratified ontology carries an entity type this module has "
            "never classified — decide whether a report could name it "
            "(NAMEABLE) or whether it is routing's furniture (FURNITURE); "
            "leaving it unclassified silently drops it from every U3 prompt")
        self.assertEqual(
            sorted((P.NAMEABLE | P.FURNITURE) - types), [],
            "this module classifies a type the ratified ontology does not "
            "carry — a rule about a word that cannot arrive")

    def test_an_UNSEEDED_campus_yields_an_EMPTY_list_and_never_raises(self):
        """`resolve._release_in_force` raises for routing because routing
        genuinely cannot proceed. A prompt can: U3 is shown nothing,
        answers `no_match`, and §5.1's ambiguity gate reaches a person.
        Raising here would strand the card mid-pass instead — F-11's harm,
        inflicted on a campus whose only fault is being new."""
        self.assertEqual(P.campus_list(self.conn, None), [])
        self.assertEqual(P.render_campus_list(None, []), "")

    def test_the_taxonomy_renders_the_37_words_GROUPED_BY_FAMILY(self):
        from packages.spine.understand.taxonomy import load_release
        leaves = load_release(self.conn, "issue-taxonomy/v0")
        self.assertEqual(len(leaves), 37)
        rendered = P.render_taxonomy(leaves)
        for leaf in leaves:
            self.assertIn(f"  {leaf}\n", rendered + "\n")
        for family in ("access", "condition", "service", "unknown", "utility"):
            self.assertRegex(rendered, rf"(?m)^{family}$")


class ThePromptsAreAssembled(unittest.TestCase):
    """P-1's seam, driven against a real card and a real release."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.card = self._new_card()

    def _new_card(self) -> str:
        """A card with the golden report on it.

        Extracted from `setUp` because **a pass runs ONCE per card** —
        `enter_understanding`'s CAS moves it off `received` — so a witness
        that drives the runner twice needs two cards, not one.
        """
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (T,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, verification_tier, content_text, "
                "received_at, provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'authenticated_member', %s, "
                "'2026-08-14T02:14:00Z', '{}', 'normal')",
                (T, card,
                 "The east elevator in Aspen Hall is not moving and a person "
                 "using a\nwheelchair is waiting on the third floor."))
        return card

    def _build(self, step, card_so_far=None, graph_release=_UNSET):
        if graph_release is _UNSET:
            graph_release = P.graph_release_in_force(self.conn)
        return P.prompts_for(self.conn, self.card, step, card_so_far or {},
                             taxonomy_release="issue-taxonomy/v0",
                             graph_release=graph_release)

    def test_every_step_builds_a_TWO_TURN_prompt_carrying_the_report(self):
        for step in STEPS:
            with self.subTest(step=step):
                built = self._build(step)
                self.assertIsInstance(built, Prompt)
                self.assertEqual(built.system, P.STANDING_INSTRUCTION)
                self.assertIn(P.REPORT_BLOCK_EXAMPLE, built.user)
                self.assertIn(P.STEP_TURNS[step].splitlines()[0], built.user)

    def test_NO_SLOT_BRACKET_ever_reaches_a_model(self):
        """The failure this catches is a prompt that asks a model to
        classify against `[the 37 words of issue-taxonomy/v0…]`."""
        for step in STEPS:
            with self.subTest(step=step):
                self.assertNotIn(P.TAXONOMY_SLOT, self._build(step).user)
                self.assertNotIn(P.GRAPH_SLOT, self._build(step).user)

    def test_U2_carries_the_RELEASE_never_a_list_frozen_into_the_file(self):
        """`taxonomy.py`'s law, applied to the prompt: a second copy of the
        vocabulary here is a second source of truth for the release the
        answer is judged against."""
        user = self._build("u2").user
        self.assertIn("access.vertical_transport", user)
        self.assertIn("unknown", user)
        for other in ("u1", "u3", "u4", "u6", "u7", "u8"):
            self.assertNotIn("access.vertical_transport",
                             self._build(other).user,
                             "the 37 words ride U2's turn and no other — "
                             "every token is paid for on every step")

    def test_U3_and_U8_carry_the_CAMPUS_LIST_and_U3_carries_the_release_id(self):
        u3 = self._build("u3").user
        self.assertIn("meridian-ridge-graph/v0", u3)
        self.assertIn("asset-elev-aspen-3 · Aspen elevator 3", u3)
        u8 = self._build("u8").user
        self.assertIn("THE CAMPUS LIST", u8)
        self.assertIn("asset-elev-aspen-3 · Aspen elevator 3", u8)

    def test_the_CARD_SO_FAR_reaches_the_steps_whose_texts_ASK_for_it(self):
        """**MEASURED AGAINST THE TEXTS, NOT GUESSED.** U6's ratified text
        names two fields by name — *"if the card shown to you above says
        emergency_like: true, or an urgency of 'urgent' or 'critical'"* —
        and the runner ENFORCES exactly that predicate (N-7). If the render
        did not carry them, his prompt would be teaching a rule against a
        card the model cannot see, and the model would lose its whole
        answer to a wall it was never shown."""
        u1 = U1Relevance(rationale="a stopped lift", confidence=0.86,
                         campus_relevant=True, emergency_like=True,
                         person_implicating=False)
        user = self._build("u6", {"u1": u1}).user
        self.assertIn("CLAIMS FROM EARLIER STEPS, NOT FACTS", user)
        self.assertIn('"emergency_like": true', user)
        self.assertIn('"confidence": 0.86', user)

    def test_the_card_so_far_WITHHOLDS_PROSE_through_the_seals_own_reader(self):
        """A prior step's `rationale` is a MODEL'S PARAPHRASE of a person's
        words (W5-1). The store refuses to seal it; there is no better
        reason to send it back out to another model, and `_withhold_prose`
        is the same function both sides use so they cannot disagree."""
        u1 = U1Relevance(rationale="a wheelchair user is waiting upstairs",
                         confidence=0.86, campus_relevant=True,
                         emergency_like=False, person_implicating=False)
        u5 = U5Duplicates(rationale="nothing like it", confidence=0.5,
                          candidates=[])
        user = self._build("u7", {"u1": u1, "u5": u5}).user
        self.assertNotIn("wheelchair user is waiting upstairs", user)
        self.assertIn("Prose", user)

    def test_a_step_that_DECLINED_is_shown_declining_never_omitted(self):
        """Absence reads as `false` to a model. U6 asked *"does the card say
        emergency_like: true"* about a U1 that never answered would silently
        be told no."""
        user = self._build(
            "u6", {"u1": Abstained(cause="transport_error")}).user
        self.assertIn("u1: declined — transport_error", user)

    def test_U8_is_shown_U3s_RESOLUTION_because_his_text_starts_from_it(self):
        """*"If an earlier step's resolution is shown to you above, start
        from it — and treat it as a claim, not a fact."*"""
        u3 = U3Resolution(rationale="the lift", confidence=0.9,
                          graph_release_ref="meridian-ridge-graph/v0",
                          candidates=[{"entity_ref": "asset-elev-aspen-3",
                                       "rank": 1, "score": 0.93}])
        user = self._build("u8", {"u3": u3}).user
        self.assertIn("asset-elev-aspen-3", user)
        self.assertIn('"rank": 1', user)

    def test_ROUND_ONE_gets_NO_card_so_far_and_says_nothing_about_one(self):
        self.assertNotIn("THE CARD SO FAR", self._build("u1").user)

    def test_the_prompt_is_STABLE_so_its_sealed_digest_means_something(self):
        """`ai_runs.prompt_hash` is sealed into a row that forbids repair,
        and `replay.py` keys every recorded transcript by that digest. A
        builder whose bytes moved between two passes over one unchanged
        card would make the golden set unreplayable for no reason at all."""
        for step in STEPS:
            self.assertEqual(self._build(step), self._build(step), step)

    def _pipeline(self, u3_release, u8_entities=(), u3_candidates=None,
                  u8_copies_the_list=False, card=None):
        """The REAL runner, answering U3 with `u3_release` echoed back and
        `u3_candidates` resolved (default: two ids 0032 actually seeded),
        and U8 with `u8_entities` in `affected_entities`.

        **THE WIRING IS THE WORKER'S, LINE FOR LINE** (`worker.main`): the
        graph release is read ONCE, here, and handed to BOTH the prompt
        builder and the pass — never re-read inside either. That is
        f89d4c7 F-1's cure, and a witness wired any other way would be
        proving something production does not do.

        `u8_copies_the_list=True` makes the U8 stub answer with the first
        id **out of the campus list its own prompt pasted** — which is
        exactly what his U8 text tells a model to do, and the only way to
        witness a prompt and a seam disagreeing about which campus this is.
        """
        from packages.spine.understand.pipeline import run_pipeline

        card_id = card or self.card
        graph_release = P.graph_release_in_force(self.conn)
        cands = u3_candidates if u3_candidates is not None else [
            {"entity_ref": "asset-elev-aspen-3", "rank": 1, "score": 0.93},
            {"entity_ref": "bldg-aspen", "rank": 2, "score": 0.40}]

        def call(step, prompt, on_progress):
            on_progress()
            base = {"rationale": "the report names a stopped lift",
                    "confidence": 0.86}
            if step == "u1":
                return {**base, "campus_relevant": True,
                        "emergency_like": False, "person_implicating": False}
            if step == "u2":
                return {**base, "leaf": "access.vertical_transport"}
            if step == "u3":
                return {**base, "graph_release_ref": u3_release,
                        "candidates": cands, "no_match": False}
            if step == "u4":
                return {**base, "urgency": "elevated",
                        "safety_adjacent": True, "person_implicating": False}
            if step == "u6":
                return {**base, "missing": [], "drafted_question": None}
            if step == "u7":
                return {**base, "issue_description": "a lift is stopped",
                        "responsible_team": None, "priority": None}
            entities = list(u8_entities)
            if u8_copies_the_list:
                # "identifiers from the campus list given to you above,
                # copied exactly" — his own U8 instruction, obeyed.
                entities = [_first_listed_id(prompt.user)]
            return {**base, "affected_entities": entities,
                    "suggested_recipient_groups": []}

        return run_pipeline(
            self.conn, tenant_id=T, card_id=card_id, call=call,
            prompts=lambda step, so_far: self._build(
                step, so_far, graph_release=graph_release),
            input_refs=["report:golden"],
            taxonomy_release="issue-taxonomy/v0",
            graph_release=graph_release,
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))

    def test_F8_a_U3_echoing_the_WRONG_release_is_REFUSED_before_the_seal(self):
        """**F-8 — an unverified echo, closed.** `graph_release_ref` exists
        because §5.1 says *"resolution records the graph version used"*, and
        until this seam existed nothing compared it to anything: the
        committed golden echoed `synthetic-campus-ontology/v0` — the
        ONTOLOGY id, one line away in 0032 — while the graph release in
        force was `meridian-ridge-graph/v0`, and every gate stayed green. An
        unerasable row recording which graph a resolution was made against,
        recording the wrong one.

        The refusal shape is the neighbours': `invalid_output` +
        `failure_kind`, a verdict ON the answer, excluded by name from
        §5.1a(iv)'s outage set — a model naming the wrong release is not a
        provider outage and must not floor an LEP card. And the echoed
        value is NOT repeated into `detail`, for the reason
        `parse_response` gives when it refuses an invented leaf.
        """
        out = self._pipeline("synthetic-campus-ontology/v0")
        u3 = out["claims"]["u3"]
        self.assertEqual(u3.cause, "invalid_output")
        self.assertEqual(u3.failure_kind, "graph_release_mismatch")
        self.assertIn("meridian-ridge-graph/v0", u3.detail)
        self.assertNotIn("synthetic-campus-ontology/v0", u3.detail,
                         "the model's own bytes must not be echoed into an "
                         "unerasable row")
        self.assertEqual(out["route"], "triage_review",
                         "a resolution against the wrong release must reach "
                         "a person, never route a card")

    def test_F1_the_BUILDER_NEVER_READS_the_graph_release_ITSELF(self):
        """**"CAN NEVER BE TWO DIFFERENT ANSWERS" IS TRUE NOW; IT WAS NOT**
        (the re-door's WAVE-3 f89d4c7 F-1).

        `_run_pass` snapshots `graph_release_in_force` once and
        `prompts_for` called it AGAIN, per step, two provider rounds
        later. This is the structural half of the cure, and it is asserted
        the only way a "never reads" claim can honestly be: the reader is
        replaced with one that RAISES, and the builder still builds.
        """
        was = P.graph_release_in_force

        def refuse(_conn):
            raise AssertionError("prompts_for read the registry again")

        P.graph_release_in_force = refuse
        try:
            built = self._build("u3", graph_release="meridian-ridge-graph/v0")
        finally:
            P.graph_release_in_force = was
        self.assertIn("meridian-ridge-graph/v0", built.user)
        self.assertIn("asset-elev-aspen-3", built.user)

    def test_F1_a_release_ratified_MID_PASS_cannot_split_prompt_from_seam(
            self):
        """**THE END-TO-END, AND IT IS THE ROW THAT WAS AT STAKE.**

        A second release is ratified WHILE the pass is running — between
        U3's round and U8's. Under the old wiring the builder's later read
        returned the NEW release, so U8's prompt pasted the new campus,
        the model copied an id out of it exactly as his text instructs,
        and the seam — still holding the OLD list — sealed *"named 1
        identifier(s) that are not on the campus list it was shown"*. Both
        halves of that sentence false, in `spine.ai_runs`, which forbids
        repair.

        One release per pass makes the prompt and the seam one answer, so
        the model's obedient copy is ACCEPTED.
        """
        # **THE SECOND CAMPUS IS PATCHED, NOT SEEDED, AND THE REASON IS
        # ISOLATION.** `graph_release_in_force` reads whatever release is
        # ratified for the tenant, so a real INSERT would become the
        # release in force for every OTHER witness in this class — the
        # fixture would be the defect. `pipeline.py` binds `campus_list`
        # at import, so patching the name HERE moves what the BUILDER
        # sees and leaves the SEAM reading the real campus: exactly the
        # split a mid-pass ratification produces.
        reads = {"n": 0}
        was_release, was_list = P.graph_release_in_force, P.campus_list

        def ratified_mid_pass(conn):
            # The FIRST read is the pass's own snapshot — and under the
            # cure it is the ONLY read, which this counts.
            reads["n"] += 1
            return was_release(conn) if reads["n"] == 1 else "later-campus/v1"

        def a_campus_that_did_not_exist_yet(conn, release_id):
            if release_id == "later-campus/v1":
                return [("bldg-later", "Later Hall")]
            return was_list(conn, release_id)

        P.graph_release_in_force = ratified_mid_pass
        P.campus_list = a_campus_that_did_not_exist_yet
        try:
            out = self._pipeline("meridian-ridge-graph/v0",
                                 u8_copies_the_list=True)
        finally:
            P.graph_release_in_force = was_release
            P.campus_list = was_list
        self.assertEqual(1, reads["n"],
                         "the graph release was read more than once in a "
                         "pass — the builder is back to reading the registry "
                         "and a ratification can land between the two")
        u8 = out["claims"]["u8"]
        self.assertNotIsInstance(
            u8, Abstained,
            "U8 copied an id out of the campus list its own prompt pasted "
            "and the seam refused it — the builder and the pass are holding "
            "two different releases, and the record would seal a sentence "
            "whose every clause is false")
        self.assertNotIn("bldg-later", u8.affected_entities,
                         "the prompt showed a campus the pass was not "
                         "judging against")
        self.assertEqual(out["route"], "continue")

    def test_F1_MEMBERSHIP_CANNOT_LAUNDER_a_person_shaped_id(self):
        """**THE HALF 0111 MAKES UNREACHABLE THROUGH THE DATABASE, DRIVEN
        IN MEMORY** (the re-door's WAVE-3 b47667c F1, hand-graded P1).

        The defect was exactly this: a person-shaped id that IS ON THE
        CAMPUS LIST. Membership passed it, and the shape test — iterating
        `unknown` — never looked. `route='continue'`, `route_card`
        reached, an address sealed as a claim. 0111 now refuses to STORE
        such an id, so the case can no longer be built out of the graph:
        the seam is driven directly instead, with the id planted in the
        list it is checked against. That is not a weaker witness, it is
        the only honest one — a release seeded before 0111 is precisely
        the input the source law cannot reach backwards into.
        """
        from packages.spine.understand import pipeline as PL
        for shape in ("mallory.witness@example.edu", "+1-555-0142",
                      "tel:5550142", "555-0142"):
            with self.subTest(on_the_list=shape):
                answered = U3Resolution(
                    rationale="the report names the thing", confidence=0.9,
                    graph_release_ref="meridian-ridge-graph/v0",
                    no_match=False,
                    candidates=[{"entity_ref": shape, "rank": 1,
                                 "score": 0.93}])
                out = PL._an_identifier_must_be_on_the_list(
                    "u3", answered, {shape, "bldg-aspen"})
                self.assertIsInstance(
                    out, Abstained,
                    "a way to reach a person was ON the campus list and the "
                    "seam let it through — membership laundered it, and the "
                    "next stop is `route_card`")
                self.assertEqual(out.failure_kind,
                                 "entity_addresses_a_person")
                self.assertNotIn(shape, out.detail or "",
                                 "the offending bytes must not be echoed "
                                 "into an unerasable row")
        # THE CONTROL: a lawful id on the list still resolves untouched.
        fine = U3Resolution(
            rationale="the report names the lift", confidence=0.9,
            graph_release_ref="meridian-ridge-graph/v0", no_match=False,
            candidates=[{"entity_ref": "bldg-aspen", "rank": 1,
                         "score": 0.93}])
        self.assertIs(fine, PL._an_identifier_must_be_on_the_list(
            "u3", fine, {"bldg-aspen"}))

    def test_F1_the_GRAPH_ITSELF_REFUSES_a_person_shaped_node_id(self):
        """**THE LAW AT THE SOURCE — migration 0111.** The seam above is
        the backstop for a release seeded before this constraint existed;
        this is the door. `graph_nodes.node_id`'s only law was
        `^[!-~]{1,64}$` (0045), and a release is DOCUMENT-DERIVED, so an
        address arriving through an import was lawful all the way into the
        prompt. It is refused by the database now, by name.
        """
        for shape in ("mallory.witness@example.edu", "+1-555-0142",
                      "555-0142", "5550142", "tel:5550142", "1-617-555-0142"):
            with self.subTest(shape=shape):
                with self.assertRaises(psycopg.errors.CheckViolation) as bad:
                    with self.conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO spine.graph_nodes (tenant_id, "
                            "release_id, ontology_release, node_id, "
                            "node_type, label, epistemic_class, provenance, "
                            "attrs) VALUES (%s, 'meridian-ridge-graph/v0', "
                            "'synthetic-campus-ontology/v0', %s, 'building', "
                            "'Not A Place', 'asserted_fact', '{}', '{}')",
                            (T, shape))
                self.assertIn(
                    "graph_nodes_node_id_is_not_a_way_to_reach_a_person",
                    str(bad.exception))
        # AND THE CONTROL: the shapes a campus is actually made of still
        # go in. A CHECK that refused every id would pass the loop above
        # and make the graph unwritable. **ROLLED BACK ON PURPOSE** —
        # `graph_nodes` is INSERT-ONLY at rest (0031's trigger), so a
        # control that COMMITTED would leave five fixture buildings in the
        # release in force for every sibling witness, permanently.
        rolled_back = False
        try:
            with self.conn.transaction():
                for lawful in ("bldg-birch", "asset-elev-birch-1",
                               "zone-south", "route-west-path",
                               "floor-birch-2"):
                    with self.conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO spine.graph_nodes (tenant_id, "
                            "release_id, ontology_release, node_id, "
                            "node_type, label, epistemic_class, provenance, "
                            "attrs) VALUES (%s, 'meridian-ridge-graph/v0', "
                            "'synthetic-campus-ontology/v0', %s, 'building', "
                            "'A Place', 'asserted_fact', '{}', '{}')",
                            (T, lawful))
                raise _RollBack
        except _RollBack:
            rolled_back = True
        self.assertTrue(rolled_back, "the lawful-id control never ran")

    def test_F2_a_PERSON_SHAPED_id_ON_THE_LIST_is_STILL_REFUSED(self):
        """**THE SHAPES THE OLD PREDICATE COULD NOT SEE** (the re-door's
        WAVE-3 f89d4c7 F-2). `"@" in e or PHONE.search(e)` missed the
        `tel:`/`sms:` dialling URIs entirely and missed the repo's OWN
        fictional seven-digit form (`555-0142`, `5550142`) — the only
        person-shapes this system may hold, so the only ones its corpus
        and its model runs can produce. Each seals `unknown_entity`, "a
        typo", where a way to reach a person had reached `entity_ref`.
        """
        on_the_list = {n for n, _ in P.campus_list(
            self.conn, P.graph_release_in_force(self.conn))}
        for shape in ("mallory.witness@example.edu", "+1-555-0142",
                      "tel:5550142", "sms:555-0142", "555-0142", "5550142"):
            with self.subTest(shape=shape):
                out = self._pipeline(
                    "meridian-ridge-graph/v0", card=self._new_card(),
                    u3_candidates=[{"entity_ref": shape, "rank": 1,
                                    "score": 0.93}])
                u3 = out["claims"]["u3"]
                self.assertIsInstance(u3, Abstained)
                self.assertEqual(u3.failure_kind, "entity_addresses_a_person",
                                 f"{shape!r} reached the record as an "
                                 "ordinary resolution miss — the word an "
                                 "operator reads is 'typo', and nobody "
                                 "learns the door is open")
                self.assertEqual(out["route"], "triage_review")
        # AND THE CONTROL: an id that IS on the list and is NOT a way to
        # reach anybody still resolves. A shape test that refused every id
        # would pass the loop above and break the machine.
        lawful = sorted(on_the_list)[0]
        ok = self._pipeline("meridian-ridge-graph/v0", card=self._new_card(),
                            u3_candidates=[{"entity_ref": lawful, "rank": 1,
                                            "score": 0.93}])
        self.assertNotIsInstance(ok["claims"]["u3"], Abstained)

    def test_F2_the_SEAM_ORDER_is_PINNED_by_a_COMBINED_case(self):
        """**"U3'S RELEASE IS CHECKED FIRST, AND THE ORDER IS LOAD-BEARING"
        WAS TRUE IN EFFECT AND PINNED BY NOTHING** (b47667c F2). A door
        swapped the two seams and got 7/7 green, because no case exercised
        both at once.

        This is that case: the WRONG release AND ids that are not on the
        list. Release first is the only honest order — ids checked against
        a list built from a release the model was not answering in is a
        membership verdict on the wrong campus — so the word must be
        `graph_release_mismatch` and never `unknown_entity`.
        """
        out = self._pipeline(
            "synthetic-campus-ontology/v0",
            u3_candidates=[{"entity_ref": "bldg-phantom", "rank": 1,
                            "score": 0.93},
                           {"entity_ref": "bldg-ghost", "rank": 2,
                            "score": 0.40}])
        u3 = out["claims"]["u3"]
        self.assertEqual(u3.failure_kind, "graph_release_mismatch",
                         "the membership seam answered first — a verdict on "
                         "which places exist, delivered about a campus the "
                         "model was never answering in")
        self.assertEqual(out["route"], "triage_review")

    def test_F3_a_REPEATED_phantom_counts_ONCE_in_the_unerasable_row(self):
        """**ONE PHANTOM SAID THREE TIMES IS ONE PHANTOM** (f89d4c7 F-3).
        `len(unknown)` counted duplicates, so a model that echoed one made-up
        id three times put "3 identifier(s)" into a row nobody can repair —
        and an operator reads that as three places this campus does not
        have."""
        out = self._pipeline(
            "meridian-ridge-graph/v0",
            u8_entities=["bldg-phantom", "bldg-phantom", "bldg-phantom"])
        self.assertIn("named 1 identifier(s)", out["claims"]["u8"].detail)

    def test_F8_the_release_the_PROMPT_showed_is_the_one_the_seam_accepts(self):
        """The mirror, and it is what makes the guard a pair rather than a
        trap: the id U3 is TOLD to echo (pasted into its slot by the same
        reader) is the id the seam demands back."""
        self.assertIn("meridian-ridge-graph/v0", self._build("u3").user)
        out = self._pipeline("meridian-ridge-graph/v0")
        self.assertEqual(out["claims"]["u3"].graph_release_ref,
                         "meridian-ridge-graph/v0")
        self.assertEqual(out["route"], "continue")

    def _sealed(self, step) -> str:
        """The unerasable `ai_runs` row for `step`, as text — what the record
        will still say when nobody can repair it."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT output FROM spine.ai_runs "
                        "WHERE card_id = %s AND step = %s",
                        (self.card, step))
            return str(cur.fetchone()[0])

    def test_F3_a_PHANTOM_entity_in_U8_is_REFUSED_before_the_seal(self):
        """**F-3 — the second unverified echo, closed.** His ratified U8 text
        says *"identifiers from the campus list given to you above, copied
        exactly … Never an identifier that is not on the list"* — and until
        this seam existed nothing compared the answer to the list. A model
        could seal `bldg-phantom` into `spine.ai_runs` with every gate green:
        a row that forbids repair, naming a place the campus does not have.

        Bounded — nothing routes on `affected_entities` (`walk.py` hands
        §5.5 U3's top candidate, never U8's list) — which is exactly why it
        stayed invisible. The harm is the RECORD, and the record is the
        product.
        """
        out = self._pipeline("meridian-ridge-graph/v0",
                             u8_entities=["bldg-aspen", "bldg-phantom"])
        self.assertNotIn("bldg-phantom", self._sealed("u8"),
                         "a phantom id reached `spine.ai_runs` AS A CLAIM — "
                         "an unerasable row naming a place this campus does "
                         "not have")
        u8 = out["claims"]["u8"]
        self.assertIsInstance(u8, Abstained)
        self.assertEqual(u8.cause, "invalid_output")
        self.assertEqual(u8.failure_kind, "unknown_entity")
        self.assertNotIn("bldg-phantom", u8.detail,
                         "the model's own bytes must not be echoed into an "
                         "unerasable row")
        self.assertEqual(out["route"], "triage_review",
                         "a radius named against a campus that does not have "
                         "it must reach a person")

    def test_F3_an_ADDRESS_among_the_entities_is_named_a_PERSON_not_a_typo(
            self):
        """**THE SAME REFUSAL, THE HONEST WORD.** Membership alone already
        refuses these — an address is on no campus list — so this is about
        WHICH word the unerasable row carries. `unknown_entity` reads as a
        resolution miss and an operator moves on; what actually happened is
        §5.1's *"never a recipient list"* breached through a field that has
        no validator, the smuggle `extra="forbid"` blocks at the front door
        arriving through the side one. A record that calls that a typo is how
        nobody ever learns the door is open.

        The FICTIONAL register is refused too, deliberately: `@example.edu`
        and `555-01xx` are the only person-shapes this system may hold, so
        they are the only ones its own corpus can produce — a check that
        exempted them would be a check this repo can never fire.
        """
        for smuggle in ("j.okonkwo@example.edu", "+1-555-0142"):
            with self.subTest(smuggle=smuggle):
                self.card = self._new_card()
                out = self._pipeline("meridian-ridge-graph/v0",
                                     u8_entities=[smuggle])
                self.assertNotIn(smuggle, self._sealed("u8"),
                                 "a way to reach a person reached "
                                 "`spine.ai_runs` AS A CLAIM")
                u8 = out["claims"]["u8"]
                self.assertIsInstance(u8, Abstained)
                self.assertEqual(u8.cause, "invalid_output")
                self.assertEqual(u8.failure_kind,
                                 "entity_addresses_a_person")
                self.assertNotIn(smuggle, u8.detail)

    def test_F3_the_entities_the_PROMPT_showed_are_the_ones_that_SEAL(self):
        """The mirror, and it is what makes this a pair rather than a trap:
        every id U8 is SHOWN — pasted into its prompt by the same reader the
        seam checks against — is an id that seals as a claim."""
        for node in ("bldg-aspen", "floor-aspen-2"):
            self.assertIn(node, self._build("u8").user)
        out = self._pipeline("meridian-ridge-graph/v0",
                             u8_entities=["bldg-aspen", "floor-aspen-2"])
        self.assertEqual(out["claims"]["u8"].affected_entities,
                         ["bldg-aspen", "floor-aspen-2"])
        self.assertIn("floor-aspen-2", self._sealed("u8"))
        self.assertEqual(out["route"], "continue")

    def test_F3_a_PHANTOM_entity_in_U3_is_REFUSED_before_the_seal(self):
        """**THE SAME WOUND ONE STEP OVER, AND THIS ONE ROUTES.** His U3
        text, ratified in the same sitting as U8's: *"'entity_ref' copied
        CHARACTER FOR CHARACTER from the list … **NEVER INVENT AN
        IDENTIFIER.** … A wrong identifier here sends real people the wrong
        instructions about the wrong place."* `EntityCandidate.entity_ref` is
        a bare `str(min_length=1)`, and F-8 verified U3's RELEASE while
        leaving U3's ENTITIES unchecked one field over.

        **THE ASYMMETRY IS WHY THIS IS GRAVER THAN U8's.** Nothing routes on
        `affected_entities`; `walk.py` hands U3's TOP-RANKED `entity_ref`
        straight to `route_card`, where a phantom matches no `route_to`
        edge and finds no people — a routing exception or an empty audience,
        silently, on the step that decides who is told. So the phantom is
        RANK 1 here, which is the one that would have been routed on.

        `route == "triage_review"` is the routing bound itself, not a proxy:
        `walk.py` returns before `route_card` on any route but `continue`.
        """
        out = self._pipeline(
            "meridian-ridge-graph/v0",
            u3_candidates=[{"entity_ref": "bldg-phantom", "rank": 1,
                            "score": 0.93},
                           {"entity_ref": "bldg-aspen", "rank": 2,
                            "score": 0.40}])
        self.assertNotIn("bldg-phantom", self._sealed("u3"),
                         "a phantom id reached `spine.ai_runs` AS A CLAIM — "
                         "an unerasable row resolving a report to a place "
                         "this campus does not have")
        u3 = out["claims"]["u3"]
        self.assertIsInstance(u3, Abstained)
        self.assertEqual(u3.cause, "invalid_output")
        self.assertEqual(u3.failure_kind, "unknown_entity")
        self.assertNotIn("bldg-phantom", u3.detail,
                         "the model's own bytes must not be echoed into an "
                         "unerasable row")
        self.assertEqual(out["route"], "triage_review",
                         "a resolution to a place this campus does not have "
                         "must reach a person, never route a card")

    def test_F3_an_ADDRESS_in_a_U3_CANDIDATE_is_named_a_PERSON_not_a_typo(
            self):
        """**THE SAME REFUSAL, THE HONEST WORD — and the U8 witness does not
        cover it, because this is a different field on a different step.**
        Membership alone already refuses these, so this is about WHICH word
        the unerasable row carries: `unknown_entity` reads as a resolution
        miss and an operator moves on; what actually happened is §5.1's
        *"never a recipient list"* breached through a field with no
        validator. On U3 that lands one step from routing.

        The FICTIONAL register is refused here too, for the reason the U8
        witness gives: `@example.edu` and `555-01xx` are the only
        person-shapes this system may hold, so a check that exempted them
        would be a check this repo can never fire.
        """
        for smuggle in ("j.okonkwo@example.edu", "+1-555-0142"):
            with self.subTest(smuggle=smuggle):
                self.card = self._new_card()
                out = self._pipeline(
                    "meridian-ridge-graph/v0",
                    u3_candidates=[{"entity_ref": smuggle, "rank": 1,
                                    "score": 0.93}])
                self.assertNotIn(smuggle, self._sealed("u3"),
                                 "a way to reach a person reached "
                                 "`spine.ai_runs` AS A CLAIM")
                u3 = out["claims"]["u3"]
                self.assertIsInstance(u3, Abstained)
                self.assertEqual(u3.cause, "invalid_output")
                self.assertEqual(u3.failure_kind,
                                 "entity_addresses_a_person")
                self.assertNotIn(smuggle, u3.detail)

    def test_the_assembled_prompt_is_CLEAN_under_the_PII_guard(self):
        """The wall the pass puts in front of every prompt, run here so a
        text that ever gained a real-looking contact fails in the module
        that owns the text rather than mid-pass on a live card."""
        from packages.spine.pii import assert_no_person_data
        for step in STEPS:
            built = self._build(step)
            assert_no_person_data({f"{step}.system": built.system,
                                   f"{step}.user": built.user}, [])

    #: How many tied reports the witness below seats. TEN, for
    #: `test_console.py`'s own stated reason at the P2-1 tie: an arbitrary
    #: pick among two is right by luck half the time, so a mutant that drops
    #: the tiebreak survives. At ten, an accidental agreement is 1 in 10!
    #: (3,628,800) — the same number `test_proof_chain.py` cites for the
    #: same reason at the fold's tie.
    TIED_REPORTS = 10

    def test_BOTH_READERS_of_a_cards_reports_answer_in_ONE_ORDER(self):
        """`_reports` here and `worker._pending_cards` read the SAME rows and
        must not disagree about their order.

        `spine.reports.received_at` is `NOT NULL DEFAULT now()` (0004) —
        TRANSACTION START — so every report a card gains inside one
        transaction ties to the microsecond, and `report_id` is
        `gen_random_uuid()`. Two of this repo's three readers of those rows
        already carry the total order: `console.queue` tiebreaks on
        `r.report_id` (0017's P2-1, carried forward to 0038) and `_reports`
        orders `received_at, report_id`. `worker._pending_cards` aggregated
        `ORDER BY r.received_at` alone, and that list is sealed into
        `spine.ai_runs.input_refs` / `source_refs` — a row that can never be
        repaired.

        DRIVEN, not reasoned, on this schema before the cure existed: with
        TEN reports tied on one card, `array_agg(… ORDER BY r.received_at)`
        disagreed with the order both siblings produce **200 times out of
        200**; `ORDER BY r.received_at, r.report_id` disagreed **0/200**.

        **THE LIMIT, STATED HERE RATHER THAN IN A REPORT NOBODY READS
        NEXT YEAR:** no production writer builds a card with two reports
        today — `intake/intake.py::intake_report` mints a FRESH card per
        report and the damper's drain calls it once per queued row — so
        the tie is REACHABLE at this query and not yet PRODUCED by the
        live path. The writer that would make it live is the one
        `intake/damper.py` names for itself: *"many reports becoming ONE
        desk item carrying a corroboration count — needs §5.2's card
        merge, which is unbuilt."* This seats the rows itself for exactly
        that reason.

        SABOTAGE: drop `r.report_id` from `worker._pending_cards`'s
        `array_agg` and this goes RED naming both orders."""
        from packages.spine.worker import _pending_cards
        card = str(self._q(
            "INSERT INTO spine.cards (tenant_id, base) VALUES (%s,'received') "
            "RETURNING card_id", T)[0][0])
        # ONE transaction: this is the shape the merge would produce, and it
        # is what makes `received_at` tie rather than merely repeat.
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                for i in range(self.TIED_REPORTS):
                    cur.execute(
                        "INSERT INTO spine.reports (tenant_id, card_id, "
                        "source_channel, verification_tier, content_text, "
                        "provenance, intake_priority) VALUES (%s,%s,"
                        "'member_web','unverified',%s,'{}','normal')",
                        (T, card, f"tied report {i}"))
        stamps = self._q("SELECT DISTINCT received_at FROM spine.reports "
                         "WHERE tenant_id = %s AND card_id = %s", T, card)
        self.assertEqual(
            len(stamps), 1,
            f"the {self.TIED_REPORTS} reports seated in ONE transaction "
            f"carry {len(stamps)} distinct received_at values, not 1 — the "
            "tie this witness exists to hold has stopped happening, so the "
            "assertion below is measuring nothing. Find out what changed "
            "before deleting this")
        # THE WITNESS ORDERS THE SAME WAY THE CODE IT WATCHES DOES: this is
        # `_reports`' own ORDER BY, not a looser one a green run could hide
        # behind.
        sibling = [str(r[0]) for r in self._q(
            "SELECT report_id FROM spine.reports WHERE tenant_id = %s AND "
            "card_id = %s ORDER BY received_at, report_id", T, card)]
        # A LIMIT LARGE ENOUGH THAT THIS CARD CANNOT FALL OFF THE PAGE:
        # the queue orders `c.created_at, c.card_id`, so the card this test
        # just made is the LAST one, and a limit near the number of cards
        # this class leaves on `received` would drop it and pass by absence.
        queue = dict(_pending_cards(self.conn, tenant_id=T, limit=10_000))
        self.assertIn(card, queue, "the card this witness seated is not on "
                                   "the understanding queue at all")
        refs = queue[card]
        self.assertEqual(
            refs, [f"report:{r}" for r in sibling],
            "the worker's input refs and the prompt builder's report blocks "
            "name the same reports in DIFFERENT orders — same data, two "
            "readers, two answers, and the worker's is the one sealed into "
            "spine.ai_runs, which forbids repair")

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []


if __name__ == "__main__":
    unittest.main()
