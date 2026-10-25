"""6047 source-first prospective tests. ALL UNRUN; no self-bootstrapping DB.

Separate qualification supplies an owned exact public132 + selected133-138 +
command/R302/capture/ACK composition. Actual product calls and PostgreSQL rows
are the oracle. No copied implementation, approving callback, trigger disabling,
permission mock, test inheritance, old138 acceptance or physical reach claim.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import time
import unittest
from unittest import mock
import uuid

import psycopg
from packages.spine import paging_delivery as delivery
from packages.spine.paging import sweep_pages
from packages.spine.tests import db_util, test_command_runtime as rt
from packages.spine.tests import test_source_capture_journeys as journeys
from qualification import prepared_atomic_cutover as _prepared
from packages.spine.tests import paging_preparation_fixture_support as preparation
from packages.spine.tests.paging_delivery_test_support import (
    FictionalPort, InterruptedCall, TransactionFault,
)


_PREPARED_METHOD_CASES = {
    'test_nonfinite_current_clock_after_prepare_is_unconfigured_and_atomic': 'nonfinite_clock',
    'test_finite_current_clock_policy_mismatch_remains_conflict_and_atomic': 'finite_policy_mismatch',
    'test_absent_head_key_serializes_first_ack_and_generic_capture_tries_only': 'absent_head',
}
_PREPARED_ADAPTER_SHA256 = '3cabeaeb10b381181a322dbc9b791f17fcd2c44e0dc8a20428651d1819e8dbf7'


class AtomicPreparedAck(rt._RuntimeFixtureCustody, unittest.TestCase):
    """Borrow named fixture methods, never its tests or automatic DB startup."""
    def __init__(self, methodName='runTest', *, prepared_handoff=None, current_installer=None):
        super().__init__(methodName)
        if prepared_handoff is not None and current_installer is not None:
            raise AssertionError('current installer cannot replace prepared historical handoff resources')
        self._prepared_handoff = prepared_handoff
        self._current_installer = current_installer  # Borrowed; never a cleanup callback.
        self._current_settings_binding = None
        self._current_installer_observation = None

    @classmethod
    def setUpClass(cls):
        cls._check_runtime_custody()
        if os.environ.get('PREPARED_ACK_6047_AUTHORIZED') != 'isolated-qualification':
            raise RuntimeError('6047 is UNRUN: separate isolated qualification required')
        patcher = mock.patch.object(db_util, 'DSN', os.environ['PREPARED_ACK_6047_DSN'])
        patcher.start()
        cls.addClassCleanup(cls._close_runtime_class_resource, patcher.stop)
        # This file describes what the external qualifier actually composed.
        # There is no fallback to an arbitrary installed schema or old H128.
        manifest = json.loads(Path(os.environ['PREPARED_ACK_6047_COMPOSITION']).read_text())
        if manifest['basis'] != '7d9185acef112b0da5b3123350f9de6e9428066c':
            raise AssertionError('exact public132 basis required')
        if manifest['numeric_versions'] != [f'{n:04d}' for n in range(1, 139)]:
            raise AssertionError('public132 then selected133-138 required')
        for leaf in manifest['leaves']:
            if hashlib.sha256(Path(leaf['path']).read_bytes()).hexdigest() != leaf['SHA256']:
                raise AssertionError('qualification source drift: '+leaf['path'])

    add_operator = journeys.SourceCaptureJourneys.add_operator
    login = journeys.SourceCaptureJourneys.login
    new_client = journeys.SourceCaptureJourneys.new_client
    @contextmanager
    def connection(self):
        with journeys.SourceCaptureJourneys.connection(self) as conn:
            conn.execute("SET statement_timeout='5s'")
            conn.execute("SET lock_timeout='4s'")
            yield conn

    post_holds = journeys.SourceCaptureJourneys.post_holds
    intent = journeys.SourceCaptureJourneys.intent
    _copy_seed_graph = journeys.SourceCaptureJourneys._copy_seed_graph
    _ordinary = journeys.SourceCaptureJourneys._ordinary
    _quarantine = journeys.SourceCaptureJourneys._quarantine
    _high_need = journeys.SourceCaptureJourneys._high_need
    _ratify = journeys.SourceCaptureJourneys._ratify
    _web = journeys.SourceCaptureJourneys._web
    _discover = journeys.SourceCaptureJourneys._discover
    _handoff_sweep = journeys.SourceCaptureJourneys._handoff_sweep
    _fold = journeys.SourceCaptureJourneys._fold

    def setUp(self):
        type(self)._check_runtime_custody()
        case = _PREPARED_METHOD_CASES.get(self._testMethodName)
        handoff = getattr(self, '_prepared_handoff', None)
        if case is not None:
            _prepared._REQUIRE(handoff is not None, 'explicit historical prepared handoff required')
            self._set_up_prepared_case(case=case)
            return
        _prepared._REQUIRE(handoff is None, 'historical handoff only for original methods5/6/30')
        # ConfiguredPreparationFixture aliases this method without this constructor.
        journeys.SourceCaptureJourneys.setUp(self)
        self.conn.execute("SET statement_timeout='5s'")
        self.conn.execute("SET lock_timeout='4s'")
        self.primary, self.backup = self.handle, 'fictional-ack-backup'
        self.add_operator(str(uuid.uuid4()), self.backup)
        self.conn.execute('UPDATE spine.oncall_contacts SET contact_ref=%s WHERE tenant_id=%s',
                          (self.primary, self.tenant))

    def _set_up_prepared_case(self, *, case):
        """Borrow explicit resources before any unrelated genesis; ALL UNRUN."""
        type(self)._check_runtime_custody()
        _prepared._REQUIRE(not any(hasattr(self, k) for k in
            ('conn', 'tenant', '_prepared_state', '_prepared_bound')), 'prepared case cannot be rebound or reused')
        handoff = self._prepared_handoff
        _prepared._REQUIRE(type(handoff) is dict and set(handoff) == {
            'historical_cases', 'cutover', 'ordinary', 'observer', 'contention'}, 'closed prepared handoff required')
        _prepared._REQUIRE(_PREPARED_METHOD_CASES.get(self._testMethodName) == case and
            type(handoff['cutover']) is dict and handoff['cutover'].get('case') == case,
            'original method and selected prepared case must match')
        historical, cutover = _prepared._cutover(handoff['historical_cases'], handoff['cutover'])
        fields = _prepared.prepared_atomic_fields(handoff['historical_cases'], cutover)
        cases = {name: dict(historical_bytes=item['historical_bytes'],
            expected_historical_source_context=_prepared._data._json_copy(item['expected_historical_source_context']),
            retained_historical_commitment=_prepared._data._json_copy(item['retained_historical_commitment']))
            for name, item in handoff['historical_cases'].items()}
        resources = dict(ordinary=handoff['ordinary'], observer=handoff['observer'])
        contention = handoff['contention']
        if case == 'absent_head':
            _prepared._REQUIRE(type(contention) is dict and set(contention) == {'holder', 'worker', 'source'},
                'absent-head case requires three explicit ordinary resources')
            resources.update(contention)
        else:
            _prepared._REQUIRE(contention is None, 'reader cases accept no contention resources')
        _prepared._REQUIRE(len({id(c) for c in resources.values()}) == len(resources),
            'distinct borrowed connection objects required')
        self._initialize_runtime_custody()  # Empty case stack; no borrowed close callbacks.
        self._prepared_state = dict(case=case, historical_cases=cases, historical=historical,
            cutover=cutover, fields=fields, resources=resources, observations=None,
            sources=cutover['current_sources'])
        before = self._prepared_preread()
        self.conn = resources['ordinary']
        for name in ('tenant', 'page', 'kind', 'root', 'primary', 'backup', 'clock', 'ack_seconds'):
            setattr(self, name, fields[name])
        for name in ('at', 'deadline', 'expiry'):
            setattr(self, name, _prepared._data._time(fields[name]))
        self._prepared_before = before
        self._prepared_bound = True

    def _prepared_resources(self):
        """Actual fixed resource observations; no setting/tenant repair or close."""
        state = self._prepared_state
        _prepared._REQUIRE(_prepared.__name__ == 'qualification.prepared_atomic_cutover' and
            hashlib.sha256(Path(_prepared.__file__).read_bytes()).hexdigest() == _PREPARED_ADAPTER_SHA256,
            'exact separately frozen prepared adapter required')
        _prepared._REQUIRE(_prepared._sources() == state['sources'], 'prepared consumer source drift')
        seed = state['historical']['seed']
        database = state['historical']['fresh']['authority']['database']
        observations, pids, backends = {}, set(), set()
        for name, conn in state['resources'].items():
            _prepared._current._idle(conn)
            _prepared._REQUIRE(conn.row_factory is psycopg.rows.tuple_row, 'default tuple rows required')
            settings = conn.execute("SELECT current_setting('transaction_isolation'),"
                "current_setting('TimeZone'),"
                "(SELECT setting::bigint FROM pg_settings WHERE name='statement_timeout'),"
                "(SELECT setting::bigint FROM pg_settings WHERE name='lock_timeout')").fetchone()
            _prepared._REQUIRE(isinstance(settings, tuple) and len(settings) == 4 and
                settings[:2] == ('read committed', 'UTC') and type(settings[2]) is int and
                type(settings[3]) is int and 0 < settings[3] <= settings[2] <= 5000 and
                settings[3] <= 4000, 'prepared consumer requires existing bounded UTC READ COMMITTED resources')
            tenant = None if name == 'observer' else seed['tenant']
            authority = _prepared._current._authority(conn, tenant)
            _prepared._ordinary(authority, seed, database, tenant)
            backend = authority['backend']
            key = (backend['pid'], backend['started_at'])
            _prepared._REQUIRE(backend['pid'] not in pids and key not in backends,
                'simultaneous prepared resources require distinct actual backends')
            pids.add(backend['pid']); backends.add(key)
            observations[name] = dict(authority=authority, settings=list(settings))
        previous = state['observations']
        _prepared._REQUIRE(previous is None or _prepared._data._same_json(previous, observations),
            'borrowed prepared resource authority or settings drift')
        _prepared._REQUIRE(_prepared._sources() == state['sources'], 'prepared consumer source drift after probes')
        return observations

    def _prepared_observation(self):
        """Neutral 17-slice read, also usable after the deliberate corruption."""
        state = self._prepared_state
        before = self._prepared_resources()
        observed = _prepared._current._observe(state['resources']['observer'],
            state['historical']['seed'], state['sources'])
        expected = dict(before['observer']['authority'], tenant=state['historical']['seed']['tenant'])
        _prepared._REQUIRE(type(observed) is dict and set(observed) == _prepared._data.SNAPSHOT_KEYS and
            observed['read_commit_returned'] is True and
            _prepared._data._same_json(observed['authority'], expected) and
            _prepared._data._same_json(observed['current_source_profile'], state['sources']),
            'same independent ordinary observer and returned read COMMIT required')
        after = self._prepared_resources()
        _prepared._REQUIRE(_prepared._data._same_json(before, after),
            'prepared resources changed across independent read')
        if state['observations'] is None:
            state['observations'] = _prepared._data._json_copy(after)
        return _prepared._data._json_copy(observed)

    def _prepared_preread(self):
        state = self._prepared_state
        _prepared._REQUIRE(_PREPARED_METHOD_CASES.get(self._testMethodName) == state['case'],
            'prepared method/case drift')
        # Revalidate unchanged complete bytes/context/commitments, never corruption.
        historical, checked = _prepared._cutover(state['historical_cases'], state['cutover'])
        _prepared.prepared_atomic_fields(state['historical_cases'], checked)
        observed = self._prepared_observation()
        _prepared._committed(historical, observed, state['sources'], checked['classifier_insert'])
        _prepared._REQUIRE(_prepared._data._time(observed['observed_at']) >=
            _prepared._data._time(checked['committed']['observed_at']), 'consumer preread precedes cutover')
        self._prepared_resources()  # Before binding or the caller's deliberate operation.
        return observed

    def _prepared_clock_companion(self):
        result = {}
        for table, column, identity in (('retention_clocks', 'clock_id', self.clock),
                                       ('page_ack_contracts', 'page_id', self.page)):
            fetched = self.conn.execute('SELECT to_jsonb(x),x.xmin::text FROM spine.'+table+
                ' x WHERE tenant_id=%s AND '+column+'=%s', (self.tenant, identity)).fetchall()
            _prepared._REQUIRE(len(fetched) == 1 and len(fetched[0]) == 2 and
                type(fetched[0][0]) is dict and _prepared._data._xmin_text(fetched[0][1]),
                'one actual original clock/companion row and xmin required')
            result[table] = dict(row=fetched[0][0], xmin=fetched[0][1])
        return _prepared._data._json_copy(result)

    def _prepared_unchanged(self, before, after):
        for key in ('rows', 'row_xmins', 'ledger', 'selected_policy', 'page_staging',
                    'authority', 'current_source_profile', 'read_commit_returned'):
            self.assertTrue(_prepared._data._same_json(before[key], after[key]), key)
        self.assertGreaterEqual(_prepared._data._time(after['observed_at']),
            _prepared._data._time(before['observed_at']))

    def _current_installer_resource(self):
        installer = getattr(self, '_current_installer', None)
        preparation.require(not getattr(self, '_prepared_bound', False),
            'current birth cannot replace a selected prepared consumer')
        observed = preparation.installer_resources(self.conn, installer, tenant=self.tenant)
        previous = getattr(self, '_current_installer_observation', None)
        preparation.require(previous is None or previous == observed,
            'borrowed current installer/runtime identity changed')
        self._current_installer_observation = observed
        return installer

    def _ensure_current_settings(self):
        preparation.current_settings_once(self, self._current_installer_resource())

    def _current_fixture_ddl(self, statement):
        # Existing failure-only apparatus; each DDL COMMIT precedes ordinary ACK.
        installer = self._current_installer_resource()
        with preparation.installer_tenant(installer, self.tenant):
            return installer.execute(statement)

    def _prepare_current_first(self):
        preparation.require(getattr(self, 'current_preparation_observation', None) is None,
            'Atomic initial configured preparation cannot substitute for explicit replay')
        preparation.require(self.current_birth_observation['flow_page'] is None and
            str(self.current_birth_observation['page']) == self.page,
            'Atomic initial preparation requires this actual unprepared current birth')
        result, observed = preparation.first_preparation(self)
        self.current_preparation_observation = observed
        self.assertEqual((observed['sent_at'],observed['ack_deadline']),
            (self.original_sent_at,self.deadline))
        self.assertEqual((observed['birth_settings_revision'],observed['backup_settings_revision'],
            observed['backup_ref']), (1,1,self._current_settings_binding[3]))
        self.at = observed['last_observed_at']
        self.clock = str(observed['clock_id'])
        self.backup = observed['backup_ref']
        self.ack_seconds = observed['ack_seconds']
        self.expiry = observed['effective_expiry']
        return result

    def _current_clock_companion(self):
        return preparation.clock_companion(self.conn, tenant=self.tenant,
            page=self.page, clock=self.clock)

    def make_page(self, kind='escalation_task', *, prepare=True):
        self._ensure_current_settings()  # Before ALL actual subject/page producers.
        preparation.produce_page(self, kind)
        for field in ('clock', 'expiry', 'ack_seconds'):
            self.__dict__.pop(field, None)
        self.current_birth_observation = preparation.observe_current_birth(self, prepared=False)
        self.assertEqual(self.current_birth_observation['birth_settings_revision'],1)
        self.current_preparation_observation = None
        if prepare:
            self._prepare_current_first()

    def prepare(self, **changes):
        args = dict(tenant_id=self.tenant, page_id=self.page, backup_ref=self.backup,
                    retention_clock_id=self.clock, at=self.at)
        args.update(changes)
        return delivery.prepare_delivery(self.conn, **args)

    def ack(self, *, conn=None, actor=None, at='fixture'):
        return delivery.acknowledge_delivery(conn or self.conn, tenant_id=self.tenant,
            page_id=self.page, actor_ref=actor or self.primary,
            at=self.at if at == 'fixture' else at)

    def snapshot(self):
        def rows(table, predicate, args):
            return self.conn.execute('SELECT to_jsonb(x) FROM spine.'+table+
                ' x WHERE tenant_id=%s AND '+predicate+' ORDER BY to_jsonb(x)::text',
                (self.tenant, *args)).fetchall()
        return {table: rows(table, predicate, args) for table, predicate, args in (
            ('pages', 'page_id=%s', (self.page,)),
            ('paging_deliveries', 'page_id=%s', (self.page,)),
            ('paging_delivery_attempts', 'page_id=%s', (self.page,)),
            ('page_source_heads', 'subject_kind=%s AND subject_id=%s', (self.kind,self.root)),
            ('page_source_captures', 'subject_kind=%s AND subject_id=%s', (self.kind,self.root)),
            ('event_staging', "payload->>'page_id'=%s OR payload->>'subject_id'=%s", (self.page,self.root)),
            ('page_source_fact_origins', "binding->'association'->>'subject_id'=%s", (self.root,)),
        )}

    def joined(self, actor=None):
        actor = actor or self.primary
        root = self.conn.execute('SELECT acked_at,acked_by,card_id FROM spine.pages '
            'WHERE tenant_id=%s AND page_id=%s', (self.tenant,self.page)).fetchone()
        flow = self.conn.execute('SELECT acked_at,acked_by,phase FROM spine.paging_deliveries '
            'WHERE tenant_id=%s AND page_id=%s', (self.tenant,self.page)).fetchone()
        self.assertIsNotNone(root[0]); self.assertEqual(root[:2], flow[:2])
        self.assertEqual(flow[1:], (actor,'acknowledged'))
        facts = self.conn.execute("SELECT staging_id,payload FROM spine.event_staging WHERE "
            "tenant_id=%s AND literal='page.acknowledged' AND payload->>'page_id'=%s",
            (self.tenant,self.page)).fetchall()
        expected = dict(page_id=self.page,subject_kind=self.kind,subject_id=self.root,
                        _actor=dict(type='human',ref=actor))
        if root[2] is None:
            expected['scope'] = 'system'
        self.assertEqual(len(facts), 1); self.assertEqual(facts[0][1], expected)
        capture = self.conn.execute("SELECT revision,before_state,after_state,dependencies,write_xid "
            "FROM spine.page_source_captures WHERE tenant_id=%s AND source_table='pages' "
            "AND source_id=%s AND operation='page_acknowledged'", (self.tenant,self.page)).fetchall()
        self.assertEqual(len(capture),1); self.assertIsNone(capture[0][1]['acked_at'])
        self.assertEqual(datetime.fromisoformat(capture[0][2]['acked_at'].replace('Z','+00:00')),root[0])
        self.assertEqual(capture[0][3]['source_fact']['staging_id'],str(facts[0][0]))
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.paging_delivery_attempts "
            "WHERE tenant_id=%s AND page_id=%s AND state='ready'",(self.tenant,self.page)).fetchone()[0],0)
        return root[:2], facts, capture

    def test_first_ack_all_four_subjects_preserves_binding_and_source_duty(self):
        for kind in ('escalation_task','fold_quarantine','restore_reach_high_need','emergency_handoff'):
            with self.subTest(kind=kind):
                self.make_page(kind)
                before = self.snapshot()['pages'][0][0]
                self.assertEqual(self.ack()['phase'],'acknowledged')
                self.joined()
                after = self.snapshot()['pages'][0][0]
                self.assertEqual({k:v for k,v in before.items() if k not in ('acked_at','acked_by')},
                                 {k:v for k,v in after.items() if k not in ('acked_at','acked_by')})
                if kind == 'escalation_task':
                    self.assertEqual(self.conn.execute('SELECT resolved_at FROM spine.escalation_tasks '
                        'WHERE tenant_id=%s AND task_id=%s',(self.tenant,self.root)).fetchone(),(None,))

    def test_replay_preserves_original_pair_fact_capture_and_ignores_future_id(self):
        self.make_page(); self.ack(); existing=self.joined()
        next_id=self.conn.execute('SELECT spine.pc_capture_uuid(%s,%s,%s,revision+1) FROM '
            'spine.page_source_heads WHERE tenant_id=%s AND subject_kind=%s AND subject_id=%s',
            (self.tenant,self.kind,self.root,self.tenant,self.kind,self.root)).fetchone()[0]
        with self.connection() as holder, holder.transaction():
            holder.execute('SELECT spine.pc_try_staging_ids(ARRAY[%s]::uuid[])',(next_id,))
            self.assertEqual(self.ack(at=self.at+timedelta(seconds=1))['phase'],'acknowledged')
        self.assertEqual(existing,self.joined())

    def test_actor_replay_precedence_expired_then_inactive_then_conflict(self):
        self.make_page(); self.ack()
        self.conn.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND handle=%s',
                          (self.tenant,self.primary))
        with self.assertRaises(delivery.NotAddressed): self.ack()
        with self.assertRaises(delivery.Expired): self.ack(at=self.expiry)
        with self.assertRaises(delivery.Conflict): self.ack(actor=self.backup)

    def test_no_flow_is_unconfigured_and_does_not_legacy_ack(self):
        self.make_page(prepare=False); before=self.snapshot()
        with self.assertRaises(delivery.Unconfigured): self.ack()
        self.assertEqual(before,self.snapshot())

    def test_nonfinite_current_clock_after_prepare_is_unconfigured_and_atomic(self):
        self.assertTrue(getattr(self, '_prepared_bound', False))
        self.assertEqual(self._prepared_state['case'], 'nonfinite_clock')
        self._prepared_preread()
        self.conn.execute("UPDATE spine.retention_clocks SET expires_at='infinity'::timestamptz "
            'WHERE tenant_id=%s AND clock_id=%s', (self.tenant,self.clock))
        self.assertEqual(self.conn.execute('SELECT isfinite(expires_at) FROM spine.retention_clocks '
            'WHERE tenant_id=%s AND clock_id=%s', (self.tenant,self.clock)).fetchone(),(False,))
        before=self.snapshot()
        clock_before=self._prepared_clock_companion()
        neutral_before=self._prepared_observation()
        with self.assertRaises(delivery.Unconfigured) as caught: self.ack()
        self.assertIs(type(caught.exception), delivery.Unconfigured)
        cause=caught.exception.__cause__
        self.assertIsInstance(cause, delivery.DatabaseError)
        self.assertEqual(cause.sqlstate, '23514')
        self.assertEqual(cause.diag.constraint_name, 'paging_ack_unconfigured')
        self._prepared_resources()  # Product transaction, not compensating rollback.
        self.assertEqual(before,self.snapshot())
        self.assertEqual(clock_before,self._prepared_clock_companion())
        self._prepared_unchanged(neutral_before,self._prepared_observation())

    def test_finite_current_clock_policy_mismatch_remains_conflict_and_atomic(self):
        self.assertTrue(getattr(self, '_prepared_bound', False))
        self.assertEqual(self._prepared_state['case'], 'finite_policy_mismatch')
        self._prepared_preread()
        self.conn.execute("UPDATE spine.retention_clocks SET policy_ref='fictional-6055-other-proof' "
            'WHERE tenant_id=%s AND clock_id=%s', (self.tenant,self.clock))
        self.assertEqual(self.conn.execute('SELECT isfinite(expires_at) FROM spine.retention_clocks '
            'WHERE tenant_id=%s AND clock_id=%s', (self.tenant,self.clock)).fetchone(),(True,))
        before=self.snapshot()
        clock_before=self._prepared_clock_companion()
        neutral_before=self._prepared_observation()
        with self.assertRaises(delivery.Conflict) as caught: self.ack()
        self.assertIs(type(caught.exception), delivery.Conflict)
        cause=caught.exception.__cause__
        self.assertIsInstance(cause, delivery.DatabaseError)
        self.assertEqual(cause.sqlstate, '23514')
        self.assertEqual(cause.diag.constraint_name, 'paging_ack_binding')
        self._prepared_resources()  # Product transaction, not compensating rollback.
        self.assertEqual(before,self.snapshot())
        self.assertEqual(clock_before,self._prepared_clock_companion())
        self._prepared_unchanged(neutral_before,self._prepared_observation())

    def test_backup_actor_only_and_post_ack_step_has_no_port_act(self):
        self.make_page()
        port=FictionalPort()
        delivery.step_delivery(self.conn,tenant_id=self.tenant,page_id=self.page,
            port=port,lease_seconds=1,at=self.deadline+timedelta(microseconds=1))
        before=self.snapshot()
        with self.assertRaises(delivery.NotAddressed):
            self.ack(at=self.deadline+timedelta(microseconds=1))
        self.assertEqual(before,self.snapshot())
        self.ack(actor=self.backup,at=self.deadline+timedelta(seconds=1)); self.joined(self.backup)
        count=len(port.calls)
        result=delivery.step_delivery(self.conn,tenant_id=self.tenant,page_id=self.page,
            port=port,lease_seconds=1,at=self.deadline+timedelta(seconds=2))
        self.assertEqual(result['phase'],'acknowledged');self.assertEqual(len(port.calls),count)

    def test_commit_loss_replay_and_rollback_fault_are_real_transactions(self):
        self.make_page();before=self.snapshot()
        fault=TransactionFault(self.conn,when='before_commit')
        with self.assertRaises(InterruptedCall):self.ack(conn=fault)
        self.assertTrue(fault.fired);self.assertEqual(before,self.snapshot())
        fault=TransactionFault(self.conn,when='after_commit')
        with self.assertRaises(InterruptedCall):self.ack(conn=fault)
        self.assertTrue(fault.fired);prior=self.joined()
        self.ack();self.assertEqual(prior,self.joined())

    def test_direct_flow_only_ack_refuses_atomically(self):
        self.make_page();before=self.snapshot()
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            with self.conn.transaction():
                self.conn.execute("UPDATE spine.paging_deliveries SET phase='acknowledged',"
                    'acked_at=%s,acked_by=%s,last_observed_at=%s WHERE tenant_id=%s AND page_id=%s',
                    (self.at,self.primary,self.at,self.tenant,self.page))
        self.assertEqual(caught.exception.diag.constraint_name,'paging_ack_pair')
        self.assertEqual(before,self.snapshot())

    def test_samepair_and_noop_root_updates_do_not_emit_again(self):
        self.make_page();self.ack();before=self.snapshot()
        self.conn.execute('UPDATE spine.pages SET acked_at=acked_at,acked_by=acked_by '
            'WHERE tenant_id=%s AND page_id=%s',(self.tenant,self.page))
        self.assertEqual(before,self.snapshot())

    def test_stage_insert_identity_contention_refuses_before_any_ack(self):
        self.make_page();before=self.snapshot()
        sid=self.conn.execute('SELECT spine.paging_ack_uuid(%s,%s)',(self.tenant,self.page)).fetchone()[0]
        with self.connection() as holder,holder.transaction():
            # An ordinary real INSERT, not merely an advisory-lock stand-in.
            holder.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) '
                "VALUES(%s,%s,NULL,'report.received','{\"scope\":\"system\"}')",(sid,self.tenant))
            with self.assertRaises(delivery.Conflict):self.ack()
            raise psycopg.Rollback()
        self.assertEqual(before,self.snapshot())
        self.ack();self.joined()

    def test_capture_stage_identity_is_admitted_before_final_ack(self):
        self.make_page();before=self.snapshot()
        sid=self.conn.execute('SELECT spine.pc_capture_uuid(%s,%s,%s,revision+1) FROM '
            'spine.page_source_heads WHERE tenant_id=%s AND subject_kind=%s AND subject_id=%s',
            (self.tenant,self.kind,self.root,self.tenant,self.kind,self.root)).fetchone()[0]
        with self.connection() as holder,holder.transaction():
            holder.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,literal,payload) '
                "VALUES(%s,%s,'report.received','{\"scope\":\"system\"}')",(sid,self.tenant))
            with self.assertRaises(delivery.Conflict):self.ack()
            raise psycopg.Rollback()
        self.assertEqual(before,self.snapshot())

    def test_existing0131_rekey_refuses_and_fold_flip_remains(self):
        self.make_page()
        row=self.conn.execute("INSERT INTO spine.event_staging(tenant_id,literal,payload) "
            "VALUES(%s,'report.received','{\"scope\":\"system\"}') RETURNING staging_id",(self.tenant,)).fetchone()[0]
        for statement,args in (
            ('UPDATE spine.event_staging SET staging_id=%s WHERE staging_id=%s',(uuid.uuid4(),row)),
            ('UPDATE spine.event_staging SET staging_id=%s,folded=true WHERE staging_id=%s',(uuid.uuid4(),row)),
            ('UPDATE spine.event_staging SET folded=folded WHERE staging_id=%s',(row,))):
            with self.subTest(statement=statement),self.assertRaises(psycopg.errors.CheckViolation) as caught:
                with self.conn.transaction():self.conn.execute(statement,args)
            self.assertEqual(caught.exception.diag.constraint_name,'staging_rows_are_kept')
        self.conn.execute('UPDATE spine.event_staging SET folded=true WHERE staging_id=%s',(row,))
        self.assertEqual(self.conn.execute('SELECT folded FROM spine.event_staging WHERE staging_id=%s',(row,)).fetchone(),(True,))

    def test_normal_call_masks_inherited_witness(self):
        self.make_page()
        self.conn.execute("SELECT set_config('spine.paging_ack_witness_at',%s,false)",(self.expiry.isoformat(),))
        before=self.conn.execute('SELECT clock_timestamp()').fetchone()[0]
        self.ack(at=None)
        self.assertGreaterEqual(self.joined()[0][0],before)

    def test_eh_mirror_changes_page_status_only_without_episode_capture(self):
        self.make_page('emergency_handoff')
        before=self.conn.execute('SELECT to_jsonb(e) FROM spine.emergency_handoffs e WHERE '
            'tenant_id=%s AND episode_id=%s',(self.tenant,self.root)).fetchone()[0]
        captures=self.conn.execute("SELECT count(*) FROM spine.page_source_captures WHERE "
            "tenant_id=%s AND source_table='emergency_handoffs' AND source_id=%s",(self.tenant,self.root)).fetchone()[0]
        self.ack();self.joined()
        after=self.conn.execute('SELECT to_jsonb(e) FROM spine.emergency_handoffs e WHERE '
            'tenant_id=%s AND episode_id=%s',(self.tenant,self.root)).fetchone()[0]
        self.assertEqual({k:v for k,v in before.items() if k not in ('page_id','page_status')},
                         {k:v for k,v in after.items() if k not in ('page_id','page_status')})
        self.assertEqual(after['page_status'],'acknowledged_seam')
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.page_source_captures WHERE "
            "tenant_id=%s AND source_table='emergency_handoffs' AND source_id=%s",(self.tenant,self.root)).fetchone()[0],captures)

    def test_direct_page_update_missing_eh_enclosure_refuses_nowait(self):
        self.make_page('emergency_handoff');before=self.snapshot()
        card=self.conn.execute('SELECT card_id FROM spine.pages WHERE tenant_id=%s AND page_id=%s',
            (self.tenant,self.page)).fetchone()[0]
        with self.connection() as holder,holder.transaction():
            holder.execute('SELECT 1 FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE',(self.tenant,card))
            with self.assertRaises(psycopg.errors.LockNotAvailable) as caught:
                with self.conn.transaction():
                    self.conn.execute('UPDATE spine.pages SET acked_at=clock_timestamp(),acked_by=%s '
                        'WHERE tenant_id=%s AND page_id=%s',(self.primary,self.tenant,self.page))
            self.assertEqual(caught.exception.diag.constraint_name,'paging_ack_busy')
        self.assertEqual(before,self.snapshot())

    def test_source_head_wait_occurs_before_fresh_decision(self):
        self.make_page()
        with self.connection() as holder,self.connection() as worker, ThreadPoolExecutor(max_workers=1) as pool:
            with holder.transaction():
                holder.execute('SELECT 1 FROM spine.page_source_heads WHERE tenant_id=%s AND '
                    'subject_kind=%s AND subject_id=%s FOR UPDATE',(self.tenant,self.kind,self.root))
                worker_pid=worker.info.backend_pid;holder_pid=holder.info.backend_pid
                future=pool.submit(self.ack,conn=worker,at=None)
                self.wait_blocker(worker_pid,holder_pid,future)
                released=self.conn.execute('SELECT clock_timestamp()').fetchone()[0]
            self.assertEqual(future.result(timeout=3)['phase'],'acknowledged')
            self.assertGreaterEqual(self.joined()[0][0],released)

    def wait_blocker(self, worker_pid, holder_pid, future):
        until=time.monotonic()+3
        while holder_pid not in self.conn.execute('SELECT pg_blocking_pids(%s)',(worker_pid,)).fetchone()[0]:
            if time.monotonic()>=until: self.fail('actual matching blocker not observed')
            if future.done(): future.result(); self.fail('operation completed before admission release')
            time.sleep(.01)
        self.assertFalse(future.done())

    def test_typed_outcome_unknown_task_birth_uses_independent_expected_value(self):
        # Public0130 admits this exact fourth reason. Own fictional source birth
        # tests capture fidelity, not producer policy or stopped6035 associations.
        self.make_page('restore_reach_high_need')
        notice=self.conn.execute('SELECT notice_id FROM spine.restore_reach_tasks WHERE '
            'tenant_id=%s AND task_id=%s',(self.tenant,self.root)).fetchone()[0]
        task=self.conn.execute("INSERT INTO spine.restore_reach_tasks(tenant_id,notice_id,member_ref,"
            "reason,high_need) VALUES(%s,%s,'fictional-unknown-member','outcome_unknown',true) RETURNING task_id",
            (self.tenant,notice)).fetchone()[0]
        actual=self.conn.execute("SELECT after_state->>'opened_reason' FROM spine.page_source_captures "
            "WHERE tenant_id=%s AND source_id=%s AND source_table='restore_reach_tasks' "
            "AND operation='source_born'",(self.tenant,task)).fetchall()
        self.assertEqual(actual,[('outcome_unknown',)])

    def test_manual_contact_is_not_proxy_ack_and_current_backup_can_answer(self):
        self.make_page()
        port=FictionalPort()
        transfer=self.deadline+timedelta(microseconds=1)
        delivery.step_delivery(self.conn,tenant_id=self.tenant,page_id=self.page,
            port=port,lease_seconds=1,at=transfer)
        backup_due=self.conn.execute('SELECT next_due_at FROM spine.paging_deliveries '
            'WHERE tenant_id=%s AND page_id=%s',(self.tenant,self.page)).fetchone()[0]
        self.assertEqual(backup_due,transfer+timedelta(seconds=self.ack_seconds))
        manual=backup_due+timedelta(microseconds=1)
        self.assertEqual(delivery.step_delivery(self.conn,tenant_id=self.tenant,page_id=self.page,
            port=port,lease_seconds=1,at=manual)['phase'],'manual_required')
        delivery.record_manual_fallback(self.conn,tenant_id=self.tenant,page_id=self.page,
            action_id=str(uuid.uuid4()),actor_ref=self.primary,outcome='reached',at=manual)
        with self.assertRaises(delivery.NotAddressed):self.ack(at=manual)
        self.ack(actor=self.backup,at=manual+timedelta(microseconds=1));self.joined(self.backup)
        self.assertEqual(self.conn.execute('SELECT resolved_at FROM spine.escalation_tasks WHERE '
            'tenant_id=%s AND task_id=%s',(self.tenant,self.root)).fetchone(),(None,))

    def test_committed_submitting_claim_survives_ack_and_token_fenced_completion(self):
        self.make_page()
        port=FictionalPort(mode='wait')
        with self.connection() as worker, ThreadPoolExecutor(max_workers=1) as pool:
            future=pool.submit(delivery.step_delivery,worker,tenant_id=self.tenant,
                page_id=self.page,port=port,lease_seconds=1,at=self.at)
            try:
                self.assertTrue(port.entered.wait(3),'actual committed port claim not reached')
                before=self.conn.execute('SELECT state,lease_token,submitted_at FROM '
                    'spine.paging_delivery_attempts WHERE tenant_id=%s AND page_id=%s AND slot=\'primary\'',
                    (self.tenant,self.page)).fetchone()
                self.assertEqual(before[0],'submitting');self.assertIsNotNone(before[1])
                self.ack(at=self.at+timedelta(microseconds=1));self.joined()
                during=self.conn.execute('SELECT state,lease_token,submitted_at FROM '
                    'spine.paging_delivery_attempts WHERE tenant_id=%s AND page_id=%s AND slot=\'primary\'',
                    (self.tenant,self.page)).fetchone()
                self.assertEqual(during,before)
            finally:
                port.release.set()
            self.assertEqual(future.result(timeout=3)['phase'],'acknowledged')
        self.assertEqual(len(port.submissions()),1)
        self.assertEqual(self.conn.execute('SELECT state,lease_token FROM spine.paging_delivery_attempts '
            'WHERE tenant_id=%s AND page_id=%s AND slot=\'primary\'',(self.tenant,self.page)).fetchone(),('accepted',None))

    def test_release_after_current_clock_expiry_refuses_without_partial_ack(self):
        self.make_page()
        expiry=self.conn.execute("UPDATE spine.retention_clocks SET expires_at=clock_timestamp()+interval '0.5 second' "
            'WHERE tenant_id=%s AND clock_id=%s RETURNING expires_at',(self.tenant,self.clock)).fetchone()[0]
        self.assertLessEqual(expiry,self.expiry,'owned current clock may only be shortened')
        before=self.snapshot()
        with self.connection() as holder,self.connection() as worker,ThreadPoolExecutor(max_workers=1) as pool:
            with holder.transaction():
                holder.execute('SELECT 1 FROM spine.page_source_heads WHERE tenant_id=%s AND subject_kind=%s '
                    'AND subject_id=%s FOR UPDATE',(self.tenant,self.kind,self.root))
                future=pool.submit(self.ack,conn=worker,at=None)
                self.wait_blocker(worker.info.backend_pid,holder.info.backend_pid,future)
                until=time.monotonic()+3
                while self.conn.execute('SELECT clock_timestamp()').fetchone()[0]<expiry:
                    if time.monotonic()>until:self.fail('owned short clock did not expire')
                    time.sleep(.01)
            with self.assertRaises(delivery.Expired):future.result(timeout=3)
        self.assertEqual(before,self.snapshot())

    def test_actor_retired_during_admission_is_rechecked(self):
        self.make_page();before=self.snapshot()
        with self.connection() as holder,self.connection() as worker,ThreadPoolExecutor(max_workers=1) as pool:
            with holder.transaction():
                holder.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND handle=%s',
                               (self.tenant,self.primary))
                future=pool.submit(self.ack,conn=worker,at=None)
                self.wait_blocker(worker.info.backend_pid,holder.info.backend_pid,future)
            with self.assertRaises(delivery.NotAddressed):future.result(timeout=3)
        self.assertEqual(before,self.snapshot())

    def test_relation_and_literal_fk_waits_precede_decision_including_card_free(self):
        for statement,args_kind in (
            ('LOCK TABLE spine.page_source_captures IN SHARE MODE','none'),
            ('LOCK TABLE spine.page_source_fact_origins IN SHARE MODE','none'),
            ('SELECT 1 FROM spine.event_literals WHERE literal=%s FOR UPDATE','ack'),
            ('SELECT 1 FROM spine.event_literals WHERE literal=%s FOR UPDATE','capture'),
            ('SELECT 1 FROM spine.tenants WHERE tenant_id=%s FOR UPDATE','tenant'),
        ):
            with self.subTest(statement=statement,resource=args_kind):
                self.make_page('fold_quarantine')
                args={'none':(), 'ack':('page.acknowledged',),
                      'capture':('page_source.captured',),'tenant':(self.tenant,)}[args_kind]
                with self.connection() as holder,self.connection() as worker,ThreadPoolExecutor(max_workers=1) as pool:
                    with holder.transaction():
                        holder.execute(statement,args)
                        future=pool.submit(self.ack,conn=worker,at=None)
                        self.wait_blocker(worker.info.backend_pid,holder.info.backend_pid,future)
                        released=self.conn.execute('SELECT clock_timestamp()').fetchone()[0]
                    self.assertEqual(future.result(timeout=3)['phase'],'acknowledged')
                self.assertGreaterEqual(self.joined()[0][0],released)

    def test_committed_stage_conflict_refuses_without_replacement_id(self):
        self.make_page();before=self.snapshot()
        sid=self.conn.execute('SELECT spine.paging_ack_uuid(%s,%s)',(self.tenant,self.page)).fetchone()[0]
        self.conn.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,literal,payload) '
            "VALUES(%s,%s,'report.received','{\"scope\":\"system\"}')",(sid,self.tenant))
        with self.assertRaises(delivery.Conflict):self.ack()
        self.assertEqual(before,self.snapshot())
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s "
            "AND literal='page.acknowledged' AND payload->>'page_id'=%s",(self.tenant,self.page)).fetchone(),(0,))

    def test_identity_uuid_is_v5_and_bigint_namespace_does_not_block_it(self):
        self.make_page()
        expected=uuid.uuid5(uuid.UUID('a1a46efb-42aa-5ed2-9bd4-604700000001'),self.tenant+'|'+self.page)
        actual=self.conn.execute('SELECT spine.paging_ack_uuid(%s,%s)',(self.tenant,self.page)).fetchone()[0]
        self.assertEqual(actual,expected)
        key=self.conn.execute("SELECT hashtext('spine.stage.identity.v1|'||%s)",(str(actual),)).fetchone()[0]
        # Same64 bits in bigint space are DISJOINT from two-int lockspace.
        bigint=(1885431654<<32)|(key & 0xffffffff)
        with self.connection() as holder,holder.transaction():
            holder.execute('SELECT pg_advisory_xact_lock(%s::bigint)',(bigint,))
            self.ack();self.joined()

    def test_legacy_root_ack_cannot_be_promoted_into_prepared_history(self):
        from packages.spine.paging import acknowledge_page
        self.make_page(prepare=False)
        acknowledge_page(self.conn,tenant_id=self.tenant,page_id=self.page,actor_ref=self.primary)
        before=self.snapshot()
        with self.assertRaises(delivery.Conflict):self.prepare()
        self.assertEqual(before,self.snapshot())

    def test_read_prepare_replay_and_step_redact_after_joined_expiry(self):
        self.make_page();self.ack();original=self.joined()
        self.assertEqual(self.prepare()['phase'],'acknowledged')
        self.assertEqual(delivery.read_delivery(self.conn,tenant_id=self.tenant,page_id=self.page,
            at=self.at)['phase'],'acknowledged')
        port=FictionalPort()
        result=delivery.step_delivery(self.conn,tenant_id=self.tenant,page_id=self.page,
            port=port,lease_seconds=1,at=self.expiry)
        self.assertEqual(result['phase'],'expired');self.assertIsNone(result['acknowledged_by'])
        self.assertEqual(port.calls,[])
        # Root/fact/capture immutable ACK survives redaction; phase is now expired.
        self.assertEqual(self.conn.execute('SELECT acked_at,acked_by FROM spine.pages WHERE '
            'tenant_id=%s AND page_id=%s',(self.tenant,self.page)).fetchone(),original[0])
        with self.assertRaises(delivery.Expired):self.prepare(at=self.expiry)

    def test_direct_expected_and_unexpected_deferred_commit_failure_roll_back(self):
        # Owned isolated test-DB fault DDL. It adds a failure and never removes
        # or weakens a product guard. No such DDL has been executed in6047.
        from psycopg import sql
        self.make_page();before=self.snapshot()
        for constraint,expected in (('paging_ack_complete',delivery.Conflict),
                                    ('fictional_6047_source_failure',psycopg.errors.CheckViolation)):
            name='zzzz_fixture_6047_'+uuid.uuid4().hex
            function=sql.Identifier('spine',name)
            self._current_fixture_ddl(sql.SQL("CREATE FUNCTION {}() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "BEGIN RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT=TG_ARGV[0],"
                "MESSAGE='owned deferred fault'; END $$").format(function))
            try:
                self._current_fixture_ddl(sql.SQL('CREATE CONSTRAINT TRIGGER {} AFTER UPDATE ON spine.pages '
                    'DEFERRABLE INITIALLY DEFERRED FOR EACH ROW '
                    'WHEN(OLD.acked_at IS NULL AND NEW.acked_at IS NOT NULL) EXECUTE FUNCTION {}({})').format(
                    sql.Identifier(name),function,sql.Literal(constraint)))
                try:
                    with self.assertRaises(expected) as caught:self.ack()
                    if expected is delivery.Conflict:
                        self.assertEqual(caught.exception.__cause__.diag.constraint_name,constraint)
                    else:
                        self.assertEqual(caught.exception.diag.constraint_name,constraint)
                    self.assertEqual(before,self.snapshot())
                finally:
                    self._current_fixture_ddl(sql.SQL('DROP TRIGGER {} ON spine.pages').format(sql.Identifier(name)))
            finally:
                self._current_fixture_ddl(sql.SQL('DROP FUNCTION {}()').format(function))

    def test_earlier_capture_unique_stage_guard_order_without_inventing_collision(self):
        # This is an ORDERING discriminator over real PostgreSQL, not a claim
        # that two naturally generated full v5 UUIDs collide across subjects.
        # The earlier ALWAYS capture hook must encounter the held stage resource
        # before the existing source-only guard or capture UNIQUE index.
        self.make_page();before=self.snapshot();sid=uuid.uuid4()
        with self.connection() as holder,holder.transaction():
            holder.execute('SELECT spine.pc_try_staging_ids(ARRAY[%s]::uuid[])',(sid,))
            with self.assertRaises(psycopg.errors.LockNotAvailable) as caught:
                with self.conn.transaction():
                    self.conn.execute('INSERT INTO spine.page_source_captures '
                        '(tenant_id,subject_kind,subject_id,revision,source_table,source_id,operation,'
                        'after_state,authority,dependencies,staging_id,write_xid,payload) '
                        "VALUES(%s,'escalation_task',%s,999,'pages',%s,'page_acknowledged',"
                        "'{}','{}','{}',%s,pg_current_xact_id(),'{}')",(self.tenant,self.root,self.page,sid))
            self.assertEqual(caught.exception.diag.constraint_name,'pc_stage_busy')
        self.assertEqual(before,self.snapshot())

    def test_absent_head_key_serializes_first_ack_and_generic_capture_tries_only(self):
        self.assertTrue(getattr(self, '_prepared_bound', False))
        self.assertEqual(self._prepared_state['case'], 'absent_head')
        self._prepared_preread()  # All five resources checked before worker ownership.
        state=self._prepared_state
        holder,worker,source=(state['resources'][k] for k in ('holder','worker','source'))
        worker_pid=state['observations']['worker']['authority']['backend']['pid']
        holder_pid=state['observations']['holder']['authority']['backend']['pid']
        query='SELECT revision,admission FROM spine.page_source_heads WHERE tenant_id=%s AND subject_kind=%s AND subject_id=%s'
        args=(self.tenant,self.kind,self.root)
        self.assertEqual(holder.execute(query,args).fetchall(),[])
        outcome={}
        with self.threaded_fixture() as guard:
            custody=dict(guard=guard,holder_transaction=None,source_transaction=None,
                         thread=None,outcome=outcome,holder_exit_returned=False)
            state['runtime_custody']=custody  # Retain on every uncertainty/unknown reap.

            def uncertain(label, failure, primary=None):
                stop=rt._shutdown._UnknownReap(guard,((label,failure),))
                stop.primary=primary
                custody['stop']=stop
                return stop

            def acknowledge():
                try:
                    outcome['result']=self.ack(conn=worker,at=None)
                except BaseException as failure:
                    outcome['failure']=failure
                    outcome['traceback']=failure.__traceback__

            transaction=holder.transaction()
            custody['holder_transaction']=transaction
            try:
                transaction.__enter__()
            except BaseException as failure:
                raise uncertain('holder_enter_uncertain',failure) from failure
            primary=None
            try:
                self.assertEqual(holder.execute('SELECT spine.pc_admit_subject(%s,%s,%s,false)',args).fetchone(),(0,))
                thread=guard.start(acknowledge)
                custody['thread']=thread
                until=time.monotonic()+3
                while holder_pid not in self.conn.execute('SELECT pg_blocking_pids(%s)',(worker_pid,)).fetchone()[0]:
                    if time.monotonic()>=until: self.fail('actual matching blocker not observed')
                    if not thread.is_alive():
                        if 'failure' in outcome:
                            raise outcome['failure'].with_traceback(outcome['traceback'])
                        self.fail('operation completed before admission release')
                    time.sleep(.01)
                self.assertTrue(thread.is_alive())
                source_transaction=source.transaction()
                custody['source_transaction']=source_transaction
                try:
                    source_transaction.__enter__()
                except BaseException as failure:
                    raise uncertain('source_enter_uncertain',failure) from failure
                source_failure=None
                try:
                    source.execute("UPDATE spine.escalation_tasks SET resolved_at=clock_timestamp(),"
                        "resolved_by='fictional-source-seat',resolution_note='Fictional bounded close' "
                        'WHERE tenant_id=%s AND task_id=%s',(self.tenant,self.root))
                except BaseException as failure:
                    source_failure=failure
                    custody['source_body_failure']=failure
                if source_failure is None:
                    source_failure=AssertionError('generic source UPDATE unexpectedly completed')
                    custody['source_body_failure']=source_failure
                try:
                    source_transaction.__exit__(type(source_failure) if source_failure else None,
                        source_failure,source_failure.__traceback__ if source_failure else None)
                except BaseException as failure:
                    raise uncertain('source_exit_uncertain',failure,source_failure) from failure
                custody['source_exit_returned']=True
                if not isinstance(source_failure,psycopg.errors.LockNotAvailable):
                    raise source_failure
                self.assertEqual(source_failure.sqlstate,'55P03')
                self.assertEqual(source_failure.diag.constraint_name,'pc_subject_busy')
                try:
                    _prepared._current._idle(source)
                except BaseException as failure:
                    raise uncertain('source_exit_not_idle',failure,source_failure) from failure
                self.assertEqual(holder.execute(query,args).fetchall(),[])
                # Lower bound sampled BEFORE actual holder exit, as in original584.
                released=self.conn.execute('SELECT clock_timestamp()').fetchone()[0]
                custody['release_lower_bound']=released
            except rt._shutdown._UnknownReap:
                raise  # Keep holder and source scopes retained; no second exit/reap.
            except BaseException as failure:
                primary=failure
                custody['holder_body_failure']=failure
            try:
                transaction.__exit__(type(primary) if primary else None,primary,
                    primary.__traceback__ if primary else None)
            except BaseException as failure:
                raise uncertain('holder_exit_uncertain',failure,primary) from failure
            custody['holder_exit_returned']=True
            try:
                _prepared._current._idle(holder)
            except BaseException as failure:
                raise uncertain('holder_exit_not_idle',failure,primary) from failure
            if primary is not None:
                raise primary.with_traceback(primary.__traceback__)
            # Only the outer guard joins, after the returned holder exit response.
        if 'failure' in outcome:
            raise outcome['failure'].with_traceback(outcome['traceback'])
        self.assertEqual(outcome['result']['phase'],'acknowledged')
        self.assertEqual(holder.execute(query,args).fetchall(),[(1,'legacy_unqualified')])
        pair=holder.execute('SELECT acked_at,acked_by FROM spine.pages WHERE tenant_id=%s AND page_id=%s',
            (self.tenant,self.page)).fetchone()
        self.assertIsNotNone(pair[0]);self.assertEqual(pair[1],self.primary)
        self.assertGreaterEqual(pair[0],released)
        self.assertEqual(pair,holder.execute('SELECT acked_at,acked_by FROM spine.paging_deliveries '
            'WHERE tenant_id=%s AND page_id=%s',(self.tenant,self.page)).fetchone())
        self.assertEqual(holder.execute('SELECT resolved_at FROM spine.escalation_tasks WHERE tenant_id=%s '
            'AND task_id=%s',(self.tenant,self.root)).fetchone(),(None,))

    def test_stale_only_transition_never_emits_ack_or_cancels_ready(self):
        # Current owned birth with age-shaped event times, not measured aging.
        # Settings precede its producer; only the actual API issues the clock.
        self._ensure_current_settings()
        card,task=self._ordinary()
        with self.conn.transaction():
            page,sent,deadline=self.conn.execute('INSERT INTO spine.pages(tenant_id,subject_kind,subject_id,'
                'card_id,contact_ref,channel,sent_at,ack_deadline) VALUES(%s,\'escalation_task\',%s,%s,%s,'
                "'seam',now()-interval '2 hours',now()-interval '90 minutes') RETURNING page_id,sent_at,ack_deadline",
                (self.tenant,task,card,self.primary)).fetchone()
            payload=dict(page_id=str(page),subject_kind='escalation_task',subject_id=str(task),
                contact=self.primary,channel='seam',ack_deadline=deadline.isoformat(),
                _actor=dict(type='system_job',ref='paging.sweep'))
            self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) "
                "VALUES(%s,%s,'page.sent',%s)",(self.tenant,card,json.dumps(payload)))
        self.page,self.at,self.deadline,self.root,self.kind=str(page),sent,deadline,str(task),'escalation_task'
        self.original_sent_at=sent
        self.current_birth_observation=preparation.observe_current_birth(self,prepared=False)
        self._prepare_current_first();sweep_pages(self.conn,tenant_id=self.tenant,
                                   window_at=lambda _: 'business_hours')
        self.assertEqual(self.conn.execute('SELECT acked_at,acked_by FROM spine.pages WHERE tenant_id=%s '
            'AND page_id=%s',(self.tenant,self.page)).fetchone(),(None,None))
        self.assertEqual(self.conn.execute('SELECT phase FROM spine.paging_deliveries WHERE tenant_id=%s '
            'AND page_id=%s',(self.tenant,self.page)).fetchone(),('primary',))
        self.assertEqual(self.conn.execute("SELECT state FROM spine.paging_delivery_attempts WHERE tenant_id=%s "
            "AND page_id=%s AND slot='primary'",(self.tenant,self.page)).fetchone(),('ready',))
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s "
            "AND literal='page.acknowledged' AND payload->>'page_id'=%s",(self.tenant,self.page)).fetchone(),(0,))
        self.assertEqual(self.conn.execute("SELECT operation FROM spine.page_source_captures WHERE tenant_id=%s "
            "AND source_table='pages' AND source_id=%s ORDER BY revision",(self.tenant,self.page)).fetchall(),
            [('page_linked',),('page_stale',)])

    def test_each_real_write_boundary_failure_rolls_back_the_join(self):
        # Only a separately authorized owned fixture can install these transient
        # failure triggers. Existing product guards remain enabled throughout.
        from psycopg import sql
        cases=(
            ('pages','UPDATE','',False),
            ('paging_deliveries','UPDATE','',False),
            ('paging_delivery_attempts','UPDATE','',False),
            ('event_staging','INSERT','page.acknowledged',False),
            ('emergency_handoffs','UPDATE','',True),
            ('page_source_heads','INSERT OR UPDATE','',False),
            ('page_source_captures','INSERT','',False),
            ('event_staging','INSERT','page_source.captured',False),
        )
        for table,operation,literal,emergency in cases:
            with self.subTest(table=table,operation=operation,literal=literal):
                self.make_page('emergency_handoff' if emergency else 'escalation_task')
                before=self.snapshot()
                episode_before=(self.conn.execute('SELECT to_jsonb(e) FROM spine.emergency_handoffs e '
                    'WHERE tenant_id=%s AND episode_id=%s',(self.tenant,self.root)).fetchone()
                    if emergency else None)
                name='zzzz_fixture_6047_'+uuid.uuid4().hex
                function=sql.Identifier('spine',name)
                self._current_fixture_ddl(sql.SQL("CREATE FUNCTION {}() RETURNS trigger LANGUAGE plpgsql AS $$ "
                    "BEGIN IF NEW.tenant_id::text=TG_ARGV[0] AND (TG_ARGV[1]='' OR "
                    "to_jsonb(NEW)->>'literal'=TG_ARGV[1]) THEN RAISE EXCEPTION USING "
                    "ERRCODE='23514',CONSTRAINT='fictional_6047_write_failure',MESSAGE=TG_TABLE_NAME; "
                    "END IF; RETURN NEW; END $$").format(function))
                try:
                    self._current_fixture_ddl(sql.SQL('CREATE TRIGGER {} BEFORE '+operation+' ON spine.'+table+
                        ' FOR EACH ROW EXECUTE FUNCTION {}({},{})').format(sql.Identifier(name),function,
                        sql.Literal(self.tenant),sql.Literal(literal)))
                    try:
                        with self.assertRaises(psycopg.errors.CheckViolation) as caught:self.ack()
                        self.assertEqual(caught.exception.diag.constraint_name,'fictional_6047_write_failure')
                        self.assertEqual(before,self.snapshot())
                        if emergency:
                            self.assertEqual(episode_before,self.conn.execute('SELECT to_jsonb(e) FROM spine.emergency_handoffs e '
                                'WHERE tenant_id=%s AND episode_id=%s',(self.tenant,self.root)).fetchone())
                    finally:
                        self._current_fixture_ddl(sql.SQL('DROP TRIGGER {} ON spine.'+table).format(sql.Identifier(name)))
                finally:
                    self._current_fixture_ddl(sql.SQL('DROP FUNCTION {}()').format(function))

    def test_explicit_fictional_time_preserves_exact_pair_and_refuses_regression(self):
        self.make_page()
        chosen=self.at+timedelta(seconds=1)
        self.ack(at=chosen)
        self.assertEqual(self.joined()[0],(chosen,self.primary))
        before=self.snapshot()
        with self.assertRaises(delivery.Conflict):self.ack(at=self.at)
        self.assertEqual(before,self.snapshot())

    def test_invalid_fictional_witness_is_rejected_without_partial_ack(self):
        self.make_page();before=self.snapshot()
        with self.assertRaises(delivery.PagingError):self.ack(at=self.at.replace(tzinfo=None))
        self.assertEqual(before,self.snapshot())
        for witness in ('infinity','not-a-time'):
            with self.subTest(witness=witness),self.assertRaises(psycopg.errors.CheckViolation) as caught:
                with self.conn.transaction():
                    self.conn.execute("SELECT set_config('spine.paging_ack_witness_at',%s,true)",(witness,))
                    self.conn.execute('UPDATE spine.pages SET acked_at=clock_timestamp(),acked_by=%s '
                        'WHERE tenant_id=%s AND page_id=%s',(self.primary,self.tenant,self.page))
            self.assertEqual(caught.exception.diag.constraint_name,'paging_ack_clock')
            self.assertEqual(before,self.snapshot())


    def test_current_issued_clock_infinity_rewrite_is_refused_atomically(self):
        self.make_page()
        before=self.snapshot();issued_before=self._current_clock_companion()
        self.assertEqual(self.conn.execute('SELECT isfinite(expires_at),paging_issued_xid IS NOT NULL '
            'FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s',
            (self.tenant,self.clock)).fetchone(),(True,True))
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            with self.conn.transaction():
                self.conn.execute("UPDATE spine.retention_clocks SET expires_at='infinity'::timestamptz "
                    'WHERE tenant_id=%s AND clock_id=%s',(self.tenant,self.clock))
        self.assertEqual(caught.exception.sqlstate,'23514')
        self.assertEqual(caught.exception.diag.constraint_name,'paging_prepare_issuance')
        self.assertEqual(before,self.snapshot())
        self.assertEqual(issued_before,self._current_clock_companion())

    def test_current_issued_clock_finite_policy_rewrite_is_refused_atomically(self):
        self.make_page()
        before=self.snapshot();issued_before=self._current_clock_companion()
        self.assertEqual(self.conn.execute('SELECT isfinite(expires_at),paging_issued_xid IS NOT NULL '
            'FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s',
            (self.tenant,self.clock)).fetchone(),(True,True))
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            with self.conn.transaction():
                self.conn.execute("UPDATE spine.retention_clocks SET policy_ref='fictional-current-other-proof' "
                    'WHERE tenant_id=%s AND clock_id=%s',(self.tenant,self.clock))
        self.assertEqual(caught.exception.sqlstate,'23514')
        self.assertEqual(caught.exception.diag.constraint_name,'paging_prepare_issuance')
        self.assertEqual(before,self.snapshot())
        self.assertEqual(issued_before,self._current_clock_companion())
