"""Prepared Atomic cutover candidate, unit 6173. ALL BEHAVIOR UNRUN.

Consistency checks are not authenticated historical execution or native custody.
Caller supplies independently retained whole bytes/context and two already
qualified connections. Cross-COMMIT exclusion, selector/native/install/import/
trigger closure and connection/observer/phase deadlines remain external.
One owned transaction only. No replay, repair or compensation; any failure after
COMMIT may leave a durable classification and returns no successful cutover.
"""
from datetime import timedelta as _timedelta
import hashlib as _hashlib
import json as _json
from pathlib import Path as _Path
import uuid as _uuid
from packages.spine.tests import current_legacy_ack_fixture as _current
from packages.spine.tests import legacy_ack_witness_data as _data

_REQUIRE = _data._require
_CASES = ('nonfinite_clock', 'finite_policy_mismatch', 'absent_head')
_NULLS = ('birth_origin', 'policy_ref', 'policy_revision', 'retention_seconds',
    'registration_sha256', 'birth_settings_revision', 'backup_settings_revision',
    'issued_xid', 'last_preparation_visit_at')
_INSERT = ("INSERT INTO spine.page_ack_contracts AS c "
    "(tenant_id,page_id,contract,backup_ref,retention_clock_id) "
    "VALUES (%s::uuid,%s::uuid,'joined-v1',%s,%s::uuid) "
    "RETURNING to_jsonb(c),c.xmin::text")
_HISTORICAL_COUNTS = dict(tenants=1, operators=2, cards=1, escalation_tasks=1,
    pages=1, event_staging=1, retention_clocks=1, retention_pauses=0,
    paging_deliveries=1, paging_delivery_attempts=1, paging_manual_fallbacks=0)
_HISTORICAL_KEYS = {'format', 'seed', 'fresh', 'fresh_observation_matched',
    'authenticated_process_evidence', 'seed_rows_sha256', 'scope', 'remaining'}
_HISTORICAL_SNAPSHOT_KEYS = {'cohort', 'authority', 'rows', 'row_xmins', 'ledger',
    'selected_policy', 'observed_at', 'capture_relations_absent', 'read_commit_returned'}
_CUTOVER_KEYS = {'format', 'case', 'historical_commitments', 'current_sources',
    'classifier_insert', 'commit_response_returned', 'committed'}

_FIXTURE_SHA256 = '3a4f981791c2c687e89597399cf28d9f7f51a18e2f9f47868bee94288ca67912'

_DATA_SHA256 = 'ef41240523506e7e94c73b2195977a44f4c3bc74f19c049d00d93d585c5a6ae1'

_PRODUCT = {
    'delivery': 'f0b87cfa4c9fabfacc10f47b17ee49e80ba3e3ae8d9f67395c819a1d9d5f6203',
    'tenancy': '8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24',
    'capture_sql': '87edb0312e80115f5fc0a5c6ea1788b2fa4002c1bb1639cae4a6b3158b246a5f',
    'ack_sql': '56d760251c60f2908201c949d70f4133d259b35497d9c0ccd5e3075142f703bc',
    'preparation_sql': 'a4726965f78bafc689b8833e1f775d6bc124422ca07ed468bfa23a046fe57f05',
    'receipts_sql': '987821ef9ea69c98d2b01168f6522a7042866e44b4cf7fda42c0dc6c7cc24dbd'}

_OLD = ('tenants','operators','cards','escalation_tasks','pages','event_staging',
    'retention_clocks','retention_pauses','paging_deliveries',
    'paging_delivery_attempts','paging_manual_fallbacks')

_NEW = ('page_ack_contracts','paging_preparation_settings','page_source_heads',
    'page_source_captures','page_source_fact_origins','page_source_emergency_dependencies')

_RELATIONS = _OLD + _NEW

_ADDITIONS = {'pages': {'paging_birth_xid': None},
    'retention_clocks': {'paging_issued_xid': None,'paging_issued_page_id': None}}

_LOCKS = (
    'LOCK TABLE spine.pages IN ACCESS EXCLUSIVE MODE NOWAIT',
    'LOCK TABLE spine.page_ack_contracts IN SHARE ROW EXCLUSIVE MODE NOWAIT',
    'LOCK TABLE spine.tenants,spine.operators,spine.cards,spine.escalation_tasks,'
    'spine.event_staging,spine.retention_clocks,spine.retention_pauses,'
    'spine.paging_deliveries,spine.paging_delivery_attempts,spine.paging_manual_fallbacks,'
    'spine.paging_preparation_settings,spine.page_source_heads,spine.page_source_captures,'
    'spine.page_source_fact_origins,spine.page_source_emergency_dependencies,'
    'spine.schema_migrations,spine.send_policy IN SHARE MODE NOWAIT')

_IDENTITY = ("SELECT current_database(),(SELECT oid::text FROM pg_database "
    "WHERE datname=current_database()),pg_postmaster_start_time(),"
    "current_setting('server_version_num'),pg_backend_pid(),"
    "(SELECT backend_start FROM pg_stat_activity WHERE pid=pg_backend_pid())")

def _sources():
    _REQUIRE(_current.__name__ == 'packages.spine.tests.current_legacy_ack_fixture' and
        _data.__name__ == 'packages.spine.tests.legacy_ack_witness_data' and
        _current.data is _data, 'canonical current fixture/data modules required')
    _REQUIRE(_hashlib.sha256(_Path(_current.__file__).read_bytes()).hexdigest() ==
        _FIXTURE_SHA256, 'exact classifier fixture source required')
    _REQUIRE(_hashlib.sha256(_Path(_data.__file__).read_bytes()).hexdigest() ==
        _DATA_SHA256, 'exact classifier data source required')
    _REQUIRE(_data.CURRENT_PRODUCT_PROFILE == _PRODUCT,
        'exact classifier product profile required')
    sources = _current._sources()
    _REQUIRE(sources == dict(product=_PRODUCT, fixture=_FIXTURE_SHA256,
        data=_DATA_SHA256), 'exact classifier current sources required')
    return sources

def _limits(limits):
    _REQUIRE(isinstance(limits, dict) and set(limits) == {
        'statement_timeout_ms','lock_timeout_ms'} and
        type(limits['statement_timeout_ms']) is int and
        type(limits['lock_timeout_ms']) is int and
        0 < limits['lock_timeout_ms'] <= limits['statement_timeout_ms'] <= 5000 and
        limits['lock_timeout_ms'] <= 4000, 'classifier bounded limits required')
    return limits['statement_timeout_ms'], limits['lock_timeout_ms']

def _owner_authority(conn, tenant):
    role = conn.execute("SELECT current_user,session_user,r.rolsuper,r.rolbypassrls,"
        "current_setting('row_security'),spine.current_tenant() "
        "FROM pg_roles r WHERE r.rolname=current_user").fetchone()
    _REQUIRE(role is not None and len(role) == 6 and
        isinstance(role[0], str) and bool(role[0]) and
        isinstance(role[1], str) and bool(role[1]) and role[2] is False and
        role[3] is False and role[4] == 'on', 'classifier installer role required')
    actual = None if role[5] is None else str(role[5])
    _REQUIRE(actual == tenant, 'classifier installer tenant context required')
    owner = conn.execute("SELECT c.relowner::text,pg_get_userbyid(c.relowner) "
        "FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace "
        "WHERE n.nspname='spine' AND c.relname='page_ack_contracts'").fetchone()
    _REQUIRE(owner is not None and len(owner) == 2 and
        _data._xmin_text(owner[0]) and role[0] == owner[1],
        'classifier effective installer must equal companion owner')
    rels = conn.execute("SELECT c.relname,c.relrowsecurity,c.relforcerowsecurity,"
        "has_table_privilege(current_user,c.oid,'SELECT'),"
        "has_table_privilege(current_user,c.oid,'UPDATE,DELETE,TRUNCATE') "
        "FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace "
        "WHERE n.nspname='spine' AND c.relname=ANY(%s) ORDER BY c.relname",
        (list(_RELATIONS),)).fetchall()
    _REQUIRE(len(rels) == len(_RELATIONS) and
        {r[0] for r in rels} == set(_RELATIONS) and all(len(r) == 5 and
        all(v is True for v in r[1:]) for r in rels),
        'classifier FORCE RLS read and lock privileges required')
    rights = conn.execute("SELECT has_table_privilege(current_user,"
        "'spine.page_ack_contracts','INSERT'),"
        "has_table_privilege(current_user,'spine.schema_migrations','SELECT'),"
        "has_table_privilege(current_user,'spine.schema_migrations','UPDATE,DELETE,TRUNCATE'),"
        "has_table_privilege(current_user,'spine.send_policy','SELECT'),"
        "has_table_privilege(current_user,'spine.send_policy','UPDATE,DELETE,TRUNCATE')").fetchone()
    _REQUIRE(rights is not None and len(rights) == 5 and all(v is True for v in rights),
        'classifier companion INSERT and ledger/policy read-lock privileges required')
    identity = conn.execute(_IDENTITY).fetchone()
    _REQUIRE(identity is not None and len(identity) == 6 and
        type(identity[4]) is int and identity[4] > 0,
        'classifier actual installer identity required')
    return dict(current_user=role[0],session_user=role[1],rolsuper=role[2],
        rolbypassrls=role[3],row_security=role[4],tenant=actual,owner=list(owner),
        relations=[list(r) for r in rels],rights=list(rights),
        database=dict(name=identity[0],oid=identity[1],
            postmaster_started_at=_current._text_time(identity[2]),server_version_num=identity[3]),
        backend=dict(pid=identity[4],started_at=_current._text_time(identity[5])))

def _owner_snapshot(conn, seed):
    # This separate owner reader never calls/skips/patches ordinary _snapshot.
    selections = (
        ('tenants','tenant_id=%s',(seed['tenant'],)),
        ('operators','tenant_id=%s',(seed['tenant'],)),
        ('cards','tenant_id=%s AND card_id=%s',(seed['tenant'],seed['created_ids']['card'])),
        ('escalation_tasks','tenant_id=%s AND task_id=%s',(seed['tenant'],seed['subject'])),
        ('pages','tenant_id=%s AND page_id=%s',(seed['tenant'],seed['page'])),
        ('event_staging','tenant_id=%s AND staging_id=%s',(seed['tenant'],seed['created_ids']['fact'])),
        ('retention_clocks','tenant_id=%s AND clock_id=%s',(seed['tenant'],seed['clock'])),
        ('retention_pauses','tenant_id=%s AND clock_id=%s',(seed['tenant'],seed['clock'])),
        ('paging_deliveries','tenant_id=%s AND page_id=%s',(seed['tenant'],seed['page'])),
        ('paging_delivery_attempts','tenant_id=%s AND page_id=%s',(seed['tenant'],seed['page'])),
        ('paging_manual_fallbacks','tenant_id=%s AND page_id=%s',(seed['tenant'],seed['page'])),
        ('page_ack_contracts','tenant_id=%s AND page_id=%s',(seed['tenant'],seed['page'])),
        ('paging_preparation_settings','tenant_id=%s',(seed['tenant'],)),
        ('page_source_heads','tenant_id=%s AND subject_kind=%s AND subject_id=%s',
            (seed['tenant'],seed['kind'],seed['subject'])),
        ('page_source_captures','tenant_id=%s AND subject_kind=%s AND subject_id=%s',
            (seed['tenant'],seed['kind'],seed['subject'])),
        ('page_source_fact_origins','tenant_id=%s',(seed['tenant'],)),
        ('page_source_emergency_dependencies','tenant_id=%s',(seed['tenant'],)))
    rows, versions = {}, {}
    for table, predicate, args in selections:
        fetched = conn.execute('SELECT to_jsonb(x),x.xmin::text FROM spine.'+table+
            ' x WHERE '+predicate+' ORDER BY to_jsonb(x)::text', args).fetchall()
        rows[table], versions[table] = [r[0] for r in fetched], [r[1] for r in fetched]
    ledger = [r[0] for r in conn.execute(
        'SELECT to_jsonb(x) FROM spine.schema_migrations x ORDER BY version').fetchall()]
    policy = conn.execute("SELECT value,version FROM spine.send_policy "
        "WHERE policy_key='oncall_page_ack' ORDER BY version DESC LIMIT 1").fetchone()
    _REQUIRE(policy is not None and len(policy) == 2, 'classifier selected policy required')
    staged = [dict(row=row,xmin=xmin) for row,xmin in conn.execute(
        "SELECT to_jsonb(x),x.xmin::text FROM spine.event_staging x "
        "WHERE tenant_id=%s AND (payload->>'page_id'=%s OR payload->>'subject_id'=%s) "
        "ORDER BY staging_id", (seed['tenant'],seed['page'],seed['subject'])).fetchall()]
    wall = conn.execute('SELECT clock_timestamp()').fetchone()[0]
    return dict(rows=rows,row_xmins=versions,ledger=ledger,
        selected_policy=dict(value=policy[0],version=policy[1]),page_staging=staged,
        observed_at=_current._text_time(wall))


def _uuid_text(value):
    return type(value) is str and str(_uuid.UUID(value)) == value


def _database(value):
    _REQUIRE(type(value) is dict and set(value) == {
        'name', 'oid', 'postmaster_started_at', 'server_version_num'} and
        type(value['name']) is str and bool(value['name']) and
        _data._xmin_text(value['oid']) and
        _data._xmin_text(value['server_version_num']), 'exact database observation required')
    _data._time(value['postmaster_started_at'])


def _backend(value):
    _REQUIRE(type(value) is dict and set(value) == {'pid', 'started_at'} and
        type(value['pid']) is int and value['pid'] > 0,
        'actual backend PID/start observation required')
    _data._time(value['started_at'])


def _historical_authority(value, tenant):
    _REQUIRE(type(value) is dict and set(value) == {
        'current_user', 'session_user', 'rolsuper', 'rolbypassrls', 'row_security',
        'tenant', 'relations', 'database', 'backend'} and
        value['current_user'] == 'spine_app' and
        type(value['session_user']) is str and bool(value['session_user']) and
        value['rolsuper'] is False and value['rolbypassrls'] is False and
        value['row_security'] == 'on' and value['tenant'] == tenant,
        'exact ordinary historical authority required')
    rels = value['relations']
    _REQUIRE(type(rels) is list and len(rels) == len(_OLD) and all(
        type(r) is dict and set(r) == {'name', 'rls', 'force_rls', 'owns'} and
        r['rls'] is True and r['force_rls'] is True and r['owns'] is False
        for r in rels) and {r['name'] for r in rels} == set(_OLD),
        'closed historical FORCE RLS authority roster required')
    _database(value['database'])
    _backend(value['backend'])


def _historical_snapshot(seed, value):
    _REQUIRE(type(value) is dict and set(value) == _HISTORICAL_SNAPSHOT_KEYS and
        value['cohort'] == 'prepared' and value['capture_relations_absent'] is True and
        value['read_commit_returned'] is True, 'exact prepared historical snapshot required')
    _historical_authority(value['authority'], seed['tenant'])
    rows, versions = value['rows'], value['row_xmins']
    _REQUIRE(type(rows) is dict and type(versions) is dict and
        set(rows) == set(versions) == set(_OLD), 'closed historical row/xmin roster required')
    for table, count in _HISTORICAL_COUNTS.items():
        _REQUIRE(type(rows[table]) is list and type(versions[table]) is list and
            len(rows[table]) == len(versions[table]) == count and
            all(type(r) is dict and r['tenant_id'] == seed['tenant'] for r in rows[table]) and
            all(_data._xmin_text(x) for x in versions[table]),
            'exact historical cardinality/tenant/xmin required: '+table)
    ledger = value['ledger']
    _REQUIRE(type(ledger) is list and all(type(r) is dict for r in ledger) and
        [r['version'] for r in ledger] == [f'{n:04d}' for n in range(1, 139)],
        'original numeric migration ledger 0001 through 0138 required')
    creation = seed['creation']
    _REQUIRE(type(creation['policy_value']) is dict and
        type(creation['policy_value']['minutes']) is int and
        0 < creation['policy_value']['minutes'] <= 35791394 and
        type(creation['policy_version']) is int and creation['policy_version'] > 0 and
        _data._same_json(value['selected_policy'], dict(
            value=creation['policy_value'], version=creation['policy_version'])),
        'original true-integer finite policy/version required')
    root, fact, flow, attempt = (rows[t][0] for t in (
        'pages', 'event_staging', 'paging_deliveries', 'paging_delivery_attempts'))
    payload = fact['payload']
    _REQUIRE(fact['staging_id'] == seed['created_ids']['fact'] and
        fact['card_id'] == seed['created_ids']['card'] and fact['literal'] == 'page.sent' and
        type(payload) is dict and _data._same_json(payload, dict(
            page_id=seed['page'], subject_kind=seed['kind'], subject_id=seed['subject'],
            contact=seed['primary'], channel='seam', ack_deadline=payload['ack_deadline'],
            _actor=dict(type='system_job', ref='paging.sweep'))) and
        _data._time(payload['ack_deadline']) == _data._time(creation['original_deadline']),
        'complete original page.sent payload binding required')
    _REQUIRE(_data._sha_text(flow['root_binding_sha256']) and
        type(flow['ack_seconds']) is int and
        flow['ack_seconds'] == creation['policy_value']['minutes']*60 and
        type(flow['ack_policy_version']) is int and
        flow['ack_policy_version'] == creation['policy_version'] and
        all(flow[k] is None for k in ('escalated_at', 'manual_required_at', 'acked_at', 'acked_by')) and
        all(attempt[k] is None for k in ('submitted_at', 'observed_at', 'reconciled_at',
            'lease_token', 'lease_until', 'lease_kind', 'receipt')) and
        _data._time(seed['prepared_at']) == _data._time(creation['sent_at']) and
        _data._time(creation['original_deadline']) == _data._time(creation['sent_at']) +
            _timedelta(seconds=flow['ack_seconds']) and
        _data._xmin_text(creation['seed_xid']) and
        _data._time(value['observed_at']) >= _data._time(creation['created_at_observation']) >=
            _data._time(creation['sent_at']),
        'pristine original prepared flow/attempt/high-water required')
    _REQUIRE(root['acked_at'] is None and root['acked_by'] is None,
        'historical prepared root must remain unacknowledged')
    _support(seed, value['observed_at'])


def _support(seed, observed_at):
    # Finite aware timestamps only; never replace the original expiry or pair.
    creation = seed['creation']
    deadline = _data._time(creation['original_deadline'])
    expiry = _data._time(creation['original_expiry'])
    seconds = creation['policy_value']['minutes']*60
    _REQUIRE(expiry > max(_data._time(observed_at), deadline) + _timedelta(seconds=seconds),
        'original finite backup support elapsed; never renew or reissue')


def _historical(raw, context, commitment):
    _REQUIRE(type(raw) is bytes and 0 < len(raw) <= 4194304,
        'bounded complete historical JSON bytes required')
    _REQUIRE(type(commitment) is dict and set(commitment) == {'bytes', 'SHA256'} and
        type(commitment['bytes']) is int and _data._sha_text(commitment['SHA256']) and
        commitment['bytes'] == len(raw) and commitment['SHA256'] == _hashlib.sha256(raw).hexdigest(),
        'independently retained whole historical byte commitment required')
    try:
        _REQUIRE(type(context) is dict and set(context) == _data._CONTEXT_KEYS and
            context['core_sha256'] == _data._OLD_CORE and context['tenancy_sha256'] == _data._TENANCY and
            context['helper_sha256'] == _data._PINS['packages.spine.tests.prepared_ack_qualification_fixture'] and
            context['lifetime'] == 'historical_pre_capture_only' and
            _uuid_text(context['module_lifetime_id']), 'complete separately retained historical context required')
        value = _json.loads(raw.decode('utf-8'), object_pairs_hook=_data._object,
            parse_constant=_data._constant)
        _REQUIRE(type(value) is dict and set(value) == _HISTORICAL_KEYS and
            value['format'] == 'historical_paging_evidence_v1' and
            value['authenticated_process_evidence'] is False and
            value['fresh_observation_matched'] is True, 'exact prepared historical envelope required')
        seed, fresh = value['seed'], value['fresh']
        _REQUIRE(type(seed) is dict and set(seed) == _data._SEED_KEYS and
            seed['cohort'] == 'prepared' and _data._same_json(seed['sources'], context),
            'original prepared seed/context required')
        ids, creation = seed['created_ids'], seed['creation']
        _REQUIRE(type(ids) is dict and set(ids) == {'tenant', 'card', 'subject', 'page', 'clock', 'fact'} and
            all(_uuid_text(v) for v in ids.values()) and
            type(creation) is dict and set(creation) == {'policy_value', 'policy_version', 'sent_at',
                'original_deadline', 'original_expiry', 'policy_ref', 'created_at_observation',
                'attempt_id', 'seed_xid'} and _uuid_text(creation['attempt_id']) and
            len(set(ids.values()) | {creation['attempt_id']}) == 7 and
            creation['policy_ref'] == 'fictional-6047-legacy',
            'seven distinct original creation UUIDs and closed creation record required')
        for snapshot in (seed['writer'], fresh):
            _historical_snapshot(seed, snapshot)
        for key in ('rows', 'row_xmins', 'ledger', 'selected_policy'):
            _REQUIRE(_data._same_json(seed['writer'][key], fresh[key]),
                'writer/fresh JSON type/value mismatch: '+key)
        # Reuse the unchanged genuine prepared branch; never legacy whole-witness validators.
        expected = _data.qualify_pre_capture_seed(seed, fresh)
        _REQUIRE(_data._same_json(value, expected), 'complete unchanged prepared qualification envelope required')
        return _data._json_copy(value)
    except (UnicodeError, RecursionError, KeyError, IndexError, TypeError, ValueError,
            AttributeError, OverflowError) as exc:
        if isinstance(exc, _data.WitnessRefused):
            raise
        raise _data.WitnessRefused('malformed or inconsistent prepared historical evidence') from exc


def _historical_cases(historical_cases):
    _REQUIRE(type(historical_cases) is dict and set(historical_cases) == set(_CASES),
        'exact three prepared cases required')
    decoded, commitments, seen = {}, {}, set()
    database = None
    for case in _CASES:
        item = historical_cases[case]
        _REQUIRE(type(item) is dict and set(item) == {'historical_bytes',
            'expected_historical_source_context', 'retained_historical_commitment'},
            'exact prepared historical input record required')
        value = _historical(item['historical_bytes'], item['expected_historical_source_context'],
            item['retained_historical_commitment'])
        seed = value['seed']
        actual_database = value['fresh']['authority']['database']
        if database is None:
            database = actual_database
        _REQUIRE(_data._same_json(actual_database, database), 'all prepared cases require original database identity')
        identities = set(seed['created_ids'].values()) | {seed['creation']['attempt_id']}
        _REQUIRE(not (seen & identities), 'prepared cohorts must have disjoint actual creation UUIDs')
        seen.update(identities)
        decoded[case], commitments[case] = value, _data._json_copy(item['retained_historical_commitment'])
    return decoded, commitments


def _preserved(historical, observed, inserted=None):
    old, seed = historical['fresh'], historical['seed']
    rows, versions = observed['rows'], observed['row_xmins']
    _REQUIRE(type(rows) is dict and type(versions) is dict and
        set(rows) == set(versions) == set(_RELATIONS), 'closed current row/xmin roster required')
    for table in _RELATIONS:
        _REQUIRE(type(rows[table]) is list and type(versions[table]) is list and
            len(rows[table]) == len(versions[table]) and
            all(type(r) is dict for r in rows[table]) and
            all(_data._xmin_text(x) for x in versions[table]), 'current row/xmin shape required: '+table)
    for table in _OLD:
        _REQUIRE(len(rows[table]) == len(old['rows'][table]), 'historical cardinality changed: '+table)
        additions = _ADDITIONS.get(table, {})
        for current, previous in zip(rows[table], old['rows'][table]):
            _REQUIRE(not (set(previous) & set(additions)) and
                set(current) == set(previous) | set(additions) and
                all(current[k] is None for k in additions), 'exact NULL schema additions required: '+table)
            _REQUIRE(all(_data._same_json(current[k], v) for k, v in previous.items()),
                'original historical values changed: '+table)
        _REQUIRE(_data._same_json(versions[table], old['row_xmins'][table]),
            'original historical xmin changed: '+table)
    for table in _NEW:
        expected_rows, expected_versions = [], []
        if table == 'page_ack_contracts' and inserted is not None:
            expected_rows, expected_versions = [inserted['row']], [inserted['xmin']]
        _REQUIRE(_data._same_json(rows[table], expected_rows) and
            _data._same_json(versions[table], expected_versions), 'unexpected current slice: '+table)
    staged = [dict(row=old['rows']['event_staging'][0], xmin=old['row_xmins']['event_staging'][0])]
    _REQUIRE(_data._same_json(observed['page_staging'], staged), 'associated staging changed')
    _REQUIRE(_data._same_json(observed['ledger'], old['ledger']) and
        _data._same_json(observed['selected_policy'], old['selected_policy']), 'ledger or selected policy changed')
    _REQUIRE(_data._time(observed['observed_at']) >= _data._time(old['observed_at']),
        'current observation precedes historical fresh observation')
    _support(seed, observed['observed_at'])


def _returned(fetched, seed):
    _REQUIRE(type(fetched) is list and len(fetched) == 1 and
        isinstance(fetched[0], (tuple, list)) and len(fetched[0]) == 2, 'one RETURNING row required')
    row, xmin = fetched[0]
    _REQUIRE(type(row) is dict and set(row) == set(_NULLS) | {
        'tenant_id', 'page_id', 'contract', 'historical_prepared', 'backup_ref', 'retention_clock_id'},
        'exact fifteen-key prepared RETURNING row required')
    _REQUIRE(row['tenant_id'] == seed['tenant'] and row['page_id'] == seed['page'] and
        row['contract'] == 'joined-v1' and row['historical_prepared'] is True and
        row['backup_ref'] == seed['backup'] and row['retention_clock_id'] == seed['clock'] and
        all(row[k] is None for k in _NULLS) and _data._xmin_text(xmin),
        'exact original prepared pair/NULLs/actual xmin required')
    return _data._json_copy(dict(row=row, xmin=xmin))


def _binding(conn, seed):
    got = conn.execute('SELECT spine.paging_ack_binding(p) FROM spine.pages p '
        'WHERE tenant_id=%s AND page_id=%s', (seed['tenant'], seed['page'])).fetchall()
    frozen = seed['writer']['rows']['paging_deliveries'][0]['root_binding_sha256']
    _REQUIRE(got == [(frozen,)], 'actual current SQL root binding must match original flow')


def _ordinary(authority, seed, database, tenant):
    _data._current_authority(authority, dict(seed, tenant=tenant), database)
    _database(authority['database'])
    _backend(authority['backend'])


def _committed(historical, snapshot, sources, inserted):
    _REQUIRE(type(snapshot) is dict and set(snapshot) == _data.SNAPSHOT_KEYS and
        snapshot['read_commit_returned'] is True and
        _data._same_json(snapshot['current_source_profile'], sources),
        'exact committed ordinary nine-key snapshot required')
    seed = historical['seed']
    _ordinary(snapshot['authority'], seed, historical['fresh']['authority']['database'], seed['tenant'])
    _REQUIRE(type(inserted) is dict and set(inserted) == {'row', 'xmin'},
        'exact classifier INSERT observation required')
    _returned([(inserted['row'], inserted['xmin'])], seed)
    _preserved(historical, snapshot, inserted)


def _cutover(historical_cases, cutover):
    try:
        decoded, commitments = _historical_cases(historical_cases)
        _REQUIRE(type(cutover) is dict and set(cutover) == _CUTOVER_KEYS and
            cutover['format'] == 'prepared_atomic_committed_classification_v1' and
            cutover['case'] in _CASES and cutover['commit_response_returned'] is True and
            _data._same_json(cutover['historical_commitments'], commitments), 'exact prepared cutover binding required')
        sources = cutover['current_sources']
        _REQUIRE(type(sources) is dict and _data._same_json(sources,
            dict(product=_PRODUCT, fixture=_FIXTURE_SHA256, data=_DATA_SHA256)),
            'exact closed current source profile required')
        historical = decoded[cutover['case']]
        _committed(historical, cutover['committed'], sources, cutover['classifier_insert'])
        return historical, _data._json_copy(cutover)
    except (RecursionError, KeyError, IndexError, TypeError, ValueError,
            AttributeError, OverflowError) as exc:
        if isinstance(exc, _data.WitnessRefused):
            raise
        raise _data.WitnessRefused('malformed or inconsistent prepared cutover') from exc


def classify_prepared_atomic_case(installer, observer, *, case, historical_cases, limits):
    """Classify one original prepared pair; caller resources and custody stay external."""
    decoded, commitments = _historical_cases(historical_cases)
    _REQUIRE(type(case) is str and case in _CASES, 'known prepared case required')
    sources = _sources()  # Before any connection action, including tenant probes.
    statement_ms, lock_ms = _limits(limits)
    historical = decoded[case]
    seed = historical['seed']
    _REQUIRE(installer is not observer, 'distinct caller-owned connections required')
    _current._idle(installer)
    _current._idle(observer)
    initial = installer.execute('SELECT spine.current_tenant()').fetchone()
    _REQUIRE(initial is not None and len(initial) == 1 and
        (initial[0] is None or str(initial[0]) == seed['tenant']), 'initial installer context must be NULL or original')
    tenant = None if initial[0] is None else str(initial[0])
    owner = _owner_authority(installer, tenant)
    _database(owner['database'])
    _backend(owner['backend'])
    ordinary = _current._authority(observer, None)
    _ordinary(ordinary, seed, historical['fresh']['authority']['database'], None)
    _REQUIRE(_data._same_json(owner['database'], ordinary['database']) and
        owner['backend']['pid'] != ordinary['backend']['pid'] and
        not _data._same_json(owner['backend'], ordinary['backend']), 'distinct actual backends on original database required')
    _REQUIRE(_sources() == sources, 'source drift before transaction')
    with installer.transaction():
        installer.execute('SET TRANSACTION ISOLATION LEVEL READ COMMITTED')
        installer.execute("SELECT set_config('TimeZone','UTC',true)")
        installer.execute("SELECT set_config('app.tenant_id',%s,true)", (seed['tenant'],))
        installer.execute("SELECT set_config('statement_timeout',%s,true)", (str(statement_ms)+'ms',))
        installer.execute("SELECT set_config('lock_timeout',%s,true)", (str(lock_ms)+'ms',))
        for sql in _LOCKS:
            installer.execute(sql)
        locked = _owner_authority(installer, seed['tenant'])
        _REQUIRE(_data._same_json(dict(locked, tenant=tenant), owner), 'installer context/authority drift under locks')
        before = _owner_snapshot(installer, seed)
        _preserved(historical, before)
        _binding(installer, seed)
        _REQUIRE(_sources() == sources, 'source drift before INSERT')
        inserted = _returned(installer.execute(_INSERT,
            (seed['tenant'], seed['page'], seed['backup'], seed['clock'])).fetchall(), seed)
        after = _owner_snapshot(installer, seed)
        _preserved(historical, after, inserted)
        _binding(installer, seed)
        _REQUIRE(_data._time(after['observed_at']) >= _data._time(before['observed_at']),
            'owner reread precedes qualifying observation')
        _REQUIRE(_sources() == sources, 'source drift before COMMIT')
    # Successful normal exit is the actual deferred COMMIT response boundary.
    # An exception below may leave durable classification; never replay/compensate.
    commit_response_returned = True
    _current._idle(installer)
    _current._idle(observer)
    _REQUIRE(_data._same_json(_owner_authority(installer, tenant), owner), 'installer drift after COMMIT')
    _REQUIRE(_sources() == sources, 'source drift before ordinary observation')
    committed = _current._observe(observer, seed, sources)
    _committed(historical, committed, sources, inserted)
    _REQUIRE(_data._same_json(committed['authority'], dict(ordinary, tenant=seed['tenant'])) and
        committed['authority']['backend']['pid'] != owner['backend']['pid'], 'same separate ordinary backend required')
    _REQUIRE(_data._time(committed['observed_at']) >= _data._time(after['observed_at']),
        'committed observation precedes owner reread')
    _REQUIRE(_sources() == sources, 'source drift after ordinary observation')
    value = dict(format='prepared_atomic_committed_classification_v1', case=case,
        historical_commitments=commitments, current_sources=sources, classifier_insert=inserted,
        commit_response_returned=commit_response_returned, committed=committed)
    return _cutover(historical_cases, value)[1]


def prepared_atomic_fields(historical_cases, cutover):
    """Fixed fixture facts only; no state, connection or authority is created.

    Consumer still needs an explicit qualified original-tenant ordinary resource,
    matching committed companion preread and fresh original-support observation.
    This function cannot substitute its unrelated existing setUp connection.
    """
    historical, checked = _cutover(historical_cases, cutover)
    seed, creation = historical['seed'], historical['seed']['creation']
    return dict(tenant=seed['tenant'], page=seed['page'], kind=seed['kind'],
        root=seed['subject'], primary=seed['primary'], backup=seed['backup'], clock=seed['clock'],
        at=seed['prepared_at'], deadline=creation['original_deadline'],
        expiry=creation['original_expiry'], ack_seconds=creation['policy_value']['minutes']*60)
