"""Attack on issue 546, round one: a named operator reroutes unacknowledged
work (`POST /api/console/cards/{id}/reroute`, `route/apply.py::reroute`).

At the head under review the product keeps each property the BLOCKING tests
below name; what is attacked is its WITNESS,
`test_reroute_unacknowledged_work.py`. Each BLOCKING test shows on the
witness's own fictional campus that the head keeps the property and that one
break of `reroute`, applied in this process (never to a file), loses it; then
it runs the witness under that same break. A witness that stays green while
the code it guards is broken is the finding: each test fails until the
witness goes red under its break.

BLOCKING (each a harm the witness cannot see; lines are route/apply.py's):
  1. A SENT notice moves with the card. The notice update (:929-934)
     taking `notice_active` too passes the witness, whose one signed
     notice is `approved` (test_reroute_unacknowledged_work.py:331-346).
     The page people already received (`/n/{token}`, read live from the
     row) then names a desk it was not sent under.
  2. Every unsent notice of the CAMPUS moves. The notice update without
     its card filter (:931) passes the witness: no test reads a second
     card's notices after a move. Another card's draft then names a desk
     its own record never named.
  3. The route seal superseded is the campus's newest, any card's. The
     seal read without its card filter (:882) passes the witness: every
     card it routes lands on one desk and one place at one `now`, so the
     carried keys are equal whichever card's seal is read. The moved card
     then carries another card's clock and places, and its work-order
     packet names a building its reporter never named.
  4. A desk only a SUPERSEDED release holds is taken. The desk read
     without `release_id = %s` (:898) passes the witness: its campus has
     one release, so "the release in force" and "any release" are one set.
     A card is then put on a desk the campus has retired.
OPEN (nobody is worse off than on main, where the draft names the
routing's desk too; the fault is in drafting, which this change does not
touch):
  5. A reroute that lands between the worker's routing and its drafting
     (worker.py:1309-1314, notify/draft.py) answers 200 with nothing moved,
     and the draft written after it names the old desk.

Fictional campus only; every clock is passed in.
"""
import contextlib
import inspect
import pathlib
import sys
import unittest
from datetime import timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.api import console_api  # noqa: E402
from packages.spine.route import apply as route_apply  # noqa: E402
from packages.spine.tests import test_living_loop as loop  # noqa: E402
# A module, never its class: a TestCase bound to a name in this module would
# be collected and run here too.
from packages.spine.tests import (  # noqa: E402
    test_reroute_unacknowledged_work as witness)
from packages.spine.workorder.store import compose_packet  # noqa: E402

T1, NOW, RELEASE = witness.T1, witness.NOW, witness.RELEASE
HALL, ANNEX = witness.HALL, loop.ANNEX
DESK, DESK_B, REASON = witness.DESK, witness.DESK_B, witness.REASON
#: A duty seat of the release the campus ratified FIRST, which the newer
#: release it ratifies in test 4 no longer holds.
RETIRED = "seat-loop-retired"
NEWER = "living-loop/v2-attack546"
CLASS = "utility.electric_power"


# ── the breaks, each one change to `reroute`'s own source ──────────────────
def _broken(*edits):
    """`reroute` with ONE break: each `(old, new)` replaced exactly once in
    its source, compiled over a copy of its module's globals. A break that
    no longer applies fails loudly rather than testing nothing."""
    source = inspect.getsource(route_apply.reroute)
    for old, new in edits:
        if source.count(old) != 1:
            raise AssertionError(f"the break no longer applies: {old!r}")
        source = source.replace(old, new)
    scope = dict(vars(route_apply))
    exec(compile(source, "<one break of route/apply.py::reroute>", "exec"),
         scope)
    return scope["reroute"]


SENT_TOO = (  # break 1
    "\"AND state IN ('draft', 'pending_approval') \"",
    "\"AND state IN ('draft', 'pending_approval', 'notice_active') \"")
EVERY_CARD = (  # break 2
    '"UPDATE spine.notices SET owner_ref = %s "\n'
    '                "WHERE tenant_id = %s AND card_id = %s "',
    '"UPDATE spine.notices SET owner_ref = %s "\n'
    '                "WHERE tenant_id = %s AND (card_id = %s OR true) "')
ANY_CARDS_SEAL = (  # break 3
    '"WHERE tenant_id = %s AND card_id = %s "\n'
    '                "AND literal = \'route.resolved\' "',
    '"WHERE tenant_id = %s AND (card_id = %s OR true) "\n'
    '                "AND literal = \'route.resolved\' "')
ANY_RELEASE = (  # break 4, two halves of one change
    ('"AND release_id = %s AND node_id = %s "', '"AND node_id = %s "'),
    ("(tenant_id, release, owner_ref))", "(tenant_id, owner_ref))"))


def _witness_case():
    return witness.RerouteUnacknowledgedWork


@contextlib.contextmanager
def _campus():
    """The witness's own campus, built by its own `setUpClass`, and one of
    its cases to borrow its reads and acts from; torn down before the
    witness itself runs, which builds its own."""
    case = _witness_case()
    case.setUpClass()
    try:
        yield case("test_the_TUPLE_refuses_a_track_past_owner_assigned_by_itself")
    finally:
        case.tearDownClass()


def _reroute(w, client, card, desk, fn=None):
    """The console's own route, with `reroute` replaced by `fn` when one is
    given (the route calls the name it imported)."""
    with mock.patch.object(console_api, "reroute",
                           fn or route_apply.reroute):
        return client.post(f"/api/console/cards/{card}/reroute",
                           json={"owner_ref": desk, "reason": REASON})


class WitnessUnderBreaksTest(unittest.TestCase):
    """Each BLOCKING test: the head keeps the property and the break loses
    it on the witness's campus (the control), then the witness must go red
    under the break."""

    def _assert_the_witness_goes_red(self, fn, why):
        suite = unittest.TestLoader().loadTestsFromTestCase(_witness_case())
        result = unittest.TestResult()
        with mock.patch.object(console_api, "reroute", fn):
            suite.run(result)
        fixture = [t.id() for t, _ in result.errors
                   if "RerouteUnacknowledgedWork.test_" not in t.id()]
        self.assertEqual(fixture, [], "the witness did not run at all, so "
                         "its colour under the break says nothing")
        self.assertEqual(result.testsRun, suite.countTestCases())
        self.assertGreater(result.testsRun, 0)
        red = [t.id() for t, _ in result.failures + result.errors
               if "RerouteUnacknowledgedWork.test_" in t.id()]
        self.assertTrue(red, f"the witness stayed GREEN under the break: "
                        f"{why}")

    # ── 1 ──────────────────────────────────────────────────────────────
    def _sent(self, w, d, text, reporter):
        """A routed card whose notice a named human signed and the worker's
        beat sent over the fake wire: (card, notice, its page token)."""
        card = w._routed_card(text, reporter)
        [notice] = list(w._notices(d, card))
        r = d.post(f"/api/console/notices/{notice}/approve",
                   json={"reason": "the residents need to know"})
        self.assertEqual(r.status_code, 200, r.text)
        for _ in range(2):   # one beat arms the approved notice, one sends
            worker.beat(w.conn, tenant_id=T1, adapter=loop.FakeWire(),
                        email_adapter=loop.FakeMail(), now=NOW)
        self.assertEqual(w._notices(d, card)[notice], ("notice_active", DESK))
        with w.conn.cursor() as cur:
            cur.execute("SELECT page_token FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND notice_id = %s "
                        "ORDER BY page_token LIMIT 1", (T1, notice))
            [token] = cur.fetchone()
        return card, notice, token

    def test_1_a_SENT_notice_moving_with_the_card_turns_the_witness_red(self):
        """BLOCKING. Fault: the witness's one signed-notice case is
        `approved` (test_reroute_unacknowledged_work.py:331-346), so
        `reroute`'s update (route/apply.py:929-934, its state filter :932) can take `notice_active`
        along and stay green; the description says a sent notice keeps its
        desk and nothing holds it there. A resident who already received
        the notice opens its page and finds a different desk named as the
        owner than the one it was sent under, with nothing telling her the
        work moved; the record of what was sent no longer says what was."""
        broken = _broken(SENT_TOO)
        with _campus() as w:
            d = w._client()
            page = w.TestClient(w.app)
            for n, (fn, owner_after) in enumerate(((None, DESK),
                                                   (broken, DESK_B))):
                card, notice, token = self._sent(
                    w, d, f"Loop Hall's porch light {n} is out at the door.",
                    f"attack546-sent-{n}@example.edu")
                self.assertIn(f"Owner: {DESK}.", page.get(f"/n/{token}").text)
                r = _reroute(w, d, card, DESK_B, fn)
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(w._notices(d, card)[notice],
                                 ("notice_active", owner_after))
                self.assertIn(f"Owner: {owner_after}.",
                              page.get(f"/n/{token}").text)
        self._assert_the_witness_goes_red(
            broken, "a notice people already received moved to the new desk")

    # ── 2 ──────────────────────────────────────────────────────────────
    def test_2_every_unsent_notice_of_the_CAMPUS_moving_turns_the_witness_red(
            self):
        """BLOCKING. Fault: no witness reads a second card's notices after
        a move, so `reroute`'s update without its card filter
        (route/apply.py:931) stays green. One operator moving one card puts
        every other card's unsent notice on the new desk: the residents of
        another building are told a desk owns their outage that was never
        asked to, and the desk that owns it is named nowhere they read."""
        broken = _broken(EVERY_CARD)
        with _campus() as w:
            d = w._client()
            for n, (fn, other_after) in enumerate(((None, DESK),
                                                   (broken, DESK_B))):
                moved = w._routed_card(
                    f"The path lamp {n} behind Loop Hall is out.",
                    f"attack546-moved-{n}@example.edu")
                other = w._routed_card(
                    f"Loop Hall's laundry room {n} has no power.",
                    f"attack546-other-{n}@example.edu")
                r = _reroute(w, d, moved, DESK_B, fn)
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(w._route_seals(other)[-1]["owner_ref"], DESK)
                self.assertEqual(
                    {owner for _state, owner in w._notices(d, other).values()},
                    {other_after})
        self._assert_the_witness_goes_red(
            broken, "another card's unsent notice moved with this one")

    # ── 3 ──────────────────────────────────────────────────────────────
    def test_3_ANOTHER_cards_route_seal_superseded_turns_the_witness_red(
            self):
        """BLOCKING. Fault: every card the witness routes lands on one desk
        and one place at one `now` (test_reroute_unacknowledged_work.py:
        162-198), so the keys `reroute` carries are equal whichever card's
        seal it reads, and the read without its card filter
        (route/apply.py:880-885, :882) stays green. The moved card then carries
        the clock and the places of whichever card the campus routed last:
        its work-order packet names a building its reporter never named,
        and its sealed deadline is another report's."""
        broken = _broken(ANY_CARDS_SEAL)
        with _campus() as w:
            d = w._client()
            with w.conn.cursor() as cur:
                cur.execute("SELECT release_id FROM spine.ontology_types "
                            "WHERE kind='edge' LIMIT 1")
                [ontology] = cur.fetchone()
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s,%s,%s,'route_to',%s,%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}',"
                    "'{\"issue_class\":\"utility.electric_power\"}')",
                    (T1, RELEASE, ontology, ANNEX, DESK))
            for n, fn in enumerate((None, broken)):
                older = w._routed_card(
                    f"The stair light {n} in Loop Hall is out.",
                    f"attack546-older-{n}@example.edu")
                clock = w._route_seals(older)[-1]["ack_deadline"]
                packet = compose_packet(w.conn, tenant_id=T1, card_id=older)
                self.assertEqual(packet.locations, (HALL,))
                # A later card, routed on the annex three hours on: the
                # newest route seal of the campus.
                with w.conn.cursor() as cur:
                    cur.execute("INSERT INTO spine.cards (tenant_id, base) "
                                "VALUES (%s,'triaged') RETURNING card_id",
                                (T1,))
                    younger = str(cur.fetchone()[0])
                route_apply.route_card(
                    w.conn, tenant_id=T1, card_id=younger, issue_class=CLASS,
                    entities=[ANNEX], urgency="elevated",
                    calendar_window="business_hours",
                    now=NOW + timedelta(hours=3))
                r = _reroute(w, d, older, DESK_B, fn)
                self.assertEqual(r.status_code, 200, r.text)
                sealed = w._route_seals(older)[-1]
                after = compose_packet(w.conn, tenant_id=T1, card_id=older)
                if fn is None:
                    self.assertEqual((sealed["ack_deadline"], after),
                                     (clock, packet))
                else:
                    self.assertNotEqual(sealed["ack_deadline"], clock)
                    self.assertEqual(after.locations, (ANNEX,))
        self._assert_the_witness_goes_red(
            broken, "the moved card carries another card's clock and places")

    # ── 4 ──────────────────────────────────────────────────────────────
    def test_4_a_desk_only_a_SUPERSEDED_release_holds_turns_the_witness_red(
            self):
        """BLOCKING. Fault: the witness's campus has one graph release
        (test_reroute_unacknowledged_work.py:93-106), so a desk read with no
        `release_id = %s` (route/apply.py:896-900, :898) is checked against every
        release and stays green; decision 4 and the description say the
        desk is checked against the release in force. A card is moved onto
        a desk the campus has since retired: no seat answers for it, the
        reporter's receipt names no owner, and the people waiting on the
        fix wait on nobody."""
        broken = _broken(*ANY_RELEASE)
        with _campus() as w:
            d = w._client()
            cards = [w._routed_card(f"The bench lamp {n} by Loop Hall is out.",
                                    f"attack546-retired-{n}@example.edu")
                     for n in range(2)]
            with w.conn.cursor() as cur:
                cur.execute("SELECT release_id FROM spine.ontology_types "
                            "WHERE kind='edge' LIMIT 1")
                [ontology] = cur.fetchone()
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES (%s,%s,%s,%s,"
                    "'duty_seat','Loop Retired Desk','asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, ontology, RETIRED))
                # The campus ratifies a newer release without that desk.
                cur.execute(
                    "INSERT INTO spine.releases (release_id, kind, "
                    "ratified_by, ratified_at, note) VALUES (%s,'graph',"
                    "'founder (C2-1)','2026-08-20','the retired desk gone')",
                    (NEWER,))
                cur.execute(
                    "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                    "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                    (T1, NEWER, ontology,
                     '{"source":"synthetic fixture","ingestion_run":"a546"}'))
                for node, kind, label in ((HALL, "space", "Loop Hall"),
                                          (DESK, "duty_seat", "Loop Facilities"),
                                          (DESK_B, "duty_seat", "Loop Grounds")):
                    cur.execute(
                        "INSERT INTO spine.graph_nodes (tenant_id, "
                        "release_id, ontology_release, node_id, node_type, "
                        "label, epistemic_class, provenance) VALUES "
                        "(%s,%s,%s,%s,%s,%s,'asserted_fact',"
                        "'{\"source_document\":\"plan.pdf\"}')",
                        (T1, NEWER, ontology, node, kind, label))
            r = _reroute(w, d, cards[0], RETIRED)
            self.assertEqual(r.status_code, 409, r.text)
            r = _reroute(w, d, cards[0], DESK_B)
            self.assertEqual(r.status_code, 200, r.text)
            r = _reroute(w, d, cards[1], RETIRED, broken)
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(w._route_seals(cards[1])[-1]["owner_ref"],
                             RETIRED)
        self._assert_the_witness_goes_red(
            broken, "a desk the release in force does not hold was taken")


class RerouteRacesTheWorkerTest(unittest.TestCase):

    @unittest.expectedFailure
    def test_5_a_reroute_between_ROUTING_and_DRAFTING_moves_the_draft(self):
        """OPEN (needs the console to act inside one beat; no worse than
        main, where the draft names the routing's desk too). Fault: the
        worker drafts with the desk its routing returned
        (worker.py:1309-1314, notify/draft.py), never the desk the card's
        newest route seal names; a reroute committed between the two is
        answered 200 with nothing to move, and the draft written after it
        names the old desk. The operator is told the card moved; the people
        the notice reaches are told the old desk owns it.
        EXPECTED_FAILURE: #546 (attack round one, finding 5): a draft composed after a reroute names the desk the card's newest route seal names, because drafting reads the card's desk under its lock instead of the routing's return value
        EXPECTED_FAILURE_PATH: packages/spine/worker.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/draft.py
        """
        with _campus() as w:
            d = w._client()
            r = w.TestClient(w.app).post(
                "/api/reports",
                json={"reporter_ref": "attack546-race@example.edu",
                      "content_text": "The lamp over Loop Hall's ramp is out."})
            self.assertEqual(r.status_code, 200, r.text)
            card = r.json()["card_id"]
            real, answers = worker.assess_and_draft, []

            def a_reroute_first(conn, **kwargs):
                # The injected wait: the routing has committed, the draft
                # has not been written.
                answers.append(_reroute(w, d, kwargs["card_id"], DESK_B))
                return real(conn, **kwargs)

            with mock.patch.object(worker, "assess_and_draft",
                                   a_reroute_first):
                w._beat(confident=True)
            self.assertEqual([a.status_code for a in answers], [200])
            self.assertEqual(w._route_seals(card)[-1]["owner_ref"], DESK_B)
            self.assertEqual(
                {owner for _state, owner in w._notices(d, card).values()},
                {DESK_B}, "the card is on the new desk and its draft names "
                "the old one")


if __name__ == "__main__":
    unittest.main()
