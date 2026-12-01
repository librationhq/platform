"""Attack on issue 546, round three: two desk changes of one card at once.

`POST /api/console/cards/{id}/reroute` (`route/apply.py::reroute`) seals its
`route.resolved` through `commit_action`, which stages it with
`created_at = now()` (`route/apply.py:511-514`): the START of the act's
transaction, taken before the act asks for the card's lock
(`route/apply.py:917-922`). Every reader of the card's desk picks "the newest
route seal" by `created_at` first: the reroute's own "desk it is on" read
(`route/apply.py:880-885`), the reporter's receipt (`api/receipt_door.py`,
`_STATUS`), the stale arm's clock (`escalation.py`) and the work-order packet
(`workorder/store.py::compose_packet`).

So two desk changes of one card, the one that BEGAN first winning the lock
second, both answer 200, and the seal of the act that committed LAST is the
older by `created_at`. The card's draft and its last sealed act put it on the
second act's desk; every reader names the first act's desk.

BLOCKING (a failure of what the change claims to support, on the supported
way of running: two console requests at once in one process):
  1. The reporter's page tells her the report was given to a desk it is not
     on, and an operator who then asks to move the card to that desk is told
     "the card is already on that desk. Nothing was written." while its draft
     notice names the other desk. Nobody can see which desk holds the work.

The test holds the state open by construction: the first act's transaction
is begun and is held, by an injected wait, before it asks for the card's
lock; the second act runs whole; then the first goes on.

WITNESS GAP (not a finding; `WitnessGapTest`, which passes at the head): the
move is one transaction, seal and draft together. With the notice update
moved after the transaction (its own autocommit statement), the change's own
witness stays green; this module's gap test, which stops the move at the
draft's row lock and reads the card from another connection, goes red.

Fictional campus only; every clock is passed in.
"""
import contextlib
import pathlib
import sys
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.route import apply as route_apply  # noqa: E402
from packages.spine.route.resolve import _release_in_force  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_living_loop as loop  # noqa: E402
# A module, never its class: a TestCase bound to a name in this module would
# be collected and run here too.
from packages.spine.tests import (  # noqa: E402
    test_reroute_unacknowledged_work as witness)

T1 = witness.T1
DESK, DESK_B, REASON = witness.DESK, witness.DESK_B, witness.REASON
#: A third duty seat of the release in force, added by this module.
DESK_C = "seat-loop-lighting"
LABELS = {DESK: "Loop Facilities", DESK_B: "Loop Grounds",
          DESK_C: "Loop Lighting"}
SAME_DESK = witness.SAME_DESK


@contextlib.contextmanager
def _campus():
    """The witness's own campus, built by its own `setUpClass`, with a third
    duty seat in the release in force; torn down before the witness itself
    runs, which builds its own."""
    case = witness.RerouteUnacknowledgedWork
    case.setUpClass()
    try:
        w = case("test_the_TUPLE_refuses_a_track_past_owner_assigned_by_itself")
        with w.conn.cursor() as cur:
            release, ontology = _release_in_force(cur, T1)
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,"
                "'duty_seat',%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (T1, release, ontology, DESK_C, LABELS[DESK_C]))
        with mock.patch.dict(damper.ADMISSION,
                             {"unverified_per_window": 500}):
            yield w
    finally:
        case.tearDownClass()


class TwoReroutesAtOnceTest(unittest.TestCase):

    def test_1_two_REROUTES_at_once_and_every_reader_names_the_desk_the_card_is_on(
            self):
        """BLOCKING. Fault: route/apply.py:926 stages the reroute's seal with
        the transaction's start as its `created_at` (route/apply.py:511-514),
        and the desk readers order by it (route/apply.py:880-885,
        api/receipt_door.py `_STATUS`); the act that began first and
        committed last is not the newest. One outcome, told truly: whichever
        answers stand, the desk her receipt names, the desk the newest route
        seal names and the desk the card's draft names are one desk, and the
        door does not call the card "already on" a desk it is not on."""
        with _campus() as w:
            first_seat, second_seat = w._client(), w._client(loop.OTHER_SEAT)
            her = w.TestClient(w.app)
            r = her.post("/api/reports", json={
                "reporter_ref": "attack546-r3-two@example.edu",
                "content_text": "The lamps along Loop Hall's front walk are "
                                "out."})
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(r.json()["disposition"], "admitted", r.text)
            receipt, card = r.json()["receipt"], r.json()["card_id"]
            w._beat(confident=True)
            self.assertEqual(w._tuple(card), ("active", "owner_assigned"))
            [draft] = list(w._notices(first_seat, card))

            def her_page():
                her.cookies.clear()   # she holds only her receipt
                page = her.get(f"/r/{receipt}")
                self.assertEqual(page.status_code, 200, page.text)
                return page.text

            # The control: her page names the desk the card was routed to.
            self.assertIn(f"has been given to {LABELS[DESK]}.", her_page())

            # The injected wait: the FIRST act's transaction is begun (its
            # first statement has run inside it) and it has not asked for
            # the card's lock; it goes on once the second act has answered.
            real = route_apply.assert_session_tenant
            began, go = threading.Event(), threading.Event()
            calls, guard = [], threading.Lock()

            def held(cur, tenant_id):
                real(cur, tenant_id)
                # each act's transaction start, read inside it
                cur.execute("SELECT now()")
                began_at = cur.fetchone()[0]
                with guard:
                    mine = not calls
                    calls.append(began_at)
                if mine:
                    began.set()
                    if not go.wait(120):
                        raise AssertionError("the second act never answered")

            answers = {}

            def first_act():
                answers["first"] = first_seat.post(
                    f"/api/console/cards/{card}/reroute",
                    json={"owner_ref": DESK_C, "reason": REASON})

            with mock.patch.object(route_apply, "assert_session_tenant",
                                   held):
                act = threading.Thread(target=first_act)
                act.start()
                try:
                    self.assertTrue(began.wait(120),
                                    "the first act never began")
                    answers["second"] = second_seat.post(
                        f"/api/console/cards/{card}/reroute",
                        json={"owner_ref": DESK_B, "reason": REASON})
                finally:
                    go.set()
                    act.join(120)
            self.assertFalse(act.is_alive())
            self.assertEqual(answers["second"].status_code, 200,
                             answers["second"].text)
            self.assertIn(answers["first"].status_code, (200, 409),
                          answers["first"].text)

            # The construction, read back: the act that asked first began
            # its transaction first (`calls[0]`, before the second act's
            # `calls[1]`) and, where it stood, committed second.
            self.assertLess(calls[0], calls[1], "the construction did not "
                            "hold: the first act did not begin first")
            with w.conn.cursor() as cur:
                cur.execute(
                    "SELECT payload->>'owner_ref' FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s AND literal = "
                    "'route.resolved' AND payload ? 'rerouted_from' "
                    "ORDER BY staging_seq", (T1, card))
                staged = [owner for (owner,) in cur.fetchall()]
            self.assertEqual(
                staged, [DESK_B, DESK_C]
                if answers["first"].status_code == 200 else [DESK_B])
            on = (DESK_C if answers["first"].status_code == 200 else DESK_B)
            other = DESK_B if on == DESK_C else DESK_C

            # Her page: the desk the card is on, never the other.
            page = her_page()
            self.assertNotIn(
                f"has been given to {LABELS[other]}.", page,
                "her page names a desk the card's last move took it off")
            self.assertIn(f"has been given to {LABELS[on]}.", page)
            # The card's own record: the newest route seal, as its readers
            # order them, names the desk its draft names.
            with w.conn.cursor() as cur:
                cur.execute(
                    "SELECT payload->>'owner_ref' FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s AND literal = "
                    "'route.resolved' ORDER BY created_at DESC, "
                    "staging_seq DESC LIMIT 1", (T1, card))
                [(newest,)] = cur.fetchall()
            self.assertEqual(w._notices(first_seat, card)[draft],
                             ("draft", on))
            self.assertEqual(newest, on, "the newest route seal names a "
                             "desk the card's draft does not")
            # The door: a move to the other desk is a move, never "already
            # on that desk".
            r = first_seat.post(f"/api/console/cards/{card}/reroute",
                                json={"owner_ref": other, "reason": REASON})
            self.assertNotEqual(r.json().get("detail"), SAME_DESK, r.text)
            self.assertEqual(r.status_code, 200, r.text)


class WitnessGapTest(unittest.TestCase):
    """Not a finding: the head keeps the rule below, and the change's own
    tests stay green when it is broken. Kept here as the test that kills
    that break."""

    def test_gap_1_no_reader_sees_the_new_seal_beside_a_draft_on_the_old_desk(
            self):
        """The change claims the move is ONE transaction: the seal and the
        draft's desk land together. A third connection holds the draft's
        row lock, so the desk change stops at its notice update; a reader
        on its own connection then sees the card whole on one desk, old or
        new, never the new seal beside a draft naming the old desk."""
        with _campus() as w:
            d = w._client()
            card = w._routed_card(
                "The lamp at Loop Hall's library steps is out.",
                "attack546-r3-gap1@example.edu")
            [draft] = list(w._notices(d, card))

            def seen():
                with w.conn.cursor() as cur:
                    cur.execute(
                        "SELECT payload->>'owner_ref' FROM "
                        "spine.event_staging WHERE tenant_id = %s AND "
                        "card_id = %s AND literal = 'route.resolved' ORDER "
                        "BY created_at DESC, staging_seq DESC LIMIT 1",
                        (T1, card))
                    [(seal,)] = cur.fetchall()
                    cur.execute("SELECT owner_ref FROM spine.notices WHERE "
                                "tenant_id = %s AND notice_id = %s",
                                (T1, draft))
                    [(notice,)] = cur.fetchall()
                return seal, notice

            answers = {}

            def move():
                answers["move"] = d.post(
                    f"/api/console/cards/{card}/reroute",
                    json={"owner_ref": DESK_B, "reason": REASON})

            with _owner_connection() as holder:
                with holder.cursor() as cur:
                    cur.execute("SELECT 1 FROM spine.notices WHERE "
                                "tenant_id = %s AND notice_id = %s "
                                "FOR UPDATE", (T1, draft))
                act = threading.Thread(target=move)
                act.start()
                try:
                    self.assertTrue(_a_backend_waits_on_a_lock(w),
                                    "the desk change never reached the "
                                    "draft's row")
                    between = seen()
                finally:
                    holder.rollback()
                    act.join(120)
            self.assertEqual(answers["move"].status_code, 200,
                             answers["move"].text)
            self.assertIn(between, {(DESK, DESK), (DESK_B, DESK_B)},
                          "a reader saw the new seal beside a draft naming "
                          "the old desk")
            self.assertEqual(seen(), (DESK_B, DESK_B))


def _owner_connection():
    """A second connection to the database `_campus()` built (its class's
    own `setUpClass` called `start_db()`), as its owner: the third party
    that holds a row lock."""
    return psycopg.connect(db_util.DSN)


def _a_backend_waits_on_a_lock(w, timeout=60):
    """Whether, within `timeout` seconds, some backend of this database waits
    on a lock: a bounded read of a condition, never a sleep past a race."""
    deadline = time.monotonic() + timeout
    with w.conn.cursor() as cur:
        while time.monotonic() < deadline:
            cur.execute("SELECT count(*) FROM pg_stat_activity WHERE "
                        "wait_event_type = 'Lock' AND state = 'active'")
            if cur.fetchone()[0]:
                return True
            time.sleep(0.05)
    return False


if __name__ == "__main__":
    unittest.main()
