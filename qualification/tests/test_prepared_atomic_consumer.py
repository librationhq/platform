"""6193 local causal consumer controls. ALL UNRUN; sparse overlay only.

Actual changed consumer functions, selected data validators and unchanged neutral
reader/guard run against fictional SQL/source/resource responses when authorized
later. No PostgreSQL, native, installed/import or G01-G09 qualification follows.
No Atomic TestCase is inherited. Selected classifier model data is reused as
fabricated input, never authenticated historical output or a duplicated guard.
"""
from contextlib import contextmanager, ExitStack
from copy import deepcopy
from datetime import datetime
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest import mock

from packages.spine.tests import test_prepared_page_ack as ack
from packages.spine.tests.configured_page_preparation_fixture import ConfiguredPreparationFixture
from qualification import prepared_atomic_cutover as cut
from qualification.tests import test_prepared_atomic_cutover as literals

NAMES = {
    'nonfinite_clock': 'test_nonfinite_current_clock_after_prepare_is_unconfigured_and_atomic',
    'finite_policy_mismatch': 'test_finite_current_clock_policy_mismatch_remains_conflict_and_atomic',
    'absent_head': 'test_absent_head_key_serializes_first_ack_and_generic_capture_tries_only',
}
FIRST = 'test_first_ack_all_four_subjects_preserves_binding_and_source_duty'
NOW = datetime.fromisoformat('2026-01-01T00:00:09+00:00')


class RefusalCause(ack.delivery.DatabaseError):
    """Fictional product exception, not a server diagnostic observation."""
    sqlstate = '23514'
    def __init__(self, constraint):
        super().__init__('fictional refusal')
        self.constraint = constraint
    @property
    def diag(self):
        return SimpleNamespace(constraint_name=self.constraint)


class WrongStateCause(RefusalCause):
    sqlstate = '23505'


class SourceBusy(ack.psycopg.errors.LockNotAvailable):
    @property
    def diag(self):
        return SimpleNamespace(constraint_name='pc_subject_busy')


class WrongSourceConstraint(SourceBusy):
    @property
    def diag(self):
        return SimpleNamespace(constraint_name='pc_stage_busy')


class WrongSourceState(SourceBusy):
    sqlstate = '23514'


class Borrowed(literals.ModelConnection):
    """Fixed response seam. No SQL interpreter, selector or product decision."""
    def __init__(self, evidence, log, store, name, pid):
        super().__init__(evidence, log, owner=False, store=store)
        self.name, self.pid = name, pid
        self.tenant = None if name == 'observer' else evidence['seed']['tenant']
        self.row_factory = ack.psycopg.rows.tuple_row
        self.settings = ['read committed', 'UTC', 5000, 4000]
        self.exit_error = None
        self.after_read_exit = None
        self.enter_error = None
        self.exit_count = 0
        self.isfinite_override = None

    def transaction(self):
        resource = self
        class Scope:
            def __enter__(inner):
                resource.log.append(('ENTER', resource.name))
                if resource.enter_error is not None: raise resource.enter_error
                inner.saved = (resource.tenant, list(resource.settings))
                resource.active = True
                resource.info.transaction_status = 2
                return inner
            def __exit__(inner, kind, failure, traceback):
                resource.exit_count += 1
                resource.log.append(('EXIT_ATTEMPT', resource.name, kind))
                if resource.exit_error is not None:
                    raise resource.exit_error
                resource.tenant, resource.settings = inner.saved
                resource.active = False
                resource.info.transaction_status = 0
                resource.log.append(('ROLLBACK_RESPONSE' if kind else 'COMMIT_RESPONSE', resource.name))
                if resource.name == 'holder': resource.store['holder_released'] = True
                if resource.name == 'observer' and resource.after_read_exit is not None:
                    resource.after_read_exit()
                return False
        return Scope()

    def close(self):
        self.log.append(('FORBIDDEN_CLOSE', self.name))
        raise AssertionError('borrowed close')
    def rollback(self):
        self.log.append(('FORBIDDEN_ROLLBACK', self.name))
        raise AssertionError('compensating rollback')
    def commit(self):
        self.log.append(('FORBIDDEN_COMMIT', self.name))
        raise AssertionError('standalone commit')
    def reset(self):
        self.log.append(('FORBIDDEN_RESET', self.name))
        raise AssertionError('borrowed reset')

    def execute(self, sql, args=None):
        snapshot = self.store['snapshot']
        answer = None
        if sql.startswith("SELECT current_setting('transaction_isolation'),"):
            answer = [tuple(self.settings)]
        elif sql.startswith('SET TRANSACTION'):
            if 'REPEATABLE READ' in sql: self.settings[0] = 'repeatable read'
            answer = []
        elif "set_config('TimeZone'" in sql:
            self.settings[1] = 'UTC'; answer = []
        elif sql == 'SELECT to_jsonb(x) FROM spine.schema_migrations x ORDER BY version':
            answer = [(deepcopy(r),) for r in snapshot['ledger']]
        elif sql == ("SELECT to_jsonb(x),x.xmin::text FROM spine.event_staging x "
                     "WHERE tenant_id=%s AND (payload->>'page_id'=%s OR payload->>'subject_id'=%s) "
                     "ORDER BY staging_id"):
            answer = [(deepcopy(r['row']), r['xmin']) for r in snapshot['page_staging']]
        elif sql.startswith('SELECT to_jsonb(x),x.xmin::text FROM spine.'):
            table = sql.split('FROM spine.', 1)[1].split(' ', 1)[0]
            answer = list(zip(deepcopy(snapshot['rows'][table]), snapshot['row_xmins'][table]))
        elif sql.startswith('SELECT to_jsonb(x) FROM spine.'):
            table = sql.split('FROM spine.', 1)[1].split(' ', 1)[0]
            answer = [(deepcopy(r),) for r in snapshot['rows'][table]]
        elif 'FROM spine.send_policy' in sql:
            policy = snapshot['selected_policy']; answer = [(deepcopy(policy['value']), policy['version'])]
        elif sql == 'SELECT clock_timestamp()':
            answer = [(NOW,)]
        elif sql.startswith('UPDATE spine.retention_clocks'):
            row = snapshot['rows']['retention_clocks'][0]
            if "expires_at='infinity'" in sql: row['expires_at'] = 'infinity'
            elif "policy_ref='fictional-6055-other-proof'" in sql: row['policy_ref'] = 'fictional-6055-other-proof'
            else: raise AssertionError('unexpected clock mutation seam')
            snapshot['row_xmins']['retention_clocks'] = ['201']
            answer = []
        elif sql.startswith('SELECT isfinite(expires_at)'):
            finite = snapshot['rows']['retention_clocks'][0]['expires_at'] != 'infinity'
            answer = [(finite if self.isfinite_override is None else self.isfinite_override,)]
        elif sql.startswith('SELECT revision,admission FROM spine.page_source_heads'):
            answer = deepcopy(self.store.get('heads', []))
        elif sql.startswith('SELECT spine.pc_admit_subject'):
            answer = [(self.store.get('admission', 0),)]
        elif sql.startswith('SELECT pg_blocking_pids'):
            answer = [(self.store.get('blockers', [203]),)]
        elif sql.startswith('UPDATE spine.escalation_tasks'):
            failure = self.store.get('source_failure', SourceBusy('fictional held subject'))
            self.log.append(('SOURCE_UPDATE', self.name))
            if 'heads_after_source' in self.store:
                self.store['heads'] = deepcopy(self.store['heads_after_source'])
            if failure is not None: raise failure
            answer = []
        elif sql.startswith('SELECT acked_at,acked_by FROM spine.'):
            answer = [self.store.get('flow_pair' if 'paging_deliveries' in sql else 'pair', (NOW, self.evidence['seed']['primary']))]
        elif sql.startswith('SELECT resolved_at FROM spine.escalation_tasks'):
            answer = [(self.store.get('resolved_at'),)]
        if answer is None:
            return super().execute(sql, args)
        self.log.append(('RESPONSE_SQL', self.name, sql, args))
        return SimpleNamespace(fetchone=lambda: deepcopy(answer[0]) if answer else None,
                               fetchall=lambda: deepcopy(answer))


def scenario(case):
    cases = literals.model_cases()
    evidence = json.loads(cases[case]['historical_bytes'])
    inserted = literals.model_insert(evidence['seed'])
    committed = literals.model_current(evidence, inserted, ordinary=True)
    value = dict(format='prepared_atomic_committed_classification_v1', case=case,
        historical_commitments={name: deepcopy(item['retained_historical_commitment']) for name,item in cases.items()},
        current_sources=deepcopy(literals.SOURCES), classifier_insert=inserted,
        commit_response_returned=True, committed=committed)
    store = dict(snapshot=deepcopy(committed), inserted=deepcopy(inserted), heads=[], holder_released=False)
    log = []
    names = ['observer', 'ordinary'] + (['holder','worker','source'] if case == 'absent_head' else [])
    resources = {name: Borrowed(evidence, log, store, name, 201+n) for n,name in enumerate(names)}
    handoff = dict(historical_cases=cases, cutover=value, ordinary=resources['ordinary'],
        observer=resources['observer'], contention={k:resources[k] for k in ('holder','worker','source')}
        if case == 'absent_head' else None)
    return handoff, resources, store, log


@contextmanager
def source_seams():
    # Source-response seams only; no predicate in _cutover/_committed/_ordinary/
    # _observe or the actual consumer is suppressed. Real assembly stays external.
    # Keep the selected adapter's real module/file/profile checks. Only the
    # neutral fixture's product-source response is a finite external seam.
    with mock.patch.object(cut._current, '_sources', return_value=deepcopy(literals.SOURCES)):
        yield


class ConsumerControls(unittest.TestCase):
    def setUp(self):
        self.stack = ExitStack(); self.addCleanup(self.stack.close)
        self.stack.enter_context(source_seams())
        self.journey = self.stack.enter_context(mock.patch.object(ack.journeys.SourceCaptureJourneys,
            'setUp', side_effect=AssertionError('unrelated genesis reached')))

    def make_case(self, case='nonfinite_clock'):
        handoff, resources, store, log = scenario(case)
        instance = ack.AtomicPreparedAck(NAMES[case], prepared_handoff=handoff)
        self.addCleanup(instance.doCleanups)
        return instance, handoff, resources, store, log

    def test_actual_constructor_setup_all_three_bind_original_before_genesis(self):
        for case in NAMES:
            with self.subTest(case=case):
                instance, handoff, resources, store, log = self.make_case(case)
                with mock.patch.object(cut, '_cutover', wraps=cut._cutover) as checked, \
                     mock.patch.object(cut, '_committed', wraps=cut._committed) as committed:
                    instance.setUp()
                self.assertTrue(checked.called); self.assertTrue(committed.called)
                self.assertIs(instance.conn, resources['ordinary'])
                self.assertEqual(instance.tenant, json.loads(handoff['historical_cases'][case]['historical_bytes'])['seed']['tenant'])
                self.assertIsInstance(instance.at, datetime)
                self.assertIsNotNone(instance.at.utcoffset())
                self.assertEqual(instance.root, instance._prepared_state['historical']['seed']['subject'])
                self.assertEqual(instance._prepared_before['row_xmins']['page_ack_contracts'], ['200'])
                self.assertEqual(len(instance._prepared_before['rows']), 17)
                self.assertEqual(resources['observer'].tenant, None)
                self.assertEqual(resources['observer'].settings, ['read committed','UTC',5000,4000])
                self.assertFalse(any('UPDATE ' in str(row) or 'INSERT ' in str(row) for row in log))
        self.journey.assert_not_called()

    def test_missing_mismatched_closed_handoff_refuses_before_resource_action(self):
        for case in NAMES:
            instance = ack.AtomicPreparedAck(NAMES[case])
            with self.assertRaises(cut._data.WitnessRefused): instance.setUp()
        for change in (lambda h: h.update(extra=True), lambda h: h.pop('cutover'),
                       lambda h: h['cutover'].update(case='absent_head'),
                       lambda h: h.update(contention={})):
            instance, handoff, resources, store, log = self.make_case()
            change(handoff)
            with self.assertRaises(cut._data.WitnessRefused): instance.setUp()
            self.assertEqual(log, [])
            self.assertFalse(hasattr(instance,'conn'))
        instance, handoff, resources, store, log = self.make_case('absent_head')
        handoff['contention'].pop('worker')
        with self.assertRaises(cut._data.WitnessRefused): instance.setUp()
        self.assertEqual(log, [])
        self.journey.assert_not_called()

    def test_unmapped_handoff_refuses_and_rebound_instance_refuses(self):
        handoff, resources, store, log = scenario('nonfinite_clock')
        instance = ack.AtomicPreparedAck(FIRST, prepared_handoff=handoff)
        with self.assertRaises(cut._data.WitnessRefused): instance.setUp()
        self.assertEqual(log, [])
        for attribute in ('conn','tenant','_prepared_state','_prepared_bound'):
            instance, handoff, resources, store, log = self.make_case()
            setattr(instance, attribute, 'fictional prior binding')
            with self.assertRaises(cut._data.WitnessRefused): instance.setUp()
            self.assertEqual(log, [])

    def test_input_companion_xmin_support_and_source_causes_are_not_bypassed(self):
        changes = [
            lambda h,r,s: h['historical_cases']['nonfinite_clock']['retained_historical_commitment'].update(SHA256='0'*64),
            lambda h,r,s: s['snapshot']['row_xmins']['page_ack_contracts'].__setitem__(0,'999'),
            lambda h,r,s: s['snapshot']['rows']['page_ack_contracts'][0].update(backup_ref='fictional-wrong'),
        ]
        for change in changes:
            instance,handoff,resources,store,log = self.make_case()
            change(handoff,resources,store)
            with self.assertRaises(cut._data.WitnessRefused): instance.setUp()
            self.assertFalse(hasattr(instance,'conn'))
        instance,handoff,resources,store,log = self.make_case()
        with mock.patch.object(ack,'_PREPARED_ADAPTER_SHA256','0'*64), \
             self.assertRaises(cut._data.WitnessRefused): instance.setUp()
        instance,handoff,resources,store,log = self.make_case()
        with mock.patch.object(resources['observer'],'execute',wraps=resources['observer'].execute) as execute:
            original = execute.side_effect
            def late(sql,args=None):
                if sql == 'SELECT clock_timestamp()':
                    return SimpleNamespace(fetchone=lambda: (datetime.fromisoformat('2026-01-01T02:05:00+00:00'),))
                return resources['observer'].__class__.execute(resources['observer'],sql,args)
            execute.side_effect = late
            with self.assertRaisesRegex(cut._data.WitnessRefused,'support elapsed'): instance.setUp()
        self.journey.assert_not_called()

    def test_actual_resource_preconditions_and_distinct_backends(self):
        mutations = [
            lambda r: setattr(r['ordinary'],'autocommit',False),
            lambda r: setattr(r['ordinary'].info,'transaction_status',3),
            lambda r: setattr(r['ordinary'],'tenant',None),
            lambda r: setattr(r['observer'],'tenant','fictional-unrelated'),
            lambda r: setattr(r['ordinary'],'role','fictional-owner'),
            lambda r: setattr(r['ordinary'],'bypass',True),
            lambda r: setattr(r['ordinary'],'force_rls',False),
            lambda r: setattr(r['ordinary'],'owns_schema',True),
            lambda r: r['ordinary'].database.update(oid='999'),
            lambda r: setattr(r['ordinary'],'pid',r['observer'].pid),
            lambda r: setattr(r['ordinary'],'row_factory',object()),
        ]
        for change in mutations:
            instance,handoff,resources,store,log = self.make_case()
            change(resources)
            with self.assertRaises(cut._data.WitnessRefused): instance.setUp()
            self.assertFalse(hasattr(instance,'conn'))
        instance,handoff,resources,store,log = self.make_case()
        handoff['observer'] = handoff['ordinary']
        with self.assertRaises(cut._data.WitnessRefused): instance.setUp()
        self.assertEqual(log,[])

    def test_post_preread_setting_drift_each_simultaneous_resource_refuses_without_repair(self):
        changes = [
            lambda r: setattr(r,'autocommit',False),
            lambda r: setattr(r.info,'transaction_status',3),
            lambda r: r.settings.__setitem__(0,'serializable'),
            lambda r: r.settings.__setitem__(1,'Europe/London'),
            lambda r: r.settings.__setitem__(2,0),
            lambda r: r.settings.__setitem__(2,5001),
            lambda r: r.settings.__setitem__(3,0),
            lambda r: r.settings.__setitem__(3,4001),
            lambda r: r.settings.__setitem__(2,1),
        ]
        for name in ('ordinary','observer','holder','worker','source'):
            for number, change in enumerate(changes):
                with self.subTest(resource=name,setting=number):
                    instance,handoff,resources,store,log = self.make_case('absent_head')
                    resources['observer'].after_read_exit = lambda: change(resources[name])
                    with self.assertRaises(cut._data.WitnessRefused): instance.setUp()
                    self.assertFalse(hasattr(instance,'conn'))
                    self.assertTrue(any(row[0]=='COMMIT_RESPONSE' and row[1]=='observer' for row in log))
                    self.assertFalse(any(row[0].startswith('FORBIDDEN') for row in log))
                    self.assertFalse(any('UPDATE ' in str(row) for row in log))
                    self.assertNotIn('runtime_custody',instance._prepared_state)

    def test_post_preread_backend_role_context_and_sources_drift_refuses(self):
        for change in (lambda r: setattr(r,'pid',999),lambda r: setattr(r,'role','fictional-owner'),
                       lambda r: setattr(r,'tenant','fictional-unrelated')):
            instance,handoff,resources,store,log = self.make_case()
            resources['observer'].after_read_exit = lambda: change(resources['observer'])
            with self.assertRaises(cut._data.WitnessRefused): instance.setUp()
            self.assertFalse(hasattr(instance,'conn'))
        instance,handoff,resources,store,log = self.make_case()
        resources['observer'].after_read_exit = lambda: cut._current._sources.return_value.update(extra=True)
        with self.assertRaises(cut._data.WitnessRefused): instance.setUp()
        cut._current._sources.return_value = deepcopy(literals.SOURCES)

    def reader_product(self, case, resources, store, log, mutate=None, kind=None, constraint=None, cause=True, cause_type=RefusalCause):
        expected_kind = ack.delivery.Unconfigured if case == 'nonfinite_clock' else ack.delivery.Conflict
        expected_constraint = 'paging_ack_unconfigured' if case == 'nonfinite_clock' else 'paging_ack_binding'
        def call(conn, **arguments):
            self.assertIs(conn,resources['ordinary'])
            self.assertIsInstance(arguments['at'],datetime)
            try:
                with conn.transaction():
                    if cause:
                        raise (kind or expected_kind)('fictional product refusal') from cause_type(constraint or expected_constraint)
                    raise (kind or expected_kind)('fictional product refusal')
            finally:
                if mutate is not None: mutate()
        return call

    def test_actual_reader_methods_keep_corruption_exact_chain_and_nonmutation(self):
        for case in ('nonfinite_clock','finite_policy_mismatch'):
            instance,handoff,resources,store,log = self.make_case(case)
            instance.setUp()
            with mock.patch.object(ack.delivery,'acknowledge_delivery',
                    side_effect=self.reader_product(case,resources,store,log)) as product:
                getattr(instance,NAMES[case])()
            product.assert_called_once()
            self.assertIn(('ROLLBACK_RESPONSE','ordinary'),log)
            self.assertFalse(any(row[0].startswith('FORBIDDEN') for row in log))
            self.assertTrue(any('SELECT isfinite(expires_at)' in str(row) for row in log))
            if case == 'nonfinite_clock':
                self.assertEqual(store['snapshot']['rows']['retention_clocks'][0]['expires_at'],'infinity')
            else:
                self.assertEqual(store['snapshot']['rows']['retention_clocks'][0]['policy_ref'],'fictional-6055-other-proof')
            clocks = instance._prepared_clock_companion()
            clocks['retention_clocks']['row']['tenant_id'] = 'fictional-copy-only'
            self.assertEqual(instance._prepared_state['historical']['seed']['tenant'],instance.tenant)

    def test_actual_reader_methods_discriminate_chain_and_preservation_negatives(self):
        for case in ('nonfinite_clock','finite_policy_mismatch'):
            changes = [
                ('constraint',None,dict(constraint='paging_ack_live')),
                ('cause',None,dict(cause=False)),
                ('sqlstate',None,dict(cause_type=WrongStateCause)),
                ('class',None,dict(kind=ack.delivery.Expired)),
                ('clock',lambda r,s: s['snapshot']['rows']['retention_clocks'][0].update(state='fictional-mutant'),{}),
                ('companion_xmin',lambda r,s: s['snapshot']['row_xmins']['page_ack_contracts'].__setitem__(0,'999'),{}),
                ('seven_pages',lambda r,s: s['snapshot']['rows']['pages'][0].update(acked_by='fictional-mutant'),{}),
                ('neutral_operator',lambda r,s: s['snapshot']['rows']['operators'][0].update(active=False),{}),
                ('neutral_xmin',lambda r,s: s['snapshot']['row_xmins']['operators'].__setitem__(0,'999'),{}),
                ('ledger',lambda r,s: s['snapshot']['ledger'][0].update(file_sha256='0'*64),{}),
                ('policy',lambda r,s: s['snapshot']['selected_policy'].update(version=999),{}),
                ('staging',lambda r,s: s['snapshot']['page_staging'].clear(),{}),
                ('writer_idle',lambda r,s: setattr(r['ordinary'].info,'transaction_status',3),{}),
                ('writer_role',lambda r,s: setattr(r['ordinary'],'role','fictional-owner'),{}),
            ]
            for label,mutation,arguments in changes:
                with self.subTest(case=case,cause=label):
                    instance,handoff,resources,store,log = self.make_case(case)
                    instance.setUp()
                    mutate = (lambda: mutation(resources,store)) if mutation is not None else None
                    with mock.patch.object(ack.delivery,'acknowledge_delivery',side_effect=
                            self.reader_product(case,resources,store,log,mutate=mutate,**arguments)) as product:
                        with self.assertRaises((AssertionError,cut._data.WitnessRefused,ack.delivery.Expired)):
                            getattr(instance,NAMES[case])()
                    product.assert_called_once()
        instance,handoff,resources,store,log = self.make_case()
        instance.setUp();resources['ordinary'].isfinite_override=True
        with mock.patch.object(ack.delivery,'acknowledge_delivery') as product:
            with self.assertRaises(AssertionError): getattr(instance,NAMES['nonfinite_clock'])()
            product.assert_not_called()

    def test_unmapped_atomic_and_actual_configured_alias_without_constructor_metadata(self):
        self.journey.side_effect = None
        calls=[]
        def genesis_boundary(instance):
            calls.append(instance)
            instance._initialize_runtime_custody()
            instance.conn=SimpleNamespace(execute=mock.Mock())
            instance.tenant='00000000-0000-4000-8000-000000009991'
            instance.handle='fictional-configured-primary'
            # Operator fixture is part of this controlled external genesis boundary.
            instance.add_operator=mock.Mock()
        self.journey.side_effect = genesis_boundary
        class Configured(ConfiguredPreparationFixture,unittest.TestCase):
            def runTest(self): pass
        for instance in (ack.AtomicPreparedAck(FIRST),Configured()):
            self.addCleanup(instance.doCleanups)
            if isinstance(instance,Configured): self.assertFalse(hasattr(instance,'_prepared_handoff'))
            instance.setUp()
            self.assertEqual(instance.primary,instance.handle)
            self.assertEqual(instance.backup,'fictional-ack-backup')
            instance.add_operator.assert_called_once()
            statements=[call.args[0] for call in instance.conn.execute.call_args_list]
            self.assertIn("SET statement_timeout='5s'",statements)
            self.assertIn("SET lock_timeout='4s'",statements)
            self.assertFalse(hasattr(instance,'_prepared_state'))
        self.assertEqual(len(calls),2)


class ControlledParticipant:
    """No real native thread. Actual guard owns this fictional participant."""
    def __init__(self, *, target, daemon):
        self.target,self.daemon=target,daemon
        self.ident=None;self.alive=False
        self.log=[];self.join_failure=None;self.keep_alive=False
    def start(self):
        self.ident=1;self.alive=True;self.log.append('start')
    def is_alive(self): return self.alive
    def join(self, timeout):
        self.log.append('join')
        if self.join_failure is not None: raise self.join_failure
        if not self.keep_alive:
            self.target();self.alive=False


class HolderControls(unittest.TestCase):
    @contextmanager
    def owned_model(self):
        # Local class borrows actual callable bodies, never inherits Atomic tests.
        # It has its own sticky class state and retained fake db_util object.
        class Case(ConfiguredPreparationFixture,unittest.TestCase):
            _set_up_prepared_case=ack.AtomicPreparedAck._set_up_prepared_case
            _prepared_resources=ack.AtomicPreparedAck._prepared_resources
            _prepared_observation=ack.AtomicPreparedAck._prepared_observation
            _prepared_preread=ack.AtomicPreparedAck._prepared_preread
            _prepared_clock_companion=ack.AtomicPreparedAck._prepared_clock_companion
            test_absent_head_key_serializes_first_ack_and_generic_capture_tries_only=ack.AtomicPreparedAck.test_absent_head_key_serializes_first_ack_and_generic_capture_tries_only
            ack=ack.AtomicPreparedAck.ack
        handoff,resources,store,log=scenario('absent_head')
        case=Case(NAMES['absent_head']);case._prepared_handoff=handoff
        case._outcome=unittest.case._Outcome(unittest.TestResult())
        fake_resource=SimpleNamespace(DSN='fictional-original')
        payload=b'fictional class resource leaf'
        manifest=dict(basis='7d9185acef112b0da5b3123350f9de6e9428066c',
            numeric_versions=[f'{n:04d}' for n in range(1,139)],
            leaves=[dict(path='fictional-leaf',SHA256=hashlib.sha256(payload).hexdigest())])
        file=SimpleNamespace(read_text=lambda:json.dumps(manifest),read_bytes=lambda:payload)
        environment=dict(PREPARED_ACK_6047_AUTHORIZED='isolated-qualification',
            PREPARED_ACK_6047_DSN='fictional-borrowed',PREPARED_ACK_6047_COMPOSITION='fictional-manifest',
            CONFIGURED_PAGING_6063_AUTHORIZED='isolated-qualification',
            CONFIGURED_PAGING_6063_INSTALLER_DSN='fictional-installer')
        participants=[]
        def participant(**kwargs):
            item=ControlledParticipant(**kwargs);participants.append(item)
            original_join=item.join
            def joined(timeout):
                log.append(('JOIN',store['holder_released']))
                self.assertTrue(store['holder_released'],'join before actual holder exit response')
                return original_join(timeout)
            item.join=joined
            return item
        def product(conn, **arguments):
            self.assertIs(conn,resources['worker'])
            self.assertIsNone(arguments['at'])
            self.assertTrue(store['holder_released'])
            with conn.transaction():
                store['heads']=[(1,'legacy_unqualified')]
                store['pair']=(NOW,case.primary)
                store['flow_pair']=store['pair']
                if store.get('after_product') is not None: store['after_product']()
                return dict(phase='acknowledged')
        with source_seams(),mock.patch.object(ack,'db_util',fake_resource), \
             mock.patch.dict(ack.os.environ,environment), \
             mock.patch.object(ack.rt._shutdown.threading,'Thread',side_effect=participant), \
             mock.patch.object(ack.delivery,'acknowledge_delivery',side_effect=product):
            with mock.patch.object(ack,'Path',return_value=file):
                Case.setUpClass()  # Actual registration of guarded DSN restoration.
            case.setUp()
            try:
                yield case,resources,store,log,participants,fake_resource
            finally:
                if Case._unresolved_runtime_fixture is None:
                    case.doCleanups();Case.doClassCleanups()
                # Unknown model remains retained: no reset/reap/close/DSN cleanup.
                # The outer mock restores only the module reference to db_util;
                # this fake resource and class still hold their unchanged debt.

    def test_actual_method30_normal_source_rollback_and_holder_exit_before_actual_guard_join(self):
        with self.owned_model() as (case,resources,store,log,threads,resource):
            getattr(case,NAMES['absent_head'])()
            self.assertFalse(threads[0].daemon)
            self.assertEqual(threads[0].log,['start','join'])
            source=next(i for i,x in enumerate(log) if x[:2]==('ROLLBACK_RESPONSE','source'))
            holder=next(i for i,x in enumerate(log) if x[:2]==('COMMIT_RESPONSE','holder'))
            join=next(i for i,x in enumerate(log) if x[0]=='JOIN')
            self.assertLess(source,holder);self.assertLess(holder,join)
            self.assertEqual(resources['holder'].exit_count,1)
            self.assertEqual(resources['source'].exit_count,1)
            self.assertFalse(any(x[0].startswith('FORBIDDEN') for x in log))
            self.assertFalse(any('READ ONLY' in str(x) and x[1:2]==('holder',) for x in log))
            self.assertEqual(case._prepared_state['runtime_custody']['guard'].resources,[])
        self.assertEqual(resource.DSN,'fictional-original')

    def test_body_assertion_and_BaseException_roll_back_holder_before_join(self):
        for failure in (AssertionError('fictional assertion'),KeyboardInterrupt('fictional interruption')):
            with self.owned_model() as (case,resources,store,log,threads,resource):
                original=resources['holder'].execute
                def execute(sql,args=None):
                    if sql.startswith('SELECT spine.pc_admit_subject'): raise failure
                    return original(sql,args)
                with mock.patch.object(resources['holder'],'execute',side_effect=execute):
                    with self.assertRaises(type(failure)) as raised: getattr(case,NAMES['absent_head'])()
                self.assertIs(raised.exception,failure)
                self.assertIn(('ROLLBACK_RESPONSE','holder'),log)
                self.assertEqual(resources['holder'].exit_count,1)
                self.assertFalse(threads)  # Failure before launch still releases the real scope.
        for failure in (AssertionError('held assertion'),KeyboardInterrupt('held interruption')):
            with self.owned_model() as (case,resources,store,log,threads,resource):
                original=resources['ordinary'].execute
                def execute(sql,args=None):
                    if sql.startswith('SELECT pg_blocking_pids'): raise failure
                    return original(sql,args)
                with mock.patch.object(resources['ordinary'],'execute',side_effect=execute):
                    with self.assertRaises(type(failure)) as raised: getattr(case,NAMES['absent_head'])()
                self.assertIs(raised.exception,failure)
                self.assertEqual(threads[0].log,['start','join'])
                self.assertIn(('ROLLBACK_RESPONSE','holder'),log)
                self.assertTrue(store['holder_released'])

    def test_uncertain_holder_and_source_exit_stops_before_join_and_preserves_registered_cleanup(self):
        for name in ('holder','source'):
            with self.owned_model() as (case,resources,store,log,threads,resource):
                failure=KeyboardInterrupt('fictional lost '+name+' exit')
                resources[name].exit_error=failure
                with self.assertRaises(ack.rt._shutdown._UnknownReap) as raised:
                    getattr(case,NAMES['absent_head'])()
                stop=raised.exception
                self.assertIs(type(case)._unresolved_runtime_fixture,stop)
                self.assertIs(stop.case,case)
                self.assertIs(stop.failures[0][1],failure)
                self.assertTrue(case._outcome.result.shouldStop)
                self.assertEqual(threads[0].log,['start'])
                self.assertEqual(resources[name].exit_count,1)
                self.assertEqual(resources['holder'].exit_count,1 if name=='holder' else 0)
                self.assertEqual(resource.DSN,'fictional-borrowed')
                for cleanup in (case.doCleanups,type(case).doClassCleanups,type(case).setUpClass):
                    with self.assertRaises(ack.rt._shutdown._UnknownReap) as later: cleanup()
                    self.assertIs(later.exception,stop)
                self.assertEqual(resource.DSN,'fictional-borrowed')
                self.assertFalse(any(x[0]=='JOIN' or x[0].startswith('FORBIDDEN') for x in log))
                custody=case._prepared_state['runtime_custody']
                self.assertIs(custody['guard'],stop.fixture)
                self.assertIs(custody['thread'],threads[0])
                self.assertIs(case._prepared_state['resources']['holder'],resources['holder'])
                self.assertIsNotNone(custody['holder_transaction'])
                self.assertIsNotNone(custody['source_transaction'])

    def test_unknown_reap_after_known_release_retains_case_and_never_closes_borrowed_resources(self):
        for mode in ('alive','join_failure'):
            with self.owned_model() as (case,resources,store,log,threads,resource):
                real_start=ack.rt._shutdown._FixtureGuard.start
                def start(guard,target):
                    item=real_start(guard,target)
                    if mode=='alive': item.keep_alive=True
                    else: item.join_failure=KeyboardInterrupt('fictional join failure')
                    return item
                with mock.patch.object(ack.rt._shutdown._FixtureGuard,'start',new=start):
                    with self.assertRaises(ack.rt._shutdown._UnknownReap) as raised:
                        getattr(case,NAMES['absent_head'])()
                self.assertTrue(store['holder_released'])
                self.assertIs(raised.exception.case,case)
                self.assertIs(type(case)._unresolved_runtime_fixture,raised.exception)
                self.assertEqual(threads[0].log,['start','join'])
                self.assertEqual(resource.DSN,'fictional-borrowed')
                self.assertFalse(any(x[0].startswith('FORBIDDEN') for x in log))

    def test_wrong_blocker_pid_reaches_actual_bounded_wait_assertion(self):
        with self.owned_model() as (case,resources,store,log,threads,resource):
            store['blockers']=[999]
            with mock.patch.object(ack.time,'monotonic',side_effect=[0,4]):
                with self.assertRaisesRegex(AssertionError,'actual matching blocker not observed'):
                    getattr(case,NAMES['absent_head'])()
            self.assertIn(('ROLLBACK_RESPONSE','holder'),log)
            self.assertEqual(threads[0].log,['start','join'])

    def test_uncertain_holder_exit_preserves_body_error_and_event_is_not_release(self):
        with self.owned_model() as (case,resources,store,log,threads,resource):
            primary=AssertionError('fictional held-body assertion')
            secondary=KeyboardInterrupt('fictional lost holder response')
            resources['holder'].exit_error=secondary
            event=SimpleNamespace(set=mock.Mock())
            event.set()  # A released local event cannot release the database scope.
            original=resources['ordinary'].execute
            def execute(sql,args=None):
                if sql.startswith('SELECT pg_blocking_pids'): raise primary
                return original(sql,args)
            with mock.patch.object(resources['ordinary'],'execute',side_effect=execute):
                with self.assertRaises(ack.rt._shutdown._UnknownReap) as raised:
                    getattr(case,NAMES['absent_head'])()
            self.assertIs(raised.exception.primary,primary)
            self.assertIs(raised.exception.failures[0][1],secondary)
            self.assertFalse(store['holder_released'])
            self.assertEqual(threads[0].log,['start'])
            event.set.assert_called_once_with()

    def test_actual_worker_BaseException_survives_known_reap(self):
        with self.owned_model() as (case,resources,store,log,threads,resource):
            failure=KeyboardInterrupt('fictional owned call failure')
            def interrupt(): raise failure
            store['after_product']=interrupt
            with self.assertRaises(KeyboardInterrupt) as raised:
                getattr(case,NAMES['absent_head'])()
            self.assertIs(raised.exception,failure)
            self.assertIsNone(type(case)._unresolved_runtime_fixture)
            self.assertEqual(threads[0].log,['start','join'])
            self.assertTrue(store['holder_released'])
            self.assertIn(('ROLLBACK_RESPONSE','worker'),log)

    def test_actual_method30_original_assertion_causes(self):
        for label,mutate in (
            ('initial_head',lambda s:s.update(heads=[(1,'legacy_unqualified')])),
            ('admission',lambda s:s.update(admission=1)),
            ('source_return',lambda s:s.update(source_failure=None)),
            ('source_wrong',lambda s:s.update(source_failure=RuntimeError('fictional unexpected source error'))),
            ('source_constraint',lambda s:s.update(source_failure=WrongSourceConstraint('fictional wrong constraint'))),
            ('source_sqlstate',lambda s:s.update(source_failure=WrongSourceState('fictional wrong state'))),
            ('head_while_held',lambda s:s.update(heads_after_source=[(1,'legacy_unqualified')])) ,
            ('final_head',lambda s:s.update(after_product=lambda:s.update(heads=[(2,'legacy_unqualified')]))),
            ('pair',lambda s:s.update(after_product=lambda:s.update(flow_pair=(NOW,'fictional-wrong')))),
            ('primary',lambda s:s.update(after_product=lambda:s.update(pair=(NOW,'fictional-wrong')))),
            ('time',lambda s:s.update(after_product=lambda:s.update(pair=(datetime.fromisoformat('2026-01-01T00:00:08+00:00'),'fictional-legacy-primary')))),
            ('duty',lambda s:s.update(after_product=lambda:s.update(resolved_at=NOW))),
        ):
            with self.subTest(cause=label),self.owned_model() as (case,resources,store,log,threads,resource):
                mutate(store)
                with self.assertRaises((AssertionError,RuntimeError)):
                    getattr(case,NAMES['absent_head'])()
                self.assertFalse(any(x[0].startswith('FORBIDDEN') for x in log))


class ConsumerStaticBoundaries(unittest.TestCase):
    def test_actual_sparse_consumer_keeps_closed_handoff_and_fixed_custody_calls(self):
        # Finite source contract only, never semantic execution/installation proof.
        import ast
        tree=ast.parse(Path(ack.__file__).read_bytes())
        atomic=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='AtomicPreparedAck')
        tests=[n.name for n in atomic.body if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')]
        # Preserve the ordered34 originals and exactly two current-issued supplements.
        self.assertEqual(tuple(tests), (
            'test_first_ack_all_four_subjects_preserves_binding_and_source_duty',
            'test_replay_preserves_original_pair_fact_capture_and_ignores_future_id',
            'test_actor_replay_precedence_expired_then_inactive_then_conflict',
            'test_no_flow_is_unconfigured_and_does_not_legacy_ack',
            'test_nonfinite_current_clock_after_prepare_is_unconfigured_and_atomic',
            'test_finite_current_clock_policy_mismatch_remains_conflict_and_atomic',
            'test_backup_actor_only_and_post_ack_step_has_no_port_act',
            'test_commit_loss_replay_and_rollback_fault_are_real_transactions',
            'test_direct_flow_only_ack_refuses_atomically',
            'test_samepair_and_noop_root_updates_do_not_emit_again',
            'test_stage_insert_identity_contention_refuses_before_any_ack',
            'test_capture_stage_identity_is_admitted_before_final_ack',
            'test_existing0131_rekey_refuses_and_fold_flip_remains',
            'test_normal_call_masks_inherited_witness',
            'test_eh_mirror_changes_page_status_only_without_episode_capture',
            'test_direct_page_update_missing_eh_enclosure_refuses_nowait',
            'test_source_head_wait_occurs_before_fresh_decision',
            'test_typed_outcome_unknown_task_birth_uses_independent_expected_value',
            'test_manual_contact_is_not_proxy_ack_and_current_backup_can_answer',
            'test_committed_submitting_claim_survives_ack_and_token_fenced_completion',
            'test_release_after_current_clock_expiry_refuses_without_partial_ack',
            'test_actor_retired_during_admission_is_rechecked',
            'test_relation_and_literal_fk_waits_precede_decision_including_card_free',
            'test_committed_stage_conflict_refuses_without_replacement_id',
            'test_identity_uuid_is_v5_and_bigint_namespace_does_not_block_it',
            'test_legacy_root_ack_cannot_be_promoted_into_prepared_history',
            'test_read_prepare_replay_and_step_redact_after_joined_expiry',
            'test_direct_expected_and_unexpected_deferred_commit_failure_roll_back',
            'test_earlier_capture_unique_stage_guard_order_without_inventing_collision',
            'test_absent_head_key_serializes_first_ack_and_generic_capture_tries_only',
            'test_stale_only_transition_never_emits_ack_or_cancels_ready',
            'test_each_real_write_boundary_failure_rolls_back_the_join',
            'test_explicit_fictional_time_preserves_exact_pair_and_refuses_regression',
            'test_invalid_fictional_witness_is_rejected_without_partial_ack',
            'test_current_issued_clock_infinity_rewrite_is_refused_atomically',
            'test_current_issued_clock_finite_policy_rewrite_is_refused_atomically',
        ))
        self.assertTrue(set(NAMES.values())<=set(tests))
        method=next(n for n in atomic.body if isinstance(n,ast.FunctionDef) and n.name==NAMES['absent_head'])
        calls=[n.func.attr for n in ast.walk(method) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)]
        for forbidden in ('connect','close','rollback','commit','reset','shutdown','release_on_exit','own'):
            self.assertNotIn(forbidden,calls)
        self.assertIn('threaded_fixture',calls);self.assertIn('start',calls)
        strings=[n.value for n in ast.walk(method) if isinstance(n,ast.Constant) and isinstance(n.value,str)]
        self.assertFalse(any('READ ONLY' in value or 'DELETE ' in value or 'DISABLE ' in value for value in strings))
