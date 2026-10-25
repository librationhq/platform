"""6173 finite supplied-data/orchestration controls. ALL UNRUN.

Every model is fabricated fictional JSON/resource behavior, not a PostgreSQL
oracle, historical producer, installed/trigger proof, native resource selector,
worker custody or authorization. No environment, DSN, network, grants or factory.
G01-G09 require separately admitted genuine evidence. Exact supplied-resource
seams at the tail assert only the admitted interfaces; none mints missing proof.
Consumer patch/setup, concurrency and current-issued-clock setup are out of scope.
"""
import ast
from copy import deepcopy
from datetime import datetime
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest import mock
from qualification import prepared_atomic_cutover as cut
from packages.spine.tests import legacy_ack_witness_data as data

CASES = ('nonfinite_clock', 'finite_policy_mismatch', 'absent_head')
OLD = ('tenants', 'operators', 'cards', 'escalation_tasks', 'pages', 'event_staging',
    'retention_clocks', 'retention_pauses', 'paging_deliveries',
    'paging_delivery_attempts', 'paging_manual_fallbacks')
NEW = ('page_ack_contracts', 'paging_preparation_settings', 'page_source_heads',
    'page_source_captures', 'page_source_fact_origins', 'page_source_emergency_dependencies')
NULLS = ('birth_origin', 'policy_ref', 'policy_revision', 'retention_seconds',
    'registration_sha256', 'birth_settings_revision', 'backup_settings_revision',
    'issued_xid', 'last_preparation_visit_at')
PRODUCT = {
    'delivery': 'f0b87cfa4c9fabfacc10f47b17ee49e80ba3e3ae8d9f67395c819a1d9d5f6203',
    'tenancy': '8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24',
    'capture_sql': '87edb0312e80115f5fc0a5c6ea1788b2fa4002c1bb1639cae4a6b3158b246a5f',
    'ack_sql': '56d760251c60f2908201c949d70f4133d259b35497d9c0ccd5e3075142f703bc',
    'preparation_sql': 'a4726965f78bafc689b8833e1f775d6bc124422ca07ed468bfa23a046fe57f05',
    'receipts_sql': '987821ef9ea69c98d2b01168f6522a7042866e44b4cf7fda42c0dc6c7cc24dbd'}
SOURCES = dict(product=PRODUCT,
    fixture='3a4f981791c2c687e89597399cf28d9f7f51a18e2f9f47868bee94288ca67912',
    data='ef41240523506e7e94c73b2195977a44f4c3bc74f19c049d00d93d585c5a6ae1')
DATABASE = dict(name='fictional_prepared', oid='20000',
    postmaster_started_at='2026-01-01T00:00:00+00:00', server_version_num='170000')
LIMITS = dict(statement_timeout_ms=5000, lock_timeout_ms=4000)


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()


def commitment(raw):
    return dict(bytes=len(raw), SHA256=hashlib.sha256(raw).hexdigest())


def model_authority(tenant, pid, relations=OLD):
    return dict(current_user='spine_app', session_user='spine_app', rolsuper=False,
        rolbypassrls=False, row_security='on', tenant=tenant,
        relations=[dict(name=t, rls=True, force_rls=True, owns=False) for t in sorted(relations)],
        database=deepcopy(DATABASE), backend=dict(pid=pid, started_at='2026-01-01T00:00:00+00:00'))


def model_historical(index):
    """Independent literal prepared contract, never an actual seed producer."""
    ids = {key: f'00000000-0000-4000-8000-{index*100+n:012d}' for n, key in
        enumerate(('tenant', 'card', 'subject', 'page', 'clock', 'fact'), 1)}
    attempt = f'00000000-0000-4000-8000-{index*100+7:012d}'
    sent = '2026-01-01T00:00:00+00:00'
    deadline, expiry = '2026-01-01T00:05:00+00:00', '2026-01-01T02:05:00+00:00'
    primary, backup = 'fictional-legacy-primary', 'fictional-legacy-backup'
    context = dict(core_sha256='d6bd56f67ed452a79deb751dd678a35a2fc6a0e2e0ac4b75c7c9c9d14f1fd562',
        tenancy_sha256='8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24',
        helper_sha256='28642e5adac392baadb48cb50ff566160577a1265294bcad135012713bec4fba',
        lifetime='historical_pre_capture_only', module_lifetime_id='00000000-0000-4000-8000-000000009999')
    rows = {table: [] for table in OLD}
    rows.update(tenants=[dict(tenant_id=ids['tenant'], synthetic=True)],
        operators=[dict(tenant_id=ids['tenant'], handle=h, active=True) for h in (backup, primary)],
        cards=[dict(tenant_id=ids['tenant'], card_id=ids['card'])],
        escalation_tasks=[dict(tenant_id=ids['tenant'], task_id=ids['subject'], card_id=ids['card'],
            kind='waiting_card', resolved_at=None)],
        pages=[dict(tenant_id=ids['tenant'], page_id=ids['page'], subject_kind='escalation_task',
            subject_id=ids['subject'], card_id=ids['card'], contact_ref=primary, channel='seam',
            sent_at=sent, ack_deadline=deadline, acked_at=None, acked_by=None)],
        event_staging=[dict(tenant_id=ids['tenant'], staging_id=ids['fact'], card_id=ids['card'],
            literal='page.sent', payload=dict(page_id=ids['page'], subject_kind='escalation_task',
                subject_id=ids['subject'], contact=primary, channel='seam', ack_deadline=deadline,
                _actor=dict(type='system_job', ref='paging.sweep')))],
        retention_clocks=[dict(tenant_id=ids['tenant'], clock_id=ids['clock'], subject_ref='page:'+ids['page'],
            data_class='delivery_notice', policy_ref='fictional-6047-legacy', state='running', expires_at=expiry)],
        paging_deliveries=[dict(tenant_id=ids['tenant'], page_id=ids['page'], root_binding_sha256='a'*64,
            primary_ref=primary, backup_ref=backup, ack_seconds=300, ack_policy_version=1,
            original_deadline=deadline, retention_clock_id=ids['clock'], retention_policy_ref='fictional-6047-legacy',
            retention_expires_at=expiry, phase='primary', active_slot='primary', next_due_at=deadline,
            prepared_at=sent, escalated_at=None, manual_required_at=None, acked_at=None, acked_by=None,
            last_observed_at=sent)],
        paging_delivery_attempts=[dict(tenant_id=ids['tenant'], attempt_id=attempt, page_id=ids['page'],
            slot='primary', recipient_ref=primary, state='ready', created_at=sent, submitted_at=None,
            observed_at=None, reconciled_at=None, lease_token=None, lease_until=None, lease_kind=None,
            receipt=None)])
    writer = dict(cohort='prepared', authority=model_authority(ids['tenant'], 100), rows=deepcopy(rows),
        row_xmins={t: ['100']*len(r) for t, r in rows.items()},
        ledger=[dict(version=f'{n:04d}') for n in range(1, 139)],
        selected_policy=dict(value={'minutes': 5}, version=1), observed_at='2026-01-01T00:00:01+00:00',
        capture_relations_absent=True, read_commit_returned=True)
    fresh = deepcopy(writer)
    fresh['authority']['backend']['pid'] = 101
    fresh['observed_at'] = '2026-01-01T00:00:02+00:00'
    seed = dict(format='historical_paging_seed_v1', cohort='prepared', tenant=ids['tenant'], page=ids['page'],
        kind='escalation_task', subject=ids['subject'], primary=primary, backup=backup, clock=ids['clock'],
        prepared_at=sent, created_ids=ids, creation=dict(policy_value={'minutes': 5}, policy_version=1,
            sent_at=sent, original_deadline=deadline, original_expiry=expiry,
            policy_ref='fictional-6047-legacy', created_at_observation=sent, attempt_id=attempt, seed_xid='100'),
        sources=deepcopy(context), writer=writer,
        commit_returns=['seed_transaction', 'prepare_transaction', 'snapshot_transaction'])
    evidence = dict(format='historical_paging_evidence_v1', seed=seed, fresh=fresh,
        fresh_observation_matched=True, authenticated_process_evidence=False,
        seed_rows_sha256=hashlib.sha256(encoded(rows)).hexdigest(),
        scope='PUBLIC FICTIONAL qualification output; no install/process/adoption authority',
        remaining=['trusted positive cutover reread under writer fence',
            'old process termination and distinct current process proof',
            'exact SQL/ACL installation and retained cohort qualification'])
    return evidence, context


def model_cases():
    result = {}
    for i, name in enumerate(CASES, 1):
        evidence, context = model_historical(i)
        raw = encoded(evidence)
        result[name] = dict(historical_bytes=raw, expected_historical_source_context=context,
            retained_historical_commitment=commitment(raw))
    return result


def replace_evidence(cases, case, change):
    """Recommit altered model bytes so semantic negatives are not checksum-only."""
    value = json.loads(cases[case]['historical_bytes'])
    change(value)
    raw = encoded(value)
    cases[case]['historical_bytes'], cases[case]['retained_historical_commitment'] = raw, commitment(raw)


def model_current(evidence, inserted=None, ordinary=False):
    old = evidence['fresh']
    rows, xmins = deepcopy(old['rows']), deepcopy(old['row_xmins'])
    rows['pages'][0]['paging_birth_xid'] = None
    rows['retention_clocks'][0].update(paging_issued_xid=None, paging_issued_page_id=None)
    for table in NEW:
        rows[table], xmins[table] = [], []
    if inserted is not None:
        rows['page_ack_contracts'], xmins['page_ack_contracts'] = [deepcopy(inserted['row'])], [inserted['xmin']]
    value = dict(rows=rows, row_xmins=xmins, ledger=deepcopy(old['ledger']),
        selected_policy=deepcopy(old['selected_policy']),
        page_staging=[dict(row=deepcopy(old['rows']['event_staging'][0]), xmin='100')],
        observed_at='2026-01-01T00:00:08+00:00')
    if ordinary:
        authority = model_authority(evidence['seed']['tenant'], 201, OLD+NEW)
        authority['schema_owned'] = False
        value.update(authority=authority, read_commit_returned=True, current_source_profile=deepcopy(SOURCES))
    return value


def model_insert(seed):
    row = dict.fromkeys(NULLS)
    row.update(tenant_id=seed['tenant'], page_id=seed['page'], contract='joined-v1',
        historical_prepared=True, backup_ref=seed['backup'], retention_clock_id=seed['clock'])
    return dict(row=row, xmin='200')


class ModeledCommitFailure(RuntimeError):
    """Fabricated deferred/response failure, no PostgreSQL claim."""


class ModelConnection:
    """Finite fake resource routing exact SQL families, never a SQL interpreter."""
    def __init__(self, evidence, log, *, owner, store):
        self.evidence, self.log, self.owner, self.store = evidence, log, owner, store
        self.autocommit = True
        self.info = SimpleNamespace(transaction_status=0)
        self.tenant = None
        self.pid = 200 if owner else 201
        self.role = 'fictional_companion_owner' if owner else 'spine_app'
        self.superuser, self.bypass, self.security = False, False, 'on'
        self.force_rls, self.read_right, self.lock_right, self.insert_right = True, True, True, True
        self.duplicate_relation = False
        self.owns_schema = False
        self.database = deepcopy(DATABASE)
        self.staged = None
        self.active = False
        self.commit_error = None
        self.lock_error = None
        self.binding = 'a'*64
        self.change_return = None
        self.change_snapshot = None
        self.change_committed = None
        self.read_commit_error = None

    def transaction(self):
        resource = self
        class Transaction:
            def __enter__(self):
                resource.log.append(('BEGIN', resource.owner))
                self.tenant = resource.tenant
                resource.active = True
                return self
            def __exit__(self, exc_type, exc, traceback):
                resource.active = False
                resource.tenant = self.tenant
                if exc_type is not None:
                    resource.log.append(('ROLLBACK', resource.owner))
                    resource.staged = None
                    return False
                if resource.owner:
                    resource.log.append(('COMMIT_ATTEMPT', True))
                    if resource.commit_error is not None:
                        if getattr(resource.commit_error, 'may_be_durable', False):
                            resource.store['inserted'] = deepcopy(resource.staged)
                        resource.log.append(('COMMIT_ERROR', True))
                        raise resource.commit_error
                    resource.store['inserted'] = deepcopy(resource.staged)
                    resource.log.append(('COMMIT_RESPONSE', True))
                else:
                    resource.log.append(('READ_COMMIT_ATTEMPT', False))
                    if resource.read_commit_error is not None:
                        resource.log.append(('READ_COMMIT_ERROR', False))
                        raise resource.read_commit_error
                    resource.log.append(('READ_COMMIT_RESPONSE', False))
                return False
        return Transaction()

    def execute(self, sql, args=None):
        self.log.append(('SQL', self.owner, sql, args))
        if sql.startswith('LOCK TABLE'):
            if self.lock_error is not None:
                raise self.lock_error
            answer = []
        elif sql.startswith('SET TRANSACTION') or "set_config('TimeZone'" in sql or \
                "set_config('statement_timeout'" in sql or "set_config('lock_timeout'" in sql:
            answer = []
        elif "set_config('app.tenant_id'" in sql:
            self.tenant = args[0]
            answer = [(self.tenant,)]
        elif sql == 'SELECT spine.current_tenant()':
            answer = [(self.tenant,)]
        elif 'FROM pg_roles' in sql:
            answer = [(self.role, self.role, self.superuser, self.bypass, self.security, self.tenant)]
        elif 'SELECT c.relowner::text' in sql:
            answer = [('20001', 'fictional_companion_owner')]
        elif 'FROM pg_class' in sql:
            answer = [(t, True, self.force_rls, self.read_right, self.lock_right) if self.owner
                else (t, True, self.force_rls, False) for t in sorted(OLD+NEW)]
            if self.duplicate_relation:
                answer.append(answer[0])
        elif 'nspowner' in sql:
            answer = [(self.owns_schema,)]
        elif sql.startswith('SELECT has_table_privilege'):
            answer = [(self.insert_right, self.read_right, self.lock_right, self.read_right, self.lock_right)]
        elif 'pg_postmaster_start_time()' in sql:
            answer = [(self.database['name'], self.database['oid'],
                datetime.fromisoformat(self.database['postmaster_started_at']),
                self.database['server_version_num'], self.pid, datetime.fromisoformat('2026-01-01T00:00:00+00:00'))]
        elif sql.startswith('INSERT INTO'):
            self.staged = model_insert(self.evidence['seed'])
            if self.change_return is not None:
                self.change_return(self.staged)
            answer = [(deepcopy(self.staged['row']), self.staged['xmin'])]
        elif 'paging_ack_binding(p)' in sql:
            answer = [(self.binding,)]
        else:
            inserted = self.staged if self.owner else self.store.get('inserted')
            snapshot = model_current(self.evidence, inserted)
            if self.change_snapshot is not None:
                self.change_snapshot(snapshot)
            if not self.owner and self.change_committed is not None:
                self.change_committed(snapshot)
            if 'schema_migrations x ORDER BY version' in sql:
                answer = [(r,) for r in snapshot['ledger']]
            elif 'FROM spine.send_policy' in sql:
                p = snapshot['selected_policy']
                answer = [(p['value'], p['version'])]
            elif "payload->>'page_id'" in sql:
                answer = [(r['row'], r['xmin']) for r in snapshot['page_staging']]
            elif sql == 'SELECT clock_timestamp()':
                answer = [(datetime.fromisoformat(snapshot['observed_at']),)]
            elif sql.startswith('SELECT to_jsonb(x),x.xmin::text FROM spine.'):
                table = sql.split('FROM spine.', 1)[1].split(' ', 1)[0]
                answer = list(zip(snapshot['rows'][table], snapshot['row_xmins'][table]))
            else:
                raise AssertionError('unexpected model SQL: '+sql)
        return SimpleNamespace(fetchone=lambda: answer[0] if answer else None,
            fetchall=lambda: deepcopy(answer))


class PreparedModels(unittest.TestCase):
    def setUp(self):
        self.cases = model_cases()
        self.case = CASES[0]
        self.evidence = json.loads(self.cases[self.case]['historical_bytes'])
        self.log, self.store = [], {}
        self.owner = ModelConnection(self.evidence, self.log, owner=True, store=self.store)
        self.observer = ModelConnection(self.evidence, self.log, owner=False, store=self.store)

    def classify(self, limits=None):
        with mock.patch.object(cut, '_sources', return_value=deepcopy(SOURCES)), \
                mock.patch.object(cut._current, '_sources', return_value=deepcopy(SOURCES)):
            return cut.classify_prepared_atomic_case(self.owner, self.observer, case=self.case,
                historical_cases=self.cases, limits=LIMITS if limits is None else limits)

    def inert_refused(self, cases=None, limits=None):
        if cases is not None:
            self.cases = cases
        with self.assertRaises(data.WitnessRefused):
            self.classify(limits)
        self.assertEqual(self.log, [])

    def test_P01_all_three_complete_prepared_model_positives_and_order(self):
        for name in CASES:
            with self.subTest(case=name):
                self.setUp()
                self.case = name
                self.evidence = json.loads(self.cases[name]['historical_bytes'])
                self.owner.evidence = self.observer.evidence = self.evidence
                value = self.classify()
                self.assertEqual(set(value), {'format', 'case', 'historical_commitments',
                    'current_sources', 'classifier_insert', 'commit_response_returned', 'committed'})
                self.assertEqual(value['case'], name)
                self.assertIs(value['commit_response_returned'], True)
                self.assertEqual(value['classifier_insert'], model_insert(self.evidence['seed']))
                self.assertEqual(value['committed']['rows']['page_ack_contracts'], [value['classifier_insert']['row']])
                self.assertEqual(sum(x[0] == 'BEGIN' and x[1] is True for x in self.log), 1)
                commit_at = self.log.index(('COMMIT_RESPONSE', True))
                observer_read = next(i for i, x in enumerate(self.log)
                    if x[0] == 'SQL' and x[1] is False and 'SELECT to_jsonb' in x[2])
                self.assertLess(commit_at, observer_read)
                self.assertIn(('READ_COMMIT_RESPONSE', False), self.log)
                self.assertIsNone(self.owner.tenant)
                self.assertIsNone(self.observer.tenant)

    def test_P02_case_roster_and_cross_case_identity_reuse(self):
        for name in ('unknown', None, True):
            with self.subTest(name=name):
                self.setUp()
                self.case = name
                self.inert_refused()
        for mutation in ('missing', 'extra', 'reuse'):
            with self.subTest(mutation=mutation):
                self.setUp()
                if mutation == 'missing': del self.cases[CASES[1]]
                if mutation == 'extra': self.cases['extra'] = deepcopy(self.cases[CASES[0]])
                if mutation == 'reuse': self.cases[CASES[1]] = deepcopy(self.cases[CASES[0]])
                self.inert_refused()

    def test_P02_each_actual_creation_UUID_is_independently_disjoint(self):
        for key in ('tenant', 'card', 'subject', 'page', 'clock', 'fact', 'attempt'):
            with self.subTest(identity=key):
                self.setUp()
                first = json.loads(self.cases[CASES[0]]['historical_bytes'])
                second = json.loads(self.cases[CASES[1]]['historical_bytes'])
                original = second['seed']['creation']['attempt_id'] if key == 'attempt' else second['seed']['created_ids'][key]
                reused = first['seed']['creation']['attempt_id'] if key == 'attempt' else first['seed']['created_ids'][key]
                # Replace every model reference, then restore its literal row digest.
                changed = json.loads(encoded(second).decode().replace(original, reused))
                changed['seed_rows_sha256'] = hashlib.sha256(encoded(changed['seed']['writer']['rows'])).hexdigest()
                raw = encoded(changed)
                self.cases[CASES[1]]['historical_bytes'] = raw
                self.cases[CASES[1]]['retained_historical_commitment'] = commitment(raw)
                with self.assertRaisesRegex(data.WitnessRefused, 'disjoint actual creation'):
                    self.classify()
                self.assertEqual(self.log, [])

    def test_P03_bytes_envelope_duplicate_nonfinite_and_type_negatives(self):
        for raw in (b'', b'x'*4194305, bytearray(b'{}'), '{}', b'\xff', b'{',
                b'{"format":1,"format":2}', b'{"x":NaN}', b'{"x":Infinity}', b'{"x":1e999}'):
            with self.subTest(raw_type=type(raw), size=len(raw)):
                self.setUp()
                self.cases[CASES[0]]['historical_bytes'] = raw
                if type(raw) is bytes:
                    self.cases[CASES[0]]['retained_historical_commitment'] = commitment(raw)
                self.inert_refused()
        self.setUp()
        replace_evidence(self.cases, CASES[0], lambda v: v.update(extra=True))
        self.inert_refused()

    def test_P04_commitment_shape_size_hash_and_independence_boundary(self):
        for change in (lambda v: v.update(bytes=True), lambda v: v.update(bytes=v['bytes']+1),
                lambda v: v.update(SHA256='0'*64), lambda v: v.update(extra=0)):
            with self.subTest(change=change):
                self.setUp()
                change(self.cases[CASES[0]]['retained_historical_commitment'])
                self.inert_refused()
        # A self-consistent fabricated commitment still passes only consistency.
        self.setUp()
        decoded, _ = cut._historical_cases(self.cases)
        self.assertIs(decoded[CASES[0]]['authenticated_process_evidence'], False)

    def test_P05_all_context_fields_are_closed_and_canonical(self):
        for key, changed in (('core_sha256', '0'*64), ('tenancy_sha256', '0'*64),
                ('helper_sha256', '0'*64), ('lifetime', 'current'),
                ('module_lifetime_id', 'not-a-uuid'), ('extra', True)):
            with self.subTest(key=key):
                self.setUp()
                self.cases[CASES[0]]['expected_historical_source_context'][key] = changed
                self.inert_refused()
        self.setUp()
        del self.cases[CASES[0]]['expected_historical_source_context']
        self.inert_refused()

    def test_P06_unchanged_qualifier_envelope_and_no_authentication_promotion(self):
        for key, value in (('seed_rows_sha256', 'b'*64), ('scope', 'qualified'),
                ('authenticated_process_evidence', True), ('fresh_observation_matched', 1),
                ('remaining', [])):
            with self.subTest(key=key):
                self.setUp()
                replace_evidence(self.cases, CASES[0], lambda v: v.update({key: value}))
                self.inert_refused()

    def test_P07_prepared_state_commits_and_highwater_are_not_relabelled(self):
        changes = (
            lambda v: v['seed'].update(cohort='unprepared'),
            lambda v: v['seed']['commit_returns'].remove('prepare_transaction'),
            lambda v: v['seed'].update(prepared_at='2026-01-01T00:00:01+00:00'),
            lambda v: v['fresh']['rows']['pages'][0].update(acked_by='fictional-legacy-primary'),
            lambda v: v['fresh']['rows']['paging_delivery_attempts'][0].update(state='accepted'),
            lambda v: v['fresh']['rows']['paging_delivery_attempts'][0].update(slot='backup'),
            lambda v: v['fresh']['rows']['paging_delivery_attempts'][0].update(recipient_ref='fictional-other'),
            lambda v: v['fresh']['rows']['paging_deliveries'][0].update(last_observed_at='2026-01-01T00:00:01+00:00'))
        for change in changes:
            with self.subTest(change=change):
                self.setUp()
                replace_evidence(self.cases, CASES[0], change)
                self.inert_refused()

    def test_P08_closed_rows_xmins_authority_and_writer_fresh_equality(self):
        changes = (
            lambda v: v['fresh']['rows'].update(extra=[]),
            lambda v: v['fresh']['row_xmins'].pop('tenants'),
            lambda v: v['fresh']['rows']['paging_deliveries'].clear(),
            lambda v: v['fresh']['row_xmins']['pages'].__setitem__(0, 100),
            lambda v: v['fresh']['authority']['relations'].append(deepcopy(v['fresh']['authority']['relations'][0])),
            lambda v: v['fresh']['rows']['operators'][0].update(active=1),
            lambda v: v['fresh']['row_xmins']['pages'].__setitem__(0, '101'),
            lambda v: (v['seed']['writer']['rows']['cards'][0].update(optional_scalar=1),
                v['fresh']['rows']['cards'][0].update(optional_scalar=True)))
        for change in changes:
            with self.subTest(change=change):
                self.setUp()
                replace_evidence(self.cases, CASES[0], change)
                self.inert_refused()

    def test_P09_full_fact_actor_duty_and_current_SQL_binding(self):
        changes = (
            lambda v: v['fresh']['rows']['event_staging'][0]['payload'].update(extra='unbound'),
            lambda v: v['fresh']['rows']['event_staging'][0]['payload']['_actor'].update(ref='other'),
            lambda v: v['fresh']['rows']['escalation_tasks'][0].update(resolved_at='2026-01-01T00:00:01+00:00'),
            lambda v: v['fresh']['rows']['operators'][0].update(active=False))
        for change in changes:
            with self.subTest(change=change):
                self.setUp()
                replace_evidence(self.cases, CASES[0], change)
                self.inert_refused()
        self.setUp()
        self.owner.binding = 'b'*64
        with self.assertRaisesRegex(data.WitnessRefused, 'SQL root binding'):
            self.classify()
        self.assertFalse(any(x[0] == 'SQL' and x[2].startswith('INSERT') for x in self.log))

    def test_P10_original_clock_and_frozen_flow_pair_policy_version(self):
        for table, key, val in (('retention_clocks', 'expires_at', 'infinity'),
                ('retention_clocks', 'policy_ref', 'fictional-other'),
                ('retention_clocks', 'state', 'paused'),
                ('paging_deliveries', 'ack_seconds', True),
                ('paging_deliveries', 'ack_policy_version', True),
                ('paging_deliveries', 'backup_ref', 'fictional-other'),
                ('paging_deliveries', 'retention_clock_id', '00000000-0000-4000-8000-000000099999')):
            with self.subTest(table=table, key=key):
                self.setUp()
                replace_evidence(self.cases, CASES[0], lambda v:
                    v['fresh']['rows'][table][0].update({key: val}))
                self.inert_refused()

    def test_P11_elapsed_support_refuses_historical_locked_and_committed(self):
        for population in ('historical', 'locked', 'committed'):
            with self.subTest(population=population):
                self.setUp()
                at = '2026-01-01T02:00:00+00:00'  # equality to expiry minus frozen300s refuses
                if population == 'historical':
                    replace_evidence(self.cases, CASES[0], lambda v: v['fresh'].update(observed_at=at))
                    self.inert_refused()
                else:
                    target = self.owner if population == 'locked' else self.observer
                    target.change_snapshot = lambda v: v.update(observed_at=at)
                    with self.assertRaisesRegex(data.WitnessRefused, 'support elapsed'):
                        self.classify()
                    self.assertEqual(bool(self.store.get('inserted')), population == 'committed')

    def test_P12_exact_current_sources_and_each_drift_boundary(self):
        for point in range(1, 7):
            with self.subTest(point=point):
                self.setUp()
                bad = deepcopy(SOURCES)
                bad['product']['ack_sql'] = '0'*64
                sequence = [deepcopy(SOURCES) for _ in range(6)]
                sequence[point-1] = data.WitnessRefused('initial source drift') if point == 1 else bad
                with mock.patch.object(cut, '_sources', side_effect=sequence), \
                        mock.patch.object(cut._current, '_sources', return_value=deepcopy(SOURCES)):
                    with self.assertRaises(data.WitnessRefused):
                        cut.classify_prepared_atomic_case(self.owner, self.observer, case=self.case,
                            historical_cases=self.cases, limits=LIMITS)
                self.assertLessEqual(sum(x[0] == 'SQL' and x[2].startswith('INSERT') for x in self.log), 1)
        self.assertEqual(cut._PRODUCT, PRODUCT)
        self.assertEqual(cut._FIXTURE_SHA256, SOURCES['fixture'])
        self.assertEqual(cut._DATA_SHA256, SOURCES['data'])


    def test_P12_actual_source_checker_rejects_name_hash_profile_and_neutral_source_drift(self):
        with mock.patch.object(cut._current, '__name__', 'fictional_alias'):
            with self.assertRaisesRegex(data.WitnessRefused, 'canonical current'):
                cut._sources()
        with mock.patch.object(cut, '_Path') as path:
            path.return_value.read_bytes.return_value = b'fabricated changed source bytes'
            with self.assertRaisesRegex(data.WitnessRefused, 'exact classifier fixture'):
                cut._sources()
        for bad_stage in ('data', 'profile', 'neutral'):
            with self.subTest(stage=bad_stage):
                digests = [SimpleNamespace(hexdigest=lambda: SOURCES['fixture']),
                    SimpleNamespace(hexdigest=lambda: '0'*64 if bad_stage == 'data' else SOURCES['data'])]
                with mock.patch.object(cut, '_Path') as path, \
                        mock.patch.object(cut._hashlib, 'sha256', side_effect=digests), \
                        mock.patch.object(cut._current, '_sources', return_value=dict(SOURCES, extra=True)):
                    path.return_value.read_bytes.return_value = b'fabricated bytes only'
                    if bad_stage == 'profile':
                        with mock.patch.object(data, 'CURRENT_PRODUCT_PROFILE', dict(PRODUCT, extra='0'*64)):
                            with self.assertRaisesRegex(data.WitnessRefused, 'product profile'):
                                cut._sources()
                    else:
                        with self.assertRaises(data.WitnessRefused):
                            cut._sources()

    def test_P13_invalid_inputs_and_limits_have_zero_connection_effect(self):
        self.cases[CASES[0]]['historical_bytes'] = b'no'
        self.inert_refused()
        self.setUp()
        self.inert_refused(limits=dict(statement_timeout_ms=5001, lock_timeout_ms=1))

    def test_P14_idle_autocommit_and_distinct_connection_preconditions(self):
        for attr, value, who in (('autocommit', False, 'owner'), ('autocommit', False, 'observer'),
                ('status', 1, 'owner'), ('status', 3, 'observer')):
            with self.subTest(attr=attr, value=value, who=who):
                self.setUp()
                conn = getattr(self, who)
                if attr == 'status': conn.info.transaction_status = value
                else: setattr(conn, attr, value)
                with self.assertRaises(data.WitnessRefused): self.classify()
                self.assertEqual(self.log, [])
        self.setUp()
        self.observer = self.owner
        with self.assertRaises(data.WitnessRefused): self.classify()
        self.assertEqual(self.log, [])

    def test_P15_effective_owner_nonbypass_force_RLS_and_privileges(self):
        for attr, value in (('role', 'fictional_member_only'), ('superuser', True), ('bypass', True),
                ('security', 'off'), ('force_rls', False), ('read_right', False),
                ('lock_right', False), ('insert_right', False), ('duplicate_relation', True)):
            with self.subTest(attr=attr):
                self.setUp()
                setattr(self.owner, attr, value)
                with self.assertRaises(data.WitnessRefused): self.classify()
                self.assertFalse(any(x[0] == 'BEGIN' for x in self.log))

    def test_P16_actual_ordinary_fresh_nonowned_closed_force_RLS(self):
        for attr, value in (('role', 'fictional_other'), ('bypass', True), ('force_rls', False),
                ('owns_schema', True), ('duplicate_relation', True), ('tenant', 'unrelated')):
            with self.subTest(attr=attr):
                self.setUp()
                setattr(self.observer, attr, value)
                with self.assertRaises(data.WitnessRefused): self.classify()
                self.assertFalse(any(x[0] == 'BEGIN' for x in self.log))

    def test_P17_database_and_backend_identity_are_observed(self):
        for change in ('same_pid', 'database_name', 'database_oid', 'database_start', 'database_version'):
            with self.subTest(change=change):
                self.setUp()
                if change == 'same_pid': self.observer.pid = self.owner.pid
                else:
                    key = dict(database_name='name', database_oid='oid',
                        database_start='postmaster_started_at', database_version='server_version_num')[change]
                    self.observer.database[key] = '2026-01-02T00:00:00+00:00' if key == 'postmaster_started_at' else '999'
                with self.assertRaises(data.WitnessRefused): self.classify()
                self.assertFalse(any(x[0] == 'BEGIN' for x in self.log))

    def test_P18_limit_edges_and_true_integer_shape(self):
        for statement, lock in ((1, 1), (5000, 4000)):
            self.assertEqual(cut._limits(dict(statement_timeout_ms=statement, lock_timeout_ms=lock)), (statement, lock))
        for limits in ({}, {'statement_timeout_ms': 1}, dict(LIMITS, extra=1),
                dict(statement_timeout_ms=True, lock_timeout_ms=1),
                dict(statement_timeout_ms=5.0, lock_timeout_ms=1),
                dict(statement_timeout_ms=5001, lock_timeout_ms=1),
                dict(statement_timeout_ms=5000, lock_timeout_ms=4001),
                dict(statement_timeout_ms=1, lock_timeout_ms=2),
                dict(statement_timeout_ms=1, lock_timeout_ms=0),
                dict(statement_timeout_ms=1, lock_timeout_ms=-1)):
            with self.subTest(limits=limits):
                self.setUp()
                self.inert_refused(limits=limits)

    def test_P19_fixed_NOWAIT_lock_order_and_raw_lock_failure(self):
        self.classify()
        sqls = [x[2] for x in self.log if x[0] == 'SQL' and x[1] is True]
        locks = [s for s in sqls if s.startswith('LOCK TABLE')]
        self.assertEqual(locks, [
            'LOCK TABLE spine.pages IN ACCESS EXCLUSIVE MODE NOWAIT',
            'LOCK TABLE spine.page_ack_contracts IN SHARE ROW EXCLUSIVE MODE NOWAIT',
            'LOCK TABLE spine.tenants,spine.operators,spine.cards,spine.escalation_tasks,'
            'spine.event_staging,spine.retention_clocks,spine.retention_pauses,'
            'spine.paging_deliveries,spine.paging_delivery_attempts,spine.paging_manual_fallbacks,'
            'spine.paging_preparation_settings,spine.page_source_heads,spine.page_source_captures,'
            'spine.page_source_fact_origins,spine.page_source_emergency_dependencies,'
            'spine.schema_migrations,spine.send_policy IN SHARE MODE NOWAIT'])
        self.assertLess(sqls.index(locks[-1]), next(i for i, s in enumerate(sqls) if 'SELECT to_jsonb' in s))
        self.assertIn('SET TRANSACTION ISOLATION LEVEL READ COMMITTED', sqls)
        self.setUp()
        error = ModeledCommitFailure('fabricated lock55P03')
        self.owner.lock_error = error
        with self.assertRaises(ModeledCommitFailure) as caught: self.classify()
        self.assertIs(caught.exception, error)
        self.assertFalse(any(x[0] == 'SQL' and 'SELECT to_jsonb' in x[2] for x in self.log))

    def test_P20_unrelated_owner_context_and_local_restore(self):
        self.owner.tenant = 'unrelated'
        with self.assertRaises(data.WitnessRefused): self.classify()
        self.assertEqual(self.owner.tenant, 'unrelated')
        self.setUp()
        self.owner.tenant = self.evidence['seed']['tenant']
        self.classify()
        self.assertEqual(self.owner.tenant, self.evidence['seed']['tenant'])
        self.assertIsNone(self.observer.tenant)

    def test_P21_every_old_row_and_xmin_and_exact_NULL_additions(self):
        for table in OLD:
            for kind in ('value', 'xmin'):
                if not self.evidence['fresh']['rows'][table]: continue
                with self.subTest(table=table, kind=kind):
                    self.setUp()
                    def change(v):
                        if kind == 'value': v['rows'][table][0]['unexpected'] = True
                        else: v['row_xmins'][table][0] = '999'
                    self.owner.change_snapshot = change
                    with self.assertRaises(data.WitnessRefused): self.classify()
                    self.assertNotIn('inserted', self.store)
        for field, value in (('paging_birth_xid', '200'), ('paging_issued_xid', '200'),
                ('paging_issued_page_id', '00000000-0000-4000-8000-000000009999')):
            with self.subTest(field=field):
                self.setUp()
                table = 'pages' if field == 'paging_birth_xid' else 'retention_clocks'
                self.owner.change_snapshot = lambda v: v['rows'][table][0].update({field: value})
                with self.assertRaises(data.WitnessRefused): self.classify()

    def test_P22_full_ledger_policy_and_expanded_associated_staging(self):
        for part in ('ledger', 'selected_policy', 'page_staging'):
            with self.subTest(part=part):
                self.setUp()
                def change(v):
                    if part == 'ledger': v['ledger'].append(dict(version='0139'))
                    if part == 'selected_policy': v['selected_policy']['version'] = 2
                    if part == 'page_staging': v['page_staging'].append(deepcopy(v['page_staging'][0]))
                self.owner.change_snapshot = change
                with self.assertRaises(data.WitnessRefused): self.classify()
                self.assertNotIn('inserted', self.store)

    def test_P23_all_six_slices_empty_before_and_only_companion_after(self):
        for table in NEW:
            with self.subTest(table=table):
                self.setUp()
                self.owner.change_snapshot = lambda v: (
                    v['rows'][table].append({'unexpected': True}), v['row_xmins'][table].append('999'))
                with self.assertRaises(data.WitnessRefused): self.classify()
                self.assertNotIn('inserted', self.store)

    def test_P24_single_five_column_INSERT_bound_to_original_pair(self):
        self.classify()
        inserts = [x for x in self.log if x[0] == 'SQL' and x[2].startswith('INSERT')]
        self.assertEqual(len(inserts), 1)
        self.assertEqual(inserts[0][2], 'INSERT INTO spine.page_ack_contracts AS c '
            '(tenant_id,page_id,contract,backup_ref,retention_clock_id) '
            "VALUES (%s::uuid,%s::uuid,'joined-v1',%s,%s::uuid) RETURNING to_jsonb(c),c.xmin::text")
        seed = self.evidence['seed']
        self.assertEqual(inserts[0][3], (seed['tenant'], seed['page'], seed['backup'], seed['clock']))

    def test_P25_RETURNING_shape_flags_pair_NULLs_and_actual_decimal_xmin(self):
        seed = self.evidence['seed']
        for mutation in (lambda v: v['row'].update(contract='legacy-v1'),
                lambda v: v['row'].update(historical_prepared=1),
                lambda v: v['row'].update(backup_ref='fictional-other'),
                lambda v: v['row'].update(extra=None), lambda v: v.update(xmin=200),
                lambda v: v.update(xmin='２００')):
            with self.subTest(mutation=mutation):
                value = model_insert(seed)
                mutation(value)
                with self.assertRaises(data.WitnessRefused): cut._returned([(value['row'], value['xmin'])], seed)
        for key in NULLS:
            with self.subTest(key=key):
                value = model_insert(seed)
                value['row'][key] = 'changed'
                with self.assertRaises(data.WitnessRefused): cut._returned([(value['row'], value['xmin'])], seed)
        for fetched in ([], [(model_insert(seed)['row'], '200')]*2, [None]):
            with self.assertRaises(data.WitnessRefused): cut._returned(fetched, seed)

    def test_P26_owner_after_reread_and_binding_are_both_checked(self):
        calls = []
        original_execute = self.owner.execute
        def execute(sql, args=None):
            if sql.startswith('INSERT INTO'):
                self.owner.change_snapshot = lambda v: v['row_xmins']['pages'].__setitem__(0, '999')
            calls.append(sql)
            return original_execute(sql, args)
        self.owner.execute = execute
        with self.assertRaisesRegex(data.WitnessRefused, 'xmin changed'):
            self.classify()
        self.assertIn(('ROLLBACK', True), self.log)
        self.assertNotIn('inserted', self.store)

    def test_P27_deferred_failure_and_lost_response_never_return_cutover_or_replay(self):
        for message in ('fabricated23514/paging_prepare_complete', 'unexpected deferred failure', 'lost response'):
            with self.subTest(message=message):
                self.setUp()
                error = ModeledCommitFailure(message)
                error.may_be_durable = message == 'lost response'
                self.owner.commit_error = error
                with self.assertRaises(ModeledCommitFailure) as caught: self.classify()
                self.assertIs(caught.exception, error)
                self.assertEqual(sum(x[0] == 'SQL' and x[2].startswith('INSERT') for x in self.log), 1)
                self.assertFalse(any(x[0] == 'BEGIN' and x[1] is False for x in self.log))
                self.assertNotIn(('COMMIT_RESPONSE', True), self.log)
                # Known modeled rejection and uncertain modeled response stay distinct.
                self.assertEqual(bool(self.store.get('inserted')), message == 'lost response')

    def test_P28_postcommit_observer_failure_leaves_durability_honest(self):
        self.observer.read_commit_error = ModeledCommitFailure('fabricated ordinary read COMMIT failure')
        with self.assertRaises(ModeledCommitFailure): self.classify()
        self.assertIsNotNone(self.store['inserted'])
        self.assertEqual(sum(x[0] == 'SQL' and x[2].startswith('INSERT') for x in self.log), 1)
        self.assertNotIn(('ROLLBACK', True), self.log)
        self.setUp()
        self.observer.change_committed = lambda v: v['row_xmins']['pages'].__setitem__(0, '999')
        with self.assertRaises(data.WitnessRefused): self.classify()
        self.assertIsNotNone(self.store['inserted'])

    def test_P20_P28_authority_drift_under_locks_and_after_commit_is_not_repaired(self):
        for role_call in (2, 3):
            with self.subTest(role_call=role_call):
                self.setUp()
                original_execute = self.owner.execute
                seen = []
                def execute(sql, args=None):
                    if 'FROM pg_roles' in sql:
                        seen.append(sql)
                        if len(seen) == role_call:
                            self.owner.role = 'fictional_changed_owner'
                    return original_execute(sql, args)
                self.owner.execute = execute
                with self.assertRaises(data.WitnessRefused):
                    self.classify()
                self.assertEqual(bool(self.store.get('inserted')), role_call == 3)
                self.assertEqual(self.owner.role, 'fictional_changed_owner')
                self.assertEqual(sum(x[0] == 'SQL' and x[2].startswith('INSERT') for x in self.log),
                    1 if role_call == 3 else 0)

    def test_P28_actual_observer_backend_drift_after_commit_returns_no_cutover(self):
        original_execute = self.observer.execute
        identities = []
        def execute(sql, args=None):
            if 'pg_postmaster_start_time()' in sql:
                identities.append(sql)
                if len(identities) == 2:
                    self.observer.pid = 202
            return original_execute(sql, args)
        self.observer.execute = execute
        with self.assertRaisesRegex(data.WitnessRefused, 'same separate ordinary backend'):
            self.classify()
        self.assertIsNotNone(self.store['inserted'])
        self.assertNotIn(('ROLLBACK', True), self.log)

    def test_P29_actual_unchanged_observer_once_after_commit_RR_RO(self):
        with mock.patch.object(cut._current, '_observe', wraps=cut._current._observe) as observation:
            self.classify()
            self.assertEqual(observation.call_count, 1)
        read_begin = next(i for i, x in enumerate(self.log) if x == ('BEGIN', False))
        self.assertLess(self.log.index(('COMMIT_RESPONSE', True)), read_begin)
        self.assertTrue(any(x[0] == 'SQL' and x[1] is False and
            x[2] == 'SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY' for x in self.log))

    def test_P30_cutover_closed_shape_all_commitments_pair_xmin_and_defensive_copy(self):
        value = self.classify()
        for mutation in (lambda v: v.update(extra=True), lambda v: v.update(case='unknown'),
                lambda v: v.update(commit_response_returned=1),
                lambda v: v['historical_commitments'].pop(CASES[1]),
                lambda v: v['committed'].update(read_commit_returned=False),
                lambda v: v['classifier_insert'].update(extra=True),
                lambda v: v['committed'].update(extra=True),
                lambda v: v['committed']['authority']['relations'].append(
                    deepcopy(v['committed']['authority']['relations'][0])),
                lambda v: v['committed']['row_xmins']['page_ack_contracts'].__setitem__(0, '999')):
            with self.subTest(mutation=mutation):
                changed = deepcopy(value)
                mutation(changed)
                with self.assertRaises(data.WitnessRefused): cut.prepared_atomic_fields(self.cases, changed)
        checked_copy = cut._cutover(self.cases, value)[1]
        retained_raw = self.cases[CASES[0]]['historical_bytes']
        stored = deepcopy(self.store['inserted'])
        value['classifier_insert']['row']['backup_ref'] = 'fictional-mutated'
        self.assertEqual(checked_copy['classifier_insert']['row']['backup_ref'], 'fictional-legacy-backup')
        self.assertEqual(self.store['inserted'], stored)
        self.assertEqual(self.cases[CASES[0]]['historical_bytes'], retained_raw)
        self.assertEqual(self.evidence['seed']['writer']['rows']['paging_deliveries'][0]['backup_ref'],
            'fictional-legacy-backup')

    def test_P31_fixed_fields_original_preparation_not_classification_wall(self):
        value = self.classify()
        fields = cut.prepared_atomic_fields(self.cases, value)
        seed = self.evidence['seed']
        self.assertEqual(fields, dict(tenant=seed['tenant'], page=seed['page'], kind='escalation_task',
            root=seed['subject'], primary=seed['primary'], backup=seed['backup'], clock=seed['clock'],
            at='2026-01-01T00:00:00+00:00', deadline='2026-01-01T00:05:00+00:00',
            expiry='2026-01-01T02:05:00+00:00', ack_seconds=300))
        self.assertNotEqual(fields['at'], value['committed']['observed_at'])

    def test_P34_corrupted_acked_warmed_positive_evidence_is_refused(self):
        for table, field, value in (('pages', 'acked_at', '2026-01-01T00:00:01+00:00'),
                ('retention_clocks', 'expires_at', 'infinity'),
                ('retention_clocks', 'policy_ref', 'fictional-6055-other-proof'),
                ('paging_deliveries', 'last_observed_at', '2026-01-01T00:00:01+00:00')):
            with self.subTest(table=table, field=field):
                self.setUp()
                def change(v):
                    for snapshot in (v['seed']['writer'], v['fresh']):
                        snapshot['rows'][table][0][field] = value
                replace_evidence(self.cases, CASES[0], change)
                self.inert_refused()


class StaticBoundaries(unittest.TestCase):
    def test_P32_P33_only_two_public_functions_no_producer_loader_or_legacy_validator(self):
        # Source-only boundary; cannot prove unchanged external consumers/18 journeys.
        source = Path(cut.__file__).read_text()
        tree = ast.parse(source)
        self.assertEqual([n.name for n in tree.body if isinstance(n, ast.FunctionDef)
            and not n.name.startswith('_')], ['classify_prepared_atomic_case', 'prepared_atomic_fields'])
        called = [n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)]
        for name in ('validate_historical_legacy_ack_data', 'validate_current_snapshot',
                'validate_committed_cutover', 'make_current_legacy_ack_witness',
                'make_pre_capture_seed', 'prepare_delivery', 'acknowledge_delivery',
                'connect', 'close', 'rollback', 'commit'):
            self.assertNotIn(name, called)
        imports = [ast.unparse(n) for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
        self.assertFalse(any('legacy_ack_case26_cutover' in n or '6164' in n or
            'prepared_ack_qualification_fixture' in n for n in imports))
        strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
        self.assertFalse(any(s.startswith(('UPDATE ', 'DELETE ', 'ALTER ', 'CREATE ', 'GRANT ')) for s in strings))
        self.assertEqual(sum(s.startswith('INSERT INTO ') for s in strings), 1)


def assert_supplied_genuine_classification(installer, observer, *, case, historical_cases, limits):
    """G01-G03 partial seam: only supplied resources; no selector/fence/authority grant.

    The caller must separately establish G08/G09 and whole-byte custody. Calling
    this function mutates the supplied database and is a later authorized act.
    It returns actual classifier observations, never historical/process proof.
    """
    value = cut.classify_prepared_atomic_case(installer, observer, case=case,
        historical_cases=historical_cases, limits=limits)
    cut.prepared_atomic_fields(historical_cases, value)
    return value


def assert_supplied_consumer_preread(observer, *, historical_cases, cutover):
    """G03 partial seam: one actual fresh support/companion preread on explicit observer.

    Does not bind or replace an Atomic setUp writer, or discharge G04-G09. No
    original Atomic method is imported or run by this finite source seam.
    """
    historical, checked = cut._cutover(historical_cases, cutover)
    sources = cut._sources()
    data._require(sources == checked['current_sources'], 'consumer source drift')
    current = cut._current._observe(observer, historical['seed'], sources)
    cut._committed(historical, current, sources, checked['classifier_insert'])
    data._require(data._time(current['observed_at']) >=
        data._time(checked['committed']['observed_at']), 'consumer preread precedes cutover')
    return data._json_copy(current)


# 6179 additive causal controls. The complete 6173 leaf above is byte-retained.
# These fabricated models and transparent call spies remain entirely UNRUN.
def replace_coherent_model_row(cases, case, table, index, field, replacement):
    """Alter one semantic field in both models, recommitting fabricated bytes only.

    This is not historical evidence repair: no retained genuine input may be
    recomputed this way. The original disagreement negatives remain above.
    """
    before = json.loads(cases[case]['historical_bytes'])
    changed = deepcopy(before)
    for snapshot in (changed['seed']['writer'], changed['fresh']):
        snapshot['rows'][table][index][field] = replacement
    changed['seed_rows_sha256'] = hashlib.sha256(encoded(changed['seed']['writer']['rows'])).hexdigest()
    raw = encoded(changed)
    cases[case]['historical_bytes'] = raw
    cases[case]['retained_historical_commitment'] = commitment(raw)
    return before, changed


class PreparedCausalControls(unittest.TestCase):
    # Reuse only setup/orchestration helpers; do not inherit/repeat old methods.
    setUp = PreparedModels.setUp
    classify = PreparedModels.classify

    def assert_coherent_model_edit(self, table, index, field, replacement):
        retained = deepcopy(self.cases)
        before, changed = replace_coherent_model_row(
            self.cases, self.case, table, index, field, replacement)
        self.assertNotEqual(before['fresh']['rows'][table][index][field], replacement)
        self.assertEqual(changed['seed']['writer']['rows'], changed['fresh']['rows'])
        self.assertEqual(changed['seed_rows_sha256'],
            hashlib.sha256(encoded(changed['seed']['writer']['rows'])).hexdigest())
        raw = self.cases[self.case]['historical_bytes']
        self.assertEqual(json.loads(raw), changed)
        self.assertEqual(self.cases[self.case]['retained_historical_commitment'], commitment(raw))
        self.assertEqual(self.cases[self.case]['expected_historical_source_context'],
            retained[self.case]['expected_historical_source_context'])
        for other in CASES:
            if other != self.case:
                self.assertEqual(self.cases[other], retained[other])
        # Restore only the authored semantic field/digest: every unrelated byte
        # represented by the JSON value must be the pristine literal baseline.
        restored = deepcopy(changed)
        for key, snapshot in (('writer', restored['seed']['writer']), ('fresh', restored['fresh'])):
            original = before['seed']['writer'] if key == 'writer' else before['fresh']
            snapshot['rows'][table][index][field] = original['rows'][table][index][field]
        restored['seed_rows_sha256'] = before['seed_rows_sha256']
        self.assertEqual(restored, before)
        return changed

    def assert_prepared_semantic_cause(self, table, index, field, replacement, cause):
        changed = self.assert_coherent_model_edit(table, index, field, replacement)
        # Both spies call the real unchanged function. No predicate or refusal
        # is supplied by instrumentation, and the model's digest is current.
        with mock.patch.object(data, 'qualify_pre_capture_seed',
                wraps=data.qualify_pre_capture_seed) as qualification, \
                mock.patch.object(data, '_check_rows', wraps=data._check_rows) as row_check:
            with self.assertRaises(data.WitnessRefused) as caught:
                self.classify()
        self.assertEqual(str(caught.exception), 'malformed or inconsistent prepared historical evidence')
        self.assertIs(type(caught.exception.__cause__), data.SeedRefused)
        self.assertEqual(str(caught.exception.__cause__), cause)
        self.assertEqual(qualification.call_count, 1)
        self.assertEqual(qualification.call_args.args, (changed['seed'], changed['fresh']))
        # The malformed writer fails the actual semantic predicate before the
        # fresh branch; the enclosing consistency/envelope check cannot mask it.
        self.assertEqual(row_check.call_count, 1)
        self.assertEqual(row_check.call_args.args, (changed['seed'], changed['seed']['writer']))
        self.assertEqual(self.log, [])

    def assert_owned_rollback_without_result(self, inserts):
        self.assertIn(('ROLLBACK', True), self.log)
        self.assertEqual(self.log.count(('ROLLBACK', True)), 1)
        self.assertEqual(self.log.count(('BEGIN', True)), 1)
        self.assertNotIn(('COMMIT_ATTEMPT', True), self.log)
        self.assertNotIn(('COMMIT_RESPONSE', True), self.log)
        self.assertNotIn(('BEGIN', False), self.log)
        self.assertNotIn('inserted', self.store)
        self.assertIsNone(self.owner.staged)
        self.assertEqual(sum(x[0] == 'SQL' and x[2].startswith('INSERT INTO') for x in self.log), inserts)

    def install_after_insert_change(self, change):
        execute_original = self.owner.execute
        def execute(sql, args=None):
            answer = execute_original(sql, args)
            if sql.startswith('INSERT INTO'):
                # RETURNING has already been fabricated from a valid pair.
                # Only subsequent owner reads see the forbidden drift.
                self.owner.change_snapshot = change
            return answer
        self.owner.execute = execute

    def test_P06_P07_P09_P10_P34_coherent_positive_reaches_unchanged_qualifier(self):
        for name in CASES:
            with self.subTest(case=name):
                self.setUp()
                self.case = name
                self.evidence = json.loads(self.cases[name]['historical_bytes'])
                self.owner.evidence = self.observer.evidence = self.evidence
                # No-op recommit uses exactly the same helper as each negative.
                original = deepcopy(self.cases)
                before, changed = replace_coherent_model_row(
                    self.cases, name, 'paging_delivery_attempts', 0, 'state', 'ready')
                self.assertEqual(changed, before)
                self.assertEqual(self.cases, original)
                with mock.patch.object(data, 'qualify_pre_capture_seed',
                        wraps=data.qualify_pre_capture_seed) as qualification, \
                        mock.patch.object(data, '_check_rows', wraps=data._check_rows) as row_check:
                    value = self.classify()
                self.assertIs(value['commit_response_returned'], True)
                self.assertEqual(value['classifier_insert'], model_insert(self.evidence['seed']))
                # Every invocation of the adapter's whole three-case validator
                # traverses the real writer and fresh semantic checks.
                self.assertGreaterEqual(qualification.call_count, 3)
                self.assertEqual(row_check.call_count, 2*qualification.call_count)
                for call in qualification.call_args_list:
                    self.assertEqual(call.args[0]['writer']['rows'], call.args[1]['rows'])
                self.assertIn(('COMMIT_RESPONSE', True), self.log)
                self.assertIn(('READ_COMMIT_RESPONSE', False), self.log)

    def test_P07_coherent_original_primary_attempt_ready_slot_recipient(self):
        for field, replacement in (('state', 'accepted'), ('slot', 'backup'),
                ('recipient_ref', 'fictional-other')):
            with self.subTest(field=field):
                self.setUp()
                self.assert_prepared_semantic_cause('paging_delivery_attempts', 0, field, replacement,
                    'original prepared responsibility/attempt/clock pair changed')

    def test_P09_coherent_unresolved_duty_and_each_active_actor(self):
        for table, index, field, replacement in (
                ('escalation_tasks', 0, 'resolved_at', '2026-01-01T00:00:01+00:00'),
                ('operators', 0, 'active', False), ('operators', 1, 'active', False)):
            with self.subTest(table=table, index=index, field=field):
                self.setUp()
                self.assert_prepared_semantic_cause(table, index, field, replacement,
                    'fictional initial state required')

    def test_P07_P10_coherent_frozen_flow_pair_and_original_highwater(self):
        for field, replacement in (('backup_ref', 'fictional-other'),
                ('retention_clock_id', '00000000-0000-4000-8000-000000099999'),
                ('last_observed_at', '2026-01-01T00:00:01+00:00'),
                ('phase', 'backup'), ('active_slot', 'backup')):
            with self.subTest(field=field):
                self.setUp()
                self.assert_prepared_semantic_cause('paging_deliveries', 0, field, replacement,
                    'original prepared responsibility/attempt/clock pair changed')

    def test_P34_coherent_clock_and_warmed_flow_have_specific_semantic_causes(self):
        for table, field, replacement, cause in (
                ('retention_clocks', 'expires_at', 'infinity', 'aware timestamp evidence required'),
                ('retention_clocks', 'policy_ref', 'fictional-6055-other-proof',
                    'original root/clock/deadline/expiry changed'),
                ('paging_deliveries', 'last_observed_at', '2026-01-01T00:00:01+00:00',
                    'original prepared responsibility/attempt/clock pair changed')):
            with self.subTest(table=table, field=field):
                self.setUp()
                self.assert_prepared_semantic_cause(table, 0, field, replacement, cause)

    def test_P34_coherent_ACKed_root_reaches_specific_adapter_guard(self):
        for field, replacement in (('acked_at', '2026-01-01T00:00:01+00:00'),
                ('acked_by', 'fictional-legacy-primary')):
            with self.subTest(field=field):
                self.setUp()
                changed = self.assert_coherent_model_edit('pages', 0, field, replacement)
                with mock.patch.object(data, 'qualify_pre_capture_seed',
                        wraps=data.qualify_pre_capture_seed) as qualification, \
                        mock.patch.object(cut, '_historical_snapshot',
                        wraps=cut._historical_snapshot) as historical_snapshot:
                    with self.assertRaises(data.WitnessRefused) as caught:
                        self.classify()
                self.assertEqual(str(caught.exception), 'historical prepared root must remain unacknowledged')
                self.assertIsNone(caught.exception.__cause__)
                self.assertEqual(historical_snapshot.call_count, 1)
                self.assertEqual(historical_snapshot.call_args.args,
                    (changed['seed'], changed['seed']['writer']))
                self.assertEqual(qualification.call_count, 0)
                self.assertEqual(self.log, [])

    def test_P21_P26_every_actual_original_row_value_and_xmin_before_and_after_INSERT(self):
        fields = dict(tenants=('synthetic', False), operators=('active', False),
            cards=('card_id', '00000000-0000-4000-8000-000000099999'),
            escalation_tasks=('kind', 'fictional-changed'), pages=('contact_ref', 'fictional-other'),
            event_staging=('literal', 'fictional.changed'), retention_clocks=('policy_ref', 'fictional-other'),
            paging_deliveries=('backup_ref', 'fictional-other'),
            paging_delivery_attempts=('recipient_ref', 'fictional-other'))
        positions = [(table, index) for table in OLD
            for index in range(len(self.evidence['fresh']['rows'][table]))]
        self.assertEqual(len(positions), 10)
        self.assertIn(('operators', 0), positions)
        self.assertIn(('operators', 1), positions)
        for table, index in positions:
            for phase in ('before', 'after'):
                for kind in ('value', 'xmin'):
                    with self.subTest(table=table, index=index, phase=phase, kind=kind):
                        self.setUp()
                        def change(snapshot):
                            if kind == 'value':
                                field, replacement = fields[table]
                                snapshot['rows'][table][index][field] = replacement
                            else:
                                snapshot['row_xmins'][table][index] = '999'
                        if phase == 'before':
                            self.owner.change_snapshot = change
                        else:
                            self.install_after_insert_change(change)
                        message = 'original historical '+('values' if kind == 'value' else 'xmin')+' changed: '+table
                        with mock.patch.object(cut, '_preserved', wraps=cut._preserved) as preserved, \
                                mock.patch.object(cut, '_returned', wraps=cut._returned) as returned, \
                                mock.patch.object(cut, '_binding', wraps=cut._binding) as binding:
                            with self.assertRaises(data.WitnessRefused) as caught:
                                self.classify()
                        self.assertEqual(str(caught.exception), message)
                        self.assertEqual(preserved.call_count, 1 if phase == 'before' else 2)
                        self.assertEqual(returned.call_count, 0 if phase == 'before' else 1)
                        self.assertEqual(binding.call_count, 0 if phase == 'before' else 1)
                        if phase == 'after':
                            self.assertEqual(preserved.call_args_list[0].args[1], model_current(self.evidence))
                            self.assertEqual(preserved.call_args_list[1].args[2], model_insert(self.evidence['seed']))
                        self.assert_owned_rollback_without_result(0 if phase == 'before' else 1)

    def test_P23_P26_each_six_new_slices_drift_only_after_valid_INSERT(self):
        for table in NEW:
            with self.subTest(table=table):
                self.setUp()
                def change(snapshot):
                    # The companion keeps the exact valid returned singleton
                    # and gains a forbidden extra; the other five gain a row.
                    snapshot['rows'][table].append({'unexpected': True})
                    snapshot['row_xmins'][table].append('999')
                self.install_after_insert_change(change)
                with mock.patch.object(cut, '_preserved', wraps=cut._preserved) as preserved, \
                        mock.patch.object(cut, '_returned', wraps=cut._returned) as returned, \
                        mock.patch.object(cut, '_binding', wraps=cut._binding) as binding:
                    with self.assertRaises(data.WitnessRefused) as caught:
                        self.classify()
                self.assertEqual(str(caught.exception), 'unexpected current slice: '+table)
                self.assertEqual(preserved.call_count, 2)
                self.assertEqual(preserved.call_args_list[0].args[1], model_current(self.evidence))
                inserted = model_insert(self.evidence['seed'])
                self.assertEqual(preserved.call_args_list[1].args[2], inserted)
                self.assertEqual(returned.call_count, 1)
                self.assertEqual(returned.call_args.args[0], [(inserted['row'], inserted['xmin'])])
                self.assertEqual(binding.call_count, 1)
                self.assert_owned_rollback_without_result(1)

    def test_P26_second_binding_alone_disagrees_after_valid_preservation(self):
        execute_original = self.owner.execute
        queries = []
        def execute(sql, args=None):
            if 'paging_ack_binding(p)' in sql:
                queries.append((sql, args))
                if len(queries) == 2:
                    self.owner.binding = 'b'*64
            return execute_original(sql, args)
        self.owner.execute = execute
        with mock.patch.object(cut, '_preserved', wraps=cut._preserved) as preserved, \
                mock.patch.object(cut, '_returned', wraps=cut._returned) as returned, \
                mock.patch.object(cut, '_binding', wraps=cut._binding) as binding:
            with self.assertRaises(data.WitnessRefused) as caught:
                self.classify()
        self.assertEqual(str(caught.exception), 'actual current SQL root binding must match original flow')
        self.assertEqual(len(queries), 2)
        seed = self.evidence['seed']
        self.assertEqual(queries[0], queries[1])
        self.assertEqual(queries[1][1], (seed['tenant'], seed['page']))
        self.assertEqual(binding.call_count, 2)
        self.assertEqual(preserved.call_count, 2)
        self.assertEqual(preserved.call_args_list[0].args[1], model_current(self.evidence))
        self.assertEqual(preserved.call_args_list[1].args[1],
            model_current(self.evidence, model_insert(seed)))
        self.assertEqual(returned.call_count, 1)
        self.assertEqual(returned.call_args.args[0], [(model_insert(seed)['row'], '200')])
        self.assert_owned_rollback_without_result(1)

    def test_P10_coherent_paused_clock_reaches_running_state_guard(self):
        self.assert_prepared_semantic_cause(
            'retention_clocks', 0, 'state', 'paused',
            'original root/clock/deadline/expiry changed')
