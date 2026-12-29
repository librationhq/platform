"""A release onto a campus in use holds nobody up for longer than a few seconds.

A migration that changes a table waits for the transactions that are open on it, and whoever comes later waits behind the
migration. The ways that can fail, each a witness below:

  (1) one unfinished transaction, and the report that comes in and the worker's pass with a warning to send wait with the
      release for as long as it lasts; or the release ends and nobody is told why, or is told something that is not so;
  (2) the release is stopped from outside while it waits, and its session waits on in the server;
  (3) the release is halted inside a migration and keeps the tables it has;
  (4) the limit misses a migration, cuts one that works for long, or overrules the operator's own address.

Every state is held open by a session of the test's own, never by the machine's speed: GUARD is there so that a wait without
an end fails here instead of hanging. The runner is the real `infra/migrate.sh`. Fictional data only.
"""
import hashlib
import os
import pathlib
import subprocess
import sys
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import provider  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402
from packages.spine.tests.test_migration_release import FIXTURE, _MigrationReleaseFixture  # noqa: E402

#: Seconds until a wait counts as one without an end. The runner's own limits are 3 and 10.
GUARD = 60


def until(predicate, what):
    deadline = time.monotonic() + GUARD
    while not predicate():
        if time.monotonic() > deadline:
            raise AssertionError("waited in vain for " + what)
        time.sleep(.05)


class AReleaseOntoACampusInUse(_MigrationReleaseFixture):
    wire = "fake"

    @classmethod
    def setUpClass(cls):
        cls.tools()

    def setUp(self):
        self.addCleanup(db_util.stop_db)
        db_util.start_db()
        self.container, self.db, self.processes = db_util._started_id, "postgres", []
        self.addCleanup(self.command, self.docker, "exec", self.container, "sh", "-c", "rm -f /tmp/attempt_*")
        self.addCleanup(self.stop_processes)
        self.enterContext(mock.patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN, SPINE_TENANT_ID=wc.T1,
                                          SPINE_SESSION_SECRET="test-session-secret"))
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        self.client = TestClient(app)
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.texts, self.threads = [], []
        # The campus as the release before this one left it: every migration in, the ledger with their hashes.
        self.directory = self.scratch / "corpus"
        self.directory.mkdir()
        for source in db_util.MIGRATIONS:
            (self.directory / source.name).write_bytes(source.read_bytes())
            self.conn.execute("UPDATE spine.schema_migrations SET file_sha256 = %s WHERE version = %s",
                              (hashlib.sha256(source.read_bytes()).hexdigest(), source.name[:4]))

    # The text service.
    def open_send(self, **kwargs):
        return provider._Later(self, kwargs)

    def send(self, *, endpoint, body, client_ref):
        self.texts.append(endpoint)
        return f"SM{client_ref}"

    def aside(self, act):
        """`act` on a thread of its own; its outcome, once it has one, stands in the returned list."""
        done = []

        def run():
            try:
                done.append(act())
            except Exception as error:  # noqa: BLE001: the test reads it
                done.append(error)
        self.threads.append(threading.Thread(target=run, daemon=True))
        self.threads[-1].start()
        return done

    def join(self):
        for thread in self.threads:
            thread.join(GUARD)

    def versions(self):
        return [v for (v,) in self.conn.execute("SELECT version FROM spine.schema_migrations ORDER BY version")]

    def test_a_report_and_a_warning_go_through_while_a_session_stands_in_the_way(self):
        before = self.versions()
        small, large = (f"{len(before) + n:04d}" for n in (1, 2))
        self.append(int(small), "CREATE TABLE spine.release_effects (id int);")
        self.append(int(large), "ALTER TABLE spine.cards ADD COLUMN release_effect int;")
        # A warning that staff have approved, and the worker that will send it.
        resident = f"resident-{wc.letters()}"
        notice, phones = wc.drafted(self.conn, wc.open_release(self.conn), {resident: {}})
        self.conn.execute("UPDATE spine.send_policy SET value = '{\"start\": \"00:00\", \"end\": \"00:00\"}' "
                          "WHERE policy_key = 'quiet_hours'")
        wc.approve(self.client, notice)
        beat = worker._connect(db_util.DSN, wc.T1)
        self.addCleanup(beat.close)
        self.addCleanup(self.join)   # after the session in front has gone

        # Somebody has read the cards and does not come to an end.
        front = psycopg.connect(db_util.DSN)
        self.addCleanup(front.close)
        front.execute("SELECT count(*) FROM spine.cards")

        running = self.start()
        proc, label, _ = running
        until(lambda: proc.poll() is not None or self.conn.execute(
            "SELECT 1 FROM pg_stat_activity WHERE application_name = %s AND wait_event_type = 'Lock'",
            (label,)).fetchone(), "the release to stand behind that session")
        report = self.aside(lambda: self.client.post("/api/reports", json={
            "reporter_ref": "reader@example.edu", "content_text": "The light by the stair is out."}))
        warned = self.aside(lambda: worker.beat(beat, tenant_id=wc.T1, adapter=self))
        self.join()
        self.assertEqual(front.info.transaction_status, psycopg.pq.TransactionStatus.INTRANS, "the state was not held")
        self.assertTrue(report and warned, "a report and a warning stand behind the release for as long as the session in "
                                           "its way lasts")
        self.assertEqual(report[0].status_code, 200, report[0])
        self.assertEqual(warned[0]["errors"], {})
        self.assertEqual(self.texts, [phones[resident]])

        # The release has ended by itself, changed nothing by the migration that waited, and says so.
        out, error, _ = self.finish(running, success=False)
        self.assertEqual(proc.returncode, 3, "the status is psql's own")
        self.assertIn(f"migrate: applied {small}_", out)
        self.assertIn('migrate: if this release stops with "lock timeout", another database session stood in its way.', out)
        self.assertIn("ERROR:  canceling statement due to lock timeout", error)
        self.assertEqual(self.versions(), before + [small])

        # The same command again, once the way is free.
        front.rollback()
        self.run_release()
        self.assertEqual(self.versions(), before + [small, large])


class AReleaseThatNobodyEnds(_MigrationReleaseFixture):
    def setUp(self):
        super().setUp()
        self.sessions = []
        self.addCleanup(self.end_sessions)

    def end_sessions(self):
        for proc in self.sessions:   # the one in front first
            proc.stdin.close()
        for proc in self.sessions:
            proc.wait(GUARD)
            proc.stdout.close()

    def session(self, sql):
        """A psql of the test's own that has run `sql` and stays as it is until its input is closed."""
        proc = subprocess.Popen([self.docker, "exec", "-i", self.container, "psql", "-X", "-w", "-qtA", "-U", "postgres",
                                 "-d", self.db, "-v", "ON_ERROR_STOP=1"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True)
        self.sessions.append(proc)
        proc.stdin.write(sql + "\n\\echo done\n")
        proc.stdin.flush()
        return proc

    def activity(self, label):
        return self.sql("postgres", f"SELECT wait_event_type FROM pg_stat_activity WHERE application_name = '{label}'")

    def assertGoesThrough(self, writer, words):
        said = []
        thread = threading.Thread(target=lambda: said.append(writer.stdout.readline()), daemon=True)
        thread.start()
        thread.join(GUARD)
        self.assertEqual(said, ["done\n"], words)

    def test_a_release_stopped_while_it_waits_leaves_nobody_waiting(self):
        self.run_release()
        before = self.ledger()
        self.append(2, "ALTER TABLE spine.release_effects ADD COLUMN late int;")
        front = self.session("BEGIN; LOCK TABLE spine.release_effects IN ACCESS SHARE MODE;")
        self.assertEqual(front.stdout.readline(), "done\n")
        running = self.start()
        until(lambda: running[0].poll() is not None or self.activity(running[1]) == "Lock",
              "the release to stand behind that session")
        self.kill_client(running[1])
        self.finish(running, success=False)
        self.assertGoesThrough(self.session("INSERT INTO spine.release_effects VALUES (3);"),
                               "a release that was stopped still waits in the server, and a writer waits behind it")
        self.assertIsNone(front.poll(), "the state was not held")
        self.assertEqual(self.ledger(), before)

    def test_a_release_halted_inside_a_migration_does_not_keep_its_tables(self):
        self.run_release()
        before = self.ledger()
        self.append(2, "ALTER TABLE spine.release_effects ADD COLUMN late int;")
        running = self.start("before", version="0002")
        self.checkpoint(running[1])
        self.assertGoesThrough(self.session("INSERT INTO spine.release_effects VALUES (3);"),
                               "a release that was halted inside a migration keeps the table, and a writer waits for it")
        self.assertEqual(self.ledger(), before)
        self.resume(running[1])
        self.finish(running, success=False)

    def test_every_migration_has_the_limits_and_neither_ends_work_or_overrules_the_address(self):
        """Each file writes down what holds in its own session; the second works for longer than a lock may take."""
        said = ("INSERT INTO spine.release_limits SELECT '{}', current_setting('lock_timeout'), "
                "current_setting('idle_in_transaction_session_timeout'), current_setting('statement_timeout'), "
                "current_setting('transaction_timeout');")
        self.first.write_text(FIXTURE.replace(
            "CREATE TABLE spine.release_effects (id int NOT NULL);",
            "CREATE TABLE spine.release_effects (id int NOT NULL);\nCREATE TABLE spine.release_limits (file text, "
            "a_lock text, silence text, a_statement text, a_transaction text);\n" + said.format("0001")), encoding="utf-8")
        self.append(2, "SELECT pg_sleep(1 + extract(epoch FROM current_setting('lock_timeout')::interval));\n"
                    + said.format("0002"))
        self.run_release()
        self.append(3, said.format("0003"))
        self.run_release(options="&options=-c%20lock_timeout%3D7s")
        self.append(4, said.format("0004"))
        self.run_release(options="&options=-c%20idle_in_transaction_session_timeout%3D0")
        self.assertEqual(self.sql(self.db, "SELECT * FROM spine.release_limits ORDER BY file").splitlines(),
                         ["0001|3s|10s|0|0", "0002|3s|10s|0|0", "0003|7s|10s|0|0", "0004|3s|0|0|0"])
        self.assertEqual(self.sql(self.db, "SELECT '3s' > current_setting('deadlock_timeout')::interval"), "t",
                         "an automatic vacuum in the way gives way only after deadlock_timeout")


if __name__ == "__main__":
    unittest.main()
