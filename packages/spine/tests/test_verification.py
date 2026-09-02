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
     begin"), and a card with NO ratification on its chain is refused the
     same way rather than guessed at;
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
from packages.spine.route.apply import route_card  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.ratify import ratify  # noqa: E402
from packages.spine.workorder.contract import Created, PollResult  # noqa: E402
from packages.spine.workorder.store import (  # noqa: E402
    OwnStore, draft_work_order, record_poll)

T = db_util.TENANT
NOW = datetime(2026, 8, 4, 4, 0, tzinfo=timezone.utc)
HANDLE = "dean-rivera"
#: The seeded sandbox password (migration 0092, documented there in the open).
PW = "meridian-sandbox"
#: One of the six ratified codes, spelled here only to CALL the act with;
#: the closed set itself is asserted from the table, never from this file.
A_CODE = "effect_requires_instrumented_or_regulated_test"
EVIDENCE = ("regulated functional test 2026-09-02 09:40 by the fire-systems "
            "maintainer (record FS-4471); panel back on monitoring, witnessed "
            "by campus safety")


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
        assign_card(self.conn, tenant_id=T, card_id=card,
                    assignee_ref="seat-locksmith-day",
                    assigned_by="dispatch.rivera",
                    ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        acknowledge(self.conn, tenant_id=T, card_id=card,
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
    def test_UNKNOWN_cannot_inherit_a_class_and_neither_can_an_UNRATIFIED_card(
            self):
        text = self._refused(self._card(leaf="unknown"),
                             "`unknown` was handed a verification class",
                             reason_code=A_CODE, evidence=EVIDENCE)
        self.assertIn("unknown", text)
        self.assertIn("cannot inherit", text)
        text = self._refused(self._card(leaf=None),
                             "a card with no ratified leaf was attested",
                             reason_code=A_CODE, evidence=EVIDENCE)
        self.assertIn("no ratified issue class", text)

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
        # — "no ratified issue class" — for a card whose real defect is
        # that its work is not done; the CAS belt one beat later speaks
        # the tuple's shape only for a card that gets that far.
        text = self._refused(
            self._card(base="active", resolve="in_progress", leaf=None),
            "an off-tuple unratified card was not refused on its tuple",
            reason_code=A_CODE, evidence=EVIDENCE)
        self.assertIn("expected the card in ('active', 'work_done') and "
                      "found ('active', 'in_progress')", text)

    # ── 7 · AN IN-FLIGHT NOTICE DOES NOT BLOCK THIS EDGE ─────────────────
    def test_an_IN_FLIGHT_notice_does_NOT_block_the_resolve_edge(self):
        """§5.9: the notice hold is `closed_unverified`'s and the base
        move's. The triad is BUILT (approval + expiry) so the notice row is
        one the store can hold, exactly as `test_console_holds.py` builds
        it."""
        card = self._card()
        self._q("INSERT INTO spine.audiences (tenant_id, card_id, "
                "audience_idx) VALUES (%s,%s,0)", T, card)
        approval = self._q(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
            "reason, rendering_hash, artifact) VALUES (%s,%s,%s,'the wing "
            "is dark','\\x00'::bytea,'{}'::jsonb) RETURNING approval_id",
            T, card, HANDLE)[0][0]
        self._q("INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
                "state, owner_ref, approval_id, expiry) VALUES (%s,%s,0,"
                "'notice_active','facilities-day',%s,now() + interval "
                "'2 days')", T, card, approval)
        _attest(conn=self.conn, tenant_id=T, card_id=card, actor_ref=HANDLE,
                reason_code=A_CODE, evidence=EVIDENCE)
        self.assertEqual(self._tracks(card)[:2],
                         ("active", "verified_resolved"),
                         "a live notice held the RESOLVE edge — that hold "
                         "belongs to closed_unverified and to the base "
                         "move, never to the work's own verification")


if __name__ == "__main__":
    unittest.main()
