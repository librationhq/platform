"""ARC 4a OF THE BACK HALF — OPERATOR ATTESTATION, the verification FLOOR
and the loop's first true ending (`work_done → verified_resolved`).

Until this arc no production code staged any `verification.*` literal and
nothing invoked `resolve_verified` (derived by grep over `packages/` and
`web/src` at `65d40a4`): a card whose work was finished stood at
`('active', 'work_done')` forever. `packages/spine/verification.py::
attest_verification` is the first caller, and this file holds what the
act must be true of — §5.4's own words and the founder's ratified map
(D-058, 2026-07-28; `db/migrations/0005_releases.sql`):

  1. THE EDGE IS REAL — a card at `('active','work_done')` reaches
     `('active','verified_resolved')` by a named operator's attestation,
     sealing `verification.class_selected` then `verification.confirmed`
     (the model's own REFINEMENT) in ONE transaction, and both fold clean
     into the chain as the HUMAN's act. RED on the tree before this arc:
     `_attest` below imports at CALL time so the tree with no act answers
     this witness with a sentence rather than an ImportError at collection;
  2. THE REASON CODES ARE DATA, NEVER A PYTHON SET — a code outside the six
     `verification_params` rows is refused, and the refusal names the six
     it read. "An operator cannot choose attestation solely because the
     ride-back window is inconvenient" (the founder-lane's anti-gaming
     list): no such code exists, so it cannot be chosen;
  3. PAPERWORK ALONE NEVER MINTS `verified_resolved` — blank or invisible
     evidence is refused (`reasons.py`'s predicate), and a CMMS `closed`
     driven through its real production path (arc 3's `record_poll`)
     stops at `work_done` with no `verification.*` seal until THIS act;
  4. `unknown` CANNOT INHERIT A CLASS — the map has no row for it (D-058:
     "a named human selects a supported plan before verification can
     begin"), and a card with no leaf it can ATTRIBUTE is refused the same
     way rather than guessed at. ~~a card with NO ratification on its
     chain~~ — AMENDED for F-010 (A): the newest ratification's leaf wins;
     only with none on the chain does the newest routing seal's stand in,
     as the machine's, and only when that seal names the run that chose
     it; a leafless ratification is refused, never skipped; and `ai_runs`
     is never read;
  5. A WEAKENING IS RECORDED OR REFUSED — attesting a leaf the map verifies
     by `reporter_ride_back` or `affected_sample` is a downgrade to the
     floor class; D-058 records a class override's old/new/actor/reason/
     evidence, so the act demands the operator's typed override reason and
     seals the five fields, or refuses. A leaf the map already attests
     takes no override, and an override reason offered there is refused
     as a record of a change that did not happen;
  6. THE TUPLE IS THE GUARD — any card not at `('active','work_done')` is
     refused in the store's own sentence shape and nothing is written;
  7. AN IN-FLIGHT NOTICE DOES NOT BLOCK THIS EDGE — §5.9 places that hold
     on `closed_unverified` ("an in-flight notice blocks closed_unverified")
     and on the base move `resolve_pending_proof`; the resolve track's own
     edge reads base and resolve alone (`statespec/model.py`, the
     `resolve_verified` guard), so a card owing its people a notice's honest
     end still gets its work verified, and the card waits at the base;
  8. THE ROUTE — `POST /api/console/cards/{id}/attest-verification` — sits
     behind `require_operator` like every act on the router, seals the
     SESSION's human and nobody the body could name, answers the flat 404
     for a card this seat cannot see, 422 for a body carrying anything
     else or an invisible line, and 409 in the store's own sentence;
  9. (the re-door's H4) the EARLY tuple guard has its own witness — an
     off-tuple card with NO ratification receives the tuple sentence, not
     the leaf read's, so deleting the guard reddens here even though the
     CAS belt speaks the same shape for a card that reaches it;
 10. (the re-door's A) a blank or invisible `actor_ref` is refused AT THE
     STORE — the route cannot produce one, but the store is public.

**2026-09-25, ruling 99's deletion batch; corrected 2026-09-26:** property
7's witness (`test_an_IN_FLIGHT_notice_does_NOT_block_the_resolve_edge`)
was deleted and the deletion stands, but not as "nothing caught". Door
4571's one-hunk σ O10 (`verification.py`: a live notice refuses the resolve
edge) reddens it, and E* journey 2 refuses O10 as well — its attest after
the work order closes answers 409, not 200
(`test_journey_2_operator_accepts`). It is DELETE naming journey 2; this
file no longer holds a witness of property 7.

The campus is the 0001 seed (`db_util.TENANT`) because witness 3 walks the
REAL road — ratify → route → assign → acknowledge → draft → poll — and the
route resolves on the seeded graph exactly as `test_workorder.py` does.
"""
import json
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.assign.store import acknowledge, assign_card  # noqa: E402
from packages.spine.notify.correction import (  # noqa: E402
    reopen_for_correction)
from packages.spine.route.apply import (  # noqa: E402
    _actor, commit_action, override, route_card)
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.ratify import (  # noqa: E402
    dispose_not_campus, ratify)
from packages.spine.understand.runs import record_step  # noqa: E402
from packages.spine.understand.taxonomy import load_release  # noqa: E402
from packages.spine.workorder.contract import Created, PollResult  # noqa: E402
from packages.spine.workorder.store import (  # noqa: E402
    OwnStore, draft_work_order, record_poll)
from packages.spine.proof import export as proof_export  # noqa: E402
from packages.spine.worker import _ratified_claims  # noqa: E402

T = db_util.TENANT
NOW = datetime(2026, 8, 4, 4, 0, tzinfo=timezone.utc)
HANDLE = "dean-rivera"
#: The seeded sandbox password (migration 0092, documented there in the open).
PW = "meridian-sandbox"
#: One of the six ratified codes, spelled here only to CALL the act with;
#: the closed set itself is asserted from the table, never from this file.
A_CODE = "effect_requires_instrumented_or_regulated_test"
#: A door-made ASCII marker (fictional), sent as a code nobody ratified; no
#: 6-character piece of it may come back in the refusal (door 4472 A2).
MARK = "u2hRq7Zx4477Wp"
EVIDENCE = ("regulated functional test 2026-09-02 09:40 by the fire-systems "
            "maintainer (record FS-4471); panel back on monitoring, witnessed "
            "by campus safety")
#: The typed reason a WEAKENING to the floor needs (witness 5), for the
#: witnesses below whose machine leaf the map verifies by a person.
WEAKENING = ("nobody the mapped class would ask can be reached this term; "
             "the day seat confirmed the repair by hand")


def _attest(**kw):
    """The act, imported at CALL time. On the tree before this arc there is
    no `packages.spine.verification`; importing it at module scope would
    make this whole file an ImportError at collection and every other
    witness here would vanish with it. Here, the absence is the finding
    the first witness names."""
    try:
        from packages.spine.verification import attest_verification
    except ImportError:
        raise AssertionError(
            "this tree has no attestation act: a card at ('active', "
            "'work_done') cannot reach verified_resolved — `resolve_verified` "
            "has no production caller") from None
    return attest_verification(**kw)


class Attestation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._seed_db()

    @classmethod
    def _seed_db(cls):
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        # A FIXED signing secret (the test_console_approve.py protocol).
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
            # The seat, minted 0092's own way, plus the duty seat witness 3
            # assigns to (VALIDATE-AT-ASSIGN, 0122).
            for handle, name in ((HANDLE, "Dean Rivera"),
                                 ("seat-locksmith-day", "seat-locksmith-day")):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s,%s,%s,"
                    "crypt(%s,gen_salt('bf'))) ON CONFLICT DO NOTHING",
                    (T, handle, name, PW))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    # ── fixtures ─────────────────────────────────────────────────────────
    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else None

    def _card(self, *, base="active", resolve="work_done",
              leaf="condition.security_hardware"):
        """A card standing where the act expects it, carrying the leaf a
        named human ratified — on the chain, where `worker.py::
        _ratified_claims` reads it. `leaf=None` stages no ratification."""
        card = str(self._q(
            "INSERT INTO spine.cards (tenant_id, base, resolve) VALUES "
            "(%s,%s,%s) RETURNING card_id", T, base, resolve)[0][0])
        if leaf is not None:
            self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s,%s,'claim.ratified',%s)",
                    T, card, json.dumps({
                        "issue_class": leaf, "entities": ["asset-x"],
                        "urgency": "routine", "safety_adjacent": False,
                        "ratification_reason": "the fixture's own",
                        "_actor": {"type": "human", "ref": HANDLE}}))
        return card

    def _tracks(self, card):
        return self._q("SELECT base, resolve, protect FROM spine.cards "
                       "WHERE tenant_id=%s AND card_id=%s", T, card)[0]

    def _staged(self, card):
        return self._q("SELECT literal, payload FROM spine.event_staging "
                       "WHERE tenant_id=%s AND card_id=%s "
                       "ORDER BY created_at, staging_seq", T, card)

    def _verification_seals(self, card):
        return [lit for lit, _ in self._staged(card)
                if lit.startswith("verification.")]

    def _reason_codes(self):
        return [r[0] for r in self._q(
            "SELECT key FROM spine.verification_params WHERE release_id="
            "'verification-map/v0' AND kind='reason' ORDER BY key")]

    def _sign_in(self):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": HANDLE, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _post(self, card, **body):
        return self.client.post(
            f"/api/console/cards/{card}/attest-verification", json=body)

    def _refused(self, card, message, *, actor_ref=HANDLE, **kw):
        """Drive the act, hold the refusal, and hold that NOTHING moved —
        the tuple and the chain both exactly as they were."""
        before = self._tracks(card), self._staged(card)
        with self.assertRaises(ValueError, msg=message) as caught:
            _attest(conn=self.conn, tenant_id=T, card_id=card,
                    actor_ref=actor_ref, **kw)
        self.assertEqual((self._tracks(card), self._staged(card)), before,
                         "a refused attestation still wrote something")
        return str(caught.exception)

    def _triaged_card(self):
        """A card standing exactly where the WALK leaves it: `triaged`,
        with its report, and NO ratification anywhere on its chain. This
        is the machine road's own card — the one F-010 was opened over,
        and the one nothing built could move until it was ruled."""
        card = str(self._q(
            "INSERT INTO spine.cards (tenant_id, base) VALUES "
            "(%s,'triaged') RETURNING card_id", T)[0][0])
        self._q("INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "shield_level, content_text, provenance, intake_priority) "
                "VALUES (%s, %s, 'member_web', 'mallory.witness@example.edu', "
                "'unverified', 'default', 'the west door will not open', "
                "'{}', 'normal')", T, card)
        return card

    def _walk_to_work_done(self, card, *, expect_no_claims=True):
        """Arcs 1–3's REAL road from an owned card to ('active',
        'work_done') — the same calls witness 2 makes, hoisted because
        three machine-path witnesses now walk it."""
        aid = assign_card(self.conn, tenant_id=T, card_id=card,
                          assignee_ref="seat-locksmith-day",
                          assigned_by="dispatch.rivera",
                          ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        acknowledge(self.conn, tenant_id=T, card_id=card,
                    assignment_id=aid,
                    now=NOW + timedelta(minutes=4))
        wo, out = draft_work_order(self.conn, tenant_id=T, card_id=card,
                                   port=OwnStore(self.conn, T))
        self.assertIsInstance(out, Created)
        for status in ("in_progress", "closed"):
            record_poll(self.conn, tenant_id=T, wo_id=wo,
                        result=PollResult(their_ref=out.their_ref,
                                          status=status))
        self.assertEqual(self._tracks(card)[:2], ("active", "work_done"))
        if expect_no_claims:
            self.assertEqual(
                [lit for lit, _ in self._staged(card)
                 if lit.startswith("claim.")], [],
                "this road was supposed to carry NO ratification — a "
                "claim seal here would make every machine witness below "
                "vacuous, because the ratified read would answer them "
                "all. The precedence witness is the one case that WANTS "
                "a ratification and says so with expect_no_claims=False")

    def _stage(self, card, literal, payload):
        """A row written DIRECTLY into staging: a shape no built act
        writes, which the read must still answer truthfully."""
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,%s,%s)",
                T, card, literal, json.dumps(payload))

    def _class_selected(self, card):
        """The one `verification.class_selected` payload on this card."""
        seals = [pl for lit, pl in self._staged(card)
                 if lit == "verification.class_selected"]
        self.assertEqual(len(seals), 1, "expected exactly one class seal")
        return seals[0]

    # ── 1 · THE EDGE IS REAL ─────────────────────────────────────────────
    def test_a_card_at_WORK_DONE_reaches_VERIFIED_RESOLVED_by_attestation(
            self):
        """The first card in this tree to reach `verified_resolved`. On a
        leaf the map already verifies by attestation (`condition.security_
        hardware`, one of the six), a named operator's attestation with a
        ratified reason code and typed evidence seals the class selection
        and the confirmation together, and the tuple moves."""
        card = self._card()
        out = _attest(conn=self.conn, tenant_id=T, card_id=card,
                      actor_ref=HANDLE, reason_code=A_CODE, evidence=EVIDENCE)
        self.assertEqual(self._tracks(card),
                         ("active", "verified_resolved", "none"),
                         "the work was attested and the resolve axis did "
                         "not move — §5.4's floor class mints nothing")
        self.assertEqual(out["resolve"], "verified_resolved")
        self.assertEqual(out["attested_by"], HANDLE)
        seals = self._staged(card)
        self.assertEqual([lit for lit, _ in seals],
                         ["claim.ratified", "verification.class_selected",
                          "verification.confirmed"],
                         "the two ratified words, in the order the act "
                         "makes them true — the class chosen, then the "
                         "edge's own confirmation from REFINEMENT")
        selected, confirmed = seals[1][1], seals[2][1]
        self.assertEqual(selected["class"], "operator_attestation")
        self.assertEqual(selected["leaf"], "condition.security_hardware")
        self.assertEqual(selected["reason_code"], A_CODE)
        self.assertEqual(selected["evidence"], EVIDENCE)
        self.assertEqual(selected["actor"], HANDLE)
        self.assertNotIn("override", selected,
                         "the map's own class was taken; nothing was "
                         "overridden, so no override may be recorded")
        self.assertEqual(confirmed["class"], "operator_attestation")
        self.assertEqual(confirmed["reason_code"], A_CODE)
        for payload in (selected, confirmed):
            self.assertEqual(payload["_actor"],
                             {"type": "human", "ref": HANDLE})
        # …and the chain: both words fold as the HUMAN's act, nothing
        # quarantined (the M5a corpse — a seal that folds dirty leaves the
        # act with no permanent record).
        fold_staging(self.conn, tenant_id=T)
        self.assertEqual(
            self._q("SELECT reason FROM spine.staging_quarantine WHERE "
                    "tenant_id=%s AND reconciled_at IS NULL", T), [],
            "an attestation's seal QUARANTINED at the fold")
        self.assertEqual(
            self._q("SELECT literal, actor_type, actor_ref FROM spine.events "
                    "WHERE tenant_id=%s AND card_id=%s AND literal LIKE "
                    "'verification.%%' ORDER BY seq", T, card),
            [("verification.class_selected", "human", HANDLE),
             ("verification.confirmed", "human", HANDLE)])

    # ── 8 · THE ROUTE ────────────────────────────────────────────────────
    def test_the_ROUTE_seals_the_SESSIONS_human_and_refuses_like_its_siblings(
            self):
        card = self._card()
        self.client.cookies.clear()
        r = self._post(card, reason_code=A_CODE, evidence=EVIDENCE)
        self.assertEqual(r.status_code, 401, r.text)
        self.assertEqual(self._tracks(card)[1], "work_done",
                         "a cookieless caller moved a card")
        self._sign_in()
        # a body naming the attestor, or anything beyond the act's facts
        r = self._post(card, reason_code=A_CODE, evidence=EVIDENCE,
                       actor="somebody-else")
        self.assertEqual(r.status_code, 422, r.text)
        # an invisible line: the reason predicate the whole console shares
        r = self._post(card, reason_code=A_CODE, evidence="​")
        self.assertEqual(r.status_code, 422, r.text)
        self.assertEqual(self._verification_seals(card), [])
        # a card this seat cannot see: the flat miss, naming nothing
        r = self._post(str(uuid.uuid4()), reason_code=A_CODE,
                       evidence=EVIDENCE)
        self.assertEqual(r.status_code, 404, r.text)
        self.assertIn("does not say which", r.json()["detail"])
        # the act, in the SESSION's name
        r = self._post(card, reason_code=A_CODE, evidence=EVIDENCE)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json(), {"card_id": card,
                                    "resolve": "verified_resolved",
                                    "class": "operator_attestation",
                                    "attested_by": HANDLE})
        self.assertEqual(self._tracks(card)[1], "verified_resolved")
        self.assertEqual(self._staged(card)[-1][1]["_actor"],
                         {"type": "human", "ref": HANDLE})
        # a second attestation: the card has left work_done → 409 in the
        # store's own sentence
        r = self._post(card, reason_code=A_CODE, evidence=EVIDENCE)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("('active', 'verified_resolved')", r.json()["detail"])

    # ── 2 · THE REASON CODES ARE DATA ────────────────────────────────────
    def test_a_reason_code_OUTSIDE_the_ratified_six_is_REFUSED(self):
        codes = self._reason_codes()
        self.assertEqual(len(codes), 6, "0005 seats six attestation reason "
                                        "codes; the table disagrees")
        card = self._card()
        for bogus in ("ride_back_window_inconvenient", "", "attestation_lawful"):
            with self.subTest(code=bogus):
                text = self._refused(
                    card, "a code outside the ratified set was accepted",
                    reason_code=bogus, evidence=EVIDENCE)
                self.assertIn("ratified attestation reason codes", text)
                for code in codes:
                    self.assertIn(code, text,
                                  "the refusal must name the closed set "
                                  "it read, so the operator sees what a "
                                  "lawful attestation may say")
        # …and the set is READ, not remembered: a seventh `reason` row seated
        # under the release (INSERT is the one write law 8 permits) is
        # accepted by the act with no code change. A Python literal of the
        # six would refuse it — which is the sabotage this leg exists for.
        self._q("INSERT INTO spine.verification_params (release_id, kind, "
                "key, value) VALUES ('verification-map/v0','reason',"
                "'seventh_code_seated_by_this_witness','attestation_lawful')")
        _attest(conn=self.conn, tenant_id=T, card_id=card, actor_ref=HANDLE,
                reason_code="seventh_code_seated_by_this_witness",
                evidence=EVIDENCE)
        self.assertEqual(self._tracks(card)[1], "verified_resolved",
                         "the reason codes are a Python set, not the "
                         "release's rows")

    def test_an_UNKNOWN_code_is_refused_naming_the_SET_never_the_callers_word(
            self):
        """Door 4472 A2: the 409 quoted the caller's code back. It names the
        closed set it read and nothing the caller sent, and the card still
        takes a lawful code afterwards."""
        card = self._card()
        self._sign_in()
        r = self._post(card, reason_code=MARK, evidence=EVIDENCE)
        self.assertEqual(r.status_code, 409, r.text)
        pieces = {MARK[i:i + 6] for i in range(len(MARK) - 5)}
        self.assertEqual(sorted(p for p in pieces if p in r.text), [],
                         "the refusal quoted the caller's code back")
        for code in self._reason_codes():
            self.assertIn(code, r.json()["detail"])
        self.assertEqual(self._verification_seals(card), [])
        r = self._post(card, reason_code=A_CODE, evidence=EVIDENCE)
        self.assertEqual(r.status_code, 200, r.text)

    # ── 3 · PAPERWORK ALONE NEVER MINTS ──────────────────────────────────
    def test_BLANK_or_INVISIBLE_evidence_is_REFUSED(self):
        card = self._card()
        for blank in ("", "   ", "​", "﻿"):
            with self.subTest(evidence=repr(blank)):
                text = self._refused(card, "evidence-free attestation",
                                     reason_code=A_CODE, evidence=blank)
                self.assertIn("evidence", text)

    def test_a_BLANK_actor_is_REFUSED_at_the_store(self):
        """The route cannot produce a blank handle (`require_operator`
        witnesses it), but the store is a public function any caller can
        reach (the re-door's A): finished work vouched for by nobody is
        refused in the store's own sentence, nothing sealed."""
        card = self._card()
        for blank in ("", "   ", "\u200b"):
            with self.subTest(actor=repr(blank)):
                text = self._refused(card, "an unnamed attestation passed",
                                     actor_ref=blank, reason_code=A_CODE,
                                     evidence=EVIDENCE)
                self.assertIn("carries the human's name", text)

    def test_a_CMMS_closed_ALONE_stops_at_work_done_and_the_act_FINISHES_it(
            self):
        """The whole road, on the seeded campus: a named human ratifies,
        the graph routes, a dispatcher assigns, the owner acknowledges,
        the work order crosses, their record reports `in_progress` then
        `closed`. Arc 3 walked the card to `work_done` and the founder's
        map says that is where paperwork ends. Then the act."""
        card = str(self._q(
            "INSERT INTO spine.cards (tenant_id, base) VALUES "
            "(%s,'triage_review') RETURNING card_id", T)[0][0])
        self._q("INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "shield_level, content_text, provenance, intake_priority) "
                "VALUES (%s, %s, 'member_web', 'mallory.witness@example.edu', "
                "'unverified', 'default', 'the west door will not open', "
                "'{}', 'normal')", T, card)
        ratify(self.conn, tenant_id=T, card_id=card,
               issue_class="access.entrance",
               entity_ref="asset-opener-aspen-w", urgency="urgent",
               safety_adjacent=False, actor_ref=HANDLE,
               reason="the opener is the report's whole subject")
        route_card(self.conn, tenant_id=T, card_id=card,
                   issue_class="access.entrance",
                   entities=["asset-opener-aspen-w"], urgency="urgent",
                   calendar_window="business_hours", now=NOW)
        self.assertEqual(self._tracks(card)[:2], ("active", "owner_assigned"))
        aid = assign_card(self.conn, tenant_id=T, card_id=card,
                          assignee_ref="seat-locksmith-day",
                          assigned_by="dispatch.rivera",
                          ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        acknowledge(self.conn, tenant_id=T, card_id=card,
                    assignment_id=aid,
                    now=NOW + timedelta(minutes=4))
        wo, out = draft_work_order(self.conn, tenant_id=T, card_id=card,
                                   port=OwnStore(self.conn, T))
        self.assertIsInstance(out, Created)
        record_poll(self.conn, tenant_id=T, wo_id=wo,
                    result=PollResult(their_ref=out.their_ref,
                                      status="in_progress"))
        record_poll(self.conn, tenant_id=T, wo_id=wo,
                    result=PollResult(their_ref=out.their_ref,
                                      status="closed"))
        self.assertEqual(self._tracks(card)[:2], ("active", "work_done"),
                         "arc 3's edge: their closed is work_done")
        self.assertEqual(self._verification_seals(card), [],
                         "a CMMS closed staged a verification word — "
                         "paperwork minted what only a class may")
        # access.entrance is a ride-back leaf: attesting it is a WEAKENING
        # and needs the override reason (witness 5 holds the refusal).
        _attest(conn=self.conn, tenant_id=T, card_id=card, actor_ref=HANDLE,
                reason_code="reporter_declined_and_no_sample_population",
                evidence="opener cycled 20x powered and manual, route "
                         "walked step-free end to end by the day seat",
                override_reason="the reporter asked not to be contacted "
                                "again and the entrance serves no other "
                                "affected person the estimate names")
        self.assertEqual(self._tracks(card)[:2],
                         ("active", "verified_resolved"))
        self.assertEqual([lit for lit, _ in self._staged(card)][-3:],
                         ["workorder.closed", "verification.class_selected",
                          "verification.confirmed"])

    # ── 4 · UNKNOWN CANNOT INHERIT ───────────────────────────────────────
    def test_UNKNOWN_cannot_inherit_a_class_and_neither_can_a_card_with_NO_LEAF(
            self):
        text = self._refused(self._card(leaf="unknown"),
                             "`unknown` was handed a verification class",
                             reason_code=A_CODE, evidence=EVIDENCE)
        self.assertIn("unknown", text)
        self.assertIn("cannot inherit", text)
        text = self._refused(self._card(leaf=None),
                             "a card with NO leaf anywhere was attested",
                             reason_code=A_CODE, evidence=EVIDENCE)
        # ~~"no ratified issue class"~~ — AMENDED for F-010 (A): a card
        # with no ratification is no longer refused on that ground alone,
        # so the old substring would pass on a build that had simply
        # failed to look at the routing seal. The pin is TIGHTER, not
        # looser: the sentence must name BOTH absences and must name the
        # remedy as the founder's.
        self.assertIn("neither a ratified issue class nor a routed one",
                      text)
        self.assertIn("THE REMEDY IS THE FOUNDER'S", text)
        self.assertIn("backfill", text)

    # ── 5 · A WEAKENING IS RECORDED OR REFUSED ───────────────────────────
    def test_a_WEAKENING_to_the_floor_records_its_five_fields_or_is_REFUSED(
            self):
        for leaf, mapped in (("access.entrance", "reporter_ride_back"),
                             ("utility.thermal", "affected_sample")):
            with self.subTest(leaf=leaf):
                card = self._card(leaf=leaf)
                for missing in (None, "", "​"):
                    text = self._refused(
                        card, "a weakening with no recorded reason passed",
                        reason_code="affected_people_unreachable",
                        evidence=EVIDENCE, override_reason=missing)
                    self.assertIn("WEAKENING", text)
                    self.assertIn(mapped, text)
                _attest(conn=self.conn, tenant_id=T, card_id=card,
                        actor_ref=HANDLE,
                        reason_code="affected_people_unreachable",
                        evidence=EVIDENCE,
                        override_reason="the three residents named are "
                                        "away for the term; the RA "
                                        "confirmed the heat by hand")
                self.assertEqual(self._tracks(card)[1], "verified_resolved")
                selected = self._staged(card)[1][1]
                self.assertEqual(selected["override"], {
                    "old": mapped, "new": "operator_attestation",
                    "actor": HANDLE,
                    "reason": "the three residents named are away for the "
                              "term; the RA confirmed the heat by hand",
                    "evidence": EVIDENCE})
        # the map already attests this leaf: nothing to override, and a
        # reason recorded against no change is refused as a false record
        text = self._refused(self._card(), "an override was recorded "
                             "where the map's class was taken as-is",
                             reason_code=A_CODE, evidence=EVIDENCE,
                             override_reason="belt and braces")
        self.assertIn("no class to override", text)

    # ── 6 · THE TUPLE IS THE GUARD ───────────────────────────────────────
    def test_a_card_NOT_at_work_done_is_REFUSED_in_the_stores_own_sentence(
            self):
        for base, resolve in (("active", "in_progress"),
                              ("active", "verified_resolved"),
                              ("triaged", "none"),
                              ("closed_unverified", "closed_unverified")):
            with self.subTest(tuple=(base, resolve)):
                text = self._refused(
                    self._card(base=base, resolve=resolve),
                    "an attestation moved a card whose work is not done",
                    reason_code=A_CODE, evidence=EVIDENCE)
                self.assertIn("expected the card in ('active', 'work_done') "
                              f"and found ({base!r}, {resolve!r})", text)
        # THE EARLY GUARD'S OWN WITNESS (the re-door's H4): an off-tuple
        # card with NO ratification on its chain still receives the TUPLE
        # sentence. Delete the early guard and the leaf read answers first
        # — ~~"no ratified issue class"~~ "neither a ratified issue class
        # nor a routed one" since F-010 (A) — for a card whose real defect
        # is that its work is not done; the CAS belt one beat later speaks
        # the tuple's shape only for a card that gets that far.
        text = self._refused(
            self._card(base="active", resolve="in_progress", leaf=None),
            "an off-tuple unratified card was not refused on its tuple",
            reason_code=A_CODE, evidence=EVIDENCE)
        self.assertIn("expected the card in ('active', 'work_done') and "
                      "found ('active', 'in_progress')", text)

    # ── 7 · AN IN-FLIGHT NOTICE DOES NOT BLOCK THIS EDGE ─────────────────
    # ── 8 · F-010 (A) · ROUTING SEALS THE LEAF ───────────────────────────
    def test_a_MACHINE_ROUTED_card_attests_on_the_leaf_it_was_ROUTED_ON(
            self):
        """**THE STUCK CARD, MOVING — F-010 (A), the founder's ruling of
        2026-09-02.** This is the exact card the fork was opened over,
        driven on the REAL road and carrying NO `claim.*` seal: inserted
        at `triaged` as the walk leaves it, routed by `route_card` on
        U2's leaf, then assigned, acknowledged, work-ordered and polled
        closed. On the tree before this arc it sat at ('active',
        'work_done') forever — `attest_verification` refused it for want
        of a ratified class and `ratify` refused it for being `active`,
        so nothing built could move it.

        It moves now because the routing seal carries the leaf it routed
        on, and the record says a MACHINE chose it. `access.entrance` is
        mapped `reporter_ride_back`, so this also drives door E: a
        machine-selected leaf takes the SAME weakening rule a ratified
        one does — no widening, no exemption for being the machine's."""
        card = self._triaged_card()
        run = str(uuid.uuid4())
        route_card(self.conn, tenant_id=T, card_id=card,
                   issue_class="access.entrance",
                   entities=["asset-opener-aspen-w"], urgency="urgent",
                   calendar_window="business_hours", now=NOW,
                   issue_class_run=run)
        self.assertEqual(self._tracks(card)[:2], ("active", "owner_assigned"))
        routed = [pl for lit, pl in self._staged(card)
                  if lit == "route.resolved"]
        self.assertEqual(len(routed), 1)
        self.assertEqual(routed[0]["issue_class"], "access.entrance",
                         "routing did not seal the leaf it routed on")
        self.assertEqual(routed[0]["issue_class_run"], run,
                         "routing did not seal the run that chose the "
                         "leaf — his ruling 22 of the same day: the seal "
                         "carries the run's reference so a backfill is "
                         "provable")
        self._walk_to_work_done(card)
        _attest(conn=self.conn, tenant_id=T, card_id=card, actor_ref=HANDLE,
                reason_code=A_CODE, evidence=EVIDENCE,
                override_reason="the reporter asked not to be contacted "
                                "again and the entrance serves no other "
                                "affected person the estimate names")
        self.assertEqual(self._tracks(card)[:2],
                         ("active", "verified_resolved"))
        seal = self._class_selected(card)
        self.assertEqual(seal["leaf"], "access.entrance")
        self.assertEqual(seal["leaf_source"], "machine",
                         "the class was chosen by the machine and the "
                         "record must say so — that attribution IS the "
                         "ruling's price for letting it stand")
        self.assertEqual(seal["override"]["old"], "reporter_ride_back",
                         "a machine-selected leaf must take the same "
                         "WEAKENING record a ratified one takes")

    def test_a_RATIFICATION_ALWAYS_WINS_over_a_ROUTED_leaf_BOTH_ORDERS(self):
        """**A RATIFICATION ALWAYS WINS** — the ruling's last clause, and
        the one this act must never get backwards. The human's leaf is
        mapped to the FLOOR and the machine's to `reporter_ride_back`, so
        an inverted precedence does not merely seal the wrong word: it
        raises, demanding an override reason for a weakening nobody
        asked for. Both orders in time are driven, because "newest wins"
        is the rule INSIDE the ratifications, never between a human and
        the machine.

        `routed_first` stages its ratification directly: no built act can
        ratify an `active` card (§5.9 admits `triage_review`/`triaged`),
        and this witness is about the READ's order, not the writer's."""
        human, machine = "condition.security_hardware", "access.entrance"
        for order in ("ratified_first", "routed_first"):
            with self.subTest(order=order):
                card = str(self._q(
                    "INSERT INTO spine.cards (tenant_id, base) VALUES "
                    "(%s,'triage_review') RETURNING card_id", T)[0][0])
                self._q(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, reporter_ref, verification_tier, "
                    "shield_level, content_text, provenance, "
                    "intake_priority) VALUES (%s, %s, 'member_web', "
                    "'mallory.witness@example.edu', 'unverified', "
                    "'default', 'the west door will not open', '{}', "
                    "'normal')", T, card)
                if order == "ratified_first":
                    ratify(self.conn, tenant_id=T, card_id=card,
                           issue_class=human,
                           entity_ref="asset-opener-aspen-w",
                           urgency="urgent", safety_adjacent=False,
                           actor_ref=HANDLE,
                           reason="the opener is the report's whole subject")
                else:
                    self._q("UPDATE spine.cards SET base='triaged' WHERE "
                            "tenant_id=%s AND card_id=%s", T, card)
                route_card(self.conn, tenant_id=T, card_id=card,
                           issue_class=machine,
                           entities=["asset-opener-aspen-w"],
                           urgency="urgent",
                           calendar_window="business_hours", now=NOW,
                           issue_class_run=str(uuid.uuid4()))
                self._walk_to_work_done(card, expect_no_claims=False)
                if order == "routed_first":
                    self._q(
                        "INSERT INTO spine.event_staging (tenant_id, "
                        "card_id, literal, payload) VALUES "
                        "(%s,%s,'claim.ratified',%s)", T, card,
                        json.dumps({
                            "issue_class": human, "entities": ["asset-x"],
                            "urgency": "routine", "safety_adjacent": False,
                            "ratification_reason": "the human's own word, "
                                                   "recorded after routing",
                            "_actor": {"type": "human", "ref": HANDLE}}))
                _attest(conn=self.conn, tenant_id=T, card_id=card,
                        actor_ref=HANDLE, reason_code=A_CODE,
                        evidence=EVIDENCE)
                seal = self._class_selected(card)
                self.assertEqual(seal["leaf"], human,
                                 "the machine's leaf outranked a human's")
                self.assertEqual(seal["leaf_source"], "ratified")

    def test_a_PRE_ARC_routing_seal_carries_NO_leaf_and_is_still_REFUSED(
            self):
        """**THE RESIDUE HE RULED, UNBUILT ON PURPOSE (ruling 22 of
        2026-09-02).** A card routed BEFORE this arc has a
        `route.resolved` with no `issue_class`; its leaf survives only in
        `ai_runs`, and this act does not read that table. The refusal
        names the gap and names the remedy as the founder's — neither a
        backfill nor a human door is built now.

        The seal is written here EXACTLY as HEAD wrote it, by taking the
        payload the live act produces and deleting the two keys this arc
        added — so this witness cannot drift from the shape it models.

        **AND THE LEAF IS IN `ai_runs`, as on a real pre-arc card** (item
        1's door, A4): the card's own U2 run, sealed through the real
        writer, names a leaf the map verifies at the FLOOR — so an act
        that read `ai_runs` would attest this card outright, no override
        owed, and the refusal below cannot pass on an empty table."""
        live = self._triaged_card()
        route_card(self.conn, tenant_id=T, card_id=live,
                   issue_class="access.entrance",
                   entities=["asset-opener-aspen-w"], urgency="urgent",
                   calendar_window="business_hours", now=NOW,
                   issue_class_run=str(uuid.uuid4()))
        pre_arc = [pl for lit, pl in self._staged(live)
                   if lit == "route.resolved"][0]
        pre_arc.pop("issue_class")
        pre_arc.pop("issue_class_run")
        card = self._card(leaf=None)
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,'route.resolved',%s)",
                T, card, json.dumps(pre_arc))
        record_step(self.conn, tenant_id=T, card_id=card, step="u2",
                    model_id="stub-model", model_version="v0",
                    prompt="prompt for u2", input_refs=["report:stub"],
                    source_refs=["report:stub"],
                    response={"leaf": "condition.security_hardware",
                              "rationale": "because", "confidence": 0.9},
                    leaves=load_release(self.conn, "issue-taxonomy/v0"))
        self.assertEqual(
            self._q("SELECT output->>'leaf' FROM spine.ai_runs WHERE "
                    "tenant_id=%s AND card_id=%s AND step='u2'", T, card),
            [("condition.security_hardware",)],
            "the u2 run this witness stands on was not sealed with its leaf")
        text = self._refused(card, "a card routed before the seal existed "
                                   "was attested on a guess",
                             reason_code=A_CODE, evidence=EVIDENCE)
        self.assertIn("neither a ratified issue class nor a routed one",
                      text)
        self.assertIn("THE REMEDY IS THE FOUNDER'S", text)
        self.assertIn("backfill", text)
        self.assertIn("ai_runs", text,
                      "the refusal must name where the leaf actually is")

    def test_an_EXCEPTED_then_OVERRIDDEN_card_reads_the_EXCEPTION_leaf(self):
        """**THE HAZARD `override` CREATES, DRIVEN ON THE REAL ROAD.**
        `manual_route` refines to `route.resolved` — the SAME literal a
        routing success seals — and it seals no leaf, because an operator
        naming an OWNER has not named a CLASS. So this card's NEWEST
        routing seal is leafless and stands in front of the
        `route.exception` that holds the leaf the machine routed on.

        An act that selected the newest row of the two routing literals
        would find that leafless payload and refuse a card whose leaf is
        one row behind it. Selecting on the KEY is what makes this pass.
        `condition.security_hardware` maps to the floor, so no override
        reason is owed and the refusal this witness would raise on a
        regression is unambiguous."""
        card = self._triaged_card()
        run = str(uuid.uuid4())
        out = route_card(self.conn, tenant_id=T, card_id=card,
                         issue_class="condition.security_hardware",
                         entities=["asset-opener-aspen-w"], urgency="urgent",
                         calendar_window="business_hours", now=NOW,
                         issue_class_run=run)
        self.assertNotIsInstance(out, Assignment)
        self.assertEqual(self._tracks(card)[0], "routing_exception")
        override(self.conn, tenant_id=T, card_id=card,
                 owner_ref="seat-locksmith-day", actor_ref=HANDLE,
                 reason="placed by hand after the machine excepted")
        seals = [(lit, pl.get("issue_class"))
                 for lit, pl in self._staged(card)
                 if lit.startswith("route.")]
        self.assertEqual(
            seals, [("route.exception", "condition.security_hardware"),
                    ("route.resolved", None)],
            "the hazard this witness exists for is not present: the "
            "override must seal a NEWER route.resolved carrying no leaf")
        self._walk_to_work_done(card)
        _attest(conn=self.conn, tenant_id=T, card_id=card, actor_ref=HANDLE,
                reason_code=A_CODE, evidence=EVIDENCE)
        seal = self._class_selected(card)
        self.assertEqual(seal["leaf"], "condition.security_hardware",
                         "the leaf came from the override's leafless seal "
                         "or from nowhere — it lives on the exception")
        self.assertEqual(seal["leaf_source"], "machine")

    # ── F-010 (A) · item 1's door, 2026-09-24: A2, A5, A6 ───────────────
    def test_a_LEAFLESS_ratification_is_REFUSED_never_SKIPPED(self):
        """**A RATIFICATION ROW, NOT A RATIFICATION LEAF, STOPS THE
        FALLBACK** (item 1's door, A2). `ratify` refuses an issue class
        with no visible character, so only a direct write makes the row
        below, and the read must not read past it. Skipping it hands the
        class to the machine's routed leaf (shape i), or, which is the
        fix an `IS NOT NULL` on the ratification read would have made, to
        an older human leaf the newest act superseded (shape ii). So a
        leafless ratification does NOT win (its null is never attested)
        and DOES stop the fallback: the card is refused, in a sentence
        that does not claim it was routed before the seal existed.

        The exact row: `claim.reratified` in the shape `ratify` gives a
        second act (a null `supersedes_seq` is its answer when the
        predecessor is staged, unfolded), with its leaf a JSON null. Shape
        (ii) stages that predecessor; shape (i), the door's, does not —

            claim.reratified {"issue_class": null,
                              "entities": ["asset-opener-aspen-w"],
                              "urgency": "urgent", "safety_adjacent": false,
                              "ratification_reason": "…",
                              "_actor": {"type": "human", "ref": HANDLE},
                              "supersedes_seq": null}

        Each shape is attempted the way its regression would SUCCEED:
        (i) WITH the override reason the machine's ride-back leaf needs,
        (ii) WITHOUT one, which the older floor leaf does not need."""
        leafless = {"issue_class": None,
                    "entities": ["asset-opener-aspen-w"], "urgency": "urgent",
                    "safety_adjacent": False,
                    "ratification_reason": "the fixture's own, no leaf named",
                    "_actor": {"type": "human", "ref": HANDLE},
                    "supersedes_seq": None}
        for shape in ("i", "ii"):
            with self.subTest(shape=shape):
                card = self._triaged_card()
                route_card(self.conn, tenant_id=T, card_id=card,
                           issue_class="access.entrance",
                           entities=["asset-opener-aspen-w"],
                           urgency="urgent",
                           calendar_window="business_hours", now=NOW,
                           issue_class_run=str(uuid.uuid4()))
                self._walk_to_work_done(card)
                if shape == "ii":
                    self._stage(card, "claim.ratified", {
                        "issue_class": "condition.security_hardware",
                        "entities": ["asset-opener-aspen-w"],
                        "urgency": "urgent", "safety_adjacent": False,
                        "ratification_reason": "the first act, superseded",
                        "_actor": {"type": "human", "ref": HANDLE}})
                self._stage(card, "claim.reratified", leafless)
                kw = {"override_reason": WEAKENING} if shape == "i" else {}
                text = self._refused(
                    card, "a leafless ratification was read past",
                    reason_code=A_CODE, evidence=EVIDENCE, **kw)
                self.assertIn("newest ratification names no issue class",
                              text)
                self.assertNotIn(
                    "routed before routing sealed", text,
                    "the refusal says this card was routed before the "
                    "seal existed, and its routed leaf is on the chain")

    def test_a_ROUTED_leaf_whose_seal_names_NO_RUN_is_REFUSED_not_MACHINE(
            self):
        """**`"machine"` IS READ OFF THE SEAL** (item 1's door, A5). This is
        the legacy shape, `route_card` handed no run exactly as `worker.py::
        _route_ratified` calls it, on a card that carries NO ratification.
        The seal names a leaf and `issue_class_run: null`, so nothing on
        the record says who chose the class. The act used to infer
        `machine` from the missing ratification and would have attested
        this card. It is attempted WITH the override reason its ride-back
        leaf needs, so that inference would succeed here. MR above is the
        other half: a run present IS `machine`."""
        card = self._triaged_card()
        route_card(self.conn, tenant_id=T, card_id=card,
                   issue_class="access.entrance",
                   entities=["asset-opener-aspen-w"], urgency="urgent",
                   calendar_window="business_hours", now=NOW)
        self.assertEqual(
            [(pl["issue_class"], pl["issue_class_run"])
             for lit, pl in self._staged(card) if lit == "route.resolved"],
            [("access.entrance", None)])
        self._walk_to_work_done(card)
        text = self._refused(
            card, "a routed leaf no seal attributes was attested as the "
                  "machine's", reason_code=A_CODE, evidence=EVIDENCE,
            override_reason=WEAKENING)
        self.assertIn("but no `ai_runs` row that chose it", text)

    def test_an_ELEVATED_refusal_then_OVERRIDE_attests_on_the_REFUSED_leaf(
            self):
        """**THE ELEVATED ROAD, END TO END** (item 1's door, A6 i). The
        machine refuses to hand an elevated card to its resolved chain
        (W6-3, 0038) and seals, beside the presumed scope, the leaf it
        refused ON. A named human places the card, the work is done, and
        the attestation reads the refusal's leaf as the machine's. None of
        the shielded refusal's scope rides into either verification seal:
        the attestation copies the leaf and nothing else."""
        card = self._triaged_card()
        # one ELEVATED report beside the default one: a card's shield is
        # `bool_or` over all its reports (`_card_is_elevated`)
        self._q("INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, verification_tier, shield_level, "
                "content_text, provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'unverified', 'elevated', "
                "'a matter under shield', '{}', 'normal')", T, card)
        run = str(uuid.uuid4())
        route_card(self.conn, tenant_id=T, card_id=card,
                   issue_class="access.entrance",
                   entities=["asset-opener-aspen-w"], urgency="urgent",
                   calendar_window="business_hours", now=NOW,
                   issue_class_run=run)
        refused = [pl for lit, pl in self._staged(card)
                   if lit == "route.exception"]
        self.assertEqual(len(refused), 1)
        self.assertEqual(refused[0]["implicated_scope_basis"],
                         "presumed_from_resolved_chain",
                         "this is not the elevated refusal's seal")
        self.assertEqual(
            (refused[0]["issue_class"], refused[0]["issue_class_run"]),
            ("access.entrance", run))
        scope = refused[0]["implicated_scope"]
        self.assertTrue(scope, "the leak check below would be vacuous")
        override(self.conn, tenant_id=T, card_id=card,
                 owner_ref="seat-locksmith-day", actor_ref=HANDLE,
                 reason="placed by hand after the shield refused the chain")
        self._walk_to_work_done(card)
        _attest(conn=self.conn, tenant_id=T, card_id=card, actor_ref=HANDLE,
                reason_code=A_CODE, evidence=EVIDENCE,
                override_reason=WEAKENING)
        self.assertEqual(self._tracks(card)[:2],
                         ("active", "verified_resolved"))
        seal = self._class_selected(card)
        self.assertEqual(
            (seal["leaf"], seal["leaf_source"], seal["override"]["old"]),
            ("access.entrance", "machine", "reporter_ride_back"))
        sealed = json.dumps([pl for lit, pl in self._staged(card)
                             if lit.startswith("verification.")])
        for seat in scope:
            self.assertNotIn(seat, sealed,
                             "the shielded refusal's presumed scope leaked "
                             "into the verification record")

    def test_a_RE_ROUTED_card_attests_on_its_NEWEST_routed_leaf(self):
        """**NEWEST FIRST, AMONG ROUTING SEALS** (item 1's door, A6 ii). The
        statespec lets a card be routed twice: `late_not_campus` and then
        `reopen_verdict_error` return a routed card to `triaged`
        (`statespec/model.py`) and it is routed again, perhaps on another
        leaf. The read is newest-first, so the leaf it was LAST routed on
        is the one verified. The rewind is written by hand, as the
        precedence witness writes its ratification, and it STAYS by hand
        now that the act has a performer (J-1.outsider): no ROUTED card
        reaches `closed_not_campus` in this tree (`early_not_campus` leaves
        only the pre-routing bases and `late_not_campus` has no producer),
        and a card the act returns is routed again only on a fresh
        ratification, which always wins this read — so no built path asks
        it to order two routing seals. This witness is about the READ's
        order, not the writer's; the rewind the act performs is the witness
        after the next. The two leaves map to DIFFERENT person-facing
        classes, so `override.old` says which seal was read as well."""
        card = self._triaged_card()
        route_card(self.conn, tenant_id=T, card_id=card,
                   issue_class="access.entrance",
                   entities=["asset-opener-aspen-w"], urgency="urgent",
                   calendar_window="business_hours", now=NOW,
                   issue_class_run=str(uuid.uuid4()))
        self._q("UPDATE spine.cards SET base='triaged' WHERE tenant_id=%s "
                "AND card_id=%s", T, card)
        route_card(self.conn, tenant_id=T, card_id=card,
                   issue_class="access.vertical_transport",
                   entities=["asset-elev-aspen-3"], urgency="urgent",
                   calendar_window="business_hours", now=NOW,
                   issue_class_run=str(uuid.uuid4()))
        self.assertEqual([pl["issue_class"] for lit, pl in self._staged(card)
                          if lit == "route.resolved"],
                         ["access.entrance", "access.vertical_transport"])
        self._walk_to_work_done(card)
        _attest(conn=self.conn, tenant_id=T, card_id=card, actor_ref=HANDLE,
                reason_code=A_CODE, evidence=EVIDENCE,
                override_reason=WEAKENING)
        seal = self._class_selected(card)
        self.assertEqual((seal["leaf"], seal["override"]["old"]),
                         ("access.vertical_transport", "affected_sample"),
                         "an older routing seal outranked the newest")
        self.assertEqual(seal["leaf_source"], "machine")

    def test_a_JSON_NULL_leaf_in_a_routing_seal_is_ABSENT_not_a_leaf(self):
        """**`->> IS NOT NULL`, NOT `payload ? 'issue_class'`** (item 1's
        door, A6 iii). A routing seal whose `issue_class` key is PRESENT
        with a JSON null carries no leaf. No production writer makes one
        and a direct write can, so one is written here NEWER than the
        routed seal: the live payload with its leaf nulled. The two
        spellings are shown to disagree on exactly this row before the
        act is driven. A read that selected on the key's presence would
        find it first and refuse a card whose leaf is one row behind."""
        card = self._triaged_card()
        route_card(self.conn, tenant_id=T, card_id=card,
                   issue_class="access.entrance",
                   entities=["asset-opener-aspen-w"], urgency="urgent",
                   calendar_window="business_hours", now=NOW,
                   issue_class_run=str(uuid.uuid4()))
        self._walk_to_work_done(card)
        live = [pl for lit, pl in self._staged(card)
                if lit == "route.resolved"][0]
        self._stage(card, "route.resolved", {**live, "issue_class": None})
        self.assertEqual(
            self._q("SELECT payload ? 'issue_class', "
                    "payload->>'issue_class' IS NULL "
                    "FROM spine.event_staging WHERE tenant_id=%s "
                    "AND card_id=%s AND literal='route.resolved' "
                    "ORDER BY created_at DESC, staging_seq DESC LIMIT 1",
                    T, card),
            [(True, True)],
            "the newest routing seal is not the JSON-null row this "
            "witness is about")
        _attest(conn=self.conn, tenant_id=T, card_id=card, actor_ref=HANDLE,
                reason_code=A_CODE, evidence=EVIDENCE,
                override_reason=WEAKENING)
        seal = self._class_selected(card)
        self.assertEqual((seal["leaf"], seal["leaf_source"]),
                         ("access.entrance", "machine"))

    def test_a_card_RE_ENTERED_by_the_ACT_attests_on_its_FRESH_ratification(
            self):
        """**THE REWIND, PERFORMED BY THE ACT** (J-1.outsider, ruling 117).
        A named human ratifies a card and then rules it not the campus's;
        the verdict is found wrong, the card is reopened, and the
        statespec's own `reopen_verdict_error` returns it to `triaged`. The
        ratification the wrong verdict followed is DISOWNED — the hazard
        `worker.py::_ratified_claims` named while the act had no performer:
        the read "would hand routing a claim a human has since disowned".
        Nothing is read back for routing while the return is staged and
        not yet folded, nor once it is sealed; a named human ratifies
        afresh, and the card is routed and attested on the FRESH leaf."""
        card = self._triaged_card()
        ratify(self.conn, tenant_id=T, card_id=card,
               issue_class="access.entrance",
               entity_ref="asset-opener-aspen-w", urgency="urgent",
               safety_adjacent=False, actor_ref=HANDLE,
               reason="the west door opener, as reported")
        dispose_not_campus(self.conn, tenant_id=T, card_id=card,
                           actor_ref=HANDLE,
                           reason="the opener is the transit shelter's")
        reopen_for_correction(self.conn, tenant_id=T, card_id=card,
                              actor_ref=HANDLE,
                              reason="the opener is ours after all")
        fold_staging(self.conn, tenant_id=T)
        commit_action(self.conn, T, card, "reopen_verdict_error",
                      {"verdict_error": True,
                       "prior_terminal": "closed_not_campus",
                       **_actor("worker.terminal")},
                      expect_base="reopened_for_correction")
        self.assertEqual(self._tracks(card)[0], "triaged")
        self.assertIsNone(
            _ratified_claims(self.conn, tenant_id=T, card_id=card),
            "the disowned ratification was read back for routing while the "
            "card's return to triage was staged and not yet folded")
        fold_staging(self.conn, tenant_id=T)
        self.assertIsNone(
            _ratified_claims(self.conn, tenant_id=T, card_id=card),
            "the disowned ratification was read back for routing after the "
            "card's return to triage was sealed")
        ratify(self.conn, tenant_id=T, card_id=card,
               issue_class="access.vertical_transport",
               entity_ref="asset-elev-aspen-3", urgency="urgent",
               safety_adjacent=False, actor_ref=HANDLE,
               reason="the elevator, on a second look")
        fold_staging(self.conn, tenant_id=T)
        claims = _ratified_claims(self.conn, tenant_id=T, card_id=card)
        self.assertEqual(claims["issue_class"], "access.vertical_transport")
        route_card(self.conn, tenant_id=T, card_id=card,
                   issue_class=claims["issue_class"],
                   entities=list(claims["entities"]),
                   urgency=claims["urgency"],
                   calendar_window="business_hours", now=NOW)
        self._walk_to_work_done(card, expect_no_claims=False)
        _attest(conn=self.conn, tenant_id=T, card_id=card, actor_ref=HANDLE,
                reason_code=A_CODE, evidence=EVIDENCE,
                override_reason=WEAKENING)
        seal = self._class_selected(card)
        self.assertEqual((seal["leaf"], seal["leaf_source"]),
                         ("access.vertical_transport", "ratified"),
                         "the card was attested on the leaf its verdict "
                         "error disowned")


class RideBack(unittest.TestCase):
    """G-LS-1 — THE REPORTER IS ASKED WHETHER THE FIX HELD (the ride-back
    ask), its witnesses written RED before the product exists.

    **WHOSE, AND FROM WHAT.** Maker 4696 (Claude Opus 5.5), 2026-09-30, from
    investigator 4685's plan v2 as amended by the orchestrator's Amendment 1
    (a reporter's NO is HELD, never closed by the machine), which door 4689
    signed SAFE on re-judgment; under PR-130, PR-134 and PR-135 (the door's
    thirteen advisories adjudicated — PR-135 governs where it and the plan
    differ). One maker writes these witnesses, another builds the product
    until they pass, so no test is shaped to the code it judges.

    **REVISED 2026-09-30 (maker 4696, second round), and the record of the
    first round is kept, not rewritten.** The founder's rulings 134–137 and
    147 changed what a reporter's NO does; the plan now standing is v3 as
    corrected by Errata 1, revision 2 (PR-146, PR-149, PR-151; door 4689
    SAFE). The first round's commit is cherry-picked onto the product tip
    and changed by new commits: seven witnesses CHANGE, W-NO is REPLACED by
    N1 (a checker change; its register entry is drafted in the errata's
    §8), and N2, N3 and N5 are new here (N4 is `test_statespec.py`'s).
    A third commit (door 4714 SAFE, its advisories as the orchestrator
    adopted them) adds W-MOVED, gives E1 ruling 136's negative half, and
    carries the door's corrections: a count before every unpacking it
    named, the ruling-147 comment, N1's read of the verified export and
    N3's scans.

    **WHAT IS WITNESSED.** When the work on an SMS-reported card on a
    ride-back leaf is recorded done, a named operator approves ONE ask
    (`POST /api/console/cards/{id}/ride-back`); the worker's own beat sends
    one text — the seated sentence with the place filled, a newline, a link —
    and the reporter's page (`GET /n/{token}`) asks one question with three
    answers (`POST /n/{token}/yes|no|unsure`). YES seals
    `verification.confirmed` as the reporter's act. NO seals
    `verification.negative` and moves the card `work_done → in_progress`
    (rulings 134, 135): the work reopens, and after the next fix the
    reporter is asked again; a second NO opens an escalation a named human
    must answer. "I can't tell from here" is written once and leaves the
    window running. A NO and "I can't tell" are taken while the ask is live
    on an unshielded `('active', 'work_done')` card on a fictional campus; a
    YES needs the whole asking predicate. Only a number the intake matched
    to a member is asked (ruling 137). Until the reporter can no longer be
    asked, the operator's attestation is refused; every hold the MACHINE
    makes has a bounded end or a named human's lever.

    **THE CAMPUS.** A graph release of its own, in force for this class: an
    entrance per witness, each routed to one duty seat on `access.entrance`,
    and ONE mapped person per entrance — a `role` membership, an SMS contact
    in `555-01xx` and an `example.edu` address — who is also the person who
    texts the report, so the assessment's audience is exactly the reporter.
    That is D-13, measured by this maker before any witness was written: on
    such a campus a texted report walked by the beat gives a newest ordinary
    snapshot with `recipient_count` 1 whose signed audience is that one
    member, whose live SMS contact is the report's `reporter_ref`. One
    entrance maps nobody (the zero-audience card). The model is a stub keyed
    to each card, as `test_living_loop.py`'s is. Every human act is a route
    and every machine act is a beat, except the fixture rows each witness
    names (an ask born in a state, a moved card, a flipped campus).

    **WHY THE CARDS ARE WALKED, NOT INSERTED.** `askable()` reads the
    report, the newest ordinary impact snapshot, its signed audience, the
    person's live contact and the card's axes; a fixture that wrote those by
    hand would witness the fixture. `_walk` carries each card from a text to
    `('active', 'work_done', 'protect_complete')` by routes and beats, and
    the protect axis moves with no `UPDATE` (measured by the walk itself).

    **ONE DATABASE FOR THE CLASS, SO THE ORDER IS NAMED.** E1 sorts first:
    it runs on a campus no NO has touched and carries the zero half of N1's
    `answered_no` count. W-WORDS-CHANGED sorts last: it puts a new graph
    release in force. Rows one witness leaves are real rows to the next, so
    a beat's counts are read `>=` and every send is filtered to its own
    reporter's number or its own ask's `client_ref`.

    **NO EMERGENCY IS LEFT STANDING FOR A BEAT TO FIND.** Since the SMS
    distress unit, the emergency-handoff organ — first in every beat —
    nominates any `engaged` card whose reports are all texts
    (`triage/handoff.py`'s `_SMS_ONLY_ENGAGED`). Every card here is
    texted, so a fixture that engages an overlay restores it in a `finally`
    with no beat between (W-WHO, W-TOK); W-WITHDRAW moves the shield and
    W-MOVED the resolve axis instead. The handoff's arm finds nothing on
    this campus.

    **THE FIRST REDS.** Before the build every test FAILS and none ERRORS:
    each test's first failing assertion runs before any new table, module
    or route is reached — `packages.spine.ride_back` is imported, and
    `spine.ride_back_asks` is read or written, only after it. Where a
    witness begins at the approve route its first red is only "the status
    is not the one expected": the build-free answer depends on whether the
    console build is on disk (door 4689 A7), so no docstring names it.

    `_room` ages earlier SMS receipts in the fictional campus when a walk
    needs more headroom in the intake damper's window. W-RACE polls for two
    lock waiters (at most 10 s). The verifier runs in its own process
    (`test_living_loop.py`'s `_skeptic`, bounded at 600 s). An ask whose
    clock has run out is a fixture row born past it.
    """

    RELEASE = "ride-back-campus/v1"
    DESK = "seat-ride-back-desk"
    #: The story's clock, `test_living_loop.py`'s: 0051 refuses an `as_of`
    #: later than the database's own clock, so the roster is dated before it.
    STORY = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
    #: slot → (entrance, its ratified label, the ONE person mapped to it,
    #: that person's SMS contact — who is also the one who texts the report)
    SLOTS = {
        "e1": ("entr-rb-e1", "Alder Hall north entrance", "rb-e1",
               "+12015550161"),
        "nw": ("entr-rb-nw", "Birch Hall east entrance", "rb-nw",
               "+12015550162"),
        "at": ("entr-rb-at", "Cedar Hall south entrance", "rb-at",
               "+12015550163"),
        "tok": ("entr-rb-tok", "Dogwood Hall west entrance", "rb-tok",
                "+12015550164"),
        "no": ("entr-rb-no", "Elm Hall north entrance", "rb-no",
               "+12015550165"),
        "unsure": ("entr-rb-unsure", "Fir Hall east entrance", "rb-unsure",
                   "+12015550166"),
        "freeze": ("entr-rb-freeze", "Ginkgo Hall south entrance",
                   "rb-freeze", "+12015550167"),
        "race": ("entr-rb-race", "Hazel Hall west entrance", "rb-race",
                 "+12015550168"),
        "recover": ("entr-rb-recover", "Ironwood Hall north entrance",
                    "rb-recover", "+12015550169"),
        "lapse": ("entr-rb-lapse", "Juniper Hall east entrance", "rb-lapse",
                  "+12015550170"),
        "withdraw": ("entr-rb-withdraw", "Larch Hall south entrance",
                     "rb-withdraw", "+12015550171"),
        "priv": ("entr-rb-priv", "Maple Hall west entrance", "rb-priv",
                 "+12015550172"),
        "words": ("entr-rb-words", "Oak Hall north entrance", "rb-words",
                  "+12015550173"),
        "encl": ("entr-rb-encl", "Pine Hall east entrance", "rb-encl",
                 "+12015550174"),
        "wchg": ("entr-rb-wchg", "Quince Hall south entrance", "rb-wchg",
                 "+12015550175"),
        "who": ("entr-rb-who", "Rowan Hall west entrance", "rb-who",
                "+12015550176"),
        "holds": ("entr-rb-holds", "Spruce Hall north entrance", "rb-holds",
                  "+12015550177"),
        "stop1": ("entr-rb-stop1", "Tamarack Hall east entrance", "rb-stop1",
                  "+12015550178"),
        "stop2": ("entr-rb-stop2", "Tupelo Hall south entrance", "rb-stop2",
                  "+12015550179"),
        "quiet": ("entr-rb-quiet", "Willow Hall west entrance", "rb-quiet",
                  "+12015550180"),
        "reask": ("entr-rb-reask", "Hickory Hall north entrance",
                  "rb-reask", "+12015550181"),
        "escalate": ("entr-rb-escalate", "Sassafras Hall east entrance",
                     "rb-escalate", "+12015550182"),
        "reopened": ("entr-rb-reopened", "Buckeye Hall west entrance",
                     "rb-reopened", "+12015550183"),
        "moved": ("entr-rb-moved", "Catalpa Hall north entrance", "rb-moved",
                  "+12015550185"),
        # Mapped, but with NO SMS contact on the roster when the text
        # arrives: the intake records `endpoint_matched: false` (ruling 137).
        "unmatched": ("entr-rb-unmatched", "Vine Hall south entrance",
                      "rb-unmatched", "+12015550184"),
        # NOBODY is mapped here: a report about it assesses to zero people.
        "empty": ("entr-rb-empty", "Yew Hall loading entrance", None,
                  "+12015550190"),
    }
    #: The slot whose person has no SMS contact at intake (W-WHO's
    #: ruling-137 row): `setUpClass` seats that person's email only.
    UNMATCHED = "unmatched"
    #: A second texter, for the card that carries two reports.
    SECOND = "+12015550191"
    #: The campus's one fictional on-call contact (0120), seated by N3 as
    #: `test_journey_2_operator_accepts.py` seats its own.
    ONCALL = "rb-oncall"
    #: A LAWFUL weakening: today's store accepts it on a ride-back leaf, so
    #: a 409 here is the ride-back refusal and nothing older (door 4689 A2).
    ATTEST = {"reason_code": A_CODE, "evidence": EVIDENCE,
              "override_reason": WEAKENING}
    APPROVE = {"reason": "the reporter can tell us from where they are "
                         "whether the entrance works again"}
    #: The mark the founder's ruling 147 of 2026-09-30 gives derived
    #: OPERATOR screens. That a member page carries the same mark until his
    #: member design round is the hand's reading of that ruling, not his
    #: words (door 4714 A6; corrected 2026-09-30 — the first draft of this
    #: comment put quotation marks around a sentence he never said).
    DRAFT_MARK = "DRAFT, not locked"
    #: `api/app.py::notice_page`'s three headers, which the page keeps.
    HEADERS = {"Referrer-Policy": "no-referrer",
               "X-Content-Type-Options": "nosniff",
               "Cache-Control": "no-store"}
    #: Every column the plan's §1.2 gives the ask row except `tenant_id`
    #: and `card_id` — read whole, so a renamed column reds here.
    ASK = ("ask_id", "report_id", "approval_id", "leaf", "channel",
           "page_token", "state", "claimant", "sending_at", "provider_ref",
           "wire", "window_ends_at", "answer", "answered_at", "unsure_at",
           "why", "created_at")

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        from packages.spine.tests import test_cascade_wire
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.release, cls.entity, cls.serial, cls.proof = (
            cls.RELEASE, {}, 0, None)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph',%s,'2026-08-13',"
                "'the ride-back campus')",
                (cls.RELEASE, "the ride-back witnesses (maker 4696)"))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T, cls.RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"ride-back"}'))
            nodes = [(cls.DESK, "duty_seat", "Ride-back Facilities")] + [
                (e, "entrance", label) for e, label, _m, _p in
                cls.SLOTS.values()]
            for node, kind, label in nodes:
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T, cls.RELEASE, cls.ontology, node, kind, label))
            for slot, (entrance, _label, member, phone) in cls.SLOTS.items():
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s,%s,%s,'route_to',%s,%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}',"
                    "'{\"issue_class\":\"access.entrance\"}')",
                    (T, cls.RELEASE, cls.ontology, entrance, cls.DESK))
                if member is None:
                    continue
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'role',%s,'sis.roles',"
                    "%s,%s)",
                    (T, member, entrance, cls.STORY - timedelta(days=30),
                     cls.STORY - timedelta(hours=1), cls.STORY))
                contacts = (("sms", phone), ("email", f"{member}@example.edu"))
                for channel, endpoint in (
                        contacts if slot != cls.UNMATCHED else contacts[1:]):
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',"
                        "%s,%s)",
                        (T, member, channel, endpoint,
                         cls.STORY - timedelta(hours=1), cls.STORY))
            # THE CAMPUS'S OWN CLOCK (Q-31), a fixture fact like the roster.
            cur.execute("UPDATE spine.tenants SET timezone = %s "
                        "WHERE tenant_id = %s", ("America/Los_Angeles", T))
        # THE RATIFIED QUIET WINDOW, MOVED OFF THE PRESENT MOMENT by the
        # incumbent fixture that moves it (`test_cascade_wire.py`): the ask
        # honours quiet hours (PR-135 A5), so a class run at night would
        # otherwise hold every send. W-QUIET moves it back over the present.
        test_cascade_wire.CascadeWire._set_quiet(cls, False)

    @classmethod
    def tearDownClass(cls):
        import shutil
        cls.conn.close()
        if cls.proof is not None:
            shutil.rmtree(cls.proof[3], True)
        db_util.stop_db()

    # ── fixtures and reads ───────────────────────────────────────────────
    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else None

    def _now(self):
        """The DATABASE's clock — every ride-back clock is `now()`."""
        return self._q("SELECT now()")[0][0]

    def _sign_in(self, handle=HANDLE):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _mind(self):
        """The stub model, keyed to the CARD: the prompt names it, and the
        answer names that card's entrance in the release in force."""
        from packages.spine import worker
        from packages.spine.understand.health_store import DbProviderHealth
        entity, release = type(self).entity, type(self).release

        def prompts_for(conn, card_id, step, card_so_far, **_kw):
            return f"prompt for {step} :: {card_id}"

        def call(step, prompt, on_progress):
            base = {"rationale": "because", "confidence": 0.9}
            where = entity[prompt.rsplit(" :: ", 1)[1]]
            return {
                "u1": {**base, "campus_relevant": True,
                       "emergency_like": False, "person_implicating": False},
                "u2": {**base, "leaf": "access.entrance"},
                "u3": {**base, "graph_release_ref": release,
                       "candidates": [{"entity_ref": where, "rank": 1,
                                       "score": 0.95}]},
                "u4": {**base, "urgency": "elevated",
                       "safety_adjacent": False, "person_implicating": False},
                "u5": {**base},
                "u6": {**base},
                "u7": {**base, "issue_description": "an entrance that will "
                                                    "not open"},
                "u8": {**base},
            }[step]

        return worker.Understanding(
            call=call, prompts_for=prompts_for,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=lambda now: "business_hours",
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)))

    def _authority(self):
        """ONE local test authority for the class (`openssl`), made on first
        use: the terminal organ exports and verifies the WHOLE campus, so a
        second authority would leave the first one's checkpoints
        unverifiable and hold every card for a reason no witness is about."""
        cls = type(self)
        if cls.proof is None:
            import tempfile

            from packages.spine import worker
            from packages.spine.tests.test_proof_export import (
                _generate_local_tsa)
            where = tempfile.mkdtemp(prefix="libration-ride-back-tsa-")
            _generate_local_tsa(where)
            sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": where})
            ca_path = os.path.join(where, "ca.crt")
            with open(ca_path, "rb") as f:
                cls.proof = (sign, f.read(), ca_path, where)
        return cls.proof[:3]

    def _beat(self, adapter=None, *, mind=False, proof=False,
              window_at=None):
        """ONE beat of the real worker. `adapter=None` is every deployment
        that exists today: the dispatch organ is `unconfigured`. `window_at`
        (N3's after-hours beat alone) configures the page organ."""
        from packages.spine import worker
        sign, ca, _path = self._authority() if proof else (None, None, None)
        return worker.beat(self.conn, tenant_id=T, adapter=adapter,
                           understanding=self._mind() if mind else None,
                           sign=sign, trusted_ca_pem=ca, window_at=window_at,
                           now=self.STORY)

    def _wire(self):
        """`test_notice_page.py`'s fake SMS seam: it records `(endpoint,
        body, client_ref)` and nothing leaves this machine."""
        from packages.spine.tests import test_notice_page
        return test_notice_page.Adapter()

    def _room(self, texts):
        """Make room for this walk through real intake in the shared fixture."""
        from packages.spine.intake.damper import ADMISSION, headroom

        if headroom(self.conn, tenant_id=T, source_channel="member_sms") < texts:
            window = ADMISSION["window_seconds"]
            self._q("UPDATE spine.reports SET received_at = "
                    "received_at - make_interval(secs => %s) "
                    "WHERE tenant_id = %s AND source_channel = 'member_sms' "
                    "AND verification_tier = 'unverified' "
                    "AND received_at > now() - make_interval(secs => %s)",
                    window, T, window)
            self.assertGreaterEqual(headroom(self.conn, tenant_id=T,
                                              source_channel="member_sms"), texts,
                                    "the intake damper has no room for this walk")

    def _walk(self, *specs):
        """Cards from a report to `('active', 'work_done')`, together, by
        routes and beats: the report (texted, or `slot@web` by the web
        form); a beat that understands, routes and drafts; each notice
        approved by a named human, sent by a beat, and resolved by a named
        human; each card assigned, acknowledged and its work order closed
        `done`; every clock on them answered. Returns one dict per card."""
        cls = type(self)
        self._room(sum(1 for s in specs if not s.endswith("@web")))
        walked = []
        for spec in specs:
            slot, _, via = spec.partition("@")
            entrance, label, member, phone = self.SLOTS[slot]
            cls.serial += 1
            text = (f"The {label} will not open for a wheelchair user "
                    f"(report {cls.serial}).")
            if via == "web":
                r = self.client.post("/api/reports", json={
                    "reporter_ref": f"{member}@example.edu",
                    "content_text": text})
            else:
                r = self.client.post("/webhooks/sms/inbound", json={
                    "from_number": phone, "body": text})
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(r.json()["disposition"], "admitted", r.text)
            card, report = self._q(
                "SELECT card_id::text, report_id::text FROM spine.reports "
                "WHERE tenant_id = %s AND content_text = %s", T, text)[0]
            cls.entity[card] = entrance
            walked.append({"card": card, "report": report, "phone": phone,
                           "label": label, "text": text, "slot": slot,
                           "people": member is not None})
        out = self._beat(self._wire(), mind=True)
        self.assertEqual(out["errors"], {}, out)
        self._sign_in()
        notices = {}
        for c in walked:
            self.assertEqual(self._tuple(c["card"])[:2],
                             ("active", "owner_assigned"))
            drafts = self._q("SELECT notice_id::text, state FROM "
                             "spine.notices WHERE tenant_id = %s AND "
                             "card_id = %s", T, c["card"])
            self.assertEqual([s for _n, s in drafts],
                             ["draft"] if c["people"] else [], drafts)
            if drafts:
                notices[c["card"]] = drafts[0][0]
                digest = next(
                    n["rendering_hash"]
                    for n in self.client.get(
                        f"/api/console/cards/{c['card']}/notices"
                    ).json()["notices"]
                    if n["notice_id"] == drafts[0][0]
                )
                r = self.client.post(
                    f"/api/console/notices/{drafts[0][0]}/approve",
                    json={"reason": "the people who use this entrance must "
                                    "be told",
                          "rendering_hash": digest})
                self.assertEqual(r.status_code, 200, r.text)
        if notices:
            out = self._beat(self._wire())
            self.assertEqual(out["errors"], {}, out)
            for notice in notices.values():
                r = self.client.post(
                    f"/api/console/notices/{notice}/resolve",
                    json={"reason": "the entrance opens again and the "
                                    "notice is over"})
                self.assertEqual(r.status_code, 200, r.text)
        for c in walked:
            # D-6's law over real rows: the notice's honest end completed
            # the protect track — no `UPDATE` anywhere in this class.
            self.assertEqual(
                self._tuple(c["card"])[2],
                "protect_complete" if c["people"] else "impact_estimated")
            r = self.client.post(f"/api/console/cards/{c['card']}/assign",
                                 json={"assignee_ref": HANDLE,
                                       "ack_minutes": 30})
            self.assertEqual(r.status_code, 200, r.text)
            r = self.client.post(
                f"/api/console/assignments/{r.json()['assignment_id']}"
                "/acknowledge", json={})
            self.assertEqual(r.status_code, 200, r.text)
            [(wo,)] = self._q("SELECT wo_id::text FROM spine.work_orders "
                              "WHERE tenant_id = %s AND card_id = %s",
                              T, c["card"])
            r = self.client.post(f"/api/console/work-orders/{wo}/close",
                                 json={"cause": "done"})
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(self._tuple(c["card"])[:2],
                             ("active", "work_done"))
        self._answer_clocks([c["card"] for c in walked])
        return walked

    def _answer_clocks(self, cards):
        """A named human answers every open clock on these cards."""
        self._sign_in()
        for task in self.client.get("/api/console/stale").json()["tasks"]:
            if task["card_id"] in cards:
                r = self.client.post(
                    f"/api/console/stale/{task['task_id']}/resolve",
                    json={"reason": "assigned and acknowledged at the seat"})
                self.assertEqual(r.status_code, 200, r.text)

    def _tuple(self, card):
        return self._q("SELECT base, resolve, protect FROM spine.cards "
                       "WHERE tenant_id = %s AND card_id = %s", T, card)[0]

    def _staged(self, card):
        return self._q("SELECT literal, payload FROM spine.event_staging "
                       "WHERE tenant_id = %s AND card_id = %s "
                       "ORDER BY created_at, staging_seq", T, card)

    def _approvals(self, card):
        return self._q("SELECT count(*) FROM spine.approvals WHERE "
                       "tenant_id = %s AND card_id = %s", T, card)[0][0]

    def _asks(self, card):
        """Every ask on the card, oldest first — AFTER a first red only."""
        rows = self._q(
            f"SELECT {', '.join(self.ASK)} FROM spine.ride_back_asks "
            "WHERE tenant_id = %s AND card_id = %s "
            "ORDER BY created_at, ask_id", T, card)
        return [dict(zip(self.ASK, (str(v) if isinstance(v, uuid.UUID)
                                    else v for v in row))) for row in rows]

    def _fixture_ask(self, c, state, **columns):
        """An ask ROW born in `state` — INSERT is lawful at the schema in
        every state (the plan's own fixture rule) — under a fixture approval
        row of its own. AFTER a first red only."""
        [(approval,)] = self._q(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
            "reason, rendering_hash, artifact) VALUES (%s,%s,%s,%s,%s,%s) "
            "RETURNING approval_id::text", T, c["card"], HANDLE,
            "a fixture approval: the ride-back witness's own row",
            b"fixture", json.dumps({"fixture": "the ride-back witnesses"}))
        row = {"tenant_id": T, "card_id": c["card"], "report_id": c["report"],
               "approval_id": approval, "leaf": "access.entrance",
               "channel": "sms", "state": state, **columns}
        [(ask,)] = self._q(
            f"INSERT INTO spine.ride_back_asks ({', '.join(row)}) VALUES "
            f"({', '.join(['%s'] * len(row))}) RETURNING ask_id::text",
            *row.values())
        return ask

    def _move(self, ask, **columns):
        """A fixture MOVE along the plan's own list of lawful moves."""
        self._q(f"UPDATE spine.ride_back_asks SET "
                f"{', '.join(f'{k} = %s' for k in columns)} "
                "WHERE tenant_id = %s AND ask_id = %s",
                *columns.values(), T, ask)

    def _approve(self, card, seat=None):
        return (seat or self.client).post(
            f"/api/console/cards/{card}/ride-back", json=self.APPROVE)

    def _attest(self, card):
        self._sign_in()
        return self.client.post(
            f"/api/console/cards/{card}/attest-verification", json=self.ATTEST)

    def _refused(self, card, *words):
        """The attestation, with a LAWFUL weakening, refused 409 by the
        ride-back refusal — its sentence carries the class and `words` —
        and NOTHING moved or was staged."""
        before = self._tuple(card), self._staged(card)
        r = self._attest(card)
        self.assertEqual(r.status_code, 409, r.text)
        for word in ("reporter_ride_back",) + words:
            self.assertIn(word, r.json()["detail"])
        self.assertEqual((self._tuple(card), self._staged(card)), before,
                         "a refused attestation wrote something")

    def _falls_through(self, card):
        """The attestation ACCEPTED as today's recorded weakening."""
        r = self._attest(card)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(card)[:2],
                         ("active", "verified_resolved"))
        self.assertEqual(
            [p["override"]["old"] for lit, p in self._staged(card)
             if lit == "verification.class_selected"
             and p.get("class") == "operator_attestation"],
            ["reporter_ride_back"])

    def _holds(self, card):
        self._sign_in()
        r = self.client.get(f"/api/console/cards/{card}/holds")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _synthetic(self, flag):
        """A fixture write to the enclosure's own column, in this test's
        own database (0001's `synthetic`; nothing guards it)."""
        self._q("UPDATE spine.tenants SET synthetic = %s "
                "WHERE tenant_id = %s", flag, T)

    def _overlay(self, card, overlay):
        """A fixture move of the card's overlay axis. The only production
        writer of `engaged` is intake's own INSERT of a NEW card
        (`intake/intake.py`), so no route can engage an existing card."""
        self._q("UPDATE spine.cards SET overlay = %s "
                "WHERE tenant_id = %s AND card_id = %s", overlay, T, card)

    def _refusal(self):
        """Today's unknown-token answer, whole: status, body, headers."""
        r = self.client.get(f"/n/{uuid.uuid4()}")
        return r.status_code, r.content, dict(r.headers)

    def _dead(self, token, word, ref, *, get=True):
        """A token that cannot be answered gets the unknown token's answer,
        byte for byte, by GET and by POST."""
        if get:
            g = self.client.get(f"/n/{token}")
            self.assertEqual((g.status_code, g.content, dict(g.headers)),
                             ref, f"GET /n/{token}")
        p = self.client.post(f"/n/{token}/{word}")
        self.assertEqual((p.status_code, p.content, dict(p.headers)), ref,
                         f"POST /n/{token}/{word}")

    def _written(self):
        """What any act could have written: every staged row, every ask's
        moving columns, every approval."""
        return (self._q("SELECT count(*) FROM spine.event_staging "
                        "WHERE tenant_id = %s", T),
                self._q("SELECT ask_id, state, answer, answered_at, "
                        "unsure_at, why FROM spine.ride_back_asks "
                        "WHERE tenant_id = %s ORDER BY ask_id", T),
                self._q("SELECT count(*) FROM spine.approvals "
                        "WHERE tenant_id = %s", T))

    def _window_hours(self):
        """The ratified window (0005, D-058), read — never a literal."""
        return int(self._q(
            "SELECT value FROM spine.verification_params WHERE release_id = "
            "'verification-map/v0' AND kind = 'window' AND "
            "key = 'nonresponse_hours'")[0][0])

    def _answered_no(self):
        """The beat's `answered_no` count, derived here from the rows: the
        ACTIVE cards whose newest ask is answered NO, of any `resolve` (a NO
        moves the card to `in_progress`; door 4689 A8). ~~`_held_by_no`,
        the cards a NO held at `work_done`~~ — retired with the hold by
        rulings 134 and 135."""
        return self._q(
            "SELECT count(*) FROM spine.cards c WHERE c.tenant_id = %s "
            "AND c.base = 'active' AND ("
            "  SELECT a.state = 'answered' AND a.answer = 'no' "
            "  FROM spine.ride_back_asks a WHERE a.tenant_id = %s "
            "  AND a.card_id = c.card_id "
            "  ORDER BY a.created_at DESC, a.ask_id DESC LIMIT 1)", T, T)[0][0]

    @staticmethod
    def _counted(out, organ, key):
        """A count the ride-back passes report inside their host organ's
        report, under `ride_back`, present only when non-zero — so a
        missing key reads as zero, and a miss is a FAIL, never a KeyError."""
        return out[organ].get("ride_back", {}).get(key, 0)

    @staticmethod
    def _base():
        """The link's base, read the way `notify/send.py` reads it."""
        return os.environ.get("SPINE_PAGE_BASE_URL",
                              "https://notice.example.edu")

    @staticmethod
    def _seated():
        """The founder's seated words, READ FROM DISK — §1 of
        `exchange/SEATED_SENTENCES_2026-09-24.md` (ruling 90), nothing
        retyped: the SMS, the lead, the twelve questions, the three answers
        (keyed by the page's POST words) and the thank-you."""
        import re
        seated = (pathlib.Path(__file__).resolve().parents[3] / "exchange"
                  / "SEATED_SENTENCES_2026-09-24.md")
        one = seated.read_text(encoding="utf-8").split(
            "\n## 1. ", 1)[1].split("\n## 2. ", 1)[0]
        lines = one.splitlines()

        def quoted(marker):
            at = next(i for i, ln in enumerate(lines) if ln.startswith(marker))
            return next(ln[2:] for ln in lines[at + 1:] if ln.startswith("> "))

        def bold(marker):
            line = next(ln for ln in lines if ln.startswith(marker))
            return line.split("**", 2)[2].strip()

        return {"sms": quoted("**The carrying SMS"),
                "lead": quoted("**The page's lead"),
                "questions": dict(re.findall(r"^\| `([a-z_.]+)` \| (.+?) \|$",
                                             one, re.M)),
                "buttons": dict(zip(("yes", "no", "unsure"), bold(
                    "**The answers (buttons):**").rstrip(".").split(" · "))),
                "thanks": bold("**After an answer:**")}

    @staticmethod
    def _page(text):
        """A page read the way a browser reads it: `<html lang>`, the
        `<title>`, the `<legend>`, each `<button>`'s `formaction` and label,
        the forms' methods, how many `<script>`s, and the words a person
        sees (entities decoded, whitespace collapsed)."""
        from html.parser import HTMLParser

        class Page(HTMLParser):
            def __init__(self):
                super().__init__(convert_charrefs=True)
                self.lang, self.title, self.legend, self.scripts = (
                    None, "", "", 0)
                self.buttons, self.forms, self.open, self.data = [], [], [], []

            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if tag == "html":
                    self.lang = attrs.get("lang")
                elif tag == "form":
                    self.forms.append((attrs.get("method") or "").lower())
                elif tag == "script":
                    self.scripts += 1
                elif tag == "button":
                    self.buttons.append([attrs.get("formaction") or "", ""])
                self.open.append(tag)

            def handle_endtag(self, tag):
                if tag in self.open:
                    while self.open.pop() != tag:
                        pass

            def handle_data(self, data):
                if "title" in self.open:
                    self.title += data
                if "legend" in self.open:
                    self.legend += data
                if "button" in self.open and self.buttons:
                    self.buttons[-1][1] += data
                self.data.append(data)

        page = Page()
        page.feed(text)
        page.close()

        def tidy(s):
            return " ".join(s.split())

        page.title, page.legend = tidy(page.title), tidy(page.legend)
        page.buttons = [(f, tidy(label)) for f, label in page.buttons]
        page.words = tidy("".join(page.data))
        page.flat = RideBack._flat(page.words)
        return page

    @staticmethod
    def _flat(sentence):
        """A sentence with its whitespace removed: HTML collapses
        whitespace, and a builder may break a sentence across elements, so
        the page's words are compared with it gone — every other character,
        in order, is still compared exactly."""
        return "".join(sentence.split())

    # ── E1 · THE STORY ───────────────────────────────────────────────────
    def test_E1_the_REPORTER_is_ASKED_and_a_YES_ends_the_card_through_the_VERIFIER(  # noqa: E501
            self):
        """**E1 — the story, end to end, by real routes and the worker's own
        beat, ending in the published verifier's GREEN.**

        *Failure mode:* the operator who closed the work attests to it
        alone, and the person who reported the problem is never asked
        whether it held — or is asked, and their YES is not what ends the
        card.

        *Construction:* a report texted about an entrance whose one mapped
        person is the texter; the beat; the notice approved, sent and
        resolved; the work assigned, acknowledged and closed `done`; every
        clock answered (`_walk`). Then: the operator's attestation with a
        lawful weakening; ONE beat with the fake wire BEFORE any approval;
        the ask approved; ONE beat with the fake wire; the page by GET;
        `unsure`; `yes`; a beat with the proof authority; the route's export
        through the published verifier in its own process.

        *Ruling 136's negative half (door 4714 A2, added 2026-09-30):* the
        wire beat before the approval texts the reporter nothing and writes
        no ask — no ask goes out without a named operator's approval. On the
        product tip nothing asks anyone, so this leg is green there by
        construction (vacuous); the BUILD's door owes it a mandatory
        sabotage — a build that asks without approval must redden it here.
        It is read after the first red, because the ask table is the
        build's.

        *Surface read:* the attest and approve routes' answers; the fake
        wire's record; `spine.ride_back_asks`; `spine.approvals`; staged
        seals; the page and its answers; the card's axes; the beat's report;
        the verifier's verdict and the chain it verified.

        *σ:* the refusal hunk in `verification.py::attest_verification` —
        remove it and the attestation answers 200.

        *First red before the build:* `_refused`'s
        `assertEqual(r.status_code, 409)` — today the lawful weakening is
        accepted with 200 (measured by this maker at the base).
        """
        from packages.spine.tests import test_living_loop
        [c] = self._walk("e1")
        card = c["card"]
        # ── THE OPERATOR MAY NOT ATTEST WHILE THE REPORTER CAN BE ASKED.
        self._refused(card, "ask the reporter first")
        # ── NO ASK WITHOUT A NAMED OPERATOR'S APPROVAL (ruling 136).
        wire = self._wire()
        out = self._beat(wire)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual([s for s in wire.sent if s[0] == c["phone"]], [],
                         "the reporter was texted with no named operator's "
                         "approval")
        self.assertEqual(self._asks(card), [],
                         "an ask exists that no named operator approved")
        # ── A NAMED OPERATOR APPROVES THE ASK.
        approvals = self._approvals(card)
        r = self._approve(card)
        self.assertEqual(r.status_code, 200, r.text)
        [ask] = self._asks(card)
        self.assertEqual((ask["state"], ask["leaf"], ask["channel"],
                          ask["report_id"]),
                         ("approved", "access.entrance", "sms", c["report"]))
        self.assertEqual(self._approvals(card), approvals + 1)
        self.assertEqual(
            self._q("SELECT approver_ref, reason FROM spine.approvals WHERE "
                    "tenant_id = %s AND approval_id = %s",
                    T, ask["approval_id"]),
            [(HANDLE, self.APPROVE["reason"])],
            "the approval is not the named session's, with its own reason")
        [selected] = [p for lit, p in self._staged(card)
                      if lit == "verification.class_selected"]
        self.assertEqual(
            {k: selected.get(k) for k in ("class", "leaf", "leaf_source",
                                          "ask_id", "approval_id", "_actor")},
            {"class": "reporter_ride_back", "leaf": "access.entrance",
             "leaf_source": "machine", "ask_id": ask["ask_id"],
             "approval_id": ask["approval_id"],
             "_actor": {"type": "human", "ref": HANDLE}})
        # ── ONE BEAT: exactly one text to the reporter — the seated
        # sentence with the place filled, a newline, and the link.
        wire, hours = self._wire(), self._window_hours()
        before = self._now()
        out = self._beat(wire)
        after = self._now()
        self.assertEqual(out["errors"], {}, out)
        # N1's ZERO HALF (PR-135 A3; the key renamed by the errata): no card
        # on this campus has a NO for its newest answer — E1 sorts first — so
        # the beat carries no such count.
        self.assertNotIn("answered_no",
                         out["lifecycle"].get("ride_back", {}))
        [ask] = self._asks(card)
        seated = self._seated()
        self.assertEqual(
            [(body, ref) for to, body, ref in wire.sent if to == c["phone"]],
            [(seated["sms"].replace("{place}", c["label"]) + "\n"
              + self._base() + "/n/" + ask["page_token"], ask["ask_id"])])
        self.assertEqual((ask["state"], ask["wire"], ask["provider_ref"]),
                         ("sent", "fake", f"SM-{ask['ask_id'][:8]}"))
        self.assertTrue(before + timedelta(hours=hours)
                        <= ask["window_ends_at"]
                        <= after + timedelta(hours=hours),
                        "the window is not the ratified one from the send")
        [sent] = [p for lit, p in self._staged(card)
                  if lit == "verification.ride_back_sent"]
        self.assertEqual(
            {k: sent.get(k) for k in ("ask_id", "approval_id", "leaf",
                                      "class", "channel", "wire", "outcome")},
            {"ask_id": ask["ask_id"], "approval_id": ask["approval_id"],
             "leaf": "access.entrance", "class": "reporter_ride_back",
             "channel": "sms", "wire": "fake",
             "outcome": "dispatched"})
        self.assertEqual(datetime.fromisoformat(sent["window_ends_at"]),
                         ask["window_ends_at"])
        # ── THE PAGE, BY GET: one question, three answers, nothing written.
        written = self._written()
        page = self.client.get(f"/n/{ask['page_token']}")
        self.assertEqual(page.status_code, 200, page.text)
        read = self._page(page.text)
        self.assertIn(self._flat(seated["lead"].replace("{place}",
                                                        c["label"])),
                      read.flat)
        self.assertEqual(read.legend, seated["questions"]["access.entrance"])
        self.assertEqual([label for _f, label in read.buttons],
                         list(seated["buttons"].values()))
        self.assertEqual(self._written(), written, "a GET wrote something")
        # ── "I CAN'T TELL FROM HERE": written on the row, nothing staged.
        staged = self._staged(card)
        r = self.client.post(f"/n/{ask['page_token']}/unsure")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._staged(card), staged)
        [ask] = self._asks(card)
        self.assertEqual((ask["state"], ask["answer"]), ("sent", None))
        self.assertIsNotNone(ask["unsure_at"])
        # ── YES: the reporter's act ends the resolve track.
        r = self.client.post(f"/n/{ask['page_token']}/yes")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIn(self._flat(seated["thanks"]), self._page(r.text).flat)
        [ask] = self._asks(card)
        self.assertEqual((ask["state"], ask["answer"]), ("answered", "yes"))
        self.assertIsNotNone(ask["answered_at"])
        self.assertEqual(self._tuple(card),
                         ("active", "verified_resolved", "protect_complete"))
        [confirmed] = [p for lit, p in self._staged(card)
                       if lit == "verification.confirmed"]
        self.assertEqual(
            {k: confirmed.get(k) for k in ("class", "leaf", "ask_id",
                                           "answer", "_actor")},
            {"class": "reporter_ride_back", "leaf": "access.entrance",
             "ask_id": ask["ask_id"], "answer": "yes",
             "_actor": {"type": "human",
                        "ref": f"reporter-of:{c['report']}"}})
        # ── THE PROOF AUTHORITY'S BEAT ENDS THE CARD.
        self._answer_clocks([card])
        out = self._beat(self._wire(), proof=True)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(self._tuple(card),
                         ("resolved", "verified_resolved", "protect_complete"))
        # ── A STRANGER VERIFIES IT: GREEN, and the chain carries the class
        # chosen, the ask sent and the reporter's confirmation, in order —
        # and no operator's attestation at all.
        _sign, _ca, ca_path = self._authority()
        events = test_living_loop.LivingLoop._skeptic(self, card, ca_path)
        chain = []
        for e in events:
            payload = e.get("payload") or {}
            if isinstance(payload, str):
                payload = json.loads(payload)
            if e["card_id"] == card and e["literal"].startswith(
                    "verification."):
                chain.append((e["literal"], payload.get("class")))
        self.assertEqual(chain, [
            ("verification.class_selected", "reporter_ride_back"),
            ("verification.ride_back_sent", "reporter_ride_back"),
            ("verification.confirmed", "reporter_ride_back")])

    # ── W-AT · THE ATTESTATION MATRIX ────────────────────────────────────
    def test_W_AT_the_ATTESTATION_is_REFUSED_while_the_reporter_can_answer_and_FALLS_THROUGH_otherwise(  # noqa: E501
            self):
        """**W-AT — every newest-ask state, and every card the reporter
        cannot be asked about, meets the attestation the plan's §1.4e says
        it meets.**

        *Failure mode:* the refusal fires where the reporter cannot be asked
        (a quiet veto: B1), or stays silent while an ask is open, answered
        NO or lapsed.

        *Construction:* ten cards walked together. REFUSED: an askable card
        with no ask; then, on it, a fixture ask `approved`, moved `sending`,
        `outcome_ambiguous`, `answered` NO — a NO found at `work_done` is an
        earlier cycle's (a real NO moves the card to `in_progress`, rulings
        134/135), so there is no current ask and the reporter is asked
        first; then, on it, an open `ride_back_negatives` escalation (the
        task row and `stale_pending`, as `escalation.py::_open` writes them:
        fixture rows in existing tables); on a second card a fixture
        `sent` moved to `lapsed`. ACCEPTED: `withdrawn`/`not_sent`,
        `suppressed`/`opted_out`, `failed`/`provider_refused`, a web report,
        a campus flipped non-synthetic, a card with nobody beyond the
        reporter and no audience estimate (`impact_estimated`), an elevated
        report, a card with two reports. Every move is on the plan's list.

        *Surface read:* the attest route's status and sentence — each
        refusal names the class and the ask's raw state as `repr(state)`,
        or "ask the reporter first", or the escalation's "a named human
        answers the escalation first" (v3 §1.5e) — the card's axes, staged
        seals.

        *σ:* the open-ask branch of the refusal removed — the `approved`
        row answers 200.

        *First red before the build:* the first row, `_refused`'s
        `assertEqual(r.status_code, 409)` on the askable card with no ask —
        200 today.
        """
        (a, b, withdrawn, suppressed, failed, web, flipped, nobody, elevated,
         two) = self._walk("at", "at", "at", "at", "at", "at@web", "at",
                           "empty", "at", "at")
        # ── REFUSED: the reporter can answer, or has, or silence ran out.
        self._refused(a["card"], "ask the reporter first")
        ask = self._fixture_ask(a, "approved")
        self._refused(a["card"], "'approved'")
        self._move(ask, state="sending", claimant="fixture-claimant",
                   sending_at=self._now())
        self._refused(a["card"], "'sending'")
        self._move(ask, state="outcome_ambiguous",
                   window_ends_at=self._now() + timedelta(hours=72))
        self._refused(a["card"], "'outcome_ambiguous'")
        self._move(ask, state="answered", answer="no",
                   answered_at=self._now())
        self._refused(a["card"], "ask the reporter first")
        self._q("INSERT INTO spine.escalation_tasks (tenant_id, card_id, "
                "kind) VALUES (%s, %s, 'ride_back_negatives')", T, a["card"])
        self._q("UPDATE spine.cards SET stale_pending = true "
                "WHERE tenant_id = %s AND card_id = %s", T, a["card"])
        self._refused(a["card"], "a named human answers the escalation first")
        ask = self._fixture_ask(
            b, "sent", window_ends_at=self._now() + timedelta(hours=72),
            provider_ref="SM-fixture", wire="fake")
        self._refused(b["card"], "'sent'")
        self._move(ask, state="lapsed")
        self._refused(b["card"], "'lapsed'")
        # ── FALLS THROUGH to today's recorded weakening.
        self._fixture_ask(withdrawn, "withdrawn", why="not_sent")
        self._falls_through(withdrawn["card"])
        self._fixture_ask(suppressed, "suppressed", why="opted_out")
        self._falls_through(suppressed["card"])
        self._fixture_ask(failed, "failed", why="provider_refused")
        self._falls_through(failed["card"])
        self._falls_through(web["card"])
        try:
            self._synthetic(False)
            self._falls_through(flipped["card"])
        finally:
            self._synthetic(True)
        self._falls_through(nobody["card"])
        self._q("UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND card_id = %s", T, elevated["card"])
        self._falls_through(elevated["card"])
        self._q("INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "shield_level, content_text, provenance, intake_priority) "
                "VALUES (%s, %s, 'member_sms', %s, 'unverified', 'default', "
                "'the same entrance, from a second phone', '{}', 'normal')",
                T, two["card"], self.SECOND)
        self._falls_through(two["card"])

    # ── W-ENCL · THE ENCLOSURE ───────────────────────────────────────────
    def test_W_ENCL_a_campus_that_is_NOT_FICTIONAL_is_never_asked(self):
        """**W-ENCL — the enclosure is structural: a campus flipped
        non-synthetic is never asked, whatever it has approved.**

        *Failure mode:* a real person is texted because the absence of a
        wire was the only thing standing between the ask and them.

        *Construction:* two askable cards. The first's ask is approved while
        the campus is fictional; then `spine.tenants.synthetic` is flipped
        false inside this test's own database (restored in `finally`); the
        second card's approval is attempted; one beat with the fake wire;
        the first card's attestation.

        *Surface read:* the approve route's status and sentence; the ask
        rows, approvals and staged seals of the refused card; the wire's
        record; the first ask's state and why; the attest route.

        *σ:* the synthetic clause dropped from `askable()` and from the
        approval's enclosure check — the second approval answers 200.

        *First red before the build:* the FIRST card's approval,
        `assertEqual(r.status_code, 200)` — the route does not exist yet.
        """
        first, second = self._walk("encl", "encl")
        r = self._approve(first["card"])
        self.assertEqual(r.status_code, 200, r.text)
        try:
            self._synthetic(False)
            nothing = (self._asks(second["card"]),
                       self._approvals(second["card"]),
                       self._staged(second["card"]))
            r = self._approve(second["card"])
            self.assertEqual(r.status_code, 409, r.text)
            self.assertIn("not_fictional", r.json()["detail"])
            self.assertEqual((self._asks(second["card"]),
                              self._approvals(second["card"]),
                              self._staged(second["card"])), nothing,
                             "a refused approval wrote something")
            wire = self._wire()
            self._beat(wire)
            self.assertEqual([s for s in wire.sent if s[0] == first["phone"]],
                             [], "a NON-FICTIONAL campus was texted")
            [ask] = self._asks(first["card"])
            self.assertEqual((ask["state"], ask["why"]),
                             ("withdrawn", "not_fictional"))
            self._falls_through(first["card"])
        finally:
            self._synthetic(True)

    # ── W-FREEZE ─────────────────────────────────────────────────────────
    def test_W_FREEZE_a_FROZEN_campus_sends_NOTHING_and_the_lift_sends_ONCE(
            self):
        """**W-FREEZE — the ask obeys the campus send freeze.**

        *Failure mode:* the ask reaches the wire while a named human has
        stopped every send on the campus.

        *Construction:* an askable card; the ask approved; the freeze thrown
        by its route; one beat with the fake wire; the freeze lifted by its
        route (in `finally`); one more beat.

        *Surface read:* the wire's record; the ask's state; the dispatch
        organ's `ride_back.frozen` count.

        *σ:* the freeze switch-read skipped at the send's first transaction —
        the frozen beat sends.

        *First red before the build:* `assertEqual(r.status_code, 200)` on
        the approval.
        """
        [c] = self._walk("freeze")
        r = self._approve(c["card"])
        self.assertEqual(r.status_code, 200, r.text)
        [ask] = self._asks(c["card"])
        self._sign_in()
        thrown = self.client.post(
            "/api/console/send-posture/freeze",
            json={"reason": "a drill: stop every send until the crews "
                            "report"})
        self.assertEqual(thrown.status_code, 200, thrown.text)
        try:
            wire = self._wire()
            out = self._beat(wire)
            self.assertEqual([s for s in wire.sent if s[0] == c["phone"]], [],
                             "the ask reached the wire under a FREEZE")
            self.assertEqual(self._asks(c["card"])[0]["state"], "approved")
            self.assertGreaterEqual(self._counted(out, "dispatch", "frozen"),
                                    1)
        finally:
            self._sign_in()
            lifted = self.client.post(
                "/api/console/send-posture/freeze/lift",
                json={"reason": "the drill is over",
                      "freeze_episode": thrown.json()["campus_episode"]})
        self.assertEqual(lifted.status_code, 200, lifted.text)
        wire = self._wire()
        self._beat(wire)
        self.assertEqual([ref for _to, _b, ref in wire.sent
                          if ref == ask["ask_id"]], [ask["ask_id"]])
        self.assertEqual(self._asks(c["card"])[0]["state"], "sent")

    # ── W-HOLDS ──────────────────────────────────────────────────────────
    def test_W_HOLDS_the_holds_read_carries_the_ASK_in_RAW_codes(self):
        """**W-HOLDS — "why will this card not close" names the ask.**

        *Failure mode:* an ask holds the card's attestation and no operator
        surface says so; or a finished ask is shown as holding.

        *Construction:* an askable card; the ask approved; the holds read;
        one beat with the fake wire; the holds read; the reporter's YES; the
        holds read.

        *Surface read:* `GET /api/console/cards/{id}/holds`'s `ride_back`
        list: one row `{ask_id, state, answer, why, unsent_until,
        window_ends_at}` in raw codes while the ask holds, none once the
        reporter's YES has ended it.

        *σ:* the read omits the list — the key is missing.

        *First red before the build:* `assertEqual(r.status_code, 200)` on
        the approval.
        """
        [c] = self._walk("holds")
        r = self._approve(c["card"])
        self.assertEqual(r.status_code, 200, r.text)
        from packages.spine import ride_back
        [ask] = self._asks(c["card"])
        [row] = self._holds(c["card"])["ride_back"]
        self.assertEqual(set(row), {"ask_id", "state", "answer", "why",
                                    "unsent_until", "window_ends_at"})
        self.assertEqual(
            (row["ask_id"], row["state"], row["answer"], row["why"],
             row["window_ends_at"]),
            (ask["ask_id"], "approved", None, None, None))
        self.assertEqual(
            datetime.fromisoformat(row["unsent_until"]),
            ask["created_at"] + timedelta(
                seconds=ride_back.UNSENT_ASK_SECONDS))
        self._beat(self._wire())
        [ask] = self._asks(c["card"])
        [row] = self._holds(c["card"])["ride_back"]
        self.assertEqual((row["ask_id"], row["state"], row["answer"],
                          row["unsent_until"]),
                         (ask["ask_id"], "sent", None, None))
        self.assertEqual(datetime.fromisoformat(row["window_ends_at"]),
                         ask["window_ends_at"])
        r = self.client.post(f"/n/{ask['page_token']}/yes")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._holds(c["card"])["ride_back"], [],
                         "an ask the reporter's YES ended is still shown "
                         "as holding the card")

    # ── W-LAPSE ──────────────────────────────────────────────────────────
    def test_W_LAPSE_a_window_that_RAN_OUT_lapses_on_the_row_with_no_wire(
            self):
        """**W-LAPSE — silence past the ratified window ends the ask.**

        *Failure mode:* an ask whose window ran out stays `sent` forever,
        so the card waits on a reporter who will never answer.

        *Construction:* an askable card; after the first red, a fixture ask
        `sent` born past its window (`window_ends_at` a minute before the
        database's `now()`); ONE beat with NO adapter.

        *Surface read:* the ask's state; the card's staged `verification.*`
        and `delivery.*` rows (none new: the lapse is on the row only); the
        lifecycle organ's `ride_back.lapsed` count.

        *σ:* the LAPSE pass skipped — the ask stays `sent`.

        *First red before the build:* `_refused`'s
        `assertEqual(r.status_code, 409)` on the askable card with no ask,
        before any fixture row — 200 today.
        """
        [c] = self._walk("lapse")
        self._refused(c["card"], "ask the reporter first")
        now = self._now()
        ask = self._fixture_ask(
            c, "sent", created_at=now - timedelta(hours=73),
            window_ends_at=now - timedelta(minutes=1),
            provider_ref="SM-fixture", wire="fake")
        seals = [lit for lit, _p in self._staged(c["card"])
                 if lit.startswith(("verification.", "delivery."))]
        out = self._beat()
        self.assertEqual([(a["ask_id"], a["state"])
                          for a in self._asks(c["card"])], [(ask, "lapsed")])
        self.assertEqual([lit for lit, _p in self._staged(c["card"])
                          if lit.startswith(("verification.", "delivery."))],
                         seals, "a lapse sealed something")
        self.assertGreaterEqual(self._counted(out, "lifecycle", "lapsed"), 1)

    # ── W-MOVED · A CARD THAT LEFT WORK_DONE ─────────────────────────────
    def test_W_MOVED_a_card_that_LEFT_work_done_withdraws_its_ask_as_CARD_MOVED(  # noqa: E501
            self):
        """**W-MOVED — an ask on a card that left `('active', 'work_done')`
        is withdrawn by the housekeeping as `card_moved`, visibly, whether
        it was approved or already sent (door 4714 A1; the errata's §1.5b,
        passes 4a and 4b).**

        *Failure mode:* WITHDRAW's moved-card branch omitted or misspelt:
        an approved ask on a moved card ends later under another why, or a
        sent one sits `sent` until its window lapses while every answer is
        refused, and the operator's holds read shows an open ask on a card
        that moved.

        *Construction:* two askable cards. Each is moved by a fixture write
        of `spine.cards.resolve` to `verified_resolved` — a resolve organ 9
        drafts no work order for, on a beat with no proof authority, so no
        terminal runs — then ONE beat with NO adapter, then the holds read;
        the resolve is restored to `work_done` in a `finally`. Leg 1: the
        first ask approved, then its card moved. Leg 2: the second ask
        approved and sent by a wire beat, then its card moved. No overlay is
        engaged, so the SMS distress arm has nothing to nominate.

        *Surface read:* the asks' state and why; the lifecycle organ's
        `ride_back.withdrawn`; the holds read's `ride_back` row.

        *σ:* WITHDRAW's `card_moved` branch dropped from passes 4a and 4b —
        leg 1's ask is withdrawn under another why (or stays `approved`),
        leg 2's stays `sent`; red at the why.

        *First red before the build:* `assertEqual(r.status_code, 200)` on
        the first approval.
        """
        approved, sent = self._walk("moved", "moved")

        def moved(card):
            try:
                self._q("UPDATE spine.cards SET resolve = 'verified_resolved' "
                        "WHERE tenant_id = %s AND card_id = %s", T, card)
                out = self._beat()
                asks = self._asks(card)
                self.assertEqual(len(asks), 1, asks)
                [ask] = asks
                self.assertEqual((ask["state"], ask["why"]),
                                 ("withdrawn", "card_moved"),
                                 "an ask on a card that left work_done was "
                                 "not withdrawn as card_moved")
                self.assertGreaterEqual(
                    self._counted(out, "lifecycle", "withdrawn"), 1)
                self.assertEqual(
                    [(h["ask_id"], h["state"], h["why"])
                     for h in self._holds(card)["ride_back"]],
                    [(ask["ask_id"], "withdrawn", "card_moved")])
            finally:
                self._q("UPDATE spine.cards SET resolve = 'work_done' "
                        "WHERE tenant_id = %s AND card_id = %s", T, card)

        r = self._approve(approved["card"])
        self.assertEqual(r.status_code, 200, r.text)
        moved(approved["card"])
        r = self._approve(sent["card"])
        self.assertEqual(r.status_code, 200, r.text)
        self._beat(self._wire())
        asks = self._asks(sent["card"])
        self.assertEqual(len(asks), 1, asks)
        self.assertEqual(asks[0]["state"], "sent")
        moved(sent["card"])

    # ── N1 · A REPORTER'S NO (replaces W-NO; a checker change) ───────────
    def test_W_NO_a_reporters_NO_is_SEALED_and_REOPENS_the_work(self):
        """**N1 — a reporter's "No" is sealed, shown, and reopens the work
        (rulings 134 and 135; it replaces W-NO, whose assertions of PR-134's
        interim hold are withdrawn — a checker change, its register entry
        drafted in the errata's §8).**

        *Failure mode:* a person's "not fixed" is not sealed, not visible to
        the operator or the maintainer, or does not reopen the work; or the
        reporter is asked again before the next fix (door 4689 A5).

        *Construction:* an askable card; the ask approved and sent; `no` by
        the reporter's page; the holds read; the attestation with a lawful
        weakening; a second approval; each word again on the spent link; a
        beat; the ledger; a beat with the proof authority; the route's
        export through the published verifier in its own process (door 4714
        A7: a stranger can tell a No from silence, v3 §3).

        *Surface read:* the ask row; the staged `verification.negative`
        (payload and actor); the card's axes; the thank-you page; the holds
        read; the attest route's 409 in the STORE's tuple sentence (not
        `_refused`, which asserts the ride-back class: A8); the approve
        route's 409 naming `not_work_done`, and nothing written; the
        refusal's bytes; the lifecycle organ's `ride_back.answered_no`,
        equal to `_answered_no` (its zero half is E1's: E1 sorts first);
        `GET /api/console/cards/{id}/ledger`; the terminal organ's run and
        the card's seals; the verifier's GREEN chain, which carries the
        `verification.negative` fact (actor, answer, count) on this card.

        *σ:* the NO seals but omits the edge — the card stays `work_done`,
        red at the tuple.

        *First red before the build:* `assertEqual(r.status_code, 200)` on
        the approval.
        """
        [c] = self._walk("no")
        card = c["card"]
        r = self._approve(card)
        self.assertEqual(r.status_code, 200, r.text)
        self._beat(self._wire())
        [ask] = self._asks(card)
        self.assertEqual(ask["state"], "sent")
        r = self.client.post(f"/n/{ask['page_token']}/no")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIn(self._flat(self._seated()["thanks"]),
                      self._page(r.text).flat)
        [ask] = self._asks(card)
        self.assertEqual((ask["state"], ask["answer"]), ("answered", "no"))
        self.assertIsNotNone(ask["answered_at"])
        negatives = [p for lit, p in self._staged(card)
                     if lit == "verification.negative"]
        self.assertEqual(len(negatives), 1,
                         "a reporter's No was not sealed exactly once")
        [negative] = negatives
        self.assertEqual(
            {k: negative.get(k) for k in ("class", "leaf", "ask_id",
                                          "answer", "negatives", "_actor")},
            {"class": "reporter_ride_back", "leaf": "access.entrance",
             "ask_id": ask["ask_id"], "answer": "no", "negatives": 1,
             "_actor": {"type": "human",
                        "ref": f"reporter-of:{c['report']}"}})
        self.assertNotIn("escalation_task_id", negative,
                         "a FIRST No opened an escalation")
        self.assertEqual(self._tuple(card),
                         ("active", "in_progress", "protect_complete"),
                         "a reporter's No did not reopen the work")
        self.assertEqual(
            [(h["ask_id"], h["state"], h["answer"])
             for h in self._holds(card)["ride_back"]],
            [(ask["ask_id"], "answered", "no")])
        before = self._tuple(card), self._staged(card)
        r = self._attest(card)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("an attestation expected the card in ('active', "
                      "'work_done')", r.json()["detail"])
        self.assertEqual((self._tuple(card), self._staged(card)), before,
                         "a refused attestation wrote something")
        # NOT ASKED AGAIN BEFORE THE NEXT FIX (door 4689 A5).
        approvals = self._approvals(card)
        r = self._approve(card)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("not_work_done", r.json()["detail"])
        self.assertEqual(
            (self._asks(card), self._approvals(card), self._staged(card)),
            ([ask], approvals, before[1]),
            "a refused approval wrote something")
        ref = self._refusal()
        for word in ("yes", "no", "unsure"):
            self._dead(ask["page_token"], word, ref, get=False)
        self.assertEqual(self._asks(card), [ask], "a spent link moved the ask")
        out = self._beat()
        self.assertEqual(
            out["lifecycle"].get("ride_back", {}).get("answered_no"),
            self._answered_no())
        self._sign_in()
        r = self.client.get(f"/api/console/cards/{card}/ledger")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIn("verification.negative",
                      [e["literal"] for e in r.json()["entries"]],
                      "the operator's ledger does not show the reporter's No")
        self._answer_clocks([card])
        out = self._beat(self._wire(), proof=True)
        self.assertEqual(out["errors"], {}, out)
        self.assertNotIn("unconfigured", out["terminal"])
        self.assertEqual([lit for lit, _p in self._staged(card)
                          if lit == "verification.unobtainable"], [])
        # A STRANGER CAN TELL A NO FROM SILENCE (v3 §3; door 4714 A7): the
        # route's export, GREEN in the published verifier, carries the No.
        from packages.spine.tests import test_living_loop
        _sign, _ca, ca_path = self._authority()
        told = []
        for e in test_living_loop.LivingLoop._skeptic(self, card, ca_path):
            payload = e.get("payload") or {}
            if isinstance(payload, str):
                payload = json.loads(payload)
            if (e["card_id"] == card
                    and e["literal"] == "verification.negative"):
                told.append((e["actor_type"], e["actor_ref"],
                             payload.get("answer"), payload.get("negatives")))
        self.assertEqual(told, [("human", f"reporter-of:{c['report']}", "no",
                                 1)],
                         "the verified export does not carry the reporter's "
                         "No")

    def _next_fix(self, card):
        """THE NEXT FIX, by the product's own road (v3 §1.3): a beat, whose
        organ 9 drafts a new work order for the reopened card, and a named
        human's close of it `done`, which walks `in_progress → work_done`."""
        out = self._beat()
        self.assertEqual(out["errors"], {}, out)
        orders = self._q("SELECT wo_id::text FROM spine.work_orders WHERE "
                         "tenant_id = %s AND card_id = %s AND "
                         "state <> 'closed'", T, card)
        self.assertEqual(len(orders), 1,
                         "organ 9 did not draft exactly one next work order "
                         "for the reopened card")
        [(wo,)] = orders
        self._sign_in()
        r = self.client.post(f"/api/console/work-orders/{wo}/close",
                             json={"cause": "done"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(card)[:2], ("active", "work_done"))

    # ── N2 · ASKED AGAIN AFTER THE NEXT FIX ──────────────────────────────
    def test_W_REASK_after_a_NO_the_NEXT_FIX_asks_the_reporter_AGAIN(self):
        """**N2 — after a No and the next fix, the reporter is asked again
        (ruling 134), under a new approval and a new link.**

        *Failure mode:* after a No the reporter is never asked again, or the
        old link still answers.

        *Construction:* an askable card; the ask approved and sent; `no`;
        the next fix (`_next_fix`: a beat whose organ 9 drafts the next work
        order, and the console close of it `done`); the attestation; the old
        link; a second approval; one beat with the fake wire; `yes` on the
        new link.

        *Surface read:* the attest route's sentence; the old link's bytes;
        the approve route; the wire's record (the second text's link and
        `client_ref`); the asks; the card's axes; the order of the staged
        `verification.negative` and `verification.confirmed`.

        *σ:* the approval refuses when the newest ask is `answered/no` (the
        retired interim rule) — red at the second approval.

        *First red before the build:* `assertEqual(r.status_code, 200)` on
        the first approval.
        """
        [c] = self._walk("reask")
        card = c["card"]
        r = self._approve(card)
        self.assertEqual(r.status_code, 200, r.text)
        self._beat(self._wire())
        [first] = self._asks(card)
        r = self.client.post(f"/n/{first['page_token']}/no")
        self.assertEqual(r.status_code, 200, r.text)
        self._next_fix(card)
        self._refused(card, "ask the reporter first")
        self._dead(first["page_token"], "yes", self._refusal())
        r = self._approve(card)
        self.assertEqual(r.status_code, 200,
                         f"the reporter was not asked again after the next "
                         f"fix: {r.text}")
        wire = self._wire()
        self._beat(wire)
        asks = self._asks(card)
        self.assertEqual(len(asks), 2, asks)
        old, new = asks
        self.assertEqual((old["ask_id"], new["state"]),
                         (first["ask_id"], "sent"))
        self.assertNotEqual(new["page_token"], first["page_token"])
        self.assertEqual(
            [(ref, body.rsplit("/n/", 1)[1]) for to, body, ref in wire.sent
             if to == c["phone"]],
            [(new["ask_id"], new["page_token"])])
        r = self.client.post(f"/n/{new['page_token']}/yes")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(card)[:2],
                         ("active", "verified_resolved"))
        self.assertEqual(
            [lit for lit, _p in self._staged(card) if lit in (
                "verification.negative", "verification.confirmed")],
            ["verification.negative", "verification.confirmed"])

    # ── N3 · THE SECOND NO ESCALATES ─────────────────────────────────────
    def test_W_ESCALATE_the_SECOND_NO_opens_a_clock_a_NAMED_HUMAN_answers(
            self):
        """**N3 — at the second No a named human is made to answer (ruling
        134; the count is PROVISIONAL, 2).**

        *Failure mode:* a second "not fixed" reaches no named human, or the
        reporter is asked a third time before anyone has answered it.

        *Construction:* an askable card; the campus's one fictional on-call
        contact seated (`test_journey_2_operator_accepts.py`'s way); two
        cycles of ask, send, `no` and the next fix between them; one beat
        with an after-hours window; the next fix BEFORE the task is
        answered (door 4689 A8); the approval and the attestation; the
        seat's answer to the task on the stale lane; the approval again. No
        clock on this card is answered by `_answer_clocks` after the walk.

        *Surface read:* `spine.escalation_tasks` and the card's
        `stale_pending`; the staged `verification.negative` payloads; the
        task row read whole (its kind, its card) and the n=2 seal, each
        scanned for the reporter's number, both links and the report's
        words (door 4714 A7);
        `GET /api/console/stale`; the holds read's `open_tasks`; the page
        row filtered by this task's own id (arm 1 pages every open task on
        the campus); the approve route's 409 naming the kind; the attest
        route's escalation sentence; the stale lane's answer.

        *σ:* the count's `>=` made `>` — red at the task assertion.

        *First red before the build:* `assertEqual(r.status_code, 200)` on
        the first approval.
        """
        [c] = self._walk("escalate")
        card = c["card"]
        r = self._approve(card)
        self.assertEqual(r.status_code, 200, r.text)
        self._q("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s) ON CONFLICT (tenant_id) DO NOTHING",
                T, self.ONCALL)
        self._beat(self._wire())
        [first] = self._asks(card)
        r = self.client.post(f"/n/{first['page_token']}/no")
        self.assertEqual(r.status_code, 200, r.text)
        self._next_fix(card)
        r = self._approve(card)
        self.assertEqual(r.status_code, 200, r.text)
        self._beat(self._wire())
        asks = self._asks(card)
        self.assertEqual(len(asks), 2, asks)
        _first, second = asks
        r = self.client.post(f"/n/{second['page_token']}/no")
        self.assertEqual(r.status_code, 200, r.text)
        from packages.spine import ride_back
        self.assertEqual((ride_back.RIDE_BACK_NEGATIVES_BEFORE_ESCALATION,
                          ride_back.ESCALATION_KIND),
                         (2, "ride_back_negatives"))
        tasks = self._q("SELECT task_id::text FROM spine.escalation_tasks "
                        "WHERE tenant_id = %s AND card_id = %s AND "
                        "kind = 'ride_back_negatives' AND resolved_at IS NULL",
                        T, card)
        self.assertEqual(len(tasks), 1,
                         "the second No opened no clock a named human answers")
        [(task,)] = tasks
        self.assertEqual(self._q("SELECT stale_pending FROM spine.cards "
                                 "WHERE tenant_id = %s AND card_id = %s",
                                 T, card), [(True,)])
        self.assertEqual(
            [(p.get("negatives"), p.get("escalation_task_id"))
             for lit, p in self._staged(card)
             if lit == "verification.negative"],
            [(1, None), (2, task)])
        # THE TASK ROW AND THE SECOND SEAL, READ WHOLE (door 4714 A7): the
        # row names its kind and its card, and neither it nor the n=2 seal
        # carries the reporter's number, either link or the report's words.
        rows = self._q("SELECT row_to_json(t)::text FROM "
                       "spine.escalation_tasks t WHERE t.tenant_id = %s "
                       "AND t.task_id = %s", T, task)
        self.assertEqual(len(rows), 1, rows)
        row = json.loads(rows[0][0])
        self.assertEqual((row["kind"], row["card_id"], row["resolved_at"]),
                         ("ride_back_negatives", card, None))
        seals = [p for lit, p in self._staged(card)
                 if lit == "verification.negative" and p.get("negatives") == 2]
        self.assertEqual(len(seals), 1, seals)
        number = c["phone"][-7:]
        secrets = (number, f"{number[:3]}-{number[3:]}",
                   first["page_token"], first["page_token"].replace("-", ""),
                   second["page_token"], second["page_token"].replace("-", ""),
                   "will not open for a wheelchair")
        for where, text in (("the second No's seal", json.dumps(seals[0])),
                            ("the escalation task row", json.dumps(row))):
            for secret in secrets:
                self.assertNotIn(secret, text,
                                 f"a reporter's secret is in {where}")
        self._sign_in()
        lane = self.client.get("/api/console/stale").json()["tasks"]
        self.assertEqual([(t["card_id"], t["kind"]) for t in lane
                          if t["task_id"] == task],
                         [(card, "ride_back_negatives")])
        self.assertEqual([t["kind"] for t in self._holds(card)["open_tasks"]
                          if t["task_id"] == task], ["ride_back_negatives"])
        self._beat(window_at=lambda _now: "after_hours")
        self.assertEqual(
            self._q("SELECT card_id::text, contact_ref FROM spine.pages "
                    "WHERE tenant_id = %s AND subject_kind = "
                    "'escalation_task' AND subject_id = %s", T, task),
            [(card, self.ONCALL)])
        # THE NEXT FIX FIRST (A8): the approval's escalation clause, not its
        # tuple term, is what refuses the third ask.
        self._next_fix(card)
        approvals, staged = self._approvals(card), self._staged(card)
        r = self._approve(card)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("ride_back_negatives", r.json()["detail"])
        self.assertEqual(
            (len(self._asks(card)), self._approvals(card),
             self._staged(card)), (2, approvals, staged),
            "a refused approval wrote something")
        self._refused(card, "a named human answers the escalation first")
        self._sign_in()
        r = self.client.post(f"/api/console/stale/{task}/resolve", json={
            "reason": "the facilities lead walked the entrance with the "
                      "reporter's report in hand"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._q("SELECT stale_pending FROM spine.cards "
                                 "WHERE tenant_id = %s AND card_id = %s",
                                 T, card), [(False,)])
        r = self._approve(card)
        self.assertEqual(r.status_code, 200,
                         f"a named human answered and the reporter still "
                         f"cannot be asked: {r.text}")

    # ── N5 · A SENT ASK STAYS ANSWERABLE ─────────────────────────────────
    def test_W_REOPENED_a_sent_ask_stays_ANSWERABLE_a_NO_is_TAKEN_and_a_YES_is_NOT(  # noqa: E501
            self):
        """**N5 — once sent, an ask stays answerable for its window: a No is
        taken, a Yes is not, while the card's protect track is reopened
        (door 4689 A1; PR-146; PR-149 as corrected by PR-151).**

        *Failure mode:* a person's "not fixed" is dropped because the card's
        protect track reopened after the send; or a Yes is sealed as
        verified on such a card; or the housekeeping withdraws a sent ask
        that is still answerable.

        *Construction:* an askable card; the ask approved and sent. Then the
        protect track is reopened by the errata's SECOND choice, the
        smallest fixture write, in one transaction: an owed
        `spine.audiences` slot at the next `audience_idx`, and `protect =
        'guiding'` — the state `audience_added` writes (`statespec/
        model.py`). The first choice, the correction route then the
        confession route, was not used: it mints and approves a confession
        notice to a harmed person that later beats of this shared campus
        would dispatch, and the errata leaves its cost on this campus
        unmeasured. Then: the page by GET; `yes`; one beat with no adapter;
        `no`.

        *Surface read:* the page's status; the refusal's bytes; the card's
        staged rows; the ask's state; the thank-you page; the staged
        `verification.negative`; the card's axes.

        *σ:* σ1 the NO asks the full `askable` — red at step 4's 200; σ2 a
        YES asks only `receivable` — red at step 2's refusal; σ3 WITHDRAW
        asks the full predicate of a sent ask — red at step 3, the ask
        found `withdrawn`.

        *First red before the build:* `assertEqual(r.status_code, 200)` on
        the approval.
        """
        [c] = self._walk("reopened")
        card = c["card"]
        r = self._approve(card)
        self.assertEqual(r.status_code, 200, r.text)
        self._beat(self._wire())
        [ask] = self._asks(card)
        self.assertEqual(ask["state"], "sent")
        [(owed,)] = self._q("SELECT coalesce(max(audience_idx), -1) + 1 "
                            "FROM spine.audiences WHERE tenant_id = %s AND "
                            "card_id = %s", T, card)
        with self.conn.transaction():
            self._q("INSERT INTO spine.audiences (tenant_id, card_id, "
                    "audience_idx) VALUES (%s, %s, %s)", T, card, owed)
            self._q("UPDATE spine.cards SET protect = 'guiding' "
                    "WHERE tenant_id = %s AND card_id = %s", T, card)
        self.assertEqual(self._tuple(card), ("active", "work_done", "guiding"))
        # 1. the page renders.
        page = self.client.get(f"/n/{ask['page_token']}")
        self.assertEqual(page.status_code, 200, page.text)
        # 2. a YES is refused, and nothing moves.
        staged = self._staged(card)
        self._dead(ask["page_token"], "yes", self._refusal(), get=False)
        self.assertEqual(self._staged(card), staged,
                         "a refused Yes staged something")
        self.assertEqual(self._asks(card), [ask],
                         "a refused Yes moved the ask")
        # 3. the housekeeping leaves a sent ask answerable.
        self._beat()
        self.assertEqual(self._asks(card)[0]["state"], "sent",
                         "the housekeeping withdrew a sent ask that is still "
                         "answerable")
        # 4. a NO is taken, sealed, and reopens the work.
        r = self.client.post(f"/n/{ask['page_token']}/no")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIn(self._flat(self._seated()["thanks"]),
                      self._page(r.text).flat)
        self.assertEqual([lit for lit, _p in self._staged(card)
                          if lit == "verification.negative"],
                         ["verification.negative"])
        [ask] = self._asks(card)
        self.assertEqual((ask["state"], ask["answer"]), ("answered", "no"))
        self.assertEqual(self._tuple(card),
                         ("active", "in_progress", "guiding"))

    # ── W-NW · NO WIRE ───────────────────────────────────────────────────
    def test_W_NW_with_NO_wire_an_unsent_ask_ENDS_and_attestation_is_ACCEPTED(
            self):
        """**W-NW — no adapter, which is every deployment that exists today
        (door 4689 B1; PR-135 A1).**

        *Failure mode:* the refusal holds a card on an ask no text can ever
        carry — the housekeeping gated on the wire, or starved by a failing
        neighbour in its host organ — and the operator's lever is gone.

        *Construction:* two askable cards. The first: the attestation; after
        it, a fixture ask `approved` older than the unsent bound; ONE beat
        with `adapter=None`; the attestation again. The second: the same
        fixture ask; ONE beat with no adapter while the notice sweeper
        raises — `worker.expire_due_notices` replaced by
        `test_living_loop._boom` for that beat and restored in `finally`,
        the incumbent's own "the sweeper is DOWN" leg.

        *Surface read:* the dispatch organ's `unconfigured`; the asks' state
        and why; the lifecycle organ's `ride_back.withdrawn`; the attest
        route; the beat's `errors`.

        *σ:* the NOT_SENT pass removed, or the housekeeping moved into the
        dispatch organ (leg 1); the housekeeping run AFTER the notices' own
        expiry in `_expire` (leg 2).

        *First red before the build:* `_refused`'s
        `assertEqual(r.status_code, 409)` on the first card — 200 today.
        """
        first, second = self._walk("nw", "nw")
        self._refused(first["card"], "ask the reporter first")
        from packages.spine import ride_back, worker
        from packages.spine.tests import test_living_loop
        age = timedelta(seconds=ride_back.UNSENT_ASK_SECONDS + 60)
        ask = self._fixture_ask(first, "approved",
                                created_at=self._now() - age)
        out = self._beat()
        self.assertEqual(set(out["dispatch"]), {"unconfigured"})
        self.assertEqual([(a["ask_id"], a["state"], a["why"])
                          for a in self._asks(first["card"])],
                         [(ask, "withdrawn", "not_sent")])
        self.assertGreaterEqual(self._counted(out, "lifecycle", "withdrawn"),
                                1)
        self._falls_through(first["card"])
        # ── A NEIGHBOUR THAT RAISES DOES NOT STARVE THE HOUSEKEEPING.
        ask = self._fixture_ask(second, "approved",
                                created_at=self._now() - age)
        sweeper = worker.expire_due_notices
        try:
            worker.expire_due_notices = test_living_loop._boom
            out = self._beat()
        finally:
            worker.expire_due_notices = sweeper
        self.assertIn("lifecycle", out["errors"],
                      "the poisoned sweeper did not raise — this leg would "
                      "prove nothing")
        self.assertEqual([(a["ask_id"], a["state"], a["why"])
                          for a in self._asks(second["card"])],
                         [(ask, "withdrawn", "not_sent")])

    # ── W-PRIV · A PRIVACY BOUNDARY ──────────────────────────────────────
    def test_W_PRIV_no_seal_page_or_report_carries_the_NUMBER_the_TOKEN_or_the_WORDS(  # noqa: E501
            self):
        """**W-PRIV — the reporter's number, the link's token and the
        report's words stay where they are (a privacy boundary: ruling 99's
        carve-out).**

        *Failure mode:* the ask, or the reporter's answer, copies the
        reporter's number, the capability or the report's text into a
        permanent seal, an approval, a page, an escalation or a log line.

        *Construction:* two askable cards, one answered YES and one answered
        NO (the NO leg added under rulings 134 and 135): both asks approved;
        a beat with the fake wire; each page by GET; `yes` on the first and
        `no` on the second; a beat that folds them. Scanned, per card: every
        staged and sealed row of the card since its approval (payload and
        actor — for the NO, the `verification.negative` itself), the ask's
        approval row, the ask row itself (its own token aside), the card's
        escalation rows (a single NO opens none; the table is scanned so a
        build that opened one would be read too), the page and the
        thank-you page, and every beat's report.

        *Surface read:* those rows and bytes, as text.

        *σ:* `endpoint` added to the `verification.ride_back_sent` payload;
        and `endpoint` added to the `verification.negative` payload.

        *First red before the build:* `assertEqual(r.status_code, 200)` on
        the first approval.

        **ONE CLAUSE OF THE FIRST BRIEF CANNOT HOLD, AND THIS SAYS WHAT
        DOES.** The page must post its answer to `/n/{token}/{word}` (the
        plan's §1.5d), so the page carries the token in its three
        `formaction` targets. What is witnessed instead: the token appears
        in the page NOWHERE ELSE. And `report.received` seals the reporter's
        number as its actor (`intake/intake.py`, before this unit), so the
        scan starts at the approval, not at the report.
        """
        answered = self._walk("priv", "priv")
        marks = {c["card"]: self._q(
            "SELECT (SELECT coalesce(max(staging_seq), 0) FROM "
            "spine.event_staging WHERE tenant_id = %s AND card_id = %s), "
            "(SELECT coalesce(max(seq), 0) FROM spine.events WHERE "
            "tenant_id = %s AND card_id = %s)",
            T, c["card"], T, c["card"])[0] for c in answered}
        r = self._approve(answered[0]["card"])
        self.assertEqual(r.status_code, 200, r.text)
        r = self._approve(answered[1]["card"])
        self.assertEqual(r.status_code, 200, r.text)
        beats = [self._beat(self._wire())]
        seen = []
        for c, word in zip(answered, ("yes", "no")):
            [ask] = self._asks(c["card"])
            page = self.client.get(f"/n/{ask['page_token']}")
            self.assertEqual(page.status_code, 200, page.text)
            thanks = self.client.post(f"/n/{ask['page_token']}/{word}")
            self.assertEqual(thanks.status_code, 200, thanks.text)
            seen.append((c, ask, page, thanks))
        beats.append(self._beat())
        self.assertEqual([lit for lit, _p in self._staged(answered[1]["card"])
                          if lit == "verification.negative"],
                         ["verification.negative"],
                         "the NO leg sealed no `verification.negative` to "
                         "scan")
        for c, ask, page, thanks in seen:
            card, token = c["card"], ask["page_token"]
            staged_mark, sealed_mark = marks[card]
            targets = [f for f, _label in self._page(page.text).buttons]
            self.assertEqual(len(targets), 3)
            self.assertTrue(all(token in f for f in targets), targets)
            rest = page.text
            for target in targets:
                rest = rest.replace(target, "")
            [(row,)] = self._q("SELECT row_to_json(a)::text FROM "
                               "spine.ride_back_asks a WHERE a.tenant_id = %s "
                               "AND a.ask_id = %s", T, ask["ask_id"])
            row = json.loads(row)
            self.assertEqual(row.pop("page_token"), token)
            surfaces = {
                "the card's staged rows since the approval": json.dumps(
                    self._q("SELECT literal, payload FROM spine.event_staging "
                            "WHERE tenant_id = %s AND card_id = %s AND "
                            "staging_seq > %s", T, card, staged_mark),
                    default=str),
                "the card's sealed rows since the approval": json.dumps(
                    self._q("SELECT literal, payload, actor_type, actor_ref "
                            "FROM spine.events WHERE tenant_id = %s AND "
                            "card_id = %s AND seq > %s",
                            T, card, sealed_mark), default=str),
                "the ask's approval": json.dumps(self._q(
                    "SELECT approver_ref, reason, artifact FROM "
                    "spine.approvals WHERE tenant_id = %s AND "
                    "approval_id = %s", T, ask["approval_id"]), default=str),
                "the card's escalation rows": json.dumps(self._q(
                    "SELECT row_to_json(t)::text FROM spine.escalation_tasks "
                    "t WHERE t.tenant_id = %s AND t.card_id = %s",
                    T, card), default=str),
                "the page, its three answer targets aside": rest,
                "the thank-you page": thanks.text,
                "the beats' reports": json.dumps(beats, default=str),
            }
            number = c["phone"][-7:]
            secrets = {"the reporter's number": number,
                       "the reporter's number, dashed":
                           f"{number[:3]}-{number[3:]}",
                       "the token": token,
                       "the token, bare": token.replace("-", ""),
                       "the report's words": "will not open for a wheelchair"}
            for where, text in surfaces.items():
                for what, secret in secrets.items():
                    self.assertNotIn(secret, text,
                                     f"{what} is in {where} ({card})")
            for what in ("the reporter's number",
                         "the reporter's number, dashed",
                         "the report's words"):
                self.assertNotIn(secrets[what], json.dumps(row, default=str),
                                 f"{what} is on the ask's own row ({card})")

    # ── W-QUIET ──────────────────────────────────────────────────────────
    def test_W_QUIET_the_ask_honours_the_RATIFIED_quiet_hours(self):
        """**W-QUIET — the ask honours the ratified quiet hours (PR-135 A5;
        Q-32; `notify/cascade.py`). This witness's design is the
        orchestrator's, not the planner's, and no plan door has read it.**

        *Failure mode:* a routine question texted at three in the morning;
        or a night that quietly turns every approved ask into an
        attestation because the unsent bound ran while the window held it.

        *Construction:* two askable cards. The first's ask approved. The
        ratified window is moved so the database's own `now()` falls inside
        it, by the incumbent fixture that moves it
        (`test_cascade_wire.CascadeWire._set_quiet`; no clock override). Leg
        2: a fixture ask `approved`, older than the unsent bound, on the
        second card; ONE beat with no adapter (the housekeeping alone). Leg
        1: ONE beat with the fake wire. Leg 3: the window moved off the
        present; ONE beat; one more beat. The window is moved off the
        present again in `finally`.

        *Surface read:* the wire's record (per `client_ref`); the asks'
        state; the dispatch organ's `ride_back.quiet_hours` count.

        *σ:* the send's quiet-window check skipped (leg 1 sends); the unsent
        bound run from the ask's creation alone (leg 2 withdraws).

        *First red before the build:* `assertEqual(r.status_code, 200)` on
        the first card's approval.
        """
        from packages.spine.tests import test_cascade_wire
        held, old = self._walk("quiet", "quiet")
        r = self._approve(held["card"])
        self.assertEqual(r.status_code, 200, r.text)
        from packages.spine import ride_back
        [ask] = self._asks(held["card"])
        try:
            test_cascade_wire.CascadeWire._set_quiet(self, True)
            stale = self._fixture_ask(
                old, "approved", created_at=self._now() - timedelta(
                    seconds=ride_back.UNSENT_ASK_SECONDS + 60))
            self._beat()
            self.assertEqual([(a["ask_id"], a["state"])
                              for a in self._asks(old["card"])],
                             [(stale, "approved")],
                             "the unsent bound ran inside the quiet window")
            wire = self._wire()
            out = self._beat(wire)
            self.assertEqual([s for s in wire.sent if s[0] == held["phone"]],
                             [], "the ask was texted inside quiet hours")
            self.assertEqual(self._asks(held["card"])[0]["state"], "approved")
            self.assertGreaterEqual(
                self._counted(out, "dispatch", "quiet_hours"), 1)
            test_cascade_wire.CascadeWire._set_quiet(self, False)
            wire = self._wire()
            self._beat(wire)
            self.assertEqual([ref for _to, _b, ref in wire.sent
                              if ref == ask["ask_id"]], [ask["ask_id"]])
            self.assertEqual(self._asks(held["card"])[0]["state"], "sent")
            wire = self._wire()
            self._beat(wire)
            self.assertEqual([ref for _to, _b, ref in wire.sent
                              if ref == ask["ask_id"]], [],
                             "one ask was texted twice")
        finally:
            test_cascade_wire.CascadeWire._set_quiet(self, False)

    # ── W-RACE · THE SECOND APPROVAL ─────────────────────────────────────
    def test_W_RACE_two_APPROVALS_at_once_make_ONE_ask(self):
        """**W-RACE — two named operators approving one card at once make
        exactly one ask.**

        *Failure mode:* two asks, two approvals, two texts to one person.

        *Construction:* an askable card; two signed-in seats; the test holds
        the card's row lock, sends both approvals from two threads, polls
        `pg_stat_activity` until both wait on a lock (bounded 10 s, or both
        threads done), then releases.

        *Surface read:* the two statuses; the ask rows; the card's approval
        rows; the staged `verification.class_selected` rows; how many
        waiters were seen.

        *σ:* the partial unique index (one open ask per card) dropped — the
        index is the one fence, so both answer 200.

        *First red before the build:* `assertEqual(sorted(statuses),
        [200, 409])`.
        """
        import threading
        import time

        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        [c] = self._walk("race")
        card = c["card"]
        approvals, staged = self._approvals(card), self._staged(card)
        seats = []
        for _ in range(2):
            seat = TestClient(app)
            r = seat.post("/api/console/session/login",
                          json={"handle": HANDLE, "password": PW})
            self.assertEqual(r.status_code, 200, r.text)
            seats.append(seat)
        statuses, threads, seen = [], [], 0
        holder = psycopg.connect(db_util.DSN)
        try:
            with holder.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T,))
                cur.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                            "AND card_id = %s FOR UPDATE", (T, card))
            threads = [threading.Thread(
                target=lambda s=s: statuses.append(
                    self._approve(card, s).status_code)) for s in seats]
            for t in threads:
                t.start()
            deadline = time.monotonic() + 10
            while (time.monotonic() < deadline
                   and any(t.is_alive() for t in threads)):
                [(seen,)] = self._q(
                    "SELECT count(*) FROM pg_stat_activity WHERE "
                    "datname = current_database() AND "
                    "wait_event_type = 'Lock'")
                if seen >= 2:
                    break
                time.sleep(0.05)
        finally:
            holder.commit()
            holder.close()
        for t in threads:
            t.join(30)
        self.assertEqual(sorted(statuses), [200, 409])
        self.assertGreaterEqual(seen, 2, "the two approvals never waited on "
                                         "one lock — no race was run")
        self.assertEqual(len(self._asks(card)), 1)
        self.assertEqual(self._approvals(card), approvals + 1)
        self.assertEqual(
            len([lit for lit, _p in self._staged(card)
                 if lit == "verification.class_selected"]),
            len([lit for lit, _p in staged
                 if lit == "verification.class_selected"]) + 1)

    # ── W-RECOVER ────────────────────────────────────────────────────────
    def test_W_RECOVER_a_send_that_DIED_mid_wire_becomes_AMBIGUOUS_and_is_never_resent(  # noqa: E501
            self):
        """**W-RECOVER — a worker that died between claiming an ask and
        recording the wire's answer leaves an ask the housekeeping ends as
        `outcome_ambiguous`, sealed, and never sends again.**

        *Failure mode:* an ask stuck in `sending` forever (a hold with no
        end), or re-sent — a second text to a person who may have one.

        *Construction:* an askable card; after the first red, a fixture ask
        `sending` whose `sending_at` is older than the stale bound; ONE beat
        with NO adapter; then one beat WITH the fake wire.

        *Surface read:* the ask's state and window; the staged
        `verification.ride_back_sent` (`outcome: outcome_ambiguous`,
        `recovered: true`); the lifecycle organ's `ride_back.recovered`; the
        wire's record.

        *σ:* the RECOVER comparison inverted — the ask stays `sending`.

        *First red before the build:* `_refused`'s
        `assertEqual(r.status_code, 409)` on the askable card with no ask,
        before any fixture row — 200 today.
        """
        [c] = self._walk("recover")
        self._refused(c["card"], "ask the reporter first")
        from packages.spine import ride_back
        now = self._now()
        ask = self._fixture_ask(
            c, "sending", claimant="fixture-claimant",
            created_at=now - timedelta(
                seconds=ride_back.STALE_SENDING_SECONDS + 120),
            sending_at=now - timedelta(
                seconds=ride_back.STALE_SENDING_SECONDS + 60))
        hours = self._window_hours()
        before = self._now()
        out = self._beat()
        after = self._now()
        [row] = self._asks(c["card"])
        self.assertEqual((row["ask_id"], row["state"]),
                         (ask, "outcome_ambiguous"))
        self.assertTrue(before + timedelta(hours=hours)
                        <= row["window_ends_at"]
                        <= after + timedelta(hours=hours))
        self.assertEqual(
            [(p.get("ask_id"), p.get("outcome"), p.get("recovered"))
             for lit, p in self._staged(c["card"])
             if lit == "verification.ride_back_sent"],
            [(ask, "outcome_ambiguous", True)])
        self.assertGreaterEqual(self._counted(out, "lifecycle", "recovered"),
                                1)
        wire = self._wire()
        self._beat(wire)
        self.assertEqual([s for s in wire.sent if s[0] == c["phone"]], [],
                         "a recovered ask was texted again")
        self.assertEqual(self._asks(c["card"])[0]["state"],
                         "outcome_ambiguous")

    # ── W-STOP · CONSENT ─────────────────────────────────────────────────
    def test_W_STOP_a_STOP_governs_TEXTS_never_the_reporters_own_CLICK(self):
        """**W-STOP — consent, as PR-135 (A2) reads it, in two legs.**

        *Failure mode:* (1) a person who texted STOP is texted anyway, or
        the housekeeping's withdraw pass pre-empts the send's own consent
        refusal and the row says the wrong thing; (2) a STOP after the ask
        was sent kills the link the reporter already holds.

        *Construction:* two askable cards with two reporters. Leg 1: the
        first ask approved; STOP texted by that reporter through the SMS
        route; the second ask approved; ONE beat with the fake wire; the
        first card's attestation. Leg 2: the second reporter's text went out
        on that beat; STOP texted by the second reporter; a beat with no
        adapter (the housekeeping); the reporter's `yes`.

        *Surface read:* the wire's record; the asks' state and why; the
        first card's staged `verification.*`/`delivery.*` rows; the attest
        route; the page's answer; the second card's axes and seal.

        *σ:* consent skipped at the send's first transaction (leg 1 texts);
        consent asked by the WITHDRAW pass of a sent ask (leg 2's link
        dies).

        *First red before the build:* `assertEqual(r.status_code, 200)` on
        the first approval.
        """
        first, second = self._walk("stop1", "stop2")
        r = self._approve(first["card"])
        self.assertEqual(r.status_code, 200, r.text)
        stop = self.client.post("/webhooks/sms/inbound", json={
            "from_number": first["phone"], "body": "STOP"})
        self.assertEqual(stop.json()["disposition"], "consent", stop.text)
        r = self._approve(second["card"])
        self.assertEqual(r.status_code, 200, r.text)
        seals = [lit for lit, _p in self._staged(first["card"])
                 if lit.startswith(("verification.", "delivery."))]
        wire = self._wire()
        self._beat(wire)
        # ── LEG 1: STOPped before the send → no bytes, `suppressed`.
        self.assertEqual([s for s in wire.sent if s[0] == first["phone"]],
                         [], "a person who texted STOP was texted")
        [ask] = self._asks(first["card"])
        self.assertEqual((ask["state"], ask["why"]),
                         ("suppressed", "opted_out"))
        self.assertEqual([lit for lit, _p in self._staged(first["card"])
                          if lit.startswith(("verification.", "delivery."))],
                         seals, "a suppressed ask sealed something")
        self._falls_through(first["card"])
        # ── LEG 2: STOPped after the send → the link still works.
        [ask] = self._asks(second["card"])
        self.assertEqual(
            [ref for to, _b, ref in wire.sent if to == second["phone"]],
            [ask["ask_id"]])
        stop = self.client.post("/webhooks/sms/inbound", json={
            "from_number": second["phone"], "body": "STOP"})
        self.assertEqual(stop.json()["disposition"], "consent", stop.text)
        self._beat()
        self.assertEqual(self._asks(second["card"])[0]["state"], "sent",
                         "a STOP withdrew the link the reporter holds")
        r = self.client.post(f"/n/{ask['page_token']}/yes")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(second["card"])[:2],
                         ("active", "verified_resolved"))
        self.assertEqual(
            [p.get("class") for lit, p in self._staged(second["card"])
             if lit == "verification.confirmed"], ["reporter_ride_back"])

    # ── W-TOK · ONE REFUSAL SHAPE ────────────────────────────────────────
    def test_W_TOK_every_DEAD_token_gets_the_UNKNOWN_tokens_answer_BYTE_for_BYTE(  # noqa: E501
            self):
        """**W-TOK — one refusal shape: no token the page cannot answer is
        told apart from one that never existed (no oracle).**

        *Failure mode:* a spent, expired, forged, non-fictional, moved-card
        or bad-word link answers differently from an unknown one — or is
        answered at all, writing a verdict onto a card it cannot move; or an
        overlay-engaged card's page refuses the No it must take.

        *Construction:* three askable cards: one ask approved and sent and
        kept live; one approved, sent and spent by `yes`; on the third, a
        fixture ask `sent` born past its window. Refused, each by GET and by
        POST: an unknown token; a forged one (the live token with its last
        hex digit changed — UUID-shaped, since a non-UUID is a 422 today and
        after); the spent one; the expired one; the live one while the
        campus is flipped non-synthetic (restored in `finally`). Refused by
        POST: a bad word on the live token. The live token is shown
        answering before and after the flip, so each refusal is the
        condition's own. Then two legs on the live card, each a fixture
        write restored in a `finally` before any beat (no `engaged` card of
        texts outlives the leg — the SMS distress arm would nominate it):
        (a) the overlay engaged — the page RENDERS (a No would be taken:
        `receivable` has no overlay term) and a `yes` gets the unknown
        token's bytes (a Yes needs the whole predicate); (b) the card's
        `resolve` moved to `in_progress`, the smallest write that takes it
        off `('active', 'work_done')` — the page and every word get the
        unknown token's bytes.

        *Surface read:* each response's status, body and headers against
        today's unknown-token response (itself pinned: 404,
        `{"detail":"no such notice page"}`); every staged row, ask and
        approval before and after.

        *σ:* ~~the window clause dropped from the answer's live-ask filter —
        the expired link's `yes` is accepted~~ **the window read dropped from
        BOTH places a live ask is read — the unlocked first read
        (`_LIVE_TOKEN`) and `receivable` — → RED at `_dead`'s GET: the
        expired link's page is served; dropping either alone stays green
        (maker 4718, door 4720, 2026-09-30; restated in words only by maker
        4721)**; and the page's GET asks the whole `askable` — leg (a)'s
        page refuses.

        *First red before the build:* `assertEqual(r.status_code, 200)` on
        the first approval.

        **Revised under PR-146 (door 4689 A1).** The first round required a
        moved card's GET to be refused; the page now renders wherever a No
        would be taken (`receivable`: a live ask, a fictional campus, an
        unshielded `('active', 'work_done')` card), so an overlay-engaged
        card's page renders and only its Yes is refused, while a card that
        left `work_done` refuses everything. A bad word is POST-only:
        `GET /n/{token}/{word}` is the console's SPA fallback by the
        incumbent's own design (`api/app.py`, `_MACHINE_PREFIXES`), not a
        token page.
        """
        live, spent, late = self._walk("tok", "tok", "tok")
        ref = self._refusal()
        self.assertEqual(ref[:2], (404, b'{"detail":"no such notice page"}'))
        for c in (live, spent):
            r = self._approve(c["card"])
            self.assertEqual(r.status_code, 200, r.text)
        self._beat(self._wire())
        [on], [used] = self._asks(live["card"]), self._asks(spent["card"])
        self.assertEqual((on["state"], used["state"]), ("sent", "sent"))
        r = self.client.post(f"/n/{used['page_token']}/yes")
        self.assertEqual(r.status_code, 200, r.text)
        now = self._now()
        self._fixture_ask(late, "sent", created_at=now - timedelta(hours=73),
                          window_ends_at=now - timedelta(minutes=1),
                          provider_ref="SM-fixture", wire="fake")
        [expired] = self._asks(late["card"])
        token = on["page_token"]
        self.assertEqual(self.client.get(f"/n/{token}").status_code, 200)
        written = self._written()
        forged = token[:-1] + ("0" if token[-1] != "0" else "1")
        for dead, word in ((str(uuid.uuid4()), "yes"), (forged, "yes"),
                           (used["page_token"], "no"),
                           (expired["page_token"], "yes")):
            self._dead(dead, word, ref)
        self._dead(token, "maybe", ref, get=False)
        try:
            self._synthetic(False)
            self._dead(token, "yes", ref)
        finally:
            self._synthetic(True)
        self.assertEqual(self.client.get(f"/n/{token}").status_code, 200,
                         "the live token stopped answering for a reason "
                         "that is not the one under test")
        try:
            self._overlay(live["card"], "engaged")
            self.assertEqual(self.client.get(f"/n/{token}").status_code, 200,
                             "an overlay-engaged card's page refused the No "
                             "it must take")
            self._dead(token, "yes", ref, get=False)
        finally:
            self._overlay(live["card"], "none")
        try:
            self._q("UPDATE spine.cards SET resolve = 'in_progress' "
                    "WHERE tenant_id = %s AND card_id = %s", T, live["card"])
            self._dead(token, "yes", ref)
            for word in ("no", "unsure"):
                self._dead(token, word, ref, get=False)
        finally:
            self._q("UPDATE spine.cards SET resolve = 'work_done' "
                    "WHERE tenant_id = %s AND card_id = %s", T, live["card"])
        self.assertEqual(self._written(), written,
                         "a refused link wrote something")

    # ── W-UNSURE ─────────────────────────────────────────────────────────
    def test_W_UNSURE_I_cant_tell_is_recorded_ONCE_and_seals_NOTHING(self):
        """**W-UNSURE — "I can't tell from here" is written once on the row,
        seals nothing, and leaves the window running.**

        *Failure mode:* the third answer is read as a YES (a verification
        nobody gave), as a NO, or spends the link.

        *Construction:* an askable card; the ask approved and sent; `unsure`
        twice; then `yes`.

        *Surface read:* the card's staged rows; the ask's state, answer and
        `unsure_at`; the card's axes.

        *σ:* `unsure` routed into the WHOLE yes branch (PR-135 A7) — the
        first `unsure` confirms the card.

        *First red before the build:* `assertEqual(r.status_code, 200)` on
        the approval.
        """
        [c] = self._walk("unsure")
        card = c["card"]
        r = self._approve(card)
        self.assertEqual(r.status_code, 200, r.text)
        self._beat(self._wire())
        [ask] = self._asks(card)
        staged = self._staged(card)
        r = self.client.post(f"/n/{ask['page_token']}/unsure")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._staged(card), staged,
                         "\"I can't tell from here\" staged something")
        [once] = self._asks(card)
        self.assertEqual((once["state"], once["answer"]), ("sent", None))
        self.assertIsNotNone(once["unsure_at"])
        self.assertEqual(self._tuple(card)[:2], ("active", "work_done"))
        r = self.client.post(f"/n/{ask['page_token']}/unsure")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._asks(card), [once],
                         "a second \"I can't tell\" moved the row")
        r = self.client.post(f"/n/{ask['page_token']}/yes")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(card)[:2],
                         ("active", "verified_resolved"))
        self.assertEqual([lit for lit, _p in self._staged(card)
                          if lit == "verification.confirmed"],
                         ["verification.confirmed"])

    # ── W-WHO ────────────────────────────────────────────────────────────
    def test_W_WHO_the_ask_is_REFUSED_where_the_reporter_is_not_ALONE_or_the_card_is_not_PLAIN(  # noqa: E501
            self):
        """**W-WHO — the ask is refused where the promotion rule says the
        reporter is not the one to ask.**

        *Failure mode:* a text to a reporter on a card under a live
        emergency, a shielded (elevated) card, a card with two reporters, a
        card whose people were never assessed, or — ruling 137 — to a number
        the intake did not match to a member.

        *Construction:* four walked cards. On the first, the overlay engaged
        (a fixture write), the approval, the overlay restored in a `finally`
        with no beat between (no `engaged` card of texts is left for the SMS
        distress arm to nominate); its report elevated (a fixture write, the
        column 0006 leaves mutable), the approval, the report restored —
        then the approval that must succeed, the control that the card was
        otherwise askable. On the second, a second report inserted. The
        third reports on the entrance nobody is mapped to (no audience
        estimate). The fourth is texted from a number no live contact on the
        roster carries, so the intake records `endpoint_matched: false`;
        then a fixture roster write seats that person's SMS contact at the
        number, so every later term holds and only the match refuses.

        *Surface read:* the approve route's status (and, for the fourth, its
        sentence naming `number_unmatched`); the report's provenance; the
        card's asks, approvals and staged rows (nothing written by a
        refusal).

        *σ:* the elevated clause dropped from `askable()` — the elevated
        card's approval answers 200; and the match term dropped — the
        fourth card's approval answers 200.

        *First red before the build:* `assertEqual(r.status_code, 409)` on
        the first refusal — the route does not exist yet.
        """
        plain, crowded, nobody, unmatched = self._walk(
            "who", "who", "empty", self.UNMATCHED)

        def refused(card, why, term=None):
            approvals, staged = self._approvals(card), self._staged(card)
            r = self._approve(card)
            self.assertEqual(r.status_code, 409, f"{why}: {r.text}")
            if term is not None:
                self.assertIn(term, r.json()["detail"], why)
            self.assertEqual((self._asks(card), self._approvals(card),
                              self._staged(card)), ([], approvals, staged),
                             f"{why}: a refused approval wrote something")

        try:
            self._overlay(plain["card"], "engaged")
            refused(plain["card"], "a live emergency overlay")
        finally:
            self._overlay(plain["card"], "none")
        # Pre-routing elevated card (implicated_refs IS NULL): W6-3 fails
        # closed with flat 404 (no 409 elevated existence oracle).
        from packages.spine.api import console_api
        self._q("UPDATE spine.reports SET shield_level = %s WHERE "
                "tenant_id = %s AND card_id = %s", "elevated", T,
                plain["card"])
        pre_approvals, pre_staged = (
            self._approvals(plain["card"]), self._staged(plain["card"]))
        r_pre = self._approve(plain["card"])
        self.assertEqual(r_pre.status_code, 404,
                         f"pre-routing elevated card: {r_pre.text}")
        self.assertEqual(r_pre.json(), {"detail": console_api._FLAT_MISS})
        self.assertEqual((self._asks(plain["card"]),
                          self._approvals(plain["card"]),
                          self._staged(plain["card"])),
                         ([], pre_approvals, pre_staged),
                         "a refused pre-routing approval wrote something")
        # Routed elevated card with disjoint implicated_refs: non-implicated
        # approver reaches askable()'s 409 elevated refusal.
        self._q("UPDATE spine.cards SET implicated_refs = %s WHERE "
                "tenant_id = %s AND card_id = %s", ["other-operator"], T,
                plain["card"])
        refused(plain["card"], "an elevated report", term="elevated")
        # `spine.cards.implicated_refs` is monotonic (#2176), so the restored
        # default-shield control keeps disjoint `["other-operator"]`.
        self._q("UPDATE spine.reports SET shield_level = %s WHERE "
                "tenant_id = %s AND card_id = %s", "default", T,
                plain["card"])
        r = self._approve(plain["card"])
        self.assertEqual(r.status_code, 200,
                         f"the control: the same card, restored, was not "
                         f"askable — {r.text}")
        self._q("INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "shield_level, content_text, provenance, intake_priority) "
                "VALUES (%s, %s, 'member_sms', %s, 'unverified', 'default', "
                "'the same entrance, from another phone', '{}', 'normal')",
                T, crowded["card"], self.SECOND)
        refused(crowded["card"], "a second report")
        refused(nobody["card"], "nobody beyond the reporter and no audience "
                                "estimate")
        # RULING 137: before any real wire, a texter is asked only at a
        # number the intake matched to a member.
        self.assertEqual(self._q(
            "SELECT provenance->>'endpoint_matched' FROM spine.reports "
            "WHERE tenant_id = %s AND card_id = %s", T, unmatched["card"]),
            [("false",)])
        self._q("INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s, %s, 'sms', %s, 'sis.contacts', %s, %s)", T,
                self.SLOTS[self.UNMATCHED][2], unmatched["phone"],
                self.STORY - timedelta(hours=1), self.STORY)
        refused(unmatched["card"], "a number the intake did not match",
                "number_unmatched")

    # ── W-WITHDRAW ───────────────────────────────────────────────────────
    def test_W_WITHDRAW_a_card_that_MOVED_withdraws_its_ask_VISIBLY(self):
        """**W-WITHDRAW — an ask on a card that changed is withdrawn by the
        housekeeping, with its why, where an operator can see it — and a
        sent one is withdrawn only for the few reasons that end a No too.**

        *Failure mode:* a human-approved send cancelled silently, or sent to
        a reporter whose report is now shielded; or a sent ask left
        answerable on a shielded card.

        *Construction:* two askable cards. Leg 1: the first ask approved;
        the card's report elevated by the fixture idiom W-AT uses (a write
        to `spine.reports.shield_level`, a column 0006 declares mutable);
        ONE beat with NO adapter. Leg 2: the second ask approved and sent by
        a beat; its report elevated the same way; ONE beat with NO adapter;
        `no` on its link. (Revised under the errata: the first round engaged
        an overlay, which leaves an `engaged` card of texts for the SMS
        distress arm to nominate, and an overlay no longer withdraws a sent
        ask.)

        *Surface read:* the asks' state and why; the lifecycle organ's
        `ride_back.withdrawn`; the holds read's `ride_back` row; the
        refusal's bytes.

        *σ:* leg 1, the WITHDRAW pass skipped — the ask stays `approved`;
        leg 2, `receivable` drops its shield term — the ask stays `sent`.

        *First red before the build:* `assertEqual(r.status_code, 200)` on
        the first approval.
        """
        approved, sent = self._walk("withdraw", "withdraw")
        r = self._approve(approved["card"])
        self.assertEqual(r.status_code, 200, r.text)
        self._q("UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND card_id = %s", T, approved["card"])
        out = self._beat()
        [ask] = self._asks(approved["card"])
        self.assertEqual((ask["state"], ask["why"]),
                         ("withdrawn", "not_askable:elevated"))
        self.assertGreaterEqual(self._counted(out, "lifecycle", "withdrawn"),
                                1)
        self.assertEqual([(h["ask_id"], h["state"], h["why"]) for h in
                          self._holds(approved["card"])["ride_back"]],
                         [(ask["ask_id"], "withdrawn",
                           "not_askable:elevated")])
        # ── LEG 2: A SENT ASK ON A CARD NOW SHIELDED.
        r = self._approve(sent["card"])
        self.assertEqual(r.status_code, 200, r.text)
        self._beat(self._wire())
        [ask] = self._asks(sent["card"])
        self.assertEqual(ask["state"], "sent")
        self._q("UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND card_id = %s", T, sent["card"])
        self._beat()
        asks = self._asks(sent["card"])
        self.assertEqual(len(asks), 1, asks)
        [gone] = asks
        self.assertEqual((gone["state"], gone["why"]),
                         ("withdrawn", "not_askable:elevated"),
                         "a sent ask stayed answerable on a shielded card")
        self._dead(ask["page_token"], "no", self._refusal(), get=False)

    # ── W-WORDS ──────────────────────────────────────────────────────────
    def test_W_WORDS_ARE_the_SEATED_words_byte_for_byte_on_a_page_a_person_can_use(  # noqa: E501
            self):
        """**W-WORDS — every word a reporter reads is the founder's, byte for
        byte, on a page built for a person.**

        *Failure mode:* a sentence the founder did not seat reaches a
        person; a question another leaf's; a page that a screen reader or a
        phone cannot use; the incumbent page's protections dropped; a page
        whose design he has not locked presented without the mark the hand
        reads ruling 147 to give a member page.

        *Construction:* an askable card; the ask approved; the words module
        read against the seated file ON DISK (§1: the SMS, the lead, the
        twelve questions, the three answers, the thank-you) and the map's
        twelve ride-back leaves; one beat with the fake wire; the page.

        *Surface read:* `packages.spine.ride_back`'s constants (with
        `DRAFT_MARK`); the text as sent; the page's headers, `lang`,
        `<title>`, `<legend>`, buttons, form method, scripts and words —
        among them "DRAFT, not locked".

        *σ:* one byte of any constant; the mark dropped from the page.

        *First red before the build:* `assertEqual(r.status_code, 200)` on
        the approval.
        """
        [c] = self._walk("words")
        r = self._approve(c["card"])
        self.assertEqual(r.status_code, 200, r.text)
        from packages.spine import ride_back
        seated = self._seated()
        self.assertEqual((len(seated["questions"]), len(seated["buttons"])),
                         (12, 3), "the seated file did not read as §1")
        self.assertEqual(ride_back.SMS, seated["sms"])
        self.assertEqual(ride_back.LEAD, seated["lead"])
        self.assertEqual(ride_back.QUESTIONS, seated["questions"])
        self.assertEqual(ride_back.BUTTONS, seated["buttons"])
        self.assertEqual(ride_back.THANKS, seated["thanks"])
        self.assertEqual(
            set(seated["questions"]),
            {leaf for (leaf,) in self._q(
                "SELECT leaf FROM spine.verification_map WHERE "
                "release_id = 'issue-taxonomy/v0' AND "
                "default_class = 'reporter_ride_back'")})
        wire = self._wire()
        self._beat(wire)
        [ask] = self._asks(c["card"])
        self.assertEqual(
            [body for to, body, _ref in wire.sent if to == c["phone"]],
            [seated["sms"].replace("{place}", c["label"]) + "\n"
             + self._base() + "/n/" + ask["page_token"]])
        page = self.client.get(f"/n/{ask['page_token']}")
        self.assertEqual(page.status_code, 200, page.text)
        self.assertEqual({h: page.headers.get(h) for h in self.HEADERS},
                         self.HEADERS)
        read = self._page(page.text)
        question = seated["questions"]["access.entrance"]
        self.assertEqual((read.lang, read.title, read.legend),
                         ("en", question, question))
        self.assertEqual(
            [(target.rsplit("/", 1)[-1], label)
             for target, label in read.buttons],
            list(seated["buttons"].items()))
        self.assertIn("post", read.forms)
        self.assertEqual(read.scripts, 0)
        safety = self._flat(seated["sms"].split(". ", 1)[0] + ".")
        lead = self._flat(seated["lead"].replace("{place}", c["label"]))
        self.assertIn(safety, read.flat)
        self.assertIn(lead, read.flat)
        self.assertLess(read.flat.index(safety), read.flat.index(lead),
                        "the emergency line is not the page's first line")
        # The hand's reading of ruling 147: a member page carries the
        # operator screens' mark until his member design round.
        self.assertEqual(ride_back.DRAFT_MARK, self.DRAFT_MARK)
        self.assertIn(self._flat(self.DRAFT_MARK), read.flat,
                      "the reporter's page does not carry the mark "
                      "'DRAFT, not locked'")

    # ── W-WORDS-CHANGED (sorts last: it puts a new release in force) ─────
    def test_W_WORDS_CHANGED_new_words_under_an_old_approval_are_NEVER_sent(
            self):
        """**W-WORDS-CHANGED — a named human approved these words; other
        words are never sent under that approval.**

        *Failure mode:* the place's name changes between the approval and
        the send, and the reporter is texted words nobody approved.

        *Construction:* an askable card; the ask approved; a new graph
        release put in force — every node and edge copied, the entrance
        relabelled (this test sorts last, and the stub model follows the
        release in force); ONE beat with the fake wire.

        *Surface read:* the wire's record; the ask's state and why.

        *σ:* the send's words-hash re-check skipped — the new words are
        sent.

        *First red before the build:* `assertEqual(r.status_code, 200)` on
        the approval.
        """
        cls = type(self)
        [c] = self._walk("wchg")
        r = self._approve(c["card"])
        self.assertEqual(r.status_code, 200, r.text)
        entrance, label = self.SLOTS["wchg"][:2]
        old, new = cls.release, cls.RELEASE.rsplit("/", 1)[0] + "/v2"
        self._q("INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph',%s,'2026-08-14',%s)",
                new, "the ride-back witnesses (maker 4696)",
                "the ride-back campus, one entrance relabelled")
        self._q("INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                T, new, cls.ontology,
                '{"source":"synthetic fixture","ingestion_run":"relabel"}')
        self._q("INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) SELECT tenant_id, %s, "
                "ontology_release, node_id, node_type, CASE WHEN node_id = "
                "%s THEN %s ELSE label END, epistemic_class, provenance "
                "FROM spine.graph_nodes WHERE tenant_id = %s AND "
                "release_id = %s", new, entrance,
                label.replace("entrance", "doorway"), T, old)
        self._q("INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) SELECT tenant_id, %s, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs FROM spine.graph_edges "
                "WHERE tenant_id = %s AND release_id = %s", new, T, old)
        cls.release = new
        wire = self._wire()
        self._beat(wire)
        self.assertEqual([s for s in wire.sent if s[0] == c["phone"]], [],
                         "words nobody approved were sent")
        [ask] = self._asks(c["card"])
        self.assertEqual((ask["state"], ask["why"]),
                         ("withdrawn", "words_changed"))


class RideBackWindowsEnd(RideBack):
    """U-CU — THE WINDOW'S END: a ride-back ask nobody answered closes its
    card `closed_unverified` once the card's protect track is complete, and
    nothing else does. Its witnesses are written RED before the product.

    **WHOSE, AND FROM WHAT.** Maker 4721 (Claude Opus 5.5), 2026-09-30, on
    U-RP's tip `f35b8ad4` (maker 4718's commit 5), from investigator 4685's
    plan v3 §1.8 and §5 as corrected by Errata 1, revision 2 (§1.8, and
    part 4's C rows: C3 as A8 restates it, C4 new), under PR-169. Where the
    two differ the errata governs. The unit is `ride_back.closable` and the
    terminal organ's close move (`worker.py::_terminal`).

    **WHAT IS WITNESSED.** A card at `('active', 'work_done',
    'protect_complete')` whose NEWEST ask is `lapsed` — the reporter was
    asked and did not answer inside the ratified window — is closed
    `closed_unverified` by the terminal organ over an export the pinned
    authority verifies, sealing `verification.unobtainable` (§5.9's
    `close_unverified`; D-058: a card cannot wait out a person-facing window
    and call silence an attestation). A card whose newest answer is a No is
    never closed (the No reopened the work, and after the next fix the
    reporter is owed a new ask); a `sent` ask whose window is open is never
    closed; and a lapsed ask on a card whose protect track still owes
    people waits until that obligation ends — here, by a named human's
    discharge.

    **THE APPARATUS IS `RideBack`'S, BORROWED BY INHERITANCE; ITS WITNESSES
    ARE NOT.** The walk, the beat, the fixture rows and the reads are
    `RideBack`'s own, unchanged. The inherited `setUpClass` builds THIS
    class's own database (`db_util.start_db()`, a fresh container — the
    rule `test_suite_integrity` guards), seeded with this class's own
    entrances (`SLOTS` below). `RideBack`'s witnesses run once, in
    `RideBack`: each inherited `test_*` name is bound to `None` here, so the
    loader collects only the window-end witnesses from this class.

    **ONE DATABASE FOR THE CLASS, SO THE ORDER IS NAMED.** C1 sorts first,
    so its beat's `closed` count is exact; the later witnesses read only
    their own card. No clock is overridden and no trigger is disabled: a
    lapsed ask is a fixture row born past its window (`_silent`), which the
    next beat's LAPSE pass (U-RP) ends.

    **THE FIRST REDS.** Before the build, C1 and C4 FAIL at the tuple their
    docstrings name and never ERROR; C2 and C3 are GREEN AT BIRTH (nothing
    closes a card at U-RP's tip), and each carries a mandatory sabotage.
    """

    #: slot → (entrance, its ratified label, the ONE person mapped to it,
    #: that person's SMS contact — who is also the one who texts the report)
    SLOTS = {
        "c1": ("entr-rb-c1", "Linden Hall north entrance", "rb-c1",
               "+12015550192"),
        "eligibility": ("entr-rb-eligibility", "Maple Hall east entrance",
                        "rb-eligibility", "+12015550196"),
        "c2": ("entr-rb-c2", "Magnolia Hall east entrance", "rb-c2",
               "+12015550193"),
        "c3": ("entr-rb-c3", "Poplar Hall south entrance", "rb-c3",
               "+12015550194"),
        "c4": ("entr-rb-c4", "Redwood Hall west entrance", "rb-c4",
               "+12015550195"),
    }
    #: C4's discharge body: a named human's one plain line.
    DISCHARGE = {"reason": "the one person this slot names was told at the "
                           "facilities desk in person"}
    #: The tuple `close_unverified` writes (base and resolve; protect is
    #: left as read).
    CLOSED = ("closed_unverified", "closed_unverified", "protect_complete")
    # Silences RideBack's inherited test_* (bound to None) in this class. The name-comparing collection guard can't see it; a test_* defined
    # ABOVE this line with a RideBack name is silently dropped (door 4720 A1).
    locals().update(dict.fromkeys(
        name for name in vars(RideBack) if name.startswith("test_")))

    def _silent(self, c):
        """A fixture ask `sent` born past its ratified window — W-LAPSE's
        own row. The next beat's LAPSE pass ends it `lapsed`."""
        now = self._now()
        return self._fixture_ask(
            c, "sent", created_at=now - timedelta(hours=73),
            window_ends_at=now - timedelta(minutes=1),
            provider_ref="SM-fixture", wire="fake")

    def _unobtainable(self, card):
        return [p for lit, p in self._staged(card)
                if lit == "verification.unobtainable"]

    # ── C1 · THE WINDOW'S END ────────────────────────────────────────────
    def test_C1_a_LAPSED_ask_CLOSES_the_card_UNVERIFIED_over_a_GREEN_export(  # noqa: E501
            self):
        """**C1 — silence past the window ends the card, honestly: closed
        `closed_unverified` over a GREEN export, sealed
        `verification.unobtainable`.**

        *Failure mode:* a card whose reporter was asked and never answered
        waits at `work_done` for ever — the attestation is refused while
        its newest ask is `lapsed`, a new approval is refused on it, and
        nothing else moves it — or it is closed with no proof a stranger
        can check.

        *Construction:* an askable card walked to `('active', 'work_done',
        'protect_complete')`; a fixture ask `sent` born past its window;
        ONE beat with no adapter (LAPSE ends it); the attestation, and a
        second approval — approve's refusal on a lapsed newest ask (the
        errata's §1.5a step 4; door 4714's A7, PR-159: "C4's lapsed leg is
        the window's-end unit's"). It is witnessed here, not in C4: on C4's
        reopened card `askable` refuses at `protect_incomplete` before the
        lapsed clause is reached. Then every clock on the card answered;
        ONE beat with the proof authority; the route's export through the
        published verifier in its own process.

        *Surface read:* the ask's state; the attest and approve routes'
        409s, and nothing written; the card's axes; the terminal organ's
        `closed` count; the staged `verification.unobtainable` (the lapsed
        ask's id, a checkpoint this campus holds, the export's sha256, the
        terminal organ's actor); the verifier's GREEN chain for the card.

        *σ:* the close move removed from `_terminal`'s `moves` — the card
        stays at `work_done`, red at the tuple.

        *First red before the build (U-RP's tip):* the tuple after the proof
        beat, `assertEqual(self._tuple(card), self.CLOSED)` — it is still
        `('active', 'work_done', 'protect_complete')`.
        """
        from packages.spine.tests import test_living_loop
        [c] = self._walk("c1")
        card = c["card"]
        ask = self._silent(c)
        out = self._beat()
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual([(a["ask_id"], a["state"])
                          for a in self._asks(card)], [(ask, "lapsed")])
        # ── WHILE THE LAPSED ASK IS THE NEWEST, NEITHER DOOR OPENS.
        self._refused(card, "'lapsed'")
        written = self._asks(card), self._approvals(card), self._staged(card)
        r = self._approve(card)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("lapsed", r.json()["detail"])
        self.assertEqual(
            (self._asks(card), self._approvals(card), self._staged(card)),
            written, "a refused approval wrote something")
        # ── THE PROOF AUTHORITY'S BEAT ENDS THE CARD, UNVERIFIED.
        self._answer_clocks([card])
        out = self._beat(proof=True)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(self._tuple(card), self.CLOSED,
                         "a card whose ask lapsed was not closed")
        self.assertEqual(out["terminal"].get("closed"), 1, out["terminal"])
        seals = self._unobtainable(card)
        self.assertEqual(len(seals), 1, seals)
        [seal] = seals
        self.assertEqual(
            (seal.get("ask_id"), seal.get("_actor")),
            (ask, {"type": "system_job", "ref": "worker.terminal"}))
        self.assertRegex(seal.get("export_sha256") or "", r"\A[0-9a-f]{64}\Z")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.checkpoints WHERE "
                    "tenant_id = %s AND checkpoint_id::text = %s",
                    T, seal.get("checkpoint_id"))[0][0], 1,
            "the seal names no checkpoint this campus holds")
        self.assertEqual([(a["ask_id"], a["state"])
                          for a in self._asks(card)], [(ask, "lapsed")],
                         "the close moved the ask")
        # ── A STRANGER VERIFIES IT: GREEN, and the chain says why the card
        # ended — the window, not an attestation.
        _sign, _ca, ca_path = self._authority()
        told = []
        for e in test_living_loop.LivingLoop._skeptic(self, card, ca_path):
            payload = e.get("payload") or {}
            if isinstance(payload, str):
                payload = json.loads(payload)
            if e["card_id"] == card and e["literal"].startswith(
                    "verification."):
                told.append((e["literal"], e["actor_type"], e["actor_ref"],
                             payload.get("ask_id")))
        self.assertEqual(told, [("verification.unobtainable", "system_job",
                                 "worker.terminal", ask)],
                         "the verified export does not carry the window's "
                         "end")

    def test_C1b_fictional_eligibility_controls_the_worker_and_its_proof(self):
        from unittest.mock import patch

        from packages.spine import ride_back, worker
        from packages.spine.tests import test_living_loop

        [story] = self._walk("eligibility")
        card = story["card"]
        ask = self._silent(story)
        active = ("active", "work_done", "protect_complete")
        self.assertEqual(self._beat()["errors"], {})
        self._answer_clocks([card])
        self.addCleanup(self._synthetic, True)

        with self.conn.cursor() as cur:
            self.assertEqual(ride_back.closable(cur, T).get(card), ask)
        before_asks, before_staging = self._asks(card), self._staged(card)

        self._synthetic(False)
        with self.conn.cursor() as cur:
            self.assertEqual(ride_back.closable(cur, T), {})
        disabled = self._beat(proof=True)
        self.assertEqual(disabled["errors"], {
            "emergency_handoff":
                "HandoffRefused: This handoff unit serves the fictional enclosure only.",
        })
        self.assertEqual(disabled["terminal"].get("enclosure"), "not_fictional")
        self.assertNotIn("closed", disabled["terminal"])
        self.assertEqual(self._tuple(card), active)
        self.assertEqual((self._asks(card), self._staged(card)),
                         (before_asks, before_staging))

        self._synthetic(True)
        verify = proof_export.verify_export

        def verify_then_withdraw(*args, **kwargs):
            result = verify(*args, **kwargs)
            self.assertTrue(result.ok, result.detail)
            self._synthetic(False)
            return result

        # The real export still verifies. A fixture setting change during
        # that read must reach the later committing transaction.
        with patch.object(proof_export, "verify_export", side_effect=verify_then_withdraw):
            changed = self._beat(proof=True)
        self.assertEqual(changed["errors"], {})
        self.assertIn({"card_id": card, "layer": "enclosure", "detail": "not_fictional"},
                      changed["terminal"]["held"])
        self.assertNotIn("closed", changed["terminal"])
        self.assertEqual(self._tuple(card), active)
        self.assertEqual((self._asks(card), self._staged(card)),
                         (before_asks, before_staging))

        self._synthetic(True)
        restored = self._beat(proof=True)
        self.assertEqual(restored["errors"], {})
        self.assertEqual(restored["terminal"].get("closed"), 1)
        self.assertEqual(self._tuple(card), self.CLOSED)
        self.assertEqual(self._asks(card), before_asks)
        self.assertNotIn("closed", self._beat(proof=True)["terminal"])

        _sign, _ca, ca_path = self._authority()
        events = test_living_loop.LivingLoop._skeptic(self, card, ca_path)
        [proof] = [event for event in events if event["card_id"] == card
                   and event["literal"].startswith("verification.")]
        payload = proof["payload"]
        if isinstance(payload, str):
            payload = json.loads(payload)
        self.assertEqual(
            (proof["literal"], proof["actor_type"], proof["actor_ref"],
             payload["ask_id"]),
            ("verification.unobtainable", "system_job", "worker.terminal", ask),
        )

    # ── C2 · A NO IS NEVER CLOSED ────────────────────────────────────────
    def test_C2_a_card_whose_NEWEST_answer_is_a_NO_is_NEVER_closed(self):
        """**C2 — GREEN AT BIRTH: a reporter's No is never read as silence
        (v3 §1.8: "A NO is never closable").**

        *Failure mode:* the window's end closes a card back at `work_done`
        whose newest ask is `answered`/`no` — the No reopened the work and
        the next fix brought it back — so the reporter who said "not fixed"
        is never asked about the fix that followed.

        *Construction:* an askable card; the ask approved and sent by a wire
        beat; `no` by the reporter's page; the next fix (`_next_fix`: organ
        9's next work order, closed `done` by a named human); every clock
        on the card answered; ONE beat with the proof authority.

        *Surface read:* the terminal organ ran; the card's axes; the ask;
        no `verification.unobtainable` staged; the attest route's "ask the
        reporter first".

        *σ (mandatory):* `closable` also names a newest `answered`/`no` —
        the card is closed, red at the tuple.

        *Green at birth:* at U-RP's tip nothing closes a card at
        `work_done`, so every assertion here holds before the build; the σ
        is what shows it bites.
        """
        [c] = self._walk("c2")
        card = c["card"]
        r = self._approve(card)
        self.assertEqual(r.status_code, 200, r.text)
        self._beat(self._wire())
        [ask] = self._asks(card)
        self.assertEqual(ask["state"], "sent")
        r = self.client.post(f"/n/{ask['page_token']}/no")
        self.assertEqual(r.status_code, 200, r.text)
        self._next_fix(card)
        self._answer_clocks([card])
        out = self._beat(proof=True)
        self.assertEqual(out["errors"], {}, out)
        self.assertNotIn("unconfigured", out["terminal"])
        self.assertEqual(self._tuple(card),
                         ("active", "work_done", "protect_complete"),
                         "a card whose newest answer is a No was closed")
        self.assertEqual([(a["ask_id"], a["state"], a["answer"])
                          for a in self._asks(card)],
                         [(ask["ask_id"], "answered", "no")])
        self.assertEqual(self._unobtainable(card), [])
        self._refused(card, "ask the reporter first")

    # ── C3 · AN OPEN WINDOW IS NEVER CLOSED ──────────────────────────────
    def test_C3_a_SENT_ask_whose_window_is_OPEN_is_NEVER_closed(self):
        """**C3 — GREEN AT BIRTH: the reporter's window is never cut short.**

        *Failure mode:* the window's end closes a card while its reporter
        can still answer — a `sent` ask inside its ratified window.

        *Construction:* an askable card; the ask approved and sent by a wire
        beat (its window runs from the send); every clock on the card
        answered; ONE beat with the proof authority.

        *Surface read:* the terminal organ ran; the card's axes; the ask
        still `sent`, its window still open; no `verification.unobtainable`
        staged; the attest route's refusal naming `'sent'`.

        *σ (the errata's part 4, as A8 restates it):* `closable`'s state set
        names `sent` as well as `lapsed` — the card is closed, red at the
        tuple.

        *Green at birth:* at U-RP's tip nothing closes a card at
        `work_done`; the σ is what shows it bites.
        """
        [c] = self._walk("c3")
        card = c["card"]
        r = self._approve(card)
        self.assertEqual(r.status_code, 200, r.text)
        self._beat(self._wire())
        [ask] = self._asks(card)
        self.assertEqual(ask["state"], "sent")
        self._answer_clocks([card])
        out = self._beat(proof=True)
        self.assertEqual(out["errors"], {}, out)
        self.assertNotIn("unconfigured", out["terminal"])
        self.assertEqual(self._tuple(card),
                         ("active", "work_done", "protect_complete"),
                         "a card was closed while its reporter could answer")
        [ask] = self._asks(card)
        self.assertEqual(ask["state"], "sent")
        self.assertGreater(ask["window_ends_at"], self._now())
        self.assertEqual(self._unobtainable(card), [])
        self._refused(card, "'sent'")

    # ── C4 · A REOPENED PROTECT TRACK WAITS, THEN CLOSES ─────────────────
    def test_C4_a_LAPSED_ask_on_a_REOPENED_protect_track_waits_and_then_CLOSES(  # noqa: E501
            self):
        """**C4 — a lapsed ask on a card whose protect track still owes
        people waits, visibly, and closes once a named human ends that
        obligation (the errata's §1.8 and part 4).**

        *Failure mode:* a card whose reporter was asked and did not answer,
        and whose protect track still owes people, is either closed before
        its protect track completes, or never closed after it does.

        *Construction:* an askable card; a fixture ask `sent` born past its
        window; N5's reopened protect track by N5's own fixture write, in
        one transaction (an owed `spine.audiences` slot at the next
        `audience_idx`, and `protect = 'guiding'`, the state
        `audience_added` writes); ONE beat with the proof authority (LAPSE
        ends the ask); a named human's discharge of the owed slot
        (`POST /api/console/cards/{card_id}/audiences/{audience_idx}/
        discharge`), which completes the track (`protect.py` →
        `complete_protect`); every clock on the card answered; ONE more
        beat with the proof authority.

        *Surface read:* after the first beat — the terminal organ ran; the
        tuple unchanged; `terminal.held` names nothing for this card; the
        holds read's `ride_back` row `lapsed` and its `unserved` slot; the
        attest route's refusal naming `'lapsed'`. After the discharge — the
        tuple. After the second beat — the tuple `closed_unverified` and
        the staged `verification.unobtainable` naming the lapsed ask.

        *σ:* `closable` drops its `protect_complete` clause — the first
        beat takes the card up, the statespec's guard refuses it, and it
        enters `terminal.held` at `guard`: red at "`held` names nothing".

        *First red before the build (U-RP's tip):* the tuple after the
        second beat, `assertEqual(self._tuple(card), self.CLOSED)` — it is
        still `('active', 'work_done', 'protect_complete')`.
        """
        [c] = self._walk("c4")
        card = c["card"]
        ask = self._silent(c)
        [(owed,)] = self._q("SELECT coalesce(max(audience_idx), -1) + 1 "
                            "FROM spine.audiences WHERE tenant_id = %s AND "
                            "card_id = %s", T, card)
        with self.conn.transaction():
            self._q("INSERT INTO spine.audiences (tenant_id, card_id, "
                    "audience_idx) VALUES (%s, %s, %s)", T, card, owed)
            self._q("UPDATE spine.cards SET protect = 'guiding' "
                    "WHERE tenant_id = %s AND card_id = %s", T, card)
        self.assertEqual(self._tuple(card), ("active", "work_done", "guiding"))
        # ── THE FIRST BEAT: the ask lapses, and the card waits on its people.
        out = self._beat(proof=True)
        self.assertEqual(out["errors"], {}, out)
        self.assertNotIn("unconfigured", out["terminal"])
        self.assertEqual(self._tuple(card), ("active", "work_done", "guiding"),
                         "a card whose protect track owes people moved")
        self.assertEqual([h for h in out["terminal"]["held"]
                          if h["card_id"] == card], [],
                         "the terminal organ took up a card whose protect "
                         "track still owes people")
        holds = self._holds(card)
        self.assertEqual([(h["ask_id"], h["state"])
                          for h in holds["ride_back"]], [(ask, "lapsed")])
        self.assertEqual([u["audience_idx"] for u in holds["unserved"]],
                         [owed])
        self._refused(card, "'lapsed'")
        # ── A NAMED HUMAN ENDS THE OBLIGATION.
        self._sign_in()
        r = self.client.post(
            f"/api/console/cards/{card}/audiences/{owed}/discharge",
            json=self.DISCHARGE)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._tuple(card),
                         ("active", "work_done", "protect_complete"),
                         "the discharge did not complete the protect track")
        # ── THE SECOND BEAT ENDS THE CARD, UNVERIFIED.
        self._answer_clocks([card])
        out = self._beat(proof=True)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(self._tuple(card), self.CLOSED,
                         "the protect track completed and the card whose "
                         "ask lapsed was never closed")
        self.assertEqual([s.get("ask_id") for s in self._unobtainable(card)],
                         [ask])


if __name__ == "__main__":
    unittest.main()
