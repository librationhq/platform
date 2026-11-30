"""Attack on issue 546, confirm round: a named operator reroutes
unacknowledged work (`POST /api/console/cards/{id}/reroute`,
`route/apply.py::reroute`).

Round one's four BLOCKING findings are cured: its tests 1 to 4 pass
unedited, and its OPEN test 5 still fails as marked. At the head under
review the product keeps each property the tests below name; what is
attacked is again its WITNESS, `test_reroute_unacknowledged_work.py`. Each
test shows on the witness's own fictional campus that the head keeps the
property and that one break of `reroute`, applied in this process (never to
a file), loses it; then it runs the witness under that same break. A witness
that stays green while the code it guards is broken is the finding: each
test fails until the witness goes red under its break.

BLOCKING (lines are route/apply.py's):
  6. A notice people already received moves once it is no longer
     `notice_active`. Round one's finding 1 was cured for that one state.
     The notice update (:929-934) with its state filter (:932) spelled
     "every state but approved and notice_active" passes all fourteen
     witness tests, and so does adding `dispatching` alone (a send still
     under way) or the ended states alone. The page a resident received
     (`/n/{token}`) reads the owner from the row and still serves a
     resolved, expired or still-sending notice: she then finds a desk named
     that the notice was never sent under.
  7. The answer says no notice moved when one did. The return (:935)
     spelled `return []` passes all fourteen witness tests: the one test
     that reads `notices_moved` reads it empty. The operator is told the
     residents' draft was left alone while it now names the new desk: an
     act that touches people happened while the system says otherwise.
  8. The two live-assignment refusals swap. The sentence choice (:872-879)
     inverted passes all fourteen witness tests, which read a refusal's
     status and never its words. An operator refused over a person who has
     not answered is told someone acknowledged the work and is working it,
     so the card is left waiting on a silent assignee; one refused over an
     acknowledgment is sent to the person-level reassign, which refuses it.

Fictional campus only; every clock is passed in.
"""
import contextlib
import inspect
import pathlib
import sys
import unittest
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

T1, NOW = witness.T1, witness.NOW
DESK, DESK_B, REASON = witness.DESK, witness.DESK_B, witness.REASON
ASSIGNEE = witness.ASSIGNEE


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


EVERY_STATE_BUT_SIGNED_OR_ACTIVE = (  # break 6
    "\"AND state IN ('draft', 'pending_approval') \"",
    "\"AND state NOT IN ('approved', 'notice_active') \"")
NOTHING_MOVED = (  # break 7
    "            return sorted(str(n) for (n,) in cur.fetchall())\n",
    "            cur.fetchall()\n            return []\n")
SENTENCES_SWAPPED = (  # break 8
    "if live[0] == \"assignee_acknowledged\" else",
    "if live[0] != \"assignee_acknowledged\" else")

#: Words of each live-assignment refusal (route/apply.py:873-879).
ACKED_WORDS = "acknowledged by a person"
UNANSWERED_WORDS = "has not answered yet"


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


def _reroute(client, card, desk, fn=None):
    """The console's own route, with `reroute` replaced by `fn` when one is
    given (the route calls the name it imported)."""
    with mock.patch.object(console_api, "reroute", fn or route_apply.reroute):
        return client.post(f"/api/console/cards/{card}/reroute",
                           json={"owner_ref": desk, "reason": REASON})


class WitnessUnderBreaksRoundTwoTest(unittest.TestCase):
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

    # ── 6 ──────────────────────────────────────────────────────────────
    def test_6_an_ENDED_notice_people_received_moving_turns_the_witness_red(
            self):
        """BLOCKING. Fault: finding 1's cure witnesses `notice_active` and
        no other state a sent notice reaches, so `reroute`'s update
        (route/apply.py:929-934, its state filter :932) spelled "every
        state but approved and notice_active" stays green; so does adding
        `dispatching` alone or the ended states alone. The description
        says every state but `draft` and `pending_approval` keeps the desk
        it was signed under. A resident who received the notice, which a
        named human has since resolved, opens its page and finds a desk
        named as its owner that it was never sent under; the record of
        what was sent no longer says what was."""
        broken = _broken(EVERY_STATE_BUT_SIGNED_OR_ACTIVE)
        with _campus() as w:
            d = w._client()
            page = w.TestClient(w.app)
            for n, (fn, owner_after) in enumerate(((None, DESK),
                                                   (broken, DESK_B))):
                card = w._routed_card(
                    f"Loop Hall's gate lamp {n} is out after dark.",
                    f"attack546r2-ended-{n}@example.edu")
                [notice] = list(w._notices(d, card))
                r = d.post(f"/api/console/notices/{notice}/approve",
                           json={"reason": "the residents need to know"})
                self.assertEqual(r.status_code, 200, r.text)
                for _ in range(2):   # one beat arms, one sends
                    worker.beat(w.conn, tenant_id=T1, adapter=loop.FakeWire(),
                                email_adapter=loop.FakeMail(), now=NOW)
                r = d.post(f"/api/console/notices/{notice}/resolve",
                           json={"reason": "the lamp was replaced tonight"})
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(w._notices(d, card)[notice],
                                 ("notice_resolved", DESK))
                with w.conn.cursor() as cur:
                    cur.execute(
                        "SELECT page_token FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND notice_id = %s "
                        "ORDER BY page_token LIMIT 1", (T1, notice))
                    [token] = cur.fetchone()
                self.assertIn(f"Owner: {DESK}.", page.get(f"/n/{token}").text)
                r = _reroute(d, card, DESK_B, fn)
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(w._notices(d, card)[notice],
                                 ("notice_resolved", owner_after))
                self.assertIn(f"Owner: {owner_after}.",
                              page.get(f"/n/{token}").text)
        self._assert_the_witness_goes_red(
            broken, "a notice people received, since ended, moved to the "
            "new desk")

    # ── 7 ──────────────────────────────────────────────────────────────
    def test_7_an_answer_that_says_NO_notice_moved_turns_the_witness_red(
            self):
        """BLOCKING. Fault: the one witness that reads `notices_moved`
        reads it empty (the sent notice's case), so `reroute`'s return
        (route/apply.py:935) spelled `return []` stays green. The operator
        is told nothing of the card's notices moved while the draft the
        residents will receive now names the new desk: an act that touches
        people happened, and the system says it did not."""
        broken = _broken(NOTHING_MOVED)
        with _campus() as w:
            d = w._client()
            for n, (fn, answered) in enumerate(((None, True),
                                                (broken, False))):
                card = w._routed_card(
                    f"Loop Hall's porch lamp {n} flickers and goes out.",
                    f"attack546r2-answer-{n}@example.edu")
                [draft] = list(w._notices(d, card))
                r = _reroute(d, card, DESK_B, fn)
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(w._notices(d, card)[draft], ("draft", DESK_B))
                self.assertEqual(r.json()["notices_moved"],
                                 [draft] if answered else [])
        self._assert_the_witness_goes_red(
            broken, "the answer said no notice moved while the draft did")

    # ── 8 ──────────────────────────────────────────────────────────────
    def test_8_the_two_LIVE_ASSIGNMENT_refusals_swapped_turn_the_witness_red(
            self):
        """BLOCKING. Fault: the witness reads every refusal's status and
        never its words, so `reroute`'s choice between its two
        live-assignment sentences (route/apply.py:872-879) inverted stays
        green. An operator refused over a person who has not answered is
        told someone acknowledged the work, and leaves the card waiting on
        a silent assignee instead of moving that person with the
        person-level reassign; one refused over an acknowledgment is sent
        to the reassign, which refuses acknowledged work."""
        broken = _broken(SENTENCES_SWAPPED)
        with _campus() as w:
            d = w._client()
            for n, (fn, swapped) in enumerate(((None, False),
                                               (broken, True))):
                # a person who has not answered
                waiting = w._routed_card(
                    f"Loop Hall's bench lamp {n} is out by the path.",
                    f"attack546r2-waiting-{n}@example.edu")
                r = d.post(f"/api/console/cards/{waiting}/assign",
                           json={"assignee_ref": ASSIGNEE, "ack_minutes": 30})
                self.assertEqual(r.status_code, 200, r.text)
                # the #931 card: acknowledged, then routed by hand
                with w.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'routing_exception') RETURNING card_id", (T1,))
                    acked = str(cur.fetchone()[0])
                r = d.post(f"/api/console/cards/{acked}/assign",
                           json={"assignee_ref": ASSIGNEE, "ack_minutes": 30})
                self.assertEqual(r.status_code, 200, r.text)
                r = w._client(ASSIGNEE).post(
                    f"/api/console/assignments/{r.json()['assignment_id']}"
                    "/acknowledge", json={})
                self.assertEqual(r.status_code, 200, r.text)
                r = d.post(f"/api/console/cards/{acked}/route",
                           json={"owner_ref": DESK, "reason": "placed by hand"})
                self.assertEqual(r.status_code, 200, r.text)
                told = {}
                for name, card in (("waiting", waiting), ("acked", acked)):
                    r = _reroute(d, card, DESK_B, fn)
                    self.assertEqual(r.status_code, 409, r.text)
                    told[name] = r.json()["detail"]
                said_unanswered = UNANSWERED_WORDS in told["waiting"]
                said_acked = ACKED_WORDS in told["acked"]
                self.assertEqual((said_unanswered, said_acked),
                                 (not swapped, not swapped), told)
        self._assert_the_witness_goes_red(
            broken, "the two live-assignment refusals told the operator "
            "each other's reason")


if __name__ == "__main__":
    unittest.main()
