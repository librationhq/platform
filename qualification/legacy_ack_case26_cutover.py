"""6164 isolated classifier source. ALL BEHAVIOR UNRUN; UNACCEPTED.

Caller retains historical bytes and independently retained context/commitment,
provides two already qualified connections and real exclusion across COMMITs.
This leaf implements none of those prerequisites, native custody, safe import
closure, installed SQL/ACL/trigger closure, connection/whole-phase deadlines or
observer deadlines. Local limits bound only this owned transaction's statements.
COMMIT uncertainty or any post-COMMIT failure yields no cutover; classification
may already be durable. No retry, compensation, cleanup, current prepare or ACK.
"""
import hashlib as _hashlib
from pathlib import Path as _Path
from packages.spine.tests import current_legacy_ack_fixture as _current
from packages.spine.tests import legacy_ack_witness_data as _data

_REQUIRE = _data._require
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
_NULLS = ('birth_origin','policy_ref','policy_revision','retention_seconds',
    'registration_sha256','birth_settings_revision','backup_ref',
    'retention_clock_id','backup_settings_revision','issued_xid','last_preparation_visit_at')
_LOCKS = (
    'LOCK TABLE spine.pages IN ACCESS EXCLUSIVE MODE NOWAIT',
    'LOCK TABLE spine.page_ack_contracts IN SHARE ROW EXCLUSIVE MODE NOWAIT',
    'LOCK TABLE spine.tenants,spine.operators,spine.cards,spine.escalation_tasks,'
    'spine.event_staging,spine.retention_clocks,spine.retention_pauses,'
    'spine.paging_deliveries,spine.paging_delivery_attempts,spine.paging_manual_fallbacks,'
    'spine.paging_preparation_settings,spine.page_source_heads,spine.page_source_captures,'
    'spine.page_source_fact_origins,spine.page_source_emergency_dependencies,'
    'spine.schema_migrations,spine.send_policy IN SHARE MODE NOWAIT')
_INSERT = ("INSERT INTO spine.page_ack_contracts AS c(tenant_id,page_id,contract) "
    "VALUES (%s::uuid,%s::uuid,'legacy-v1') RETURNING to_jsonb(c),c.xmin::text")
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


def _preserved(historical, observed, inserted=None):
    old = historical['after_refusal']
    rows, versions = observed['rows'], observed['row_xmins']
    _REQUIRE(isinstance(rows, dict) and isinstance(versions, dict) and
        set(rows) == set(versions) == set(_RELATIONS), 'classifier closed row/xmin roster required')
    for table in _RELATIONS:
        _REQUIRE(isinstance(rows[table], list) and isinstance(versions[table], list) and
            len(rows[table]) == len(versions[table]) and
            all(isinstance(r, dict) for r in rows[table]) and
            all(_data._xmin_text(x) for x in versions[table]),
            'classifier row/xmin shape required: '+table)
    for table in _OLD:
        _REQUIRE(len(rows[table]) == len(old['rows'][table]),
            'classifier latest historical cardinality required: '+table)
        added = _ADDITIONS.get(table, {})
        for current, previous in zip(rows[table], old['rows'][table]):
            _REQUIRE(not (set(previous) & set(added)) and
                set(current) == set(previous) | set(added),
                'classifier exact row-key union required: '+table)
            _REQUIRE(all(current[k] is None for k in added),
                'classifier added columns must remain NULL: '+table)
            _REQUIRE(all(_data._same_json(current[k], value) for k,value in previous.items()),
                'classifier latest historical values required: '+table)
        _REQUIRE(versions[table] == old['row_xmins'][table],
            'classifier latest historical versions required: '+table)
    for table in _NEW:
        expected_rows, expected_versions = [], []
        if table == 'page_ack_contracts' and inserted is not None:
            expected_rows, expected_versions = [inserted['row']], [inserted['xmin']]
        _REQUIRE(_data._same_json(rows[table], expected_rows) and
            _data._same_json(versions[table], expected_versions),
            'classifier exact new slice required: '+table)
    _REQUIRE(_data._same_json(observed['page_staging'], old['page_staging']),
        'classifier retained associated staging required')
    _REQUIRE(_data._same_json(observed['ledger'], old['ledger']), 'classifier retained ledger required')
    _REQUIRE(_data._same_json(observed['selected_policy'], old['selected_policy']),
        'classifier retained selected policy required')
    _REQUIRE(_data._time(observed['observed_at']) >= _data._time(old['observed_at']),
        'classifier observation precedes latest historical state')


def _returned(fetched, seed):
    _REQUIRE(isinstance(fetched, list) and len(fetched) == 1 and
        len(fetched[0]) == 2, 'classifier one RETURNING row required')
    row, xmin = fetched[0]
    _REQUIRE(isinstance(row, dict) and set(row) == set(_NULLS) | {
        'tenant_id','page_id','contract','historical_prepared'},
        'classifier exact fifteen-key RETURNING row required')
    _REQUIRE(row['tenant_id'] == seed['tenant'] and row['page_id'] == seed['page'] and
        row['contract'] == 'legacy-v1' and row['historical_prepared'] is False and
        all(row[k] is None for k in _NULLS), 'classifier exact legacy RETURNING values required')
    _REQUIRE(_data._xmin_text(xmin), 'classifier actual RETURNING xmin text required')
    return _data._json_copy(dict(row=row,xmin=xmin))


def classify_current_legacy_ack(installer, observer, historical_bytes,
        expected_historical_source_context, retained_historical_commitment, limits):
    """One owned classifier transaction and one separate committed observation.

    Raising after COMMIT may leave durable classification. Raw errors propagate;
    this function makes no durable-outcome claim when it returns no cutover.
    """
    historical = _data.validate_historical_legacy_ack_data(historical_bytes,
        expected_historical_source_context, retained_historical_commitment)
    sources = _sources()  # before any connection action, including tenant probes
    statement_ms, lock_ms = _limits(limits)
    seed = historical['original']['seed']
    _REQUIRE(installer is not observer, 'classifier separate caller-owned connections required')
    _current._idle(installer)
    _current._idle(observer)
    initial_tenant = installer.execute('SELECT spine.current_tenant()').fetchone()
    _REQUIRE(initial_tenant is not None and len(initial_tenant) == 1 and
        (initial_tenant[0] is None or str(initial_tenant[0]) == seed['tenant']),
        'classifier initial installer tenant must be original or NULL')
    initial_tenant = None if initial_tenant[0] is None else str(initial_tenant[0])
    owner = _owner_authority(installer, initial_tenant)
    ordinary = _current._authority(observer, None)
    _REQUIRE(_data._same_json(owner['database'], ordinary['database']) and
        _data._same_json(owner['database'], historical['after_refusal']['authority']['database']) and
        not _data._same_json(owner['backend'], ordinary['backend']),
        'classifier distinct backends on original database required')
    _REQUIRE(_sources() == sources, 'classifier source drift before transaction')
    with installer.transaction():
        installer.execute('SET TRANSACTION ISOLATION LEVEL READ COMMITTED')
        installer.execute("SELECT set_config('TimeZone','UTC',true)")
        installer.execute("SELECT set_config('app.tenant_id',%s,true)", (seed['tenant'],))
        installer.execute("SELECT set_config('statement_timeout',%s,true)", (str(statement_ms)+'ms',))
        installer.execute("SELECT set_config('lock_timeout',%s,true)", (str(lock_ms)+'ms',))
        for sql in _LOCKS:
            installer.execute(sql)
        # No qualifying row SELECT before all three fixed lock statements.
        locked_owner = _owner_authority(installer, seed['tenant'])
        _REQUIRE(_data._same_json(dict(locked_owner,tenant=initial_tenant), owner),
            'classifier installer authority changed inside transaction')
        before = _owner_snapshot(installer, seed)
        _preserved(historical, before)
        _REQUIRE(_sources() == sources, 'classifier source drift before INSERT')
        inserted = _returned(installer.execute(_INSERT, (seed['tenant'],seed['page'])).fetchall(), seed)
        after = _owner_snapshot(installer, seed)
        _preserved(historical, after, inserted)
        _REQUIRE(_data._time(after['observed_at']) >= _data._time(before['observed_at']),
            'classifier reread precedes qualifying observation')
        _REQUIRE(_sources() == sources, 'classifier source drift before COMMIT')
    # Deferred COMMIT response has returned. Anything below can fail after a
    # durable INSERT. Never compensate or claim rollback in that situation.
    commit_response_returned = True
    _current._idle(installer)
    _current._idle(observer)
    _REQUIRE(_data._same_json(_owner_authority(installer, initial_tenant), owner),
        'classifier installer authority/context changed after COMMIT')
    _REQUIRE(_sources() == sources, 'classifier source drift before ordinary observation')
    committed = _current._observe(observer, seed, sources)
    _data.validate_current_snapshot(historical, committed, sources)
    _REQUIRE(_data._same_json(committed['authority'], dict(ordinary,tenant=seed['tenant'])) and
        not _data._same_json(committed['authority']['backend'], owner['backend']),
        'classifier same separate ordinary observer required')
    _REQUIRE(_data._time(committed['observed_at']) >= _data._time(after['observed_at']),
        'classifier committed observation precedes owner reread')
    _REQUIRE(_sources() == sources, 'classifier source drift after ordinary observation')
    cutover = dict(format='legacy_ack_committed_classification_v1',
        historical_commitment=retained_historical_commitment,current_sources=sources,
        classifier_insert=inserted,commit_response_returned=commit_response_returned,committed=committed)
    return _data.validate_committed_cutover(historical, retained_historical_commitment, cutover, sources)
