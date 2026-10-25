"""6151 prospective actual current counterpart. ALL BEHAVIOR UNRUN.

Caller supplies separately retained historical bytes/context/commitment and
committed classifier observations. This driver supplies no installer, classifier,
fence, supervisor, persistence, runtime acceptance or native custody. It never
imports historical helpers and never ACKs, creates, renews or repairs a root.
Caller owns both distinct ordinary idle/autocommit connections. Writer is already
bound to this original tenant; observer starts unbound. Product owns rollback.
No close/reset/manual rollback/retry/fallback; uncertainty returns no witness.
"""
from datetime import datetime, timezone
import hashlib
from pathlib import Path
from packages.spine import paging_delivery as delivery, tenancy
from packages.spine.tests import legacy_ack_witness_data as data

WitnessRefused = data.WitnessRefused
_require = data._require


def _sources():
    _require(delivery.__name__ == 'packages.spine.paging_delivery' and
        tenancy.__name__ == 'packages.spine.tenancy', 'canonical current modules required')
    product = dict(data.CURRENT_PRODUCT_PROFILE)
    for label, module in (('delivery', delivery), ('tenancy', tenancy)):
        _require(hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest() == product[label],
            'exact current source required: ' + label)
    return dict(product=product,
        fixture=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        data=hashlib.sha256(Path(data.__file__).read_bytes()).hexdigest())


def _idle(conn):
    _require(conn.autocommit is True and int(conn.info.transaction_status) == 0,
        'caller-owned idle autocommit connection required; no outer transaction')


def _text_time(value):
    _require(isinstance(value, datetime) and value.tzinfo is not None and
        value.utcoffset() is not None, 'aware database timestamp required')
    return value.astimezone(timezone.utc).isoformat()


def _authority(conn, tenant):
    role = conn.execute("SELECT current_user,session_user,r.rolsuper,r.rolbypassrls,"
                        "current_setting('row_security'),spine.current_tenant() "
                        "FROM pg_roles r WHERE r.rolname=current_user").fetchone()
    if role is None or role[0] != 'spine_app' or role[2] or role[3] or role[4] != 'on':
        raise WitnessRefused('effective spine_app NOSUPERUSER NOBYPASSRLS with row_security=on required')
    actual = None if role[5] is None else str(role[5])
    if actual != tenant:
        raise WitnessRefused('tenant context mismatch; never overwrite an unrelated session')
    rels = conn.execute("SELECT c.relname,c.relrowsecurity,c.relforcerowsecurity,"
        "pg_has_role(current_user,c.relowner,'USAGE') FROM pg_class c "
        "JOIN pg_namespace n ON n.oid=c.relnamespace "
        "WHERE n.nspname='spine' AND c.relname=ANY(%s) ORDER BY c.relname",
        (list(data.RELATIONS),)).fetchall()
    if {r[0] for r in rels} != set(data.RELATIONS) or any(
            not r[1] or not r[2] or r[3] for r in rels):
        raise WitnessRefused('all seed/core relations must FORCE RLS and be nonowned by effective role')
    if conn.execute("SELECT pg_has_role(current_user,nspowner,'USAGE') "
                    "FROM pg_namespace WHERE nspname='spine'").fetchone() != (False,):
        raise WitnessRefused('ordinary service must not own/inherit ownership of spine schema')
    identity = conn.execute("SELECT current_database(),(SELECT oid::text FROM pg_database "
        "WHERE datname=current_database()),pg_postmaster_start_time(),"
        "current_setting('server_version_num'),pg_backend_pid(),"
        "(SELECT backend_start FROM pg_stat_activity WHERE pid=pg_backend_pid())").fetchone()
    return dict(current_user=role[0],session_user=role[1],rolsuper=role[2],
                rolbypassrls=role[3],row_security=role[4],tenant=actual,
                relations=[dict(name=r[0],rls=r[1],force_rls=r[2],owns=r[3]) for r in rels],
                database=dict(name=identity[0],oid=identity[1],
                    postmaster_started_at=_text_time(identity[2]),server_version_num=identity[3]),
                backend=dict(pid=identity[4],started_at=_text_time(identity[5])),schema_owned=False)


def _snapshot(conn, seed):
    authority = _authority(conn, seed['tenant'])
    # Closed table/predicate constants only, never an input SQL identifier.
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
    rows, row_xmins = {}, {}
    for table,predicate,args in selections:
        fetched = conn.execute('SELECT to_jsonb(x),x.xmin::text FROM spine.'+table+
            ' x WHERE '+predicate+' ORDER BY to_jsonb(x)::text',args).fetchall()
        rows[table] = [r[0] for r in fetched]
        row_xmins[table] = [r[1] for r in fetched]
    ledger = [r[0] for r in conn.execute('SELECT to_jsonb(x) FROM spine.schema_migrations x ORDER BY version').fetchall()]
    selected = conn.execute("SELECT value,version FROM spine.send_policy "
        "WHERE policy_key='oncall_page_ack' ORDER BY version DESC LIMIT 1").fetchone()
    page_staging = [dict(row=row,xmin=xmin) for row,xmin in conn.execute(
        "SELECT to_jsonb(x),x.xmin::text FROM spine.event_staging x "
        "WHERE tenant_id=%s AND (payload->>'page_id'=%s OR payload->>'subject_id'=%s) "
        "ORDER BY staging_id", (seed['tenant'],seed['page'],seed['subject'])).fetchall()]
    wall = conn.execute('SELECT clock_timestamp()').fetchone()[0]
    return dict(authority=authority,rows=rows,row_xmins=row_xmins,ledger=ledger,
                selected_policy=dict(value=selected[0],version=selected[1]),
                observed_at=_text_time(wall),page_staging=page_staging,
                current_source_profile=_sources())



def _observe(conn, seed, sources):
    _idle(conn)
    _require(conn.execute('SELECT spine.current_tenant()').fetchone() == (None,),
        'observer must start without tenant context')
    _require(_sources() == sources, 'current source drift before observation')
    with conn.transaction():
        conn.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
        conn.execute("SELECT set_config('TimeZone','UTC',true)")
        conn.execute("SELECT set_config('app.tenant_id',%s,true)", (seed['tenant'],))
        snapshot = _snapshot(conn, seed)
    # Only successful context exit establishes the read COMMIT response.
    snapshot['read_commit_returned'] = True
    _idle(conn)
    return snapshot


def _connections(writer, observer, seed, historical):
    _require(writer is not observer, 'separate caller-owned connections required')
    _idle(writer)
    _idle(observer)
    _require(writer.execute("SELECT current_setting('transaction_isolation')").fetchone()
        == ('read committed',), 'current writer requires READ COMMITTED')
    w, o = _authority(writer, seed['tenant']), _authority(observer, None)
    _require(w['database'] == o['database'] ==
        historical['after_refusal']['authority']['database'] and
        w['backend'] != o['backend'], 'distinct ordinary backends on original database required')
    # Observer context is checked again before each local-scoped read. Writer
    # context is never set here or hidden behind an unrelated local override.
    return w, o


def make_current_legacy_ack_witness(writer, observer, historical_bytes,
        expected_historical_source_context, retained_historical_commitment,
        committed_cutover_observations):
    """One exact actual current attempt, after full inert and actual prechecks."""
    historical = data.validate_historical_legacy_ack_data(historical_bytes,
        expected_historical_source_context, retained_historical_commitment)
    sources = _sources()
    cutover = data.validate_committed_cutover(historical,
        retained_historical_commitment, committed_cutover_observations, sources)
    seed = historical['original']['seed']
    writer_authority, observer_authority = _connections(writer, observer, seed, historical)
    before = _observe(observer, seed, sources)
    data.validate_current_snapshot(historical, before, sources)
    _require(before['authority']['backend'] == observer_authority['backend'] and
        before['authority']['backend'] != writer_authority['backend'],
        'same separate ordinary observer backend required')
    _require(data._same_json(data._companion(before, seed), cutover['classifier_insert']),
        'committed companion row/version required')
    _require(data._time(before['observed_at']) >= data._time(cutover['committed']['observed_at']),
        'current pre-read precedes committed classification observation')
    _require(_sources() == sources, 'source drift before current preparation')
    _idle(writer)
    # Original explicit pair only; deliberately omit at. No current ACK call.
    call = dict(tenant_id=seed['tenant'], page_id=seed['page'],
        backup_ref=seed['backup'], retention_clock_id=seed['clock'])
    try:
        delivery.prepare_delivery(writer, **call)
    except delivery.Unconfigured as exc:
        cause = exc.__cause__
        _require(type(exc) is delivery.Unconfigured and
            str(exc) == data.CURRENT_REFUSAL['message'] and
            isinstance(cause, delivery.DatabaseError) and
            getattr(cause, 'sqlstate', None) == '23514' and
            getattr(getattr(cause, 'diag', None), 'constraint_name', None) ==
                'paging_ack_unconfigured',
            'different current refusal cannot satisfy classification obligation')
    else:
        raise WitnessRefused('current preparation unexpectedly returned; preserve state, do not retry')
    # The product transaction context must have completed its own rollback.
    _idle(writer)
    _require(_sources() == sources, 'source drift after current preparation')
    after = _observe(observer, seed, sources)
    _require(_authority(writer, seed['tenant']) == writer_authority,
        'writer authority/context changed after current refusal')
    _require(_sources() == sources, 'source drift after current observation')
    evidence = dict(format='current_legacy_ack_witness_v1',
        historical_commitment=retained_historical_commitment,
        historical_source_context=expected_historical_source_context,
        original_identities=seed['created_ids'], current_sources=sources,
        cutover_observations=cutover, before=before, prepare_call=call,
        refusal=dict(data.CURRENT_REFUSAL), after=after,
        authenticated_process_evidence=False, qualification=None)
    return data.validate_current_legacy_ack_data(historical_bytes,
        expected_historical_source_context, retained_historical_commitment, cutover, evidence)
