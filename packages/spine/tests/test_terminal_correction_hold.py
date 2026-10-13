"""TERM-1 · a harm correction standing unconfessed holds its card at the
terminal gate, whatever the card's base.

THE FAILURE MODES THIS NAMES (maker 5022's AC-15 trace found the first; the
hand decided the cure):

  * an `active` card at the gate — `(active, verified_resolved,
    protect_complete)` — carrying a sealed harm correction nobody has
    confessed: the gate read only `rest_holds` and the statespec's guard,
    moved the card to `resolved_pending_proof` and sealed
    `card.proof_finalized` over people the record already said were harmed;
  * the same card once its confession's honest end is sealed and its harmed
    resident reached must NOT stay held — a hold that never clears is a
    deadlock, the other half of canon's bound (ARCHITECTURE §5.7, B-7);
  * a `resolved_pending_proof` card (held a beat by a verdict short of
    GREEN) on which a harm correction lands late: the next GREEN beat sealed
    its proof over the correction;
  * the card's own holds read (`console/holds.py::read_holds`, behind
    `GET /cards/{id}/holds`) returned correction holds only for a card
    reopened for correction, so an `active` card held for a correction read
    clear.

AND, FROM THE TWO DOORS OVER THE FIRST CUT (doors 5060 and 5061, round 2,
2026-10-12):

  * B1: the organ's OTHER closing move — `close_unverified` for a card whose
    newest ride-back ask lapsed — never met the read, and closed a card
    over an unconfessed harm (`TheCloseLegHoldsOnAHarmCorrection`);
  * A2/A6: a quarantined correction (`correction_unreadable`) and an untied
    confession's unreached resident (`last_inch_open`, no correction id)
    must hold at the gate too, and an id-less hold is named by its reason
    alone, never "None";
  * A5: TERM-1 re-keyed `reopen_not_sealed`, the id-less
    `awaiting_confession` and `since` on the card's base
    (`returns_to_triage` was base-gated already); every reopened shape must
    read as before, and `reopen_not_sealed` had no test at all;
  * A3: keyed on "was ever reopened" instead of the base, a card reopened
    once and back at the gate would hold for ever.

AND, FROM THE DOORS OVER ROUND 2 (door 5061 A1, taken in by the hand):

  * the HUMAN terminal: a seat's "not ours" (`triage/ratify.py::
    dispose_not_campus`, sealing `report.dispositioned`) closed a card over
    an unconfessed harm correction — V1, a card sent back to triage by the
    organ still holding `awaiting_confession`, and V2, a card that never
    left triage. It is refused now, in DRAFT words, the card untouched.

Every gate and close leg has a CONTROL card beside it on the same campus
that seals or closes in the same beat, so a hold there is the correction's
and never a broken export; the two reopened-path witnesses read the
reopened shapes themselves. The gate fixtures are `test_terminal_organ.py`'s,
imported by module and by namespace (never by class name, or the loader
would run that class's tests here too); the close leg borrows
`test_verification.RideBackWindowsEnd`'s apparatus by inheritance, its
inherited witnesses bound to `None`.

THE CEILINGS THE DOORS GRADED (three, and a fourth from door 5084 in round
4), NAMED HERE BECAUSE NO TEST PINS THEM:

  1. the read-before-lock race (P2; doors 5060/5061 A1, driven by mock): a
     correction staged between the organ's read and the seal folds ahead of
     the terminal seal. Upgrade (the `ponytail:` on
     `worker.py::_correction_held`): re-read under the card lock (`belt=`)
     AND take the card lock in `issue_correction`;
  2. the open-ended holds now bind the gate: `never_sent`, `no_last_inch`,
     `correction_unreadable` and `reach_unreadable` have no performer, so a
     card holds until an owed act or the founder's ruling — the reading
     already recorded for the reopened return (ruling 100), with canon's
     bounded timer (D-031) unbuilt: no clock, no escalation, only the
     beat's `held` line and the panel's DRAFT line. What the people on such
     a card are owed is his question (FOUNDER-BATCH-2026-10-11.md §42, in the
     hand's session records, not yet in this tree). An `active` card held
     by one has no exit in the tree (door 5061, by reading): `active` is not
     reopenable and a second confession of the same correction is refused;
  3. a `resolved_pending_proof` card held here is off the confession's span
     (`notify/compose.py::OFF_SPAN`): a named human's reopen lets a
     confession run — it clears an `awaiting_confession` hold once that
     confession ends, and clears nothing for an open-ended hold, which then
     holds the return (door 5061 A3) — and nothing pages anyone to reopen;
  4. a harm correction staged with no `corrects_notice_id` (the field is
     optional on the corrections route) holds as `awaiting_confession` with
     its id, and its confession is refused for naming no notice
     (`confession.py::_authorize_under_the_lease`): since TERM-1, a gate
     card with no exit (door 5084 A5, by reading, not driven). Requiring the
     field is the founder's product decision (batch item 42's addendum).
     Its triage-side consequence (round 5, door 5060 r4 A2): a card that
     never drafted a notice cannot name one, so its harm correction can
     never be confessed and "not ours" stays refused — the V2 shape, V1's
     turned-away card and AC-15's stray card hold until a human ratifies
     them, the basis `dispose_not_campus`' own docstring refuses for a
     report that is not the campus's (by reading). The addendum is
     exchange/session-2026-10-11-claude/FOUNDER-BATCH-2026-10-11.md,
     "Addendum to item 42 (06:58 IST, 2026-10-12)", in the hand's session
     records and not in this tree. (Round 5, door 5084 r2 A2: before the
     fold such a correction holds as `correction_not_sealed`, and as
     `awaiting_confession` with its id only once sealed; it binds the close
     leg as it binds the gate.)

ROUND 6 (2026-10-13; item 42, decided by the hand under ruling 265): 2 and 4
are CURED, and the witnesses are `TheSeatAnswersEveryHold`. A seat opens the
last inch for `never_sent`, `no_last_inch` and a tied `reach_unreadable`, and
walks it. A seat re-issues an unreadable or notice-less correction, whose own
confession then runs. The route refuses a new harm correction naming no
notice. Still without a performer, and named in `worker.py::_terminal`:
`reach_unreadable` on an untied confession or one whose correction's list is
unreadable too; no production path writes either. 1 and 3's reopen stand.

Fictional campuses, no network, a local test authority (`openssl`) only.
"""
import json
import pathlib
import shutil
import sys
import tempfile
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.console.holds import read_holds  # noqa: E402
from packages.spine.notify.correction import (  # noqa: E402
    correction_holds, issue_correction)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_terminal_organ as organ  # noqa: E402
from packages.spine.tests import test_ac15_worst_night as ac15  # noqa: E402
from packages.spine.triage.ratify import dispose_not_campus  # noqa: E402
# by module, never by class name (the loader would collect RideBack here)
from packages.spine.tests import test_verification as tv  # noqa: E402
from packages.spine.tests.test_proof_export import (  # noqa: E402
    _generate_local_tsa)

#: `test_terminal_organ.TheTerminalHolds`'s own namespace, for its fixtures
#: (a mapping, never the class: bound here, the loader would run its tests)
_ORGAN = vars(organ.TheTerminalHolds)


class TheGateHoldsOnAHarmCorrection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        tsa = tempfile.mkdtemp(prefix="libration-term1-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, ignore_errors=True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        cls.sign = staticmethod(sign)
        with open(pathlib.Path(tsa) / "ca.crt", "rb") as f:
            cls.ca = f.read()

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    _campus = organ.TheTerminalHolds._campus
    # the reopened path's own fixtures, borrowed whole from the organ's
    # module (door 5060 A5): `_reopened` and `_turned_away` stage through
    # `_stage` and confess through `_confession`/`_harmed`, by `self`
    MARK = _ORGAN["MARK"]
    _stage, _harmed = _ORGAN["_stage"], _ORGAN["_harmed"]
    _confession, _reopened = _ORGAN["_confession"], _ORGAN["_reopened"]
    _harm_correction = _ORGAN["_harm_correction"]
    _turned_away = _ORGAN["_turned_away"]

    def _gate_card(self, conn, tenant, base="active"):
        """A card at the gate with its one slot served (a confession
        composes on it), carrying one staged event to fold and anchor."""
        card = organ.TheTerminalHolds._card(conn, tenant, base=base)
        with conn.cursor() as cur:
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx, status) VALUES (%s,%s,0,'served')",
                        (tenant, card))
        return card

    @staticmethod
    def _correct(conn, tenant, card):
        """A harm correction naming one fictional resident, staged in
        `correction.py::issue_correction`'s payload shape."""
        organ.TheTerminalHolds._stage(conn, tenant, card, "correction.issued", {
            "corrects_event_id": str(uuid.uuid4()),
            "reason": "the notice sent residents to the dark west stair",
            "harmed_recipients": [f"rt-{uuid.uuid4().hex[:8]}"],
            "_actor": {"type": "human", "ref": "dean-rivera"}})

    @staticmethod
    def _sealed_correction(conn, tenant, card):
        with conn.cursor() as cur:
            cur.execute("SELECT event_id::text FROM spine.events WHERE "
                        "tenant_id = %s AND card_id = %s "
                        "AND literal = 'correction.issued'", (tenant, card))
            [(event,)] = cur.fetchall()
            return event

    @staticmethod
    def _confess(conn, tenant, card, correction):
        """The confession of `correction`, ended by a named human, its one
        harmed resident's sealed set reached at gateway-accepted — the
        approval's snapshot, the notice tied to the sealed correction, the
        delivery row, and the `notice.resolved` staged."""
        member, snapshot = organ.TheTerminalHolds._harmed(conn, tenant, card)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s,%s,'dean-rivera','we were wrong','\\x00'::bytea,"
                "%s::jsonb) RETURNING approval_id",
                (tenant, card, json.dumps({"snapshot_id": snapshot})))
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
                "state, owner_ref, approval_id, expiry, harm_correction, "
                "correction_event_id) VALUES (%s,%s,0,'notice_resolved',"
                "'facilities-day',%s,now() + interval '2 days',true,%s) "
                "RETURNING notice_id::text",
                (tenant, card, cur.fetchone()[0], correction))
            notice = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, state) "
                "VALUES (%s,%s,%s,'sms','gateway_accepted')",
                (tenant, notice, member))
        organ.TheTerminalHolds._stage(conn, tenant, card, "notice.resolved", {
            "notice_id": notice, "actor_ref": "dean-rivera",
            "reason": "the residents were told", "held_rows_withdrawn": 0,
            "_actor": {"type": "human", "ref": "dean-rivera"}})

    @staticmethod
    def _finalized(conn, tenant, card):
        with conn.cursor() as cur:
            cur.execute(
                "SELECT (SELECT count(*) FROM spine.events WHERE "
                "tenant_id = %s AND card_id = %s "
                "AND literal = 'card.proof_finalized') + (SELECT count(*) "
                "FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'card.proof_finalized')",
                (tenant, card, tenant, card))
            return cur.fetchone()[0]

    @staticmethod
    def _holds(conn, tenant, card):
        return [(h.correction_event_id, h.reason, h.people) for h in
                read_holds(conn, tenant_id=tenant, card_id=card)
                .correction_holds]

    def test_an_ACTIVE_card_with_an_UNCONFESSED_harm_correction_HOLDS_at_correction_until_its_CONFESSION_ends(  # noqa: E501
            self):
        tenant = "00000000-0000-4000-8000-000000005056"
        conn = self._campus(tenant, "term1-active")
        control = self._gate_card(conn, tenant)
        card = self._gate_card(conn, tenant)
        self._correct(conn, tenant, card)
        worker.beat(conn, tenant_id=tenant, sign=self.sign)  # fold, anchor
        correction = self._sealed_correction(conn, tenant, card)

        out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"], {"resolved": 1, "returned": 0,
                                           "held": [{
            "card_id": card, "layer": "correction",
            "detail": f"awaiting_confession {correction}"}]},
            "the gate moved a card over a harm correction nobody confessed")
        self.assertEqual(organ.TheTerminalHolds._base(conn, tenant, card),
                         "active", "the held card left `active`")
        self.assertEqual(self._finalized(conn, tenant, card), 0)
        self.assertEqual(organ.TheTerminalHolds._base(conn, tenant, control),
                         "resolved", "the control did not seal: the hold is "
                         "not the correction's")
        self.assertEqual(self._holds(conn, tenant, card),
                         [(correction, "awaiting_confession", 1)],
                         "the card's own read is clear over its hold")

        self._confess(conn, tenant, card, correction)
        out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"],
                         {"resolved": 1, "returned": 0, "held": []},
                         "a confessed, reached correction still holds — "
                         "a hold that never clears is a deadlock")
        self.assertEqual(organ.TheTerminalHolds._base(conn, tenant, card),
                         "resolved")
        self.assertEqual(self._holds(conn, tenant, card), [])

    def test_a_PENDING_PROOF_card_with_a_LATE_harm_correction_HOLDS_and_SEALS_nothing(  # noqa: E501
            self):
        tenant = "00000000-0000-4000-8000-000000005057"
        conn = self._campus(tenant, "term1-pending")
        control = self._gate_card(conn, tenant, "resolved_pending_proof")
        card = self._gate_card(conn, tenant, "resolved_pending_proof")
        self._correct(conn, tenant, card)
        worker.beat(conn, tenant_id=tenant, sign=self.sign)  # fold, anchor
        correction = self._sealed_correction(conn, tenant, card)

        out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"], {"resolved": 1, "returned": 0,
                                           "held": [{
            "card_id": card, "layer": "correction",
            "detail": f"awaiting_confession {correction}"}]},
            "the gate sealed a pending card's proof over a late harm "
            "correction")
        self.assertEqual(organ.TheTerminalHolds._base(conn, tenant, card),
                         "resolved_pending_proof")
        self.assertEqual(self._finalized(conn, tenant, card), 0)
        self.assertEqual(organ.TheTerminalHolds._base(conn, tenant, control),
                         "resolved")
        self.assertEqual(self._holds(conn, tenant, card),
                         [(correction, "awaiting_confession", 1)])

    def test_an_UNREADABLE_and_an_UNTIED_harm_HOLD_their_cards_at_the_gate_IN_THEIR_OWN_WORDS(  # noqa: E501
            self):
        """Door 5061 A2 (its S11 — the gate dropping `correction_unreadable`
        — survived every witness) and A6 (the log line said `None`): a gate
        card carrying a harm correction the fold QUARANTINED (no human on
        it), and one whose UNTIED confession (no correction id, §11.1 E-d)
        ended with its harmed resident unreached and the last inch open,
        each hold at `correction`; an id-less hold is named by its reason
        alone. A control resolves in the same beat."""
        tenant = "00000000-0000-4000-8000-00000000505a"
        conn = self._campus(tenant, "term1-unreadable-untied")
        control = self._gate_card(conn, tenant)
        unreadable = self._gate_card(conn, tenant)
        untied = self._gate_card(conn, tenant)
        nobody = self._harm_correction()
        del nobody["_actor"]
        self._stage(conn, tenant, unreadable, "correction.issued", nobody)
        self._confession(conn, tenant, untied, reach="failed", tied=False)
        out = worker.beat(conn, tenant_id=tenant, sign=self.sign)  # fold
        self.assertEqual(out["chain"]["quarantined"], 1)
        out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"], {"resolved": 1, "returned": 0,
                                           "held": [
            {"card_id": unreadable, "layer": "correction",
             "detail": "correction_unreadable"},
            {"card_id": untied, "layer": "correction",
             "detail": "last_inch_open"}]})
        self.assertEqual(
            [organ.TheTerminalHolds._base(conn, tenant, c)
             for c in (control, unreadable, untied)],
            ["resolved", "active", "active"])
        self.assertEqual((self._holds(conn, tenant, unreadable),
                          self._holds(conn, tenant, untied)),
                         ([(None, "correction_unreadable", 0)],
                          [(None, "last_inch_open", 1)]))

    @staticmethod
    def _dispositioned(conn, tenant, card):
        with conn.cursor() as cur:
            cur.execute(
                "SELECT (SELECT count(*) FROM spine.events WHERE "
                "tenant_id = %s AND card_id = %s "
                "AND literal = 'report.dispositioned') + (SELECT count(*) "
                "FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'report.dispositioned')",
                (tenant, card, tenant, card))
            return cur.fetchone()[0]

    def test_NOT_OURS_is_REFUSED_over_an_UNCONFESSED_harm_and_the_card_is_UNTOUCHED(  # noqa: E501
            self):
        """Door 5061 A1 (round 2), V1 and V2: the human terminal. A seat's
        "not ours" (`triage/ratify.py::dispose_not_campus`, `early_not_campus`
        → `closed_not_campus`, sealed `report.dispositioned`) closed a card
        over a harm correction nobody confessed. V1: a card reopened from
        `closed_not_campus` with nothing dispatched, a harm correction
        issued, the beat sends it back to `triaged` still holding
        `awaiting_confession`; V2: a card that never left triage. Each act
        is refused while `correction_holds` is non-empty — DRAFT words
        naming the hold, the card untouched, nothing sealed — and a control
        beside them disposes.

        AND THE OTHER DIRECTION (round 4, door 5061's round-3 A1): a cure
        that refused any card carrying any `correction.issued` passed every
        witness. Beside the clean control, a card whose harm correction was
        confessed, ended and its harmed resident reached (CONFESSED), and a
        card carrying a correction that names nobody (NONHARM), are each
        admitted."""
        tenant = "00000000-0000-4000-8000-00000000505b"
        conn = self._campus(tenant, "term1-not-ours")
        v1 = self._turned_away(conn, tenant)
        v2 = organ.TheTerminalHolds._card(conn, tenant, "triaged", "none",
                                          "none")
        control = organ.TheTerminalHolds._card(conn, tenant, "triaged",
                                               "none", "none")
        confessed = organ.TheTerminalHolds._card(conn, tenant, "triaged",
                                                 "none", "none")
        nonharm = organ.TheTerminalHolds._card(conn, tenant, "triaged",
                                               "none", "none")
        with conn.cursor() as cur:  # the slot the confession composes on
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx, status) VALUES (%s,%s,0,'served')",
                        (tenant, confessed))
        worker.beat(conn, tenant_id=tenant, sign=self.sign)  # fold, anchor
        for card, harmed in ((v1, True), (v2, True), (confessed, True),
                             (nonharm, False)):
            with conn.cursor() as cur:
                cur.execute("SELECT event_id::text FROM spine.events WHERE "
                            "tenant_id = %s AND card_id = %s ORDER BY seq "
                            "LIMIT 1", (tenant, card))
                [(event,)] = cur.fetchall()
            self.assertEqual(issue_correction(
                conn, tenant_id=tenant, card_id=card,
                corrects_event_id=event,
                reason="the line we gave sent a resident the wrong way",
                actor_ref="dean-rivera",
                harmed_recipients=([f"rt-{uuid.uuid4().hex[:8]}"] if harmed
                                   else [])), harmed)
        out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"],
                         {"resolved": 0, "returned": 1, "held": []})
        for drive, card in (("V1", v1), ("V2", v2)):
            with self.subTest(drive=drive):
                correction = self._sealed_correction(conn, tenant, card)
                self.assertEqual(
                    organ.TheTerminalHolds._base(conn, tenant, card),
                    "triaged")
                self.assertEqual(self._holds(conn, tenant, card),
                                 [(correction, "awaiting_confession", 1)])
                with self.assertRaises(ValueError,
                                       msg="'not ours' closed a card over a "
                                           "harm correction nobody confessed"
                                       ) as refused:
                    dispose_not_campus(conn, tenant_id=tenant, card_id=card,
                                       actor_ref="dean-rivera",
                                       reason="the city owns that street "
                                              "light")
                self.assertIn("DRAFT, not locked", str(refused.exception))
                self.assertIn("awaiting_confession", str(refused.exception))
                # round 5 (door 5061 r4 A3): the refusal's tail, pinned
                self.assertIn("'Not ours' would close the card over the "
                              "people it names.", str(refused.exception))
                self.assertTrue(str(refused.exception).endswith(
                    "Nothing was written."), str(refused.exception))
                # round 4 (door 5084 A3): AC-7's 20-word bar, per sentence
                self.assertEqual(
                    [n for n in (len(sentence.split()) for sentence in
                                 str(refused.exception).split(". "))
                     if n > 20], [], str(refused.exception))
                self.assertEqual(
                    (organ.TheTerminalHolds._base(conn, tenant, card),
                     self._dispositioned(conn, tenant, card)),
                    ("triaged", 0))
        self._confess(conn, tenant, confessed,
                      self._sealed_correction(conn, tenant, confessed))
        worker.beat(conn, tenant_id=tenant, sign=self.sign)  # its end folds
        for leg, card in (("CONTROL", control), ("CONFESSED", confessed),
                          ("NONHARM", nonharm)):
            with self.subTest(leg=leg):
                self.assertEqual(self._holds(conn, tenant, card), [])
                dispose_not_campus(conn, tenant_id=tenant, card_id=card,
                                   actor_ref="dean-rivera",
                                   reason="the city owns that street light")
                self.assertEqual(
                    (organ.TheTerminalHolds._base(conn, tenant, card),
                     self._dispositioned(conn, tenant, card)),
                    ("closed_not_campus", 1))

    @staticmethod
    def _read(conn, tenant, card):
        """`correction_holds` whole: (the first list, each hold as
        (correction id, reason, people))."""
        first, owed = correction_holds(conn, tenant_id=tenant, card_id=card)
        return first, [(h["correction_event_id"], h["reason"], h["people"])
                       for h in owed]

    def test_every_REOPENED_shape_reads_as_BEFORE_TERM1_and_REOPEN_NOT_SEALED_holds(  # noqa: E501
            self):
        """Door 5060 A5 / door 5061 A5: TERM-1 re-keyed `reopen_not_sealed`,
        the id-less `awaiting_confession` and `since` on the card's base
        (`returns_to_triage` was base-gated already). On a REOPENED card
        each must answer as it did before — the door's seven shapes, R1–R7,
        whose answers it drove equal on `a2eed0dfb` and the tip — and
        `reopen_not_sealed` is asserted here for the first time. A sabotage
        that forces the new `reopen` False reds R2 first."""
        tenant = "00000000-0000-4000-8000-000000005058"
        conn = self._campus(tenant, "term1-reopened")
        r1 = self._turned_away(conn, tenant)  # from closed_not_campus
        r3 = self._turned_away(conn, tenant, prior="resolved",
                               resolve="verified_resolved",
                               protect="protect_complete")
        r4, c4 = self._reopened(conn, tenant)
        r5, c5 = self._reopened(conn, tenant, sealed_before_reopen=True)
        r6, c6 = self._reopened(conn, tenant, reach="failed")
        r7, c7 = self._reopened(conn, tenant, reach=None)
        # R2: the reopen staged, not yet in the chain
        self.assertEqual(self._read(conn, tenant, r3),
                         ([], [(None, "reopen_not_sealed", 0)]))
        worker.beat(conn, tenant_id=tenant, sign=self.sign)  # fold, anchor
        sealed5 = self._sealed_correction(conn, tenant, r5)
        self.assertEqual(
            {name: self._read(conn, tenant, card) for name, card in (
                ("R1", r1), ("R3", r3), ("R4", r4), ("R5", r5), ("R6", r6),
                ("R7", r7))},
            {"R1": ([], [(None, "returns_to_triage", 0)]),
             "R3": ([], [(None, "awaiting_confession", 0)]),
             "R4": ([c4], []),
             "R5": ([c5], [(sealed5, "awaiting_confession", 1)]),
             "R6": ([c6], [(c6, "last_inch_open", 1)]),
             "R7": ([c7], [(c7, "no_last_inch", 1)])})
        out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"],
                         {"resolved": 0, "returned": 2, "held": []})
        self.assertEqual(
            [organ.TheTerminalHolds._base(conn, tenant, c)
             for c in (r1, r3, r4, r5, r6, r7)],
            ["triaged", "reopened_for_correction", "resolved",
             "reopened_for_correction", "reopened_for_correction",
             "reopened_for_correction"])

    def test_a_card_REOPENED_ONCE_and_now_OFF_the_reopen_base_reads_CLEAR_at_the_gate(  # noqa: E501
            self):
        """Door 5061 A3 (its S7, the over-hold): the reopen-only holds key
        on the card's base, never on "was ever reopened". A card reopened
        from `closed_not_campus` with nothing dispatched goes back to triage;
        when it reaches the gate again its read is clear and it resolves.
        Keyed on a `card.reopened` in its past, F1b's id-less
        `awaiting_confession` would hold it at the gate for ever — no
        confession is owed through it. The walk from `triaged` back to the
        gate is written as rows (the organ's own fixture practice)."""
        tenant = "00000000-0000-4000-8000-000000005059"
        conn = self._campus(tenant, "term1-reopened-once")
        card = self._turned_away(conn, tenant)
        worker.beat(conn, tenant_id=tenant, sign=self.sign)  # fold, anchor
        worker.beat(conn, tenant_id=tenant, sign=self.sign,
                    trusted_ca_pem=self.ca)
        self.assertEqual(organ.TheTerminalHolds._base(conn, tenant, card),
                         "triaged")
        with conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base = 'active', "
                        "resolve = 'verified_resolved', "
                        "protect = 'protect_complete' "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (tenant, card))
        self.assertEqual(self._read(conn, tenant, card), ([], []))
        out = worker.beat(conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["terminal"],
                         {"resolved": 1, "returned": 0, "held": []},
                         "a card once reopened is held at the gate by a "
                         "reopen it has left")
        self.assertEqual(organ.TheTerminalHolds._base(conn, tenant, card),
                         "resolved")


class TheCloseLegHoldsOnAHarmCorrection(tv.RideBackWindowsEnd):
    """B1 (door 5060): the terminal organ's OTHER closing move. A card at
    `(active, work_done, protect_complete)` whose newest ride-back ask
    lapsed is closed `closed_unverified` by `close_unverified` — and the
    first cut of TERM-1 read `correction_holds` only over the cards the gate
    selects at `verified_resolved`, so the close leg sealed
    `verification.unobtainable` over a harm correction nobody confessed.

    The apparatus is `RideBackWindowsEnd`'s (its campus, walk, beat and
    lapsed-ask fixture), borrowed by inheritance; its witnesses and
    `RideBack`'s are bound to `None` here, so only this class's own test
    runs, on this class's own database (the inherited `setUpClass`)."""

    locals().update(dict.fromkeys(
        name for name in dir(tv.RideBackWindowsEnd)
        if name.startswith("test_")))

    def test_a_LAPSED_ask_card_with_an_UNCONFESSED_harm_correction_is_HELD_never_CLOSED(  # noqa: E501
            self):
        [harmed, control] = self._walk("c1", "c2")
        card = harmed["card"]
        self._silent(harmed)
        self._silent(control)
        [(approved,)] = self._q(
            "SELECT event_id::text FROM spine.events WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'notice.approved'", tv.T, card)
        [(notice,)] = self._q("SELECT notice_id::text FROM spine.notices "
                              "WHERE tenant_id = %s AND card_id = %s",
                              tv.T, card)
        self.assertTrue(issue_correction(
            self.conn, tenant_id=tv.T, card_id=card,
            corrects_event_id=approved,
            reason="the notice sent the resident to a closed door",
            actor_ref=tv.HANDLE, harmed_recipients=["rb-c1"],
            corrects_notice_id=notice))
        out = self._beat()  # the LAPSE pass ends both asks; the fold seals
        self.assertEqual(out["errors"], {}, out)
        [(correction,)] = self._q(
            "SELECT event_id::text FROM spine.events WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'correction.issued'", tv.T, card)
        self._answer_clocks([card, control["card"]])
        out = self._beat(proof=True)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(self._tuple(card),
                         ("active", "work_done", "protect_complete"),
                         "the close leg closed a card over a harm "
                         "correction nobody confessed")
        self.assertEqual(self._unobtainable(card), [])
        self.assertEqual(out["terminal"]["held"], [{
            "card_id": card, "layer": "correction",
            "detail": f"awaiting_confession {correction}"}])
        self.assertEqual(self._tuple(control["card"]), self.CLOSED,
                         "the control did not close: the hold is not the "
                         "correction's")
        self.assertEqual(out["terminal"].get("closed"), 1, out["terminal"])


class TheSeatAnswersEveryHold(tv.RideBack):
    """ROUND 6 (ruling 265, item 42 decided by the hand): no card holds at
    the terminal with no one able to act. Every correction hold word gets a
    named human performer at the console, a seat's act with a reason,
    sealed, clearing that hold and only that hold; and a harm correction
    must name the notice its confession answers (the fourth shape).

    The apparatus is `RideBack`'s (its campus, its signed-in seat
    `dean-rivera`, its test client), borrowed by inheritance with its
    witnesses bound to `None`; the cards are the organ's own fixtures, on
    this class's own database."""

    locals().update(dict.fromkeys(
        name for name in dir(tv.RideBack) if name.startswith("test_")))

    def _fold(self):
        sign, _ca, _path = self._authority()
        out = worker.beat(self.conn, tenant_id=tv.T, sign=sign)
        self.assertEqual(out["errors"], {}, out)

    def _gate(self):
        """A card at the terminal gate with its one slot served."""
        card = organ.TheTerminalHolds._card(self.conn, tv.T)
        self._q("INSERT INTO spine.audiences (tenant_id, card_id, "
                "audience_idx, status) VALUES (%s,%s,0,'served')", tv.T, card)
        return card

    def test_a_HARM_correction_naming_NO_notice_is_REFUSED_at_the_route_BY_NAME(  # noqa: E501
            self):
        """The fourth shape (door 5084 A5; item 42's addendum, option (1)):
        a harm correction staged naming no corrected notice held its card
        as `awaiting_confession`, and its confession is refused for naming
        none. The route now refuses the staging, by the field's name, and
        stages nothing; a correction naming nobody needs no notice."""
        card = self._gate()
        self._fold()
        [(event,)] = self._q("SELECT event_id::text FROM spine.events WHERE "
                             "tenant_id = %s AND card_id = %s", tv.T, card)
        staged = ("SELECT count(*) FROM spine.event_staging WHERE "
                  "tenant_id = %s AND card_id = %s "
                  "AND literal = 'correction.issued'")
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/corrections", json={
            "reason": "the line we gave sent a resident the wrong way",
            "corrects_event_id": event, "harmed_recipients": ["rb-c1"]})
        self.assertEqual(r.status_code, 422, r.text)
        self.assertIn("corrects_notice_id", r.text)
        self.assertEqual(self._q(staged, tv.T, card)[0][0], 0,
                         "a refused harm correction was staged")
        r = self.client.post(f"/api/console/cards/{card}/corrections", json={
            "reason": "a typo in the building name",
            "corrects_event_id": event})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._q(staged, tv.T, card)[0][0], 1)

    # ── the last inch, opened by a seat for the words nothing tasked ──────
    def _sealed_harm(self, card, members):
        """A harm correction naming `members`, staged in issue_correction's
        payload shape and folded; returns its sealed id."""
        [(event,)] = self._q("SELECT event_id::text FROM spine.events WHERE "
                             "tenant_id = %s AND card_id = %s ORDER BY seq "
                             "LIMIT 1", tv.T, card)
        organ.TheTerminalHolds._stage(self.conn, tv.T, card,
                                      "correction.issued", {
            "corrects_event_id": event,
            "reason": "the line we gave sent residents the wrong way",
            "harmed_recipients": members,
            "_actor": {"type": "human", "ref": tv.HANDLE}})
        self._fold()
        [(correction,)] = self._q(
            "SELECT event_id::text FROM spine.events WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'correction.issued'", tv.T, card)
        return correction

    def _ended_confession(self, card, correction, row=None, snapshot=True):
        """The confession of `correction`, ended by a named human: its
        approval binds the harmed resident's sealed set (or, with
        `snapshot=False`, no set at all), and its one delivery row is `row`
        ((state, detail)) or absent. Returns (notice, member)."""
        member, artifact = None, "{}"
        if snapshot:
            member, snap = organ.TheTerminalHolds._harmed(self.conn, tv.T,
                                                          card)
            artifact = json.dumps({"snapshot_id": snap})
        [(approval,)] = self._q(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
            "reason, rendering_hash, artifact) VALUES (%s,%s,%s,"
            "'we were wrong','\\x00'::bytea,%s::jsonb) "
            "RETURNING approval_id::text", tv.T, card, tv.HANDLE, artifact)
        [(notice,)] = self._q(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "state, owner_ref, approval_id, expiry, harm_correction, "
            "correction_event_id) VALUES (%s,%s,0,'notice_resolved',"
            "'facilities-day',%s,now() + interval '2 days',true,%s) "
            "RETURNING notice_id::text", tv.T, card, approval, correction)
        if row is not None and member is not None:
            self._q("INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, state, detail) "
                    "VALUES (%s,%s,%s,'sms',%s,%s)", tv.T, notice, member,
                    *row)
        organ.TheTerminalHolds._stage(self.conn, tv.T, card,
                                      "notice.resolved", {
            "notice_id": notice, "actor_ref": tv.HANDLE,
            "reason": "the residents were told", "held_rows_withdrawn": 0,
            "_actor": {"type": "human", "ref": tv.HANDLE}})
        self._fold()
        return notice, member

    def _holds(self, card):
        _first, owed = correction_holds(self.conn, tenant_id=tv.T,
                                        card_id=card)
        return [(h["correction_event_id"], h["reason"], h["people"])
                for h in owed]

    def _opening_seal(self, card):
        """The one `restore_reach.opened` the act staged on `card`."""
        [(payload,)] = self._q(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'restore_reach.opened'",
            tv.T, card)
        return payload

    def test_a_SEAT_opens_the_LAST_INCH_for_each_word_sealed_OPENED_ON_REQUEST_and_the_card_CLOSES(  # noqa: E501
            self):
        """Ruling 273 (2026-10-13): a task a named seat opened carries the
        fourth reason word, `opened_on_request` (0129) — the one word true
        of people the machine never tasked. For `never_sent` (the row
        withdrawn unsent at the end), `no_last_inch` (no delivery row) and a
        tied `reach_unreadable` (the harmed set unreadable; the correction
        names the people), the act opens one task per person, sealed
        `restore_reach.opened` with that word, the seat's name and reason,
        the hold word, and `derived_reason` — what the reach derivation
        finds true of the person's deliveries, None for all three here. The
        escalations read shows the word; the seat walks the task; the hold
        clears and the card closes.

        (Round 8 re-pin of round 7's `test_the_LAST_INCH_act_REFUSES_every_
        person_no_RULED_reason_is_true_of_and_the_HOLD_stands`, which
        asserted 409 with the sentence that waited on his word, no task, no
        seal, the hold standing and every card `active`.)"""
        cards = {}
        for word in ("never_sent", "no_last_inch", "reach_unreadable"):
            card = self._gate()
            self._fold()
            harmed = [f"rt-{uuid.uuid4().hex[:8]}"]
            correction = self._sealed_harm(card, harmed)
            notice, _member = self._ended_confession(
                card, correction,
                row=(("endpoint_suppressed",
                      "withdrawn at the notice's end: never sent")
                     if word == "never_sent" else None),
                snapshot=word != "reach_unreadable")
            cards[word] = (card, correction, notice)
        self._sign_in()
        for word, (card, correction, notice) in cards.items():
            with self.subTest(word=word):
                self.assertEqual(self._holds(card), [(correction, word, 1)])
                r = self.client.post(
                    f"/api/console/notices/{notice}/last-inch/{word}",
                    json={"reason": "I will walk to them at the hall desk"})
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(r.json()["opened"], 1, r.text)
                self.assertEqual(self._q(
                    "SELECT reason FROM spine.restore_reach_tasks WHERE "
                    "tenant_id = %s AND notice_id = %s", tv.T, notice),
                    [("opened_on_request",)])
                seal = self._opening_seal(card)
                self.assertEqual(
                    {k: seal.get(k) for k in ("reason", "derived_reason",
                                              "derivation", "hold",
                                              "requested_by")},
                    {"reason": "opened_on_request", "derived_reason": None,
                     "derivation": "derived", "hold": word,
                     "requested_by": tv.HANDLE})
                self.assertEqual(self._holds(card),
                                 [(correction, "last_inch_open", 1)])
                tasks = [t for t in self.client.get(
                    "/api/console/escalations").json()["escalations"]
                    if t["notice_id"] == notice]
                self.assertEqual([t["reason"] for t in tasks],
                                 ["opened_on_request"])
                r = self.client.post(
                    f"/api/console/escalations/{tasks[0]['task_id']}/resolve",
                    json={"reason": "told in person at the hall desk"})
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(self._holds(card), [])
        _sign, ca, _path = self._authority()
        out = worker.beat(self.conn, tenant_id=tv.T, sign=_sign,
                          trusted_ca_pem=ca)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(
            {w: self._tuple(c)[0] for w, (c, _x, _n) in cards.items()},
            dict.fromkeys(cards, "resolved"),
            "a card whose every hold was answered did not close")

    def test_the_LAST_INCH_act_records_the_DERIVED_reason_beside_OPENED_ON_REQUEST(  # noqa: E501
            self):
        """A `never_sent` person who also carries a suppression that leaves
        them OWED (`opted_out`, `restore_reach.py`'s
        `_OBLIGATION_SURVIVES`), written after the last sweep: the task the
        seat opens carries `opened_on_request` (ruling 273: the reason for a
        task opened on request), and the seal records what the reach
        derivation finds true of the person's deliveries,
        `derived_reason: endpoint_suppressed`; walked, the card closes.

        (Round 8 re-pin of round 7's `test_the_LAST_INCH_act_opens_under_
        the_RULED_reason_TRUE_of_the_person_and_the_card_CLOSES`, which
        asserted the task's reason `endpoint_suppressed`.)"""
        card = self._gate()
        self._fold()
        correction = self._sealed_harm(card, [f"rt-{uuid.uuid4().hex[:8]}"])
        notice, member = self._ended_confession(
            card, correction, row=("endpoint_suppressed",
                                   "withdrawn at the notice's end: never sent"))
        self._q("INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, state, detail) VALUES "
                "(%s,%s,%s,'email','endpoint_suppressed','opted_out')",
                tv.T, notice, member)
        self.assertEqual(self._holds(card), [(correction, "never_sent", 1)])
        self._sign_in()
        r = self.client.post(
            f"/api/console/notices/{notice}/last-inch/never_sent",
            json={"reason": "I will walk to them at the hall desk"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["opened"], 1, r.text)
        self.assertEqual(self._q(
            "SELECT reason FROM spine.restore_reach_tasks WHERE "
            "tenant_id = %s AND notice_id = %s", tv.T, notice),
            [("opened_on_request",)])
        self.assertEqual(self._opening_seal(card)["derived_reason"],
                         "endpoint_suppressed")
        self.assertEqual(self._opening_seal(card).get("derivation"),
                         "derived")
        self.assertEqual(self._holds(card), [(correction, "last_inch_open", 1)])
        [task] = [t for t in self.client.get(
            "/api/console/escalations").json()["escalations"]
            if t["notice_id"] == notice]
        r = self.client.post(
            f"/api/console/escalations/{task['task_id']}/resolve",
            json={"reason": "told in person at the hall desk"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._holds(card), [])
        _sign, ca, _path = self._authority()
        out = worker.beat(self.conn, tenant_id=tv.T, sign=_sign,
                          trusted_ca_pem=ca)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(self._tuple(card)[0], "resolved")

    def test_the_LAST_INCH_act_seals_a_REFUSED_derivation_as_REFUSED_not_as_no_reason(  # noqa: E501
            self):
        """Round 9 (doors 5060 r7 A1, 5061 r7 A4): `derived_reason: null`
        said two things — none of 0094's three is true, and the reach
        derivation REFUSED to say. A `never_sent` person who also carries a
        delivery on a channel with no ratified timeout (`voice`) makes
        `derive_unreached` refuse; the task still opens under
        `opened_on_request`, and its seal now says `derivation: "refused"`
        beside `derived_reason: null` (the no-reason shape says
        `"derived"`, in the witness above).

        The `voice` row is seated AFTER the last sweep, as door 5060's A6
        warns: before a fold it makes the campus sweep raise. It shares
        this class's database, so a cleanup gives the person a delivered
        row, which every later sweep reads as reached and skips."""
        card = self._gate()
        self._fold()
        correction = self._sealed_harm(card, [f"rt-{uuid.uuid4().hex[:8]}"])
        notice, member = self._ended_confession(
            card, correction, row=("endpoint_suppressed",
                                   "withdrawn at the notice's end: never sent"))
        self.addCleanup(
            self._q, "INSERT INTO spine.delivery_projections (tenant_id, "
            "notice_id, recipient_ref, channel, state) VALUES "
            "(%s,%s,%s,'email','carrier_delivered')", tv.T, notice, member)
        self._q("INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, state) VALUES "
                "(%s,%s,%s,'voice','failed')", tv.T, notice, member)
        self.assertEqual(self._holds(card), [(correction, "never_sent", 1)])
        self._sign_in()
        r = self.client.post(
            f"/api/console/notices/{notice}/last-inch/never_sent",
            json={"reason": "I will walk to them at the hall desk"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["opened"], 1, r.text)
        seal = self._opening_seal(card)
        self.assertEqual(
            {k: seal.get(k) for k in ("reason", "derived_reason",
                                      "derivation")},
            {"reason": "opened_on_request", "derived_reason": None,
             "derivation": "refused"})

    def test_a_person_who_REVOKED_their_declaration_holds_NOTHING_and_is_never_TASKED(  # noqa: E501
            self):
        """Round 7 — the hand's decision under ruling 259's class 2 (the
        most protective default; door 5084 r4 B1): a harmed person whose
        every delivery row is their own `declaration_revoked` removed
        themselves from the obligation set (0054 makes it irreversible;
        `restore_reach.py`: chasing them back is the act it exists to
        prevent). They held the card as `no_last_inch`, and the last-inch
        act tasked them. Now they hold nothing, the act opens nothing for
        them, and the card closes."""
        card = self._gate()
        self._fold()
        correction = self._sealed_harm(card, ["rt-revoked"])
        notice, _member = self._ended_confession(
            card, correction, row=("endpoint_suppressed",
                                   "declaration_revoked"))
        self.assertEqual(self._holds(card), [])
        self._sign_in()
        r = self.client.post(
            f"/api/console/notices/{notice}/last-inch/no_last_inch",
            json={"reason": "I will walk to them at the hall desk"})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.restore_reach_tasks WHERE "
            "tenant_id = %s AND notice_id = %s", tv.T, notice)[0][0], 0)
        _sign, ca, _path = self._authority()
        out = worker.beat(self.conn, tenant_id=tv.T, sign=_sign,
                          trusted_ca_pem=ca)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(self._tuple(card)[0], "resolved")

    # ── a correction nothing could confess, re-issued by a seat ───────────
    def _guidance_notice(self, card):
        """The notice whose guidance the correction corrects: approved,
        ended, on slot 0."""
        [(approval,)] = self._q(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
            "reason, rendering_hash, artifact) VALUES (%s,%s,%s,"
            "'the east wing must be told','\\x00'::bytea,'{}'::jsonb) "
            "RETURNING approval_id::text", tv.T, card, tv.HANDLE)
        [(notice,)] = self._q(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "state, owner_ref, approval_id, expiry) VALUES (%s,%s,0,"
            "'notice_resolved','facilities-day',%s,"
            "now() + interval '2 days') RETURNING notice_id::text",
            tv.T, card, approval)
        return notice

    def test_a_SEAT_reissues_a_correction_nothing_could_confess_and_the_card_CLOSES(  # noqa: E501
            self):
        """`correction_unreadable` (a sealed correction whose harmed field
        is not a list, or one the fold QUARANTINED) and the fourth shape (a
        sealed harm correction naming no notice, `awaiting_confession` with
        no exit) could never be confessed: nothing could clear them. A seat
        now re-issues the correction readably, naming its notice, through
        the corrections route with `answers_correction_event_id` or
        `answers_quarantine_id`; the sealed answer clears that hold and only
        that hold, and the new correction holds as `awaiting_confession`
        until its own confession ends. Then the card closes."""
        cards = {}
        for shape in ("sealed_unreadable", "quarantined", "no_notice"):
            card = self._gate()
            self._fold()
            notice = self._guidance_notice(card)
            [(event,)] = self._q(
                "SELECT event_id::text FROM spine.events WHERE tenant_id = %s "
                "AND card_id = %s ORDER BY seq LIMIT 1", tv.T, card)
            payload = {"corrects_event_id": event,
                       "reason": "the line we gave sent residents astray",
                       "harmed_recipients": (
                           "rt-not-a-list" if shape == "sealed_unreadable"
                           else [f"rt-{uuid.uuid4().hex[:8]}"]),
                       "_actor": {"type": "human", "ref": tv.HANDLE}}
            if shape == "quarantined":
                del payload["_actor"]  # the fold quarantines it
            organ.TheTerminalHolds._stage(self.conn, tv.T, card,
                                          "correction.issued", payload)
            self._fold()
            sealed = self._q(
                "SELECT event_id::text FROM spine.events WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'correction.issued'",
                tv.T, card)
            quarantined = self._q(
                "SELECT quarantine_id::text FROM spine.staging_quarantine "
                "WHERE tenant_id = %s AND staging_row->>'card_id' = %s",
                tv.T, card)
            cards[shape] = (card, notice, event,
                            sealed[0][0] if sealed else None,
                            quarantined[0][0] if quarantined else None,
                            payload["harmed_recipients"])
        self._sign_in()
        for shape, (card, notice, event, sealed, quarantine,
                    named) in cards.items():
            with self.subTest(shape=shape):
                self.assertEqual(self._holds(card), [{
                    "sealed_unreadable": (sealed, "correction_unreadable", 0),
                    "quarantined": (None, "correction_unreadable", 0),
                    "no_notice": (sealed, "awaiting_confession", 1),
                }[shape]])
                answers = ({"answers_quarantine_id": quarantine}
                           if shape == "quarantined"
                           else {"answers_correction_event_id": sealed})
                r = self.client.post(
                    f"/api/console/cards/{card}/corrections", json={
                        "reason": "re-issued so its confession can run",
                        "corrects_event_id": event,
                        "corrects_notice_id": notice,
                        # round 7 (door 5061 r6 B1): a re-issue answers the
                        # people the record names — every one of them,
                        # where its list is readable; a list that is not a
                        # list cannot be compared, so the seat names anew
                        "harmed_recipients": (
                            named if isinstance(named, list)
                            else [f"rt-{uuid.uuid4().hex[:8]}"]),
                        **answers})
                self.assertEqual(r.status_code, 200, r.text)
                self._fold()
                [answer] = [e for (e,) in self._q(
                    "SELECT event_id::text FROM spine.events WHERE "
                    "tenant_id = %s AND card_id = %s "
                    "AND literal = 'correction.issued' ORDER BY seq",
                    tv.T, card) if e != sealed]
                self.assertEqual(self._holds(card),
                                 [(answer, "awaiting_confession", 1)],
                                 "the answered hold still stands, or the "
                                 "answer holds as something other than a "
                                 "correction awaiting its confession")
                if sealed is not None:
                    # round 8: until the re-issue's OWN confession ends,
                    # AC15-1 still counts the record it answers unconfessed
                    [(end,)] = self._q(
                        "SELECT max(seq) + 1 FROM spine.events WHERE "
                        "tenant_id = %s AND card_id = %s", tv.T, card)
                    with self.conn.cursor() as cur:
                        self.assertIn(sealed, ac15.harm_unconfessed_before(
                            cur, tv.T, card, end))
                self._ended_confession(card, answer,
                                       row=("gateway_accepted", None))
                self.assertEqual(self._holds(card), [])
        _sign, ca, _path = self._authority()
        out = worker.beat(self.conn, tenant_id=tv.T, sign=_sign,
                          trusted_ca_pem=ca)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(
            {s: self._tuple(c[0])[0] for s, c in cards.items()},
            dict.fromkeys(cards, "resolved"),
            "a card whose every hold was answered did not close")
        # round 8 (door 5060 r6 A1): AC15-1's `no lost obligation` asks the
        # same record the same question and must agree — a card closed
        # through a re-issue naming the record's people lost no obligation
        for shape, c in cards.items():
            with self.subTest(ac15=shape), self.conn.cursor() as cur:
                for (seq,) in self._q(
                        "SELECT seq FROM spine.events WHERE tenant_id = %s "
                        "AND card_id = %s AND literal = ANY(%s)", tv.T, c[0],
                        list(ac15.TERMINAL_SEALS)):
                    self.assertEqual(
                        ac15.harm_unconfessed_before(cur, tv.T, c[0], seq),
                        [], "AC15-1 counts a re-issue's closure as lost")

    def _legacy(self, card, named, quarantine=False, notice=None):
        """A legacy harm correction naming `named` and no notice (or, with
        `notice`, naming it — a correction whose confession CAN run), sealed
        or, with `quarantine`, quarantined by the fold (no `_actor`).
        Returns (the event it corrects, the sealed id or the quarantine
        id)."""
        [(event,)] = self._q("SELECT event_id::text FROM spine.events WHERE "
                             "tenant_id = %s AND card_id = %s ORDER BY seq "
                             "LIMIT 1", tv.T, card)
        payload = {"corrects_event_id": event,
                   "reason": "the line we gave sent residents astray",
                   "harmed_recipients": named,
                   "_actor": {"type": "human", "ref": tv.HANDLE}}
        if notice is not None:
            payload["corrects_notice_id"] = notice
        if quarantine:
            del payload["_actor"]
        organ.TheTerminalHolds._stage(self.conn, tv.T, card,
                                      "correction.issued", payload)
        self._fold()
        if quarantine:
            [(target,)] = self._q(
                "SELECT quarantine_id::text FROM spine.staging_quarantine "
                "WHERE tenant_id = %s AND staging_row->>'card_id' = %s",
                tv.T, card)
        else:
            [(target,)] = self._q(
                "SELECT event_id::text FROM spine.events WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'correction.issued'",
                tv.T, card)
        return event, target

    def test_a_reissue_must_NAME_every_person_the_record_names(self):
        """Door 5061 r6 B1: a re-issue naming other people released the
        answered record's hold, and the card closed over the two people the
        record named, neither confessed to nor reached. Where the answered
        record's list is readable — a notice-less sealed list, a quarantined
        row's staged list — a re-issue that does not cover it is refused
        409 by count, nothing is staged and the hold stands. (The hand's
        reading: a re-issue that narrows the record's people is not a lawful
        correction in Phase 1; a lawful narrowing is a later unit.)"""
        named = ["rt-named-a", "rt-named-b"]
        self._sign_in()
        for shape in ("sealed", "quarantined"):
            with self.subTest(shape=shape):
                card = self._gate()
                self._fold()
                notice = self._guidance_notice(card)
                event, target = self._legacy(card, named,
                                             quarantine=shape == "quarantined")
                before = self._holds(card)
                answers = ({"answers_quarantine_id": target}
                           if shape == "quarantined"
                           else {"answers_correction_event_id": target})
                r = self.client.post(
                    f"/api/console/cards/{card}/corrections", json={
                        "reason": "re-issued so its confession can run",
                        "corrects_event_id": event,
                        "corrects_notice_id": notice,
                        "harmed_recipients": ["rt-named-a",
                                              "rt-someone-else"],
                        **answers})
                self.assertEqual(r.status_code, 409, r.text)
                self.assertIn("a re-issue answers the people the record "
                              "names: 1 of them is not named",
                              r.json()["detail"])
                self.assertNotIn("rt-named", r.json()["detail"])
                self.assertEqual(self._q(
                    "SELECT count(*) FROM spine.event_staging WHERE "
                    "tenant_id = %s AND card_id = %s "
                    "AND literal = 'correction.issued' AND NOT folded",
                    tv.T, card)[0][0], 0)
                self._fold()
                self.assertEqual(self._holds(card), before)

    def test_a_MACHINE_row_carrying_answers_releases_NOTHING(self):
        """Door 5061 r6 A1: the read trusted any sealed `answers` key — a
        `correction.issued` naming nobody, sealed under a machine actor,
        released an unconfessed harm correction's hold. The read now asks
        the answering row to be a human's harm correction naming its notice
        and covering the people. Four rows, each failing one of those, and
        each releases nothing: the hold stands.

        (The first shape was written red first; the other three were added
        after the cure, one per clause of `_answered_by_a_seat`, and each
        is red by deleting its clause — reported, not claimed red first.
        Round 8, door 5060 r6 A1: each doctored row's own confession now
        ends, and AC15-1's `harm_unconfessed_before` must still count the
        record unconfessed — the same five clauses, the same refusals.)"""
        human = {"type": "human", "ref": tv.HANDLE}
        machine = {"type": "system_job", "ref": "notify.doctor"}
        listed, unlisted = ["rt-named-a"], "rt-not-a-list"
        shapes = {  # (the answered list, actor, the answer's list, notice,
            #           whether the answered record names ITS notice)
            "machine_naming_nobody": (listed, machine, [], True, False),
            "machine_otherwise_lawful": (listed, machine, listed, True,
                                         False),
            # over a list that cannot be compared, only the non-empty
            # clause stands between a nobody-naming row and the release
            "human_naming_nobody": (unlisted, human, [], True, False),
            "human_naming_no_notice": (listed, human, listed, False, False),
            "human_naming_other_people": (listed, human, ["rt-someone-else"],
                                          True, False),
            # round 9 (door 5060 r7 A3): a lawful-looking answer to a record
            # whose OWN confession can run — the product refuses to write it
            # (`_answers`, 409) and to release it (UNCONFESSABLE)
            "human_answering_a_confessable_record": (listed, human, listed,
                                                     True, True),
        }
        for shape, (answered, actor, named, with_notice,
                    confessable) in shapes.items():
            with self.subTest(shape=shape):
                card = self._gate()
                self._fold()
                notice = self._guidance_notice(card)
                event, target = self._legacy(
                    card, answered, notice=notice if confessable else None)
                before = self._holds(card)
                payload = {
                    "corrects_event_id": event,
                    "reason": "a doctored answer", "harmed_recipients": named,
                    "answers": {"hold": "awaiting_confession",
                                "correction_event_id": target},
                    "_actor": actor}
                if with_notice:
                    payload["corrects_notice_id"] = notice
                organ.TheTerminalHolds._stage(self.conn, tv.T, card,
                                              "correction.issued", payload)
                self._fold()
                # round 8: the doctored row's OWN confession ends too, so
                # the only thing that keeps it from answering is the clause
                # the shape fails — in the read and in AC15-1 alike
                [(doctored,)] = self._q(
                    "SELECT event_id::text FROM spine.events WHERE "
                    "tenant_id = %s AND card_id = %s AND literal = "
                    "'correction.issued' AND event_id::text <> %s",
                    tv.T, card, target)
                self._ended_confession(card, doctored,
                                       row=("gateway_accepted", None))
                # the answered record's own hold stands (a doctored row that
                # names people holds its card on its own account besides)
                self.assertEqual([h for h in self._holds(card)
                                  if h[0] == target], before)
                [(end,)] = self._q("SELECT max(seq) + 1 FROM spine.events "
                                   "WHERE tenant_id = %s AND card_id = %s",
                                   tv.T, card)
                with self.conn.cursor() as cur:
                    self.assertIn(target, ac15.harm_unconfessed_before(
                        cur, tv.T, card, end),
                        "AC15-1 lets a doctored answer confess the record")

    def test_a_reissue_cannot_ANSWER_a_correction_whose_confession_CAN_run(
            self):
        """The bypass direction: a re-issue must never stand in for a
        confession that can run. A sealed harm correction NAMING its notice
        is confessable, so a re-issue answering it is refused 409 in the
        act's words, nothing is staged, and the hold stands."""
        card = self._gate()
        self._fold()
        notice = self._guidance_notice(card)
        [(event,)] = self._q("SELECT event_id::text FROM spine.events WHERE "
                             "tenant_id = %s AND card_id = %s ORDER BY seq "
                             "LIMIT 1", tv.T, card)
        organ.TheTerminalHolds._stage(self.conn, tv.T, card,
                                      "correction.issued", {
            "corrects_event_id": event, "corrects_notice_id": notice,
            "reason": "the line we gave sent residents astray",
            "harmed_recipients": [f"rt-{uuid.uuid4().hex[:8]}"],
            "_actor": {"type": "human", "ref": tv.HANDLE}})
        self._fold()
        [(sealed,)] = self._q(
            "SELECT event_id::text FROM spine.events WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'correction.issued'", tv.T, card)
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/corrections", json={
            "reason": "re-issued so its confession can run",
            "corrects_event_id": event, "corrects_notice_id": notice,
            "harmed_recipients": [f"rt-{uuid.uuid4().hex[:8]}"],
            "answers_correction_event_id": sealed})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("answered by its confession", r.json()["detail"])
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'correction.issued' "
            "AND NOT folded", tv.T, card)[0][0], 0)
        self.assertEqual(self._holds(card),
                         [(sealed, "awaiting_confession", 1)])


if __name__ == "__main__":
    unittest.main()
