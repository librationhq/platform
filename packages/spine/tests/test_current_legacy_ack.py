"""6151 prospective controls. ALL UNRUN. Model data is explicitly fabricated.

No DSN, environment authorization, process launcher, installer or native custody
is supplied. The two explicit assertion functions at the tail take genuine
qualified artifacts/connections from the separately qualified external phases.
Ordinary unittest cases below only check supplied-data contracts/orchestration;
they are not actual DB, cutover, historical parity or process evidence.
"""
from copy import deepcopy
from datetime import datetime, timedelta
import hashlib
import json
import unittest
from unittest import mock
from packages.spine.tests import legacy_ack_witness_data as data

# Expected fixtures are independent literal contracts from frozen6138/6089 and
# selected6145, not values obtained from the implementation under test.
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
CURRENT_SOURCES = {'product': {
    'delivery': 'f0b87cfa4c9fabfacc10f47b17ee49e80ba3e3ae8d9f67395c819a1d9d5f6203',
    'tenancy': '8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24',
    'capture_sql': '87edb0312e80115f5fc0a5c6ea1788b2fa4002c1bb1639cae4a6b3158b246a5f',
    'ack_sql': '56d760251c60f2908201c949d70f4133d259b35497d9c0ccd5e3075142f703bc',
    'preparation_sql': 'a4726965f78bafc689b8833e1f775d6bc124422ca07ed468bfa23a046fe57f05',
    'receipts_sql': '987821ef9ea69c98d2b01168f6522a7042866e44b4cf7fda42c0dc6c7cc24dbd'},
    'fixture': 'f' * 64, 'data': 'e' * 64}
EXPECTED_REFUSAL = dict(type='Unconfigured',
    message='page contract refused: paging_ack_unconfigured',
    sqlstate='23514', constraint='paging_ack_unconfigured')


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


def model_current(historical, context, commitment):
    """Fabricated cross-schema model, never a committed classifier observation."""
    h, seed = historical['after_refusal'], historical['original']['seed']
    rows, versions = deepcopy(h['rows']), deepcopy(h['row_xmins'])
    rows['pages'][0]['paging_birth_xid'] = None
    rows['retention_clocks'][0].update(paging_issued_xid=None, paging_issued_page_id=None)
    for table in NEW_RELATIONS:
        rows[table], versions[table] = [], []
    companion = dict.fromkeys(NULL_FIELDS)
    companion.update(tenant_id=seed['tenant'], page_id=seed['page'],
        contract='legacy-v1', historical_prepared=False)
    rows['page_ack_contracts'], versions['page_ack_contracts'] = [companion], ['102']
    authority = _model_authority(seed['tenant'], 200, OLD_RELATIONS + NEW_RELATIONS)
    authority['schema_owned'] = False
    before = dict(authority=authority, ledger=deepcopy(h['ledger']),
        selected_policy=deepcopy(h['selected_policy']), rows=rows, row_xmins=versions,
        page_staging=deepcopy(h['page_staging']), observed_at='2026-01-01T00:00:08+00:00',
        read_commit_returned=True, current_source_profile=deepcopy(CURRENT_SOURCES))
    committed = deepcopy(before)
    committed['authority']['backend']['pid'] = 199
    committed['observed_at'] = '2026-01-01T00:00:07+00:00'
    cutover = dict(format='legacy_ack_committed_classification_v1',
        historical_commitment=deepcopy(commitment), current_sources=deepcopy(CURRENT_SOURCES),
        classifier_insert=dict(row=deepcopy(companion), xmin='102'),
        commit_response_returned=True, committed=committed)
    after = deepcopy(before)
    after['observed_at'] = '2026-01-01T00:00:09+00:00'
    evidence = dict(format='current_legacy_ack_witness_v1', historical_commitment=deepcopy(commitment),
        historical_source_context=deepcopy(context), original_identities=deepcopy(seed['created_ids']),
        current_sources=deepcopy(CURRENT_SOURCES), cutover_observations=deepcopy(cutover),
        before=before, after=after, prepare_call=dict(tenant_id=seed['tenant'], page_id=seed['page'],
            backup_ref=seed['backup'], retention_clock_id=seed['clock']),
        refusal=deepcopy(EXPECTED_REFUSAL), authenticated_process_evidence=False, qualification=None)
    return cutover, evidence


class HistoricalDataModels(unittest.TestCase):
    """Preserve the old supplied-data guard families without old imports."""
    def produce(self):
        value, self.context = model_historical()
        raw = _serialized(value)
        data.validate_historical_legacy_ack_data(raw, self.context, _commitment(raw))
        return value

    def _assert_refused(self, evidence, message, cause_message=None):
        raw = _serialized(evidence)
        # Rebind the model commitment to mutated bytes so the named semantic
        # guard, rather than a stale outer checksum, must reject the mutation.
        with self.assertRaises(data.WitnessRefused) as caught:
            data.validate_historical_legacy_ack_data(raw, self.context, _commitment(raw))
        self.assertEqual(str(caught.exception), message)
        if cause_message is not None:
            self.assertIs(type(caught.exception.__cause__), data.SeedRefused)
            self.assertEqual(str(caught.exception.__cause__), cause_message)

    def test_complete_historical_model_positive_is_only_consistency(self):
        value = self.produce()
        self.assertIs(value['authenticated_process_evidence'], False)
        self.assertIsNone(value['current_cutover'])


    def test_wrong_actor_or_missing_ack_does_not_establish_transition(self):
        original = self.produce()
        for key, value, message in (
                ('acked_by', 'fictional-wrong-operator', 'original named actor required'),
                ('acked_at', None, 'original ACK timestamp required')):
            changed = deepcopy(original)
            # Keep the later refusal invariant valid: only the ACK guard can bite.
            for section in ('after_ack', 'after_refusal'):
                changed[section]['rows']['pages'][0][key] = value
            with self.subTest(key=key):
                self._assert_refused(changed, message)


    def test_ack_timestamp_must_remain_inside_observed_interval(self):
        original = self.produce()
        boundaries = (
            ('before_fresh_observation', datetime.fromisoformat(
                original['original']['fresh']['observed_at']) - timedelta(microseconds=1)),
            ('after_ack_observation', datetime.fromisoformat(
                original['after_ack']['observed_at']) + timedelta(microseconds=1)))
        for boundary, at in boundaries:
            changed = deepcopy(original)
            for section in ('after_ack', 'after_refusal'):
                changed[section]['rows']['pages'][0]['acked_at'] = at.isoformat()
            with self.subTest(boundary=boundary):
                self._assert_refused(changed,
                    'actual ACK must follow original observation and precede its read')


    def test_unrelated_page_or_clock_change_is_not_an_ack_only_transition(self):
        original = self.produce()
        for table, key, value, message in (
                ('pages', 'contact_ref', 'fictional-other-contact',
                 'only the original ACK pair may change'),
                ('retention_clocks', 'policy_ref', 'fictional-other-policy',
                 'ACK changed unrelated rows: retention_clocks'),
                ('retention_clocks', 'expires_at', '2099-01-01T00:00:00+00:00',
                 'ACK changed unrelated rows: retention_clocks')):
            changed = deepcopy(original)
            for section in ('after_ack', 'after_refusal'):
                changed[section]['rows'][table][0][key] = value
            with self.subTest(table=table, key=key):
                self._assert_refused(changed, message)


    def test_wrong_original_human_fact_or_extra_fact_is_refused(self):
        original = self.produce()
        for mutation, message in (
                ('actor', 'exact original page/subject/card/actor ACK fact required'),
                ('extra', 'one actual legacy ACK fact required')):
            changed = deepcopy(original)
            for section in ('after_ack', 'after_refusal'):
                facts = changed[section]['page_staging']
                ack = next(x for x in facts if x['row']['literal'] == 'page.acknowledged')
                if mutation == 'actor':
                    ack['row']['payload']['_actor']['ref'] = 'fictional-other-actor'
                else:
                    facts.append(deepcopy(ack))
            with self.subTest(mutation=mutation):
                self._assert_refused(changed, message)


    def _all_snapshots(self, evidence):
        return (evidence['original']['seed']['writer'], evidence['original']['fresh'],
                evidence['after_ack'], evidence['after_refusal'])


    def _refresh_original_digest(self, evidence):
        # Deliberately keep the negative record coherent; this is not repair.
        evidence['original']['seed_rows_sha256'] = hashlib.sha256(_serialized(
            evidence['original']['seed']['writer']['rows'])).hexdigest()


    def test_nested_original_source_context_is_bound(self):
        original = self.produce()
        for key, value in (
                ('helper_sha256', '0' * 64), ('core_sha256', '0' * 64),
                ('tenancy_sha256', '0' * 64), ('lifetime', 'fictional-wrong-stage'),
                ('module_lifetime_id', '00000000-0000-4000-8000-000000000000'),
                ('missing_helper', None), ('extra_source', 'fictional-extra')):
            changed = deepcopy(original)
            sources = changed['original']['seed']['sources']
            if key == 'missing_helper':
                sources.pop('helper_sha256')
            else:
                sources[key] = value
            with self.subTest(key=key):
                self._assert_refused(changed, 'complete original historical source context required')


    def test_original_sent_fact_relationships_are_required(self):
        original = self.produce()
        for section, key, value in (
                ('row', 'tenant_id', '00000000-0000-4000-8000-000000000000'),
                ('row', 'card_id', '00000000-0000-4000-8000-000000000000'),
                ('payload', 'subject_kind', 'fictional-wrong-kind'),
                ('payload', 'contact', 'fictional-wrong-contact'),
                ('payload', 'channel', 'fictional-wrong-channel'),
                ('payload', 'ack_deadline', '2099-01-01T00:00:00+00:00'),
                ('payload', '_actor', {'type': 'human', 'ref': 'paging.sweep'}),
                ('payload', '_actor', {'type': 'system_job', 'ref': 'fictional-wrong-job'}),
                ('missing', '_actor', None)):
            changed = deepcopy(original)
            fact = deepcopy(changed['original']['fresh']['rows']['event_staging'][0])
            if section == 'row':
                fact[key] = value
            elif section == 'missing':
                fact['payload'].pop(key)
            else:
                fact['payload'][key] = value
            for snapshot in self._all_snapshots(changed):
                snapshot['rows']['event_staging'][0] = deepcopy(fact)
                for staged in snapshot.get('page_staging', []):
                    if staged['row']['staging_id'] == fact['staging_id']:
                        staged['row'] = deepcopy(fact)
            self._refresh_original_digest(changed)
            with self.subTest(section=section, key=key, value=value):
                self._assert_refused(changed, 'exact original page.sent relationships required')


    def test_closed_original_relation_and_version_rosters_are_required(self):
        original = self.produce()
        for map_name, mutation in (
                ('rows', 'extra'), ('row_xmins', 'missing'), ('row_xmins', 'extra')):
            changed = deepcopy(original)
            for snapshot in self._all_snapshots(changed):
                if mutation == 'missing':
                    snapshot[map_name].pop('retention_clocks')
                else:
                    snapshot[map_name]['fictional_extra_relation'] = []
            self._refresh_original_digest(changed)
            with self.subTest(map_name=map_name, mutation=mutation):
                self._assert_refused(changed, 'closed original row/xmin relation roster required')


    def test_original_row_and_version_cardinalities_are_required(self):
        original = self.produce()
        for mutation in ('duplicate_operator', 'missing_clock_version'):
            changed = deepcopy(original)
            for snapshot in self._all_snapshots(changed):
                if mutation == 'duplicate_operator':
                    snapshot['rows']['operators'].append(deepcopy(snapshot['rows']['operators'][0]))
                    snapshot['row_xmins']['operators'].append(snapshot['row_xmins']['operators'][0])
                else:
                    snapshot['row_xmins']['retention_clocks'] = []
            self._refresh_original_digest(changed)
            table = 'operators' if mutation == 'duplicate_operator' else 'retention_clocks'
            with self.subTest(mutation=mutation):
                self._assert_refused(changed, 'original row/xmin cardinality required: ' + table)


    def test_malformed_original_row_versions_are_refused(self):
        original = self.produce()
        for value in (None, 1, '', 'fictional-xmin'):
            changed = deepcopy(original)
            for snapshot in self._all_snapshots(changed):
                snapshot['row_xmins']['retention_clocks'] = [value]
            with self.subTest(value=value):
                self._assert_refused(changed, 'original xmin text required: retention_clocks')
        changed = deepcopy(original)
        for snapshot in self._all_snapshots(changed):
            snapshot['row_xmins']['retention_clocks'] = 'fictional-versions'
        self._assert_refused(changed, 'original row/xmin cardinality required: retention_clocks')


    def test_post_ack_page_version_container_is_required(self):
        original = self.produce()
        data.validate_historical_legacy_ack_data(
            _serialized(original), self.context, _commitment(_serialized(original)))
        for label, value in (('missing', None), ('null', None), ('number', 1),
                ('text', '1'), ('mapping', {'xmin': '1'}),
                ('empty', []), ('multiple', ['1', '2'])):
            changed = deepcopy(original)
            for section in ('after_ack', 'after_refusal'):
                if label == 'missing':
                    changed[section]['row_xmins'].pop('pages')
                else:
                    changed[section]['row_xmins']['pages'] = deepcopy(value)
            message = ('complete original xmin observations required' if label == 'missing'
                       else 'post-ACK page xmin singleton list required')
            with self.subTest(label=label):
                self._assert_refused(changed, message)


    def test_post_ack_page_version_text_is_required(self):
        original = self.produce()
        data.validate_historical_legacy_ack_data(
            _serialized(original), self.context, _commitment(_serialized(original)))
        for value in (None, 1, '', 'fictional-xmin', '１２', '-1', '1.0'):
            changed = deepcopy(original)
            for section in ('after_ack', 'after_refusal'):
                changed[section]['row_xmins']['pages'] = [value]
            with self.subTest(value=value):
                self._assert_refused(changed, 'post-ACK page xmin text required')


    def test_post_ack_page_version_must_differ_from_original(self):
        original = self.produce()
        data.validate_historical_legacy_ack_data(
            _serialized(original), self.context, _commitment(_serialized(original)))
        changed = deepcopy(original)
        for section in ('after_ack', 'after_refusal'):
            changed[section]['row_xmins']['pages'] = deepcopy(
                original['original']['fresh']['row_xmins']['pages'])
        self._assert_refused(changed, 'separate committed page UPDATE required')


    def test_ack_fact_row_xmin_container_is_required(self):
        original = self.produce()
        data.validate_historical_legacy_ack_data(
            _serialized(original), self.context, _commitment(_serialized(original)))
        for mutation in ('missing_xmin', 'missing_row', 'extra_key', 'null_row',
                         'null_entry', 'list_entry'):
            changed = deepcopy(original)
            for section in ('after_ack', 'after_refusal'):
                staged = changed[section]['page_staging']
                index = next(i for i, entry in enumerate(staged)
                             if entry['row']['literal'] == 'page.acknowledged')
                ack = staged[index]
                if mutation == 'missing_xmin':
                    ack.pop('xmin')
                elif mutation == 'missing_row':
                    ack.pop('row')
                elif mutation == 'extra_key':
                    ack['fictional_extra'] = True
                elif mutation == 'null_row':
                    ack['row'] = None
                elif mutation == 'null_entry':
                    staged[index] = None
                else:
                    staged[index] = [ack['row'], ack['xmin']]
            with self.subTest(mutation=mutation):
                self._assert_refused(changed, 'ACK staging row/xmin container required')


    def test_ack_fact_xmin_text_is_required(self):
        original = self.produce()
        data.validate_historical_legacy_ack_data(
            _serialized(original), self.context, _commitment(_serialized(original)))
        for value in (None, 1, '', 'fictional-xmin', '１２', '-1', '1.0', [], {}):
            changed = deepcopy(original)
            for section in ('after_ack', 'after_refusal'):
                ack = next(entry for entry in changed[section]['page_staging']
                           if entry['row']['literal'] == 'page.acknowledged')
                ack['xmin'] = deepcopy(value)
            with self.subTest(value=value):
                self._assert_refused(changed, 'ACK fact xmin text required')


    def test_exact_historical_refusal_and_final_invariance(self):
        original = self.produce()
        for key, value in (('type', 'Unconfigured'), ('message', 'fictional-other-refusal')):
            changed = deepcopy(original)
            changed['refusal'][key] = value
            self._assert_refused(changed, 'exact historical no-promotion Conflict required')
        for section, key, value, message in (
                ('sources', 'packages.spine.paging', '0' * 64, 'witness source identity mismatch'),
                ('after_refusal', 'read_commit_returned', False,
                 'preparation refusal changed rows, facts, xmins or observation context')):
            changed = deepcopy(original)
            changed[section][key] = value
            self._assert_refused(changed, message)
        for target in ('rows', 'row_xmins'):
            changed = deepcopy(original)
            if target == 'rows':
                changed['after_refusal'][target]['pages'][0]['acked_by'] = 'fictional-other'
            else:
                changed['after_refusal'][target]['pages'] = ['999']
            self._assert_refused(changed,
                'preparation refusal changed rows, facts, xmins or observation context')
        changed = deepcopy(original)
        changed['ack_call_returned'] = False
        self._assert_refused(changed, 'honest execution/custody boundary required')

    def test_complete_original_qualification_not_only_rows_hash(self):
        original = self.produce()
        for field in ('fresh_observation_matched', 'scope', 'remaining', 'seed_rows_sha256'):
            changed = deepcopy(original)
            changed['original'][field] = 'fictional-other'
            self._assert_refused(changed, 'complete original positive seed evidence required')
        changed = deepcopy(original)
        changed['original']['fresh']['authority']['backend'] = deepcopy(
            changed['original']['seed']['writer']['authority']['backend'])
        self._assert_refused(changed, 'malformed or inconsistent historical witness',
            'independent fresh backend required')

    def test_original_seed_contract_remains_complete(self):
        original = self.produce()
        for mutation, message in (
                ('missing_seed_key', 'exact seed shape required'),
                ('wrong_identity', 'actual creation UUID binding required'),
                ('wrong_seat', 'closed fictional seed subject/seats required'),
                ('missing_commit', 'all producer COMMIT responses required'),
                ('false_read_commit', 'cohort and successful read COMMIT required'),
                ('wrong_role', 'ordinary matching tenant observation required'),
                ('capture_present', 'pre-capture observation required'),
                ('missing_null_ack', 'original root/clock/deadline/expiry changed'),
                ('wrong_policy', 'actual selected policy changed; no policy rebind'),
                ('elapsed_support', 'actual remaining backup support unavailable; never renew expiry'),
                ('prepared_claim', 'explicit unprepared creation has contradictory preparation')):
            changed = deepcopy(original)
            seed = changed['original']['seed']
            if mutation == 'missing_seed_key': seed.pop('prepared_at')
            elif mutation == 'wrong_identity': seed['created_ids']['page'] = seed['clock']
            elif mutation == 'wrong_seat': seed['backup'] = 'fictional-other'
            elif mutation == 'missing_commit': seed['commit_returns'] = []
            elif mutation == 'prepared_claim': seed['prepared_at'] = seed['creation']['sent_at']
            else:
                for snap in (seed['writer'], changed['original']['fresh']):
                    if mutation == 'false_read_commit': snap['read_commit_returned'] = False
                    elif mutation == 'wrong_role': snap['authority']['rolsuper'] = True
                    elif mutation == 'capture_present': snap['capture_relations_absent'] = False
                    elif mutation == 'missing_null_ack': snap['rows']['pages'][0]['acked_by'] = seed['primary']
                    elif mutation == 'wrong_policy': snap['selected_policy']['version'] += 1
                    elif mutation == 'elapsed_support':
                        snap['observed_at'] = (datetime.fromisoformat(
                            seed['creation']['original_expiry']) + timedelta(hours=1)).isoformat()
            self._refresh_original_digest(changed)
            # Frozen6138 wraps deeper6089 SeedRefused in its exact historical
            # WitnessRefused. Preserve that exception layer, not a new message.
            with self.subTest(mutation=mutation):
                self._assert_refused(changed, 'malformed or inconsistent historical witness', message)

    def test_commitment_and_expected_context_are_separate_inputs(self):
        original = self.produce()
        raw = _serialized(original)
        with self.assertRaises(data.WitnessRefused) as caught:
            data.validate_historical_legacy_ack_data(raw, self.context, dict(bytes=len(raw), SHA256='0'*64))
        self.assertEqual(str(caught.exception),
            'independently retained whole historical byte commitment required')
        changed_context = deepcopy(self.context)
        changed_context['module_lifetime_id'] = '00000000-0000-4000-8000-000000000099'
        with self.assertRaises(data.WitnessRefused) as caught:
            data.validate_historical_legacy_ack_data(raw, changed_context, _commitment(raw))
        self.assertEqual(str(caught.exception), 'complete original historical source context required')
        for malformed, message in ((b'{"x":1,"x":2}', 'duplicate JSON object key refused'),
                (b'{"x":NaN}', 'nonfinite JSON value refused')):
            with self.assertRaises(data.WitnessRefused) as caught:
                data.validate_historical_legacy_ack_data(malformed, self.context, _commitment(malformed))
            self.assertEqual(str(caught.exception), message)


class CurrentDataModels(unittest.TestCase):
    def setUp(self):
        self.historical, self.context = model_historical()
        self.raw = _serialized(self.historical)
        self.commitment = _commitment(self.raw)
        self.cutover, self.evidence = model_current(self.historical, self.context, self.commitment)
        # Every negative has a complete positive first, before coherent mutations.
        self.validate(self.evidence)

    def validate(self, value):
        return data.validate_current_legacy_ack_data(self.raw, self.context,
            self.commitment, self.cutover, value)

    def refused(self, value, message):
        with self.assertRaises(data.WitnessRefused) as caught:
            self.validate(value)
        self.assertEqual(str(caught.exception), message)

    def both(self, action):
        value = deepcopy(self.evidence)
        for section in ('before', 'after'): action(value[section])
        return value

    def test_C20_complete_consistent_model_never_claims_custody(self):
        copied = self.validate(self.evidence)
        self.assertIs(copied['authenticated_process_evidence'], False)
        self.assertIsNone(copied['qualification'])
        self.assertIsNone(self.historical['current_cutover'])
        self.assertEqual(self.evidence['refusal'], EXPECTED_REFUSAL)
        self.assertEqual(self.evidence['original_identities'],
            self.historical['original']['seed']['created_ids'])
        copied['before']['rows']['pages'][0]['acked_by'] = 'fictional-copy-only'
        self.assertNotEqual(copied['before']['rows'], self.evidence['before']['rows'])

    def test_C04_C05_missing_or_joined_companion_is_not_legacy(self):
        for mode in ('missing', 'joined'):
            def change(s):
                if mode == 'missing':
                    s['rows']['page_ack_contracts'] = []
                    s['row_xmins']['page_ack_contracts'] = []
                else: s['rows']['page_ack_contracts'][0]['contract'] = 'joined-v1'
            self.refused(self.both(change), 'positive legacy-v1 companion required')

    def test_C06_latest_acknowledged_root_is_the_baseline(self):
        original = self.historical['original']['fresh']
        def change(s):
            s['rows']['pages'][0] = deepcopy(original['rows']['pages'][0])
            s['rows']['pages'][0]['paging_birth_xid'] = None
            s['row_xmins']['pages'] = deepcopy(original['row_xmins']['pages'])
        self.refused(self.both(change), 'latest historical row values required: pages')

    def test_C07_actor_and_fact_must_remain_original(self):
        def change(s):
            s['rows']['pages'][0]['acked_by'] = 'fictional-other'
            s['page_staging'][1]['row']['payload']['_actor']['ref'] = 'fictional-other'
        self.refused(self.both(change), 'latest historical row values required: pages')
        def fact_only(s): s['page_staging'][1]['row']['payload']['_actor']['ref'] = 'fictional-other'
        self.refused(self.both(fact_only), 'exact retained associated staging required')

    def test_C08_prepare_identity_and_pair_bind_original_creation(self):
        for key in ('tenant_id', 'page_id', 'backup_ref', 'retention_clock_id', 'at'):
            value = deepcopy(self.evidence)
            value['prepare_call'][key] = 'fictional-replacement'
            self.refused(value, 'original creation identity and explicit preparation pair required')
        value = deepcopy(self.evidence)
        value['original_identities']['page'] = value['original_identities']['clock']
        self.refused(value, 'original creation identity and explicit preparation pair required')

    def test_C08_internally_coherent_replacement_seed_is_not_original(self):
        original_ids = self.historical['original']['seed']['created_ids']
        replacements = {old: '00000000-0000-4000-8000-' + str(90+i).zfill(12)
            for i, old in enumerate(original_ids.values())}
        def substitute(value):
            if isinstance(value, dict): return {k: substitute(v) for k, v in value.items()}
            if isinstance(value, list): return [substitute(v) for v in value]
            if isinstance(value, str):
                for old, new in replacements.items(): value = value.replace(old, new)
            return value
        changed = deepcopy(self.evidence)
        for key in ('before', 'after', 'prepare_call', 'original_identities'):
            changed[key] = substitute(changed[key])
        self.assertNotEqual(changed['original_identities'], original_ids)
        self.refused(changed, 'original creation identity and explicit preparation pair required')

    def test_C09_exact_added_key_union_and_nulls(self):
        for table, keys in (('pages', ('paging_birth_xid',)),
                ('retention_clocks', ('paging_issued_xid', 'paging_issued_page_id'))):
            for key in keys:
                for mode in ('missing', 'nonnull', 'unexpected'):
                    def change(s):
                        row = s['rows'][table][0]
                        if mode == 'missing': row.pop(key)
                        elif mode == 'nonnull': row[key] = 'fictional-nonnull'
                        else: row['fictional_extra_null'] = None
                    message = ('declared added columns must remain NULL: ' if mode == 'nonnull'
                        else 'exact cross-schema row-key union required: ') + table
                    with self.subTest(table=table, key=key, mode=mode):
                        self.refused(self.both(change), message)
        def original_missing(s): s['rows']['pages'][0].pop('contact_ref')
        self.refused(self.both(original_missing), 'exact cross-schema row-key union required: pages')

    def test_C10_original_values_cannot_be_rewritten(self):
        for table, key, val in (('pages', 'contact_ref', 'fictional-other'),
                ('pages', 'ack_deadline', '2099-01-01T00:00:00+00:00'),
                ('retention_clocks', 'policy_ref', 'fictional-other'),
                ('retention_clocks', 'expires_at', '2099-01-01T00:00:00+00:00'),
                ('operators', 'active', False), ('tenants', 'synthetic', 1)):
            def change(s): s['rows'][table][0][key] = val
            self.refused(self.both(change), 'latest historical row values required: ' + table)

    def test_C11_original_versions_must_survive_cutover(self):
        for table in ('pages', 'retention_clocks', 'event_staging'):
            def change(s): s['row_xmins'][table][0] = '999'
            self.refused(self.both(change), 'latest historical row versions required: ' + table)
        def ack_version(s): s['page_staging'][1]['xmin'] = '999'
        self.refused(self.both(ack_version), 'exact retained associated staging required')

    def test_C12_current_version_rosters_containers_and_ascii_text(self):
        for mode in ('missing', 'extra', 'null', 'scalar', 'text', 'multiple'):
            def change(s):
                versions = s['row_xmins']
                if mode == 'missing': versions.pop('retention_clocks')
                elif mode == 'extra': versions['fictional_extra'] = []
                else: versions['retention_clocks'] = {
                    'null': None, 'scalar': 1, 'text': '100', 'multiple': ['100', '101']}[mode]
            message = ('closed current row/xmin relation roster required' if mode in ('missing', 'extra')
                else 'current row/xmin cardinality required: retention_clocks')
            self.refused(self.both(change), message)
        for version in ('', '-1', '１２', None, 1, '1.0'):
            def change(s): s['row_xmins']['retention_clocks'] = [version]
            self.refused(self.both(change), 'current xmin text required: retention_clocks')

    def test_C13_every_companion_metadata_field_is_closed(self):
        for key in NULL_FIELDS + ('historical_prepared',):
            def change(s): s['rows']['page_ack_contracts'][0][key] = True
            self.refused(self.both(change), 'unprepared legacy companion metadata required')
        for mode in ('missing', 'extra', 'duplicate'):
            def change(s):
                row = s['rows']['page_ack_contracts'][0]
                if mode == 'missing': row.pop('birth_origin')
                elif mode == 'extra': row['fictional_extra'] = None
                else:
                    s['rows']['page_ack_contracts'].append(deepcopy(row))
                    s['row_xmins']['page_ack_contracts'].append('102')
            message = ('positive legacy-v1 companion required' if mode == 'duplicate'
                else 'exact fifteen-key companion required')
            self.refused(self.both(change), message)

    def test_C14_companion_version_binds_committed_classifier_observation(self):
        def change(s): s['row_xmins']['page_ack_contracts'] = ['999']
        self.refused(self.both(change), 'committed companion row/version required')

    def test_C15_every_new_slice_is_independently_empty(self):
        for table in NEW_RELATIONS[1:]:
            def change(s):
                s['rows'][table] = [{'fictional_orphan': True}]
                s['row_xmins'][table] = ['999']
            with self.subTest(table=table):
                self.refused(self.both(change), 'empty current slice required: ' + table)

    def test_C16_both_original_facts_and_versions_are_retained(self):
        for mode in ('extra', 'duplicate_ack', 'missing_sent', 'missing_ack', 'version'):
            def change(s):
                staged = s['page_staging']
                if mode == 'extra': staged.append(dict(row={'literal': 'fictional-extra'}, xmin='999'))
                elif mode == 'duplicate_ack': staged.append(deepcopy(staged[1]))
                elif mode == 'missing_sent': staged.pop(0)
                elif mode == 'missing_ack': staged.pop(1)
                else: staged[0]['xmin'] = '999'
            self.refused(self.both(change), 'exact retained associated staging required')

    def test_C17_final_only_mutation_hits_final_invariance(self):
        for mode in ('row', 'xmin', 'companion', 'fact'):
            value = deepcopy(self.evidence)
            s = value['after']
            if mode == 'row': s['rows']['pages'][0]['acked_by'] = 'fictional-other'
            elif mode == 'xmin': s['row_xmins']['pages'] = ['999']
            elif mode == 'companion': s['rows']['page_ack_contracts'][0]['last_preparation_visit_at'] = '2099-01-01T00:00:00+00:00'
            else: s['page_staging'].append(dict(row={}, xmin='999'))
            self.refused(value, 'current refusal changed rows, versions, facts or context')

    def test_C18_phase_clock_database_role_and_tenant(self):
        for mode, message in (
                ('clock', 'current observation precedes latest historical state'),
                ('database', 'same historical database required'),
                ('tenant', 'ordinary matching current tenant and seventeen FORCE RLS relations required'),
                ('super', 'ordinary matching current tenant and seventeen FORCE RLS relations required'),
                ('bypass', 'ordinary matching current tenant and seventeen FORCE RLS relations required'),
                ('owner', 'ordinary matching current tenant and seventeen FORCE RLS relations required'),
                ('schema_owner', 'ordinary matching current tenant and seventeen FORCE RLS relations required'),
                ('force', 'ordinary matching current tenant and seventeen FORCE RLS relations required')):
            def change(s):
                a = s['authority']
                if mode == 'clock': s['observed_at'] = '2025-01-01T00:00:00+00:00'
                elif mode == 'database': a['database']['oid'] = '999'
                elif mode == 'tenant': a['tenant'] = 'fictional-other'
                elif mode == 'super': a['rolsuper'] = True
                elif mode == 'bypass': a['rolbypassrls'] = True
                elif mode == 'owner': a['relations'][0]['owns'] = True
                elif mode == 'schema_owner': a['schema_owned'] = True
                else: a['relations'][0]['force_rls'] = False
            self.refused(self.both(change), message)

    def test_C19_exact_refusal_has_no_exception_union(self):
        for key, value in (('type', 'Conflict'), ('message', 'fictional-other'),
                ('sqlstate', '42501'), ('constraint', 'paging_ack_live')):
            changed = deepcopy(self.evidence)
            changed['refusal'][key] = value
            self.refused(changed, 'exact current classification refusal required')

    def test_ledger_policy_source_and_cutover_binding_are_retained(self):
        for mode, message in (
                ('ledger', 'retained ledger and selected policy required'),
                ('policy', 'retained ledger and selected policy required'),
                ('source', 'current snapshot source profile changed'),
                ('read_commit', 'current read COMMIT response required')):
            def change(s):
                if mode == 'ledger': s['ledger'] = []
                elif mode == 'policy': s['selected_policy']['version'] = 999
                elif mode == 'source': s['current_source_profile']['fixture'] = '0'*64
                else: s['read_commit_returned'] = False
            self.refused(self.both(change), message)
        changed = deepcopy(self.evidence)
        changed['cutover_observations']['classifier_insert']['xmin'] = '999'
        self.refused(changed, 'retained historical and cutover inputs required')


class CurrentOrchestrationModels(unittest.TestCase):
    """Mocks check ordering/failure propagation only; they prove no real DB act."""
    def setUp(self):
        # Normal current-only import; no loader, reload or historical imports.
        from packages.spine.tests import current_legacy_ack_fixture
        self.driver = current_legacy_ack_fixture
        historical, self.context = model_historical()
        self.raw = _serialized(historical)
        self.commitment = _commitment(self.raw)
        self.cutover, self.evidence = model_current(historical, self.context, self.commitment)
        self.historical = historical
        self.writer, self.observer = mock.Mock(), mock.Mock()
        for conn in (self.writer, self.observer):
            conn.autocommit = True
            conn.info.transaction_status = 0
        self.w = deepcopy(self.evidence['before']['authority'])
        self.w['backend']['pid'] = 201
        self.o = deepcopy(self.evidence['before']['authority'])
        self.o['tenant'] = None

    def call(self):
        return self.driver.make_current_legacy_ack_witness(self.writer, self.observer,
            self.raw, self.context, self.commitment, self.cutover)

    def no_recovery(self):
        for conn in (self.writer, self.observer):
            conn.close.assert_not_called()
            conn.reset.assert_not_called()
            conn.rollback.assert_not_called()

    def expected_exception(self):
        # Deliberately fabricated DB exception for orchestration, never custody.
        from types import SimpleNamespace
        class ModeledDatabaseError(self.driver.delivery.DatabaseError):
            sqlstate = '23514'
            diag = SimpleNamespace(constraint_name='paging_ack_unconfigured')
        exc = self.driver.delivery.Unconfigured(EXPECTED_REFUSAL['message'])
        exc.__cause__ = ModeledDatabaseError('fictional modeled DB refusal')
        return exc

    def ready(self):
        """Finite mock context; no validators/authorization flags are bypassed."""
        from contextlib import ExitStack
        stack = ExitStack()
        stack.enter_context(mock.patch.object(self.driver, '_sources', return_value=deepcopy(CURRENT_SOURCES)))
        stack.enter_context(mock.patch.object(self.driver, '_connections', return_value=(self.w, self.o)))
        self.observe = stack.enter_context(mock.patch.object(self.driver, '_observe',
            side_effect=[deepcopy(self.evidence['before']), deepcopy(self.evidence['after'])]))
        stack.enter_context(mock.patch.object(self.driver, '_authority', return_value=deepcopy(self.w)))
        self.prepare = stack.enter_context(mock.patch.object(self.driver.delivery, 'prepare_delivery',
            side_effect=self.expected_exception()))
        return stack

    def test_M01_invalid_historical_input_precedes_all_connection_actions(self):
        self.raw = b'{}'
        self.commitment = _commitment(self.raw)
        with mock.patch.object(self.driver.delivery, 'prepare_delivery') as prepare:
            with self.assertRaises(data.WitnessRefused) as caught: self.call()
        self.assertEqual(str(caught.exception), 'exact witness shape required')
        self.writer.execute.assert_not_called()
        self.observer.execute.assert_not_called()
        prepare.assert_not_called()
        self.no_recovery()

    def test_M01_source_refusal_precedes_connection_actions(self):
        with mock.patch.object(self.driver, '_sources',
                side_effect=data.WitnessRefused('fictional source drift')):
            with self.assertRaises(data.WitnessRefused) as caught: self.call()
        self.assertEqual(str(caught.exception), 'fictional source drift')
        self.writer.execute.assert_not_called()
        self.observer.execute.assert_not_called()
        self.no_recovery()

    def test_M02_caller_transaction_and_same_object_are_refused_without_recovery(self):
        seed = self.historical['original']['seed']
        for mode in ('same', 'active', 'autocommit'):
            if mode == 'active': self.writer.info.transaction_status = 2
            if mode == 'autocommit':
                self.writer.info.transaction_status = 0
                self.writer.autocommit = False
            with self.assertRaises(data.WitnessRefused) as caught:
                self.driver._connections(self.writer, self.writer if mode == 'same' else self.observer,
                    seed, self.historical)
            self.assertEqual(str(caught.exception), 'separate caller-owned connections required'
                if mode == 'same' else 'caller-owned idle autocommit connection required; no outer transaction')
            self.writer.execute.assert_not_called()
            self.observer.execute.assert_not_called()
            self.no_recovery()

    def test_M02_unrelated_writer_tenant_refuses_without_context_override(self):
        self.writer.execute.return_value.fetchone.return_value = ('read committed',)
        with mock.patch.object(self.driver, '_authority',
                side_effect=data.WitnessRefused('tenant context mismatch; never overwrite an unrelated session')):
            with self.assertRaises(data.WitnessRefused) as caught:
                self.driver._connections(self.writer, self.observer,
                    self.historical['original']['seed'], self.historical)
        self.assertEqual(str(caught.exception), 'tenant context mismatch; never overwrite an unrelated session')
        self.assertEqual(self.writer.execute.call_args_list,
            [mock.call("SELECT current_setting('transaction_isolation')")])
        self.observer.execute.assert_not_called()
        self.no_recovery()

    def test_M02_privileged_role_is_refused_by_actual_role_check(self):
        for role, superuser, bypass, rls in (('spine_owner', False, False, 'on'),
                ('spine_app', True, False, 'on'), ('spine_app', False, True, 'on'),
                ('spine_app', False, False, 'off')):
            self.writer.reset_mock()
            self.writer.execute.return_value.fetchone.return_value = (
                role, role, superuser, bypass, rls, self.historical['original']['seed']['tenant'])
            with self.assertRaises(data.WitnessRefused) as caught:
                self.driver._authority(self.writer, self.historical['original']['seed']['tenant'])
            self.assertEqual(str(caught.exception),
                'effective spine_app NOSUPERUSER NOBYPASSRLS with row_security=on required')
            self.assertEqual(self.writer.execute.call_count, 1)
            self.no_recovery()

    def test_modeled_expected_refusal_calls_once_with_original_pair_and_no_at(self):
        with self.ready(): result = self.call()
        self.prepare.assert_called_once_with(self.writer, **self.evidence['prepare_call'])
        self.assertEqual(self.observe.call_count, 2)
        self.assertIs(result['authenticated_process_evidence'], False)
        self.assertIsNone(result['qualification'])
        self.no_recovery()

    def test_M03_wrong_class_message_cause_and_normal_return_never_count(self):
        class SubclassUnconfigured(self.driver.delivery.Unconfigured):
            pass
        cases = [self.driver.delivery.Unconfigured('fictional wrong prerequisite'),
            self.driver.delivery.Unconfigured(EXPECTED_REFUSAL['message']),
            SubclassUnconfigured(EXPECTED_REFUSAL['message']),
            self.driver.delivery.Conflict('fictional old conflict'),
            self.driver.delivery.DatabaseError('fictional unknown DB exception'),
            ConnectionError('fictional uncertain response'), None]
        for exc in cases:
            with self.ready():
                self.prepare.side_effect = exc
                self.prepare.return_value = {'fictional': 'unexpected success'}
                expected = (data.WitnessRefused if exc is None or
                    isinstance(exc, self.driver.delivery.Unconfigured) else type(exc))
                with self.assertRaises(expected) as caught: self.call()
                if expected is data.WitnessRefused:
                    self.assertEqual(str(caught.exception),
                        'current preparation unexpectedly returned; preserve state, do not retry'
                        if exc is None else
                        'different current refusal cannot satisfy classification obligation')
            self.assertEqual(self.prepare.call_count, 1)
            self.assertEqual(self.observe.call_count, 1)
            self.no_recovery()

    def test_M03_wrong_database_cause_identity_is_not_relabelled(self):
        from types import SimpleNamespace
        for state, constraint in (('42501', 'paging_ack_unconfigured'), ('23514', 'paging_ack_live')):
            class ModeledWrongDatabaseError(self.driver.delivery.DatabaseError):
                sqlstate = state
                diag = SimpleNamespace(constraint_name=constraint)
            exc = self.driver.delivery.Unconfigured(EXPECTED_REFUSAL['message'])
            exc.__cause__ = ModeledWrongDatabaseError('fictional wrong cause')
            with self.ready():
                self.prepare.side_effect = exc
                with self.assertRaises(data.WitnessRefused) as caught: self.call()
            self.assertEqual(str(caught.exception),
                'different current refusal cannot satisfy classification obligation')
            self.assertEqual(self.prepare.call_count, 1)
            self.assertEqual(self.observe.call_count, 1)
            self.no_recovery()

    def test_M04_source_drift_before_call_prevents_target_attempt(self):
        with self.ready(), mock.patch.object(self.driver, '_sources',
                side_effect=[deepcopy(CURRENT_SOURCES), {}]):
            with self.assertRaises(data.WitnessRefused) as caught: self.call()
        self.assertEqual(str(caught.exception), 'source drift before current preparation')
        self.prepare.assert_not_called()
        self.assertEqual(self.observe.call_count, 1)
        self.no_recovery()

    def test_M05_uncertain_post_read_never_returns_or_retries(self):
        with self.ready():
            self.observe.side_effect = [deepcopy(self.evidence['before']),
                ConnectionError('fictional lost read COMMIT')]
            with self.assertRaises(ConnectionError) as caught: self.call()
        self.assertEqual(str(caught.exception), 'fictional lost read COMMIT')
        self.assertEqual(self.prepare.call_count, 1)
        self.assertEqual(self.observe.call_count, 2)
        self.no_recovery()

    def test_M05_nonidle_product_exit_never_performs_post_read(self):
        exc = self.expected_exception()
        def refuse(*args, **kwargs):
            self.writer.info.transaction_status = 2
            raise exc
        with self.ready():
            self.prepare.side_effect = refuse
            with self.assertRaises(data.WitnessRefused) as caught: self.call()
        self.assertEqual(str(caught.exception),
            'caller-owned idle autocommit connection required; no outer transaction')
        self.assertEqual(self.prepare.call_count, 1)
        self.assertEqual(self.observe.call_count, 1)
        self.no_recovery()

    def test_observer_commit_uncertainty_never_sets_returned_flag(self):
        self.observer.execute.return_value.fetchone.return_value = (None,)
        transaction = self.observer.transaction.return_value
        transaction.__enter__ = mock.Mock(return_value=None)
        transaction.__exit__ = mock.Mock(side_effect=ConnectionError('fictional lost read COMMIT'))
        snapshot = deepcopy(self.evidence['before'])
        snapshot.pop('read_commit_returned')
        with mock.patch.object(self.driver, '_sources', return_value=deepcopy(CURRENT_SOURCES)), \
                mock.patch.object(self.driver, '_snapshot', return_value=snapshot):
            with self.assertRaises(ConnectionError) as caught:
                self.driver._observe(self.observer, self.historical['original']['seed'], CURRENT_SOURCES)
        self.assertEqual(str(caught.exception), 'fictional lost read COMMIT')
        self.assertNotIn('read_commit_returned', snapshot)
        self.no_recovery()


def assert_actual_current_counterpart(testcase, writer, observer, historical_bytes,
        expected_context, retained_commitment, committed_cutover_observations,
        qualified_current_sources):
    """C01: prospective real phase assertion. No environment flag grants a run.

    External qualification must supply real ordinary connections, immutable
    custody, actual classifier INSERT/COMMIT/reread, complete source/catalog
    closure and distinct current process. This function implements none of them.
    It calls the real driver with no mocks and preserves all separate obligations.
    """
    from packages.spine.tests import current_legacy_ack_fixture as current
    result = current.make_current_legacy_ack_witness(writer, observer,
        historical_bytes, expected_context, retained_commitment, committed_cutover_observations)
    testcase.assertEqual(result['current_sources'], qualified_current_sources)
    testcase.assertEqual(result['refusal'], EXPECTED_REFUSAL)
    testcase.assertEqual(set(result['before']['rows']), set(OLD_RELATIONS + NEW_RELATIONS))
    testcase.assertEqual(result['before']['rows'], result['after']['rows'])
    testcase.assertEqual(result['before']['row_xmins'], result['after']['row_xmins'])
    testcase.assertEqual(result['before']['page_staging'], result['after']['page_staging'])
    testcase.assertIs(result['authenticated_process_evidence'], False)
    testcase.assertIsNone(result['qualification'])
    return result


def assert_historical_validator_parity(testcase, frozen_validator, frozen_refusal_type,
        actual_historical, independently_retained_context):
    """C02/C03: finite prospective parity probe in the genuine historical stage.

    The phase must supply the actual frozen6138 validator already loaded there,
    and actual complete positive evidence. This module imports no current driver
    until its separate current-only functions run. Function identity/source/native
    custody are external qualification duties, not authenticated by a callable.
    No new qualification is returned and the original25 remain unchanged.
    """
    frozen_validator(actual_historical)
    raw = _serialized(actual_historical)
    data.validate_historical_legacy_ack_data(raw, independently_retained_context, _commitment(raw))
    control = HistoricalDataModels()
    def produce():
        control.context = deepcopy(independently_retained_context)
        frozen_validator(actual_historical)
        data.validate_historical_legacy_ack_data(raw, control.context, _commitment(raw))
        return deepcopy(actual_historical)
    def refused(value, message, cause_message=None):
        with testcase.assertRaises(frozen_refusal_type) as old:
            frozen_validator(value)
        testcase.assertIs(type(old.exception), frozen_refusal_type)
        testcase.assertEqual(str(old.exception), message)
        if cause_message is not None:
            testcase.assertEqual(str(old.exception.__cause__), cause_message)
        encoded = _serialized(value)
        with testcase.assertRaises(data.WitnessRefused) as new:
            data.validate_historical_legacy_ack_data(encoded, independently_retained_context,
                _commitment(encoded))
        testcase.assertEqual(str(new.exception), message)
        if cause_message is not None:
            testcase.assertIs(type(new.exception.__cause__), data.SeedRefused)
            testcase.assertEqual(str(new.exception.__cause__), cause_message)
    control.produce, control._assert_refused = produce, refused
    # Fixed finite controls, not discovery or a general phase runner.
    control.test_wrong_actor_or_missing_ack_does_not_establish_transition()
    control.test_ack_timestamp_must_remain_inside_observed_interval()
    control.test_unrelated_page_or_clock_change_is_not_an_ack_only_transition()
    control.test_wrong_original_human_fact_or_extra_fact_is_refused()
    control.test_nested_original_source_context_is_bound()
    control.test_original_sent_fact_relationships_are_required()
    control.test_closed_original_relation_and_version_rosters_are_required()
    control.test_original_row_and_version_cardinalities_are_required()
    control.test_malformed_original_row_versions_are_refused()
    control.test_post_ack_page_version_container_is_required()
    control.test_post_ack_page_version_text_is_required()
    control.test_post_ack_page_version_must_differ_from_original()
    control.test_ack_fact_row_xmin_container_is_required()
    control.test_ack_fact_xmin_text_is_required()
    control.test_exact_historical_refusal_and_final_invariance()
    control.test_complete_original_qualification_not_only_rows_hash()
    control.test_original_seed_contract_remains_complete()
