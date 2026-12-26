"""The worker's provider breaker keeps ONE connection, and what that may never cost.

Before this, every breaker question and answer opened a connection of its own:
14 for one report, 126 for nine. The worker's breaker now keeps one
(`health_store.KeptConnection`). One failed breaker call sends a card to
`triage_review` for good, so each test below drives one way a kept connection
could fail a person that a fresh one could not: it died, it went silent (long
ago or a moment ago), it was left inside a transaction, a hung step was still
holding it, or the limit on its check cut off an operation.

Real PostgreSQL, as the application role (`spine_app`), and always the breaker
the worker really builds (`worker.durable_health`).
"""
import contextlib
import gc
import os
import pathlib
import socket
import subprocess
import sys
import threading
import time
import unittest
from unittest import mock

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# A module, not its classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.understand import health_store  # noqa: E402

#: The breaker's own connections, told apart from the beat's and the API's.
NAME = "breaker-witness"
APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")
#: Long enough that only a call that is really stuck is still running.
SOON = 20


class Forwarder:
    """A local port in front of PostgreSQL that can be cut, or go silent."""

    def __init__(self):
        self.port, self.pairs, self.silent = 0, [], set()
        self.swallowed = threading.Event()
        self.up()

    def up(self):
        self.listener = socket.create_server(("127.0.0.1", self.port))
        self.port = self.listener.getsockname()[1]
        threading.Thread(target=self._accept, args=(self.listener,),
                         daemon=True).start()

    def _accept(self, listener):
        with contextlib.suppress(OSError):
            while True:
                client, _ = listener.accept()
                server = socket.create_connection(("127.0.0.1", db_util.PORT))
                self.pairs.append((client, server))
                for a, b in ((client, server), (server, client)):
                    threading.Thread(target=self._pump, args=(a, b, client),
                                     daemon=True).start()

    def _pump(self, source, target, client):
        with source:  # each socket is the source of exactly one pump
            with contextlib.suppress(OSError):
                while data := source.recv(65536):
                    if client in self.silent:
                        self.swallowed.set()
                    else:
                        target.sendall(data)
            for end in (source, target):
                with contextlib.suppress(OSError):
                    end.shutdown(socket.SHUT_RDWR)

    def silence(self):
        """Every connection open now stays open and never answers again."""
        self.silent.update(client for client, _ in self.pairs)

    def cut(self):
        """The server is gone: open connections end, new ones are refused."""
        # A thread blocked in accept() keeps a closed listener alive on Linux.
        with contextlib.suppress(OSError):
            self.listener.shutdown(socket.SHUT_RDWR)
        self.listener.close()
        for pair in self.pairs:
            for end in pair:
                with contextlib.suppress(OSError):
                    end.shutdown(socket.SHUT_RDWR)


class TheWorkersBreakerKeepsOneConnection(unittest.TestCase):
    _report = loop.LivingLoop._report

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)
        env = mock.patch.dict(os.environ, SPINE_DATABASE_URL=APP_DSN)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.beat_conn = worker._connect(APP_DSN, loop.T1)
        cls.addClassCleanup(cls.beat_conn.close)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.conn.execute("DELETE FROM spine.provider_health")
        self.dials = 0
        real = psycopg.Connection.connect.__func__

        def counted(cls, conninfo="", **kwargs):
            self.dials += NAME in conninfo
            return real(cls, conninfo, **kwargs)

        # Both ways to dial: the class's `connect`, which every subclass
        # inherits, and `psycopg.connect`, bound to the original on import.
        inherited = mock.patch.object(psycopg.Connection, "connect",
                                      classmethod(counted))
        inherited.start()
        self.addCleanup(inherited.stop)
        plain = mock.patch.object(psycopg, "connect",
                                  psycopg.Connection.connect)
        plain.start()
        self.addCleanup(plain.stop)

    # ── the seams ───────────────────────────────────────────────────────
    def _breaker(self, dsn=APP_DSN, **more):
        return worker.durable_health(
            make_conninfo(dsn, application_name=NAME, **more), self.beat_conn)

    def _forwarded(self):
        forwarder = Forwarder()
        self.addCleanup(forwarder.cut)
        return forwarder, self._breaker(
            make_conninfo(APP_DSN, port=forwarder.port))

    def _beat(self, health):
        out = worker.beat(
            self.beat_conn, tenant_id=loop.T1, now=loop.NOW,
            understanding=worker.Understanding(
                call=lambda step, prompt, on_progress: loop._confident(step),
                prompts_for=loop._scripted_prompt,
                model_for=lambda step: ("stub-model", "v0"),
                taxonomy_release="issue-taxonomy/v0",
                window_at=lambda now: "business_hours",
                health=health))
        self.assertEqual(out["errors"], {})
        return out["understanding"]

    def _backends(self):
        self.conn.execute("SELECT pg_stat_clear_snapshot()")
        return self.conn.execute(
            "SELECT pid, state, wait_event_type FROM pg_stat_activity "
            "WHERE application_name = %s ORDER BY pid", (NAME,)).fetchall()

    def _counter(self, column):
        """The database's own count, kept by the server, not by this test."""
        self.conn.execute("SELECT pg_stat_clear_snapshot()")
        return self.conn.execute(
            f"SELECT {column} FROM pg_stat_database "
            "WHERE datname = current_database()").fetchone()[0]

    def _outcomes(self):
        row = self.conn.execute(
            "SELECT outcomes FROM spine.provider_health").fetchone()
        return row[0] if row else []

    def _until(self, what, probe):
        deadline = time.monotonic() + SOON
        while not probe():
            self.assertLess(time.monotonic(), deadline, f"never saw: {what}")
            time.sleep(0.02)

    def _thread(self, act, *args):
        def run():
            with contextlib.suppress(psycopg.OperationalError):
                act(*args)

        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        self.addCleanup(thread.join, SOON)
        return thread

    # ── the win ─────────────────────────────────────────────────────────
    def test_two_cards_in_one_beat_open_at_most_ONE_breaker_connection(self):
        self._report("The whole hall lost power and every outlet is dead.")
        self._report("The annex stairwell light has been out since Monday.")
        self._until("every earlier session has ended",
                    lambda: not self._backends())
        time.sleep(0.2)  # the API's sessions report themselves as they end
        before = self._counter("sessions")
        health = self._breaker()
        self.assertEqual(self._beat(health)["understood"], 2)
        dials = self.dials
        # The connection goes with the breaker that kept it; a session that
        # has ended has been counted by the server.
        del health
        gc.collect()
        self._until("the breaker's connection closed with its breaker",
                    lambda: not self._backends())
        self._until("the server counted the breaker's sessions",
                    lambda: self._counter("sessions") > before)
        self.assertEqual(
            (dials, self._counter("sessions") - before), (1, 1),
            "breaker connections for two cards, (at the factory, by the "
            "database's own session counter)")

    # ── what it may never cost ──────────────────────────────────────────
    def test_a_connection_KILLED_between_two_cards_costs_no_card(self):
        health = self._breaker()
        self._report("The lounge door will not lock any more.")
        self.assertEqual(self._beat(health)["understood"], 1)
        killed = self.conn.execute(
            "SELECT count(pg_terminate_backend(pid, 5000)) FROM "
            "pg_stat_activity WHERE application_name = %s",
            (NAME,)).fetchone()[0]
        self.assertEqual(killed, 1, "there was no kept connection to kill")
        card = self._report("The third floor washing machine leaks water.")
        out = self._beat(health)
        self.assertEqual((out["understood"], out["failures"]), (1, []))
        self.assertNotEqual(
            self.conn.execute("SELECT base FROM spine.cards WHERE card_id=%s",
                              (card,)).fetchone()[0], "triage_review")
        self.assertEqual(self.dials, 2)

    def test_the_FIRST_call_after_an_outage_succeeds(self):
        forwarder, health = self._forwarded()
        health.record(True, 1)
        forwarder.cut()
        for _ in range(2):
            with self.assertRaises(psycopg.OperationalError):
                health.record(True, 2)
        forwarder.up()
        health.record(True, 3)
        self.assertEqual(self._outcomes(), [[True, 1], [True, 3]])

    def test_two_records_AT_ONCE_both_land_in_separate_transactions(self):
        health = self._breaker()
        self.assertEqual(health.admit(), (True, False))
        with self.conn.transaction():
            self.conn.execute("SELECT 1 FROM spine.provider_health FOR UPDATE")
            threads = [self._thread(health.record, True, 1),
                       self._thread(health.record, False, 2)]
            # Both are inside their own transaction, on their own backend.
            self._until("two records waiting on the row at once", lambda: [
                (state, wait) for _, state, wait in self._backends()
            ] == [("active", "Lock")] * 2)
        for thread in threads:
            thread.join(SOON)
            self.assertFalse(thread.is_alive())
        self.assertCountEqual(self._outcomes(), [[True, 1], [False, 2]])
        self.assertEqual(len(self._backends()), 1,
                         "the second connection was not given back")

    def test_a_record_that_HANGS_holds_up_no_other_record_or_admit(self):
        forwarder, health = self._forwarded()
        health.record(True, 1)
        forwarder.silence()
        # The check would let go of the silent path in a second; without its
        # limit the record hangs there, as one hangs whose path goes silent
        # after the check.
        limit = mock.patch.object(health_store, "KEPT_CHECK_SECONDS", 3600)
        limit.start()
        self.addCleanup(limit.stop)
        hung = self._thread(health.record, True, 2)
        self.assertTrue(forwarder.swallowed.wait(SOON),
                        "the record never used the kept connection")
        answers = []

        def the_next_steps():
            health.record(True, 3)
            answers.append(health.admit())
            health.release_probe()
            answers.append(health.is_open)

        others = self._thread(the_next_steps)
        others.join(SOON)
        self.assertFalse(others.is_alive(),
                         "a hung record() blocked the steps after it")
        self.assertEqual(answers, [(True, False), False])
        self.assertEqual(self._outcomes(), [[True, 1], [True, 3]])
        self.assertTrue(hung.is_alive(), "nothing was hanging: no witness")
        forwarder.cut()  # lets the hung thread end, inside this test

    def test_a_FAILED_record_leaves_no_transaction_to_the_next_caller(self):
        health = self._breaker(options="-c role=spine_app -c lock_timeout=200")
        health.record(True, 1)
        with self.conn.transaction():
            self.conn.execute("SELECT 1 FROM spine.provider_health FOR UPDATE")
            with self.assertRaises(psycopg.errors.LockNotAvailable):
                health.record(True, 2)
            self._until("no breaker backend left inside a transaction",
                        lambda: all(state == "idle" for _, state, _
                                    in self._backends()))
        health.record(True, 3)
        self.assertEqual(self._outcomes(), [[True, 1], [True, 3]])

    def test_a_connection_that_went_SILENT_while_idle_is_not_trusted(self):
        """A network path that forgets an idle connection says nothing. One
        that has been idle longer than `KEPT_IDLE_SECONDS` is replaced without
        being asked: here an answer would be waited for without a limit."""
        forwarder, health = self._forwarded()
        health.record(True, 1)
        forwarder.silence()
        with mock.patch.multiple(health_store, KEPT_IDLE_SECONDS=0,
                                 KEPT_CHECK_SECONDS=3600):
            after = self._thread(health.record, True, 2)
            after.join(SOON)
        self.assertFalse(after.is_alive(), "the record waited on a dead path")
        self.assertEqual(self._outcomes(), [[True, 1], [True, 2]])

    def test_a_connection_that_went_SILENT_between_cards_costs_no_card(self):
        """The KILLED test's twin: the path forgets the breaker's connection,
        says nothing, and serves new ones. `admit()` meets it first, and a
        step's time runs from before its `admit()`: a wait there spends it, so
        the step is given up while the model is answering."""
        forwarder, health = self._forwarded()
        self._report("The lounge door will not lock any more.")
        self.assertEqual(self._beat(health)["understood"], 1)
        forwarder.silence()

        def kernel():
            # Linux gives a silent path up after 15 minutes at the least. 8 s
            # stand for it: more than the 6 s a step has to show progress.
            forwarder.swallowed.wait()
            time.sleep(8)
            for end in forwarder.silent:
                with contextlib.suppress(OSError):
                    end.shutdown(socket.SHUT_RDWR)

        threading.Thread(target=kernel, daemon=True).start()
        card = self._report("The third floor washing machine leaks water.")
        answer = loop._confident

        def in_a_second(step):  # a model needs a moment
            time.sleep(step == "u1")
            return answer(step)

        # However slow the machine, the connection was used a moment ago.
        with mock.patch.object(health_store, "KEPT_IDLE_SECONDS", 3600,
                               create=True), \
                mock.patch.object(loop, "_confident", in_a_second):
            self._beat(health)
        given_up = self.conn.execute(
            "SELECT step, output->>'cause' FROM spine.ai_runs WHERE card_id "
            "= %s AND output->>'cause' IN ('first_progress', 'hard_timeout')",
            (card,)).fetchall()
        base = self.conn.execute("SELECT base FROM spine.cards WHERE card_id "
                                 "= %s", (card,)).fetchone()[0]
        self.assertEqual((given_up, [ok for ok, _ in self._outcomes()
                                     if not ok]), ([], []),
                         "(steps given up, failures held against the provider)"
                         " though the model answered within a second; the card "
                         f"is now {base!r}")

    def test_a_connection_that_went_SILENT_a_moment_ago_holds_up_no_call(self):
        """The path forgets this connection just after its last use and serves
        new ones. A connection per call is answered at once in that state; the
        kept one must not make the worker's beat wait out the kernel first."""
        forwarder, health = self._forwarded()
        health.record(True, 1)
        forwarder.silence()
        after = self._thread(health.record, True, 2)
        after.join(SOON)
        held = after.is_alive()
        forwarder.cut()  # lets a held thread end, inside this test
        self.assertFalse(held, "the call waited on a path that forgot its "
                         "connection, while a new connection was served")
        self.assertEqual(self._outcomes(), [[True, 1], [True, 2]])

    def test_a_record_WAITING_for_its_turn_outlives_the_checks_limit(self):
        """The limit is the check's alone. A record that waits for the row
        longer than that still lands, on a connection just opened (the first
        round) and on the kept one (the second)."""
        health = self._breaker()
        health.record(True, 0)  # the row to wait for
        health = self._breaker()
        for turn in (1, 2):
            with self.conn.transaction():
                self.conn.execute(
                    "SELECT 1 FROM spine.provider_health FOR UPDATE")
                waiting = self._thread(health.record, True, turn)
                self._until("the record waiting on the row", lambda: [
                    wait for _, _, wait in self._backends()] == ["Lock"])
                time.sleep(health_store.KEPT_CHECK_SECONDS + 1)
            waiting.join(SOON)
            self.assertFalse(waiting.is_alive())
            self.assertEqual(self._outcomes()[-1], [True, turn])
        self.assertEqual(len(self._outcomes()), 3)

    def test_the_connection_is_CLOSED_when_the_worker_ends(self):
        """Closed, not merely lost: `sessions_abandoned` is the server's count
        of clients that went away without saying so, and psycopg warns of a
        connection it had to clean up itself."""
        before = self._counter("sessions"), self._counter("sessions_abandoned")
        ended = subprocess.run(
            [sys.executable, "-W", "default::ResourceWarning", "-c",
             "import sys; from packages.spine import worker; "
             "conn = worker._connect(sys.argv[1], sys.argv[2]); "
             "health = worker.durable_health(sys.argv[1], conn); "
             "health.record(True, 1); conn.close()", APP_DSN, loop.T1],
            capture_output=True, text=True, cwd=REPO, timeout=60)
        self.assertEqual(ended.returncode, 0, ended.stderr)
        self.assertNotIn("ResourceWarning", ended.stderr)
        self._until("both of that process's sessions were counted",
                    lambda: self._counter("sessions") == before[0] + 2)
        self.assertEqual(self._counter("sessions_abandoned"), before[1])


if __name__ == "__main__":
    unittest.main()
