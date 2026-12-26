"""An emergency-handoff act ends, whatever becomes of its database connection.

A process performs at most eight acts at once. The store bounds each lock and each
statement, but the database keeps those bounds, and it keeps none while the two ends
cannot hear each other. Eight acts whose connections died silently closed the door to
everybody for as long as the kernel waits, about two hours, with the database well
again and `/healthz` green; and an act whose COMMIT was still on its way was performed
whenever the way healed, however long ago its sender had left. Both were found by the
reviewers of the pull request that gave the acts threads of their own; the first two
tests are theirs.

One real uvicorn in this process, as in `test_handoff_off_loop`. Its database is
reached through a wire of this module's own, which falls silent at a named word:
nothing that either end sends, or closes, reaches the other. The time limits are
failure bounds; no assertion says how long anything took.
"""
import http.client
import json
import logging
import os
import socket
import threading
import time
import unittest
from contextlib import suppress
from unittest.mock import patch
from uuid import uuid4

from psycopg.conninfo import conninfo_to_dict, make_conninfo

from packages.spine.api import console_api
from packages.spine.tests import db_util
from packages.spine.tests import test_handoff_act_is_never_late as never_late
from packages.spine.tests.test_handoff_off_loop import UNCONFIRMED
from packages.spine.triage import handoff

BOUND = never_late.BOUND
GONE = 40               # how long after its sender left an act must not be performed any more
EIGHT = console_api.HANDOFF_ACT_THREADS


class Wire:
    """Carries every connection to Postgres. `stop(word, n)`: the next `n` that send
    `word` are silent from then on, in both directions, until `heal()`."""

    def __init__(self, dsn):
        self.stops, self.silent, self.lock = [], [], threading.Lock()
        self.healed, self.ends, self.name = threading.Event(), [], "fictional-wire-" + uuid4().hex[:8]
        self.listener = socket.create_server(("127.0.0.1", 0), backlog=128)
        to = conninfo_to_dict(dsn)
        self.far = to["host"], int(to["port"])
        self.dsn = make_conninfo(dsn, host="127.0.0.1", port=self.listener.getsockname()[1],
                                 application_name=self.name)
        threading.Thread(target=self._accept, daemon=True).start()

    def stop(self, word, count, *, delivered=False):
        """`delivered`: the database does get the word, and its answer is what is lost."""
        self.stops.append({"word": word, "left": count, "delivered": delivered})

    def heal(self):
        self.healed.set()

    def _accept(self):
        while True:
            try:
                near = self.listener.accept()[0]
            except OSError:
                return
            far, dead = socket.create_connection(self.far), threading.Event()
            self.ends += [near, far]
            threading.Thread(target=self._up, args=(near, far, dead), daemon=True).start()
            threading.Thread(target=self._down, args=(far, near, dead), daemon=True).start()

    def _stopped(self, data):
        with self.lock:
            for stop in self.stops:
                if stop["left"] and stop["word"] in data:
                    stop["left"] -= 1
                    return stop

    def _up(self, near, far, dead):
        try:
            while data := near.recv(65536):
                if not dead.is_set() and (stop := self._stopped(data)):
                    dead.set()
                    if stop["delivered"]:
                        far.sendall(data)
                        data = b""
                    self.silent.append(stop["word"])
                    self.healed.wait()
                far.sendall(data)
        except OSError:
            pass
        self._hang_up(far)

    def _down(self, far, near, dead):
        try:
            data = True
            while data:
                data = far.recv(65536)
                if dead.is_set():
                    self.healed.wait()
                near.sendall(data)
        except OSError:
            pass
        self._hang_up(near)

    @staticmethod
    def _hang_up(end):
        with suppress(OSError):         # it has hung up itself
            end.shutdown(socket.SHUT_WR)

    def close(self):
        self.heal()
        self.listener.close()
        for end in self.ends:
            end.close()


class AnActHasAnEnd(never_late.AnActThatWaitsForAThread):
    # Its apparatus, not its test.
    test_an_act_whose_sender_left_while_it_waited_for_a_thread_is_not_performed_later = None

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        super().setUpClass()

    # ── the apparatus ──────────────────────────────────────────────────────
    def _on_the_wire(self):
        wire = Wire(db_util.DSN)
        self.addCleanup(wire.close)
        return wire

    def _all_but_the_last_byte(self, wire, path, body, seat):
        """An act whose session is witnessed and whose route waits for the end of its
        body: the next connection the process opens for it is the act's own."""
        reading, real = threading.Event(), self.console.read_bounded_body

        async def watched(req, **kwargs):
            reading.set()
            return await real(req, **kwargs)
        raw = json.dumps(body).encode()
        sender = socket.create_connection(("127.0.0.1", self.port), timeout=BOUND)
        self.addCleanup(sender.close)
        with patch.dict(os.environ, SPINE_DATABASE_URL=wire.dsn), \
                patch.object(self.console, "read_bounded_body", watched):
            sender.sendall(f"POST {path} HTTP/1.1\r\nhost: fictional.example.edu\r\ncookie: {seat}\r\n"
                           f"content-type: application/json\r\ncontent-length: {len(raw)}\r\n\r\n".encode()
                           + raw[:-1])
            self.assertTrue(reading.wait(BOUND), "the route never began to read its body")
        return sender, raw[-1:]

    @staticmethod
    def _answer(sender):
        reply = http.client.HTTPResponse(sender)
        reply.begin()
        return reply.status, json.loads(reply.read())

    def _post(self, path, body, seat):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=BOUND)
        try:
            conn.request("POST", path, json.dumps(body), {"content-type": "application/json", "cookie": seat})
            reply = conn.getresponse()
            return reply.status, json.loads(reply.read())
        finally:
            conn.close()

    def _pressed_until_answered(self, path, body, seat):
        """She presses again for as long as the door says that it is not confirmed."""
        deadline = time.monotonic() + BOUND
        while (said := self._post(path, body, seat))[0] == 503 and time.monotonic() < deadline:
            self.assertEqual(said[1]["detail"], UNCONFIRMED)
            time.sleep(1)
        return said

    def _no_act_left(self):
        self._until("no act is running", lambda: not [
            t for t in threading.enumerate() if t.name == "handoff-act"] and not self.server.server_state.tasks)

    # ── the witnesses ──────────────────────────────────────────────────────
    def test_the_door_opens_again_after_eight_acts_whose_connections_died_silently(self):
        """Silent at each moment of an act's own connection: while it opens, before the
        act, at the tenant check, inside the act's transaction."""
        never_late.handoff_isolated_store_fixture(self)
        seat, wire = self._seat(), self._on_the_wire()

        def claim_of_nothing():
            return (f"/api/console/emergency-handoffs/{uuid4()}/claim",
                    {"request_id": str(uuid4()), "reason": "Fictional safety exercise."})
        sent = [self._all_but_the_last_byte(wire, *claim_of_nothing(), seat) for _ in range(EIGHT)]
        moments = {b"user\0": 2, b"set_config": 2, b"current_tenant": 2, b"LOCK TABLE": EIGHT - 6}
        for word, count in moments.items():
            wire.stop(word, count)
        with patch.dict(os.environ, SPINE_DATABASE_URL=wire.dsn), \
                self.assertLogs(console_api.__name__, logging.WARNING) as log:
            for sender, last in sent:
                sender.sendall(last)
            self._until("eight silent connections", lambda: len(wire.silent) == EIGHT)
            # The database answers every new connection from here on.
            self.assertEqual(self._post(*claim_of_nothing(), seat), (503, {"detail": UNCONFIRMED}))
            self.assertEqual(self._pressed_until_answered(*claim_of_nothing(), seat)[0], 404)
            self._no_act_left()                 # and all eight places are free, not only one
            self.assertEqual([self._answer(sender) for sender, _ in sent],
                             [(503, {"detail": UNCONFIRMED})] * EIGHT)
        self.assertEqual({word: wire.silent.count(word) for word in moments}, moments)
        # Whoever runs the process can read both, and no line names anybody.
        said = [record.getMessage() for record in log.records]
        ended = (f"console_api: a handoff act was ended at its limit of {console_api.HANDOFF_ACT_SECONDS} s; "
                 "its result is not confirmed")
        refused = f"console_api: a handoff act was refused: all {EIGHT} places are taken"
        self.assertEqual(set(said), {ended, refused})
        self.assertEqual(said.count(ended), EIGHT)

    def test_an_act_is_not_performed_long_after_its_sender_left(self):
        wire, acts = self._on_the_wire(), {}
        for act in ("ratify", "revoke", "claim"):       # each on a campus of its own
            path, body, written = self._act(act)
            acts[act] = written, self._count(written), self._all_but_the_last_byte(wire, path, body, self._seat())
        wire.stop(b"LOCK TABLE", 3)
        with patch.dict(os.environ, SPINE_DATABASE_URL=wire.dsn):
            for _, _, (sender, last) in acts.values():
                sender.sendall(last)
            self._until("three acts stopped inside their transactions", lambda: len(wire.silent) == 3)
            for _, _, (sender, _) in acts.values():
                sender.close()
            time.sleep(GONE)
            wire.heal()
            self._no_act_left()
        for act, (written, before, _) in acts.items():
            with self.subTest(act=act):
                self.assertEqual(self._count(written), before,
                                 f"the {act} was performed {GONE} s after its sender had left and been told nothing")

    def test_a_commit_that_was_cut_is_told_as_not_confirmed_and_the_replay_tells_the_truth(self):
        """The act stands when its COMMIT arrived and only the answer was lost. When the
        COMMIT was lost, the act does not stand, and may not happen once the way heals."""
        wire, acts = self._on_the_wire(), []
        for delivered in (True, False):
            for act in ("ratify", "revoke", "claim"):
                path, body, written = self._act(act)
                seat = self._seat()
                acts.append((act, delivered, db_util.TENANT, path, body, seat, written, self._count(written),
                             self._all_but_the_last_byte(wire, path, body, seat)))
        with patch.dict(os.environ, SPINE_DATABASE_URL=wire.dsn):
            for stopped, (_, delivered, *_, (sender, last)) in enumerate(acts):
                wire.stop(b"COMMIT", 1, delivered=delivered)
                sender.sendall(last)
                self._until("the act stopped at its COMMIT", lambda: len(wire.silent) == stopped + 1)
            for act, delivered, tenant, path, body, seat, written, before, (sender, _) in acts:
                with self.subTest(act=act, commit_arrived=delivered), \
                        patch.dict(os.environ, SPINE_TENANT_ID=tenant):
                    self.assertEqual(self._answer(sender), (503, {"detail": UNCONFIRMED}))
                    self.assertEqual(self._count(written) - before, int(delivered))
                    status, _ = self._pressed_until_answered(path, body, seat)
                    # 201 for a ratification performed now; 200 for one read back.
                    self.assertEqual(status, 201 if act == "ratify" and not delivered else 200)
                    self.assertEqual(self._count(written) - before, 1)
            wire.heal()
            self._until("the database has read all that the wire kept, and hung up", lambda: not self._count(
                ("SELECT count(*) FROM pg_stat_activity WHERE application_name=%s", (wire.name,))))
        for act, delivered, *_, written, before, _ in acts:
            with self.subTest(act=act, commit_arrived=delivered, moment="the way has healed"):
                self.assertEqual(self._count(written) - before, 1)

    def test_an_act_ended_by_the_database_is_told_as_not_confirmed(self):
        """The database's clock alone: this process's own never rings here."""
        path, body, written = self._act("claim")
        seat, before, real = self._seat(), self._count(written), handoff._actor

        def after_its_backend_has_gone(cur, *args, **kwargs):
            pid = cur.connection.info.backend_pid
            self._until("the database ended the act", lambda: not self._count(
                ("SELECT count(*) FROM pg_stat_activity WHERE pid=%s", (pid,))))
            return real(cur, *args, **kwargs)
        with patch.object(handoff, "_actor", after_its_backend_has_gone), \
                patch.object(console_api, "HANDOFF_ACT_SECONDS", 5), \
                patch.object(console_api._HandoffActLimit, "_end", lambda limit: None):
            self.assertEqual(self._post(path, body, seat), (503, {"detail": UNCONFIRMED}))
        self.assertEqual(self._count(written), before)
        self.assertEqual(self._post(path, body, seat)[0], 200)


if __name__ == "__main__":
    unittest.main()
