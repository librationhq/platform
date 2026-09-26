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
        assign_card(self.conn, tenant_id=T, card_id=card,
                    assignee_ref="seat-locksmith-day",
                    assigned_by="dispatch.rivera",
                    ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        acknowledge(self.conn, tenant_id=T, card_id=card,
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


if __name__ == "__main__":
    unittest.main()
