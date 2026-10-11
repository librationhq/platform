"""§5.2: "AI never routes — it classified; the graph routes; a human can
always override (override recorded with reason)." This module is the witness
for a card the graph routed WITH CONFIDENCE (witness 4936, P1-b, drive D2.3).

Written red first against main `a2eed0dfb`, where `POST /cards/{id}/route`
refused every card outside `routing_exception`: on a confidently routed
`active` card it answered 409 with the engine's compare-and-swap sentence,
"something else has moved it", which is false there — nothing had moved it,
the graph had routed it — and no other act moved the owning desk.

The failure modes, enumerated before the cure:

  1. a routed card cannot be re-routed at all (the 409 above);
  2. a re-route is recorded without its reason, or without the named seat
     that made it, or under the machine's name;
  3. the notice keeps naming the desk the graph chose, so the recipient page
     says "Owner: <the wrong desk>";
  4. the work order loses the place it describes: the re-route seals a newer
     `route.resolved` carrying no `reached`, and `compose_packet` read the
     newest route seal whatever it carried;
  5. a re-route silences an escalation the old routing's clock already raised;
  6. the override slips past the console's session guard;
  7. a refusal says something false about the card (main's 409);
  8. the sealed override is not in the export a stranger verifies.

Two classes, each on its own database: the export carries the whole tenant
chain, so the refusals' cards are kept out of the journey's export.
"""
import json
import pathlib
import sys
import unittest
from dataclasses import asdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
# A module, not its classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.workorder.store import compose_packet  # noqa: E402

T1, SEAT, DESK, HALL = loop.T1, loop.SEAT, loop.DESK, loop.HALL
#: The desk the human moves the card to. The release has no node for it,
#: and §5.2's override needs none: the human names the desk.
ANNEX_DESK = "seat-loop-annex-desk"
REASON = "the annex desk runs the east corridor panels this term"
TEXT = "The east corridor of Loop Hall lost power and the exit signs are dark."
ROUTE = "/api/console/cards/{}/route"
#: The sentences a person reads (failure mode 7), pinned whole.
ALREADY_ROUTED = (
    "this card is already routed (it is 'active'): moving it to another desk "
    "overrides that routing, and the act must say so (`override: true`) with "
    "its reason. Nothing was written")
NOT_ROUTED = (
    "this card is not routed yet (it is 'received'): the graph routes a card "
    "once its claims are settled, and there is no owner to override. Nothing "
    "was written")
CLOSED = (
    "this card is closed (it is 'closed_not_campus', a §5.9 terminal): a "
    "closed card has no live owner to change. Nothing was written")
ACKNOWLEDGED = (
    "this card's work has been acknowledged (resolve 'acknowledged'): taking "
    "work off someone who said 'I have it' is a different decision from "
    "correcting a routing, and this act does not make it. Nothing was "
    "written")


class _Campus(unittest.TestCase):
    """The living loop's fictional campus, sign-in, report and beat, reused
    whole; each subclass builds its own database."""
    _sign_in = loop.LivingLoop._sign_in
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _work_orders_of = loop.LivingLoop._work_orders_of
    _routed_tasks = loop.LivingLoop._routed_tasks
    _understanding = loop.LivingLoop._understanding
    _beat = loop.LivingLoop._beat
    _authority = loop.LivingLoop._authority
    _skeptic = loop.LivingLoop._skeptic
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    def _tuple(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve, protect FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s", (T1, card))
            return cur.fetchone()

    def _routes(self, card):
        """Every staged `route.resolved` on the card, oldest first."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND literal = "
                        "'route.resolved' ORDER BY created_at, staging_seq",
                        (T1, card))
            return [p for (p,) in cur.fetchall()]

    def _owners(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT owner_ref FROM spine.notices WHERE "
                        "tenant_id = %s AND card_id = %s ORDER BY created_at",
                        (T1, card))
            return [o for (o,) in cur.fetchall()]

    def _route(self, card, **extra):
        return self.client.post(ROUTE.format(card), json={
            "owner_ref": ANNEX_DESK, "reason": REASON, **extra})


class ARoutedCardIsReRouted(_Campus):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def test_a_ROUTED_card_is_RE_ROUTED_by_a_NAMED_HUMAN_and_a_STRANGER_VERIFIES_IT(
            self):
        sign, _ca, ca_path = self._authority()
        card = self._report(TEXT)
        self.assertEqual(self._beat(wire=loop.FakeWire(), sign=sign)["errors"],
                         {})
        # ── the graph routed it, with confidence, to the hall's desk.
        before = self._tuple(card)
        self.assertEqual(before[:2], ("active", "owner_assigned"))
        [graph] = self._routes(card)
        self.assertEqual((graph["owner_ref"], graph["_actor"]["type"]),
                         (DESK, "system_job"))
        self.assertEqual(self._owners(card), [DESK])
        [(wo_id, wo_state, _)] = self._work_orders_of(card)
        self.assertEqual(wo_state, "linked")
        packet = compose_packet(self.conn, tenant_id=T1, card_id=card)
        self.assertEqual(packet.locations, (HALL,))
        self.assertEqual(self._routed_tasks(card), [True],
                         "the graph's clock raised no escalation to keep")

        # ── a placement that does not say "override" is refused, truly.
        self._sign_in()
        plain = self.client.post(ROUTE.format(card), json={
            "owner_ref": ANNEX_DESK, "reason": REASON})
        self.assertEqual((plain.status_code, plain.json()["detail"]),
                         (409, ALREADY_ROUTED))
        self.assertEqual(len(self._routes(card)), 1, "a refusal sealed")

        # ── D2.3: the named human re-routes it, with the reason.
        moved = self._route(card, override=True)
        self.assertEqual(moved.status_code, 200, moved.text)
        self.assertEqual(moved.json(), {"routed": "override", "card_id": card,
                                        "owner_ref": ANNEX_DESK})
        [_, human] = self._routes(card)
        self.assertEqual(human, {
            "owner_ref": ANNEX_DESK, "override_reason": REASON,
            "overrides": "route.resolved",
            "_actor": {"type": "human", "ref": SEAT}},
            "the override is not recorded with its reason and its seat")
        self.assertEqual(self._tuple(card), before,
                         "a re-route moved the card's tuple")
        self.assertEqual(self._owners(card), [ANNEX_DESK],
                         "the notice still names the desk the graph chose")
        self.assertEqual(self._work_orders_of(card), [(wo_id, "linked", wo_id)])
        self.assertEqual(compose_packet(self.conn, tenant_id=T1, card_id=card),
                         packet, "the work order lost the place it describes")
        for desk in (DESK, ANNEX_DESK):
            self.assertNotIn(desk, json.dumps(asdict(packet)))

        # ── the escalation the old routing raised is neither buried nor
        #    doubled; one beat folds and anchors the morning.
        self.assertEqual(self._beat(wire=loop.FakeWire(), sign=sign)["errors"],
                         {})
        self.assertEqual(self._routed_tasks(card), [True])

        # ── the stranger: the route's export, verified in another process.
        story = [e for e in self._skeptic(card, ca_path)
                 if e["card_id"] == card and e["literal"] == "route.resolved"]
        self.assertEqual(
            [(e["actor_type"], e["actor_ref"], e["payload"]["owner_ref"],
              e["payload"].get("override_reason")) for e in story],
            [("system_job", "route.resolve", DESK, None),
             ("human", SEAT, ANNEX_DESK, REASON)],
            "the verified chain does not carry the graph's routing and then "
            "the human's override, in that order")


class TheRefusalsSayWhatIsTrue(_Campus):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def test_an_UNROUTED_a_CLOSED_and_an_ACKNOWLEDGED_card_are_REFUSED_and_NOTHING_moves(
            self):
        worked = self._report(TEXT)
        open_ = self._report("Loop Hall's lift lobby lights are out.")
        self.assertEqual(self._beat(wire=loop.FakeWire())["errors"], {})
        unrouted = self._report("The Loop Hall laundry has no power.")
        closed = self._report("The county bus shelter by the lot is dark.")
        self._sign_in()
        disposed = self.client.post(
            f"/api/console/cards/{closed}/not-campus",
            json={"reason": "the shelter is the county's, not the campus's"})
        self.assertEqual(disposed.status_code, 200, disposed.text)
        assigned = self.client.post(f"/api/console/cards/{worked}/assign",
                                    json={"assignee_ref": SEAT,
                                          "ack_minutes": 30})
        self.assertEqual(assigned.status_code, 200, assigned.text)
        acked = self.client.post(
            f"/api/console/assignments/"
            f"{assigned.json()['assignment_id']}/acknowledge", json={})
        self.assertEqual(acked.status_code, 200, acked.text)
        self.assertEqual(self._tuple(worked)[:2], ("active", "acknowledged"))
        self.assertEqual(self._tuple(unrouted)[0], "received")
        self.assertEqual(self._tuple(closed)[0], "closed_not_campus")

        for card, flagged, plain in (
                (unrouted, NOT_ROUTED, NOT_ROUTED),
                (closed, CLOSED, CLOSED),
                (worked, ACKNOWLEDGED, ALREADY_ROUTED)):
            for extra, sentence in (({"override": True}, flagged),
                                    ({}, plain)):
                with self.subTest(card=self._tuple(card), **extra):
                    seals, owners = self._routes(card), self._owners(card)
                    r = self._route(card, **extra)
                    self.assertEqual((r.status_code, r.json()["detail"]),
                                     (409, sentence))
                    self.assertEqual((self._routes(card), self._owners(card)),
                                     (seals, owners), "a refusal wrote")

        # the session guard is unchanged: no seat, no override.
        seals = self._routes(open_)
        self.client.cookies.clear()
        self.assertEqual(self._route(open_, override=True).status_code, 401)
        # a reason that is not one is refused before anything is read.
        self._sign_in()
        blank = self._route(open_, override=True, reason=" ​ ")
        self.assertEqual(blank.status_code, 409, blank.text)
        self.assertIn("an override needs a recorded reason",
                      blank.json()["detail"])
        self.assertEqual((self._routes(open_), self._owners(open_)),
                         (seals, [DESK]), "a refused override wrote")


if __name__ == "__main__":
    unittest.main()
