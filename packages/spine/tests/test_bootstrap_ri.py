"""F-B1 closed capture and real boundary witnesses; no acceptance by import.

The bridge is separate provenance, never an invented migration or upgrade.
Cold/full apply, release repeat/interruption and restore are distinct witnesses.
"""
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from db import bootstrap

ROOT = Path(__file__).resolve().parents[3]


class BootstrapCapture(unittest.TestCase):
    def test_short_corpus_has_no_historical_bridge(self):
        capture = bootstrap.capture(sorted((ROOT / 'db/migrations').glob('*.sql'))[:1],
                                    ledger_mode='placeholder')
        self.assertIsNone(capture.bridge)

    def test_captured_migration_and_bridge_bytes_do_not_reopen_sources(self):
        paths = sorted((ROOT / 'db/migrations').glob('*.sql'))
        capture = bootstrap.capture(paths, ledger_mode='placeholder')
        self.assertIsNotNone(capture.bridge)
        with mock.patch.object(Path, 'read_bytes', side_effect=AssertionError('reopened source')):
            self.assertEqual(capture.migrations[45].sha,
                             hashlib.sha256(capture.migrations[45].source).hexdigest())
            self.assertIn(b'BOOTSTRAP_COMMITTED:', capture.bridge.source)
            self.assertIn(capture.bridge.identity.encode(), capture.bridge.source)

    def test_bridge_byte_change_changes_template_identity(self):
        paths = sorted((ROOT / 'db/migrations').glob('*.sql'))
        first = bootstrap.capture(paths, ledger_mode='placeholder')
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / 'bridge.sql'
            artifact.write_bytes(bootstrap.BRIDGE_PATH.read_bytes() + b'\n-- changed artifact\n')
            with mock.patch.object(bootstrap, 'BRIDGE_PATH', artifact):
                changed = bootstrap.capture(paths, ledger_mode='placeholder')
        self.assertNotEqual(first.digest, changed.digest)
        self.assertNotEqual(first.bridge.identity, changed.bridge.identity)

    def test_changed_historical_prefix_refuses_before_execution(self):
        paths = sorted((ROOT / 'db/migrations').glob('*.sql'))
        with tempfile.TemporaryDirectory() as directory:
            changed = Path(directory) / paths[0].name
            changed.write_bytes(paths[0].read_bytes() + b'\n-- changed history\n')
            with self.assertRaisesRegex(ValueError, 'historical prefix'):
                bootstrap.capture([changed, *paths[1:]], ledger_mode='placeholder')

    def test_loaded_code_change_refuses_instead_of_hashing_unexecuted_code(self):
        with mock.patch.object(bootstrap, '_LOADED_CODE', b'different loaded code'):
            with self.assertRaisesRegex(ValueError, 'restart'):
                bootstrap.capture([], ledger_mode='placeholder')

    def test_module_byte_change_has_a_new_identity_in_a_fresh_loaded_copy(self):
        import importlib.util
        import sys
        paths = sorted((ROOT / 'db/migrations').glob('*.sql'))
        identities = []
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / 'db'
            (db / 'bootstrap').mkdir(parents=True)
            (db / '__init__.py').write_bytes(bootstrap._PACKAGE_PATH.read_bytes())
            (db / 'bootstrap/pre0046_ri_always_v1.sql').write_bytes(bootstrap.BRIDGE_PATH.read_bytes())
            code = bootstrap._CODE_PATH.read_bytes()
            for n in (1, 2):
                module_path = db / 'bootstrap.py'
                module_path.write_bytes(code + f'\n# fictional copied implementation{n}\n'.encode())
                name = f'fictional_bootstrap_copy_{n}'
                spec = importlib.util.spec_from_file_location(name, module_path)
                module = importlib.util.module_from_spec(spec)
                with mock.patch.dict(sys.modules, {name: module}):
                    spec.loader.exec_module(module)
                    identities.append(module.capture(paths, ledger_mode='placeholder').digest)
        self.assertNotEqual(*identities)

    def test_ledger_modes_are_closed_and_distinct(self):
        paths = sorted((ROOT / 'db/migrations').glob('*.sql'))
        with self.assertRaisesRegex(ValueError, 'ledger mode'):
            bootstrap.capture(paths, ledger_mode='invented')
        a = bootstrap.capture(paths, ledger_mode='placeholder')
        b = bootstrap.capture(paths, ledger_mode='reconciled')
        self.assertNotEqual(a.bridge.identity, b.bridge.identity)


# Only the assigned db_util endpoint is reachable through this fixture. The
# server's real COMMIT CommandComplete is observed and never forwarded.
from contextlib import contextmanager
import select
import socket
import sys
import threading
import time
import psycopg
from packages.spine.tests import db_util


class RunnerTooSlow(AssertionError):
    """A state the test waits for did not arrive within its bound on this
    runner: a fact about the machine, never a verdict on the product."""


#: How long a closed session's backend may take to leave `pg_stat_activity`.
#: It leaves in about a millisecond on an idle machine (#902's
#: reproduction); the bound is for a loaded runner, and running out names
#: the runner, never a product assertion.
BACKEND_EXIT_BOUND_S = 30

#: #991: how long the hold's write to the relay's upstream may take. 35
#: bytes into an empty send queue take microseconds; a peer that stops
#: reading would otherwise block the write, the gate around it and the job
#: with no end. Running out fails the run with the write's own error.
HOLD_WRITE_BOUND_S = 5


def _write_bounded(sock, data, timeout):
    """#991: write `data` to `sock` within `timeout` seconds, or raise
    TimeoutError: never a write with no end."""
    socket.socket.settimeout(sock, timeout)
    socket.socket.sendall(sock, data)


def _clients_on(watch, datname):
    """What the bridge's exclusive-client rule reads, read from outside the
    database it guards (`watch` is on `template1`, which the rule never
    counts): each client backend on `datname`, pid -> (application, start,
    address)."""
    return {row[0]: tuple(row[1:]) for row in watch.execute(
        "SELECT pid, application_name, backend_start, client_addr "
        "FROM pg_catalog.pg_stat_activity WHERE datname = %s "
        "AND backend_type = 'client backend' "
        "AND pid <> pg_catalog.pg_backend_pid()", (datname,)).fetchall()}


def _end_backends(pids):
    """End these backends from another database: a hold ends when the test says so."""
    with db_util._admin() as ender:
        for pid in pids:
            ender.execute('SELECT pg_catalog.pg_terminate_backend(%s)', (pid,))


def _await_sole_client(pids, what, executor=None):
    """#902: wait until no client backend is connected to the test's
    database, the state the bridge's exclusive-client rule needs before its
    executor connects. Closing a session (or a relay's socket) does not end
    its backend at once: it leaves `pg_stat_activity` only when it has read
    the end and exited. This is a poll for a state to BECOME true, and a
    backend that has exited never returns, so no moment has to be caught.
    It is bounded by BACKEND_EXIT_BOUND_S, and no sleep paces it: each poll
    is one round trip. If the sessions this test closed (`pids`) are gone
    and another client is still there, that client is not this test's, and
    the failure names it. `executor`, when given, is the session that will
    run the bridge (the rule excludes its own pid)."""
    datname = db_util.DSN.rsplit('/', 1)[1]
    deadline = time.monotonic() + BACKEND_EXIT_BOUND_S
    polls = 0
    with db_util._admin() as watch:
        while True:
            clients = _clients_on(watch, datname)
            clients.pop(executor, None)
            polls += 1
            ours = sorted(set(pids) & set(clients))
            if not ours:
                break
            if time.monotonic() >= deadline:
                raise RunnerTooSlow(
                    f'RunnerTooSlow: {what} (backend {ours}) was still connected to '
                    f'{datname!r} after {BACKEND_EXIT_BOUND_S}s and {polls} polls; this '
                    'runner did not finish a closed session\'s exit in time, so the '
                    'bridge was not run')
    if clients:
        raise AssertionError(
            f'{what} has left, but another client is connected to {datname!r}: '
            f'{clients}; it is not this test\'s session, and the bridge would refuse')
    return polls


@contextmanager
def _drop_commit_reply():
    sockets, errors = [], []
    listener = None
    thread = None
    committed, stopped = threading.Event(), threading.Event()

    def close_all():
        stopped.set()
        for sock in sockets:
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            sock.close()

    def serve():
        try:
            client, _ = listener.accept()
            sockets.append(client)
            client.setblocking(False)
            upstream = socket.create_connection(('127.0.0.1', db_util.PORT), timeout=5)
            sockets.append(upstream)
            upstream.setblocking(False)
            # One thread owns both directions. Nonblocking I/O and a short
            # readiness poll let stopped cancel it without a cross-thread
            # close having to wake a 120s recv/send. The I/O idle bound stays120s.
            to_client, to_server, backend = bytearray(), bytearray(), bytearray()
            withheld = False
            progress = time.monotonic()
            while not stopped.is_set():
                if withheld and not to_client:
                    return  # earlier frames drained; COMMIT is never forwarded
                remaining = 120 - (time.monotonic() - progress)
                if remaining <= 0:
                    raise TimeoutError('bootstrap relay I/O idle for120s')
                readers = [] if withheld else [client, upstream]
                writers = ([client] if to_client else [])
                if to_server and not withheld:
                    writers.append(upstream)
                readable, writable, _ = select.select(readers, writers, [], min(.05, remaining))
                if stopped.is_set():
                    return
                for sock in readable:
                    try:
                        data = sock.recv(65536)
                    except BlockingIOError:
                        continue  # readiness race, still inside the same idle deadline
                    if not data:
                        raise RuntimeError('relay endpoint closed before observed COMMIT')
                    progress = time.monotonic()
                    if sock is client:
                        to_server.extend(data)
                    else:
                        backend.extend(data)
                while not withheld and len(backend) >= 5:
                    length = int.from_bytes(backend[1:5], 'big')
                    if length < 4 or length > 64 * 1024 * 1024:
                        raise RuntimeError('invalid backend frame length')
                    if len(backend) < length + 1:
                        break
                    frame = bytes(backend[:length + 1])
                    del backend[:length + 1]
                    if frame[:1] == b'C' and frame[5:] == b'COMMIT\0':
                        committed.set()
                        withheld = True
                        break
                    to_client.extend(frame)
                for sock in writable:
                    if sock is upstream and withheld:
                        continue
                    data = to_client if sock is client else to_server
                    try:
                        sent = sock.send(data)
                    except BlockingIOError:
                        continue
                    if not sent:
                        raise RuntimeError('relay endpoint closed while forwarding')
                    del data[:sent]
                    progress = time.monotonic()
        except Exception as exc:
            if not stopped.is_set():
                errors.append(repr(exc))
        finally:
            close_all()

    try:
        listener = socket.socket()
        sockets.append(listener)
        listener.bind(('127.0.0.1', 0))
        listener.listen(1)
        listener.settimeout(5)
        thread = threading.Thread(target=serve, name='owned-bootstrap-commit-relay')
        thread.start()
        yield listener.getsockname()[1], committed, errors
    finally:
        close_all()
        if thread is not None and thread.ident is not None:
            thread.join(12)
            if thread.is_alive():
                raise AssertionError('owned bootstrap relay did not reap')


class BootstrapBoundary(unittest.TestCase):
    def setUp(self):
        self.addCleanup(db_util.stop_db)
        self.paths = sorted((ROOT / 'db/migrations').glob('*.sql'))
        with mock.patch.object(db_util, 'MIGRATIONS', self.paths[:45]):
            db_util.start_db()
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.bridge = bootstrap.capture(self.paths, ledger_mode='placeholder').bridge

    def execute_bridge(self, conn=None):
        conn = conn or self.conn
        output = []
        notices = []
        def notice(diag):
            if (diag.message_primary or '').startswith('BOOTSTRAP_CHECKED:'):
                notices.append(diag.message_primary)
        conn.add_notice_handler(notice)
        try:
            with conn.cursor() as cur:
                cur.execute(self.bridge.source.decode('UTF8'), prepare=False)
                while True:
                    if cur.description:
                        output.extend(row[0] for row in cur.fetchall())
                    if not cur.nextset():
                        break
        finally:
            conn.remove_notice_handler(notice)
            for record in notices:
                print(record, flush=True)  # explicitly checked_not_committed
        return self.bridge.committed_receipt('\n'.join(output))

    def snapshot(self):
        return (
            self.conn.execute('SELECT version,file_sha256,applied_at FROM spine.schema_migrations ORDER BY version').fetchall(),
            self.conn.execute("SELECT t.oid,t.tgenabled FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname NOT LIKE 'pg\\_%' AND n.nspname<>'information_schema' ORDER BY t.oid").fetchall(),
            self.conn.execute("SELECT p.oid,p.proowner,p.prosecdef,p.proconfig,p.proacl::text,p.prosrc FROM pg_proc p WHERE p.oid IN('spine.harden_graph_ri()'::regprocedure,'spine.harden_graph_ri_on_ddl()'::regprocedure) ORDER BY p.oid").fetchall())

    def pending_ids(self):
        return {row[0] for row in self.conn.execute(
            "SELECT t.oid FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid "
            "JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='spine' "
            "AND t.tgisinternal AND t.tgenabled<>'A' AND EXISTS(SELECT 1 FROM pg_attribute a "
            "WHERE a.attrelid=c.oid AND a.attname='tenant_id' AND NOT a.attisdropped)").fetchall()}

    def test_actual_bridge_commits_only_qualified_targets_and_old_ledger_stays_exact(self):
        before = self.snapshot()
        pending = self.pending_ids()
        self.assertGreater(len(pending), 0)
        receipt = self.execute_bridge()
        self.assertEqual(receipt['targets'], len(pending))
        self.assertEqual(receipt['database'], 'postgres')
        self.assertEqual(receipt['replication_role'], 'origin')
        self.assertEqual(self.snapshot()[0], before[0])
        self.assertEqual(self.snapshot()[2], before[2])
        self.assertEqual(self.snapshot()[1], [(oid, 'A' if oid in pending else state)
                                              for oid, state in before[1]])
        print('BOOTSTRAP_ACTUAL_BOUNDARY', receipt, flush=True)

    def test_apply_database_and_release_path_restore_caller_settings(self):
        # A second DB in this SAME owned container, cloned from its own
        # closed prefix template. No production/foreign endpoint or fallback.
        with mock.patch.object(db_util, 'MIGRATIONS', self.paths[:45]):
            template = db_util._template(db_util._digest())
        with db_util._admin() as admin:
            admin.execute(f'CREATE DATABASE spine TEMPLATE "{template}"')
        self.addCleanup(self.drop_spine)
        conn = psycopg.connect(db_util.DSN.rsplit('/', 1)[0] + '/spine', autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SET search_path=public; SET TimeZone='Asia/Kolkata'")
        before = conn.execute("SELECT current_setting('search_path'),current_setting('TimeZone')").fetchone()
        receipt = self.execute_bridge(conn)
        self.assertEqual(receipt['database'], 'spine')
        self.assertEqual(conn.execute("SELECT current_setting('search_path'),current_setting('TimeZone')").fetchone(), before)

    def drop_spine(self):
        with db_util._admin() as admin:
            admin.execute('DROP DATABASE IF EXISTS spine WITH (FORCE)')

    def test_replica_posture_refuses_without_normalizing_or_writing(self):
        self.conn.execute('SET session_replication_role=replica')
        before = self.snapshot()
        with self.assertRaisesRegex(psycopg.Error, 'bootstrap_requires_origin_posture'):
            self.execute_bridge()
        self.conn.execute('ROLLBACK')
        self.assertEqual(self.conn.execute('SHOW session_replication_role').fetchone()[0], 'replica')
        self.assertEqual(self.snapshot(), before)
        with self.assertRaisesRegex(psycopg.Error, 'bootstrap_pre0047_requires_origin'):
            self.conn.execute(bootstrap.PRE47.decode('UTF8'), prepare=False)
        self.conn.execute('ROLLBACK')
        self.assertEqual(self.snapshot(), before)

    def test_actual_lesser_executor_refuses_and_internal_state_is_unchanged(self):
        self.assert_prefix_reader_posture()
        before = self.snapshot()
        self.conn.execute('SET ROLE spine_routing_reader')
        self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0], 'spine_routing_reader')
        with self.assertRaisesRegex(psycopg.Error, 'bootstrap_requires_actual_superuser_executor'):
            self.execute_bridge()
        self.conn.execute('ROLLBACK; RESET ROLE')
        self.assertEqual(self.snapshot(), before)

    def test_changed_callback_refuses_before_any_bridge_delta(self):
        self.conn.execute('ALTER FUNCTION spine.harden_graph_ri() SET search_path=public')
        before = self.snapshot()
        with self.assertRaisesRegex(psycopg.Error, 'bootstrap_original_callback_differs'):
            self.execute_bridge()
        self.conn.execute('ROLLBACK')
        self.assertEqual(self.snapshot(), before)

    def test_changed_owner_refuses_with_no_additional_delta(self):
        self.assert_prefix_reader_posture()
        self.conn.execute('ALTER FUNCTION spine.harden_graph_ri() OWNER TO spine_routing_reader')
        before = self.snapshot()
        with self.assertRaisesRegex(psycopg.Error, 'bootstrap_original_callback_differs'):
            self.execute_bridge()
        self.conn.execute('ROLLBACK')
        self.assertEqual(self.snapshot(), before)

    def assert_prefix_reader_posture(self):
        #0031 creates this role in the owned45-prefix fixture;0116's spine_app
        # does not exist here. No foreign role, new grant or fixture role is used.
        self.assertEqual(self.conn.execute(
            "SELECT rolname,rolsuper,rolbypassrls,rolcanlogin,rolcreatedb,rolcreaterole,"
            "rolreplication,pg_catalog.pg_has_role(session_user,oid,'MEMBER') "
            "FROM pg_catalog.pg_roles WHERE rolname='spine_routing_reader'").fetchone(),
            ('spine_routing_reader', False, False, False, False, False, False, True))

    def test_disabled_event_refuses_with_no_additional_delta(self):
        self.conn.execute('ALTER EVENT TRIGGER graph_ri_stays_always DISABLE')
        before = self.snapshot()
        with self.assertRaisesRegex(psycopg.Error, 'bootstrap_event_identity_differs'):
            self.execute_bridge()
        self.conn.execute('ROLLBACK')
        self.assertEqual(self.snapshot(), before)

    def test_non_origin_only_internal_trigger_state_is_not_normalized(self):
        row = self.conn.execute("SELECT t.tgname FROM pg_trigger t WHERE "
            "t.tgrelid='spine.work_orders'::regclass AND t.tgisinternal LIMIT 1").fetchone()
        self.assertIsNotNone(row)
        from psycopg import sql
        self.conn.execute(sql.SQL('ALTER TABLE spine.work_orders DISABLE TRIGGER {}').format(sql.Identifier(row[0])))
        before = self.snapshot()
        with self.assertRaisesRegex(psycopg.Error, 'bootstrap_unexpected_pending_state'):
            self.execute_bridge()
        self.conn.execute('ROLLBACK')
        self.assertEqual(self.snapshot(), before)

    def test_old_ledger_content_guard_detects_a_changed_prior_timestamp(self):
        receipt = self.execute_bridge()
        self.conn.execute(self.paths[45].read_text(), prepare=False)
        self.conn.execute(bootstrap.ledger_guard(receipt['prior45_sha']).decode(), prepare=False)
        self.conn.execute("UPDATE spine.schema_migrations SET applied_at=applied_at+interval '1 second' WHERE version='0001'")
        with self.assertRaisesRegex(psycopg.Error, 'bootstrap_prior45_changed_across0046'):
            self.conn.execute(bootstrap.ledger_guard(receipt['prior45_sha']).decode(), prepare=False)

    def test_nonzero_broader_pre0047_backlog_refuses_without_repair(self):
        """0046's spine-only callback must not silently widen the closed bridge.

        Ordinary DDL in intake_meta naturally leaves two child RI triggers O;
        no replica posture, event disabling or replacement helper is needed.
        The read-only pre0047 guard must refuse that actual broader backlog.
        """
        original45 = self.snapshot()[0]
        receipt = self.execute_bridge()
        self.conn.execute(self.paths[45].read_text(), prepare=False)
        self.conn.execute(bootstrap.ledger_guard(receipt['prior45_sha']).decode(), prepare=False)
        self.assertEqual(self.snapshot()[0][:-1], original45)
        self.assertEqual(self.snapshot()[0][-1][0], '0046')
        self.assertEqual(self.pending_ids(), set(), 'spine must already be drained')
        self.conn.execute(
            'CREATE TABLE intake_meta.w9084_pre47_notes ('
            'tenant_id uuid NOT NULL,card_id uuid NOT NULL, '
            'CONSTRAINT w9084_pre47_card_fk FOREIGN KEY(tenant_id,card_id) '
            'REFERENCES spine.cards(tenant_id,card_id))')
        pending_sql = (
            "SELECT t.oid,n.nspname,c.relname,t.tgenabled FROM pg_catalog.pg_trigger t "
            "JOIN pg_catalog.pg_class c ON c.oid=t.tgrelid "
            "JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace "
            "WHERE n.nspname NOT LIKE 'pg\\_%' AND n.nspname<>'information_schema' "
            "AND t.tgisinternal AND t.tgenabled<>'A' AND EXISTS(SELECT 1 "
            "FROM pg_catalog.pg_attribute a WHERE a.attrelid=c.oid "
            "AND a.attname='tenant_id' AND NOT a.attisdropped) ORDER BY t.oid")
        pending = self.conn.execute(pending_sql).fetchall()
        self.assertEqual(len(pending), 2, 'broader refusal must be nonvacuous')
        self.assertEqual({row[1:] for row in pending},
                         {('intake_meta', 'w9084_pre47_notes', 'O')})
        self.assertEqual(self.pending_ids(), set())
        before = self.snapshot()
        with self.assertRaisesRegex(psycopg.Error, 'bootstrap_pre0047_pending_unproved') as caught:
            self.conn.execute(bootstrap.PRE47.decode('UTF8'), prepare=False)
        self.assertEqual(caught.exception.sqlstate, 'P0001')
        self.conn.execute('ROLLBACK')
        self.assertEqual(self.snapshot(), before,
                         'refusal must preserve ledger, functions and all trigger states')
        self.assertEqual(self.conn.execute(pending_sql).fetchall(), pending)

    def test_server_committed_but_real_COMMIT_reply_is_withheld(self):
        before = self.snapshot()
        pending = self.pending_ids()
        first = self.conn.info.backend_pid
        self.conn.close()  # bridge's exclusive-client check stays real
        # #902: the rule counts a closed session until its backend exits.
        # Each bridge below waits for that STATE, read from the database.
        _await_sole_client([first], "the test's first session")
        with _drop_commit_reply() as (port, committed, errors):
            conn = psycopg.connect(f'postgresql://postgres:test@127.0.0.1:{port}/postgres?sslmode=disable&gssencmode=disable',
                                   autocommit=True, connect_timeout=5,
                                   options='-c statement_timeout=120000')
            relay = conn.info.backend_pid  # before its bridge runs
            try:
                with self.assertRaises(psycopg.OperationalError):
                    self.execute_bridge(conn)
            finally:
                conn.close()
            self.assertTrue(committed.wait(5), errors)
        self.assertEqual(errors, [])
        _await_sole_client([relay], "the relay's session")
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        after = self.snapshot()
        self.assertEqual(after[0], before[0])
        self.assertEqual(after[1], [(oid, 'A' if oid in pending else state)
                                    for oid, state in before[1]])
        self.assertEqual(self.execute_bridge()['targets'], 0)
        print('BOOTSTRAP_LOST_ACK_OBSERVED: server COMMIT CommandComplete withheld; fresh zero-target retry', flush=True)

    def test_the_bridge_refuses_a_second_client_on_its_own_database_only(self):
        """#902 leaves the bridge's rule exactly as it is, and keeps it
        witnessed: a second client on the bridge's own database refuses it
        with no delta; a client on ANOTHER database (`template1`) does not
        count, and the bridge then commits every pending target."""
        pending = self.pending_ids()
        self.assertGreater(len(pending), 0)
        before = self.snapshot()
        second = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            second_pid = second.info.backend_pid
            with self.assertRaisesRegex(psycopg.Error, 'bootstrap_requires_exclusive_client'):
                self.execute_bridge()
            self.conn.execute('ROLLBACK')
            self.assertEqual(self.snapshot(), before)
        finally:
            second.close()
        _await_sole_client([second_pid], 'the second client',
                           executor=self.conn.info.backend_pid)
        with db_util._admin() as elsewhere:
            self.assertEqual(elsewhere.execute('SELECT current_database()').fetchone()[0],
                             'template1')
            receipt = self.execute_bridge()
        self.assertEqual(receipt['targets'], len(pending))
        self.assertEqual(receipt['database'], 'postgres')

    #: #902: how long a held session's backend would be kept busy by the
    #: server if nothing ended it: far beyond any test. The witness ends it,
    #: once the wait under test has read that backend present.
    HOLD_S = 3600

    def _lost_ack_with_held(self, which, sent_query=None):
        """Run the lost-ack test with one closed session's backend HELD BY
        THE SERVER: just before that session's end (the first `self.conn`'s
        close, or the relay's shutdown of its upstream socket), a `SELECT
        pg_sleep(HOLD_S)` is put on its own wire, so PostgreSQL keeps the
        backend busy whatever the client does. The backend leaves only when
        this witness ends it from another database, right after the first
        read by the wait that shows it present: a wait that never reads the
        server never gets that release.

        #991: the witness's precondition is held by construction, never by a
        polling loop landing inside a window. Right before the test's wait
        for the held backend to leave, at a moment the test controls, the
        server's own record must show that backend running the hold
        (`_confirm_hold`); a run where it did not proves nothing and fails.
        Then only the reads made BY THE WAIT for that backend count (its
        `_clients_on`; a later wait's reads do not): one of them must have
        seen the backend present, and the last of them, the read the wait
        returned on, must have seen it gone. A wait that does not read the
        server and only sleeps meets the held backend and fails, and so does
        a wait that reads it present once and then only sleeps. For the relay,
        the hold's write must have run under HOLD_WRITE_BOUND_S.
        `sent_query` replaces the hold's text on the wire, only for the
        self-check's own witness. Returns the confirmation."""
        query = f'SELECT pg_catalog.pg_sleep({self.HOLD_S})'
        payload = sent_query or query
        wire = b'Q' + (len(payload) + 5).to_bytes(4, 'big') + payload.encode() + b'\0'
        held = {'tried': False, 'sent': False, 'at': None, 'error': None, 'bound': None}
        confirmed, looked = [], []
        # #991: the relay's upstream is shut by two threads (the relay's own
        # end and the fixture's exit). The hold used to be marked sent before
        # its bytes were written, so the other thread could close the socket
        # in between: the write failed, the failure was swallowed, and the
        # backend left at once. The gate makes the write and every shutdown
        # or close of that socket one at a time, and `sent` means written.
        gate = threading.Lock()

        class SleepyUpstream(socket.socket):
            __slots__ = ()

            def shutdown(self, how):
                with gate:
                    if not held['tried']:
                        held['tried'] = True
                        held['at'] = time.monotonic()
                        try:
                            _write_bounded(self, wire, HOLD_WRITE_BOUND_S)
                        except OSError as exc:  # close_all swallows it: keep its cause
                            held['error'] = repr(exc)
                            raise
                        # the bound the write just ran under, read from the socket itself
                        held['bound'] = socket.socket.gettimeout(self)
                        held['sent'] = True
                    socket.socket.shutdown(self, how)

            def close(self):
                with gate:
                    socket.socket.close(self)
        real_create = socket.create_connection

        def create_connection(address, *args, **kwargs):
            sock = real_create(address, *args, **kwargs)
            if which == 'relay' and address[1] == db_util.PORT:  # the relay's upstream
                sock.__class__ = SleepyUpstream
            return sock
        first = self.conn
        real_close = psycopg.Connection.close

        def close(conn):
            if which == 'first' and conn is first and not held['tried'] and not conn.closed:
                held['tried'] = True
                held['at'] = time.monotonic()
                conn.pgconn.send_query(payload.encode())
                held['sent'] = True
            return real_close(conn)
        module = sys.modules[__name__]
        real_wait = module._await_sole_client
        real_read = module._clients_on
        present, waiting = [], []

        def observed_read(*args, **kwargs):
            clients = real_read(*args, **kwargs)
            if waiting:  # a read by the wait for the confirmed backend
                present.append(bool(set(confirmed) & set(clients)))
                if present == [True]:  # the first: now the hold may end
                    _end_backends(confirmed)
            return clients

        def confirmed_wait(pids, what, executor=None):
            if not (held['sent'] and not looked):
                return real_wait(pids, what, executor)
            looked.append(sorted(pids))  # one confirmation, at the first wait after the hold
            confirmed.extend(self._confirm_hold(pids, query, held['at'], which))
            waiting.append(True)
            try:
                return real_wait(pids, what, executor)
            finally:
                waiting.clear()
        with mock.patch.object(socket, 'create_connection', create_connection), \
                mock.patch.object(psycopg.Connection, 'close', close), \
                mock.patch.object(module, '_await_sole_client', confirmed_wait), \
                mock.patch.object(module, '_clients_on', observed_read):
            try:
                self.test_server_committed_but_real_COMMIT_reply_is_withheld()
            except psycopg.errors.RaiseException as exc:
                self.fail(f'a bridge ran while the held {which} backend was still connected '
                          f'(the server showed it holding: {confirmed}): {exc}')
        self.assertTrue(held['sent'], f'the {which} hold was never put on the wire: {held["error"]}')
        if which == 'relay':
            self.assertEqual(held['bound'], HOLD_WRITE_BOUND_S,
                             'the relay hold was written under a socket timeout of '
                             f'{held["bound"]!r}, not HOLD_WRITE_BOUND_S: a peer that stops '
                             'reading would block the write with no end')
        self.assertTrue(confirmed,
                        f'the server never showed the held {which} backend running the hold '
                        'before the wait for it to leave: the hold proved nothing')
        self.assertTrue(any(present),
                        f'the wait never read the held {which} backend {confirmed} present after the '
                        'server showed it holding: it did not wait for that backend to leave')
        self.assertFalse(present[-1],
                         f'the wait returned on a read that still showed the held {which} backend '
                         f'{confirmed} present: it did not wait for that backend to leave')
        return confirmed

    def _confirm_hold(self, pids, query, sent_at, which):
        """#991: the read the witness rests on, made by the test right before
        its wait for `pids` to leave, from the server's own record: which of
        `pids` is active running the hold `query`. A poll for a state to
        BECOME true (the hold's bytes may still be on their way), never for a
        moment to be caught: once running, the hold keeps that backend until
        the witness ends it. Returns the pids running it, or [] when every
        one of `pids` left first: the server never ran the hold, and the
        caller's self-check fails (it proved nothing)."""
        datname = db_util.DSN.rsplit('/', 1)[1]
        deadline = sent_at + BACKEND_EXIT_BOUND_S
        with db_util._admin() as watch:
            while True:
                rows = watch.execute(
                    "SELECT pid, state, query FROM pg_catalog.pg_stat_activity "
                    "WHERE datname = %s AND backend_type = 'client backend' "
                    "AND pid = ANY(%s)", (datname, list(pids))).fetchall()
                looked = time.monotonic()
                running = sorted(pid for pid, state, text in rows
                                 if state == 'active' and text == query)
                if running:
                    return running
                if not rows:
                    return []
                if looked >= deadline:
                    raise RunnerTooSlow(
                        f'RunnerTooSlow: the held {which} backend {sorted(pids)} was still '
                        f'connected and not running the hold {BACKEND_EXIT_BOUND_S}s after '
                        f'it was sent: {rows}')

    def test_the_retry_waits_for_the_relay_backend_the_server_holds(self):
        """#902, the retry's wait (the relay's session, line ~420). The
        server keeps the relay's backend, whatever the client does, until
        the wait has read it present. A retry that comes before that backend
        has left meets it, and the bridge refuses; so does one whose wait
        does not read the server and only sleeps, and the witness fails
        (#991). Either way speed does not pass it."""
        self._lost_ack_with_held('relay')

    def test_the_relay_bridge_waits_for_the_first_session_the_server_holds(self):
        """#902, the first wait (the test's own first session, before the
        relay's bridge). The same: the server keeps that backend until the
        wait has read it present, so a relay bridge that comes before it has
        left, after a wait that only sleeps included, meets it and is
        refused, and the witness fails (#991)."""
        self._lost_ack_with_held('first')

    def test_a_hold_the_server_never_ran_proves_nothing(self):
        """#991, the self-check's own witness: the relay's session ends with
        a query on its wire that does not hold the backend, as when the hold
        never reached the server. The run must fail saying it proved nothing,
        never pass empty."""
        with self.assertRaisesRegex(AssertionError, 'the hold proved nothing'):
            self._lost_ack_with_held('relay', sent_query='SELECT 1')


class HoldWrite(unittest.TestCase):
    def test_a_hold_write_to_a_peer_that_stops_reading_ends_within_its_bound(self):
        """#991: the hold's write runs under the relay's gate, so a write
        with no end would hold the gate and the job until the runner's
        limit. A peer that never reads, with its send queue filled first:
        the bounded write must raise TimeoutError within its bound."""
        a, b = socket.socketpair()
        self.addCleanup(b.close)
        self.addCleanup(a.close)
        a.setblocking(False)
        try:
            while True:
                a.send(b'\0' * 65536)
        except BlockingIOError:
            pass  # the send queue is full and b never reads
        outcome = []

        def write():
            started = time.monotonic()
            try:
                _write_bounded(a, b'\0' * 65536, 0.2)
                outcome.append(('returned', time.monotonic() - started))
            except TimeoutError:
                outcome.append(('timeout', time.monotonic() - started))
        writer = threading.Thread(target=write, daemon=True)
        writer.start()
        writer.join(5)
        self.assertFalse(writer.is_alive(), 'the bounded write did not end within 5 s')
        self.assertEqual(outcome[0][0], 'timeout', outcome)

    def test_the_hold_write_bound_is_a_finite_number_of_seconds_inside_the_wait_bound(self):
        """#991: the bound itself. The relay witness compares the socket's
        timeout during the hold's write to HOLD_WRITE_BOUND_S, so a bound of
        None would pass it. It must be a finite number of seconds above zero,
        and below BACKEND_EXIT_BOUND_S, the time the confirmation has from
        the moment taken just before the write."""
        self.assertIn(type(HOLD_WRITE_BOUND_S), (int, float), repr(HOLD_WRITE_BOUND_S))
        self.assertTrue(0 < HOLD_WRITE_BOUND_S < BACKEND_EXIT_BOUND_S, repr(HOLD_WRITE_BOUND_S))


# #991: the waits the relay witness must refuse. Each reads the database only
# while the relay witness it is given to runs, on the database that witness's
# own setUp builds (`start_db`), never on one another class left.

def _until_gone(pids, what):
    """A read the witness does not observe: poll the server's own record
    until `pids` have left the test's database."""
    datname = db_util.DSN.rsplit('/', 1)[1]
    deadline = time.monotonic() + BACKEND_EXIT_BOUND_S
    with db_util._admin() as watch:
        while watch.execute(
                "SELECT count(*) FROM pg_catalog.pg_stat_activity "
                "WHERE datname = %s AND pid = ANY(%s)",
                (datname, list(pids))).fetchone()[0]:
            if time.monotonic() >= deadline:
                raise RunnerTooSlow(
                    f'RunnerTooSlow: {what} (backend {sorted(pids)}) was still '
                    f'connected after {BACKEND_EXIT_BOUND_S}s')


def _a_wait_the_witness_does_not_see(real_wait):
    """Ends the hold itself, waits for `pids` to leave through `_until_gone`,
    then returns through the real wait, whose reads see them gone."""
    def wait(pids, what, executor=None):
        _end_backends(pids)
        _until_gone(pids, what)
        return real_wait(pids, what, executor)
    return wait


def _a_wait_that_saw_another_client(real_wait, saw):
    """Ends `pids` and lets them leave unseen, then reads through `_clients_on` while a
    client of its own is connected (recording in `saw` whether the read
    showed it), lets that client leave unseen, and returns through the real
    wait."""
    datname = db_util.DSN.rsplit('/', 1)[1]

    def wait(pids, what, executor=None):
        _end_backends(pids)
        _until_gone(pids, what)
        other = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            with db_util._admin() as watch:
                saw.append(other.info.backend_pid in _clients_on(watch, datname))
        finally:
            other_pid = other.info.backend_pid
            other.close()
        _until_gone([other_pid], 'the wait\'s own other client')
        return real_wait(pids, what, executor)
    return wait


class TheRelayWitnessFails(unittest.TestCase):
    """#991: witnesses of the held relay witness, each run with one part
    of it made to do what the witness exists to refuse."""

    def _run_relay_witness(self, **patches):
        result = unittest.TestResult()
        with mock.patch.multiple(sys.modules[__name__], **patches):
            unittest.TestSuite([BootstrapBoundary(
                'test_the_retry_waits_for_the_relay_backend_the_server_holds')]).run(result)
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), 1, result.failures)
        return result.failures[0][1]

    def test_a_hold_written_with_no_bound(self):
        """The hold's write made with no timeout on the socket, as a call
        site put back to a blocking `sendall` would make it: the relay
        witness must fail it, naming the bound."""
        def a_write_with_no_bound(sock, data, timeout):
            socket.socket.settimeout(sock, None)
            socket.socket.sendall(sock, data)
        self.assertIn('not HOLD_WRITE_BOUND_S',
                      self._run_relay_witness(_write_bounded=a_write_with_no_bound))

    def test_a_wait_whose_reads_never_saw_the_held_backend(self):
        """This wait waits for the held backend to leave through a read of
        its own, which the witness does not observe, and only then makes the
        reads the witness observes (the real wait's, which see the backend
        gone). The relay witness must fail it for that reason: none of the
        reads the wait made through `_clients_on` saw the held backend
        present. Weakening that assertion to "the wait made a read" would
        pass this wait. Its unseen read ends on the server's own record,
        never on a sleep, so it ends when the backend it ended has left, at any speed
        of the runner inside BACKEND_EXIT_BOUND_S."""
        wait = _a_wait_the_witness_does_not_see(sys.modules[__name__]._await_sole_client)
        self.assertIn('the wait never read the held relay backend',
                      self._run_relay_witness(_await_sole_client=wait))

    def test_a_wait_that_read_another_client_present_not_the_held_backend(self):
        """Present means the held backend, never any client: a wait whose
        only read that showed a client showed one of its own, after the held
        backend had left. The relay witness must fail it: no read of the
        wait saw the held backend."""
        saw = []
        wait = _a_wait_that_saw_another_client(sys.modules[__name__]._await_sole_client, saw)
        self.assertIn('the wait never read the held relay backend',
                      self._run_relay_witness(_await_sole_client=wait))
        self.assertTrue(saw and all(saw), f'the read never saw the other client: {saw}')
