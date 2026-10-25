"""Prospective actual-runtime shutdown witnesses. ALL UNRUN.

Uses the fixed CommandRuntime/_OwnedMaintenance contract, explicit fictional
genesis and real PostgreSQL/SQLite work. No startup/profile/lifespan dependency.
Thread barriers and injected before-effect close failure are not physical crash
evidence. Unknown participant reaping stops the runner; it never closes beneath
a potentially live participant.
"""
import threading
import time
import unittest

import psycopg
from packages.spine.tests import db_util
from packages.spine.tests import test_command_installation as _installation_tests
from packages.spine.triage import command_runtime as runtime
from packages.spine.triage import command_retained_fixture as retained_fixture
from packages.spine.triage import commands as tc
from packages.spine.triage.command_installation_fixture import genesis


# Existing PS-129 fixture controls, not acceptance or operating-system bounds.
WAIT = 2
CLOSE_WAIT = 0.02


class _UnknownReap(KeyboardInterrupt):
    """STOP, retaining the fixture; no signal, forced close or retry."""
    def __init__(self, fixture, failures):
        super().__init__('UNKNOWN_REAP: stop qualification; ownership unresolved')
        self.fixture = fixture
        self.failures = tuple(failures)
        self.primary = None


class _FixtureCleanupFailure(AssertionError):
    def __init__(self, failures):
        super().__init__('Fixture cleanup failed; original failures retained')
        self.failures = tuple(failures)
        self.primary = None


class _FixtureGuard:
    """Register before mutation; reap before restoration or resource closure."""
    def __init__(self):
        self.releases = []
        self.threads = []
        self.restorers = []
        self.resources = []

    def __enter__(self):
        return self

    def __exit__(self, kind, primary, traceback):
        if isinstance(primary, _UnknownReap):
            return False  # no second reap, restoration or close after STOP
        try:
            self.finish()
        except (_UnknownReap, _FixtureCleanupFailure) as failure:
            failure.primary = primary
            raise failure from primary
        return False

    def own(self, close):
        self.resources.append(close)

    def release_on_exit(self, event):
        self.releases.append(event)

    def replace(self, obj, name, value):
        own_attribute = name in vars(obj)
        original = vars(obj).get(name)
        def restore():
            if own_attribute:
                setattr(obj, name, original)
            elif name in vars(obj):
                delattr(obj, name)
        self.restorers.append(restore)
        setattr(obj, name, value)

    def start(self, target):
        participant = threading.Thread(target=target, daemon=False)
        self.threads.append(participant)
        participant.start()
        return participant

    def reap(self):
        failures = []
        for participant in self.threads:
            try:
                if participant.ident is not None:
                    participant.join(WAIT)
                if participant.is_alive():
                    failures.append(('still_alive', participant))
            except BaseException as failure:
                failures.append(('join_failed', failure))
        if failures:
            raise _UnknownReap(self, failures)

    def finish(self):
        failures = []
        for event in self.releases:
            try:
                event.set()
            except BaseException as failure:
                failures.append(('release', failure))
        # Any unknown reap stops BEFORE restoring faults or closing resources.
        try:
            self.reap()
        except _UnknownReap as stop:
            stop.failures = tuple(failures) + stop.failures
            raise
        for action in reversed(self.restorers):
            try:
                action()
            except BaseException as failure:
                failures.append(('restore', failure))
        for action in reversed(self.resources):
            try:
                action()
            except BaseException as failure:
                failures.append(('resource_close', failure))
        if failures:
            raise _FixtureCleanupFailure(failures)


class _ObservedSerial:
    """A failed real try-acquire proves contention; timed acquire stays real."""
    def __init__(self, actual, waiter, observed):
        self.actual = actual
        self.waiter = waiter
        self.observed = observed

    def acquire(self, *, timeout):
        if threading.current_thread() is self.waiter():
            deadline = time.monotonic() + timeout
            if self.actual.acquire(blocking=False):
                self.actual.release()
                raise AssertionError('waiter did not encounter the held mutex')
            self.observed(timeout)
            return self.actual.acquire(timeout=max(0, deadline-time.monotonic()))
        return self.actual.acquire(timeout=timeout)

    def release(self):
        self.actual.release()


class _RefuseClose:
    """Delegate real SQLite operations, refuse close before any close effect."""
    def __init__(self, actual, failure):
        self.actual = actual
        self.failure = failure
        self.attempts = 0

    def __getattr__(self, name):
        return getattr(self.actual, name)

    def close(self):
        self.attempts += 1
        raise self.failure


class CommandRuntimeShutdownPostgresTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Main's suite law (test_suite_integrity): the class builds its own database.
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
    tearDownClass = classmethod(
        _installation_tests.DurableInstallationPostgresTest.tearDownClass.__func__)
    setUp = _installation_tests.DurableInstallationPostgresTest.setUp

    def owner(self, fixture):
        installation = genesis(self.conn, declaration=self.declaration,
            key_path=self.key_path, retained_path=self.retained_path)
        # Registered before runtime construction, observations or assertions.
        fixture.own(installation.close)
        return runtime.CommandRuntime(installation, 'worker')

    def connection(self, fixture):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        fixture.own(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (self.tenant,))
        return conn

    def test_admitted_still_budgeted_waiter_drains_after_shutdown(self):
        with _FixtureGuard() as fixture:
            owner = self.owner(fixture)
            connections = {name: self.connection(fixture) for name in ('A', 'B')}
            release_a = threading.Event(); release_b = threading.Event()
            fixture.release_on_exit(release_a); fixture.release_on_exit(release_b)
            entered_a = threading.Event(); waiting_b = threading.Event()
            completed_b = threading.Event(); finished_a = threading.Event()
            records = {name: {} for name in ('A', 'B')}
            participants = {}; calls = []; close_calls = []
            real_visit = tc.CommandMaintenance.visit
            real_close = owner.installation.close

            def observe_close():
                close_calls.append(threading.current_thread())
                return real_close()

            def visit(maintenance, conn, *, tenant_id, budget, progress):
                name = next(n for n, connection in connections.items() if conn is connection)
                record = records[name]
                record['inner_budget'] = budget
                record['inner_remaining'] = budget.remaining_ms()
                calls.append(name)
                if name == 'A':
                    entered_a.set()
                    if not release_a.wait(WAIT):
                        raise AssertionError('first visit was not released')
                # Never fabricate success: both arms call the actual visitor.
                result = real_visit(maintenance, conn, tenant_id=tenant_id,
                                    budget=budget, progress=progress)
                record['actual_result'] = result
                record['after_actual_remaining'] = budget.remaining_ms()
                if name == 'B':
                    completed_b.set()
                    if not release_b.wait(WAIT):
                        raise AssertionError('second visit was not released')
                return result

            def blocked(timeout):
                record = records['B']
                record['serial_timeout'] = timeout
                record['waiting_remaining'] = record['budget'].remaining_ms()
                with owner._condition:
                    record['active_when_contended'] = owner._active
                    record['state_when_contended'] = owner._state
                waiting_b.set()

            serial = _ObservedSerial(owner.maintenance._serial,
                                     lambda: participants.get('B'), blocked)
            fixture.replace(owner.maintenance, '_serial', serial)
            fixture.replace(tc.CommandMaintenance, 'visit', visit)
            fixture.replace(owner.installation, 'close', observe_close)

            def run(name):
                record = records[name]; conn = connections[name]
                budget = tc.Budget.start()
                record['budget'] = budget; record['original_end'] = budget.end
                try:
                    record['returned'] = owner.maintenance.visit(
                        conn, tenant_id=self.tenant, budget=budget,
                        progress=tc.MaintenanceProgress())
                except BaseException as failure:
                    record['failure'] = failure
                finally:
                    try:
                        record['transaction_after'] = conn.info.transaction_status
                    except BaseException as failure:
                        record['inspection_failure'] = failure
                    finally:
                        if name == 'A':
                            finished_a.set()

            participants['A'] = fixture.start(lambda: run('A'))
            self.assertTrue(entered_a.wait(WAIT))
            # The holder is in the actual owned visit while holding its mutex.
            participants['B'] = threading.Thread(target=lambda: run('B'), daemon=False)
            fixture.threads.append(participants['B'])  # before start can fail
            participants['B'].start()
            self.assertTrue(waiting_b.wait(WAIT))
            self.assertEqual(records['B']['active_when_contended'], 2)
            self.assertEqual(records['B']['state_when_contended'], 'open')
            self.assertGreater(records['B']['waiting_remaining'], 0)
            self.assertGreater(records['B']['serial_timeout'], 0)
            self.assertEqual(calls, ['A'])
            self.assertFalse(owner.close(
                budget=tc.Budget(time.monotonic()+CLOSE_WAIT)))
            self.assertEqual(owner.state, 'closing')
            self.assertEqual(close_calls, [])
            self.assertIsNotNone(owner.installation._db)
            self.assertIsNotNone(owner.installation.retained._db)
            with self.assertRaises(tc.ServiceUnavailable):
                owner.maintenance.visit(None, tenant_id=self.tenant,
                    budget=tc.Budget.start(), progress=tc.MaintenanceProgress())
            self.assertEqual(calls, ['A'])
            release_a.set()
            if not completed_b.wait(WAIT):
                raise AssertionError('required still-budgeted real B visit did not complete') \
                    from records['B'].get('failure')
            self.assertTrue(finished_a.wait(WAIT))
            self.assertEqual(calls, ['A', 'B'])
            self.assertIs(records['B']['inner_budget'], records['B']['budget'])
            self.assertEqual(records['B']['budget'].end, records['B']['original_end'])
            self.assertGreater(records['B']['inner_remaining'], 0)
            self.assertGreater(records['B']['after_actual_remaining'], 0)
            with owner._condition:
                self.assertEqual(owner._active, 1)
            self.assertEqual(close_calls, [])
            self.assertIsNotNone(owner.installation._db)
            release_b.set(); fixture.reap()
            for record in records.values():
                self.assertNotIn('failure', record)
                self.assertNotIn('inspection_failure', record)
                self.assertEqual(record['returned'], record['actual_result'])
                self.assertEqual(record['transaction_after'],
                                 psycopg.pq.TransactionStatus.IDLE)
            self.assertEqual(close_calls, [participants['B']])
            self.assertEqual(owner.state, 'closed')
            self.assertIsNone(owner.installation._db)
            self.assertIsNone(owner.installation.retained)

    def test_last_owned_operation_preserves_deferred_close_failure(self):
        with _FixtureGuard() as fixture:
            owner = self.owner(fixture); conn = self.connection(fixture)
            retained = owner.installation.retained; raw = retained._db
            close_failure = RuntimeError('controlled before-effect SQLite close failure')
            primary = RuntimeError('controlled operation failure after actual maintenance')
            proxy = _RefuseClose(raw, close_failure)
            # Guard already owns the real installation close. Restoration of
            # this field is registered before mutation and precedes that close.
            # No extra raw-close callback retries an uncertain native close.
            fixture.replace(retained, '_db', proxy)
            release = threading.Event(); completed = threading.Event()
            fixture.release_on_exit(release)
            record = {}; close_errors = []; close_calls = []
            real_visit = tc.CommandMaintenance.visit
            real_close = owner.installation.close
            def observe_close():
                close_calls.append(threading.current_thread())
                try:
                    return real_close()
                except BaseException as failure:
                    close_errors.append(failure)
                    raise
            def visit(maintenance, connection, *, tenant_id, budget, progress):
                record['actual_result'] = real_visit(maintenance, connection,
                    tenant_id=tenant_id, budget=budget, progress=progress)
                record['transaction_after_actual'] = connection.info.transaction_status
                record['remaining_after_actual'] = budget.remaining_ms()
                completed.set()
                if not release.wait(WAIT):
                    raise AssertionError('owned operation was not released')
                record['primary'] = primary
                raise primary
            fixture.replace(owner.installation, 'close', observe_close)
            fixture.replace(tc.CommandMaintenance, 'visit', visit)
            def operation():
                try:
                    owner.maintenance.visit(conn, tenant_id=self.tenant,
                        budget=tc.Budget.start(), progress=tc.MaintenanceProgress())
                except BaseException as failure:
                    record['raised'] = failure
            participant = fixture.start(operation)
            self.assertTrue(completed.wait(WAIT))
            self.assertEqual(close_calls, [])
            self.assertEqual(proxy.attempts, 0)
            self.assertFalse(owner.close(
                budget=tc.Budget(time.monotonic()+CLOSE_WAIT)))
            self.assertEqual(owner.state, 'closing')
            self.assertEqual(close_calls, [])
            self.assertIsNotNone(owner.installation._db)
            self.assertIs(retained._db, proxy)
            release.set(); fixture.reap()
            self.assertFalse(participant.is_alive())
            self.assertIs(record['primary'], primary)
            self.assertIsInstance(record['raised'], runtime.ShutdownUnavailable)
            self.assertIs(record['raised'].__context__, primary)
            self.assertEqual(record['transaction_after_actual'],
                             psycopg.pq.TransactionStatus.IDLE)
            self.assertGreater(record['remaining_after_actual'], 0)
            self.assertEqual(record['actual_result'],
                             tc.validate_worker_progress(record['actual_result']))
            self.assertEqual(len(close_calls), 1)
            self.assertEqual(close_calls[0], participant)
            self.assertEqual(proxy.attempts, 1)
            self.assertEqual(len(close_errors), 1)
            evidence = retained_fixture._cleanup_evidence(close_errors[0])
            self.assertIsNotNone(evidence)
            self.assertEqual(evidence.scope, 'close')
            self.assertFalse(evidence.cleanup_complete)
            self.assertEqual([label for label, _ in evidence.failures], ['close_retained'])
            child = retained_fixture._cleanup_evidence(evidence.failures[0][1])
            self.assertIsNotNone(child); self.assertIs(child.original, close_failure)
            self.assertEqual(owner.state, 'close_failed')
            self.assertIsNone(owner.installation._db)  # independent key close ran
            self.assertIs(owner.installation.retained, retained)
            self.assertIs(retained._db, proxy)
            probe = raw.cursor(); fixture.own(probe.close)
            probe.execute('SELECT 1')
            self.assertEqual(probe.fetchone(), (1,))
            with self.assertRaises(tc.ServiceUnavailable):
                owner.maintenance.visit(None, tenant_id=self.tenant,
                    budget=tc.Budget.start(), progress=tc.MaintenanceProgress())
            with self.assertRaises(runtime.ShutdownUnavailable):
                owner.close()
            self.assertEqual(len(close_calls), 1)
            self.assertEqual(proxy.attempts, 1)
            self.assertEqual(owner.state, 'close_failed')
            # Independent fixture cleanup follows these assertions; no reset,
            # successful-close claim or production retry is performed.

    def test_fixture_reaps_and_closes_after_primary_and_cleanup_failure(self):
        primary = AssertionError('controlled assertion failure')
        cleanup = RuntimeError('controlled independent cleanup failure')
        entered = threading.Event(); release = threading.Event()
        participant_errors = []
        def fail_cleanup():
            raise cleanup
        with self.assertRaises(_FixtureCleanupFailure) as caught:
            with _FixtureGuard() as fixture:
                owner = self.owner(fixture)
                real_close = owner.installation.close
                fixture.own(fail_cleanup)
                fixture.release_on_exit(release)
                def forbidden_close():
                    raise AssertionError('fault replacement was not restored')
                fixture.replace(owner.installation, 'close', forbidden_close)
                def operation():
                    try:
                        with owner.operation():
                            entered.set()
                            if not release.wait(WAIT):
                                raise AssertionError('fixture participant not released')
                    except BaseException as failure:
                        participant_errors.append(failure)
                participant = fixture.start(operation)
                self.assertTrue(entered.wait(WAIT))
                raise primary
        self.assertIs(caught.exception.primary, primary)
        self.assertEqual(caught.exception.failures, (('resource_close', cleanup),))
        self.assertFalse(participant.is_alive())
        self.assertEqual(participant_errors, [])
        self.assertEqual(owner.installation.close, real_close)
        self.assertIsNone(owner.installation._db)
        self.assertIsNone(owner.installation.retained)
