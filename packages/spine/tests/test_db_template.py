"""The per-process template database: the written failure modes, each with its
witness.

- (a) EQUIVALENCE. A clone differs from what the old protocol left: a
  schema object, a database-level property, a seeded row, a role or
  membership. Witness: the schema dump (`pg_dump --schema-only --create`),
  the data dump and the roles dump of a clone handed out by the REUSE path
  equal those of the database the old protocol built, byte for byte. Both
  are read in one container, so a seeded row's timestamp is equal here; see
  `db_util.py` on what an aged template means for those timestamps.
- (b) ISOLATION. Something of class A survives into class B: a table or row,
  a sequence value, an advisory lock, a listener, an open transaction, an
  open connection (to the class database or to any other).
- (c) A STALE TEMPLATE. A migration's bytes change and the old template is
  still handed out.
- (d) THE SERVER'S ARGUMENTS. A reused container lacks the
  `max_connections=150` AC-10's hundred-way race needs.
- (e) CLUSTER STATE. A class changes what a database copy cannot reset (a
  role, ALTER SYSTEM) and the next class inherits it.
- (f) A BLIND FINGERPRINT. A term of the fingerprint never moves, so (e)'s
  rebuild would not fire for it; or a term moves and never returns, so a
  class that cleaned up after itself forces a rebuild for nothing.
- (g) A WRONG REUSE. A container that is stopped, or that this process did not
  start, is reused.
- (h) A WRONG STOP. `stop_db()` leaves a connection or the database behind, or
  removes the container the process's next class would reuse.
- (i) A CONTAINER OUTLIVES ITS PROCESS, on a normal end: every worker id keeps
  a container and its volume.
- (ii) The same, when the process ends on an unhandled exception.
- (iii) A CHILD THAT NEVER STARTED ANYTHING removes its parent's container on
  its way out (shards run such children: `test_gate_shards`,
  `test_migration_release`).
- (iv) A FORKED CHILD inherits the hook and the record, and removes its
  parent's container when it ends.
- (v) THE HOOK REMOVES BY NAME, so a container some fixture runs for itself
  goes with it.
- (vi) A LEFTOVER IS REUSED. What a SIGKILLed process left is handed to the
  next process, or stays beside it.
- (vii) A FAILED REMOVAL IS SILENT, or the failure changes the exit status: a
  leak nobody hears of, or a verdict the hook decided.
- (k) ONE EXEC FOR MANY FILES. A file reaches into the next (an open
  transaction, a session setting, a temporary table, a psql variable), a
  failure names the wrong file or loses its notices, or the files after a
  failure still run.
- (l) A CUT DELIVERY. Bytes are lost or added on the way, or the connection is
  cut under a running file, and what is left is taken for the whole.

Split across `test_db_template.py` and `test_db_template_part2.py` (which holds
`test_g` and `test_i_a` through `test_vii` verbatim) to keep CI modules balanced.
"""
import contextlib
import hashlib
import io
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import psycopg

from packages.spine.tests import db_util


def _container_id() -> str:
    if db_util._started_id is None:
        return ""
    r = subprocess.run(["docker", "inspect", "--format", "{{.Id}}",
                        db_util._started_id], capture_output=True, text=True,
                       timeout=60)
    return r.stdout.strip()


def _running(container: str) -> str:
    """The recorded ID if its container is running, else empty."""
    r = subprocess.run(["docker", "inspect", "--format",
                        "{{.Id}} {{.State.Running}}", container],
                       capture_output=True, text=True, timeout=60)
    parts = r.stdout.split()
    return parts[0] if parts[1:] == ["true"] else ""


def _exists(*what: str) -> bool:
    return subprocess.run(["docker", *what], capture_output=True,
                          timeout=60).returncode == 0


#: A child's first act: a real start, then its container's id and volumes.
#: One migration suffices: nothing about how a container ends depends on the
#: schema.
#: ponytail: a hung child hangs the read; every docker call in `db_util` is
#: bounded by its own timeout, so a read timer is left for the day that changes.
_REPORT = """
print("UP", subprocess.run(["docker", "inspect", "--format",
    "{{.Id}} {{range .Mounts}}{{.Name}} {{end}}", db_util._started_id],
    capture_output=True, text=True, check=True).stdout.strip(), flush=True)
sys.stdin.readline()
"""
_START = """
import os, subprocess, sys
from packages.spine.tests import db_util
db_util.MIGRATIONS = db_util.MIGRATIONS[:1]
db_util.start_db()
""" + _REPORT


def _dump() -> str:
    """What a class can see of its database and of the cluster's roles."""
    out = []
    for argv in (("pg_dump", "-U", "postgres", "--schema-only", "--create",
                  "postgres"),
                 ("pg_dump", "-U", "postgres", "--data-only", "postgres"),
                 ("pg_dumpall", "-U", "postgres", "--roles-only",
                  "--no-role-passwords")):
        r = subprocess.run(["docker", "exec", db_util._started_id, *argv],
                           capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr
        # pg_dump 18 brackets its output with a random `\restrict` key.
        out += [line for line in r.stdout.splitlines()
                if not line.startswith(("\\restrict", "\\unrestrict"))]
    return "\n".join(out)


class ColdServerReadiness(unittest.TestCase):
    def test_waits_for_the_final_listener_then_returns_immediately(self):
        # The image's temporary initialization server already accepts socket
        # connections. Only the final server accepts TCP.
        polls = iter((2, 2, 0))
        events = []

        def probe(*args):
            tcp = ('-h', '127.0.0.1') in zip(args, args[1:])
            code = next(polls) if tcp else 0
            events.append(('tcp' if tcp else 'socket', code))
            return subprocess.CompletedProcess(args, code)

        with (mock.patch.object(db_util, '_run', probe),
              mock.patch.object(db_util.time, 'sleep', side_effect=lambda _: events.append('wait'))):
            db_util._wait_for_postgres()
        self.assertEqual([event for event in events if event != 'wait'],
                         [('tcp', 2), ('tcp', 2), ('tcp', 0)])
        self.assertEqual(events[-1], ('tcp', 0))

    def test_unavailable_listener_fails_at_the_deadline(self):
        with (mock.patch.object(db_util, '_run', return_value=subprocess.CompletedProcess([], 2)) as probe,
              mock.patch.object(db_util.time, 'monotonic', side_effect=[0, 1, 61]),
              mock.patch.object(db_util.time, 'sleep')):
            with self.assertRaisesRegex(RuntimeError, 'postgres never became ready'):
                db_util._wait_for_postgres()
        probe.assert_called_once()


class ClockStepSeam(unittest.TestCase):
    """No-DB contract tests for `db_util.step_clock` and `db_util.reset_clock`."""

    def test_step_clock_rejects_non_finite_seconds(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(seconds=bad), self.assertRaises(ValueError):
                db_util.step_clock(bad)

    def test_step_clock_installs_once_rebinds_defaults_updates_offset_and_resets_cleanly(self):
        executed = []
        state = {"installed": False, "offset": 0.0, "base_path": '"$user", public',
                 "defaults": [("spine", "event_staging", "created_at", "now"),
                              ("spine", "emergency_handoffs", "last_observed_at", "clock_timestamp")]}

        class FakeCursor:
            def __init__(self, rows):
                self._rows = rows

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        class FakeConn:
            def __init__(self, search_path='"$user", public'):
                self.closed = False
                self.search_path = search_path
                self.info = mock.Mock(
                    transaction_status=psycopg.pq.TransactionStatus.IDLE)

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def execute(self, query, params=None):
                text = query.as_string(None) if hasattr(query, "as_string") else str(query)
                executed.append((text, params))
                if "FROM pg_catalog.pg_namespace WHERE nspname" in text:
                    return FakeCursor([(1,)] if state["installed"] else [])
                if text == "SHOW search_path":
                    return FakeCursor([(self.search_path,)])
                if text.startswith("CREATE SCHEMA "):
                    state["installed"] = True
                    return FakeCursor([])
                if "FROM pg_catalog.pg_attrdef" in text:
                    return FakeCursor([
                        (s, t, c, f"{fn}()") for s, t, c, fn in state["defaults"]
                    ])
                if "SELECT base_search_path FROM" in text:
                    return FakeCursor([(state["base_path"],)])
                if "SET offset_seconds = offset_seconds +" in text:
                    state["offset"] += params[0]
                    return FakeCursor([(state["offset"],)])
                if "FROM test_clock.defaults" in text:
                    return FakeCursor(state["defaults"])
                if text.startswith("SET search_path TO "):
                    self.search_path = text.removeprefix("SET search_path TO ")
                    return FakeCursor([])
                if text == "RESET search_path":
                    self.search_path = state["base_path"]
                    return FakeCursor([])
                if text == "DROP SCHEMA test_clock":
                    state["installed"] = False
                    state["offset"] = 0.0
                    return FakeCursor([])
                return FakeCursor([])

        existing = FakeConn()
        with mock.patch.object(psycopg, "connect", side_effect=lambda *a, **k: FakeConn()):
            first = db_util.step_clock(600, existing)
            self.assertEqual(first, 600.0)
            self.assertTrue(existing.search_path.startswith("test_clock, pg_catalog,"))
            # Second step reuses installed schema, does not re-scan pg_attrdef
            before_second = len(executed)
            second = db_util.step_clock(-600, existing)
            self.assertEqual(second, 0.0)
            second_sql = [q for q, _ in executed[before_second:]]
            self.assertFalse(any("pg_attrdef" in q for q in second_sql))
            self.assertFalse(any(q.startswith("CREATE SCHEMA") for q in second_sql))
            self.assertFalse(any(q.startswith("SET search_path") for q in second_sql))
            # Reset restores defaults, resets DB + session search_path, drops RESTRICT
            before_reset = len(executed)
            db_util.reset_clock(existing)
            reset_sql = [q for q, _ in executed[before_reset:]]
            self.assertFalse(state["installed"])
            self.assertEqual(existing.search_path, '"$user", public')
            self.assertIn("ALTER DATABASE postgres RESET search_path", reset_sql)
            self.assertIn("DROP SCHEMA test_clock", reset_sql)
            self.assertFalse(any("CASCADE" in q for q in reset_sql))
            self.assertTrue(any("SET DEFAULT pg_catalog.\"now\"()" in q or "SET DEFAULT pg_catalog.now()" in q
                                for q in reset_sql), reset_sql)
            # Idempotent second reset is a no-op
            db_util.reset_clock(existing)


class ContainerOwnership(unittest.TestCase):
    OWNED = "a" * 64
    FOREIGN = "b" * 64
    LEFTOVER = "c" * 64

    def setUp(self):
        self.commands = []
        self.attempted_foreign_removal = False
        self.current = None
        self.current_label = None
        self.fail_start = None
        self.interrupt_create = False
        self.state = Path(self.enterContext(tempfile.TemporaryDirectory())) / "db"
        self.checkout_label = db_util._checkout_label(self.state / f"worker-{db_util.WORKER}.cid")
        self.capture = SimpleNamespace(digest="test-digest", bridge=None, migrations=[
            SimpleNamespace(version="0001", name="0001_test.sql", source=b"SELECT 1")])
        patches = {"_started_id": None, "_started_pid": None, "_last_caller": None,
                   "_frozen": None, "_capture": lambda: self.capture, "_run": self.docker,
                   "_lease": None, "_state_dir": lambda: self.state}
        for name, value in patches.items():
            self.enterContext(mock.patch.object(db_util, name, value))
        self.enterContext(mock.patch.object(db_util.time, "sleep"))
        self.freeze = self.enterContext(mock.patch.object(db_util, "_freeze"))
        self.admin = self.enterContext(mock.patch.object(db_util, "_admin"))
        self.addCleanup(db_util.remove_container)

    def docker(self, *args, **kwargs):
        self.commands.append(args)
        action = args[1]
        if action == "ps":
            id_filters = (
                "-a", "-q", "--no-trunc", "--filter", f"id={self.current}",
                "--filter", f"label={self.current_label}",
            )
            label_filters = (
                "-a", "-q", "--no-trunc", "--filter", f"label={self.current_label}",
                "--filter", f"name=^/{db_util.CONTAINER}$",
            )
            match = (
                self.current is not None and
                self.current_label is not None and
                args[2:] in (id_filters, label_filters)
            )
            return subprocess.CompletedProcess(args, 0, self.current.encode() if match else b"", b"")
        if action == "rm":
            if self.current is not None and args[-1] in (self.current, db_util.CONTAINER):
                self.attempted_foreign_removal |= self.current == self.FOREIGN
                self.current = None
                return subprocess.CompletedProcess(args, 0, b"", b"")
            return subprocess.CompletedProcess(args, 1, b"", f"No such container: {args[-1]}".encode())
        if action in ("create", "run"):
            if self.current is not None:
                return subprocess.CompletedProcess(args, 1, b"", b"container name is already in use")
            self.current = self.OWNED
            self.current_label = args[args.index("--label") + 1] if "--label" in args else None
            if "--cidfile" in args:
                Path(args[args.index("--cidfile") + 1]).write_text(self.OWNED)
            if self.interrupt_create:
                raise KeyboardInterrupt
            return subprocess.CompletedProcess(args, 0, self.OWNED.encode(), b"")
        if action == "start":
            self.assertEqual(db_util._started_id, self.OWNED, "start preceded ownership receipt")
            self.assertEqual(db_util._started_pid, os.getpid())
            if isinstance(self.fail_start, BaseException):
                raise self.fail_start
            return subprocess.CompletedProcess(args, bool(self.fail_start), b"", b"start error")
        if action == "inspect" and args[-1] == self.OWNED and self.current != self.OWNED:
            return subprocess.CompletedProcess(args, 1, b"", b"No such container: fixture")
        # `db_util._apply`'s program: a word as each file begins and one when all have run.
        return subprocess.CompletedProcess(args, 0, b"word\n" * (len(args) - 8) if args[4:5] == ("sh",) else b"", b"")

    def test_stock_launch_publishes_loopback_and_uses_the_create_id(self):
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            db_util.start_db()
        self.assertRegex(said.getvalue(), r"\Adb_util: cold build in \d+\.\d s\n\Z")
        create = next(args for args in self.commands if args[1] in ("create", "run"))
        self.assertEqual(create[create.index("-p") + 1], f"127.0.0.1:{db_util.PORT}:5432")
        pre_ps, create, start, ready, migrate = self.commands
        self.assertEqual(pre_ps, (
            "docker", "ps", "-a", "-q", "--no-trunc",
            "--filter", f"label={self.checkout_label}",
            "--filter", f"name=^/{db_util.CONTAINER}$",
        ))
        self.assertEqual(create[:2], ("docker", "create"))
        self.assertEqual(create[create.index("--label") + 1], self.checkout_label)
        self.assertEqual(start, ("docker", "start", self.OWNED))
        self.assertEqual(ready[:4], ("docker", "exec", self.OWNED, "pg_isready"))
        self.assertEqual(migrate[:5], ("docker", "exec", "-i", self.OWNED, "sh"))
        db_util.remove_container()
        self.assertEqual(self.commands[-1], ("docker", "rm", "-f", "-v", self.OWNED))
        self.assertIsNone(self.current)

    def test_name_conflict_leaves_the_other_invocation_alone(self):
        self.current = self.FOREIGN
        with self.assertRaisesRegex(RuntimeError, "already in use"):
            db_util.start_db()
        db_util.stop_db()
        db_util.remove_container()
        db_util._remove_started()
        self.assertEqual([args[1] for args in self.commands], ["ps", "create", "ps"])
        self.assertEqual(self.current, self.FOREIGN)
        self.assertFalse(self.attempted_foreign_removal)
        self.admin.assert_not_called()

    def test_start_failure_or_interrupt_removes_only_the_created_id(self):
        for failure, error in (("start error", RuntimeError), (KeyboardInterrupt(), KeyboardInterrupt)):
            with self.subTest(failure=failure):
                self.fail_start = failure
                self.commands.clear()
                with self.assertRaises(error):
                    db_util.start_db()
                self.assertEqual([args[1] for args in self.commands], ["ps", "create", "start", "rm"])
                self.assertEqual(self.commands[-1], ("docker", "rm", "-f", "-v", self.OWNED))
                self.assertIsNone(self.current)
        self.freeze.assert_not_called()

    def test_interruption_after_the_docker_receipt_cleans_the_id(self):
        self.interrupt_create = True
        with self.assertRaises(KeyboardInterrupt):
            db_util.start_db()
        self.assertEqual([args[1] for args in self.commands], ["ps", "create", "ps", "rm"])
        self.assertEqual(self.commands[-1], ("docker", "rm", "-f", "-v", self.OWNED))
        self.assertIsNone(self.current)
        self.freeze.assert_not_called()

    def test_replacement_stands_after_a_lost_owned_container(self):
        db_util.start_db()
        self.current, self.current_label = self.FOREIGN, None
        self.commands.clear()
        db_util.stop_db()
        with self.assertRaisesRegex(RuntimeError, "already in use"):
            db_util.start_db()
        db_util.remove_container()
        self.assertFalse(self.attempted_foreign_removal)
        self.assertEqual(self.current, self.FOREIGN)
        self.admin.assert_not_called()
        self.assertEqual({args[-1] for args in self.commands if args[1] in ("rm", "inspect")},
                         {self.OWNED})

    def test_abandoned_checkout_receipt_reclaims_only_that_id(self):
        self.state.mkdir(mode=0o700)
        (self.state / f"worker-{db_util.WORKER}.cid").write_text(self.LEFTOVER)
        self.current = self.LEFTOVER
        self.current_label = self.checkout_label
        db_util.start_db()
        self.assertEqual(self.commands[1], ("docker", "rm", "-f", "-v", self.LEFTOVER))
        self.assertEqual(self.current, self.OWNED)

    def test_abandoned_receipt_does_not_reclaim_a_replacement_name(self):
        self.state.mkdir(mode=0o700)
        (self.state / f"worker-{db_util.WORKER}.cid").write_text(self.LEFTOVER)
        self.current = self.FOREIGN
        with self.assertRaisesRegex(RuntimeError, "already in use"):
            db_util.start_db()
        self.assertEqual([args[1] for args in self.commands], ["ps", "ps", "create", "ps"])
        self.assertEqual(self.current, self.FOREIGN)
        self.assertFalse(self.attempted_foreign_removal)

    def test_well_formed_foreign_receipt_does_not_confer_ownership(self):
        self.state.mkdir(mode=0o700)
        (self.state / f"worker-{db_util.WORKER}.cid").write_text(self.FOREIGN)
        self.current = self.FOREIGN
        self.current_label = "libration.spine-test-owner=another-checkout"
        with self.assertRaisesRegex(RuntimeError, "already in use"):
            db_util.start_db()
        self.assertEqual(self.commands[0], (
            "docker", "ps", "-a", "-q", "--no-trunc", "--filter", f"id={self.FOREIGN}",
            "--filter", f"label={self.checkout_label}",
        ))
        self.assertEqual([args[1] for args in self.commands], ["ps", "ps", "create", "ps"])
        self.assertFalse(self.attempted_foreign_removal)
        self.assertEqual(self.current, self.FOREIGN)

    def test_a_receipt_from_another_lease_directory_leaves_its_container(self):
        filename = f"worker-{db_util.WORKER}.cid"
        self.current = self.FOREIGN
        self.current_label = db_util._checkout_label(self.state.parent / "other" / "db" / filename)
        self.state.mkdir(mode=0o700)
        (self.state / filename).write_text(self.FOREIGN)
        with self.assertRaisesRegex(RuntimeError, "already in use"):
            db_util.start_db()
        self.assertEqual([args[1] for args in self.commands], ["ps", "ps", "create", "ps"])
        self.assertEqual(self.current, self.FOREIGN)
        self.assertFalse(self.attempted_foreign_removal)

    def test_incomplete_receipt_never_becomes_a_docker_target(self):
        self.state.mkdir(mode=0o700)
        receipt = self.state / f"worker-{db_util.WORKER}.cid"
        receipt.write_text(self.FOREIGN[:12])
        self.addCleanup(receipt.unlink)
        with self.assertRaisesRegex(RuntimeError, "complete Docker ID"):
            db_util.start_db()
        self.assertEqual(self.commands, [])
        self.assertIsNone(db_util._lease)

    def test_non_ascii_receipt_raises_runtime_error_without_calling_docker(self):
        self.state.mkdir(mode=0o700)
        receipt = self.state / f"worker-{db_util.WORKER}.cid"
        receipt.write_bytes(b"\xff\xfe\x80")
        self.addCleanup(receipt.unlink)
        with self.assertRaisesRegex(RuntimeError, "complete Docker ID"):
            db_util.start_db()
        self.assertEqual(self.commands, [])
        self.assertIsNone(db_util._lease)

    def test_remove_container_releases_lease_when_remove_owned_fails(self):
        db_util.start_db()
        self.assertIsNotNone(db_util._lease)
        with mock.patch.object(db_util, "_remove_owned", side_effect=RuntimeError("transient docker rm failure")):
            with self.assertRaisesRegex(RuntimeError, "transient docker rm failure"):
                db_util.remove_container()
        self.assertIsNone(db_util._lease)
        # Verify the OS flock was actually released (another FD can acquire LOCK_EX | LOCK_NB).
        with (self.state / f"worker-{db_util.WORKER}.lock").open("a") as probe:
            db_util.fcntl.flock(probe, db_util.fcntl.LOCK_EX | db_util.fcntl.LOCK_NB)
        # Also verify _remove_started catches the error and leaves _lease cleared.
        db_util._acquire_lease()
        self.assertIsNotNone(db_util._lease)
        with mock.patch.object(db_util, "_remove_owned", side_effect=RuntimeError("transient docker ps failure")):
            db_util._remove_started()
        self.assertIsNone(db_util._lease)

    def test_another_process_cannot_reclaim_a_leased_receipt(self):
        self.state.mkdir(mode=0o700)
        (self.state / f"worker-{db_util.WORKER}.cid").write_text(self.FOREIGN)
        self.current = self.FOREIGN
        with (self.state / f"worker-{db_util.WORKER}.lock").open("a") as held:
            db_util.fcntl.flock(held, db_util.fcntl.LOCK_EX | db_util.fcntl.LOCK_NB)
            with self.assertRaisesRegex(RuntimeError, "another process"):
                db_util.start_db()
            db_util.remove_container()
        self.assertEqual(self.commands, [])
        self.assertEqual(self.current, self.FOREIGN)


class TemplateDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)

    def _connect(self, database="postgres"):
        conn = psycopg.connect(db_util.DSN.rsplit("/", 1)[0] + "/" + database,
                               autocommit=True)
        self.addCleanup(conn.close)
        return conn

    def test_a_a_REUSED_clone_EQUALS_the_old_protocols_database(self):
        # Private last input changes AFTER capture. The real Docker/psql
        # execution must submit the captured buffers, not reopen this path.
        from db import bootstrap
        scratch = Path(self.enterContext(tempfile.TemporaryDirectory()))
        last = Path(db_util.MIGRATIONS[-1])
        copied = scratch / last.name
        copied.write_bytes(last.read_bytes())
        submitted, execs = [], []
        real_run = db_util._run
        def observe(*args, **kwargs):
            rest = kwargs.get('stdin')
            if rest is not None:
                execs.append(args[4])
                # `sh` gets many files end to end, and their sizes as arguments.
                for size in map(int, args[9:]) if args[4] == 'sh' else [len(rest)]:
                    submitted.append(rest[:size])
                    rest = rest[size:]
            return real_run(*args, **kwargs)  # actual consumer/psql, not results mocked
        with mock.patch.object(db_util, 'MIGRATIONS', [*db_util.MIGRATIONS[:-1], copied]):
            captured = db_util._capture()
            copied.write_bytes(copied.read_bytes() + b'\nCREATE TABLE public.capture_reopened (n int);\n')
            with mock.patch.object(db_util, '_run', observe):
                db_util._fresh_container(captured)
        originals = {source.source for source in captured.migrations}
        self.assertEqual([data for data in submitted if data in originals],
                         [source.source for source in captured.migrations])
        self.assertEqual([hashlib.sha256(data).hexdigest() for data in submitted if data in originals],
                         [source.sha for source in captured.migrations])
        self.assertEqual(execs, ['sh', 'psql', 'sh'],
                         "the files before the bridge, the bridge, the files after it")
        conn = self._connect()
        self.assertIsNone(conn.execute("SELECT to_regclass('public.capture_reopened')").fetchone()[0])
        self.assertEqual(conn.execute("SELECT file_sha256 FROM spine.schema_migrations WHERE version=%s",
                                      (captured.migrations[-1].version,)).fetchone()[0], bootstrap.PLACEHOLDER)
        conn.close()
        fresh = _dump()
        self.assertIn("CREATE DATABASE postgres", fresh)
        self.assertIn("CREATE ROLE spine_app", fresh)
        db_util._freeze(db_util._digest())  # template + first clone
        built = _container_id()
        db_util.start_db()                  # the reuse path's clone
        self.assertEqual(_container_id(), built,
                         "the container was rebuilt, so this compared the "
                         "old protocol with itself")
        self.assertEqual(_dump(), fresh)

    def test_b_NOTHING_of_class_A_SURVIVES_into_class_B(self):
        def client_sessions(conn):
            return set(conn.execute(
                "SELECT datname, pid, backend_start FROM pg_stat_activity "
                "WHERE backend_type = 'client backend'"
            ).fetchall())

        db_util.start_db()
        # A starts after fixture setup. Include the observer and any of the
        # helper's still-exiting backends in the pre-A census.
        with psycopg.connect(db_util.DSN, autocommit=True) as observer:
            before_a = client_sessions(observer)

        a = self._connect()
        seq = a.execute("SELECT format('%I.%I', schemaname, sequencename) "
                        "FROM pg_sequences ORDER BY 1 LIMIT 1").fetchone()[0]
        before = a.execute(f"SELECT last_value, is_called FROM {seq}").fetchone()
        a.execute("CREATE TABLE public.witness_b (n int)")
        a.execute("INSERT INTO public.witness_b VALUES (7108)")
        for _ in range(3):
            a.execute("SELECT nextval(%s)", (seq,))
        a.execute("SELECT pg_advisory_lock(7108)")
        a.execute("LISTEN witness_b")
        pending = self._connect()
        pending.execute("BEGIN")
        pending.execute("INSERT INTO public.witness_b VALUES (2)")
        elsewhere = self._connect("template1")
        elsewhere.execute("SELECT pg_advisory_lock(7108)")

        class_a_sessions = client_sessions(a) - before_a
        db_util.start_db()                  # the class boundary

        b = self._connect()
        self.assertIsNone(b.execute(
            "SELECT to_regclass('public.witness_b')").fetchone()[0])
        self.assertEqual(b.execute(
            f"SELECT last_value, is_called FROM {seq}").fetchone(), before)
        self.assertEqual(b.execute(
            "SELECT count(*) FROM pg_locks WHERE locktype = 'advisory'"
        ).fetchone()[0], 0)
        self.assertEqual(client_sessions(b) & class_a_sessions, set(),
                         "a connection of class A is still open")
        self.assertEqual(b.execute("SHOW max_prepared_transactions"
                                   ).fetchone()[0], "0",
                         "a prepared transaction could outlive its session")
        for old in (a, pending, elsewhere):
            with self.assertRaises(psycopg.OperationalError):
                old.execute("SELECT 1")

    def test_c_a_MIGRATION_BYTE_CHANGE_rebuilds_the_template(self):
        db_util.start_db()
        digest, last = db_util._digest(), db_util.MIGRATIONS[-1]
        scratch = Path(self.enterContext(tempfile.TemporaryDirectory()))
        commented = scratch / "commented" / last.name
        commented.parent.mkdir()
        commented.write_bytes(last.read_bytes() + b"\n-- one byte more\n")
        with mock.patch.object(db_util, "MIGRATIONS",
                               db_util.MIGRATIONS[:-1] + [commented]):
            self.assertNotEqual(db_util._digest(), digest,
                                "a comment-only change keeps the template")
        changed = scratch / last.name
        changed.write_bytes(last.read_bytes()
                            + b"\nCREATE TABLE public.witness_c ();\n")
        before = _container_id()
        with mock.patch.object(db_util, "MIGRATIONS",
                               db_util.MIGRATIONS[:-1] + [changed]):
            db_util.start_db()
        after = _container_id()
        self.assertNotEqual(after, before)
        self.assertIsNotNone(self._connect().execute(
            "SELECT to_regclass('public.witness_c')").fetchone()[0])
        db_util.start_db()                  # the real files again
        self.assertNotEqual(_container_id(), after)
        self.assertIsNone(self._connect().execute(
            "SELECT to_regclass('public.witness_c')").fetchone()[0])

    def test_c_b_BOOTSTRAP_SQL_change_rebuilds_and_failed_build_never_freezes(self):
        from db import bootstrap
        db_util.start_db()
        before = _container_id()
        original = bootstrap.BRIDGE_PATH.read_bytes()
        scratch = Path(self.enterContext(tempfile.TemporaryDirectory()))
        changed = scratch / 'bridge.sql'
        changed.write_bytes(original + b'\n-- different bootstrap artifact\n')
        with mock.patch.object(bootstrap, 'BRIDGE_PATH', changed):
            self.assertNotEqual(db_util._digest(), db_util._frozen[0])
            db_util.start_db()
        self.assertNotEqual(_container_id(), before)
        changed.write_bytes(original.replace(b'BEGIN;', b"BEGIN; SELECT missing_bootstrap_setup();", 1))
        with mock.patch.object(bootstrap, 'BRIDGE_PATH', changed):
            with self.assertRaisesRegex(RuntimeError, 'bootstrap failed'):
                db_util.start_db()
            self.assertIsNone(db_util._frozen, 'a failed/unknown build froze a template')
        db_util.start_db()
        self.assertIsNotNone(db_util._frozen)

    def test_d_a_REUSED_container_keeps_max_connections_150(self):
        db_util.start_db()
        built = _container_id()
        db_util.start_db()
        self.assertEqual(_container_id(), built, "not the reuse path")
        self.assertEqual(self._connect().execute(
            "SHOW max_connections").fetchone()[0], "150")

    def test_e_CLUSTER_STATE_a_class_changes_REBUILDS_for_the_next(self):
        db_util.start_db()
        built = _container_id()
        c = self._connect()
        c.execute("CREATE ROLE witness_e NOLOGIN")
        c.execute("ALTER SYSTEM SET work_mem = '7108kB'")
        c.close()
        db_util.start_db()
        self.assertNotEqual(_container_id(), built)
        c = self._connect()
        self.assertIsNone(c.execute(
            "SELECT 1 FROM pg_roles WHERE rolname = 'witness_e'").fetchone())
        self.assertIsNone(c.execute(
            "SELECT 1 FROM pg_file_settings WHERE name = 'work_mem'"
        ).fetchone())

    def _fingerprint(self):
        with db_util._admin() as admin:
            return admin.execute(db_util._CLUSTER).fetchone()[0]

    def _docker_exec(self, *argv):
        r = subprocess.run(["docker", "exec", db_util._started_id, *argv],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)

    def _until(self, moved, baseline):
        """The fingerprint, once it has moved (or returned); a reload reaches
        a new backend when the postmaster has read it, so this is bounded."""
        deadline = time.monotonic() + 15
        while True:
            now = self._fingerprint()
            if (now != baseline) == moved or time.monotonic() > deadline:
                return now
            time.sleep(0.1)

    def test_f_every_TERM_of_the_fingerprint_MOVES_and_RETURNS(self):
        db_util.start_db()
        admin = db_util._admin()
        self.addCleanup(admin.close)
        pgdata = admin.execute("SHOW data_directory").fetchone()[0]
        directory = "/var/lib/postgresql/witness_f"
        self._docker_exec("mkdir", "-p", directory)
        self._docker_exec("chown", "postgres", directory)
        self.addCleanup(self._docker_exec, "rm", "-rf", directory)
        before = self._fingerprint()
        # Exists throughout, so the event-trigger case moves that count.
        admin.execute("CREATE FUNCTION public.witness_e() RETURNS event_trigger "
                      "LANGUAGE plpgsql AS 'BEGIN NULL; END'")
        baseline = self._fingerprint()
        rm = lambda path: lambda: self._docker_exec("rm", path)
        # name: (what moves the term, what returns it).
        cases = {
            "role": (["CREATE ROLE witness_f NOLOGIN"], ["DROP ROLE witness_f"]),
            "role attribute": (["ALTER ROLE spine_app BYPASSRLS"],
                               ["ALTER ROLE spine_app NOBYPASSRLS"]),
            "member": (["GRANT spine_app TO spine_graph_owner"],
                       ["REVOKE spine_app FROM spine_graph_owner"]),
            "rolesetting": (["ALTER ROLE spine_app SET work_mem = '7108kB'"],
                            ["ALTER ROLE spine_app RESET work_mem"]),
            "file": (["ALTER SYSTEM SET work_mem = '7108kB'"],
                     ["ALTER SYSTEM RESET work_mem"]),
            "tablespace": ([f"CREATE TABLESPACE witness_f LOCATION '{directory}'"],
                           ["DROP TABLESPACE witness_f"]),
            "database": (["CREATE DATABASE witness_f TEMPLATE template0"],
                         ["DROP DATABASE witness_f"]),
            "slot": (["SELECT pg_create_physical_replication_slot('witness_f')"],
                     ["SELECT pg_drop_replication_slot('witness_f')"]),
            "origin": (["SELECT pg_replication_origin_create('witness_f')"],
                       ["SELECT pg_replication_origin_drop('witness_f')"]),
            "a subscription, seen as its origin": (
                ["CREATE SUBSCRIPTION witness_f CONNECTION 'dbname=witness_f' "
                 "PUBLICATION witness_f WITH (connect = false, enabled = false, "
                 "create_slot = false, slot_name = NONE)"],
                ["DROP SUBSCRIPTION witness_f"]),
            "comment": (["COMMENT ON ROLE spine_app IS 'witness_f'"],
                        ["COMMENT ON ROLE spine_app IS NULL"]),
            "template1 table": (["CREATE TABLE public.witness_f ()"],
                                ["DROP TABLE public.witness_f"]),
            "template1 function": (
                ["CREATE FUNCTION public.witness_f() RETURNS int "
                 "LANGUAGE sql AS 'SELECT 1'"], ["DROP FUNCTION public.witness_f()"]),
            "template1 schema": (["CREATE SCHEMA witness_f"],
                                 ["DROP SCHEMA witness_f"]),
            "template1 extension": (["CREATE EXTENSION vector"],
                                    ["DROP EXTENSION vector"]),
            "template1 large object": (["SELECT lo_create(7108)"],
                                       ["SELECT lo_unlink(7108)"]),
            "template1 default acl": (
                ["ALTER DEFAULT PRIVILEGES GRANT SELECT ON TABLES TO spine_app"],
                ["ALTER DEFAULT PRIVILEGES REVOKE SELECT ON TABLES FROM spine_app"]),
            "template1 event trigger": (
                ["CREATE EVENT TRIGGER witness_f ON ddl_command_end "
                 "EXECUTE FUNCTION public.witness_e()"],
                ["DROP EVENT TRIGGER witness_f"]),
            "file in pgdata": ([f"COPY (SELECT 1) TO '{pgdata}/witness_f'"],
                               [rm(f"{pgdata}/witness_f")]),
            "file in tmp": (["COPY (SELECT 1) TO '/tmp/witness_f'"],
                            [rm("/tmp/witness_f")]),
        }

        def act(steps):
            for step in steps:
                step() if callable(step) else admin.execute(step)

        for name, (moves, returns) in cases.items():
            with self.subTest(term=name):
                try:
                    act(moves)
                    self.assertNotEqual(self._until(True, baseline), baseline,
                                        "this change is invisible to the fingerprint")
                finally:
                    act(returns)
                self.assertEqual(self._until(False, baseline), baseline,
                                 "the term moved and did not return")
        admin.execute("DROP FUNCTION public.witness_e()")
        self.assertEqual(self._fingerprint(), before)
        # Last, because a reload does not return: the image's own config says
        # max_connections=100 under our command-line 150, so the first reload
        # sets its `pending_restart` (measured). A class that reloads
        # gets the next class a rebuild, which is the safe direction.
        admin.execute("SELECT pg_reload_conf()")
        reloaded = self._until(True, before)
        self.assertNotEqual(reloaded, before, "a reload is invisible")
        admin.execute("ALTER SYSTEM SET work_mem = '7108kB'")
        admin.execute("SELECT pg_reload_conf()")
        self._until(True, reloaded)
        admin.execute("ALTER SYSTEM RESET work_mem")
        self.assertNotEqual(self._fingerprint(), reloaded,
                            "a live setting is invisible to the fingerprint")
        admin.execute("SELECT pg_reload_conf()")
        self.assertEqual(self._until(False, reloaded), reloaded)

    def test_h_STOP_ends_the_database_and_the_CONTAINER_stays(self):
        db_util.start_db()
        built = _container_id()
        open_one = self._connect()
        open_one.execute("CREATE TABLE public.witness_h ()")
        db_util.stop_db()
        self.assertEqual(_container_id(), built, "stop_db removed the container")
        with self.assertRaises(psycopg.OperationalError):
            open_one.execute("SELECT 1")
        with self.assertRaises(psycopg.OperationalError):
            psycopg.connect(db_util.DSN, connect_timeout=5)
        db_util.start_db()                  # this process's next class
        self.assertEqual(_container_id(), built, "the next class rebuilt")
        self.assertIsNone(self._connect().execute(
            "SELECT to_regclass('public.witness_h')").fetchone()[0])

    def test_j_step_clock_moves_all_sessions_and_defaults_and_reset_restores_dump(self):
        db_util.start_db()
        built = _container_id()
        before = _dump()
        existing = self._connect()
        self.addCleanup(db_util.reset_clock, existing)
        self.assertEqual(db_util.step_clock(600, existing), 600.0)
        fresh = self._connect()
        for label, conn in (("existing", existing), ("fresh", fresh)):
            for fn in ("clock_timestamp", "now", "transaction_timestamp",
                       "statement_timestamp"):
                [(shift,)] = conn.execute(
                    f"SELECT extract(epoch FROM {fn}() - pg_catalog.{fn}())"
                ).fetchall()
                self.assertAlmostEqual(
                    float(shift), 600.0, delta=15,
                    msg=f"{label} session {fn}() did not step ahead: {shift}")
        # Step back and reset: schema, data, roles dump must match byte-for-byte.
        self.assertEqual(db_util.step_clock(-600, existing), 0.0)
        for label, conn in (("existing", existing), ("fresh", fresh)):
            [(shift,)] = conn.execute(
                "SELECT extract(epoch FROM clock_timestamp() - "
                "pg_catalog.clock_timestamp())"
            ).fetchall()
            self.assertAlmostEqual(
                float(shift), 0.0, delta=15,
                msg=f"{label} session did not step back: {shift}")
        db_util.reset_clock(existing)
        self.assertIsNone(
            existing.execute(
                "SELECT 1 FROM pg_catalog.pg_namespace WHERE nspname = 'test_clock'"
            ).fetchone())
        self.assertEqual(_dump(), before)
        # Re-step and verify column DEFAULT now() on spine.event_staging stamps ahead
        # (run after the dump check because a rolled-back INSERT still advances staging_seq).
        self.assertEqual(db_util.step_clock(600, existing), 600.0)
        fresh2 = self._connect()
        fresh2.execute("BEGIN")
        try:
            fresh2.execute("SELECT set_config('app.tenant_id', %s, true)",
                           (db_util.TENANT,))
            [(shift,)] = fresh2.execute(
                "INSERT INTO spine.event_staging (tenant_id, literal, payload) "
                "VALUES (%s, 'degrade.entered', '{}') "
                "RETURNING extract(epoch FROM created_at - pg_catalog.now())",
                (db_util.TENANT,)).fetchall()
        finally:
            fresh2.execute("ROLLBACK")
        self.assertAlmostEqual(
            float(shift), 600.0, delta=15,
            msg=f"event_staging.created_at default did not step ahead: {shift}")
        db_util.reset_clock(existing, fresh, fresh2)
        db_util.start_db()
        self.assertEqual(_container_id(), built,
                         "step_clock/reset_clock dirtied cluster state and forced a rebuild")

    def _apply(self, **files):
        """Run these texts as migration files on the standing container."""
        db_util._initialize_container(db_util._started_id, SimpleNamespace(bridge=None, migrations=[
            SimpleNamespace(version="9000", name=f"{name}.sql", source=text.encode())
            for name, text in files.items()]))

    def _tables(self):
        return {name for name, in self._connect().execute(
            "SELECT tablename FROM pg_tables WHERE schemaname = 'public'")}

    def test_k_a_FILE_keeps_to_itself_and_a_FAILURE_stops_the_rest(self):
        db_util.start_db()
        leaves_all_open = (
            "DO $$BEGIN RAISE NOTICE 'said by the first'; END$$;\n"
            "SET search_path = pg_catalog;\nCREATE TEMP TABLE witness_temp ();\n"
            "\\set ON_ERROR_STOP 0\nBEGIN;\nCREATE TABLE public.witness_open ();\n")
        with self.assertRaises(RuntimeError) as failed:
            self._apply(first=leaves_all_open, no_newline="CREATE TABLE public.witness_k ()",
                        quote="DO $$BEGIN RAISE NOTICE 'its own'; END$$;\nSELECT 'open",
                        after="CREATE TABLE public.witness_after ();")
        self.assertRegex(str(failed.exception),
                         r"(?s)\Aquote\.sql failed: NOTICE:  its own\n.*unterminated quoted string")
        self.assertNotIn("said by the first", str(failed.exception))
        self.assertEqual(self._tables(), {"witness_k"})
        self._apply(first=leaves_all_open, second=(
            "DO $$BEGIN IF to_regclass('pg_temp.witness_temp') IS NOT NULL\n"
            " OR current_setting('search_path') = 'pg_catalog'\n"
            " OR to_regclass('public.witness_open') IS NOT NULL\n"
            " THEN RAISE EXCEPTION 'the first file reached the second'; END IF; END$$;"))
        with self.assertRaisesRegex(RuntimeError, r"\Amissing\.sql failed: ERROR: .*no_such_function"):
            self._apply(first=leaves_all_open,
                        missing="SELECT no_such_function();\nCREATE TABLE public.witness_after ();")
        self.assertEqual(self._tables(), {"witness_k"})
        with (mock.patch.object(db_util, "_FILE_LIMIT", 1),
              self.assertRaisesRegex(RuntimeError, r"\Aslow\.sql failed: stopped after 1 s\n\Z")):
            self._apply(slow="SELECT pg_sleep(60);", after="CREATE TABLE public.witness_after ();")
        self.assertEqual(self._tables(), {"witness_k"})

    def test_k_the_psql_is_the_SERVERS_OWN_and_not_the_wrapper(self):
        db_util.start_db()
        with self.assertRaisesRegex(RuntimeError, r"\Apath\.sql failed: /usr/lib/postgresql/\d+/bin/psql\n"):
            self._apply(path='\\! readlink -f "$(command -v psql)" >&2\nSELECT no_such_function();\n')

    def test_l_a_CUT_DELIVERY_is_refused(self):
        db_util.start_db()
        real_run = db_util._run
        files = dict(one="CREATE TABLE public.witness_l ();", two="SELECT 1;")
        for name, cut in {"one byte lost": lambda sent: sent[:-1], "one byte extra": lambda sent: sent + b";",
                          "nothing arrived": lambda sent: b""}.items():
            def deliver(*args, stdin=None, **kwargs):
                return real_run(*args, stdin=stdin and cut(stdin), **kwargs)
            with self.subTest(name):
                with (mock.patch.object(db_util, "_run", deliver),
                      self.assertRaisesRegex(RuntimeError, r"\Amigration files not delivered: ")):
                    self._apply(**files)
                self.assertEqual(self._tables(), set())

        def disconnect(*args, **kwargs):
            """What the CLI gives back when the daemon's stream ends under the second file: exit 0."""
            r = real_run(*args, **kwargs)
            return SimpleNamespace(returncode=0, stdout=r.stdout.removesuffix(b"done\n"), stderr=b"")
        with (mock.patch.object(db_util, "_run", disconnect),
              self.assertRaisesRegex(RuntimeError, r"\Atwo\.sql failed: docker exec ended early")):
            self._apply(**files)


if __name__ == "__main__":
    unittest.main()
