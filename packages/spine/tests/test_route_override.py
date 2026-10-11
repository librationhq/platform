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

Round 2 (door 4952), three more, also written red first (on `651ff8e81`):

  9. the override's seal, newest and carrying no deadline, hides the routed
     card's sealed `ack_deadline` from the escalation sweep, so the card
     waits 240 minutes from birth where ruling 74 says its own clock runs;
 10. a re-route rewrites a confession notice's owner, which is the human
     who approved it (`notify/confession.py`), not the routed desk;
 11. a re-route writes free text into the "Owner:" line live notices show;
     the plain refusal on an acknowledged card points at `override: true`,
     which is then refused too.

Two classes, each on its own database: the export carries the whole tenant
chain, so the refusals' cards are kept out of the journey's export.
"""
import json
import pathlib
import sys
import unittest
from dataclasses import asdict
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
# A module, not its classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.workorder.store import compose_packet  # noqa: E402

T1, SEAT, DESK, HALL = loop.T1, loop.SEAT, loop.DESK, loop.HALL
#: The desk the human moves the card to: a duty seat each class adds to the
#: living campus's release (failure mode 11).
ANNEX_DESK = "seat-loop-annex-desk"
UNKNOWN_DESK = (
    "that owner is not a duty seat in the graph release in force: a re-route "
    "hands the card to a desk the graph knows, because every live notice "
    "shows the owner it seals. Nothing was written")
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

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s,%s,%s,%s,'duty_seat','Loop Annex Facilities',"
                "'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T1, loop.RELEASE, cls.ontology, ANNEX_DESK))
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
                (worked, ACKNOWLEDGED, ACKNOWLEDGED)):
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
        # a desk the graph does not know is refused, and nothing moves.
        nowhere = self._route(open_, override=True,
                              owner_ref="seat-loop-nowhere")
        self.assertEqual((nowhere.status_code, nowhere.json()["detail"]),
                         (409, UNKNOWN_DESK))
        self.assertEqual((self._routes(open_), self._owners(open_)),
                         (seals, [DESK]), "a refused override wrote")


class AReRouteKeepsWhatItDoesNotOwn(_Campus):
    """Failure modes 9 and 10, on one campus: two cards routed with a sealed
    deadline already due (the beat's `NOW` is in the database clock's past),
    their clocks answered by a named human, then one re-routed."""

    def _open_tasks(self, card):
        return [t for t in self.client.get("/api/console/stale").json()[
            "tasks"] if t["card_id"] == card]

    def test_a_RE_ROUTE_keeps_the_ROUTED_CLOCK_and_the_CONFESSIONS_HUMAN(
            self):
        kept = self._report(TEXT)
        moved = self._report("Loop Hall's lift lobby lights are out.")
        self.assertEqual(self._beat(wire=loop.FakeWire())["errors"], {})
        for card in (kept, moved):
            self.assertEqual(self._tuple(card)[:2], ("active", "owner_assigned"))
            self.assertIsNotNone(self._routes(card)[0]["ack_deadline"])
        # ── a confession on `moved`: its notice signed and sent, the harm
        #    named by one seat, the apology posted by another.
        notice, _ = self._notice_of(moved)
        self._sign_in()
        self.assertEqual(self.client.post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the lobby must be told"}).status_code, 200)
        self.assertEqual(self._beat(wire=loop.FakeWire())["errors"], {})
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id::text FROM spine.events WHERE "
                        "tenant_id = %s AND card_id = %s AND literal = "
                        "'notice.approved'", (T1, moved))
            [(approved,)] = cur.fetchall()
        corrected = self.client.post(
            f"/api/console/cards/{moved}/corrections", json={
                "reason": "the notice sent a resident to the dark west stair",
                "corrects_event_id": approved, "corrects_notice_id": notice,
                "harmed_recipients": [loop.OKAFOR]})
        self.assertEqual(corrected.status_code, 200, corrected.text)
        self.assertEqual(self._beat(wire=loop.FakeWire())["errors"], {})
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id::text FROM spine.events WHERE "
                        "tenant_id = %s AND card_id = %s AND literal = "
                        "'correction.issued'", (T1, moved))
            [(correction,)] = cur.fetchall()
        self._sign_in(loop.OTHER_SEAT)
        confessed = self.client.post(
            f"/api/console/cards/{moved}/confessions", json={
                "correction_event_id": correction,
                "expiry": (datetime.now(timezone.utc)
                           + timedelta(days=2)).isoformat()})
        self.assertEqual(confessed.status_code, 200, confessed.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT harm_correction, owner_ref FROM spine.notices "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "ORDER BY created_at", (T1, moved))
            self.assertEqual(cur.fetchall(), [(False, DESK), (True, SEAT)])
        # ── a named human answers both clocks, then re-routes `moved`.
        self._sign_in()
        for card in (kept, moved):
            for task in self._open_tasks(card):
                answered = self.client.post(
                    f"/api/console/stale/{task['task_id']}/resolve",
                    json={"reason": "the desk was told at the morning call"})
                self.assertEqual(answered.status_code, 200, answered.text)
            self.assertEqual(self._open_tasks(card), [])
        self.assertEqual(self._tuple(moved)[:2], ("active", "owner_assigned"))
        self.assertEqual(self._route(moved, override=True).status_code, 200)
        with self.conn.cursor() as cur:
            cur.execute("SELECT harm_correction, owner_ref FROM spine.notices "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "ORDER BY created_at", (T1, moved))
            self.assertEqual(cur.fetchall(),
                             [(False, ANNEX_DESK), (True, SEAT)],
                             "the confession lost the human who approved it")
        # ── the routed deadline was due before the re-route and still is:
        #    the next sweep escalates BOTH cards (main escalates both).
        out = self._beat(wire=loop.FakeWire())
        self.assertEqual(out["errors"], {})
        self.assertEqual(out["stale"]["routed_tasks"], 2, out["stale"])
        self.assertEqual([self._routed_tasks(c).count(True)
                          for c in (kept, moved)], [1, 1])


if __name__ == "__main__":
    unittest.main()
