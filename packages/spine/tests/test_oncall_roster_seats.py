"""The on-call roster names only seats a page can reach (DD-017; issues #1096, #1206, #1473, #1078).

The failures this witnesses, named before the door changed:
- A mistyped seat, another letter case, a seat switched off, a shield seat or another campus's operator is saved as
  primary or backup with a 200. Paging then texts nobody at that seat, and with no good backup no page is texted at all.
- A refusal that has already written: a revision, or the contact row a page names.
- A refusal that tells why: that a handle is unknown, switched off or a shield seat.
- One number for both seats: the backup's page rings the phone that did not answer.
- A seat switched off, or given a shield role, while the save waits or writes, and saved all the same; or a roster saved
  by somebody who was made a shield seat meanwhile.
- Two people saving at once, one of them with a mistake: the good roster is lost, or mixed with the other.
- A save under way that holds somebody up: a seat cannot be switched off, a role not given, an emergency handoff not
  claimed or a page not texted until it is over.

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
#: The roster's own lock: a save holds it from before its first row until it is over.
TURN = "SELECT pg_advisory_lock(hashtextextended('spine.oncall_roster|' || %s, 0))"
OFF = "UPDATE spine.operators SET active = false WHERE tenant_id = %s AND handle = %s"
#: A campus has one shield backup at most (0137), so the role passes from seat to seat.
SHIELD = "UPDATE spine.operator_roles SET handle = %s WHERE tenant_id = %s AND role = 'shield_backup'"
#: With this trigger a save stands at its COMMIT for as long as another session holds the lock `LAST`.
LAST = 3976
STAND = f"""
    CREATE FUNCTION public.rs_stand() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN
        PERFORM pg_advisory_xact_lock_shared({LAST}); RETURN NULL; END $$;
    CREATE CONSTRAINT TRIGGER rs_stand AFTER INSERT ON spine.oncall_roster DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION public.rs_stand()"""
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

    def _signed_in(self, handle=SEAT):
        client = self.TestClient(self.app)
        self.addCleanup(client.close)
        r = client.post("/api/console/session/login", json={"handle": handle, "password": PW})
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

    def _goes_through(self, act):
        """`act(session)` in a session and a thread of its own. (True when it ends and False when it has to wait for a
        lock, what `_result` takes)"""
        conn = self._other()
        started, until = self._start(lambda: act(conn)), time.monotonic() + BOUND
        while time.monotonic() < until:
            if self.ended.is_set():
                return True, started
            [(waits,)] = self.conn.execute("SELECT cardinality(pg_blocking_pids(%s)) > 0", (conn.info.backend_pid,))
            if waits:
                return False, started
            time.sleep(0.02)
        raise AssertionError("fixture: neither a lock wait nor the end came")

    def test_what_LANDS_while_the_save_waits_or_writes_is_still_refused_and_NOTHING_stays(self):
        """The save has written its two seats and stands before the contact row when the change is made. The look at the
        seats comes after that, so it sees the change, and what was written goes with the refusal."""
        with self.conn.cursor() as cur:
            for handle in ("rs-goes", "rs-shielded", "rs-signer"):
                _operator(cur, A, handle)
        self.addCleanup(self.conn.execute, SHIELD, ("shield-backup", A))
        for name, change, args, signer, backup in (
                ("a seat is switched off", OFF, (A, "rs-goes"), SEAT, "rs-goes"),
                ("a seat is given a shield role", SHIELD, ("rs-shielded", A), SEAT, "rs-shielded"),
                ("the one who saves is given a shield role", SHIELD, ("rs-signer", A), "rs-signer", BACKUP)):
            with self.subTest(name):
                before, client, contact = self._written(), self._signed_in(signer), self._other()
                contact.execute("BEGIN")
                contact.execute("SELECT 1 FROM spine.oncall_contacts WHERE tenant_id = %s FOR UPDATE", (A,))
                save = self._start(lambda c=client, b=backup: c.put(ROUTE, json=_good(backup=b)))
                stands = self._waits_for(contact.info.backend_pid)
                through, changed = self._goes_through(lambda conn, c=change, a=args: conn.execute(c, a))
                contact.execute("ROLLBACK")
                r = self._result(save)
                self._result(changed)
                self.assertTrue(stands, "fixture: the save does not stand between its rows")
                self.assertTrue(through, "the change waited for the save")
                if signer == SEAT:
                    self._refused(r, ("backup", backup))
                else:
                    self.assertEqual(r.status_code, 403, r.text)
                    self.assertEqual(r.json()["detail"]["code"], "shield_seat")
                self.assertEqual(self._written(), before)

    def test_a_save_UNDER_WAY_holds_up_NOBODY_and_the_next_page_skips_a_seat_switched_off_meanwhile(self):
        """The save has done everything but its COMMIT, so it holds all it will ever hold. Its new primary is switched
        off, a role is given, an emergency handoff is claimed and a page is texted, none of them waiting. The roster is
        then saved with a seat that is off, as it would be one moment later: the next page goes to the backup."""
        seat = "rs-instant"
        with self.conn.cursor() as cur:
            _operator(cur, A, seat)
        self.conn.execute(STAND)
        self.addCleanup(self.conn.execute, "DROP FUNCTION public.rs_stand() CASCADE")
        card = self.conn.execute("INSERT INTO spine.cards (tenant_id, base, overlay) VALUES (%s, 'received', "
                                 "'contact_attempted') RETURNING card_id", (A,)).fetchone()[0]
        handoff.sweep(self.conn, tenant_id=A, fake=None, claimant="fictional-round")
        [(episode,)] = self.conn.execute("SELECT episode_id FROM spine.emergency_handoffs WHERE tenant_id = %s "
                                         "AND card_id = %s", (A, card)).fetchall()
        page, wire, claimer, end = _breach_page(self.conn, A)[0], FakeWire(), self._signed_in(), self._other()
        end.execute("SELECT pg_advisory_lock(%s)", (LAST,))
        self.addCleanup(end.execute, "SELECT pg_advisory_unlock_all()")
        save = self._start(lambda: self.client.put(ROUTE, json={**_good(primary=seat), "primary_endpoint": EP_OTHER}))
        self.assertTrue(self._waits_for(end.info.backend_pid), "fixture: the save does not stand at its COMMIT")

        off, one = self._goes_through(lambda conn: conn.execute(OFF, (A, seat)))
        role, two = self._goes_through(lambda conn: conn.execute(
            "INSERT INTO spine.operator_roles (tenant_id, handle, role, granted_by) "
            "VALUES (%s, %s, 'on_call', 'hand:rs')", (A, BACKUP)))
        claim = claimer.post(f"/api/console/emergency-handoffs/{episode}/claim",
                             json={"request_id": str(uuid.uuid4()), "reason": "Fictional claim."})
        paged, three = self._goes_through(lambda conn: page_delivery.beat(conn, tenant_id=A, wire=wire))
        texted, standing = [to for to, body, _ in wire.sent if page in body], save[0].is_alive()
        end.execute("SELECT pg_advisory_unlock_all()")
        saved = self._result(save)
        for started in (one, two, three):
            self._result(started)
        self.assertTrue(standing, "fixture: the save was over too early")
        for who, got, wanted in (("a switch-off", off, True), ("a role change", role, True),
                                 ("an emergency claim", claim.status_code, 200),
                                 ("a page, to the roster in place", (paged, texted), (True, [EP]))):
            with self.subTest(who):
                self.assertEqual(got, wanted, "held up by a save under way")
        self.assertEqual((saved.status_code, saved.json()["primary"]["seat_ref"]), (200, seat), saved.text)
        page, wire = _breach_page(self.conn, A)[0], FakeWire()
        page_delivery.beat(self.conn, tenant_id=A, wire=wire)
        self.assertEqual([to for to, body, _ in wire.sent if page in body], [EP_BACKUP])

    def _hold_the_roster(self):
        """The lock a save waits for before its first row, held by another session."""
        other = self._other()
        other.execute(TURN, (A,))
        self.addCleanup(other.execute, "SELECT pg_advisory_unlock_all()")
        return other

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


if __name__ == "__main__":
    unittest.main()
