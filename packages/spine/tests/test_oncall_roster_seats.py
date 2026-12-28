"""The on-call roster names only seats a page can reach (DD-017; issues #1096, #1206, #1473, #1078).

The failures this witnesses, named before the door changed:
- A mistyped seat, another letter case, a seat switched off, a shield seat or another campus's operator is saved as
  primary or backup with a 200. Paging then texts nobody at that seat, and with no good backup no page is texted at all.
- A refusal that has already written: a revision, or the contact row a page names.
- A refusal that tells why: that a handle is unknown, switched off or a shield seat.
- One number for both seats: the backup's page rings the phone that did not answer.
- A gap between the check and the save: a seat switched off, or given a shield role, in between.
- Two seats saving at once: one of them with a mistake, or both right and each keeping the other waiting for ever.
- A save that only waits its turn and already keeps a seat from being switched off, and an emergency handoff from being
  claimed.

Every save goes through the public route (`PUT /api/console/oncall/roster`), signed in, the route connecting as the
application's own role; a page goes through the real sweep and `page_delivery.beat` to a fake wire. A race is held
open by a lock, and the wait is read from the database (`pg_blocking_pids`), never from seconds on a clock.

Fictional data only.
"""
import os
import pathlib
import sys
import threading
import time
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import page_delivery  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_page_delivery import (  # noqa: E402
    FakeWire, _breach_page, _operator, _session, _tenant)
from packages.spine.triage import handoff  # noqa: E402

A = db_util.TENANT                                  # synthetic (0001 seed)
B = "00000000-0000-4000-8000-000000000b5e"          # another fictional campus
SEAT, PW = "dean-rivera", "meridian-sandbox"
PRIMARY, BACKUP, LEFT, ELSEWHERE = "rs-primary", "rs-backup", "rs-left", "rs-elsewhere"
EP, EP_BACKUP, EP_OTHER = "+12015550161", "+12015550162", "+12015550163"
ROUTE = "/api/console/oncall/roster"
#: The roster's own lock: a save holds it from before its check until it is over.
TURN = "SELECT pg_advisory_lock(hashtextextended('spine.oncall_roster|' || %s, 0))"
OFF = "UPDATE spine.operators SET active = false WHERE tenant_id = %s AND handle = %s"
#: The longest any wait below may last. A bound on a failure, never a measure.
BOUND = 60

#: Every seat the door must refuse, by its cause. 0137 seeds the two shield seats.
REFUSED = {
    "no operator has it (a typing error)": "rs-primray",
    "another letter case": "RS-Primary",
    "switched off": LEFT,
    "the shield officer": "shield-officer",
    "the shield officer's backup": "shield-backup",
    "another campus's operator": ELSEWHERE,
}


def _good(primary=PRIMARY, backup=BACKUP):
    body = {"primary_ref": primary, "primary_endpoint": EP}
    if backup is not None:
        body.update(backup_ref=backup, backup_endpoint=EP_BACKUP)
    return body


class ARosterNamesOnlySeatsAPageCanReach(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": make_conninfo(db_util.DSN, options="-c role=spine_app"),
            "SPINE_TENANT_ID": A, "SPINE_SESSION_SECRET": "fictional-session-secret"})
        env.start()
        cls.addClassCleanup(env.stop)
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        from packages.spine.api.oncall_roster import _conn
        with _conn() as conn:
            assert conn.execute("SELECT current_user").fetchone() == ("spine_app",), "fixture: not the app's role"
        cls.app, cls.TestClient = app, TestClient
        cls.conn = _session(A)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            _tenant(cur, B, "rs-b", True)
            _operator(cur, B, ELSEWHERE)
            for handle in (PRIMARY, BACKUP, LEFT):
                _operator(cur, A, handle)
            cur.execute("UPDATE spine.operators SET active = false WHERE tenant_id = %s AND handle = %s", (A, LEFT))

    def setUp(self):
        """A good roster stands, and every seat is as the class made it."""
        self.client = self._signed_in()
        self._set_active(BACKUP, True)
        r = self.client.put(ROUTE, json=_good())
        self.assertEqual(r.status_code, 200, r.text)

    def _signed_in(self):
        client = self.TestClient(self.app)
        self.addCleanup(client.close)
        r = client.post("/api/console/session/login", json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        return client

    def _set_active(self, handle, active):
        self.conn.execute("UPDATE spine.operators SET active = %s WHERE tenant_id = %s AND handle = %s",
                          (active, A, handle))

    def _written(self):
        """Every roster row and the contact row of this campus, whole."""
        return (self.conn.execute("SELECT * FROM spine.oncall_roster WHERE tenant_id = %s ORDER BY revision, slot",
                                  (A,)).fetchall(),
                self.conn.execute("SELECT * FROM spine.oncall_contacts WHERE tenant_id = %s", (A,)).fetchall())

    def _refused(self, r, *seats):
        """422: first that nothing was saved, then exactly `seats` ((slot, handle), ...), each on its own line."""
        self.assertEqual(r.status_code, 422, r.text)
        detail = r.json()["detail"]
        self.assertEqual(detail["code"], "ROSTER_SEAT_NOT_PAGEABLE")
        first, *named, rule = detail["message"].split("\n")
        self.assertEqual(first, "Nothing was saved.")
        self.assertEqual(named, [f"{slot.capitalize()}: {handle}" for slot, handle in seats])
        return rule

    # ── the refusal ──────────────────────────────────────────────────────
    def test_every_seat_no_page_reaches_is_refused_as_primary_and_as_backup_and_NOTHING_is_written(self):
        before, read = self._written(), self.client.get(ROUTE).json()
        said = set()
        for cause, handle in REFUSED.items():
            for slot, body in (("primary", _good(primary=handle)), ("primary", _good(primary=handle, backup=None)),
                               ("backup", _good(backup=handle))):
                with self.subTest(cause, slot=slot, with_backup="backup_ref" in body):
                    said.add(self._refused(self.client.put(ROUTE, json=body), (slot, handle)))
                    self.assertEqual(self._written(), before, "a refused roster wrote")
        with self.subTest("both seats are wrong"):
            said.add(self._refused(self.client.put(ROUTE, json=_good("rs-primray", LEFT)),
                                   ("primary", "rs-primray"), ("backup", LEFT)))
        self.assertEqual(self._written(), before, "a refused roster wrote")
        self.assertEqual(self.client.get(ROUTE).json(), read)
        # One sentence for every cause: it never says why, nor that a shield seat is one of the causes.
        self.assertEqual(len(said), 1, said)
        [rule] = said
        self.assertIn("cannot be on call on this campus", rule)
        for hint in ("shield", "backup", "empty"):
            self.assertNotIn(hint, rule.lower())

    def test_ONE_number_for_both_seats_is_refused_and_nothing_is_written(self):
        before = self._written()
        r = self.client.put(ROUTE, json={**_good(), "backup_endpoint": EP})
        self.assertEqual(r.status_code, 422, r.text)
        self.assertEqual(r.json()["detail"]["code"], "ROSTER_SAME_NUMBER")
        self.assertEqual(r.json()["detail"]["message"].split("\n")[:3],
                         ["Nothing was saved.", f"Primary: {PRIMARY}", f"Backup: {BACKUP}"])
        self.assertNotIn("empty", r.text)
        self.assertNotIn(EP, r.text)
        self.assertEqual(self._written(), before)

    def test_after_a_refusal_the_OLD_roster_keeps_paging(self):
        """The harm itself: the mistake is made, and the next page still rings the phone of the roster in place."""
        self.client.put(ROUTE, json={"primary_ref": "rs-primray", "primary_endpoint": EP_OTHER})
        page, _card, _task = _breach_page(self.conn, A)
        wire = FakeWire()
        out = page_delivery.beat(self.conn, tenant_id=A, wire=wire)
        self.assertEqual([to for to, body, _ in wire.sent if page in body], [EP], out)
        self.assertEqual(self.conn.execute("SELECT contact_ref FROM spine.pages WHERE tenant_id = %s AND page_id = %s",
                                           (A, page)).fetchone()[0], PRIMARY)

    # ── at the same moment ───────────────────────────────────────────────
    def _other(self):
        """A second session of the campus's owner, to hold something open."""
        conn = _session(A)
        self.addCleanup(conn.close)
        return conn

    def _waiting(self, holder):
        """The sessions that wait for a lock `holder` has, or stands in line for before them."""
        return [pid for (pid,) in self.conn.execute(
            "SELECT pid FROM pg_stat_activity WHERE %s = ANY(pg_blocking_pids(pid))", (holder,))]

    def _waits_for(self, holder, count=1):
        """Until `count` sessions wait for a lock `holder` has. Returns False when `holder` keeps nobody waiting."""
        until = time.monotonic() + BOUND
        while time.monotonic() < until:
            if len(self._waiting(holder)) >= count:
                return True
            if self.ended.is_set():
                return False
            time.sleep(0.02)
        raise AssertionError("fixture: neither a lock wait nor the end came")

    def _start(self, fn):
        """`fn` in its own thread, which sets `self.ended` when it is over: (thread, box), the box holding its
        result or its exception."""
        self.ended, box = threading.Event(), {}

        def body(ended=self.ended):
            try:
                box["result"] = fn()
            except BaseException as exc:  # noqa: BLE001 — raised again by `_result`
                box["error"] = exc
            finally:
                ended.set()
        thread = threading.Thread(target=body, daemon=True)
        thread.start()
        return thread, box

    def _result(self, started):
        thread, box = started
        thread.join(BOUND)
        self.assertFalse(thread.is_alive(), "fixture: a thread did not finish")
        if "error" in box:
            raise box["error"]
        return box["result"]

    def test_a_seat_SWITCHED_OFF_or_given_a_SHIELD_role_during_the_save_is_refused(self):
        """The change is written and not yet committed when the save arrives: the save waits for it, then refuses."""
        changes = {
            "switched off": "UPDATE spine.operators SET active = false WHERE handle = %s AND tenant_id = %s",
            # A campus has one shield backup at most (0137), so the role passes to the seat.
            "given a shield role": "UPDATE spine.operator_roles SET handle = %s WHERE tenant_id = %s "
                                   "AND role = 'shield_backup'",
        }
        self.addCleanup(self.conn.execute, changes["given a shield role"], ("shield-backup", A))
        for name, change in changes.items():
            with self.subTest(name):
                handle = "rs-moment-" + name.split()[0]
                with self.conn.cursor() as cur:
                    _operator(cur, A, handle)
                before, other = self._written(), self._other()
                with other.transaction():
                    other.execute(change, (handle, A))
                    save = self._start(lambda h=handle: self.client.put(ROUTE, json=_good(backup=h)))
                    waited = self._waits_for(other.info.backend_pid)
                self._refused(self._result(save), ("backup", handle))
                self.assertTrue(waited, "the save did not wait for the open change")
                self.assertEqual(self._written(), before)

    def _hold_the_roster(self):
        """The lock a save waits for before its check, held by another session."""
        other = self._other()
        other.execute(TURN, (A,))
        self.addCleanup(other.execute, "SELECT pg_advisory_unlock_all()")
        return other

    def _hold_the_first_row(self):
        """What a save needs after its check, for its first row, held by another session until its ROLLBACK."""
        other = self._other()
        other.execute("BEGIN")
        other.execute("LOCK TABLE spine.oncall_roster IN SHARE MODE")
        self.addCleanup(other.execute, "ROLLBACK")
        return other

    def test_a_seat_that_PASSED_the_check_stays_as_it_was_until_the_roster_is_saved(self):
        """The save stands between its check and its first row; a switch-off that comes then waits for it."""
        holder = self._hold_the_first_row()
        save = self._start(lambda: self.client.put(ROUTE, json=_good()))
        self.assertTrue(self._waits_for(holder.info.backend_pid), "fixture: the save is not between check and row")
        [saver] = self._waiting(holder.info.backend_pid)
        off = self._start(lambda: self._other().execute(OFF, (A, BACKUP)))
        waited = self._waits_for(saver)
        holder.execute("ROLLBACK")
        r = self._result(save)
        self._result(off)
        self.assertTrue(waited, "a seat was switched off between the check and the save")
        self.assertEqual((r.status_code, r.json()["backup"]["seat_ref"]), (200, BACKUP), r.text)

    def test_a_switch_off_waits_for_the_save_UNDER_WAY_and_not_for_the_one_that_WAITS_ITS_TURN(self):
        """Save 1 stands inside its transaction, its backup is being switched off, save 2 comes after that. When save 1
        ends, the seat is switched off and an emergency handoff is claimed, while save 2 still waits its turn. Another
        session has the turn between the two saves, so that nothing here hangs on who is faster."""
        card = self.conn.execute("INSERT INTO spine.cards (tenant_id, base, overlay) VALUES (%s, 'received', "
                                 "'contact_attempted') RETURNING card_id", (A,)).fetchone()[0]
        handoff.sweep(self.conn, tenant_id=A, fake=None, claimant="fictional-round")
        [(episode,)] = self.conn.execute("SELECT episode_id FROM spine.emergency_handoffs WHERE tenant_id = %s "
                                         "AND card_id = %s", (A, card)).fetchall()
        later, row, between = self._signed_in(), self._hold_the_first_row(), self._other()
        first = self._start(lambda: self.client.put(ROUTE, json=_good()))
        self.assertTrue(self._waits_for(row.info.backend_pid), "fixture: save 1 is not inside its transaction")
        [saver] = self._waiting(row.info.backend_pid)
        turn = self._start(lambda: between.execute(TURN, (A,)))
        self.assertTrue(self._waits_for(saver), "fixture: the turn after save 1 is not taken")
        off = self._start(lambda: self._other().execute(OFF, (A, BACKUP)))
        off_ended = self.ended
        self.assertTrue(self._waits_for(saver, count=2), "the switch-off did not wait for save 1")
        second = self._start(lambda: later.put(ROUTE, json=_good()))
        self.assertTrue(self._waits_for(between.info.backend_pid), "fixture: save 2 does not wait its turn")
        [waiter] = self._waiting(between.info.backend_pid)

        row.execute("ROLLBACK")
        saved = self._result(first)
        self._result(turn)
        self.ended = off_ended
        kept = self._waits_for(waiter)      # until the seat is off, or its switch-off waits for save 2
        claim = self.client.post(f"/api/console/emergency-handoffs/{episode}/claim",
                                 json={"request_id": str(uuid.uuid4()), "reason": "Fictional claim."})
        in_line = second[0].is_alive()
        between.execute("SELECT pg_advisory_unlock_all()")
        answer = self._result(second)
        self._result(off)
        self.assertEqual((kept, claim.status_code), (False, 200),
                         f"a save that only waits its turn kept the seat from being switched off: {claim.text}")
        self.assertTrue(in_line, "fixture: save 2 did not wait its turn")
        self.assertEqual((saved.status_code, saved.json()["backup"]["seat_ref"]), (200, BACKUP), saved.text)
        self._refused(answer, ("backup", BACKUP))
        self.assertEqual(self.client.get(ROUTE).json(), saved.json())

    def test_TWO_savers_at_once_one_with_a_mistake_leave_the_good_roster(self):
        before = self._written()[0]
        holder = self._hold_the_roster()
        right, wrong = self._signed_in(), self._signed_in()
        good = self._start(lambda: right.put(ROUTE, json={"primary_ref": BACKUP, "primary_endpoint": EP_OTHER}))
        self.assertTrue(self._waits_for(holder.info.backend_pid), "fixture: the good save is not under way")
        bad = self._start(lambda: wrong.put(ROUTE, json=_good(primary="rs-primray")))
        self._waits_for(holder.info.backend_pid, count=2)   # the mistake waits its turn too; the old door then saves it
        holder.execute("SELECT pg_advisory_unlock_all()")
        r = self._result(good)
        self.assertEqual(r.status_code, 200, r.text)
        self._refused(self._result(bad), ("primary", "rs-primray"))
        rows, [contact] = self._written()
        self.assertEqual([row[1:5] for row in rows[len(before):]],
                         [(r.json()["revision"], "primary", BACKUP, EP_OTHER)])
        self.assertEqual(self.client.get(ROUTE).json(), r.json())
        self.assertIn(BACKUP, contact)

    def test_TWO_good_savers_at_once_both_save_whole_one_after_the_other(self):
        """The same two seats, each way round. A save asks for the next number only when it has its turn."""
        before = self._written()[0]
        holder = self._hold_the_roster()
        started = []
        for count, body in enumerate((_good(), _good(BACKUP, PRIMARY)), start=1):
            client = self._signed_in()
            started.append(self._start(lambda c=client, b=body: c.put(ROUTE, json=b)))
            self.assertTrue(self._waits_for(holder.info.backend_pid, count=count), "fixture: a save is not under way")
        holder.execute("SELECT pg_advisory_unlock_all()")
        answers = [self._result(one) for one in started]
        self.assertEqual([r.status_code for r in answers], [200, 200], [r.text for r in answers])
        first = before[-1][1] + 1
        rows, [contact] = self._written()
        saved = [row[1:4] for row in rows[len(before):]]
        self.assertEqual(sorted(revision for revision, _, _ in saved), [first, first, first + 1, first + 1])
        self.assertEqual({revision: {slot: seat for n, slot, seat in saved if n == revision}
                          for revision in (first, first + 1)},
                         {r.json()["revision"]: {slot: r.json()[slot]["seat_ref"] for slot in ("primary", "backup")}
                          for r in answers})
        self.assertIn(self.client.get(ROUTE).json()["primary"]["seat_ref"], contact)


if __name__ == "__main__":
    unittest.main()
