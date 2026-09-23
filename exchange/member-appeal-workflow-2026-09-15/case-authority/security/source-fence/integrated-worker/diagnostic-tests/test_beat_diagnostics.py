"""Two actual beat/SQL-handler/logger paths, with all other organs forbidden.

Prepared only. The reviewed full-module launcher supplies the local database.
The cursor subclass observes real SQL errors and schedules existing shutdown;
it neither replaces a product callable nor substitutes any database result.
"""
from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, timezone
import json
import logging
import sys
from types import CodeType
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb

import appeal_security_fence as fence
from packages.spine import tenancy, worker

_CONFIG = None
ORGANS = ('understanding', 'lifecycle', 'dispatch', 'last_inch', 'chain',
          'ratified', 'stale', 'page')
PAST = datetime(2026, 1, 1, tzinfo=timezone.utc)
PENDING_MESSAGE = 'FICTIONAL-DIAGNOSTIC-PENDING-MESSAGE'
PENDING_DETAIL = 'FICTIONAL-DIAGNOSTIC-PENDING-DETAIL'
MARK_MESSAGE = 'FICTIONAL-DIAGNOSTIC-MARK-MESSAGE'
MARK_DETAIL = 'FICTIONAL-DIAGNOSTIC-MARK-DETAIL'
WORK_TABLES = ('events', 'event_staging', 'ai_runs', 'impact_snapshots',
               'audiences', 'notices', 'approvals')


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, user, password in ((admin_dsn, 'postgres', 'test'),
            (app_dsn, 'spine_app', 'fictional-integrated-diagnostic')):
        value = urlparse(dsn)
        if (value.scheme != 'postgresql' or value.hostname != '127.0.0.1'
                or value.port != 9852 or value.path != '/postgres' or value.fragment
                or value.username != user or value.password != password
                or parse_qsl(value.query, keep_blank_values=True) != [('connect_timeout', '3')]):
            raise ValueError('Only exact fictional loopback 9852 fixture credentials are admitted.')
    _CONFIG = admin_dsn, app_dsn


class ForbiddenExecution(BaseException):
    """Not swallowed by the product's ordinary Exception handlers."""


def forbidden_seam(*args, **kwargs):
    raise ForbiddenExecution('An inert understanding seam was invoked.')


class Capture(logging.Handler):
    def __init__(self):
        super().__init__()
        self.records, self.messages = [], []
        self.setFormatter(logging.Formatter('%(message)s'))

    def emit(self, record):
        self.records.append(record)
        self.messages.append(self.format(record))


class BeatDiagnosticContracts(unittest.TestCase):
    def setUp(self):
        if _CONFIG is None:
            raise RuntimeError('Use the separately reviewed full-module local DB launcher.')
        self.admin_dsn, self.app_dsn = _CONFIG
        self.original_stop = worker._STOPPING
        self.addCleanup(setattr, worker, '_STOPPING', self.original_stop)
        self.admin = self.connect(self.admin_dsn, 'diagnostic-bootstrap')
        self.control = self.connect(self.app_dsn, 'diagnostic-control')
        self.addCleanup(self.admin.close)
        self.addCleanup(self.control.close)
        self.assertIs(worker.assert_session_tenant, tenancy.assert_session_tenant)
        self.assertIs(worker.enter_source_write, fence.enter_source_write)
        self.assertEqual(self.control.execute('SELECT current_user,rolsuper,rolbypassrls '
            'FROM pg_roles WHERE rolname=current_user').fetchone(), ('spine_app', False, False))
        rows = self.control.execute("SELECT relname,relrowsecurity,relforcerowsecurity,"
            "pg_has_role(current_user,relowner,'MEMBER') FROM pg_class "
            "WHERE oid IN ('spine.cards'::regclass,'spine.tenants'::regclass) ORDER BY relname").fetchall()
        self.assertEqual(rows, [('cards', True, True, False), ('tenants', True, True, False)])
        self.assertEqual(self.control.execute("SELECT current_setting('row_security')").fetchone(), ('on',))
        self.assertEqual(self.control.execute("SELECT count(*) FROM pg_roles WHERE "
            "(rolsuper OR rolbypassrls) AND pg_has_role(current_user,oid,'MEMBER')").fetchone(), (0,))
        self.assertEqual(self.control.execute("SELECT permissive,cmd FROM pg_policies "
            "WHERE schemaname='spine' AND tablename='cards' "
            "AND policyname='diagnostic_pending_refusal'").fetchone(), ('RESTRICTIVE', 'SELECT'))
        self.assertEqual(self.control.execute("SELECT has_function_privilege(current_user,"
            "'spine.diagnostic_pending_fault(uuid,uuid)','EXECUTE')").fetchone(), (True,))

    @staticmethod
    def connect(dsn, name, *, cursor_factory=psycopg.Cursor):
        return psycopg.connect(make_conninfo(dsn, application_name=name,
            options='-c statement_timeout=8000 -c lock_timeout=5000'),
            autocommit=True, cursor_factory=cursor_factory)

    def seed(self, kind):
        number = 9521 if kind == 'pending' else 9522
        self.tenant = '00000000-0000-4000-8000-' + str(number).zfill(12)
        self.card = '00000000-0000-4000-8000-' + str(number + 10).zfill(12)
        other = str(uuid4())
        for tenant, card, slug in ((self.tenant, self.card, 'diagnostic-fictional-' + kind),
                (other, str(uuid4()), 'diagnostic-fictional-other-' + other)):
            with tenancy.tenant_transaction(self.admin, tenant_id=tenant):
                self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic,last_beat_at) '
                    "VALUES(%s,%s,'Fictional diagnostic campus',true,%s)", (tenant, slug, PAST))
                self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)', (tenant,))
                fence.enter_source_write(self.admin, tenant_id=tenant)
                self.admin.execute("INSERT INTO spine.cards(tenant_id,card_id,base) VALUES(%s,%s,'received')",
                                   (tenant, card))
                self.admin.execute('INSERT INTO spine.reports(tenant_id,card_id,source_channel,'
                    'verification_tier,content_text,provenance,intake_priority) '
                    "VALUES(%s,%s,'operator_console','operator','Fictional entrance report',%s,'normal')",
                    (tenant, card, Jsonb({'source': 'fictional diagnostic fixture'})))
        self.control.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self.assertEqual(self.control.execute('SELECT tenant_id::text,card_id::text FROM spine.cards').fetchall(),
                         [(self.tenant, self.card)])
        self.assertEqual(self.control.execute('SELECT count(*) FROM spine.reports').fetchone(), (1,))
        self.assertEqual(self.control.execute('SELECT count(*) FROM spine.tenants WHERE tenant_id=%s',
                                             (other,)).fetchone(), (0,))
        self.assertEqual(self.control.execute('SELECT spine.current_tenant()::text').fetchone(), (self.tenant,))

    def snapshot(self):
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            cards = self.admin.execute('SELECT to_jsonb(c) FROM spine.cards c WHERE tenant_id=%s '
                                      'ORDER BY card_id', (self.tenant,)).fetchall()
            reports = self.admin.execute('SELECT to_jsonb(r) FROM spine.reports r WHERE tenant_id=%s '
                                        'ORDER BY report_id', (self.tenant,)).fetchall()
            counts = tuple(self.admin.execute('SELECT count(*) FROM spine.' + table +
                ' WHERE tenant_id=%s', (self.tenant,)).fetchone()[0] for table in WORK_TABLES)
        return cards, reports, counts

    def stamp(self):
        return self.control.execute('SELECT last_beat_at FROM spine.tenants WHERE tenant_id=%s',
                                    (self.tenant,)).fetchone()[0]

    def observed_connection(self, application_name, *, stop_on_fault):
        errors = []
        class ObservingCursor(psycopg.Cursor):
            def execute(cursor, query, params=None, *, prepare=None, binary=None):
                try:
                    return super().execute(query, params, prepare=prepare, binary=binary)
                except psycopg.Error as exc:
                    # Real result first; no query/result/exception substitution.
                    errors.append((exc, worker._STOPPING))
                    if stop_on_fault:
                        worker._STOPPING = True
                    raise
        conn = self.connect(self.app_dsn, application_name, cursor_factory=ObservingCursor)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self.assertEqual(conn.execute("SELECT current_setting('application_name'),"
            'spine.current_tenant()::text').fetchone(), (application_name, self.tenant))
        self.assertEqual(errors, [])
        return conn, errors

    @contextmanager
    def allowed_calls(self, functions):
        # All other selected product Python calls fail BEFORE their body.
        # This catches recovery, fold/checkpoints, lifecycle, route/draft,
        # dispatch/send/page/stale, prompt/model/provider/HTTP builders and loops.
        allowed = set()
        def add(code):
            allowed.add(code)
            for value in code.co_consts:
                if isinstance(value, CodeType):
                    add(value)
        for function in functions:
            add(function.__code__)
        previous, old_trace = sys.getprofile(), sys.gettrace()
        self.assertIsNone(previous)
        self.assertIsNone(old_trace)
        calls, forbidden = [], []
        def profile(frame, event, arg):
            if event != 'call':
                return
            module = frame.f_globals.get('__name__', '')
            if module.startswith('packages.spine.') or module == 'appeal_security_fence':
                if frame.f_code not in allowed:
                    forbidden.append(module + '.' + frame.f_code.co_name)
                    raise ForbiddenExecution('Unadmitted product entry: ' + forbidden[-1])
                calls.append(frame.f_code.co_name)
        sys.setprofile(profile)
        try:
            yield calls
            self.assertIs(sys.getprofile(), profile)
            self.assertIs(sys.gettrace(), old_trace)
        finally:
            sys.setprofile(previous)
            self.assertEqual(forbidden, [])

    def actual_beat(self, conn, *, pending):
        seams = worker.Understanding(call=forbidden_seam, prompts_for=forbidden_seam,
            model_for=forbidden_seam, taxonomy_release='fictional-diagnostic-unused',
            window_at=forbidden_seam, health=forbidden_seam, provider=None)
        admitted = [worker.beat, worker._stop_requested, worker._mark_beat,
                    tenancy.assert_session_tenant, tenancy._canonical]
        if pending:
            admitted += [worker._understand, worker._require_draft_database, worker._pending_cards]
        with self.allowed_calls(admitted) as calls:
            raw = worker.beat(conn, tenant_id=self.tenant, understanding=seams,
                adapter=None, sign=None, window_at=None, draft_dsn=self.app_dsn,
                claimant='fictional-diagnostic-observer')
        self.assertEqual(calls.count('beat'), 1)
        self.assertEqual(calls.count('_mark_beat'), 1)
        self.assertEqual(calls.count('_pending_cards'), int(pending))
        self.assertEqual(calls.count('_understand'), int(pending))
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertTrue(conn.autocommit)
        return raw

    def assert_real_error(self, errors, message, detail, *, was_stopped):
        self.assertEqual(len(errors), 1)
        exc, observed_stop = errors[0]
        self.assertIs(type(exc), psycopg.errors.RaiseException)
        self.assertEqual(exc.sqlstate, 'P0001')
        self.assertEqual(exc.diag.message_primary, message)
        self.assertEqual(exc.diag.message_detail, detail)
        self.assertEqual(observed_stop, was_stopped)
        return exc

    def assert_log(self, raw, expected):
        before = deepcopy(raw)
        errors, stopped = raw['errors'], raw['stopped_before']
        logger, capture = worker.log, Capture()
        saved = (logger.level, logger.disabled, logger.propagate,
                 list(logger.handlers), list(logger.filters))
        self.assertLess(logger.manager.disable, logging.INFO)
        try:
            logger.setLevel(logging.INFO)
            logger.disabled, logger.propagate = False, False
            logger.handlers[:], logger.filters[:] = [capture], []
            with self.allowed_calls([worker._log_beat, worker._beat_log_projection,
                                     worker._beat_log_string_keys]):
                worker._log_beat(raw)
        finally:
            logger.setLevel(saved[0])
            logger.disabled, logger.propagate = saved[1:3]
            logger.handlers[:], logger.filters[:] = saved[3:5]
            capture.close()
        self.assertEqual(raw, before)
        self.assertIs(raw['errors'], errors)
        self.assertIs(raw['stopped_before'], stopped)
        self.assertEqual(len(capture.records), 1)
        self.assertEqual(len(capture.messages), 1)
        record = capture.records[0]
        self.assertIsInstance(record, logging.LogRecord)
        self.assertEqual((record.levelno, record.msg), (logging.INFO, 'beat: %s'))
        self.assertIs(type(record.args), tuple)
        self.assertEqual(len(record.args), 1)
        self.assertIs(type(record.args[0]), str)
        self.assertIsNone(record.exc_info)
        self.assertEqual(json.loads(record.args[0]), expected)
        self.assertEqual(capture.messages, ['beat: ' + record.args[0]])
        for private in (PENDING_MESSAGE, PENDING_DETAIL, MARK_MESSAGE, MARK_DETAIL, self.tenant, self.card):
            self.assertNotIn(private, record.args[0])
            self.assertNotIn(private, capture.messages[0])

    def test_real_pending_refusal_stops_later_organs_marks_alive_and_logs_fixed_statuses(self):
        self.seed('pending')
        before, old_stamp = self.snapshot(), self.stamp()
        self.assertEqual(before[2], (0,) * len(WORK_TABLES))
        self.assertEqual(old_stamp, PAST)
        worker._STOPPING = False
        conn, errors = self.observed_connection('diagnostic-pending-fault', stop_on_fault=True)
        raw = self.actual_beat(conn, pending=True)
        exc = self.assert_real_error(errors, PENDING_MESSAGE, PENDING_DETAIL, was_stopped=False)
        self.assertEqual(raw, {'errors': {'understanding': 'RaiseException: ' + str(exc)},
                               'stopped_before': list(ORGANS[1:])})
        self.assertTrue(worker._STOPPING)
        self.assertGreater(self.stamp(), old_stamp)
        self.assertEqual(self.snapshot(), before)
        expected = {'schema': 'beat-log/v1', 'organs': {
            name: {'status': 'failed' if name == 'understanding' else 'stopped'} for name in ORGANS}}
        self.assert_log(raw, expected)

    def test_real_liveness_refusal_logs_failure_then_recovers_without_running_any_organ(self):
        self.seed('mark')
        before, old_stamp = self.snapshot(), self.stamp()
        self.assertEqual(before[2], (0,) * len(WORK_TABLES))
        self.assertEqual(old_stamp, PAST)
        worker._STOPPING = True
        conn, errors = self.observed_connection('diagnostic-mark-fault', stop_on_fault=False)
        raw = self.actual_beat(conn, pending=False)
        exc = self.assert_real_error(errors, MARK_MESSAGE, MARK_DETAIL, was_stopped=True)
        self.assertEqual(raw, {'errors': {'last_beat': 'RaiseException: ' + str(exc)},
                               'stopped_before': list(ORGANS)})
        self.assertEqual(self.stamp(), old_stamp)
        self.assertEqual(self.snapshot(), before)
        expected = {'schema': 'beat-log/v1', 'organs': {name: {'status': 'stopped'} for name in ORGANS}}
        expected['organs']['last_beat'] = {'status': 'failed'}
        self.assert_log(raw, expected)
        conn.execute("SELECT set_config('application_name','diagnostic-mark-recovery',false)")
        self.assertEqual(conn.execute("SELECT current_setting('application_name')").fetchone(),
                         ('diagnostic-mark-recovery',))
        recovered = self.actual_beat(conn, pending=False)
        self.assertEqual(len(errors), 1, 'Recovery must not produce another SQL fault.')
        self.assertEqual(recovered, {'errors': {}, 'stopped_before': list(ORGANS)})
        self.assertGreater(self.stamp(), old_stamp)
        self.assertEqual(self.snapshot(), before)
        self.assertTrue(worker._STOPPING)
        self.assert_log(recovered, {'schema': 'beat-log/v1',
            'organs': {name: {'status': 'stopped'} for name in ORGANS}})
