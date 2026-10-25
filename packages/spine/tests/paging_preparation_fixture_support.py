"""6219 neutral current-preparation fixture support. ALL UNRUN.

No TestCase, connection/process ownership, import-time configuration, historical
builder, caller clock authority or installation fallback lives in this module.
The caller retains every connection and its existing closure/custody boundary.
"""
from contextlib import contextmanager
from datetime import datetime

import psycopg
from packages.spine import paging_delivery as delivery
from packages.spine.paging import sweep_pages

POLICY = 'fictional/paging-delivery/birth-24h/v1'
REGISTRATION = 'ed4c1104e778a035449103e78478cf8049c9bfffb2a989061af31212730d5757'
_SETTINGS_COLUMNS = ('tenant_id::text,revision,enabled,backup_ref,policy_ref,'
    'policy_revision,retention_seconds,registration_sha256')


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def idle(conn):
    require(isinstance(conn, psycopg.Connection) and not conn.closed and
        conn.autocommit is True and int(conn.info.transaction_status) == 0 and
        conn.row_factory is psycopg.rows.tuple_row,
        'explicit live idle autocommit tuple-row connection required')


def installer_resources(ordinary, installer, *, tenant):
    """Read actual identities before writes; not a role/capsule qualification."""
    require(installer is not None and installer is not ordinary,
        'distinct explicit current installer required')
    idle(ordinary)
    require(ordinary.execute("SELECT current_setting('app.tenant_id',true)").fetchone() == (str(tenant),),
        'ordinary resource must already be bound to the actual fixture tenant')
    observations = []
    for conn in (ordinary, installer):
        idle(conn)
        row = conn.execute('SELECT current_database(),d.oid,inet_server_addr()::text,'
            'inet_server_port(),pg_postmaster_start_time(),pg_backend_pid(),'
            "current_user=pg_get_userbyid((SELECT relowner FROM pg_class WHERE "
            "oid='spine.paging_preparation_settings'::regclass)) "
            'FROM pg_database d WHERE d.datname=current_database()').fetchone()
        require(type(row) is tuple and len(row) == 7 and type(row[0]) is str and
            type(row[1]) is int and row[1] > 0 and isinstance(row[4], datetime) and
            row[4].tzinfo is not None and type(row[5]) is int and row[5] > 0 and
            type(row[6]) is bool, 'actual current database/backend/installer identity required')
        observations.append(row)
    ordinary_row, installer_row = observations
    require(ordinary_row[:5] == installer_row[:5] and
        ordinary_row[5] != installer_row[5], 'distinct same-database actual backends required')
    require(ordinary_row[6] is False and installer_row[6] is True,
        'ordinary runtime and actual settings table installer must remain separate')
    for conn, other in ((ordinary, installer_row), (installer, ordinary_row)):
        require(conn.execute('SELECT datid FROM pg_stat_activity WHERE pid=%s',
            (other[5],)).fetchall() == [(other[1],)],
            'both actual backends must observe the same database peer')
        idle(conn)
    return tuple(observations)


@contextmanager
def installer_tenant(installer, tenant):
    """Own one local transaction, never the borrowed connection or its session."""
    idle(installer)
    before = installer.execute("SELECT nullif(current_setting('app.tenant_id',true),'')").fetchone()
    require(type(before) is tuple and len(before) == 1, 'actual installer tenant context required')
    with installer.transaction():
        installer.execute("SELECT set_config('app.tenant_id',%s,true)", (tenant,))
        yield installer
    idle(installer)
    require(installer.execute("SELECT nullif(current_setting('app.tenant_id',true),'')").fetchone() == before,
        'transaction-local installation must preserve caller session tenant')


def expected_settings(tenant, revision, backup, enabled):
    return (str(tenant), revision, enabled, backup, POLICY, 1, 86400, REGISTRATION)


def settings_rows(conn, tenant):
    return conn.execute('SELECT '+_SETTINGS_COLUMNS+' FROM spine.paging_preparation_settings '
        'WHERE tenant_id=%s ORDER BY revision', (tenant,)).fetchall()


def install_settings(installer, *, tenant, revision, backup, enabled):
    """Exactly the explicit INSERT: duplicates/conflicts propagate, no repair."""
    with installer_tenant(installer, tenant):
        installer.execute('INSERT INTO spine.paging_preparation_settings '
            '(tenant_id,revision,enabled,backup_ref,policy_ref,policy_revision,'
            'retention_seconds,registration_sha256) VALUES(%s,%s,%s,%s,%s,1,86400,%s)',
            (tenant, revision, enabled, backup, POLICY, REGISTRATION))
        rows = installer.execute('SELECT '+_SETTINGS_COLUMNS+
            ' FROM spine.paging_preparation_settings WHERE tenant_id=%s AND revision=%s',
            (tenant, revision)).fetchall()
        require(rows == [expected_settings(tenant, revision, backup, enabled)],
            'actual installed complete settings differ from explicit inputs')


def current_settings_once(fixture, installer):
    """One insertion per own tenant; a marker never substitutes for DB values."""
    resources = installer_resources(fixture.conn, installer, tenant=fixture.tenant)
    binding = expected_settings(fixture.tenant, 1, fixture.backup, True)
    marker = getattr(fixture, '_current_settings_binding', None)
    require(marker is None or marker == binding, 'current settings tenant/input binding changed')
    with installer_tenant(installer, fixture.tenant):
        before = settings_rows(installer, fixture.tenant)
    if marker is None:
        require(before == [], 'current settings already exist without this fixture acquisition')
        install_settings(installer, tenant=fixture.tenant, revision=1,
            backup=fixture.backup, enabled=True)
        fixture._current_settings_binding = binding
    with installer_tenant(installer, fixture.tenant):
        require(settings_rows(installer, fixture.tenant) == [binding],
            'actual current tenant/revision/complete settings changed')
    require(settings_rows(fixture.conn, fixture.tenant) == [binding],
        'ordinary current settings observation differs')
    require(installer_resources(fixture.conn, installer, tenant=fixture.tenant) == resources,
        'current installer/runtime resources changed across settings work')


def produce_page(fixture, kind):
    """Only dispatch existing governed producers and observe their actual page."""
    if kind == 'escalation_task':
        _, root = fixture._ordinary()
    elif kind == 'fold_quarantine':
        root, _ = fixture._quarantine()
    elif kind == 'restore_reach_high_need':
        _, _, root = fixture._high_need('channel_failed')
    elif kind == 'emergency_handoff':
        _, card = fixture._web(rendered=False)
        root = fixture._discover(card)
        fixture._handoff_sweep()
    else:
        raise AssertionError('closed fixture subject')
    sweep_pages(fixture.conn, tenant_id=fixture.tenant,
        window_at=lambda _: 'business_hours' if kind == 'restore_reach_high_need' else 'after_hours')
    row = fixture.conn.execute('SELECT page_id,sent_at,ack_deadline FROM spine.pages '
        'WHERE tenant_id=%s AND subject_kind=%s AND subject_id=%s',
        (fixture.tenant, kind, root)).fetchone()
    fixture.assertIsNotNone(row, 'actual performer must create page')
    fixture.page, fixture.original_sent_at, fixture.deadline = str(row[0]), row[1], row[2]
    fixture.at = fixture.original_sent_at
    fixture.kind, fixture.root = kind, str(root)


def observe_current_birth(fixture, *, prepared, original=None):
    """Read actual joined product values; never fabricate a clock/flow/policy."""
    idle(fixture.conn)
    with fixture.conn.cursor(row_factory=psycopg.rows.dict_row) as cur:
        cur.execute('SELECT p.tenant_id::text AS tenant,p.page_id AS page,p.sent_at,p.ack_deadline,'
            'c.contract,c.historical_prepared,'
            'c.birth_origin,c.policy_ref,c.policy_revision,c.retention_seconds,'
            'c.registration_sha256,c.birth_settings_revision,c.backup_settings_revision,'
            'c.backup_ref AS companion_backup,c.retention_clock_id AS companion_clock,'
            'c.issued_xid::text AS companion_issued_xid,'
            'f.page_id AS flow_page,f.retention_clock_id AS flow_clock,f.backup_ref,'
            'f.primary_ref,f.ack_seconds,f.ack_policy_version,f.original_deadline,'
            'f.last_observed_at,f.retention_expires_at,f.prepared_at,'
            'k.clock_id,k.subject_ref,k.data_class,k.policy_ref AS clock_policy,'
            'k.state AS clock_state,k.expires_at,k.paging_issued_xid::text AS clock_issued_xid,'
            'k.paging_issued_page_id,'
            'least(f.retention_expires_at,k.expires_at) AS effective_expiry,'
            'f.root_binding_sha256=spine.paging_ack_binding(p) AS root_binding_matches,'
            'spine.paging_prepare_rule(c) AS issued_expiry,'
            "(SELECT (value->>'minutes')::integer*60 FROM spine.send_policy "
            "WHERE policy_key='oncall_page_ack' AND version=f.ack_policy_version) AS policy_seconds,"
            "(SELECT version FROM spine.send_policy WHERE policy_key='oncall_page_ack' "
            'AND version=f.ack_policy_version) AS policy_version '
            'FROM spine.pages p JOIN spine.page_ack_contracts c USING(tenant_id,page_id) '
            'LEFT JOIN spine.paging_deliveries f USING(tenant_id,page_id) '
            'LEFT JOIN spine.retention_clocks k ON k.tenant_id=c.tenant_id '
            'AND k.clock_id=c.retention_clock_id WHERE p.tenant_id=%s AND p.page_id=%s',
            (fixture.tenant, fixture.page))
        rows = cur.fetchall()
    require(len(rows) == 1 and type(rows[0]) is dict, 'one actual joined birth observation required')
    row = rows[0]
    require(row['tenant'] == str(fixture.tenant) and str(row['page']) == fixture.page,
        'actual joined observation must match this fixture tenant and page')
    original = (fixture.original_sent_at, fixture.deadline) if original is None else original
    require((row['sent_at'], row['ack_deadline']) == original,
        'original page event timestamps changed during preparation')
    require(row['contract'] == 'joined-v1' and row['historical_prepared'] is False and
        isinstance(row['birth_origin'], datetime) and row['birth_origin'].tzinfo is not None and
        (row['policy_ref'], row['policy_revision'], row['retention_seconds'],
         row['registration_sha256']) == (POLICY, 1, 86400, REGISTRATION) and
        type(row['birth_settings_revision']) is int and row['birth_settings_revision'] > 0,
        'actual current birth must retain its server-selected settings policy')
    if not prepared:
        require(all(row[k] is None for k in ('flow_page','flow_clock','clock_id',
            'companion_backup','companion_clock','companion_issued_xid','backup_settings_revision')),
            'unprepared current birth must have no clock/flow/pair')
        require(fixture.conn.execute('SELECT count(*) FROM spine.retention_clocks '
            'WHERE tenant_id=%s AND subject_ref=%s',
            (fixture.tenant, 'page:'+fixture.page)).fetchone() == (0,),
            'unprepared current birth must not invent an unbound clock')
        return dict(row)
    require(row['flow_page'] is not None and row['clock_id'] is not None and
        row['clock_id'] == row['flow_clock'] == row['companion_clock'] and
        row['backup_ref'] == row['companion_backup'] and row['backup_ref'] != row['primary_ref'] and
        type(row['backup_settings_revision']) is int and row['backup_settings_revision'] > 0 and
        type(row['ack_seconds']) is int and row['ack_seconds'] > 0 and
        row['ack_seconds'] == row['policy_seconds'] and
        row['ack_policy_version'] == row['policy_version'] and
        row['original_deadline'] == row['ack_deadline'] and row['root_binding_matches'] is True,
        'actual flow must retain exact root/clock/backup/frozen ACK policy joins')
    require(row['companion_issued_xid'] is not None and
        row['companion_issued_xid'] == row['clock_issued_xid'] and
        str(row['paging_issued_page_id']) == fixture.page and
        row['subject_ref'] == 'page:'+fixture.page and row['data_class'] == 'delivery_notice' and
        row['clock_policy'] == row['policy_ref'] and row['clock_state'] == 'running' and
        row['retention_expires_at'] == row['issued_expiry'] and
        row['expires_at'] <= row['retention_expires_at'] and
        row['effective_expiry'] == row['expires_at'] and
        isinstance(row['last_observed_at'], datetime) and row['last_observed_at'].tzinfo is not None and
        row['prepared_at'] <= row['last_observed_at'] < row['effective_expiry'],
        'actual first preparation must have the issued companion/clock/flow relationship')
    return dict(row)


def first_preparation(fixture):
    # The configured fixture also explicitly replays this real configured API.
    # Snapshot actual root times before it; manual caller-created pages need not
    # have gone through produce_page. This read creates no clock or flow.
    original = fixture.conn.execute('SELECT sent_at,ack_deadline FROM spine.pages '
        'WHERE tenant_id=%s AND page_id=%s',(fixture.tenant,fixture.page)).fetchone()
    result = delivery.prepare_configured_delivery(fixture.conn,
        tenant_id=fixture.tenant, page_id=fixture.page)
    require(type(original) is tuple and len(original) == 2, 'actual original root timestamps required')
    observed = observe_current_birth(fixture, prepared=True, original=original)
    return result, observed


def clock_companion(conn, *, tenant, page, clock):
    result = {}
    for table, column, identity in (('retention_clocks','clock_id',clock),
        ('page_ack_contracts','page_id',page)):
        rows = conn.execute('SELECT to_jsonb(x),x.xmin::text FROM spine.'+table+
            ' x WHERE tenant_id=%s AND '+column+'=%s', (tenant, identity)).fetchall()
        require(len(rows) == 1 and len(rows[0]) == 2 and type(rows[0][0]) is dict,
            'one actual issued clock/companion row and xmin required')
        result[table] = dict(row=rows[0][0], xmin=rows[0][1])
    return result
