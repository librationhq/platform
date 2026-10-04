"""Fixture-only transport under the incumbent sender and authoritative store.

Supported API custody requires these exact bodies and actual owned connections.
Replacing code or connection objects defeats that custody; Python types are not
an OS sandbox. No provider, network, callback factory or alternate queue exists.
"""
from contextlib import contextmanager
from dataclasses import dataclass, fields
from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from packages.spine.activation.authority import (
    ActivationRefusal, FixtureDecisionV1, WitnessedTenantV1,
    require_notice_authority,
)
from packages.spine.tenancy import assert_session_tenant_native

_ENTRY_CODES = frozenset(('TRANSPORT_UNBOUND', 'GUARD_REQUIRED',
    'ENTRY_UNACKNOWLEDGED', 'ENTRY_REUSED', 'CONSENT_WITHHELD'))
_ACT_CODES = frozenset(('MISSING_BINDING', 'UNAUTHORIZED', 'STALE_SOURCE',
    'SCOPE_MISMATCH', 'REVOKED', 'FROZEN', 'CONTEXT_INVALID', 'MALFORMED_SOURCE',
    'REPLAY_MISMATCH', 'STALE_REVISION', 'EXPIRY_REQUIRED', 'EXPIRED'))


class EntryRefusal(Exception):
    def __init__(self, code):
        if type(code) is not str or code not in _ENTRY_CODES:
            raise ValueError('unknown entry refusal')
        self.code = code
        super().__init__(code)


def _domain(exc):
    diag = getattr(exc, 'diag', None)
    code = getattr(diag, 'message_detail', None)
    if (getattr(exc, 'sqlstate', None) == 'P0001'
            and getattr(diag, 'message_primary', None) == 'ACT1 refusal'
            and type(code) is str and code in _ACT_CODES):
        return code
    return None


def _execute(cur, sql, params=()):
    try:
        cur.execute(sql, params)
    except Exception as exc:
        code = _domain(exc)
        if code is not None:
            raise ActivationRefusal(code) from exc
        raise


def require_context(tenant_id, witnessed_tenant):
    if type(witnessed_tenant) is not WitnessedTenantV1:
        raise ActivationRefusal('CONTEXT_INVALID')
    witnessed_tenant.__post_init__()
    try:
        requested = UUID(tenant_id)
    except (ValueError, TypeError, AttributeError):
        raise ActivationRefusal('CONTEXT_INVALID') from None
    if requested != witnessed_tenant.tenant_id:
        raise ActivationRefusal('CONTEXT_INVALID')


def _idle(conn):
    if conn.autocommit is not True or conn.info.transaction_status != 0:
        raise ActivationRefusal('CONTEXT_INVALID')


def _principal(cur, tenant_id):
    # Inspect both principals. SET ROLE by an owner does not qualify a caller.
    cur.execute("SELECT current_database(),session_user,current_user,pg_backend_pid(),"
                "inet_server_addr()::text,inet_server_port(),r.rolsuper,r.rolbypassrls,"
                "EXISTS(SELECT 1 FROM pg_catalog.pg_namespace n WHERE "
                "n.nspname IN ('spine','activation') AND n.nspowner=r.oid),"
                "current_setting('transaction_isolation'),"
                "current_setting('app.tenant_id',true) "
                "FROM pg_catalog.pg_roles r WHERE r.rolname=session_user")
    row = cur.fetchone()
    if row is None or row[2] != 'spine_app' or any(row[6:9]) or row[9] != 'read committed':
        raise ActivationRefusal('CONTEXT_INVALID')
    previous = row[10]
    if previous not in (None, ''):
        try:
            matches = UUID(previous) == UUID(str(tenant_id))
        except (ValueError, TypeError, AttributeError):
            matches = False
        if not matches:
            raise ActivationRefusal('CONTEXT_INVALID')
    return row[:6]


def _local(cur, tenant_id):
    _principal(cur, tenant_id)
    cur.execute("SELECT set_config('app.tenant_id',%s,true)", (str(tenant_id),))
    assert_session_tenant_native(cur, str(tenant_id))


@contextmanager
def owned_phase(conn, tenant_id):
    """A short service transaction; never adopts/commits caller work."""
    _idle(conn)
    transaction = conn.transaction()
    transaction.__enter__()
    try:
        with conn.cursor() as cur:
            _local(cur, tenant_id)
            yield cur
    except BaseException as exc:
        try:
            transaction.__exit__(type(exc), exc, exc.__traceback__)
        except BaseException as cleanup:
            exc.add_note('ACT1 owned phase cleanup failed: ' + type(cleanup).__name__)
            exc.owned_phase_cleanup_error = cleanup
        code = _domain(exc)
        if code is not None:
            raise ActivationRefusal(code) from exc
        raise
    else:
        try:
            transaction.__exit__(None, None, None)
        except Exception as exc:
            code = _domain(exc)
            if code is not None:
                raise ActivationRefusal(code) from exc
            raise


def validate_pair(data_conn, guard_conn, tenant_id):
    if guard_conn is None:
        raise EntryRefusal('GUARD_REQUIRED')
    if data_conn is guard_conn:
        raise ActivationRefusal('CONTEXT_INVALID')
    _idle(data_conn)
    _idle(guard_conn)
    with data_conn.cursor() as cur:
        data = _principal(cur, tenant_id)
    with guard_conn.cursor() as cur:
        guard = _principal(cur, tenant_id)
    if data[3] == guard[3] or data[:3] != guard[:3] or data[4:] != guard[4:]:
        raise ActivationRefusal('CONTEXT_INVALID')
    # A same-user backend challenge proves visibility in this actual cluster.
    # Address/port equality alone does not establish that identity.
    challenge = 'act1-entry-' + uuid4().hex
    try:
        with guard_conn.cursor() as cur:
            cur.execute('BEGIN')
            _local(cur, tenant_id)
            cur.execute("SELECT set_config('application_name',%s,true)", (challenge,))
        with data_conn.cursor() as cur:
            cur.execute("SELECT EXISTS(SELECT 1 FROM pg_catalog.pg_stat_activity "
                        "WHERE pid=%s AND datname=current_database() AND usename=session_user "
                        "AND application_name=%s AND backend_type='client backend')", (guard[3], challenge))
            if cur.fetchone() != (True,):
                raise ActivationRefusal('CONTEXT_INVALID')
    except BaseException as exc:
        cleanup_guard(guard_conn, exc)
        raise
    else:
        guard_conn.rollback()


def begin_guard(guard_conn, witnessed_tenant, notice_id):
    _idle(guard_conn)
    try:
        with guard_conn.cursor() as cur:
            cur.execute('BEGIN')
            _local(cur, witnessed_tenant.tenant_id)
            return authority_for_notice(cur, witnessed_tenant, notice_id)
    except BaseException as exc:
        cleanup_guard(guard_conn, exc)
        raise


def cleanup_guard(guard_conn, original=None):
    """Retain original and cleanup failures separately; neither grants entry."""
    if original is not None and hasattr(original, 'guard_cleanup_error'):
        return
    try:
        if guard_conn.info.transaction_status != 0:
            guard_conn.rollback()
    except BaseException as cleanup:
        if original is None:
            raise
        original.add_note('ACT1 guard cleanup failed: ' + type(cleanup).__name__)
        original.guard_cleanup_error = cleanup


def authority_for_notice(cur, witnessed_tenant, notice_id):
    cur.execute('SELECT approval_id FROM spine.notices WHERE tenant_id=%s AND notice_id=%s',
                (witnessed_tenant.tenant_id, UUID(str(notice_id))))
    row = cur.fetchone()
    if row is None or row[0] is None:
        raise ActivationRefusal('SCOPE_MISMATCH')
    return require_notice_authority(cur, witnessed_tenant, UUID(str(notice_id)), row[0])


def _primitive_record(record):
    for item in fields(record):
        value = getattr(record, item.name)
        if item.name in ('bundle_digest',):
            if type(value) is not bytes or len(value) != 32:
                raise ValueError('32-byte commitment required')
        elif item.name == 'provenance_class':
            if type(value) is not str or value != 'fixture_declared':
                raise ValueError('fixture provenance required')
        elif item.name == 'entered_at':
            if (type(value) is not datetime or value.tzinfo is None
                    or value.utcoffset() != timezone.utc.utcoffset(value)):
                raise ValueError('aware UTC observation required')
        elif item.name.endswith('_id'):
            if type(value) is not UUID:
                raise ValueError('UUID object required')
        elif item.name in ('endpoint', 'body', 'client_ref'):
            if type(value) is not str:
                raise ValueError('exact string required')
        elif type(value) is not int or value < 0:
            raise ValueError('nonnegative integer required')


@dataclass(frozen=True, kw_only=True)
class NoticeOriginV1:
    tenant_id: UUID
    notice_id: UUID
    approval_id: UUID
    bundle_id: UUID
    authorize_act_id: UUID
    authority_revision: int
    source_epoch: int
    global_source_epoch: int
    bundle_digest: bytes
    provenance_class: Literal['fixture_declared']

    def __post_init__(self):
        _primitive_record(self)


_ORIGIN_COLUMNS = ('origin_notice_id,origin_approval_id,origin_bundle_id,'
    'origin_authorize_act_id,origin_authority_revision,origin_source_epoch,'
    'origin_global_source_epoch,origin_bundle_digest,origin_provenance_class')


def _origin(tenant_id, row):
    if row is None or len(row) != 9 or any(v is None for v in row):
        raise ActivationRefusal('MISSING_BINDING')
    return NoticeOriginV1(tenant_id=UUID(str(tenant_id)), notice_id=row[0],
        approval_id=row[1], bundle_id=row[2], authorize_act_id=row[3],
        authority_revision=row[4], source_epoch=row[5], global_source_epoch=row[6],
        bundle_digest=bytes(row[7]), provenance_class=row[8])


def outbox_origin(cur, tenant_id, outbox_id):
    cur.execute('SELECT ' + _ORIGIN_COLUMNS + ' FROM spine.outbox WHERE tenant_id=%s AND outbox_id=%s',
                (tenant_id, outbox_id))
    return _origin(tenant_id, cur.fetchone())


def delivery_origin(cur, tenant_id, delivery_id):
    cur.execute('SELECT ' + _ORIGIN_COLUMNS + ',origin_outbox_id FROM spine.delivery_projections '
                'WHERE tenant_id=%s AND delivery_id=%s', (tenant_id, delivery_id))
    row = cur.fetchone()
    if row is None or row[9] is None:
        raise ActivationRefusal('MISSING_BINDING')
    return _origin(tenant_id, row[:9]), row[9]


def match_origin(origin, decision):
    if type(origin) is not NoticeOriginV1 or type(decision) is not FixtureDecisionV1:
        raise ValueError('typed store origin and decision required')
    for field in fields(origin):
        if field.name == 'authority_revision':
            if decision.authority_revision < origin.authority_revision:
                raise ActivationRefusal('STALE_REVISION')
        elif getattr(origin, field.name) != getattr(decision, field.name):
            raise ActivationRefusal('STALE_SOURCE' if field.name in
                ('source_epoch', 'global_source_epoch', 'bundle_digest') else 'SCOPE_MISMATCH')


@dataclass(frozen=True, kw_only=True)
class LocalSmsCallV1:
    endpoint: str
    body: str
    client_ref: str
    tenant_id: UUID
    notice_id: UUID
    approval_id: UUID
    delivery_id: UUID
    outbox_id: UUID
    bundle_id: UUID
    authorize_act_id: UUID
    origin_authority_revision: int
    observed_authority_revision: int
    source_epoch: int
    global_source_epoch: int
    bundle_digest: bytes
    provenance_class: Literal['fixture_declared']
    entered_at: datetime

    def __post_init__(self):
        _primitive_record(self)


class NoticeEntryV1:
    __slots__ = ('_data', '_guard', '_witness', '_origin', '_delivery', '_outbox',
                 '_decision', '_state', '_endpoint', '_body')

    def __init__(self):
        raise TypeError('entry is constructed by the sender after durable preparation')

    @classmethod
    def _prepared(cls, *, data_conn, guard_conn, witnessed_tenant, origin,
                  delivery_id, outbox_id, decision):
        if cls is not NoticeEntryV1:
            raise TypeError('exact sender entry required')
        match_origin(origin, decision)
        if type(delivery_id) is not UUID or type(outbox_id) is not UUID:
            raise ValueError('UUID object required')
        item = object.__new__(cls)
        item._data, item._guard, item._witness = data_conn, guard_conn, witnessed_tenant
        item._origin, item._delivery, item._outbox = origin, delivery_id, outbox_id
        item._decision, item._state = decision, 'prepared'
        item._committed_identity()
        return item

    def _committed_identity(self):
        with owned_phase(self._data, self._origin.tenant_id) as cur:
            cur.execute('SELECT d.state,a.outbox_id,a.provenance_class,a.observed_authority_revision,d.preparation_transaction_id '
                        'FROM spine.delivery_projections d JOIN activation.notice_delivery_admissions a '
                        'ON (a.tenant_id,a.delivery_id)=(d.tenant_id,d.delivery_id) '
                        'WHERE d.tenant_id=%s AND d.delivery_id=%s',
                        (self._origin.tenant_id, self._delivery))
            row = cur.fetchone()
            if (row is None or row[0:3] != ('sending', self._outbox, 'fixture_declared')
                    or row[3] < self._origin.authority_revision or row[4] is None):
                raise EntryRefusal('ENTRY_UNACKNOWLEDGED')
            origin, outbox_id = delivery_origin(cur, self._origin.tenant_id, self._delivery)
            if origin != self._origin or outbox_id != self._outbox:
                raise ActivationRefusal('SCOPE_MISMATCH')
            if outbox_origin(cur, self._origin.tenant_id, self._outbox) != origin:
                raise ActivationRefusal('SCOPE_MISMATCH')
            from packages.spine.notify.send import _entry_domain
            endpoint, body = _entry_domain(cur, self._origin, self._delivery)
            if hasattr(self, '_endpoint'):
                if (endpoint, body) != (self._endpoint, self._body):
                    raise ActivationRefusal('SCOPE_MISMATCH')
            else:
                self._endpoint, self._body = endpoint, body

    def acknowledge_entry(self) -> None:
        if self._state != 'prepared':
            raise EntryRefusal('ENTRY_REUSED')
        try:
            if self._guard.info.transaction_status != 2:
                raise EntryRefusal('ENTRY_UNACKNOWLEDGED')
            self._committed_identity()
            # Fixed sender-owned domain refresh, not an injected callback.
            from packages.spine.notify.send import _entry_domain
            with self._guard.cursor() as cur:
                assert_session_tenant_native(cur, str(self._origin.tenant_id))
                if _entry_domain(cur, self._origin, self._delivery) != (self._endpoint, self._body):
                    raise ActivationRefusal('SCOPE_MISMATCH')
                decision = require_notice_authority(cur, self._witness,
                    self._origin.notice_id, self._origin.approval_id)
                match_origin(self._origin, decision)
            # Local entry orders while SHARE is held. Release must succeed before
            # the fixed inert body can append a fictional call or return a receipt.
            self._guard.rollback()
            self._decision, self._state = decision, 'acknowledged'
        except BaseException as exc:
            self._state = 'failed'
            cleanup_guard(self._guard, exc)
            raise


class LocalSmsReceiptV1:
    __slots__ = ('_calls',)
    wire = 'fake'

    def __init__(self):
        self._calls = []

    @property
    def calls(self):
        return tuple(self._calls)

    def send(self, *, endpoint: str, body: str, client_ref: str,
             entry: NoticeEntryV1) -> str:
        if (type(self) is not LocalSmsReceiptV1 or type(self._calls) is not list
                or type(entry) is not NoticeEntryV1
                or any(type(x) is not str for x in (endpoint, body, client_ref))):
            raise TypeError('exact local transport, sender entry and strings required')
        if (client_ref != str(entry._delivery)
                or (endpoint, body) != (entry._endpoint, entry._body)):
            raise ActivationRefusal('SCOPE_MISMATCH')
        NoticeEntryV1.acknowledge_entry(entry)
        if entry._state != 'acknowledged':
            raise EntryRefusal('ENTRY_UNACKNOWLEDGED')
        o, d = entry._origin, entry._decision
        self._calls.append(LocalSmsCallV1(endpoint=endpoint, body=body, client_ref=client_ref,
            tenant_id=o.tenant_id, notice_id=o.notice_id, approval_id=o.approval_id,
            delivery_id=entry._delivery, outbox_id=entry._outbox, bundle_id=o.bundle_id,
            authorize_act_id=o.authorize_act_id, origin_authority_revision=o.authority_revision,
            observed_authority_revision=d.authority_revision, source_epoch=o.source_epoch,
            global_source_epoch=o.global_source_epoch, bundle_digest=o.bundle_digest,
            provenance_class=o.provenance_class, entered_at=d.observed_at))
        return 'fixture:' + client_ref


def admit_transport(adapter, email_adapter=None):
    # No arbitrary wire/send property is read before rejecting ordinary injection.
    if type(adapter) is not LocalSmsReceiptV1 or email_adapter is not None:
        raise EntryRefusal('TRANSPORT_UNBOUND')
    return {'sms': 'fake'}
