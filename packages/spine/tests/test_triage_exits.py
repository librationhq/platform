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
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.store.fold import HUMAN_ACT_LITERALS, fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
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
            cur.execute("SELECT literal, payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s",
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
                         "E6.1's ladder ends at 'a named human owned it'")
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

    def test_a_ratification_from_the_WRONG_STATE_is_refused_by_the_CAS(self):
        card = self._card(base="triaged")
        with self.assertRaises(ValueError) as caught:
            self._ratify(card)
        self.assertIn("triaged", str(caught.exception),
                      "the refusal did not name what it actually found")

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
