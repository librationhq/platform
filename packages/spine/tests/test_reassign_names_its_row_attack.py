"""Two dispatchers redirect the same unanswered hand-off: the second press
names a row the first one has just closed.

The reassign route reads the named row outside the store's lock (its
live-row guard), and the store's write is keyed on the CARD
(`card_id = %s AND state = 'assigned'`), not on the assignment the press
named. The acknowledgment paths were cured of this exact split by #846
(#849); the reassign path keeps it. Fictional campus and seats only, all
through the signed-in console.
"""
import threading
import time
import unittest
from unittest import mock

from packages.spine.tests import db_util, test_console_dispatch as dispatch

T = dispatch.TENANT
PW = dispatch.PW
HANDLE = dispatch.HANDLE
SECOND = "dispatch-two"
NOT_LIVE = "this assignment is not the card's live one"


class ReassignNamesItsRow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        dispatch.Dispatch.open_dispatch_fixture()
        cls.addClassCleanup(dispatch.Dispatch.tearDownClass)
        with dispatch.Dispatch.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s,%s,'Dispatch Two',"
                "crypt(%s,gen_salt('bf')))", (T, SECOND, PW))
        cls.case = dispatch.Dispatch()

    def _client(self, handle):
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        c = TestClient(app)
        r = c.post("/api/console/session/login",
                   json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        return c

    def _rows(self, card):
        return dispatch.Dispatch.conn.execute(
            "SELECT state, assignee_ref, assigned_by FROM "
            "spine.assignment_states WHERE tenant_id = %s AND card_id = %s "
            "ORDER BY assigned_at, assignment_id", (T, card)).fetchall()

    def _reassigns(self, card):
        return dispatch.Dispatch.conn.execute(
            "SELECT payload->>'from', payload->>'to', payload->>'by', "
            "payload->>'reason' FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'assign.reassigned' "
            "ORDER BY created_at, staging_id", (T, card)).fetchall()

    def _open_card(self, one):
        card = self.case._card()
        r = one.post(f"/api/console/cards/{card}/assign",
                     json={"assignee_ref": "facilities-day", "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        return card, r.json()["assignment_id"]

    @unittest.expectedFailure
    def test_a_press_overtaken_by_a_COMMITTED_reassign_redirects_NOBODY_it_was_not_aimed_at(
            self):
        """EXPECTED_FAILURE: the reassign store writes only the assignment the press named, under the card lock, and answers the not-the-live-one 409 when another reassignment closed it first (the #849 cure, carried to the reassign path)
        EXPECTED_FAILURE_PATH: packages/spine/assign/store.py
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py

        Dispatcher two presses "reassign" on facilities-day's row. Between
        her route's live-row guard and her store write, dispatcher one's
        own reassignment of that row to grounds-night commits (the window
        is placed by construction: the first press is made, to completion,
        inside the second press's call to the store)."""
        from packages.spine.api import console_api
        one, two = self._client(HANDLE), self._client(SECOND)
        card, named = self._open_card(one)
        real = console_api.reassign
        first = {}

        def overtaken(conn, **kw):
            if kw["by"] == SECOND and not first:
                first["r"] = one.post(
                    f"/api/console/assignments/{named}/reassign",
                    json={"assignee_ref": "grounds-night", "ack_minutes": 30,
                          "reason": "facilities-day is off shift"})
            return real(conn, **kw)

        with mock.patch.object(console_api, "reassign", overtaken):
            r = two.post(f"/api/console/assignments/{named}/reassign",
                         json={"assignee_ref": "switchboard-night",
                               "ack_minutes": 30,
                               "reason": "facilities-day did not answer"})
        self.assertEqual(first["r"].status_code, 200, first["r"].text)
        observed = (r.status_code, self._rows(card), self._reassigns(card))
        self.assertEqual(observed, (
            409,
            [("reassigned", "facilities-day", HANDLE),
             ("assigned", "grounds-night", HANDLE)],
            [("facilities-day", "grounds-night", HANDLE,
              "facilities-day is off shift")]),
            f"the second press answered {r.status_code} {r.text}: it "
            "redirected grounds-night's new hand-off, a row it never named")
        self.assertIn(NOT_LIVE, r.json()["detail"])

    @unittest.expectedFailure
    def test_a_press_held_behind_an_IN_FLIGHT_reassign_is_refused_TRULY_and_writes_nothing(
            self):
        """EXPECTED_FAILURE: the reassign store writes only the assignment the press named, under the card lock, and answers the not-the-live-one 409 when another reassignment closed it first (the #849 cure, carried to the reassign path)
        EXPECTED_FAILURE_PATH: packages/spine/assign/store.py
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py

        Dispatcher one's reassignment is parked inside its transaction,
        after it closed the named row; dispatcher two's press on the same
        row is confirmed waiting on that row's lock; then one is released.
        One act lands and the second writes nothing (both hold today); the
        second's refusal must be true of the card: grounds-night's new
        hand-off is open, so "there is no unacknowledged hand-off on this
        card" is untrue, and the not-the-live-one sentence is the true one."""
        from packages.spine.assign import store
        one, two = self._client(HANDLE), self._client(SECOND)
        card, named = self._open_card(one)
        real_stage = store._stage
        parked, release = threading.Event(), threading.Event()

        def park(cur, tenant_id, card_id, literal, payload):
            real_stage(cur, tenant_id, card_id, literal, payload)
            if literal == "assign.reassigned" and payload["by"] == HANDLE:
                parked.set()
                release.wait(60)

        out = {}

        def press(name, c, seat, reason):
            out[name] = c.post(f"/api/console/assignments/{named}/reassign",
                               json={"assignee_ref": seat, "ack_minutes": 30,
                                     "reason": reason})

        with mock.patch.object(store, "_stage", park):
            a = threading.Thread(target=press, args=(
                "one", one, "grounds-night", "facilities-day is off shift"))
            a.start()
            self.assertTrue(parked.wait(30), "the first press never parked")
            b = threading.Thread(target=press, args=(
                "two", two, "switchboard-night",
                "facilities-day did not answer"))
            b.start()
            waiting = 0
            for _ in range(300):
                waiting = dispatch.Dispatch.conn.execute(
                    "SELECT count(*) FROM pg_stat_activity WHERE "
                    "wait_event_type = 'Lock' AND query LIKE "
                    "'%%UPDATE spine.assignment_states%%'").fetchone()[0]
                if waiting:
                    break
                time.sleep(0.1)
            self.assertEqual(waiting, 1, "the second press never waited")
            release.set()
            a.join(60)
            b.join(60)
        self.assertEqual(out["one"].status_code, 200, out["one"].text)
        self.assertEqual(out["two"].status_code, 409, out["two"].text)
        self.assertEqual(self._rows(card), [
            ("reassigned", "facilities-day", HANDLE),
            ("assigned", "grounds-night", HANDLE)])
        self.assertEqual(len(self._reassigns(card)), 1)
        self.assertIn(NOT_LIVE, out["two"].json()["detail"])


if __name__ == "__main__":
    unittest.main()
