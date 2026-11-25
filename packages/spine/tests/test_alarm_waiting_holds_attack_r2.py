"""The attack on pull request #826 (#690, slice one), round two, by the
reviewer who built none of it.

Round two's cure for R2 (#842): in `route/apply.py`'s `commit_action`, the
seal's payload (for the worker's terminal pass, the proof check
`worker._checkpoint_over`) is computed BEFORE the act tries the web door's
channel lock, in its own savepoint; its value, or the exception it raised,
is kept and used, or raised again, where `payload(before)` ran before.

What these tests drive, on a real PostgreSQL, through the worker's own
`beat` on its own long-lived connection (the shipped role), with the doors
and the drain as `spine_app`:

  * R6: a DATABASE fault inside the proof check (a statement the database
    refuses, injected into the check's own connection). The savepoint is
    what keeps that fault from poisoning the act's transaction, and the
    ride-back double cannot show it (its savepoint is a Python copy of the
    state, and a refused statement aborts nothing there). A card her alarm
    holds must hold at `guard`, as before the cure; an admitted card at
    `seal`, naming the fault; nothing written; the card's row still the
    act's after its savepoint rolled back; no lock left;
  * R8: no proof check ever runs while the worker holds the web door's
    channel lock: read from `pg_locks` at the moment of each call, never
    timed. Across a beat that seals one card and holds another for her
    waiting alarm.

Fictional campus and identities only (`example.edu`).
"""
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_alarm_waiting_holds_attack_r1 as r1  # noqa: E402,E501
from packages.spine.tests import test_repeat_alarm_holds as made  # noqa: E402


def _door_lock_held(conn, pid):
    """Whether session `pid` holds the web door's channel lock now (any
    granted advisory lock: the act takes no other)."""
    return conn.execute(
        "SELECT count(*) FROM pg_locks WHERE pid = %s AND locktype = "
        "'advisory' AND granted", (pid,)).fetchone()[0] > 0


class TheProofCheckBeforeTheTry(r1._Campus, unittest.TestCase):
    """One class database."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        r1._set_up_class(cls)

    def _two_at_the_gate(self, wconn):
        """Two cards at the terminal pass's gate, anchored by one beat with
        the signer; her alarm about the first card's report queued past the
        web door's cap. Returns (her card, the other card)."""
        hers, tag = self._at_the_gate()
        other, _ = self._at_the_gate()
        first = self._beat(wconn)
        self.assertEqual(first["errors"], {}, first)
        self._queued_past_the_cap(hers, made._alarm(tag))
        return hers["card_id"], other["card_id"]

    def test_R6_a_database_fault_in_the_proof_check_holds_where_it_held_before(
            self):
        """The proof check of every seal in the beat runs a statement the
        database refuses (`SELECT 1/0`, on the worker's own connection,
        inside the check). Her card: the check runs before the try and
        fails; its savepoint rolls back; the act still holds her card's row
        and goes on to the try and the read, which find her alarm: held at
        `guard`, as it held before the cure (the check never ran there).
        The other card: admitted by the hold, the kept fault is raised
        where the check ran before: held at `seal`, naming the fault.
        Nothing is sealed on either, the beat names no organ error, and the
        worker's connection holds no lock after.

        Without the savepoint, her card's try would meet an aborted
        transaction and hold at `seal` (`InFailedSqlTransaction`), a layer
        the worker's own rule keeps for an admitted card."""
        from packages.spine import worker
        from packages.spine.route import apply
        wconn = self._worker_conn()
        wpid = wconn.info.backend_pid
        hers, other = self._two_at_the_gate(wconn)
        real_waits = apply._an_alarm_waits
        seen = {}

        def faulty_check(conn, **kwargs):
            seen.setdefault("checks", []).append(kwargs["card_id"])
            conn.execute("SELECT 1/0")

        def waits_then_look(cur, tenant_id, card_id):
            out = real_waits(cur, tenant_id, card_id)
            if card_id == hers and "row" not in seen:
                prober = self._seat_conn()
                try:
                    with prober.transaction():
                        prober.execute(
                            "SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                            "AND card_id = %s FOR NO KEY UPDATE NOWAIT",
                            (tenant_id, card_id))
                    seen["row"] = "free"
                except psycopg.errors.LockNotAvailable:
                    seen["row"] = "the act's"
                seen["door"] = _door_lock_held(self.conn, wpid)
            return out
        with mock.patch.object(worker, "_checkpoint_over", faulty_check), \
                mock.patch.object(apply, "_an_alarm_waits", waits_then_look):
            beat = self._beat(wconn, self.ca)
        self.assertEqual(beat["errors"], {}, beat)
        held = {h["card_id"]: (h["layer"], h["detail"])
                for h in beat["terminal"]["held"]}
        self.assertEqual(
            (held.get(hers), held.get(other)),
            (("guard", "seal_proof"),
             ("seal", "DivisionByZero: division by zero")),
            f"the proof check's fault surfaced where it did not before: "
            f"{beat['terminal']}")
        self.assertIn(hers, seen.get("checks", []),
                      "fixture: her card's check never ran before the try")
        self.assertEqual((seen.get("row"), seen.get("door")),
                         ("the act's", True),
                         "after the check's savepoint rolled back, the act "
                         "no longer held her card's row or the door's lock")
        for card in (hers, other):
            self.assertEqual(self._card(card),
                             ("none", "resolved_pending_proof"))
            self.assertEqual(self._sealed_on(card, "card.proof_finalized"), 0)
        self.assertFalse(_door_lock_held(self.conn, wpid),
                         "the worker's connection kept the door's lock")

    def test_R8_no_proof_check_runs_while_the_worker_holds_the_door_lock(
            self):
        """Every call of the proof check in a beat that seals one card and
        holds the other for her waiting alarm, each read at its own moment:
        does the worker's session hold the web door's channel lock while it
        checks? Never (round one's R2: a door waits for whatever the act
        does under that lock). The sealed card is sealed once, over the
        checkpoint the check named; her card is held at `guard`."""
        from packages.spine import worker
        wconn = self._worker_conn()
        wpid = wconn.info.backend_pid
        hers, other = self._two_at_the_gate(wconn)
        real_check = worker._checkpoint_over
        calls = []

        def check_and_look(conn, **kwargs):
            calls.append((kwargs["card_id"],
                          _door_lock_held(self.conn, wpid)))
            return real_check(conn, **kwargs)
        with mock.patch.object(worker, "_checkpoint_over", check_and_look):
            beat = self._beat(wconn, self.ca)
        self.assertEqual(beat["errors"], {}, beat)
        self.assertEqual([c for c, held in calls if held], [],
                         f"a proof check ran under the door's lock: {calls}")
        # (the class database may hold other cards at the gate: R6's)
        self.assertLessEqual({hers, other}, {c for c, _ in calls},
                             f"fixture: not every check was seen: {calls}")
        self.assertEqual(
            (self._card(other), self._sealed_on(other, "card.proof_finalized"),
             self._card(hers), self._sealed_on(hers, "card.proof_finalized")),
            (("none", "resolved"), 1, ("none", "resolved_pending_proof"), 0),
            beat["terminal"])
        self.assertIn({"card_id": hers, "layer": "guard",
                       "detail": "seal_proof"}, beat["terminal"]["held"])


if __name__ == "__main__":
    unittest.main()
