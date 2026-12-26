"""§5.9's TRIAGE EXITS — the first hands this machine has ever had on a
card. RED-FIRST.

**THE HOLE THESE WITNESS.** Until 2026-08-27 no code path anywhere moved a
card out of `triage_review`, and under D-137's two-phase landing very
nearly every card at production latency lands there. `walk.py` named it in
its own voice — *"a NAMED HUMAN ratifies it (`operator_ratify`) on a
triage surface that does not exist yet"* — and the statespec had declared
the act, its guard, its effect and its literal all along.

**AN ISOLATED CAMPUS, because this file FOLDS and BEATS.** The first cut
ran both against `db_util.TENANT`, the shared 0001 seed tenant twenty-odd
modules use — and `fold_staging` folds ALL of a tenant's staged rows while
`beat()` also seals Merkle leaves, expires notices and stamps
`last_beat_at`. `test_human_act_actor.py` states the house law this broke:
*"ISOLATED TENANT — nothing it folds can disturb another module's chain."*

**WHAT IS NOT COVERED, said plainly rather than implied.** The organ's
routing half calls `route_card`, which resolves an owner by walking a
campus graph release; that fixture is `test_route.py`'s and the coverage
is there. What is witnessed here is the seam this arc opened: the ACTS,
their refusals at both layers, the door a ratified card must always keep,
and the organ's two honest silences.
"""
import os
import pathlib
import sys
import threading
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.statespec.model import CLOSED_LITERALS  # noqa: E402
from packages.spine.store.fold import HUMAN_ACT_LITERALS, fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import lock_waits  # noqa: E402
from packages.spine.triage.ratify import (  # noqa: E402
    dispose_not_campus, ratify)
from packages.spine.worker import (  # noqa: E402
    _ratified_claims, _route_ratified, beat)

TENANT = "00000000-0000-4000-8000-0000000000e1"
SEAT = "dean-okonkwo"
PW = "meridian-sandbox"


class TriageExits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = TENANT
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'triage-exits','Triage Exits College',"
                "true) ON CONFLICT DO NOTHING", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES "
                "(%s,%s,'Dean Okonkwo',crypt(%s,gen_salt('bf'))) "
                "ON CONFLICT DO NOTHING", (TENANT, SEAT, PW))
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _card(self, base="triage_review", overlay=None):
        with self.conn.cursor() as cur:
            if overlay is None:
                cur.execute("INSERT INTO spine.cards (tenant_id, base) "
                            "VALUES (%s, %s) RETURNING card_id",
                            (TENANT, base))
            else:
                cur.execute("INSERT INTO spine.cards (tenant_id, base, "
                            "overlay) VALUES (%s,%s,%s) RETURNING card_id",
                            (TENANT, base, overlay))
            return str(cur.fetchone()[0])

    def _base(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (TENANT, card_id))
            return cur.fetchone()[0]

    def _staged(self, card_id):
        with self.conn.cursor() as cur:
            # ORDER BY staging_seq — the order the FOLD itself reads them
            # in (0096's tie-breaker). Unordered was fine while every card
            # here staged exactly one row; the supersession witnesses stage
            # two, and an assertion whose expected list depends on the
            # planner's mood is not a witness.
            cur.execute("SELECT literal, payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "ORDER BY staging_seq",
                        (TENANT, card_id))
            return cur.fetchall()

    def _ratify(self, card_id, **over):
        kw = dict(issue_class="access.egress_blocked",
                  entity_ref="space-halvorsen-1", urgency="urgent",
                  safety_adjacent=True, actor_ref=SEAT,
                  reason="the stairwell is the only step-free route")
        kw.update(over)
        ratify(self.conn, tenant_id=TENANT, card_id=card_id, **kw)

    def _sign_in(self):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    # ── THE SEAM THAT WAS SEVERED ─────────────────────────────────────
    def test_a_LANDED_card_LEAVES_triage_when_a_named_human_ratifies(self):
        """**THE WHOLE ARC IN ONE ASSERTION.** Before this act existed the
        card below could not leave `triage_review` by any path in the
        codebase — no route, no worker organ, no function."""
        card = self._card()
        self._ratify(card)
        self.assertEqual(
            self._base(card), "triaged",
            "the ratified card did not leave triage — the dead end holds")
        staged = self._staged(card)
        self.assertEqual([lit for lit, _ in staged], ["claim.ratified"])
        payload = staged[0][1]
        self.assertEqual(payload["_actor"], {"type": "human", "ref": SEAT},
                         "the ratification did not seal a NAMED HUMAN — "
                         "claim.ratified must show that 'a named human owned it'")
        self.assertEqual(payload["entities"], ["space-halvorsen-1"])
        self.assertEqual(payload["urgency"], "urgent")
        self.assertTrue(payload["safety_adjacent"],
                        "the human's safety-adjacent verdict was dropped — "
                        "it is what overrides a ROUTINE opt-out to reach a "
                        "person in danger")

    def test_claim_ratified_is_a_HUMAN_ACT_LITERAL_now_that_it_has_a_writer(
            self):
        """**THE PIN'S SECOND TOOTH, ANSWERED.** `fold.py` held this
        literal out of the set because it had no producer and *"a payload
        shape nobody has specified"*. THE THIRTEENTH COUNCIL specified the
        shape and this arc wired the producer — so the fold must now REFUSE
        an `operator_ratify` staged with nobody to attribute it to, which
        is what membership buys."""
        self.assertIn("claim.ratified", HUMAN_ACT_LITERALS)

    def test_a_RATIFIED_card_ALWAYS_KEEPS_A_DOOR(self):
        """**A DOOR MEASURED THIS ONE.** `ratify` moves a card to
        `triaged`, whose only machine exit is `route_card` — which cannot
        run until a campus calendar is wired. If `not-campus` were bound to
        `triage_review` alone, the act that ended one dead end would have
        created a worse one: a card with NO exits and no way back."""
        card = self._card()
        self._ratify(card)
        self.assertEqual(self._base(card), "triaged")
        dispose_not_campus(self.conn, tenant_id=TENANT, card_id=card,
                           actor_ref=SEAT,
                           reason="on a second read this is the city's road")
        self.assertEqual(
            self._base(card), "closed_not_campus",
            "a ratified card could not be disposed — it is stranded in "
            "`triaged` with no door, which is a NEW dead end")

    def test_NOT_CAMPUS_is_the_honest_second_exit(self):
        card = self._card()
        dispose_not_campus(self.conn, tenant_id=TENANT, card_id=card,
                           actor_ref=SEAT,
                           reason="this address is the city's, not ours")
        self.assertEqual(self._base(card), "closed_not_campus")
        staged = self._staged(card)
        self.assertEqual([lit for lit, _ in staged], ["report.dispositioned"])
        self.assertEqual(staged[0][1]["_actor"]["type"], "human")

    # ── THE REFUSALS, BOTH ACTS ───────────────────────────────────────
    def test_a_ratification_with_no_REASON_is_refused(self):
        card = self._card()
        with self.assertRaises(ValueError):
            self._ratify(card, reason="   ")
        self.assertEqual(self._base(card), "triage_review")

    def test_a_ratification_with_no_NAME_is_refused(self):
        card = self._card()
        with self.assertRaises(ValueError):
            self._ratify(card, actor_ref="")
        self.assertEqual(self._base(card), "triage_review")

    def test_an_urgency_outside_U4s_FOUR_BANDS_is_refused(self):
        card = self._card()
        with self.assertRaises(ValueError):
            self._ratify(card, urgency="very-bad")
        self.assertEqual(self._base(card), "triage_review")

    def test_an_UNNAMED_ENTITY_is_refused(self):
        card = self._card()
        with self.assertRaises(ValueError):
            self._ratify(card, entity_ref=" ")
        self.assertEqual(self._base(card), "triage_review")

    def test_a_DISPOSITION_with_no_reason_or_no_name_is_refused(self):
        """The second act owes the same two refusals as the first — and the
        first cut of this file tested them only on `ratify`."""
        card = self._card()
        with self.assertRaises(ValueError):
            dispose_not_campus(self.conn, tenant_id=TENANT, card_id=card,
                               actor_ref=SEAT, reason=" ")
        with self.assertRaises(ValueError):
            dispose_not_campus(self.conn, tenant_id=TENANT, card_id=card,
                               actor_ref="", reason="not ours")
        self.assertEqual(self._base(card), "triage_review")

    def test_a_ratification_from_the_WRONG_STATE_is_refused_by_NAME(self):
        """`triaged` USED TO BE THIS TEST'S WRONG STATE. It is lawful since
        2026-08-29 (his ⌁, BOOK DELTAS 3 row 5), so the witness moved to a
        base that is genuinely past ratification rather than being deleted —
        a refusal nobody witnesses is a refusal nobody keeps."""
        card = self._card(base="active")
        with self.assertRaises(ValueError) as caught:
            self._ratify(card)
        self.assertIn("active", str(caught.exception),
                      "the refusal did not name what it actually found")

    def test_the_LIMBO_card_HAS_A_LEVER_a_named_human_can_pull(self):
        """**HIS RULING GAVE THE LIMBO A CLOCK; THIS GIVES IT A LEVER.**

        A narrow-recovered card parks in `triaged` with no `claim.ratified`.
        Before 2026-08-29 the only human acts from there were
        `early_not_campus` and `merge`, and BOTH are gated on
        `terminals_unblocked` — which the very escalation the waiting-clock
        arm opens blocks via `stale_pending`. So a human paged about a real
        person's report could neither carry it forward nor honestly close
        it. This is the sentence the ruled arm did not write."""
        card = self._card(base="triaged")
        self._ratify(card)
        self.assertEqual(
            self._base(card), "triaged",
            "ratifying a limbo card must leave it routable, not move it "
            "somewhere new — the base is idempotent by design")
        self.assertEqual(
            [lit for lit, _ in self._staged(card)], ["claim.ratified"],
            "the limbo card gained no ratified claim — organ 6 admits only "
            "cards that carry one, so it would still be counted and unworked")

    # ── THE SUPERSESSION — his ruling on the road walk's F-T1 (0123) ───
    #
    # **WHAT THESE WITNESS, DRIVEN BEFORE IT WAS CURED.** The 2026-08-29
    # widen made `TRIAGED → TRIAGED` a SELF-LOOP, and no compare-and-swap
    # can refuse a self-loop: `UPDATE … SET base='triaged' … WHERE
    # base='triaged'` returns rowcount 1. On a throwaway database against
    # this very fixture:
    #
    #     after ratify #1: triaged ['claim.ratified']
    #     SECOND RATIFY SUCCEEDED (no refusal)
    #     after ratify #2: triaged ['claim.ratified', 'claim.ratified']
    #     organ 6 routes with (newest wins):
    #         {'urgency': 'routine', 'safety_adjacent': False}
    #
    # Operator A's `urgency='critical', safety_adjacent=True` was silently
    # overwritten by operator B's `routine/False`. Given three shapes the
    # founder ruled the third — allow the second, but NAME it — so what is
    # witnessed below is not a refusal but a RECORD: the second act seals
    # `claim.reratified`, points back at what it replaced by chain
    # position, and carries the superseding human and their typed reason.
    def _sealed(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT seq, literal, actor_type, actor_ref, payload "
                        "FROM spine.events WHERE tenant_id = %s "
                        "AND card_id = %s ORDER BY seq", (TENANT, card_id))
            return cur.fetchall()

    def test_the_claim_NAMESPACE_holds_EXACTLY_ITS_TWO_RATIFIED_WORDS(self):
        """~~0122's own law~~ **0120's law** — *"a word and its table row
        travel together"* — applied to this act's vocabulary (the
        `test_assignment_words` precedent, in the file that owns `claim.*`
        behaviour). RED-first by construction: both legs fail on a
        database without 0123.

        MISATTRIBUTED UNTIL 2026-08-29 (the arc's own door, F4; old words
        struck). 0120:19 STATES the law; 0122:18-19 restates it and
        credits 0120 by name. This docstring said 0122 while its own
        assertion message below said 0120 — one witness, two answers, and
        the wrong one on top."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal, namespace, added_version, note "
                        "FROM spine.event_literals "
                        "WHERE namespace = 'claim' ORDER BY literal")
            rows = cur.fetchall()
        self.assertEqual(
            [r[0] for r in rows], ["claim.ratified", "claim.reratified"],
            "exactly two claim words: the ratification and the "
            "supersession his 2026-08-29 ruling minted")
        word = {r[0]: r for r in rows}["claim.reratified"]
        self.assertEqual(word[2], "v1-supersession")
        for anchor in ("2026-08-29", "supersedes_seq", "never event_id"):
            self.assertIn(anchor, word[3],
                          "the supersession word must carry its ruling and "
                          "its pointer law in the table that keeps it")
        self.assertIn("claim.reratified", CLOSED_LITERALS,
                      "the DB minted a word the statespec mirror has not — "
                      "0120's law is that the two travel together")

    def test_the_SECOND_ratification_seals_RERATIFIED_and_POINTS_BACK(self):
        """**THE ARC IN ONE ASSERTION.** The second act is lawful — that is
        ruled — so what must be true is that the record SAYS SO: its own
        word, the chain position of the ratification it replaces, and the
        name and reason of the human who replaced it."""
        card = self._card(base="triage_review")
        self._ratify(card, actor_ref="dean-okonkwo", urgency="critical",
                     safety_adjacent=True,
                     reason="a wheelchair user is above the blocked exit")
        fold_staging(self.conn, tenant_id=TENANT)
        first = self._sealed(card)
        self.assertEqual([r[1] for r in first], ["claim.ratified"])

        self._ratify(card, actor_ref="dean-okonkwo", urgency="routine",
                     safety_adjacent=False,
                     reason="the stair reopened at 06:00 — facilities confirmed")
        self.assertEqual(
            [lit for lit, _ in self._staged(card)],
            ["claim.ratified", "claim.reratified"],
            "the second ratification did not seal its own word — a card "
            "carrying two `claim.ratified` rows is the silent overwrite the "
            "founder's ruling exists to end")
        payload = [p for lit, p in self._staged(card)
                   if lit == "claim.reratified"][0]
        self.assertEqual(
            payload["supersedes_seq"], first[0][0],
            "the supersession does not point at the ratification it "
            "replaced — a superseding record that names no predecessor is "
            "the older claim vanishing with extra steps")
        self.assertEqual(payload["_actor"],
                         {"type": "human", "ref": "dean-okonkwo"})
        self.assertEqual(
            payload["ratification_reason"],
            "the stair reopened at 06:00 — facilities confirmed")

    def test_BOTH_ratifications_survive_and_the_SUPERSEDED_one_RESOLVES(self):
        """**THE POINTER IS `seq` AND NOT `event_id`, AND THIS IS WHY.**
        `verifier/EXPORT_FORMAT.md` puts `seq` INSIDE the canonical bytes
        every row hash covers and says of the other one: *"`event_id` is
        **not** part of the canonical bytes, and it is hashed nowhere else
        either… It is a transport identifier"*. So the pointer is resolved
        here the way a reader-side verifier would resolve it — by looking
        up the `seq` in the chain and reading the event it lands on."""
        card = self._card(base="triage_review")
        self._ratify(card, urgency="critical", safety_adjacent=True,
                     reason="gas smell reported on the stairwell landing")
        fold_staging(self.conn, tenant_id=TENANT)
        self._ratify(card, urgency="routine", safety_adjacent=False,
                     reason="the odour was a cleaning solvent, not gas")
        fold_staging(self.conn, tenant_id=TENANT)

        chain = self._sealed(card)
        self.assertEqual([r[1] for r in chain],
                         ["claim.ratified", "claim.reratified"],
                         "the chain lost one of the two acts — an "
                         "append-only store that forgets is not one")
        superseding = chain[1][4]
        resolved = [r for r in chain if r[0] == superseding["supersedes_seq"]]
        self.assertEqual(
            len(resolved), 1,
            "the pointer resolves to nothing in the chain that carries it")
        self.assertEqual(resolved[0][1], "claim.ratified")
        self.assertEqual(resolved[0][4]["urgency"], "critical")
        self.assertIs(resolved[0][4]["safety_adjacent"], True)

    def test_the_SAFETY_FLAG_being_turned_off_says_WHO_and_WHY(self):
        """**THE HARM THIS ARC EXISTS TO PREVENT.** `safety_adjacent` is
        the Q-38 column that overrides a member's ROUTINE opt-out so a
        person in danger is still reached. Before this cure it could be
        flipped `True → False` by a second operator with nothing anywhere
        recording that a flip had happened, let alone whose it was."""
        card = self._card(base="triage_review")
        self._ratify(card, actor_ref=SEAT, urgency="critical",
                     safety_adjacent=True,
                     reason="the reporter says someone is still inside")
        fold_staging(self.conn, tenant_id=TENANT)
        self._ratify(card, actor_ref=SEAT, urgency="routine",
                     safety_adjacent=False,
                     reason="the floor was cleared and counted by the marshal")
        fold_staging(self.conn, tenant_id=TENANT)

        before, after = self._sealed(card)
        self.assertIs(before[4]["safety_adjacent"], True)
        self.assertIs(after[4]["safety_adjacent"], False)
        # WHO — the fold refuses this word with no human at all, and the
        # actor is the SESSION's seat, never a body field.
        self.assertIn("claim.reratified", HUMAN_ACT_LITERALS)
        self.assertEqual((after[2], after[3]), ("human", SEAT))
        # WHY — the typed reason, and WHAT — the pointer at the flag's
        # previous value.
        self.assertEqual(
            after[4]["ratification_reason"],
            "the floor was cleared and counted by the marshal")
        self.assertEqual(after[4]["supersedes_seq"], before[0])

    def test_a_SUPERSESSION_with_no_VISIBLE_reason_is_refused(self):
        """A supersession without a reason is the silent overwrite wearing
        a hat. **THIS ONE DOES NOT BITE ON THE 0123 DIFF AND SAYS SO:** the
        gate is `_reasoned`'s pre-existing `has_visible_character`, which
        has refused every ratification since the act was written and runs
        BEFORE any database read — so it already covers the second act. It
        is witnessed here because the supersession is the graver use of it
        and an untested law is one a later refactor may drop; the invisible
        characters are `reasons.py`'s own measured defeat set."""
        card = self._card(base="triage_review")
        self._ratify(card, reason="the only step-free route is blocked")
        for blank in ("", "   ", "​", "﻿"):
            with self.subTest(reason=repr(blank)):
                with self.assertRaises(ValueError) as caught:
                    self._ratify(card, reason=blank)
                self.assertIn("recorded reason", str(caught.exception))
        self.assertEqual(
            [lit for lit, _ in self._staged(card)], ["claim.ratified"],
            "a reasonless supersession reached the chain")

    def test_the_supersession_reason_is_sealed_EXACTLY_AS_TYPED(self):
        """**REASONS TRAVEL AS TYPED, EDGE TO STORE.** `reasons.py`'s law
        is "refuse or accept, never silently rewrite" — a guard that quietly
        deleted characters out of a sentence about to be sealed would be
        the same false record by a politer route. A padded VISIBLE reason
        is lawful, and it is stored byte-for-byte."""
        typed = "  the marshal counted the floor twice  "
        card = self._card(base="triage_review")
        self._ratify(card, reason="first, and unremarkable")
        fold_staging(self.conn, tenant_id=TENANT)
        self._ratify(card, reason=typed)
        fold_staging(self.conn, tenant_id=TENANT)
        sealed = self._sealed(card)[1][4]["ratification_reason"]
        self.assertEqual(
            sealed, typed,
            "the operator's words were trimmed on their way to a store "
            "that forbids repair")
        self.assertNotEqual(sealed, typed.strip())

    def test_the_FIRST_ratification_path_is_UNCHANGED(self):
        """The cure must not tax the ordinary act. A card being ratified
        for the first time seals the word it always sealed and carries no
        pointer at all — there is nothing behind it to point at."""
        card = self._card(base="triage_review")
        self._ratify(card)
        staged = self._staged(card)
        self.assertEqual([lit for lit, _ in staged], ["claim.ratified"])
        self.assertNotIn(
            "supersedes_seq", staged[0][1],
            "a first ratification carries a supersession pointer — it "
            "would be pointing at nothing")

    def test_TWO_ratifications_INSIDE_ONE_BEAT_still_name_the_second(self):
        """**THE HONEST EDGE, NAMED RATHER THAN PAPERED OVER.** `seq` is
        assigned at FOLD time, so a supersession staged before the prior
        ratification has folded has no chain position to point at. The word
        must still be right — two acts inside one beat must not both call
        themselves the first — and the pointer is `None`, because inventing
        a number for a position the chain has not assigned would be the
        false record this whole arc refuses. The read that makes this work
        is `ratify()`'s second half: unfolded staging rows, not just the
        sealed chain."""
        card = self._card(base="triage_review")
        self._ratify(card, reason="operator A's read of it")
        self._ratify(card, reason="operator B's correction, same minute")
        staged = self._staged(card)
        self.assertEqual([lit for lit, _ in staged],
                         ["claim.ratified", "claim.reratified"],
                         "two ratifications inside one beat both called "
                         "themselves the first")
        self.assertIsNone(staged[1][1]["supersedes_seq"])
        # and the fold seats both, in stage order, so the superseded act is
        # still the immediately-preceding ratification by `seq`.
        fold_staging(self.conn, tenant_id=TENANT)
        self.assertEqual([r[1] for r in self._sealed(card)],
                         ["claim.ratified", "claim.reratified"])

    def test_a_THIRD_act_NEVER_points_at_an_act_it_did_NOT_supersede(self):
        """**THE ARRANGEMENT THE FIRST WITNESS HID.**
        `test_TWO_ratifications_INSIDE_ONE_BEAT_still_name_the_second`
        starts from an UNFOLDED first ratification — the one arrangement
        where `max(seq)` over folded ratifications is `None` anyway, so a
        pointer taken from it is accidentally right. Start instead from a
        FOLDED first, stage a second, and perform a THIRD, and the defect
        appears: `supersedes_seq` was sealed as `sealed_seq`, which is
        `max(seq)` over FOLDED ratifications ONLY, so the third act named
        the FIRST. Driven before the cure, through `ratify()` and
        `fold_staging()` with no concurrency at all:

            seq 1  claim.ratified    operator-A  routine  /false
            seq 2  claim.reratified  operator-B  critical /TRUE   -> 1
            seq 3  claim.reratified  operator-C  routine  /false  -> 1

        C superseded B — the act that set `safety_adjacent=True` — and the
        record said it superseded A. **That is worse than the disclosed
        null:** a null invites the rescue rule; a wrong number is trusted.
        Reachable on the ordinary production route, two corrections inside
        one 30-second fold beat on a card ratified in an earlier beat."""
        card = self._card(base="triage_review")
        self._ratify(card, actor_ref=SEAT, urgency="routine",
                     safety_adjacent=False,
                     reason="A: routine — nobody is above the stair")
        fold_staging(self.conn, tenant_id=TENANT)
        first_seq = self._sealed(card)[0][0]

        # B corrects A and is STILL STAGED: the fold has not run again.
        self._ratify(card, actor_ref=SEAT, urgency="critical",
                     safety_adjacent=True,
                     reason="B: a wheelchair user is above the blocked exit")
        # C corrects B, inside that same beat.
        self._ratify(card, actor_ref=SEAT, urgency="routine",
                     safety_adjacent=False,
                     reason="C: the stair reopened at 06:00")

        staged = self._staged(card)
        self.assertEqual(
            [lit for lit, _ in staged],
            ["claim.ratified", "claim.reratified", "claim.reratified"],
            "the three acts did not seal the three words they owe")
        self.assertEqual(
            staged[1][1]["supersedes_seq"], first_seq,
            "B superseded A, which the chain HAS placed — that pointer is "
            "a number and must be the right one")
        self.assertIsNone(
            staged[2][1]["supersedes_seq"],
            "C's pointer names an act C did not supersede. C superseded B, "
            "which the fold has not placed yet, so the only honest answer "
            "is null — the wrong NUMBER is worse than the null, because a "
            "null invites the rescue rule and a number is trusted")

        fold_staging(self.conn, tenant_id=TENANT)
        chain = self._sealed(card)
        self.assertEqual(
            [r[1] for r in chain],
            ["claim.ratified", "claim.reratified", "claim.reratified"])
        self.assertNotEqual(
            chain[2][4]["supersedes_seq"], first_seq,
            "the sealed third act points at the FIRST ratification: a "
            "reader following pointers concludes B's safety_adjacent=True "
            "was never superseded, while the organ routes with C's False")
        self.assertIs(chain[1][4]["safety_adjacent"], True)

    def test_TWO_CONCURRENT_ratifications_cannot_BOTH_be_the_FIRST(self):
        """**THE RACE THE ARC CLAIMED TO CLOSE AND DID NOT.** The chain
        pre-read used to run on its own autocommit round trip BEFORE
        `commit_action` opened its transaction, with no row locked, and
        `TRIAGED -> TRIAGED` is a self-loop so the CAS returns rowcount 1
        for BOTH racers. Driven, two threads off a barrier onto one
        `triaged` card with no ratification:

            outcomes: {'operator-B': 'OK', 'operator-A': 'OK'}
            seq 1 claim.ratified operator-B routine  /false  (no pointer)
            seq 2 claim.ratified operator-A critical /true   (no pointer)

        Two `claim.ratified`, no supersession, no pointer — the original
        harm intact through the cure. (It is the WIDEN's defect, not the
        supersession's: the same race from `triage_review` was refused by
        the CAS, because that edge is not a self-loop. The arc claimed to
        close it, so it is closed here.) The cure is `SELECT ... FOR
        UPDATE` on the card inside the write's own transaction."""
        card = self._card(base="triaged")
        outcomes = {}

        def racer(actor, urgency, safety_adjacent):
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                # R-1: the engine reads the card whole and asserts the
                # session's tenant first (tenancy.py) — the context every
                # production connection seats (`console_api._conn`).
                conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                             (TENANT,))
                ratify(conn, tenant_id=TENANT, card_id=card,
                       issue_class="access.egress_blocked",
                       entity_ref="space-halvorsen-1", urgency=urgency,
                       safety_adjacent=safety_adjacent, actor_ref=actor,
                       reason=f"{actor} read the stairwell")
                outcomes[actor] = "OK"
            except Exception as exc:  # noqa: BLE001 — outcome IS datum
                outcomes[actor] = f"{type(exc).__name__}: {exc}"
            finally:
                conn.close()

        threads = [threading.Thread(target=racer, args=a, daemon=True) for a in
                   ((SEAT, "critical", True), ("marshal-ibarra", "routine",
                                               False))]
        # A third session holds the card until both racers are seen waiting
        # for it. A pre-read that takes no lock has by then counted zero
        # ratifications twice, so the defect shows on every run and not only
        # when two threads happen to overlap.
        with psycopg.connect(db_util.DSN) as holder:
            holder.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                           "AND card_id = %s FOR UPDATE", (TENANT, card))
            for t in threads:
                t.start()
            overlapped = lock_waits.seen_waiting(holder, threads, count=2)
        lock_waits.finish(self, *threads)
        self.assertTrue(overlapped, f"a racer never waited for the card: {outcomes}")
        self.assertEqual(sorted(outcomes), [SEAT, "marshal-ibarra"],
                         "a racer never finished")
        self.assertEqual(
            set(outcomes.values()), {"OK"}, f"{outcomes} — from `triaged`, "
            "which the widen made lawful, neither operator's verdict is "
            "thrown away: the loser is RECORDED as the supersession it is")

        staged = self._staged(card)
        self.assertEqual(
            sorted(lit for lit, _ in staged),
            ["claim.ratified", "claim.reratified"],
            f"two operators both called themselves the first ratifier of "
            f"one card: {outcomes}. The pre-read that decides the word "
            f"must be inside the write's transaction with the card locked")
        superseding = [p for lit, p in staged if lit == "claim.reratified"][0]
        self.assertIsNone(
            superseding["supersedes_seq"],
            "the loser's predecessor was staged and unfolded, so the only "
            "honest pointer is null")

        fold_staging(self.conn, tenant_id=TENANT)
        chain = self._sealed(card)
        self.assertEqual(sorted(r[1] for r in chain),
                         ["claim.ratified", "claim.reratified"],
                         "the chain lost one of the two named acts")
        self.assertEqual({r[3] for r in chain}, {SEAT, "marshal-ibarra"},
                         "both operators must be attributed by name")

        # **THE RESIDUAL, WITNESSED RATHER THAN LEFT SILENT.** The lock
        # serializes the DECISION, not the CHAIN ORDER: the fold reads
        # `ORDER BY created_at, staging_seq` and `created_at` DEFAULTs to
        # `now()` = TRANSACTION START, so both racers' clocks are stamped
        # before either reaches the lock. The chain therefore follows the
        # FOLD's order and NOT the order the operators acted — measured on
        # this very race, which sealed the SECOND operator's
        # `claim.reratified` at the LOWER `seq`. Curing that means
        # changing what a shipped migration's ruled ORDER BY orders by;
        # `verifier/EXPORT_FORMAT.md` tells the reader instead.
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s "
                        "ORDER BY created_at, staging_seq", (TENANT, card))
            fold_order = [r[0] for r in cur.fetchall()]
        self.assertEqual(
            [r[1] for r in chain], fold_order,
            "the chain order is the FOLD's (created_at, staging_seq) order "
            "— created_at being TRANSACTION START — which is why it need "
            "not be the order two concurrent operators acted in")

    def test_the_organ_routes_with_the_SUPERSEDING_claims_NEWEST_WINS(self):
        """**NEWEST STILL WINS — that behaviour is right and it is ruled.**
        The trap this pins is the one the cure could have created: if
        `_ratified_claims` kept asking for `claim.ratified` alone while the
        writer sealed `claim.reratified`, the organ would silently revert
        to OLDEST-wins — the same silent overwrite pointing the other
        way."""
        card = self._card(base="triage_review")
        self._ratify(card, urgency="critical", safety_adjacent=True,
                     reason="reported as a gas smell")
        fold_staging(self.conn, tenant_id=TENANT)
        self._ratify(card, urgency="elevated", safety_adjacent=False,
                     reason="re-read as a solvent, still worth a look")
        fold_staging(self.conn, tenant_id=TENANT)
        claims = _ratified_claims(self.conn, tenant_id=TENANT, card_id=card)
        self.assertEqual(claims["urgency"], "elevated",
                         "the organ routed with the SUPERSEDED claims")
        self.assertIs(claims["safety_adjacent"], False)

    def test_a_DISPOSITION_past_its_lawful_bases_is_refused_by_NAME(self):
        card = self._card(base="active")
        with self.assertRaises(ValueError) as caught:
            dispose_not_campus(self.conn, tenant_id=TENANT, card_id=card,
                               actor_ref=SEAT, reason="too late")
        self.assertIn("active", str(caught.exception))

    # ── THE EMERGENCY OVERLAY — the refusal that returned 500 ─────────
    def test_an_ENGAGED_OVERLAY_refuses_not_campus_as_a_409_NOT_a_crash(self):
        """**A DOOR FOUND THIS AS AN HTTP 500.** `early_not_campus`'s
        `terminals_unblocked` guard is vacuous inside `commit_action` (the
        state it judges carries default axes), so the real refusal is
        0003's `overlay_blocks_terminals` CHECK — a `CheckViolation`, which
        `except ValueError` did not catch. The one refusal that matters
        most on the gravest cards came back as a crash."""
        card = self._card(overlay="engaged")
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/not-campus",
                             json={"reason": "not ours"})
        self.assertEqual(r.status_code, 409, r.text[:400])
        self.assertIn("overlay", r.json()["detail"],
                      "the refusal did not say WHY in a sentence a person "
                      "can act on")
        self.assertEqual(self._base(card), "triage_review")

    # ── THE API LAYER ─────────────────────────────────────────────────
    def test_the_ratify_route_REFUSES_without_a_witnessed_session(self):
        card = self._card()
        self.client.cookies.clear()
        r = self.client.post(f"/api/console/cards/{card}/ratify",
                             json={"issue_class": "access.egress_blocked",
                                   "entity_ref": "space-halvorsen-1",
                                   "urgency": "urgent",
                                   "safety_adjacent": True,
                                   "reason": "x"})
        self.assertEqual(r.status_code, 401, r.text[:300])
        self.assertEqual(self._base(card), "triage_review")

    def test_a_MISSING_safety_adjacent_is_REFUSED_never_defaulted(self):
        """A `False` default would silently un-reach the exact person
        Q-38's carve-out exists for. The named human must answer it."""
        card = self._card()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/ratify",
                             json={"issue_class": "access.egress_blocked",
                                   "entity_ref": "space-halvorsen-1",
                                   "urgency": "urgent", "reason": "x"})
        self.assertEqual(r.status_code, 422, r.text[:300])
        self.assertEqual(self._base(card), "triage_review")

    def test_the_route_RATIFIES_and_seals_the_SIGNED_IN_SEAT(self):
        card = self._card()
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/ratify",
                             json={"issue_class": "access.egress_blocked",
                                   "entity_ref": "space-halvorsen-1",
                                   "urgency": "urgent",
                                   "safety_adjacent": False,
                                   "reason": "the ramp is closed"})
        self.assertEqual(r.status_code, 200, r.text[:400])
        self.assertEqual(self._base(card), "triaged")
        staged = self._staged(card)
        self.assertEqual(staged[0][1]["_actor"]["ref"], SEAT,
                         "the route sealed someone other than the seat that "
                         "signed in")

    def test_a_wrong_state_ratify_is_a_409_not_a_500(self):
        card = self._card(base="active")
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/ratify",
                             json={"issue_class": "a", "entity_ref": "b",
                                   "urgency": "routine",
                                   "safety_adjacent": False, "reason": "x"})
        self.assertEqual(r.status_code, 409, r.text[:300])

    # ── THE DOOR OUT OF routing_exception ─────────────────────────────
    def test_the_MANUAL_ROUTE_door_places_a_card_a_HUMAN_NAMES(self):
        """**A DOOR REFUSED THIS ARC FOR THE LACK OF THIS ROUTE.** The
        ratify path's own SUCCESS can end in `routing_exception` — a rota
        gap is a first-class outcome, with its own reason string in
        `resolve.py`. `override()` was written, guarded and witnessed and
        had ZERO callers, so a card carried out of triage could land in a
        state whose only declared exit nobody had wired: the specified
        dead-end `ARCHITECTURE.md:1406` names."""
        card = self._card(base="routing_exception")
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/route",
                             json={"owner_ref": "seat-facilities-oncall",
                                   "reason": "the night desk takes this "
                                             "until the rota is fixed"})
        self.assertEqual(r.status_code, 200, r.text[:400])
        self.assertEqual(self._base(card), "active",
                         "the manually-routed card did not open its tracks")
        staged = self._staged(card)
        self.assertEqual([lit for lit, _ in staged], ["route.resolved"])
        self.assertEqual(
            staged[0][1]["_actor"], {"type": "human", "ref": SEAT},
            "a human's placement sealed as a system job — the record can no "
            "longer tell the graph's decision from a person's")

    def test_manual_route_REFUSES_without_a_witnessed_session(self):
        card = self._card(base="routing_exception")
        self.client.cookies.clear()
        r = self.client.post(f"/api/console/cards/{card}/route",
                             json={"owner_ref": "x", "reason": "y"})
        self.assertEqual(r.status_code, 401, r.text[:300])
        self.assertEqual(self._base(card), "routing_exception")

    def test_manual_route_with_a_BLANK_REASON_is_refused(self):
        """§5.2 does not say an override MAY carry a reason. 409 exactly:
        a single space passes pydantic's `min_length=1`, so the refusal is
        `override()`'s own — pinning the layer, per the door's #3."""
        card = self._card(base="routing_exception")
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/route",
                             json={"owner_ref": "seat-a", "reason": "  "})
        self.assertEqual(r.status_code, 409, r.text[:300])
        self.assertEqual(self._base(card), "routing_exception")

    def test_manual_route_with_a_BLANK_OWNER_is_refused(self):
        """**THE DOOR'S #1.** A whitespace `owner_ref` passes
        `min_length=1`, and `override()` used to check only the reason and
        the actor — so a card could go `active` owned by `" "`, sealed
        unrepairable. The chokepoint refuses it now."""
        card = self._card(base="routing_exception")
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/route",
                             json={"owner_ref": "  ", "reason": "the night "
                                   "desk takes it"})
        self.assertEqual(r.status_code, 409, r.text[:300])
        self.assertIn("owner", r.json()["detail"])
        self.assertEqual(self._base(card), "routing_exception")

    def test_manual_route_from_the_WRONG_STATE_is_a_409(self):
        card = self._card(base="triage_review")
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/route",
                             json={"owner_ref": "seat-a", "reason": "ok"})
        self.assertEqual(r.status_code, 409, r.text[:300])
        self.assertEqual(self._base(card), "triage_review")

    # ── THE ORGAN'S HONEST SILENCES ───────────────────────────────────
    def test_the_organ_reads_the_ratified_claims_OFF_THE_CHAIN(self):
        """**Founder ruling ②: `claim.ratified` seals to the chain and
        nowhere else** — no projection table was invented. So the chain
        must be a sufficient record to route from."""
        card = self._card()
        self._ratify(card)
        fold_staging(self.conn, tenant_id=TENANT)
        claims = _ratified_claims(self.conn, tenant_id=TENANT, card_id=card)
        self.assertIsNotNone(
            claims, "the ratified claims are not readable from the chain "
                    "that holds them — the organ has nothing to route with")
        self.assertEqual(claims["issue_class"], "access.egress_blocked")
        self.assertEqual(claims["entities"], ["space-halvorsen-1"])

    def test_an_UNRATIFIED_triaged_card_NEVER_OCCUPIES_the_window(self):
        """**THE STARVATION A DOOR CAUGHT.** The first cut selected every
        `triaged` card and counted the unratified ones — which left them in
        the ten slots forever, because nothing in the organ moves them. Ten
        such cards and no ratified card is ever routed again. They are
        counted from OUTSIDE the window now."""
        card = self._card(base="triaged")
        # A RATIFIED, FOLDED card exists too, so `routed == 0` cannot be
        # satisfied by "nothing was eligible" — the assertion below can only
        # pass because the EXISTS clause EXCLUDED the unratified one. A door
        # caught the earlier version, which could not tell those apart.
        eligible = self._card()
        self._ratify(eligible)
        fold_staging(self.conn, tenant_id=TENANT)
        before = self._base(card)
        out = _route_ratified(self.conn, tenant_id=TENANT,
                              window_at=lambda _now: "business_hours",
                              now=None)
        self.assertGreaterEqual(out["unclaimed"], 1,
                                f"the unclaimed backlog is not reported: {out}")
        self.assertEqual(self._base(card), before,
                         "a card with no ratified claims was moved anyway")
        # the ratified one WAS attempted (it has no campus graph, so routing
        # raises and lands in `failures`) — which is the proof that the
        # unratified card's exclusion was the EXISTS clause, not emptiness.
        self.assertTrue(
            out["routed"] or out["failures"],
            f"the eligible ratified card was never attempted: {out}")

    def test_the_organ_says_UNCONFIGURED_rather_than_a_QUIET_ZERO(self):
        """No campus calendar is wired anywhere. An organ reporting
        `{"routed": 0}` would read like a calm campus; the beat's law is
        that an unconfigured seam says its own name out loud."""
        out = beat(self.conn, tenant_id=TENANT, window_at=None)
        self.assertIn("ratified", out)
        self.assertEqual(set(out["ratified"]), {"unconfigured"},
                         f"the organ reported a zero, not a gap: "
                         f"{out['ratified']}")


if __name__ == "__main__":
    unittest.main()
