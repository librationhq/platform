"""Prospective real composition witnesses; ALL UNRUN during source preparation.

The PostgreSQL class uses explicit durable genesis, real global app lifespan,
T0 login and actual service/retained adapters. Controlled result loss and thread
barriers do not establish socket loss, physical crashes or separate processes.

5647 source successor: real post-composition budget contract and complete
threaded-fixture custody, reusing the unchanged shutdown guard. All cases UNRUN;
shared-pool callable completion is not native worker-thread termination.
"""
from contextlib import ExitStack, contextmanager
from datetime import timedelta
import asyncio
import json
import os
import sqlite3
from pathlib import Path
import tempfile
import threading
import time
from types import SimpleNamespace
import unittest
import uuid
from unittest import mock

import psycopg
from fastapi.testclient import TestClient
from starlette.concurrency import run_in_threadpool
from packages.spine.api import session
from packages.spine.tests import db_util
from packages.spine.tests import test_command_http as _http
from packages.spine.tests import test_command_runtime_shutdown as _shutdown
CLAIMS = _http.CLAIMS
EMPTY_DISCOVERY = _http.EMPTY_DISCOVERY
from packages.spine.triage import commands as tc
from packages.spine.triage import command_installation_fixture as installation
from packages.spine.triage import command_runtime as runtime
from packages.spine.triage import command_retained_fixture as retained


def profile_document(directory, *, tenant=None, owner=None):
    return {'format': 'fictional-triage-command/v1',
            'tenant_id': tenant or str(uuid.uuid4()),
            'installation_id': str(uuid.uuid4()), 'retained_store_id': str(uuid.uuid4()),
            'owner_operator_id': owner or str(uuid.uuid4()), 'genesis_epoch': str(uuid.uuid4()),
            'purpose': tc.PURPOSE, 'settings_sha256': tc.SETTINGS_RECORD_SHA256,
            'initial_key_id': tc.TEST_KEY_ID,
            'synthetic_material_hex': b'0123456789abcdef0123456789abcdef'.hex(),
            'key_path': str(Path(directory)/'keys.sqlite'),
            'retained_path': str(Path(directory)/'retained.sqlite')}


class _RuntimeFixtureCustody:
    """Bind the existing shutdown guard to unittest's instance/class cleanup.

    The sticky stop retains the case, its ExitStacks and the actual guard.
    KeyboardInterrupt propagates through unittest; even an explicit later
    cleanup/class-cleanup call refuses before changing any retained resource.
    """
    _unresolved_runtime_fixture = None

    @classmethod
    def _check_runtime_custody(cls):
        if cls._unresolved_runtime_fixture is not None:
            raise cls._unresolved_runtime_fixture

    @classmethod
    def _close_runtime_class_resource(cls, close):
        cls._check_runtime_custody()
        close()

    def _initialize_runtime_custody(self):
        type(self)._check_runtime_custody()
        self.stack = ExitStack()
        self.addCleanup(self._close_runtime_stack)

    def _close_runtime_stack(self):
        type(self)._check_runtime_custody()
        self.stack.close()

    @contextmanager
    def threaded_fixture(self):
        fixture = _shutdown._FixtureGuard()
        try:
            with fixture:
                yield fixture
        except _shutdown._UnknownReap as stop:
            stop.case = self
            type(self)._unresolved_runtime_fixture = stop
            result = getattr(getattr(self, '_outcome', None), 'result', None)
            if result is not None:
                try: result.stop()
                except BaseException as failure:
                    stop.failures += (('result_stop', failure),)
            raise


class _OwnedCallCompletion:
    """Completion of fixture-using call, not death of a shared pool thread.

    Registered before submission. The marker is set only after the callable's
    owned connection/transaction contexts exit; nothing after it uses fixtures.
    An absent marker remains unresolved even if its asyncio awaiter is cancelled.
    The existing guard's join/is_alive protocol waits for this explicit boundary.
    """
    ident = 'owned-call-completion'

    def __init__(self):
        self.finished = threading.Event()

    def join(self, timeout):
        self.finished.wait(timeout)

    def is_alive(self):
        return not self.finished.is_set()


class CommandRuntimeProfileTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name)/'profile.json'
        self.document = profile_document(self.directory.name)
        self.path.write_text(json.dumps(self.document))

    def test_absent_is_unconfigured_but_present_invalid_is_a_fixed_refusal(self):
        with mock.patch.object(installation.FictionalCommandInstallation, 'open_existing',
                               side_effect=AssertionError('unconfigured opened')):
            self.assertIsNone(runtime.open_configured(None, tenant_id=None, role='api'))
        for path in ('', 'relative.json', str(self.path.parent/'missing.json')):
            with self.subTest(path=path), self.assertRaises(runtime.ConfigurationUnavailable) as error:
                runtime.open_configured(path, tenant_id=self.document['tenant_id'], role='api')
            self.assertEqual(str(error.exception), 'Fictional command installation unavailable.')
        self.assertFalse(Path(self.document['key_path']).exists())
        self.assertFalse(Path(self.document['retained_path']).exists())

    def test_profile_rejects_duplicate_unknown_identity_and_material_fields(self):
        cases = [self.document | {'tenant_id': str(uuid.uuid4())},
                 self.document | {'purpose': 'session-signing'},
                 self.document | {'settings_sha256': '0'*64},
                 self.document | {'synthetic_material_hex': '00'},
                 self.document | {'synthetic_material_hex': self.document['synthetic_material_hex'].upper()},
                 self.document | {'synthetic_material_hex': ' '+self.document['synthetic_material_hex']},
                 self.document | {'initial_key_id': 'REAL_KEY'},
                 self.document | {'key_path': 'relative.sqlite'},
                 self.document | {'retained_path': self.document['key_path']},
                 self.document | {'credentials': 'fictional-rejected-field'}]
        # Use actual alphabetic hex digits so the case variant is distinct.
        cases[4]['synthetic_material_hex'] = ('ab'*32).upper()
        for value in cases:
            with self.subTest(value=value):
                self.path.write_text(json.dumps(value))
                with self.assertRaises(runtime.ConfigurationUnavailable):
                    runtime.load_profile(str(self.path), tenant_id=self.document['tenant_id'])
        self.path.write_text(json.dumps(self.document)[:-1]+',"purpose":"'+tc.PURPOSE+'"}')
        with self.assertRaises(runtime.ConfigurationUnavailable):
            runtime.load_profile(str(self.path), tenant_id=self.document['tenant_id'])
        self.path.write_text(json.dumps(self.document))
        profile = runtime.load_profile(str(self.path), tenant_id=self.document['tenant_id'])
        self.assertEqual(profile.declaration.synthetic_bytes, b'0123456789abcdef0123456789abcdef')
        self.assertEqual(profile.declaration.tenant_id, self.document['tenant_id'])

    def test_profile_byte_cap_invalid_utf8_and_nonfinite_values_refuse_without_open(self):
        cases = [b'x'*(tc.SETTINGS['TC-BODY'][1]+1), b'\xff',
                 json.dumps(self.document).replace('"fictional-triage-command/v1"', 'NaN').encode()]
        with mock.patch.object(installation.FictionalCommandInstallation, 'open_existing',
                               side_effect=AssertionError('invalid profile opened')) as opened:
            for encoded in cases:
                with self.subTest(size=len(encoded)):
                    self.path.write_bytes(encoded)
                    with self.assertRaises(runtime.ConfigurationUnavailable):
                        runtime.open_configured(str(self.path), tenant_id=self.document['tenant_id'], role='api')
            opened.assert_not_called()
        self.path.write_text(json.dumps(self.document))
        self.assertEqual(runtime.load_profile(str(self.path), tenant_id=self.document['tenant_id']).declaration.tenant_id,
                         self.document['tenant_id'])

    def test_global_lifespan_absent_and_broken_configuration_are_distinct(self):
        from packages.spine.api.app import app
        with mock.patch.dict(os.environ):
            os.environ.pop(runtime.PROFILE_ENV, None)
            with TestClient(app):
                self.assertIsNone(app.state.triage_command_service)
                self.assertEqual(app.state.triage_command_status, 'unconfigured')
            os.environ[runtime.PROFILE_ENV] = str(self.path)
            os.environ['SPINE_TENANT_ID'] = self.document['tenant_id']
            # Isolate this known-empty fixture's app state.
            # This is test state restoration, never a production reset route.
            with mock.patch.object(app.state, '_triage_command_lifespan_claim', None, create=True):
                with self.assertRaises(runtime.ConfigurationUnavailable):
                    with TestClient(app):
                        self.fail('missing stores admitted')
                self.assertEqual(app.state.triage_command_status, 'unavailable')
        self.assertFalse(Path(self.document['key_path']).exists())

    def test_unconfigured_lifespan_owns_app_until_exit_and_refuses_configured_overlap(self):
        from packages.spine.api.app import app
        async def schedule():
            async with runtime.api_lifespan(app):
                claim = app.state._triage_command_lifespan_claim
                self.assertEqual(claim.phase, 'unconfigured')
                self.assertIsNone(app.state.triage_command_runtime)
                os.environ[runtime.PROFILE_ENV] = str(self.path)
                os.environ['SPINE_TENANT_ID'] = self.document['tenant_id']
                with self.assertRaises(runtime.ConfigurationUnavailable):
                    async with runtime.api_lifespan(app):
                        self.fail('configured overlap replaced unconfigured owner')
                self.assertIs(app.state._triage_command_lifespan_claim, claim)
                self.assertEqual(app.state.triage_command_status, 'unconfigured')
                self.assertIsNone(app.state.triage_command_service)
                self.assertEqual(opened.call_count, 1)
            self.assertIsNone(app.state._triage_command_lifespan_claim)
            os.environ.pop(runtime.PROFILE_ENV, None)
            async with runtime.api_lifespan(app):
                self.assertIsNot(app.state._triage_command_lifespan_claim, claim)
                self.assertEqual(app.state.triage_command_status, 'unconfigured')
        with mock.patch.dict(os.environ), \
             mock.patch.object(runtime, 'open_configured', wraps=runtime.open_configured) as opened:
            os.environ.pop(runtime.PROFILE_ENV, None)
            asyncio.run(schedule())
        self.assertEqual(opened.call_count, 2)
        self.assertFalse(Path(self.document['key_path']).exists())
        self.assertFalse(Path(self.document['retained_path']).exists())

    def isolated_app(self):
        return SimpleNamespace(state=SimpleNamespace(triage_command_runtime=None,
            triage_command_service=None, triage_command_status='unavailable',
            _triage_command_lifespan_claim=None))

    def capture_start(self, app):
        async def start():
            async with runtime.api_lifespan(app):
                self.fail('controlled startup fault admitted a lifespan')
        try:
            asyncio.run(start())
        except BaseException as error:
            return error
        self.fail('expected a startup refusal')

    def profile_fault(self, primary, secondary=None, *, after_close=False):
        original = Path.open; probes = []; test = self
        class ProfileHandle:
            def __init__(self, raw):
                self.raw = raw; self.close_calls = 0
            def read(self, size):
                data = self.raw.read(size)
                if primary is not None: raise primary
                return data
            def close(self):
                self.close_calls += 1
                if secondary is not None and not after_close: raise secondary
                self.raw.close()
                if secondary is not None: raise secondary
        def open_file(source, *args, **kwargs):
            raw = original(source, *args, **kwargs)
            if source != test.path: return raw
            # Own the real handle BEFORE exposing any fault or assertion.
            test.addCleanup(raw.close)
            probe = ProfileHandle(raw); probes.append(probe); return probe
        return mock.patch.object(Path, 'open', open_file), probes

    def test_profile_read_failure_preserves_primary_and_releases_only_closed_file_claim(self):
        class Interrupted(BaseException): pass
        for primary in (RuntimeError('private profile read'), Interrupted('private interrupt')):
            app = self.isolated_app(); patch, probes = self.profile_fault(primary)
            with self.subTest(kind=type(primary).__name__), patch, mock.patch.dict(os.environ, {
                    runtime.PROFILE_ENV: str(self.path), 'SPINE_TENANT_ID': self.document['tenant_id']}), \
                 mock.patch.object(installation.FictionalCommandInstallation, 'open_existing',
                    side_effect=AssertionError('store acquisition after profile fault')) as opened:
                error = self.capture_start(app)
            opened.assert_not_called()
            if isinstance(primary, Exception):
                self.assertIsInstance(error, runtime.ConfigurationUnavailable)
                self.assertEqual(str(error), 'Fictional command installation unavailable.')
            else: self.assertIs(error, primary)
            evidence = error._startup_ownership
            self.assertIs(evidence.original, primary)
            self.assertTrue(evidence.discharged_failure(error))
            self.assertEqual(repr(evidence), '<StartupOwnership private>')
            self.assertEqual(len(probes), 1); self.assertTrue(probes[0].raw.closed)
            self.assertEqual(probes[0].close_calls, 1)
            self.assertIsNone(app.state._triage_command_lifespan_claim)
            self.assertEqual(app.state.triage_command_status, 'unavailable')
            async def later_explicit_start():
                async with runtime.api_lifespan(app):
                    self.assertEqual(app.state.triage_command_status, 'unconfigured')
            with mock.patch.dict(os.environ):
                os.environ.pop(runtime.PROFILE_ENV, None)
                asyncio.run(later_explicit_start())

    def test_profile_close_failure_preserves_both_errors_and_blocks_even_after_effect(self):
        class Interrupted(BaseException): pass
        for primary in (RuntimeError('private read'), Interrupted('private interrupt')):
            for after_close in (False, True):
                secondary = Interrupted('private file close')
                app = self.isolated_app()
                patch, probes = self.profile_fault(primary, secondary, after_close=after_close)
                with self.subTest(kind=type(primary).__name__, after_close=after_close), patch, \
                     mock.patch.dict(os.environ, {runtime.PROFILE_ENV: str(self.path),
                         'SPINE_TENANT_ID': self.document['tenant_id']}):
                    error = self.capture_start(app)
                if isinstance(primary, Exception):
                    self.assertIsInstance(error, runtime.ShutdownUnavailable)
                    self.assertEqual(str(error), 'Fictional command shutdown unavailable.')
                else: self.assertIs(error, primary)
                claim = app.state._triage_command_lifespan_claim
                evidence = claim.startup
                self.assertIs(evidence.original, primary)
                self.assertIs(evidence.failure, error)
                self.assertEqual(evidence.failures, [('profile_close', secondary)])
                self.assertIs(evidence.profile_handle, probes[0])
                self.assertFalse(evidence.discharged_failure(error))
                self.assertEqual(probes[0].raw.closed, after_close)
                self.assertEqual(probes[0].close_calls, 1)
                with mock.patch.object(runtime, 'open_configured',
                        side_effect=AssertionError('second opener')) as opened:
                    self.assertIsInstance(self.capture_start(app), runtime.ConfigurationUnavailable)
                    opened.assert_not_called()
                self.assertIs(app.state._triage_command_lifespan_claim, claim)

    def test_profile_open_gap_stays_unavailable_without_reusing_prior_clean_evidence(self):
        class Interrupted(BaseException): pass
        primary = Interrupted('same object, different acquisition')
        patch, probes = self.profile_fault(primary)
        with patch:
            try: runtime.load_profile(str(self.path), tenant_id=self.document['tenant_id'])
            except BaseException as error: prior = error._startup_ownership
        self.assertTrue(prior.discharged_failure(primary))
        self.assertTrue(probes[0].raw.closed)
        app = self.isolated_app()
        with mock.patch.object(Path, 'open', side_effect=primary), mock.patch.dict(os.environ, {
                runtime.PROFILE_ENV: str(self.path), 'SPINE_TENANT_ID': self.document['tenant_id']}):
            error = self.capture_start(app)
        self.assertIs(error, primary)
        current = app.state._triage_command_lifespan_claim.startup
        self.assertIsNot(current, prior)
        self.assertFalse(current.profile_complete)
        self.assertIsNone(current.profile_handle)
        self.assertFalse(current.discharged_failure(error))

    def test_prior_startup_evidence_on_error_cannot_release_a_fresh_unrecorded_invocation(self):
        primary = RuntimeError('prior profile read')
        patch, probes = self.profile_fault(primary)
        with patch:
            try: runtime.load_profile(str(self.path), tenant_id=self.document['tenant_id'])
            except runtime.ConfigurationUnavailable as error: prior_error = error
        self.assertTrue(prior_error._startup_ownership.discharged_failure(prior_error))
        self.assertTrue(probes[0].raw.closed)
        copied = runtime.ConfigurationUnavailable()
        copied._startup_ownership = prior_error._startup_ownership
        for incoming in (prior_error, copied):
            app = self.isolated_app()
            with mock.patch.object(runtime, 'open_configured', side_effect=incoming):
                observed = self.capture_start(app)
            self.assertIs(observed, incoming)
            claim = app.state._triage_command_lifespan_claim
            self.assertIsNot(claim.startup, incoming._startup_ownership)
            self.assertFalse(claim.startup.finished)
            self.assertFalse(claim.startup.discharged_failure(observed))
            self.assertEqual(claim.phase, 'startup_failed')
            self.assertIsNone(app.state.triage_command_service)

    def test_preacquisition_validation_releases_claim_without_opening_resources(self):
        app = self.isolated_app()
        with mock.patch.dict(os.environ, {runtime.PROFILE_ENV: 'relative.json',
                'SPINE_TENANT_ID': self.document['tenant_id']}), \
             mock.patch.object(Path, 'open', side_effect=AssertionError('file opened')) as opened_file, \
             mock.patch.object(installation.FictionalCommandInstallation, 'open_existing',
                side_effect=AssertionError('store opened')) as opened_store:
            error = self.capture_start(app)
        opened_file.assert_not_called(); opened_store.assert_not_called()
        self.assertIsInstance(error, runtime.ConfigurationUnavailable)
        self.assertTrue(error._startup_ownership.discharged_failure(error))
        self.assertIsNone(app.state._triage_command_lifespan_claim)

    def test_profile_close_only_failure_is_not_hidden_as_no_resources(self):
        secondary = RuntimeError('private close-only failure')
        patch, probes = self.profile_fault(None, secondary)
        with patch, self.assertRaises(runtime.ShutdownUnavailable) as raised:
            runtime.load_profile(str(self.path), tenant_id=self.document['tenant_id'])
        evidence = raised.exception._startup_ownership
        self.assertIs(evidence.original, secondary)
        self.assertEqual(evidence.failures, [('profile_close', secondary)])
        self.assertFalse(evidence.discharged_failure(raised.exception))
        self.assertFalse(probes[0].raw.closed)
        self.assertEqual(probes[0].close_calls, 1)


class CommandRuntimePostgresTest(_RuntimeFixtureCustody, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._check_runtime_custody()
        cls.addClassCleanup(cls._close_runtime_class_resource, db_util.stop_db)
        db_util.start_db()
    add_operator = _http.CommandHttpTest.add_operator
    login = _http.CommandHttpTest.login
    new_client = _http.CommandHttpTest.new_client
    card = _http.CommandHttpTest.card
    post = _http.CommandHttpTest.post
    result = _http.CommandHttpTest.result
    prepare = _http.CommandHttpTest.prepare
    stages = _http.CommandHttpTest.stages

    def setUp(self):
        self._initialize_runtime_custody()
        self.directory = self.stack.enter_context(tempfile.TemporaryDirectory())
        self.tenant = str(uuid.uuid4()); self.operator = str(uuid.uuid4())
        self.handle = 'fictional-runtime-operator'
        self.document = profile_document(self.directory, tenant=self.tenant, owner=self.operator)
        self.path = Path(self.directory)/'profile.json'; self.path.write_text(json.dumps(self.document))
        self.stack.enter_context(mock.patch.dict(os.environ, {
            'SPINE_DATABASE_URL': db_util.DSN, 'SPINE_TENANT_ID': self.tenant,
            'SPINE_SESSION_SECRET': 'public-fictional-runtime-session-secret',
            'SPINE_OIDC_ISSUER': '', 'SPINE_OIDC_CLIENT_ID': '',
            'SPINE_OIDC_CLIENT_SECRET': '', 'SPINE_OIDC_REQUIRED': '',
            runtime.PROFILE_ENV: str(self.path)}))
        self.conn = self.stack.enter_context(psycopg.connect(db_util.DSN, autocommit=True))
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
            cur.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                        "VALUES(%s,%s,'Runtime Example Campus',true)", (self.tenant, 'runtime-'+self.tenant))
        self.add_operator(self.operator, self.handle)
        self.profile = runtime.load_profile(str(self.path), tenant_id=self.tenant)
        # Explicit installer, never a fabricated ready row or startup fallback.
        owner = installation.genesis(self.conn, declaration=self.profile.declaration,
                                     key_path=self.profile.key_path, retained_path=self.profile.retained_path)
        self.stack.callback(owner.close)
        owner.close()
        from packages.spine.api.app import app
        self.app = app
        self.assertNotIn(session.require_operator, app.dependency_overrides)
        self.api_stack = ExitStack(); self.stack.callback(lambda: self.api_stack.close())

    @contextmanager
    def connection(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
            yield conn

    def start_api(self):
        self.client = self.api_stack.enter_context(TestClient(self.app, raise_server_exceptions=False))
        self.service = self.app.state.triage_command_service
        return self.app.state.triage_command_runtime

    def test_actual_lifespan_reopens_without_genesis_or_lifecycle_reconcile(self):
        with mock.patch.object(installation, 'genesis', side_effect=AssertionError('startup genesis')), \
             mock.patch.object(installation.FictionalCommandInstallation, '_reconcile',
                               side_effect=AssertionError('API lifecycle reconciliation')) as reconcile:
            owner = self.start_api()
            self.assertEqual(owner.state, 'open')
            self.assertIsNone(owner.installation._admitted)
            self.login(); command = self.prepare(self.card())
            self.assertEqual(command['outcome'], 'prepared')
            reconcile.assert_not_called()
        self.api_stack.close()
        self.assertEqual(owner.state, 'closed'); self.assertIsNone(owner.installation._db)
        self.api_stack = ExitStack()
        reopened = self.start_api(); self.login()
        self.assertIsNot(reopened, owner)
        self.assertEqual(self.post('discover', {}).json()['commands'], [command])
        # The actual global app retains its own OpenAPI closure and all routes.
        self.assertIn('/webhooks/sms/inbound', self.app.openapi()['paths'])

    def test_owned_http_result_loss_fresh_login_recovers_completed_card_once(self):
        self.start_api(); self.login(); card = self.card()
        claims = {'reason': 'Not this fictional campus.'}
        command = self.prepare(card, operation='not-campus', claims=claims)
        original = self.service.handle
        def lose_result(conn, **kwargs):
            result = original(conn, **kwargs)
            if kwargs['route'] == 'execute': raise tc.ServiceUnavailable()
            return result
        with mock.patch.object(self.service, 'handle', side_effect=lose_result):
            self.post('execute', {'card_id': card, 'command_id': command['command_id'],
                      'operation': 'not-campus', 'claims': claims}, status=503)
        self.assertEqual(len(self.stages(command['command_id'])), 1)
        fresh = self.login(self.new_client())
        queue = fresh.get('/api/console/queue'); self.assertEqual(queue.status_code, 200)
        self.assertNotIn(card, [row['card_id'] for row in queue.json()['rows']])
        with mock.patch.object(tc.performer, 'dispose_not_campus',
                               side_effect=AssertionError('recovery performed again')) as performer:
            found = self.post('discover', {}, client=fresh).json()['commands']
            self.assertEqual(found, [command | {'outcome': 'committed'}])
            self.assertEqual(self.post('recover', {'card_id': card}, client=fresh).json(), found[0])
            self.post('acknowledge', {'card_id': card, 'command_id': command['command_id']}, client=fresh)
            performer.assert_not_called()
        self.assertEqual(self.post('discover', {}, client=fresh).json(), EMPTY_DISCOVERY)
        self.assertEqual(len(self.stages(command['command_id'])), 1)

    def test_independent_worker_reopen_rotation_and_api_read_admission(self):
        api = self.start_api(); self.login(); card = self.card(); command = self.prepare(card)
        worker = runtime.open_configured(str(self.path), tenant_id=self.tenant, role='worker')
        self.stack.callback(worker.close)
        self.assertIsNot(api.installation, worker.installation)
        self.assertIsNone(worker.installation._admitted)
        with self.connection() as conn:
            tc.command_maintenance_for_worker(conn, tenant_id=self.tenant, maintenance=worker.maintenance)
            with conn.cursor() as cur:
                cur.execute('SELECT clock_timestamp()'); future = cur.fetchone()[0]+timedelta(hours=25)
            with mock.patch.object(tc, '_now', return_value=future):
                tc.rotate_or_retire_fictional_key(conn, tenant_id=self.tenant,
                    keyring=worker.installation, retained=worker.installation.retained,
                    new_key_id='TEST_ONLY_TRIAGE_BINDING_RUNTIME_SECOND',
                    synthetic_bytes=b'fedcba9876543210fedcba9876543210')
        with self.assertRaises(tc.ServiceUnavailable):
            api.installation.lease_current(self.tenant, tc.PURPOSE, 2, remaining_ms=1000)
        self.post('execute', {'card_id': card, 'command_id': command['command_id'],
                             'operation': 'ratify', 'claims': CLAIMS})
        second = self.prepare(self.card())
        with self.conn.cursor() as cur:
            cur.execute('SELECT key_id FROM spine.triage_command_binding_private WHERE tenant_id=%s AND command_id=%s',
                        (self.tenant, second['command_id']))
            self.assertEqual(cur.fetchone(), ('TEST_ONLY_TRIAGE_BINDING_RUNTIME_SECOND',))

    def test_actual_worker_main_injects_and_closes_on_success_and_exception(self):
        from packages.spine import worker as worker_module
        for fail in (False, True):
            observed = []
            def run(dsn, **kwargs):
                maintenance = kwargs['command_maintenance']; owner = maintenance.runtime
                observed.append(owner)
                self.assertEqual(maintenance.retention_owner_operator_id, self.operator)
                self.assertIsNone(owner.installation._admitted)
                with worker_module._connect(dsn, self.tenant) as conn:
                    tc.command_maintenance_for_worker(conn, tenant_id=self.tenant, maintenance=maintenance)
                if fail: raise RuntimeError('controlled fictional worker exit')
                return {}
            with mock.patch.object(worker_module, '_install_signal_handlers'), \
                 mock.patch.object(worker_module, 'assemble_signer', return_value=(None, 'fictional test')), \
                 mock.patch.object(worker_module, 'assemble_window', return_value=(None, 'fictional test')), \
                 mock.patch.object(worker_module, 'assemble_understanding', return_value=None), \
                 mock.patch.object(worker_module, 'run_forever', side_effect=run):
                if fail:
                    with self.assertRaisesRegex(RuntimeError, 'controlled fictional worker exit'):
                        worker_module.main(['--once'])
                else: self.assertEqual(worker_module.main(['--once']), 0)
            self.assertEqual(len(observed), 1)
            self.assertEqual(observed[0].state, 'closed')
            self.assertIsNone(observed[0].installation._db)

    def test_shutdown_drains_real_handler_and_refuses_new_work_without_closing_under_it(self):
        owner = runtime.open_configured(str(self.path), tenant_id=self.tenant, role='api')
        self.stack.callback(owner.close)
        entered = threading.Event(); release = threading.Event(); results = []; errors = []
        original = owner.service._discover
        def hold(cur, *args, **kwargs):
            entered.set()
            if not release.wait(2): raise AssertionError('controlled handler was not released')
            return original(cur, *args, **kwargs)
        def request():
            try:
                with psycopg.connect(db_util.DSN, autocommit=True) as conn:
                    with conn.cursor() as cur: cur.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
                    results.append(owner.service.handle(conn, tenant_id=self.tenant,
                        operator_id=self.operator, route='discover', body={}))
            except BaseException as exc: errors.append(exc)
        with self.threaded_fixture() as fixture:
            fixture.release_on_exit(release)
            fixture.replace(owner.service, '_discover', mock.Mock(side_effect=hold))
            thread = fixture.start(request)
            self.assertTrue(entered.wait(2))
            self.assertFalse(owner.close(budget=tc.Budget(time.monotonic()+0.02)))
            self.assertEqual(owner.state, 'closing'); self.assertIsNotNone(owner.installation._db)
            with self.assertRaises(tc.ServiceUnavailable):
                owner.service.handle(None, tenant_id=self.tenant, operator_id=self.operator,
                                     route='discover', body={})
        self.assertFalse(thread.is_alive()); self.assertEqual(errors, [])
        self.assertEqual(results, [EMPTY_DISCOVERY]); self.assertEqual(owner.state, 'closed')
        self.assertIsNone(owner.installation._db); self.assertTrue(owner.close())


    def test_shutdown_drains_and_serializes_worker_visits_with_same_budget(self):
        owner = runtime.open_configured(str(self.path), tenant_id=self.tenant, role='worker')
        self.stack.callback(owner.close)
        entered = threading.Event(); release = threading.Event(); errors = []; results = []
        real_visit = tc.CommandMaintenance.visit
        def hold(visitor, conn, **kwargs):
            entered.set()
            if not release.wait(2): raise AssertionError('controlled visit was not released')
            return real_visit(visitor, conn, **kwargs)
        def visit():
            try:
                with self.connection() as conn:
                    results.append(tc.command_maintenance_for_worker(conn, tenant_id=self.tenant,
                                                                   maintenance=owner.maintenance))
            except BaseException as exc: errors.append(exc)
        with self.threaded_fixture() as fixture:
            fixture.release_on_exit(release)
            fixture.replace(tc.CommandMaintenance, 'visit',
                            mock.create_autospec(real_visit, side_effect=hold))
            thread = fixture.start(visit)
            self.assertTrue(entered.wait(2))
            budget = tc.Budget(time.monotonic()+0.02)
            with self.assertRaises(tc.ServiceUnavailable):
                owner.maintenance.visit(None, tenant_id=self.tenant, budget=budget, progress=None)
            self.assertFalse(owner.close(budget=tc.Budget(time.monotonic()+0.02)))
            self.assertIsNotNone(owner.installation._db)
        self.assertFalse(thread.is_alive()); self.assertEqual(errors, [])
        self.assertEqual(len(results), 1); self.assertEqual(owner.state, 'closed')
        self.assertIsNone(owner.installation._db)


    def test_worker_startup_exception_closes_open_owner_and_signer_refusal_opens_none(self):
        from packages.spine import worker as worker_module
        original_open = runtime.open_configured; observed = []
        def record_open(*args, **kwargs):
            value = original_open(*args, **kwargs); observed.append(value); return value
        with mock.patch.object(worker_module, '_install_signal_handlers'), \
             mock.patch.object(worker_module, 'assemble_signer', return_value=(None, 'fictional test')), \
             mock.patch.object(worker_module, 'assemble_window', side_effect=RuntimeError('controlled boot refusal')), \
             mock.patch.object(worker_module, 'run_forever', side_effect=AssertionError('started after boot refusal')) as loop, \
             mock.patch.object(runtime, 'open_configured', side_effect=record_open):
            with self.assertRaisesRegex(RuntimeError, 'controlled boot refusal'):
                worker_module.main(['--once'])
            loop.assert_not_called()
        self.assertEqual(len(observed), 1); self.assertEqual(observed[0].state, 'closed')
        self.assertIsNone(observed[0].installation._db)
        with mock.patch.object(worker_module, '_install_signal_handlers'), \
             mock.patch.object(worker_module, 'assemble_signer', side_effect=RuntimeError('controlled signer refusal')), \
             mock.patch.object(runtime, 'open_configured', side_effect=AssertionError('opened before signer')) as opened:
            with self.assertRaisesRegex(RuntimeError, 'controlled signer refusal'):
                worker_module.main(['--once'])
            opened.assert_not_called()

    def test_cancelled_threadpool_awaiter_does_not_release_running_handler_ownership(self):
        owner = runtime.open_configured(str(self.path), tenant_id=self.tenant, role='api')
        self.stack.callback(owner.close)
        entered = threading.Event(); release = threading.Event()
        completion = _OwnedCallCompletion(); entry_wait_completion = _OwnedCallCompletion()
        errors = []; original = owner.service._discover
        def hold(cur, *args, **kwargs):
            entered.set()
            if not release.wait(2): raise AssertionError('controlled handler was not released')
            return original(cur, *args, **kwargs)
        def request():
            try:
                with self.connection() as conn:
                    return owner.service.handle(conn, tenant_id=self.tenant,
                        operator_id=self.operator, route='discover', body={})
            except BaseException as exc:
                errors.append(exc); raise
            finally:
                # The actual service and its connection unwind precede this.
                # No fixture-using operation follows the completion marker.
                completion.finished.set()
        def wait_until_entered():
            try: return entered.wait(2)
            finally: entry_wait_completion.finished.set()
        async def cancel_awaiting_task():
            task = asyncio.create_task(run_in_threadpool(request))
            try:
                self.assertTrue(await asyncio.to_thread(wait_until_entered))
                task.cancel(); await asyncio.sleep(0)
                self.assertFalse(owner.close(budget=tc.Budget(time.monotonic()+0.02)))
                self.assertIsNotNone(owner.installation._db)
            finally:
                release.set()
                # Cancel the awaiter even if setup failed before the intended
                # cancellation; callable completion is still owned separately.
                if not task.done(): task.cancel()
                try: await task
                except asyncio.CancelledError: pass
        with self.threaded_fixture() as fixture:
            fixture.release_on_exit(release)
            fixture.threads.extend((completion, entry_wait_completion))  # before submissions
            fixture.replace(owner.service, '_discover', mock.Mock(side_effect=hold))
            # No asyncio.run automatic loop teardown on an unresolved call.
            # The guard owns loop close after the callable boundary is known.
            loop = None
            fixture.own(lambda: loop.close() if loop is not None else None)
            loop = asyncio.new_event_loop()
            loop.run_until_complete(cancel_awaiting_task())
        self.assertTrue(completion.finished.is_set())
        self.assertTrue(entry_wait_completion.finished.is_set())
        self.assertEqual(errors, []); self.assertEqual(owner.state, 'closed')
        self.assertIsNone(owner.installation._db)


    def test_composition_failure_closes_the_actual_opened_store_owner(self):
        original = installation.FictionalCommandInstallation.open_existing; observed = []
        def opened(**kwargs):
            owner = original(**kwargs); observed.append(owner); return owner
        with mock.patch.object(installation.FictionalCommandInstallation, 'open_existing', side_effect=opened), \
             mock.patch.object(runtime._OwnedService, '__init__', side_effect=RuntimeError('controlled composition failure')):
            with self.assertRaises(runtime.ConfigurationUnavailable) as error:
                runtime.open_configured(str(self.path), tenant_id=self.tenant, role='api')
        self.assertEqual(str(error.exception), 'Fictional command installation unavailable.')
        self.assertEqual(len(observed), 1); self.assertIsNone(observed[0]._db)
        self.assertIsNone(observed[0].retained)
        owner = runtime.open_configured(str(self.path), tenant_id=self.tenant, role='api')
        self.assertTrue(owner.close()); self.assertEqual(owner.state, 'closed')

    def test_failed_close_is_fixed_failed_state_and_never_readmits_work(self):
        owner = runtime.open_configured(str(self.path), tenant_id=self.tenant, role='api')
        actual_close = owner.installation.close
        try:
            with mock.patch.object(owner.installation, 'close', side_effect=RuntimeError('fictional raw close detail')):
                with self.assertRaises(runtime.ShutdownUnavailable) as error: owner.close()
            self.assertEqual(str(error.exception), 'Fictional command shutdown unavailable.')
            self.assertEqual(owner.state, 'close_failed')
            with self.assertRaises(tc.ServiceUnavailable):
                owner.service.handle(None, tenant_id=self.tenant, operator_id=self.operator,
                                     route='discover', body={})
            with self.assertRaises(runtime.ShutdownUnavailable): owner.close()
        finally:
            # Test cleanup only; no production recovery/reset capability implied.
            actual_close()

    def test_second_global_lifespan_refuses_without_replacing_the_first_owner(self):
        owner = self.start_api()
        with self.assertRaises(runtime.ConfigurationUnavailable):
            with TestClient(self.app):
                self.fail('second lifespan replaced an active owner')
        self.assertIs(self.app.state.triage_command_runtime, owner)
        self.assertIs(self.app.state.triage_command_service, owner.service)
        self.assertEqual(owner.state, 'open')
        self.login(); self.assertEqual(self.post('discover', {}).json(), EMPTY_DISCOVERY)

    def test_concurrent_lifespan_claim_precedes_actual_store_open(self):
        entering = threading.Event(); allow_open = threading.Event()
        active = threading.Event(); release = threading.Event()
        owners = []; errors = []; original_open = runtime.open_configured
        def held_open(*args, **kwargs):
            # Only the first invocation waits. An incorrectly admitted second
            # invocation would reach the actual opener, not a synthetic refusal.
            if not entering.is_set():
                entering.set()
                if not allow_open.wait(2): raise AssertionError('opener was not released')
            return original_open(*args, **kwargs)
        async def first():
            async with runtime.api_lifespan(self.app):
                owners.append(self.app.state.triage_command_runtime); active.set()
                if not release.wait(2): raise AssertionError('lifespan was not released')
        def run_first():
            try: asyncio.run(first())
            except BaseException as error: errors.append(error)
        async def second():
            async with runtime.api_lifespan(self.app):
                self.fail('second concurrent opener acquired the app')
        with self.threaded_fixture() as fixture:
            fixture.release_on_exit(allow_open); fixture.release_on_exit(release)
            opened = mock.Mock(side_effect=held_open)
            fixture.replace(runtime, 'open_configured', opened)
            thread = fixture.start(run_first)
            self.assertTrue(entering.wait(2))
            claim = self.app.state._triage_command_lifespan_claim
            self.assertEqual(claim.phase, 'opening')
            with self.assertRaises(runtime.ConfigurationUnavailable): asyncio.run(second())
            self.assertEqual(opened.call_count, 1)
            self.assertIs(self.app.state._triage_command_lifespan_claim, claim)
            allow_open.set(); self.assertTrue(active.wait(2))
            self.assertEqual(owners[0].state, 'open')
            self.assertIs(self.app.state.triage_command_service, owners[0].service)
            self.assertEqual(self.app.state.triage_command_status, 'opened')
        self.assertFalse(thread.is_alive()); self.assertEqual(errors, [])
        self.assertEqual(len(owners), 1); self.assertEqual(owners[0].state, 'closed')
        self.assertIsNone(owners[0].installation._db)


    def test_closed_runtime_keeps_claim_until_old_finalizer_finishes(self):
        active = threading.Event(); leave = threading.Event()
        closed = threading.Event(); finish_close = threading.Event()
        owners = []; errors = []
        async def first():
            async with runtime.api_lifespan(self.app):
                owners.append(self.app.state.triage_command_runtime); active.set()
                if not leave.wait(2): raise AssertionError('lifespan was not released')
        def run_first():
            try: asyncio.run(first())
            except BaseException as error: errors.append(error)
        async def overlap():
            async with runtime.api_lifespan(self.app):
                self.fail('new owner entered before old finalizer finished')
        with self.threaded_fixture() as fixture:
            fixture.release_on_exit(leave); fixture.release_on_exit(finish_close)
            thread = fixture.start(run_first)
            self.assertTrue(active.wait(2)); old = owners[0]; real_close = old.close
            def held_close():
                result = real_close(); closed.set()
                if not finish_close.wait(2): raise AssertionError('finalizer was not released')
                return result
            fixture.replace(old, 'close', mock.Mock(side_effect=held_close))
            opened = mock.Mock(wraps=runtime.open_configured)
            fixture.replace(runtime, 'open_configured', opened)
            leave.set(); self.assertTrue(closed.wait(2))
            self.assertEqual(old.state, 'closed')
            claim = self.app.state._triage_command_lifespan_claim
            self.assertFalse(claim.finalizer_done)
            with self.assertRaises(runtime.ConfigurationUnavailable): asyncio.run(overlap())
            opened.assert_not_called()
            self.assertIs(self.app.state._triage_command_lifespan_claim, claim)
            self.assertIsNone(self.app.state.triage_command_service)
            self.assertEqual(self.app.state.triage_command_status, 'stopped')
        self.assertFalse(thread.is_alive()); self.assertEqual(errors, [])
        async def subsequent():
            async with runtime.api_lifespan(self.app):
                new = self.app.state.triage_command_runtime
                self.assertIsNot(new, old); self.assertEqual(new.state, 'open')
                self.assertIs(self.app.state.triage_command_service, new.service)
                self.assertEqual(self.app.state.triage_command_status, 'opened')
        asyncio.run(subsequent())


    def test_pending_app_claim_refuses_reentry_until_deferred_close_really_finishes(self):
        entered = threading.Event(); release = threading.Event(); errors = []
        with self.threaded_fixture() as fixture:
            fixture.release_on_exit(release)
            loop = None
            fixture.own(lambda: loop.close() if loop is not None else None)
            loop = asyncio.new_event_loop()
            manager = runtime.api_lifespan(self.app)
            lifecycle = {'entered': False, 'exit_attempted': False}
            def finish_manager():
                if lifecycle['entered'] and not lifecycle['exit_attempted']:
                    lifecycle['exit_attempted'] = True
                    loop.run_until_complete(manager.__aexit__(None, None, None))
            # Register before entering the lifespan; cleanup can run only after
            # the guard establishes that every operation has really left.
            fixture.own(finish_manager)
            loop.run_until_complete(manager.__aenter__()); lifecycle['entered'] = True
            owner = self.app.state.triage_command_runtime
            def operation():
                try:
                    with owner.operation():
                        entered.set()
                        if not release.wait(2): raise AssertionError('operation was not released')
                except BaseException as error: errors.append(error)
            thread = fixture.start(operation)
            self.assertTrue(entered.wait(2)); real_close = owner.close
            fixture.replace(owner, 'close', mock.Mock(side_effect=lambda:
                            real_close(budget=tc.Budget(time.monotonic()+0.02))))
            lifecycle['exit_attempted'] = True  # no retry of ambiguous __aexit__
            with self.assertRaises(runtime.ShutdownPending):
                loop.run_until_complete(manager.__aexit__(None, None, None))
            claim = self.app.state._triage_command_lifespan_claim
            self.assertTrue(claim.finalizer_done); self.assertEqual(claim.phase, 'closing')
            self.assertEqual(owner.state, 'closing'); self.assertIsNotNone(owner.installation._db)
            self.assertIsNone(self.app.state.triage_command_service)
            opened = mock.Mock(wraps=runtime.open_configured)
            fixture.replace(runtime, 'open_configured', opened)
            async def overlap():
                with self.assertRaises(runtime.ConfigurationUnavailable):
                    async with runtime.api_lifespan(self.app):
                        self.fail('pending close admitted a new lifespan')
            loop.run_until_complete(overlap()); opened.assert_not_called()
            release.set(); fixture.reap()
            self.assertFalse(thread.is_alive()); self.assertEqual(errors, [])
            self.assertEqual(owner.state, 'closed'); self.assertIsNone(owner.installation._db)
            self.assertIs(self.app.state._triage_command_lifespan_claim, claim)
            async def subsequent():
                async with runtime.api_lifespan(self.app):
                    new = self.app.state.triage_command_runtime
                    self.assertIsNot(new, owner); self.assertEqual(new.state, 'open')
                    self.assertIs(self.app.state.triage_command_service, new.service)
            loop.run_until_complete(subsequent())


    def test_startup_exception_releases_claim_only_after_returned_store_cleanup_succeeds(self):
        original_open = installation.FictionalCommandInstallation.open_existing; owners = []
        def opened(**kwargs):
            owner = original_open(**kwargs)
            self.stack.callback(owner.close)
            owners.append(owner); return owner
        async def fail_start():
            async with runtime.api_lifespan(self.app):
                self.fail('failed composition admitted')
        with mock.patch.object(self.app.state, '_triage_command_lifespan_claim', None, create=True):
            with mock.patch.object(installation.FictionalCommandInstallation, 'open_existing', side_effect=opened), \
                 mock.patch.object(runtime._OwnedService, '__init__', side_effect=RuntimeError('controlled composition failure')):
                with self.assertRaises(runtime.ConfigurationUnavailable) as raised: asyncio.run(fail_start())
            self.assertEqual(len(owners), 1); self.assertIsNone(owners[0]._db)
            self.assertIsNone(owners[0].retained)
            self.assertTrue(raised.exception._startup_ownership.discharged_failure(raised.exception))
            self.assertIsNone(self.app.state._triage_command_lifespan_claim)
            self.assertIsNone(self.app.state.triage_command_service)
            self.assertEqual(self.app.state.triage_command_status, 'unavailable')
            async def later_explicit_start():
                async with runtime.api_lifespan(self.app):
                    self.assertEqual(self.app.state.triage_command_runtime.state, 'open')
            with mock.patch.object(runtime, 'open_configured', wraps=runtime.open_configured) as opened_again, \
                 mock.patch.object(installation.FictionalCommandInstallation, 'open_existing', side_effect=opened):
                asyncio.run(later_explicit_start())
                self.assertEqual(opened_again.call_count, 1)

    def test_failed_app_close_retains_claim_and_never_calls_another_opener(self):
        async def schedule():
            manager = runtime.api_lifespan(self.app); await manager.__aenter__()
            owner = self.app.state.triage_command_runtime; real_close = owner.installation.close
            try:
                with mock.patch.object(owner.installation, 'close', side_effect=RuntimeError('controlled close failure')):
                    with self.assertRaises(runtime.ShutdownUnavailable):
                        await manager.__aexit__(None, None, None)
                claim = self.app.state._triage_command_lifespan_claim
                self.assertEqual(claim.phase, 'close_failed'); self.assertTrue(claim.finalizer_done)
                self.assertEqual(owner.state, 'close_failed')
                self.assertEqual(self.app.state.triage_command_status, 'unavailable')
                self.assertIsNone(self.app.state.triage_command_service)
                with mock.patch.object(runtime, 'open_configured', wraps=runtime.open_configured) as opened:
                    with self.assertRaises(runtime.ConfigurationUnavailable):
                        async with runtime.api_lifespan(self.app):
                            self.fail('failed close admitted a new owner')
                    opened.assert_not_called()
                self.assertIs(self.app.state._triage_command_lifespan_claim, claim)
            finally:
                # Exact fixture cleanup; owner remains close_failed.
                real_close()
        with mock.patch.multiple(self.app.state, _triage_command_lifespan_claim=None,
                triage_command_runtime=None, triage_command_service=None,
                triage_command_status='unavailable', create=True):
            asyncio.run(schedule())

    isolated_app = CommandRuntimeProfileTest.isolated_app
    capture_start = CommandRuntimeProfileTest.capture_start

    def startup_store_fault(self, target, primary, secondary=None):
        original = sqlite3.connect; probes = []; test = self
        class Connection:
            def __init__(self, raw, selected):
                self.raw = raw; self.selected = selected; self.fired = False
                self.close_calls = 0
            def execute(self, sql, *args, **kwargs):
                result = self.raw.execute(sql, *args, **kwargs)
                if self.selected and not self.fired and sql == 'PRAGMA synchronous=FULL':
                    self.fired = True; raise primary
                return result
            def close(self):
                self.close_calls += 1
                if self.selected and secondary is not None: raise secondary
                return self.raw.close()
            def __getattr__(self, name): return getattr(self.raw, name)
        def connect(*args, **kwargs):
            raw = original(*args, **kwargs)
            # Cleanup owns each actual raw connection immediately. It does not
            # depend on production returning an owner or on later assertions.
            test.stack.callback(raw.close)
            probe = Connection(raw, len(probes) == target)
            probes.append(probe); return probe
        return mock.patch.object(sqlite3, 'connect', side_effect=connect), probes

    def assert_startup_connection_closed(self, probe):
        with self.assertRaises(sqlite3.ProgrammingError): probe.raw.execute('SELECT 1')

    def test_unreturned_actual_store_failure_releases_only_on_direct_complete_evidence(self):
        class Interrupted(BaseException): pass
        for target in (0, 1):
            for primary in (RuntimeError('private acquisition detail'), Interrupted('private store interrupt')):
                app = self.isolated_app()
                patch, probes = self.startup_store_fault(target, primary)
                with self.subTest(target=target, kind=type(primary).__name__), patch:
                    error = self.capture_start(app)
                evidence = error._startup_ownership
                self.assertTrue(evidence.profile_complete)
                self.assertIsNone(evidence.profile_handle)
                self.assertTrue(retained.acquisition_cleanup_complete(evidence.store_error))
                self.assertTrue(evidence.discharged_failure(error))
                self.assertIsNone(app.state._triage_command_lifespan_claim)
                self.assertEqual(len(probes), target+1)
                for probe in probes: self.assert_startup_connection_closed(probe)
                if isinstance(primary, Exception):
                    self.assertIsInstance(error, runtime.ConfigurationUnavailable)
                    self.assertEqual(str(error), 'Fictional command installation unavailable.')
                    def originals(item):
                        yield item.original
                        for nested in item.nested: yield from originals(nested)
                    self.assertTrue(any(value is primary for value in
                        originals(retained._cleanup_evidence(evidence.store_error))))
                else: self.assertIs(error, primary)
                # A later explicitly requested start has its own budget/claim.
                async def later():
                    async with runtime.api_lifespan(app):
                        self.assertEqual(app.state.triage_command_runtime.state, 'open')
                clean_patch, clean_probes = self.startup_store_fault(-1, None)
                with clean_patch: asyncio.run(later())
                for probe in clean_probes: self.assert_startup_connection_closed(probe)

    def test_unreturned_actual_store_secondary_failure_retains_claim_and_private_owner(self):
        class Interrupted(BaseException): pass
        for primary in (RuntimeError('private acquisition'), Interrupted('primary store interrupt')):
            secondary = Interrupted('secondary store close')
            app = self.isolated_app(); patch, probes = self.startup_store_fault(1, primary, secondary)
            with patch: error = self.capture_start(app)
            if isinstance(primary, Exception): self.assertIsInstance(error, runtime.ConfigurationUnavailable)
            else: self.assertIs(error, primary)
            claim = app.state._triage_command_lifespan_claim
            evidence = claim.startup
            self.assertFalse(retained.acquisition_cleanup_complete(evidence.store_error))
            self.assertFalse(evidence.discharged_failure(error))
            self.assertEqual(len(probes), 2)
            self.assert_startup_connection_closed(probes[0])
            self.assertEqual(probes[1].raw.execute('SELECT 1').fetchone(), (1,))
            def tree(item):
                yield item
                for nested in item.nested: yield from tree(nested)
            records = list(tree(retained._cleanup_evidence(evidence.store_error)))
            self.assertTrue(any(item.original is secondary for item in records))
            self.assertTrue(any(getattr(owner, '_db', None) is probes[1]
                for item in records for owner in item.owners))
            with mock.patch.object(runtime, 'open_configured',
                    side_effect=AssertionError('opener after uncertain cleanup')) as opened:
                self.assertIsInstance(self.capture_start(app), runtime.ConfigurationUnavailable)
                opened.assert_not_called()
            self.assertIs(app.state._triage_command_lifespan_claim, claim)

    def test_missing_or_copied_store_evidence_never_releases_failed_start(self):
        class NoEvidence(BaseException):
            def __setattr__(self, name, value):
                if name == '_store_cleanup_evidence': raise RuntimeError('private attachment refusal')
                super().__setattr__(name, value)
        primary = NoEvidence('store interruption without attached evidence')
        app = self.isolated_app(); patch, probes = self.startup_store_fault(1, primary)
        with patch: error = self.capture_start(app)
        self.assertIs(error, primary)
        for probe in probes: self.assert_startup_connection_closed(probe)
        self.assertFalse(retained.acquisition_cleanup_complete(error))
        self.assertFalse(app.state._triage_command_lifespan_claim.startup.discharged_failure(error))
        # Obtain authentic evidence from a distinct, actually cleaned acquisition.
        patch, probes = self.startup_store_fault(0, RuntimeError('original acquisition'))
        with patch: prior = self.capture_start(self.isolated_app())._startup_ownership.store_error
        for probe in probes: self.assert_startup_connection_closed(probe)
        self.assertTrue(retained.acquisition_cleanup_complete(prior))
        copied = tc.ServiceUnavailable()
        copied._store_cleanup_evidence = prior._store_cleanup_evidence
        for direct in (tc.ServiceUnavailable(), copied):
            app = self.isolated_app()
            with mock.patch.object(installation.FictionalCommandInstallation, 'open_existing', side_effect=direct):
                error = self.capture_start(app)
            self.assertIs(error._startup_ownership.store_error, direct)
            self.assertFalse(retained.acquisition_cleanup_complete(direct))
            self.assertFalse(app.state._triage_command_lifespan_claim.startup.discharged_failure(error))

    def test_reused_store_interrupt_cannot_release_using_stale_clean_evidence(self):
        class Interrupted(BaseException): pass
        primary = Interrupted('reused store interruption')
        patch, first_probes = self.startup_store_fault(1, primary)
        with patch: first = self.capture_start(self.isolated_app())
        prior = first._startup_ownership
        self.assertTrue(prior.discharged_failure(first))
        for probe in first_probes: self.assert_startup_connection_closed(probe)
        app = self.isolated_app()
        patch, second_probes = self.startup_store_fault(1, primary, Interrupted('second cleanup failed'))
        with patch: second = self.capture_start(app)
        self.assertIs(second, primary)
        current = app.state._triage_command_lifespan_claim.startup
        self.assertIsNot(current, prior)
        self.assertFalse(retained.acquisition_cleanup_complete(current.store_error))
        self.assertFalse(current.discharged_failure(second))
        self.assert_startup_connection_closed(second_probes[0])
        self.assertEqual(second_probes[1].raw.execute('SELECT 1').fetchone(), (1,))

    def test_returned_owner_composition_interrupt_preserves_identity_for_both_roles(self):
        class Interrupted(BaseException): pass
        original = installation.FictionalCommandInstallation.open_existing
        for role, adapter in (('api', runtime._OwnedService), ('worker', runtime._OwnedMaintenance)):
            primary = Interrupted('private composition interrupt'); owners = []
            def opened(**kwargs):
                owner = original(**kwargs)
                self.stack.callback(owner.close)
                owners.append(owner); return owner
            with mock.patch.object(installation.FictionalCommandInstallation, 'open_existing', side_effect=opened), \
                 mock.patch.object(adapter, '__init__', side_effect=primary):
                try: runtime.open_configured(str(self.path), tenant_id=self.tenant, role=role)
                except BaseException as error: observed = error
                else: self.fail('composition fault returned')
            self.assertIs(observed, primary)
            self.assertTrue(observed._startup_ownership.discharged_failure(observed))
            self.assertEqual(len(owners), 1)
            self.assertIsNone(owners[0]._db); self.assertIsNone(owners[0].retained)

    def test_postcomposition_budget_failure_closes_owner_without_restarting_budget(self):
        class Interrupted(BaseException): pass
        real_open = installation.FictionalCommandInstallation.open_existing
        real_init = runtime.CommandRuntime.__init__
        for primary in (tc.ServiceUnavailable(), Interrupted('post-composition interruption')):
            # Keep the actual Budget object, including the deadline used by
            # SQLite's real progress callback; fault only its later observation.
            budget = tc.Budget.start(); deadline = budget.end
            remaining = budget.remaining_ms; owners = []; constructed = []
            def observe_budget():
                self.assertEqual(budget.end, deadline)
                if constructed: raise primary
                return remaining()
            def opened(**kwargs):
                self.assertIs(kwargs['budget'], budget)
                owner = real_open(**kwargs)
                self.stack.callback(owner.close)
                owners.append(owner); return owner
            def initialize(owner, installation_owner, role):
                self.assertEqual(constructed, [])
                self.assertIs(installation_owner, owners[0])
                real_init(owner, installation_owner, role)
                constructed.append(owner)
            app = self.isolated_app()
            with mock.patch.object(tc.Budget, 'start', return_value=budget) as starts, \
                 mock.patch.object(budget, 'remaining_ms', side_effect=observe_budget), \
                 mock.patch.object(installation.FictionalCommandInstallation, 'open_existing', side_effect=opened), \
                 mock.patch.object(runtime.CommandRuntime, '__init__', initialize):
                error = self.capture_start(app)
            self.assertEqual(starts.call_count, 1)
            self.assertEqual(len(constructed), 1)
            self.assertIs(constructed[0].installation, owners[0])
            self.assertEqual(budget.end, deadline)
            if isinstance(primary, Exception): self.assertIsInstance(error, runtime.ConfigurationUnavailable)
            else: self.assertIs(error, primary)
            self.assertIs(error._startup_ownership.original, primary)
            self.assertTrue(error._startup_ownership.discharged_failure(error))
            self.assertEqual(len(owners), 1)
            self.assertIsNone(owners[0]._db); self.assertIsNone(owners[0].retained)
            self.assertIsNone(app.state._triage_command_lifespan_claim)


    def test_returned_owner_close_failure_retains_primary_secondary_and_app_claim(self):
        class Interrupted(BaseException): pass
        original = installation.FictionalCommandInstallation.open_existing
        for primary in (RuntimeError('private composition'), Interrupted('primary composition interrupt')):
            for secondary in (RuntimeError('secondary ordinary close'), Interrupted('secondary returned-owner close')):
                owners = []
                def opened(**kwargs):
                    owner = original(**kwargs)
                    real_close = owner.close
                    self.stack.callback(real_close)
                    self.stack.enter_context(mock.patch.object(owner, 'close', side_effect=secondary))
                    owners.append(owner); return owner
                app = self.isolated_app()
                with mock.patch.object(installation.FictionalCommandInstallation, 'open_existing', side_effect=opened), \
                     mock.patch.object(runtime._OwnedService, '__init__', side_effect=primary):
                    error = self.capture_start(app)
                if isinstance(primary, Exception):
                    self.assertIsInstance(error, runtime.ShutdownUnavailable)
                    self.assertEqual(str(error), 'Fictional command shutdown unavailable.')
                else: self.assertIs(error, primary)
                claim = app.state._triage_command_lifespan_claim
                evidence = claim.startup
                self.assertIs(evidence.original, primary)
                self.assertEqual(evidence.failures, [('returned_owner_close', secondary)])
                self.assertIs(evidence.store_owner, owners[0])
                self.assertFalse(evidence.discharged_failure(error))
                self.assertEqual(owners[0]._db.execute('SELECT 1').fetchone(), (1,))
                self.assertEqual(owners[0].retained._db.execute('SELECT 1').fetchone(), (1,))
                with mock.patch.object(runtime, 'open_configured',
                        side_effect=AssertionError('second opener')) as opened_again:
                    self.assertIsInstance(self.capture_start(app), runtime.ConfigurationUnavailable)
                    opened_again.assert_not_called()
                self.assertIs(app.state._triage_command_lifespan_claim, claim)

    def test_disabled_owner_open_does_not_suppress_debt_before_visit_refusal(self):
        from packages.spine.worker import _Partial
        self.start_api(); self.login(); self.prepare(self.card())
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.retention_clocks SET expires_at=clock_timestamp()-interval '2 days' "
                        "WHERE tenant_id=%s AND data_class='triage_command_binding_private' RETURNING clock_id",
                        (self.tenant,))
            clock = str(cur.fetchone()[0])
            cur.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s',
                        (self.tenant, self.operator))
        owner = runtime.open_configured(str(self.path), tenant_id=self.tenant, role='worker')
        self.stack.callback(owner.close)
        self.assertIsNone(owner.installation._admitted)
        with self.connection() as conn, self.assertRaises(_Partial):
            tc.command_maintenance_for_worker(conn, tenant_id=self.tenant, maintenance=owner.maintenance)
        with self.conn.cursor() as cur:
            cur.execute('SELECT assignment_state,outcome FROM spine.triage_command_debts_private '
                        'WHERE tenant_id=%s AND subject_id=%s', (self.tenant, clock))
            self.assertEqual(cur.fetchone(), ('unassigned', 'unresolved'))


class CommandRuntimeFixtureCustodyTest(unittest.TestCase):
    def test_assertion_and_cleanup_failure_keep_unknown_participant_and_class_resources(self):
        # Isolated fake participants exercise the ACTUAL guard/unittest path.
        # This is not evidence of native thread termination or process recovery.
        for alive in (False, True):
            with self.subTest(unresolved=alive):
                events = []; state = SimpleNamespace(value='original')
                primary = AssertionError('controlled fixture assertion')
                secondary = RuntimeError('controlled release failure')
                class Participant:
                    ident = 'isolated-fake-participant'
                    joins = 0
                    def join(inner, timeout):
                        self.assertEqual(timeout, 2)
                        inner.joins += 1; events.append('join')
                    def is_alive(inner): return alive
                participant = Participant()
                class Release:
                    def set(inner):
                        events.append('release'); raise secondary
                class Case(_RuntimeFixtureCustody, unittest.TestCase):
                    @classmethod
                    def setUpClass(cls):
                        cls.addClassCleanup(cls._close_runtime_class_resource,
                                            lambda: events.append('class_close'))
                    def setUp(inner):
                        inner._initialize_runtime_custody()
                        inner.stack.callback(lambda: events.append('stack_close'))
                    def runTest(inner):
                        with inner.threaded_fixture() as fixture:
                            fixture.release_on_exit(Release())
                            fixture.replace(state, 'value', 'faulted')
                            fixture.own(lambda: events.append('local_close'))
                            fixture.threads.append(participant)
                            raise primary
                    def next_case(inner): events.append('next_case')
                class Result(unittest.TestResult):
                    def __init__(inner):
                        super().__init__(); inner.exceptions = []
                    def addFailure(inner, test, error):
                        inner.exceptions.append(error[1]); super().addFailure(test, error)
                    def addError(inner, test, error):
                        inner.exceptions.append(error[1]); super().addError(test, error)
                case = Case(); result = Result()
                suite = unittest.TestSuite([case, Case('next_case')])
                if alive:
                    with self.assertRaises(_shutdown._UnknownReap) as stopped:
                        suite.run(result)
                    stop = stopped.exception
                    self.assertIs(stop.primary, primary)
                    self.assertIs(stop.case, case)
                    self.assertIs(Case._unresolved_runtime_fixture, stop)
                    self.assertEqual(stop.failures,
                                     (('release', secondary), ('still_alive', participant)))
                    self.assertEqual(state.value, 'faulted')
                    self.assertEqual(events, ['release', 'join'])
                    self.assertEqual(result.testsRun, 1)
                    self.assertTrue(result.shouldStop)
                    # Even explicit outer cleanup requests cannot bypass STOP.
                    # These checks never invoke the guard's reap a second time.
                    with self.assertRaises(_shutdown._UnknownReap) as instance_stop:
                        case.doCleanups()
                    with self.assertRaises(_shutdown._UnknownReap) as class_stop:
                        Case.doClassCleanups()
                    self.assertIs(instance_stop.exception, stop)
                    self.assertIs(class_stop.exception, stop)
                    self.assertEqual(events, ['release', 'join'])
                    self.assertEqual(participant.joins, 1)
                    self.assertEqual(state.value, 'faulted')
                    self.assertIs(stop.fixture.threads[0], participant)
                    self.assertTrue(stop.fixture.resources)
                    self.assertTrue(stop.fixture.restorers)
                    self.assertTrue(case.stack._exit_callbacks)
                else:
                    suite.run(result)
                    self.assertEqual(result.testsRun, 2)
                    self.assertFalse(result.shouldStop)
                    self.assertEqual(len(result.exceptions), 1)
                    failure = result.exceptions[0]
                    self.assertIsInstance(failure, _shutdown._FixtureCleanupFailure)
                    self.assertIs(failure.primary, primary)
                    self.assertEqual(failure.failures, (('release', secondary),))
                    self.assertEqual(state.value, 'original')
                    self.assertEqual(events, ['release', 'join', 'local_close',
                        'stack_close', 'next_case', 'stack_close', 'class_close'])
                    self.assertEqual(participant.joins, 1)
