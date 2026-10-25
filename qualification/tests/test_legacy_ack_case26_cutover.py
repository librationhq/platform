"""6164 source controls, ALL UNRUN. Every DB-shaped value is FABRICATED.

Finite orchestration models exercise source/data contracts only. No model is
DB execution, deferred constraint behavior, native deadline/custody/exclusion
or installed SQL/ACL/trigger evidence. D01-D07 remain separately unimplemented
genuine obligations in CONTROL-CONTRACT-FIRST.json. There are no fake DB test
stubs, skips, connection factories or runtime authorization switches here.
Historical model literals are copied from selected6154 source without importing
its tests, and remain fabricated; caller input custody is not modeled proof.
"""
from copy import deepcopy
from datetime import datetime
import hashlib
import inspect
import json
from types import SimpleNamespace
import unittest
from unittest import mock
from packages.spine.tests import legacy_ack_witness_data as data
from qualification import legacy_ack_case26_cutover as adapter

OLD_RELATIONS = ('tenants', 'operators', 'cards', 'escalation_tasks', 'pages',
    'event_staging', 'retention_clocks', 'retention_pauses', 'paging_deliveries',
    'paging_delivery_attempts', 'paging_manual_fallbacks')

NEW_RELATIONS = ('page_ack_contracts', 'paging_preparation_settings',
    'page_source_heads', 'page_source_captures', 'page_source_fact_origins',
    'page_source_emergency_dependencies')

NULL_FIELDS = ('birth_origin', 'policy_ref', 'policy_revision', 'retention_seconds',
    'registration_sha256', 'birth_settings_revision', 'backup_ref',
    'retention_clock_id', 'backup_settings_revision', 'issued_xid',
    'last_preparation_visit_at')

HISTORICAL_SOURCES = {
    'packages.spine.paging': '48f60d0db8489b607fa2e5a8b6ab0ab7754257ca79530c3425e0679917fe8a95',
    'packages.spine.paging_delivery': 'd6bd56f67ed452a79deb751dd678a35a2fc6a0e2e0ac4b75c7c9c9d14f1fd562',
    'packages.spine.reasons': '0ff984fe38264793bc4f9cba3f7ed12436f51ab33514a0abfda49aa7f90e411f',
    'packages.spine.tenancy': '8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24',
    'packages.spine.tests.prepared_ack_qualification_fixture': '28642e5adac392baadb48cb50ff566160577a1265294bcad135012713bec4fba',
    'fixture': '648f641057d5cd26af02b49ebeca5dd1c16f00e69ff9921590956a8aebc07bae'}

def _serialized(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()

def _commitment(raw):
    return dict(bytes=len(raw), SHA256=hashlib.sha256(raw).hexdigest())

def _model_authority(tenant, pid, relations):
    return dict(current_user='spine_app', session_user='spine_app', rolsuper=False,
        rolbypassrls=False, row_security='on', tenant=tenant,
        relations=[dict(name=t, rls=True, force_rls=True, owns=False)
            for t in sorted(relations)],
        database=dict(name='fictional_case26', oid='20000',
            postmaster_started_at='2026-01-01T00:00:00+00:00', server_version_num='170000'),
        backend=dict(pid=pid, started_at='2026-01-01T00:00:00+00:00'))

def model_historical():
    """Consistent fabricated JSON only; not a historical producer or authority."""
    ids = dict(tenant='00000000-0000-4000-8000-000000000001',
        card='00000000-0000-4000-8000-000000000002',
        subject='00000000-0000-4000-8000-000000000003',
        page='00000000-0000-4000-8000-000000000004',
        clock='00000000-0000-4000-8000-000000000005',
        fact='00000000-0000-4000-8000-000000000006')
    context = dict(core_sha256=HISTORICAL_SOURCES['packages.spine.paging_delivery'],
        tenancy_sha256=HISTORICAL_SOURCES['packages.spine.tenancy'],
        helper_sha256=HISTORICAL_SOURCES['packages.spine.tests.prepared_ack_qualification_fixture'],
        lifetime='historical_pre_capture_only',
        module_lifetime_id='00000000-0000-4000-8000-000000000007')
    sent, deadline, expiry = ('2026-01-01T00:00:00+00:00',
        '2026-01-01T00:05:00+00:00', '2026-01-01T02:05:00+00:00')
    rows = {t: [] for t in OLD_RELATIONS}
    rows.update(tenants=[dict(tenant_id=ids['tenant'], synthetic=True)],
        operators=[dict(handle=x, active=True) for x in
            ('fictional-legacy-primary', 'fictional-legacy-backup')],
        cards=[dict(card_id=ids['card'])], escalation_tasks=[dict(task_id=ids['subject'],
            card_id=ids['card'], kind='waiting_card', resolved_at=None)],
        pages=[dict(page_id=ids['page'], subject_kind='escalation_task',
            subject_id=ids['subject'], card_id=ids['card'],
            contact_ref='fictional-legacy-primary', channel='seam', sent_at=sent,
            ack_deadline=deadline, acked_at=None, acked_by=None)],
        retention_clocks=[dict(clock_id=ids['clock'], subject_ref='page:'+ids['page'],
            data_class='delivery_notice', policy_ref='fictional-6047-legacy',
            state='running', expires_at=expiry)],
        event_staging=[dict(staging_id=ids['fact'], tenant_id=ids['tenant'],
            card_id=ids['card'], literal='page.sent', payload=dict(page_id=ids['page'],
                subject_kind='escalation_task', subject_id=ids['subject'],
                contact='fictional-legacy-primary', channel='seam', ack_deadline=deadline,
                _actor=dict(type='system_job', ref='paging.sweep')))])
    versions = {t: ['100'] * len(r) for t, r in rows.items()}
    writer = dict(cohort='unprepared', authority=_model_authority(ids['tenant'], 100, OLD_RELATIONS),
        rows=deepcopy(rows), row_xmins=deepcopy(versions), ledger=[{'version': '0138'}],
        selected_policy=dict(value={'minutes': 5}, version=1),
        observed_at='2026-01-01T00:00:01+00:00', capture_relations_absent=True,
        read_commit_returned=True)
    fresh = deepcopy(writer)
    fresh['authority']['backend']['pid'] = 101
    fresh['observed_at'] = '2026-01-01T00:00:02+00:00'
    fresh['page_staging'] = [dict(row=deepcopy(rows['event_staging'][0]), xmin='100')]
    seed = dict(format='historical_paging_seed_v1', cohort='unprepared', tenant=ids['tenant'],
        page=ids['page'], kind='escalation_task', subject=ids['subject'],
        primary='fictional-legacy-primary', backup='fictional-legacy-backup',
        clock=ids['clock'], prepared_at=None, created_ids=deepcopy(ids),
        creation=dict(policy_value={'minutes': 5}, policy_version=1, sent_at=sent,
            original_deadline=deadline, original_expiry=expiry,
            policy_ref='fictional-6047-legacy', created_at_observation=sent,
            attempt_id=None, seed_xid='100'), sources=deepcopy(context),
        writer=writer, commit_returns=['seed_transaction', 'snapshot_transaction'])
    original = dict(format='historical_paging_evidence_v1', seed=seed, fresh=fresh,
        fresh_observation_matched=True, authenticated_process_evidence=False,
        seed_rows_sha256=hashlib.sha256(_serialized(rows)).hexdigest(),
        scope='PUBLIC FICTIONAL qualification output; no install/process/adoption authority',
        remaining=['trusted positive cutover reread under writer fence',
            'old process termination and distinct current process proof',
            'exact SQL/ACL installation and retained cohort qualification'])
    after = deepcopy(fresh)
    after['observed_at'] = '2026-01-01T00:00:04+00:00'
    after['rows']['pages'][0].update(acked_at='2026-01-01T00:00:03+00:00',
        acked_by='fictional-legacy-primary')
    after['row_xmins']['pages'] = ['101']
    after['page_staging'].append(dict(xmin='101', row=dict(
        staging_id='00000000-0000-4000-8000-000000000008', tenant_id=ids['tenant'],
        card_id=ids['card'], literal='page.acknowledged', payload=dict(page_id=ids['page'],
            subject_kind='escalation_task', subject_id=ids['subject'],
            _actor=dict(type='human', ref='fictional-legacy-primary')))))
    last = deepcopy(after)
    last['observed_at'] = '2026-01-01T00:00:05+00:00'
    return dict(format='historical_legacy_ack_witness_v1', sources=deepcopy(HISTORICAL_SOURCES),
        original=original, after_ack=after, after_refusal=last, ack_call_returned=True,
        refusal=dict(type='Conflict', message='legacy ACK requires the coordinated integration join'),
        authenticated_process_evidence=False, current_cutover=None), context

# Independent expected source profile, limits, SQL and output contracts.
SOURCES = {'product': {
    'delivery': 'f0b87cfa4c9fabfacc10f47b17ee49e80ba3e3ae8d9f67395c819a1d9d5f6203',
    'tenancy': '8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24',
    'capture_sql': '87edb0312e80115f5fc0a5c6ea1788b2fa4002c1bb1639cae4a6b3158b246a5f',
    'ack_sql': '56d760251c60f2908201c949d70f4133d259b35497d9c0ccd5e3075142f703bc',
    'preparation_sql': 'a4726965f78bafc689b8833e1f775d6bc124422ca07ed468bfa23a046fe57f05',
    'receipts_sql': '987821ef9ea69c98d2b01168f6522a7042866e44b4cf7fda42c0dc6c7cc24dbd'},
    'fixture': '3a4f981791c2c687e89597399cf28d9f7f51a18e2f9f47868bee94288ca67912',
    'data': 'ef41240523506e7e94c73b2195977a44f4c3bc74f19c049d00d93d585c5a6ae1'}
LIMITS = {'statement_timeout_ms':5000,'lock_timeout_ms':4000}
OUTPUT_KEYS = {'format','historical_commitment','current_sources',
    'classifier_insert','commit_response_returned','committed'}
LOCKS = (
    'LOCK TABLE spine.pages IN ACCESS EXCLUSIVE MODE NOWAIT',
    'LOCK TABLE spine.page_ack_contracts IN SHARE ROW EXCLUSIVE MODE NOWAIT',
    'LOCK TABLE spine.tenants,spine.operators,spine.cards,spine.escalation_tasks,'
    'spine.event_staging,spine.retention_clocks,spine.retention_pauses,'
    'spine.paging_deliveries,spine.paging_delivery_attempts,spine.paging_manual_fallbacks,'
    'spine.paging_preparation_settings,spine.page_source_heads,spine.page_source_captures,'
    'spine.page_source_fact_origins,spine.page_source_emergency_dependencies,'
    'spine.schema_migrations,spine.send_policy IN SHARE MODE NOWAIT')
INSERT = ("INSERT INTO spine.page_ack_contracts AS c(tenant_id,page_id,contract) "
    "VALUES (%s::uuid,%s::uuid,'legacy-v1') RETURNING to_jsonb(c),c.xmin::text")


class ModeledDatabaseFailure(Exception):
    """A fabricated exception, never a genuine PostgreSQL refusal."""
    def __init__(self, message, sqlstate, constraint=None):
        super().__init__(message)
        self.sqlstate = sqlstate
        self.diag = SimpleNamespace(constraint_name=constraint)


class _Result:
    def __init__(self, rows):
        self.rows = deepcopy(rows)

    def fetchone(self):
        return deepcopy(self.rows[0]) if self.rows else None

    def fetchall(self):
        return deepcopy(self.rows)


class _Transaction:
    def __init__(self, connection):
        self.c = connection

    def __enter__(self):
        c = self.c
        assert c.info.transaction_status == 0 and c.autocommit is True
        c.model.events.append((c.name, 'BEGIN'))
        c.info.transaction_status = 2
        c.saved_tenant = c.tenant
        c.transaction_active = True
        return self

    def __exit__(self, typ, value, tb):
        c = self.c
        c.transaction_active = False
        c.info.transaction_status = 0
        c.tenant = c.saved_tenant
        if typ is not None:
            c.model.events.append((c.name, 'OWN_CONTEXT_ROLLBACK'))
            return False
        if c.commit_error is not None:
            # A modeled response failure is not proof of rollback/durability.
            c.model.events.append((c.name, 'COMMIT_RESPONSE_ERROR'))
            raise c.commit_error
        c.committed = True
        if not c.post_idle:
            c.info.transaction_status = 2
        if c.post_tenant_change:
            c.tenant = c.post_tenant
        c.model.events.append((c.name, 'COMMIT_RETURNED'))
        return False


class _Connection:
    """Closed SQL-response model. Unrecognized statements fail assertions.

    Lifecycle cleanup methods are poison: the adapter must not own them. No
    connection is made, and this fake cannot be used as a genuine DB control.
    """
    def __init__(self, model, name, pid, tenant):
        self.model, self.name, self.pid, self.tenant = model, name, pid, tenant
        self.autocommit = True
        self.info = SimpleNamespace(transaction_status=0)
        self.transaction_active = self.committed = False
        self.role = 'fictional_companion_owner' if name == 'installer' else 'spine_app'
        self.session_user = self.role
        self.superuser = self.bypass = False
        self.row_security = 'on'
        self.owner_name = 'fictional_companion_owner'
        self.ordinary_owns = self.schema_owns = False
        self.force_rls = self.select_right = self.lock_right = self.insert_right = True
        self.database = deepcopy(model.historical['after_refusal']['authority']['database'])
        self.commit_error = None
        self.lock_failure = None
        self.lock_count = self.owner_read_round = 0
        self.post_role = None
        self.post_idle = True
        self.post_tenant_change = False
        self.post_tenant = None

    def close(self):
        raise AssertionError('caller connection closed')

    def rollback(self):
        raise AssertionError('manual rollback forbidden')

    def reset(self):
        raise AssertionError('caller connection reset')

    def transaction(self):
        return _Transaction(self)

    def execute(self, sql, params=None):
        m = self.model
        m.events.append((self.name, 'SQL', sql, deepcopy(params)))
        if self.name == 'observer':
            assert not m.installer.transaction_active, 'ordinary read under owner pages AX'
        if sql == 'SELECT spine.current_tenant()':
            return _Result([(self.tenant,)])
        if sql.startswith('SELECT current_user,session_user,'):
            role = self.post_role if self.committed and self.post_role else self.role
            return _Result([(role,self.session_user,self.superuser,self.bypass,
                self.row_security,self.tenant)])
        if sql.startswith('SELECT c.relowner::text,'):
            return _Result([('30000',self.owner_name)])
        if sql.startswith('SELECT c.relname,c.relrowsecurity,c.relforcerowsecurity,'):
            assert params == (list(OLD_RELATIONS+NEW_RELATIONS),)
            if 'pg_has_role' in sql:
                return _Result([(t,True,self.force_rls,self.ordinary_owns)
                    for t in sorted(OLD_RELATIONS+NEW_RELATIONS)])
            return _Result([(t,True,self.force_rls,self.select_right,self.lock_right)
                for t in sorted(OLD_RELATIONS+NEW_RELATIONS)])
        if sql.startswith("SELECT pg_has_role(current_user,nspowner,"):
            return _Result([(self.schema_owns,)])
        if sql.startswith('SELECT has_table_privilege(current_user,'):
            return _Result([(self.insert_right,True,True,True,True)])
        if sql.startswith('SELECT current_database(),'):
            db = self.database
            return _Result([(db['name'],db['oid'],datetime.fromisoformat(db['postmaster_started_at']),
                db['server_version_num'],self.pid,datetime.fromisoformat('2026-01-01T00:00:00+00:00'))])
        if sql in ('SET TRANSACTION ISOLATION LEVEL READ COMMITTED',
                   'SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY'):
            assert self.transaction_active
            assert sql.endswith('READ COMMITTED') if self.name == 'installer' else sql.endswith('READ ONLY')
            return _Result([])
        if sql == "SELECT set_config('TimeZone','UTC',true)":
            assert self.transaction_active
            return _Result([('UTC',)])
        if sql == "SELECT set_config('app.tenant_id',%s,true)":
            assert self.transaction_active and params == (m.seed['tenant'],)
            self.tenant = params[0]
            return _Result([(self.tenant,)])
        if sql in ("SELECT set_config('statement_timeout',%s,true)",
                   "SELECT set_config('lock_timeout',%s,true)"):
            assert self.name == 'installer' and self.transaction_active
            assert len(params) == 1 and params[0].endswith('ms')
            return _Result([(params[0],)])
        if sql in LOCKS:
            assert self.name == 'installer' and self.transaction_active
            assert sql == LOCKS[self.lock_count], 'fixed lock order changed'
            self.lock_count += 1
            if self.lock_failure == self.lock_count:
                raise m.lock_error
            m.events.append(('installer','LOCK_RETURNED',self.lock_count))
            return _Result([])
        if sql == INSERT:
            assert self.name == 'installer' and self.transaction_active and self.lock_count == 3
            assert params == (m.seed['tenant'],m.seed['page'])
            assert m.insert_count == 0, 'more than one INSERT'
            m.insert_count += 1
            m.events.append(('installer','INSERT_RETURNED'))
            return _Result(m.returning)
        if sql.startswith('SELECT to_jsonb(x),x.xmin::text FROM spine.'):
            # A finite expected-selector contract, not a general SQL parser.
            if self.name == 'installer':
                assert self.transaction_active and self.lock_count == 3
                snapshot = m.post if m.insert_count else m.pre
            else:
                assert self.transaction_active and m.installer.committed
                snapshot = m.ordinary
            for table,predicate,args in m.selections:
                expected = 'SELECT to_jsonb(x),x.xmin::text FROM spine.'+table+' x WHERE '+predicate+' ORDER BY to_jsonb(x)::text'
                if sql == expected:
                    assert params == args
                    m.events.append((self.name,'SLICE',table))
                    return _Result(list(zip(snapshot['rows'][table],snapshot['row_xmins'][table])))
            expected = ("SELECT to_jsonb(x),x.xmin::text FROM spine.event_staging x "
                "WHERE tenant_id=%s AND (payload->>'page_id'=%s OR payload->>'subject_id'=%s) ORDER BY staging_id")
            assert sql == expected and params == (m.seed['tenant'],m.seed['page'],m.seed['subject'])
            return _Result([(e['row'],e['xmin']) for e in snapshot['page_staging']])
        if sql == 'SELECT to_jsonb(x) FROM spine.schema_migrations x ORDER BY version':
            return _Result([(r,) for r in self._snapshot()['ledger']])
        if sql == ("SELECT value,version FROM spine.send_policy WHERE policy_key='oncall_page_ack' ORDER BY version DESC LIMIT 1"):
            policy = self._snapshot()['selected_policy']
            return _Result([(policy['value'],policy['version'])])
        if sql == 'SELECT clock_timestamp()':
            return _Result([(datetime.fromisoformat(self._snapshot()['observed_at']),)])
        raise AssertionError('unrecognized modeled SQL: '+sql)

    def _snapshot(self):
        if self.name == 'observer':
            return self.model.ordinary
        return self.model.post if self.model.insert_count else self.model.pre


class _Model:
    """Complete valid fabricated positive with independently specified literals."""
    def __init__(self, initial_installer_tenant=None):
        self.historical,self.context = model_historical()
        self.raw = _serialized(self.historical)
        self.commitment = _commitment(self.raw)
        self.seed = self.historical['original']['seed']
        old = self.historical['after_refusal']
        self.pre = {k:deepcopy(old[k]) for k in
            ('rows','row_xmins','ledger','selected_policy','page_staging','observed_at')}
        self.pre['rows']['pages'][0]['paging_birth_xid'] = None
        self.pre['rows']['retention_clocks'][0].update(paging_issued_xid=None,paging_issued_page_id=None)
        for table in NEW_RELATIONS:
            self.pre['rows'][table],self.pre['row_xmins'][table] = [],[]
        self.pre['observed_at'] = '2026-01-01T00:00:06+00:00'
        row = dict.fromkeys(NULL_FIELDS)
        row.update(tenant_id=self.seed['tenant'],page_id=self.seed['page'],contract='legacy-v1',historical_prepared=False)
        self.inserted = dict(row=row,xmin='102')
        self.returning = [(deepcopy(row),'102')]
        self.post = deepcopy(self.pre)
        self.post['rows']['page_ack_contracts'] = [deepcopy(row)]
        self.post['row_xmins']['page_ack_contracts'] = ['102']
        self.post['observed_at'] = '2026-01-01T00:00:07+00:00'
        self.ordinary = deepcopy(self.post)
        self.ordinary['observed_at'] = '2026-01-01T00:00:08+00:00'
        self.insert_count = 0
        self.events = []
        self.source_calls = 0
        self.source_failure = None
        self.lock_error = ModeledDatabaseFailure('modeled lock not available','55P03')
        self.installer = _Connection(self,'installer',200,initial_installer_tenant)
        self.observer = _Connection(self,'observer',201,None)
        s = self.seed
        self.selections = (
            ('tenants','tenant_id=%s',(s['tenant'],)),
            ('operators','tenant_id=%s',(s['tenant'],)),
            ('cards','tenant_id=%s AND card_id=%s',(s['tenant'],s['created_ids']['card'])),
            ('escalation_tasks','tenant_id=%s AND task_id=%s',(s['tenant'],s['subject'])),
            ('pages','tenant_id=%s AND page_id=%s',(s['tenant'],s['page'])),
            ('event_staging','tenant_id=%s AND staging_id=%s',(s['tenant'],s['created_ids']['fact'])),
            ('retention_clocks','tenant_id=%s AND clock_id=%s',(s['tenant'],s['clock'])),
            ('retention_pauses','tenant_id=%s AND clock_id=%s',(s['tenant'],s['clock'])),
            ('paging_deliveries','tenant_id=%s AND page_id=%s',(s['tenant'],s['page'])),
            ('paging_delivery_attempts','tenant_id=%s AND page_id=%s',(s['tenant'],s['page'])),
            ('paging_manual_fallbacks','tenant_id=%s AND page_id=%s',(s['tenant'],s['page'])),
            ('page_ack_contracts','tenant_id=%s AND page_id=%s',(s['tenant'],s['page'])),
            ('paging_preparation_settings','tenant_id=%s',(s['tenant'],)),
            ('page_source_heads','tenant_id=%s AND subject_kind=%s AND subject_id=%s',(s['tenant'],s['kind'],s['subject'])),
            ('page_source_captures','tenant_id=%s AND subject_kind=%s AND subject_id=%s',(s['tenant'],s['kind'],s['subject'])),
            ('page_source_fact_origins','tenant_id=%s',(s['tenant'],)),
            ('page_source_emergency_dependencies','tenant_id=%s',(s['tenant'],)))

    def sources(self):
        self.source_calls += 1
        self.events.append(('source',self.source_calls))
        if self.source_failure == self.source_calls:
            raise data.WitnessRefused('modeled exact source drift')
        return deepcopy(SOURCES)

    def invoke(self, limits=None, installer=None):
        # Only source-byte probes are modeled here. Actual ordinary/owner SQL
        # readers, data checks and transaction orchestration remain unpatched.
        with mock.patch.object(adapter,'_sources',side_effect=self.sources), \
                mock.patch.object(adapter._current,'_sources',return_value=deepcopy(SOURCES)):
            return adapter.classify_current_legacy_ack(
                self.installer if installer is None else installer,self.observer,
                self.raw,self.context,self.commitment,deepcopy(LIMITS if limits is None else limits))


class ClassifierSourceModels(unittest.TestCase):
    """P01/N01-N32 are source/data models only. ALL UNRUN in6164."""
    def refused(self, model, message, *, inserted=0, committed=False, limits=None, installer=None):
        with self.assertRaises(data.WitnessRefused) as caught:
            model.invoke(limits=limits,installer=installer)
        self.assertEqual(str(caught.exception),message)
        self.assertEqual(model.insert_count,inserted)
        self.assertIs(model.installer.committed,committed)
        return caught.exception

    def no_begin(self, model):
        self.assertFalse(any(e[1] == 'BEGIN' for e in model.events if len(e)>1))

    def no_ordinary_transaction(self, model):
        self.assertNotIn(('observer','BEGIN'),model.events)

    def assert_order(self, model):
        events = model.events
        begun = events.index(('installer','BEGIN'))
        committed = events.index(('installer','COMMIT_RETURNED'))
        for i in range(begun+1,committed):
            self.assertNotEqual(events[i][0],'observer')
        last_lock = events.index(('installer','LOCK_RETURNED',3))
        first_slice = next(i for i,e in enumerate(events) if e[:2] == ('installer','SLICE'))
        self.assertLess(last_lock,first_slice)
        self.assertLess(events.index(('installer','INSERT_RETURNED')),committed)
        self.assertLess(committed,events.index(('observer','BEGIN')))
        self.assertLess(events.index(('observer','BEGIN')),events.index(('observer','COMMIT_RETURNED')))
        installer_reads = [e[2] for e in events if e[:2] == ('installer','SLICE')]
        observer_reads = [e[2] for e in events if e[:2] == ('observer','SLICE')]
        self.assertEqual(installer_reads,list(OLD_RELATIONS+NEW_RELATIONS)*2)
        self.assertEqual(observer_reads,list(OLD_RELATIONS+NEW_RELATIONS))
        sql = [e[2] for e in events if len(e)>2 and e[1]=='SQL']
        self.assertEqual([s for s in sql if s.startswith('LOCK TABLE')],list(LOCKS))
        self.assertEqual([s for s in sql if s.startswith('INSERT')],[INSERT])
        self.assertFalse(any(s.startswith(('UPDATE','DELETE','SET ROLE','SET CONSTRAINTS')) for s in sql))

    def test_P01_complete_valid_modeled_positive_and_order(self):
        for original_context in (False,True):
            with self.subTest(installer_original_tenant=original_context):
                m = _Model()
                if original_context:
                    m.installer.tenant = m.seed['tenant']
                # Validate the complete positive input, never a stubbed historical validator.
                self.assertEqual(data.validate_historical_legacy_ack_data(m.raw,m.context,m.commitment),m.historical)
                out = m.invoke()
                self.assertEqual(set(out),OUTPUT_KEYS)
                self.assertEqual(out['classifier_insert'],m.inserted)
                self.assertIs(out['commit_response_returned'],True)
                self.assertIs(out['committed']['read_commit_returned'],True)
                self.assertEqual(out['historical_commitment'],m.commitment)
                self.assertEqual(out['current_sources'],SOURCES)
                self.assertEqual(m.insert_count,1)
                self.assertEqual(m.installer.tenant,m.seed['tenant'] if original_context else None)
                self.assertIsNone(m.observer.tenant)
                self.assert_order(m)
                # Defensive copy, not shared mutable returned source data.
                out['classifier_insert']['row']['contract'] = 'mutated model output'
                self.assertEqual(m.returning[0][0]['contract'],'legacy-v1')

    def test_N01_invalid_complete_historical_shape_precedes_connection(self):
        m = _Model()
        value = deepcopy(m.historical)
        value['extra'] = None
        m.raw = _serialized(value)
        m.commitment = _commitment(m.raw)
        self.refused(m,'exact witness shape required')
        self.assertEqual(m.events,[])

    def test_N02_independently_supplied_context_each_field(self):
        values = {'core_sha256':'0'*64,'tenancy_sha256':'0'*64,'helper_sha256':'0'*64,
            'lifetime':'different','module_lifetime_id':'00000000-0000-4000-8000-000000000099'}
        for key,value in values.items():
            with self.subTest(key=key):
                m = _Model()
                m.context[key] = value
                message = ('complete original historical source context required' if key=='module_lifetime_id'
                    else 'separately retained complete historical context required')
                self.refused(m,message)
                self.assertEqual(m.events,[])

    def test_N03_preflight_refusal_precedes_every_connection_action(self):
        m = _Model()
        m.source_failure = 1
        self.refused(m,'modeled exact source drift')
        self.assertEqual(m.events,[('source',1)])

    def test_N03_canonical_fixture_identity_is_not_a_caller_label(self):
        with mock.patch.object(adapter._current,'__name__','fictional_noncanonical'):
            with self.assertRaises(data.WitnessRefused) as caught:
                adapter._sources()
        self.assertEqual(str(caught.exception),'canonical current fixture/data modules required')

    def test_N03_fixed_fixture_and_data_bytes_not_arbitrary_hashes(self):
        # Isolate each exact byte guard; no source modules or data validators are changed.
        for target,message in ((adapter._current.__file__,'exact classifier fixture source required'),
                               (adapter._data.__file__,'exact classifier data source required')):
            original_read = adapter._Path.read_bytes
            def bytes_for_path(path):
                return b'fabricated drift' if str(path)==str(target) else original_read(path)
            with self.subTest(target=target), mock.patch.object(adapter._Path,'read_bytes',bytes_for_path):
                with self.assertRaises(data.WitnessRefused) as caught:
                    adapter._sources()
                self.assertEqual(str(caught.exception),message)

    def test_N03_closed_product_and_fixture_data_profile(self):
        changed = deepcopy(SOURCES['product'])
        changed['delivery'] = '0'*64
        with mock.patch.object(adapter._data,'CURRENT_PRODUCT_PROFILE',changed):
            with self.assertRaises(data.WitnessRefused) as caught:
                adapter._sources()
            self.assertEqual(str(caught.exception),'exact classifier product profile required')
        for key in ('fixture','data'):
            changed = deepcopy(SOURCES)
            changed[key] = 'f'*64
            # The inert shape validator accepts SHA syntax; adapter must pin bytes.
            data.validate_current_sources(changed)
            with self.subTest(key=key), mock.patch.object(adapter._current,'_sources',return_value=changed):
                with self.assertRaises(data.WitnessRefused) as caught:
                    adapter._sources()
                self.assertEqual(str(caught.exception),'exact classifier current sources required')

    def test_N04_same_object_and_each_nonidle_non_autocommit_input(self):
        m = _Model()
        self.refused(m,'classifier separate caller-owned connections required',installer=m.observer)
        self.assertEqual(m.events,[('source',1)])
        for name in ('installer','observer'):
            for attr,value in (('autocommit',False),('transaction_status',2),('transaction_status',3)):
                with self.subTest(connection=name,attribute=attr,value=value):
                    m = _Model()
                    conn = getattr(m,name)
                    setattr(conn.info if attr=='transaction_status' else conn,attr,value)
                    self.refused(m,'caller-owned idle autocommit connection required; no outer transaction')
                    self.assertEqual(m.events,[('source',1)])

    def test_N05_exact_resource_keys_types_and_selected_boundaries(self):
        invalid = ({},{'statement_timeout_ms':5000},dict(LIMITS,extra=1),
            dict(LIMITS,statement_timeout_ms=True),dict(LIMITS,lock_timeout_ms=True),
            dict(LIMITS,statement_timeout_ms=0),dict(LIMITS,lock_timeout_ms=0),
            dict(LIMITS,statement_timeout_ms=3999),dict(LIMITS,statement_timeout_ms=5001),
            dict(LIMITS,lock_timeout_ms=4001),dict(LIMITS,statement_timeout_ms=5000.0),
            dict(LIMITS,lock_timeout_ms=-1))
        for limits in invalid:
            with self.subTest(limits=limits):
                m = _Model()
                self.refused(m,'classifier bounded limits required',limits=limits)
                self.assertEqual(m.events,[('source',1)])
        for statement,lock in ((5000,4000),(4000,4000),(1,1)):
            with self.subTest(valid=(statement,lock)):
                m = _Model()
                out = m.invoke(limits={'statement_timeout_ms':statement,'lock_timeout_ms':lock})
                self.assertEqual(set(out),OUTPUT_KEYS)
                configs = [(e[2],e[3]) for e in m.events if len(e)>3 and e[0]=='installer' and e[1]=='SQL']
                self.assertIn(("SELECT set_config('statement_timeout',%s,true)",(str(statement)+'ms',)),configs)
                self.assertIn(("SELECT set_config('lock_timeout',%s,true)",(str(lock)+'ms',)),configs)

    def test_N06_ordinary_effective_role_privileges_ownership_rls(self):
        role_message = 'effective spine_app NOSUPERUSER NOBYPASSRLS with row_security=on required'
        variants = (('role','fictional_wrong',role_message),('superuser',True,role_message),
            ('bypass',True,role_message),('row_security','off',role_message),
            ('ordinary_owns',True,'all seed/core relations must FORCE RLS and be nonowned by effective role'),
            ('force_rls',False,'all seed/core relations must FORCE RLS and be nonowned by effective role'),
            ('schema_owns',True,'ordinary service must not own/inherit ownership of spine schema'))
        for attribute,value,message in variants:
            with self.subTest(attribute=attribute):
                m = _Model()
                setattr(m.observer,attribute,value)
                self.refused(m,message)
                self.no_begin(m)

    def test_N07_initial_tenant_must_not_be_overwritten(self):
        for name,message in (('installer','classifier initial installer tenant must be original or NULL'),
                             ('observer','tenant context mismatch; never overwrite an unrelated session')):
            with self.subTest(connection=name):
                m = _Model()
                getattr(m,name).tenant = '00000000-0000-4000-8000-000000000099'
                self.refused(m,message)
                self.no_begin(m)
                self.assertEqual(getattr(m,name).tenant,'00000000-0000-4000-8000-000000000099')

    def test_N08_owner_membership_label_cannot_replace_effective_owner(self):
        m = _Model()
        m.installer.role = 'fictional_owner_member'
        self.refused(m,'classifier effective installer must equal companion owner')
        self.no_begin(m)

    def test_N09_installer_superuser_bypass_rls_and_rights(self):
        variants = (('superuser',True,'classifier installer role required'),
            ('bypass',True,'classifier installer role required'),
            ('row_security','off','classifier installer role required'),
            ('force_rls',False,'classifier FORCE RLS read and lock privileges required'),
            ('select_right',False,'classifier FORCE RLS read and lock privileges required'),
            ('lock_right',False,'classifier FORCE RLS read and lock privileges required'),
            ('insert_right',False,'classifier companion INSERT and ledger/policy read-lock privileges required'))
        for attr,value,message in variants:
            with self.subTest(attribute=attr):
                m = _Model()
                setattr(m.installer,attr,value)
                self.refused(m,message)
                self.no_begin(m)

    def test_N10_database_tuple_and_actual_backend_not_just_objects(self):
        for name in ('installer','observer'):
            for key in ('name','oid','postmaster_started_at','server_version_num'):
                with self.subTest(connection=name,key=key):
                    m = _Model()
                    conn = getattr(m,name)
                    conn.database[key] = ('2026-01-02T00:00:00+00:00' if key=='postmaster_started_at' else 'different')
                    self.refused(m,'classifier distinct backends on original database required')
                    self.no_begin(m)
        m = _Model()
        m.observer.pid = m.installer.pid
        self.refused(m,'classifier distinct backends on original database required')
        self.no_begin(m)

    def test_N11_each_fixed_lock_failure_preserves_original_modeled_error(self):
        for position in (1,2,3):
            with self.subTest(lock=position):
                m = _Model()
                m.installer.lock_failure = position
                with self.assertRaises(ModeledDatabaseFailure) as caught:
                    m.invoke()
                self.assertIs(caught.exception,m.lock_error)
                self.assertEqual(caught.exception.sqlstate,'55P03')
                self.assertIsNone(caught.exception.diag.constraint_name)
                self.assertEqual(m.insert_count,0)
                self.assertNotIn(('installer','SLICE','pages'),m.events)
                self.assertIn(('installer','OWN_CONTEXT_ROLLBACK'),m.events)
                self.no_ordinary_transaction(m)

    def test_N12_all_locks_precede_every_qualifying_read(self):
        m = _Model()
        m.invoke()
        self.assert_order(m)

    def test_N13_separate_owner_reader_and_no_observer_under_pages_ax(self):
        source = inspect.getsource(adapter._owner_snapshot)
        self.assertNotIn('_current._snapshot',source)
        self.assertNotIn('_current._authority',source)
        self.assertNotIn('_current._observe',source)
        entry = inspect.getsource(adapter.classify_current_legacy_ack)
        self.assertNotIn('mock.',entry)
        m = _Model()
        m.invoke()
        self.assert_order(m)

    def test_N14_creation_snapshot_cannot_replace_latest_after_refusal(self):
        m = _Model()
        page = deepcopy(m.historical['original']['fresh']['rows']['pages'][0])
        page['paging_birth_xid'] = None
        m.pre['rows']['pages'] = [page]
        self.refused(m,'classifier latest historical values required: pages')

    def test_N15_row_key_union_and_each_added_column(self):
        for table in OLD_RELATIONS:
            if not _Model().pre['rows'][table]:
                continue  # No row keys exist in empty slices; N17 covers cardinality.
            for mutation in ('extra','missing'):
                with self.subTest(table=table,mutation=mutation):
                    m = _Model()
                    row = m.pre['rows'][table][0]
                    if mutation=='extra': row['fictional_extra_key'] = None
                    else: del row[next(iter(row))]
                    self.refused(m,'classifier exact row-key union required: '+table)
        for table,key in (('pages','paging_birth_xid'),('retention_clocks','paging_issued_xid'),
                          ('retention_clocks','paging_issued_page_id')):
            with self.subTest(table=table,addition=key):
                m = _Model()
                m.pre['rows'][table][0][key] = 'not-null'
                self.refused(m,'classifier added columns must remain NULL: '+table)
            with self.subTest(table=table,old_key=key):
                m = _Model()
                for snapshot in (m.historical['original']['seed']['writer'],m.historical['original']['fresh'],
                                 m.historical['after_ack'],m.historical['after_refusal']):
                    snapshot['rows'][table][0][key] = None
                writer_rows = m.historical['original']['seed']['writer']['rows']
                m.historical['original']['seed_rows_sha256'] = hashlib.sha256(_serialized(writer_rows)).hexdigest()
                m.raw = _serialized(m.historical)
                m.commitment = _commitment(m.raw)
                self.refused(m,'classifier exact row-key union required: '+table)

    def test_N16_json_boolean_integer_type_distinction(self):
        m = _Model()
        m.pre['rows']['tenants'][0]['synthetic'] = 1
        self.refused(m,'classifier latest historical values required: tenants')
        m = _Model()
        m.pre['rows']['operators'][0]['active'] = 1
        self.refused(m,'classifier latest historical values required: operators')

    def test_N17_each_original_slice_versions_and_cardinality(self):
        for table in OLD_RELATIONS:
            with self.subTest(table=table,mutation='cardinality'):
                m = _Model()
                m.pre['rows'][table].append({'fictional':True})
                m.pre['row_xmins'][table].append('999')
                self.refused(m,'classifier latest historical cardinality required: '+table)
            if _Model().pre['row_xmins'][table]:
                with self.subTest(table=table,mutation='xmin'):
                    m = _Model()
                    m.pre['row_xmins'][table][0] = '999'
                    self.refused(m,'classifier latest historical versions required: '+table)

    def test_N18_expanded_two_fact_vector_each_mutation(self):
        for mutation in ('missing','extra','reordered','payload','xmin'):
            with self.subTest(mutation=mutation):
                m = _Model()
                facts = m.pre['page_staging']
                if mutation=='missing': facts.pop()
                elif mutation=='extra': facts.append(deepcopy(facts[-1]))
                elif mutation=='reordered': facts.reverse()
                elif mutation=='payload': facts[-1]['row']['payload']['_actor']['ref'] = 'fictional_wrong'
                else: facts[-1]['xmin'] = '999'
                self.refused(m,'classifier retained associated staging required')

    def test_N19_each_six_new_slices_independently_empty(self):
        for table in NEW_RELATIONS:
            with self.subTest(table=table):
                m = _Model()
                m.pre['rows'][table] = [{'fictional':'extra'}]
                m.pre['row_xmins'][table] = ['999']
                self.refused(m,'classifier exact new slice required: '+table)

    def test_N20_ledger_and_selected_policy_independently(self):
        for key,message in (('ledger','classifier retained ledger required'),
                            ('selected_policy','classifier retained selected policy required')):
            with self.subTest(key=key):
                m = _Model()
                if key=='ledger': m.pre[key].append({'version':'fictional-extra'})
                else: m.pre[key]['version'] += 1
                self.refused(m,message)

    def test_N21_source_drift_immediately_before_insert(self):
        m = _Model()
        m.source_failure = 3
        self.refused(m,'modeled exact source drift')
        self.assertIn(('installer','OWN_CONTEXT_ROLLBACK'),m.events)
        self.no_ordinary_transaction(m)

    def test_N22_actual_returning_cardinality_keys_and_all_values(self):
        for returned in ([],[({},'102'),({},'103')]):
            with self.subTest(cardinality=len(returned)):
                m = _Model()
                m.returning = returned
                self.refused(m,'classifier one RETURNING row required',inserted=1)
        for change in ('missing_key','extra_key','tenant_id','page_id','contract','historical_prepared')+NULL_FIELDS:
            with self.subTest(change=change):
                m = _Model()
                row = m.returning[0][0]
                message = 'classifier exact legacy RETURNING values required'
                if change=='missing_key':
                    del row['contract']
                    message = 'classifier exact fifteen-key RETURNING row required'
                elif change=='extra_key':
                    row['fictional_extra'] = None
                    message = 'classifier exact fifteen-key RETURNING row required'
                elif change=='historical_prepared': row[change] = 0
                else: row[change] = 'fictional_wrong'
                self.refused(m,message,inserted=1)
                self.no_ordinary_transaction(m)

    def test_N23_returning_xmin_must_be_actual_ascii_decimal_text(self):
        for version in (None,102,'','１２３','1.0','-1',' 102'):
            with self.subTest(version=version):
                m = _Model()
                m.returning = [(deepcopy(m.inserted['row']),version)]
                self.refused(m,'classifier actual RETURNING xmin text required',inserted=1)
        m = _Model()
        m.returning = [(deepcopy(m.inserted['row']),)]
        self.refused(m,'classifier one RETURNING row required',inserted=1)

    def test_N24_precommit_each_original_and_new_slice_mutation(self):
        for table in OLD_RELATIONS:
            with self.subTest(table=table):
                m = _Model()
                if m.post['row_xmins'][table]:
                    m.post['row_xmins'][table][0] = '999'
                    message = 'classifier latest historical versions required: '+table
                else:
                    m.post['rows'][table].append({'fictional':True})
                    m.post['row_xmins'][table].append('999')
                    message = 'classifier latest historical cardinality required: '+table
                self.refused(m,message,inserted=1)
                self.assertIn(('installer','OWN_CONTEXT_ROLLBACK'),m.events)
        for table in NEW_RELATIONS:
            with self.subTest(table=table):
                m = _Model()
                m.post['rows'][table].append({'fictional':True})
                m.post['row_xmins'][table].append('999')
                self.refused(m,'classifier exact new slice required: '+table,inserted=1)
        for mutation in ('row','xmin'):
            with self.subTest(companion=mutation):
                m = _Model()
                if mutation=='row': m.post['rows']['page_ack_contracts'][0]['contract'] = 'fictional_wrong'
                else: m.post['row_xmins']['page_ack_contracts'][0] = '999'
                self.refused(m,'classifier exact new slice required: page_ack_contracts',inserted=1)
        for key,message in (('ledger','classifier retained ledger required'),
                            ('selected_policy','classifier retained selected policy required'),
                            ('page_staging','classifier retained associated staging required')):
            with self.subTest(field=key):
                m = _Model()
                if key=='ledger': m.post[key].append({'version':'fictional'})
                elif key=='selected_policy': m.post[key]['version'] += 1
                else: m.post[key].pop()
                self.refused(m,message,inserted=1)

    def test_N24_source_drift_before_context_exit_prevents_commit_flag(self):
        m = _Model()
        m.source_failure = 4
        self.refused(m,'modeled exact source drift',inserted=1)
        self.assertIn(('installer','OWN_CONTEXT_ROLLBACK'),m.events)
        self.no_ordinary_transaction(m)

    def test_N25_modeled_deferred_commit_error_is_not_returning_success(self):
        m = _Model()
        error = ModeledDatabaseFailure('modeled deferred failure','23514','fictional_deferred_guard')
        m.installer.commit_error = error
        with self.assertRaises(ModeledDatabaseFailure) as caught:
            m.invoke()
        self.assertIs(caught.exception,error)
        self.assertEqual(m.insert_count,1)
        self.assertNotIn(('installer','COMMIT_RETURNED'),m.events)
        self.no_ordinary_transaction(m)

    def test_N26_modeled_uncertain_commit_no_retry_or_rollback_claim(self):
        m = _Model()
        error = ConnectionError('modeled lost COMMIT response; durable outcome unknown')
        m.installer.commit_error = error
        with self.assertRaises(ConnectionError) as caught:
            m.invoke()
        self.assertIs(caught.exception,error)
        self.assertEqual(m.insert_count,1)
        self.assertNotIn(('installer','COMMIT_RETURNED'),m.events)
        self.assertNotIn(('installer','OWN_CONTEXT_ROLLBACK'),m.events)
        self.no_ordinary_transaction(m)

    def test_N27_commit_returns_then_source_or_installer_postcheck_refuses(self):
        m = _Model()
        m.source_failure = 5
        self.refused(m,'modeled exact source drift',inserted=1,committed=True)
        self.no_ordinary_transaction(m)
        self.assertNotIn(('installer','OWN_CONTEXT_ROLLBACK'),m.events)
        m = _Model()
        m.installer.post_role = 'fictional_changed_owner'
        self.refused(m,'classifier effective installer must equal companion owner',inserted=1,committed=True)
        self.no_ordinary_transaction(m)
        self.assertNotIn(('installer','OWN_CONTEXT_ROLLBACK'),m.events)

    def test_N27_committed_installer_idle_and_initial_context_postchecks(self):
        m = _Model()
        m.installer.post_idle = False
        self.refused(m,'caller-owned idle autocommit connection required; no outer transaction',
            inserted=1,committed=True)
        self.no_ordinary_transaction(m)
        self.assertNotIn(('installer','OWN_CONTEXT_ROLLBACK'),m.events)
        m = _Model()
        m.installer.post_tenant_change = True
        m.installer.post_tenant = m.seed['tenant']
        self.refused(m,'classifier installer tenant context required',inserted=1,committed=True)
        self.no_ordinary_transaction(m)
        self.assertNotIn(('installer','OWN_CONTEXT_ROLLBACK'),m.events)

    def test_N28_outer_source_guard_precedes_helper_tenant_probe(self):
        m = _Model()
        m.source_failure = 5
        self.refused(m,'modeled exact source drift',inserted=1,committed=True)
        tail = m.events[m.events.index(('installer','COMMIT_RETURNED'))+1:]
        self.assertFalse(any(e[0]=='observer' and len(e)>1 and e[1]=='SQL' for e in tail))

    def test_N29_modeled_read_commit_response_loss_returns_no_cutover(self):
        m = _Model()
        error = ConnectionError('modeled ordinary read COMMIT response lost')
        m.observer.commit_error = error
        with self.assertRaises(ConnectionError) as caught:
            m.invoke()
        self.assertIs(caught.exception,error)
        self.assertIn(('installer','COMMIT_RETURNED'),m.events)
        self.assertNotIn(('observer','COMMIT_RETURNED'),m.events)
        self.assertEqual(m.insert_count,1)

    def test_N30_committed_actual_companion_version_must_equal_returned_pair(self):
        for change in ('xmin','row'):
            with self.subTest(change=change):
                m = _Model()
                if change=='xmin':
                    m.ordinary['row_xmins']['page_ack_contracts'] = ['999']
                    message = 'committed classifier row/version binding required'
                else:
                    # A changed row cannot remain positive under the exact15-key
                    # current validator; that earlier exact refusal is required.
                    m.ordinary['rows']['page_ack_contracts'][0]['policy_ref'] = 'fictional_wrong'
                    message = 'unprepared legacy companion metadata required'
                self.refused(m,message,inserted=1,committed=True)

    def test_N31_committed_original_vectors_and_each_other_new_slice(self):
        for table in OLD_RELATIONS:
            with self.subTest(table=table):
                m = _Model()
                if m.ordinary['row_xmins'][table]:
                    m.ordinary['row_xmins'][table][0] = '999'
                    message = 'latest historical row versions required: '+table
                else:
                    m.ordinary['rows'][table].append({'fictional':True})
                    m.ordinary['row_xmins'][table].append('999')
                    message = 'latest historical row cardinality required: '+table
                self.refused(m,message,inserted=1,committed=True)
        for table in NEW_RELATIONS[1:]:
            with self.subTest(table=table):
                m = _Model()
                m.ordinary['rows'][table].append({'fictional':True})
                m.ordinary['row_xmins'][table].append('999')
                self.refused(m,'empty current slice required: '+table,inserted=1,committed=True)
        for key in ('page_staging','ledger','selected_policy','values'):
            with self.subTest(field=key):
                m = _Model()
                message = 'retained ledger and selected policy required'
                if key=='page_staging':
                    m.ordinary[key].pop()
                    message = 'exact retained associated staging required'
                elif key=='ledger': m.ordinary[key].append({'version':'fictional'})
                elif key=='selected_policy': m.ordinary[key]['version'] += 1
                else:
                    m.ordinary['rows']['tenants'][0]['synthetic'] = 1
                    message = 'latest historical row values required: tenants'
                self.refused(m,message,inserted=1,committed=True)

    def test_N32_signature_and_output_carry_no_manufactured_authority(self):
        self.assertEqual(list(inspect.signature(adapter.classify_current_legacy_ack).parameters),
            ['installer','observer','historical_bytes','expected_historical_source_context',
             'retained_historical_commitment','limits'])
        out = _Model().invoke()
        self.assertEqual(set(out),OUTPUT_KEYS)
        self.assertNotIn('qualification',out)
        self.assertNotIn('fence_held',out)
        self.assertNotIn('authenticated_process_evidence',out)
