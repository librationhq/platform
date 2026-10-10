"""Typed operations for the ACT1 fixture declaration store.

SQL owns source serialization, commitments, readiness, transitions and history.
A FixtureDecisionV1 describes synthetic mechanics and never permits a real
provider call. This module adds no send path, credential issuer or retry engine.
Owned mutations require an IDLE, autocommit connection in READ COMMITTED.
Readers use their caller's cursor and retain guards only for its transaction.
"""
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from hmac import compare_digest
from struct import pack
from typing import Any, Literal, Protocol
from uuid import UUID

from packages.spine.tenancy import assert_session_tenant

RefusalCodeV1 = Literal[
    'MISSING_BINDING', 'UNAUTHORIZED', 'STALE_SOURCE', 'SCOPE_MISMATCH',
    'REVOKED', 'FROZEN', 'CONTEXT_INVALID', 'MALFORMED_SOURCE',
    'REPLAY_MISMATCH', 'STALE_REVISION', 'EXPIRY_REQUIRED', 'EXPIRED',
]
ActKindV1 = Literal['ratify', 'authorize', 'revoke']
_REFUSALS = frozenset((
    'MISSING_BINDING', 'UNAUTHORIZED', 'STALE_SOURCE', 'SCOPE_MISMATCH',
    'REVOKED', 'FROZEN', 'CONTEXT_INVALID', 'MALFORMED_SOURCE',
    'REPLAY_MISMATCH', 'STALE_REVISION', 'EXPIRY_REQUIRED', 'EXPIRED',
))


class Cursor(Protocol):
    def execute(self, query: str, params: tuple[Any, ...] = ()) -> Any: ...
    def fetchone(self) -> tuple[Any, ...] | None: ...


class Connection(Protocol):
    autocommit: bool
    info: Any
    def cursor(self) -> Any: ...
    def transaction(self) -> Any: ...


class ActivationRefusal(Exception):
    """A closed domain refusal, without a raw source or database payload."""
    code: RefusalCodeV1

    def __init__(self, code: RefusalCodeV1):
        if type(code) is not str or code not in _REFUSALS:
            raise ValueError('unknown activation refusal')
        self.code = code
        super().__init__(code)


def _uuid(value: UUID) -> None:
    if type(value) is not UUID:
        raise ValueError('UUID object required')


def _optional_uuid(value: UUID | None) -> None:
    if value is not None:
        _uuid(value)


def _counter(value: int) -> None:
    if type(value) is not int or value < 0:
        raise ValueError('nonnegative integer required')


def _digest(value: bytes) -> None:
    if type(value) is not bytes or len(value) != 32:
        raise ValueError('32-byte commitment required')


def _time(value: datetime) -> None:
    if type(value) is not datetime or value.tzinfo is None or value.utcoffset() != timezone.utc.utcoffset(value):
        raise ValueError('timezone-aware UTC datetime required')


@dataclass(frozen=True, kw_only=True)
class CallerContextV1:
    tenant_id: UUID
    operator_id: UUID

    def __post_init__(self) -> None:
        _uuid(self.tenant_id)
        _uuid(self.operator_id)


@dataclass(frozen=True, kw_only=True)
class WitnessedTenantV1:
    tenant_id: UUID

    def __post_init__(self) -> None:
        _uuid(self.tenant_id)


@dataclass(frozen=True, kw_only=True)
class BundleRequestV1:
    tenant_id: UUID
    bundle_id: UUID
    notice_id: UUID
    approval_id: UUID
    actor_operator_id: UUID
    supersedes_bundle_id: UUID | None = None

    def __post_init__(self) -> None:
        for value in (self.tenant_id, self.bundle_id, self.notice_id,
                      self.approval_id, self.actor_operator_id):
            _uuid(value)
        _optional_uuid(self.supersedes_bundle_id)
        if self.supersedes_bundle_id == self.bundle_id:
            raise ValueError('a bundle cannot supersede itself')


@dataclass(frozen=True, kw_only=True)
class ActRequestV1:
    tenant_id: UUID
    request_id: UUID
    act_id: UUID
    bundle_id: UUID
    act_kind: ActKindV1
    actor_operator_id: UUID
    expected_revision: int
    prior_act_id: UUID | None = None

    def __post_init__(self) -> None:
        for value in (self.tenant_id, self.request_id, self.act_id,
                      self.bundle_id, self.actor_operator_id):
            _uuid(value)
        _counter(self.expected_revision)
        if type(self.act_kind) is not str or self.act_kind not in ('ratify', 'authorize', 'revoke'):
            raise ValueError('closed act kind required')
        _optional_uuid(self.prior_act_id)
        if (self.act_kind == 'ratify') != (self.prior_act_id is None):
            raise ValueError('ratify has no prior; authorize and revoke require a prior')
        if self.prior_act_id == self.act_id:
            raise ValueError('an act cannot be its own prior')


@dataclass(frozen=True, kw_only=True)
class BundleReceiptV1:
    tenant_id: UUID
    bundle_id: UUID
    bundle_digest: bytes
    source_epoch: int
    global_source_epoch: int
    recorded_at: datetime

    def __post_init__(self) -> None:
        _uuid(self.tenant_id)
        _uuid(self.bundle_id)
        _digest(self.bundle_digest)
        _counter(self.source_epoch)
        _counter(self.global_source_epoch)
        _time(self.recorded_at)


@dataclass(frozen=True, kw_only=True)
class ActReceiptV1:
    tenant_id: UUID
    act_id: UUID
    request_id: UUID
    bundle_id: UUID
    revision: int
    act_digest: bytes
    recorded_at: datetime

    def __post_init__(self) -> None:
        for value in (self.tenant_id, self.act_id, self.request_id, self.bundle_id):
            _uuid(value)
        _counter(self.revision)
        if self.revision == 0:
            raise ValueError('act revision must be positive')
        _digest(self.act_digest)
        _time(self.recorded_at)


@dataclass(frozen=True, kw_only=True)
class FixtureDecisionV1:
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
    observed_at: datetime

    def __post_init__(self) -> None:
        for value in (self.tenant_id, self.notice_id, self.approval_id,
                      self.bundle_id, self.authorize_act_id):
            _uuid(value)
        for value in (self.authority_revision, self.source_epoch, self.global_source_epoch):
            _counter(value)
        _digest(self.bundle_digest)
        if type(self.provenance_class) is not str or self.provenance_class != 'fixture_declared':
            raise ValueError('fixture provenance required')
        _time(self.observed_at)


def build_bundle_request(*, context: CallerContextV1, bundle_id: UUID,
                         notice_id: UUID, approval_id: UUID,
                         supersedes_bundle_id: UUID | None = None) -> BundleRequestV1:
    """Build an ephemeral proposal, without SQL or a declaration of authority."""
    if type(context) is not CallerContextV1:
        raise ValueError('CallerContextV1 required')
    context.__post_init__()
    return BundleRequestV1(tenant_id=context.tenant_id, bundle_id=bundle_id,
        notice_id=notice_id, approval_id=approval_id,
        actor_operator_id=context.operator_id, supersedes_bundle_id=supersedes_bundle_id)


def _context_matches(context: CallerContextV1, request: BundleRequestV1 | ActRequestV1) -> None:
    if type(context) is not CallerContextV1:
        raise ValueError('CallerContextV1 required')
    context.__post_init__()
    request.__post_init__()
    if (request.tenant_id != context.tenant_id or
            request.actor_operator_id != context.operator_id):
        raise ActivationRefusal('CONTEXT_INVALID')


def _owned_connection(conn: Connection) -> None:
    # No caller transaction is committed, rolled back or adopted by this service.
    # Native connection/driver failures remain their original exceptions.
    if conn.autocommit is not True or conn.info.transaction_status != 0:
        raise ActivationRefusal('CONTEXT_INVALID')


def _domain_code(exc: Exception) -> RefusalCodeV1 | None:
    diag = getattr(exc, 'diag', None)
    detail = getattr(diag, 'message_detail', None)
    if (getattr(exc, 'sqlstate', None) == 'P0001'
            and getattr(diag, 'message_primary', None) == 'ACT1 refusal'
            and type(detail) is str and detail in _REFUSALS):
        return detail
    return None


def _execute(cur: Cursor, sql: str, params: tuple[Any, ...] = ()) -> None:
    try:
        cur.execute(sql, params)
    except Exception as exc:
        # Only the closed domain detail maps. Native ACL/constraint/40P01 and
        # connection failures preserve their original classes and diagnostics.
        code = _domain_code(exc)
        if code is not None:
            raise ActivationRefusal(code) from exc
        raise


@contextmanager
def _transaction(conn: Connection):
    try:
        with conn.transaction():
            yield
    except Exception as exc:
        # Deferred chain refusals can arise at commit. The native manager has
        # already rolled back before the finite domain translation here.
        code = _domain_code(exc)
        if code is not None:
            raise ActivationRefusal(code) from exc
        raise


def _session(cur: Cursor, tenant_id: UUID) -> None:
    # The tenant half is the one guard's (test_tenancy_guard: no private copy
    # of the law), read FIRST so a malformed app.tenant_id still raises its
    # native error ahead of any refusal, as the single statement did. The
    # guard's refusal is CONTEXT_INVALID, as before; a failure of its own read
    # re-raises the native error it wraps, as _execute preserved it.
    # ponytail: no _domain_code mapping on that path; `SELECT
    # spine.current_tenant()` cannot raise an ACT1 refusal. Map it if it can.
    try:
        assert_session_tenant(cur, tenant_id)
    except ValueError as exc:
        if exc.__cause__ is not None:
            raise exc.__cause__
        raise ActivationRefusal('CONTEXT_INVALID') from exc
    _execute(cur, "SELECT current_user, current_setting('transaction_isolation')")
    if cur.fetchone() != ('spine_activation_registrar', 'read committed'):
        raise ActivationRefusal('CONTEXT_INVALID')


def _lock_store(cur: Cursor, tenant_id: UUID, *, revoke: bool) -> None:
    # Same order as the direct INSERT triggers. Revoke deliberately skips global.
    if not revoke:
        _execute(cur, 'SELECT epoch FROM activation.global_source_epoch '
                     'WHERE singleton=1 FOR SHARE')
        if cur.fetchone() is None:
            raise ActivationRefusal('MISSING_BINDING')
    _execute(cur, 'SELECT tenant_id FROM spine.tenants WHERE tenant_id=%s FOR UPDATE', (tenant_id,))
    if cur.fetchone() is None:
        raise ActivationRefusal('MISSING_BINDING')
    _execute(cur, 'SELECT tenant_id FROM activation.campus_control '
                 'WHERE tenant_id=%s FOR UPDATE', (tenant_id,))
    if cur.fetchone() is None:
        raise ActivationRefusal('MISSING_BINDING')


def _database_bytes(value: Any) -> bytes:
    if type(value) is not bytes and type(value) is not memoryview:
        raise ValueError('database bytea result required')
    result = bytes(value)
    _digest(result)
    return result


def _database_time(value: Any) -> datetime:
    if type(value) is not datetime or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError('database timestamptz result required')
    return value.astimezone(timezone.utc)


def _act_receipt(row: tuple[Any, ...]) -> ActReceiptV1:
    if row is None or len(row) != 7:
        raise ValueError('malformed act receipt result')
    return ActReceiptV1(tenant_id=row[0], act_id=row[1], request_id=row[2],
        bundle_id=row[3], revision=row[4], act_digest=_database_bytes(row[5]),
        recorded_at=_database_time(row[6]))


def _request_digest(request: ActRequestV1) -> bytes:
    """Independent request encoding only; SQL source JSON is never rebuilt here."""
    if not 0 <= request.expected_revision < 2**64:
        raise ValueError('request revision exceeds canonical u64')
    prior = b'\x00' if request.prior_act_id is None else b'\x01' + request.prior_act_id.bytes
    fields = (request.tenant_id.bytes, request.request_id.bytes, request.act_id.bytes,
        request.bundle_id.bytes, request.act_kind.encode('utf8'),
        request.actor_operator_id.bytes, prior, pack('>Q', request.expected_revision))
    return sha256(b'ACT1/request/v1\n' + b''.join(pack('>I', len(value)) + value for value in fields)).digest()


def record_fixture_bundle(conn: Connection, registrar_context: CallerContextV1,
                          request: BundleRequestV1) -> BundleReceiptV1:
    """Own one atomic fictional bundle insertion. No implicit role or context set."""
    if type(request) is not BundleRequestV1:
        raise ValueError('BundleRequestV1 required')
    _context_matches(registrar_context, request)
    _owned_connection(conn)
    # The native transaction manager handles commit errors and full rollback;
    # no catch-and-continue, automatic retry, or context modification occurs.
    with _transaction(conn):
        with conn.cursor() as cur:
            _session(cur, registrar_context.tenant_id)
            _lock_store(cur, request.tenant_id, revoke=False)
            _execute(cur, 'INSERT INTO activation.notice_bundles '
                '(tenant_id,bundle_id,notice_id,approval_id,actor_operator_id,supersedes_bundle_id) '
                'VALUES (%s,%s,%s,%s,%s,%s) RETURNING tenant_id,bundle_id,bundle_digest,'
                'source_epoch,global_source_epoch,recorded_at',
                (request.tenant_id, request.bundle_id, request.notice_id, request.approval_id,
                 request.actor_operator_id, request.supersedes_bundle_id))
            row = cur.fetchone()
            if row is None or len(row) != 6:
                raise ValueError('malformed bundle receipt result')
            receipt = BundleReceiptV1(tenant_id=row[0], bundle_id=row[1],
                bundle_digest=_database_bytes(row[2]), source_epoch=row[3],
                global_source_epoch=row[4], recorded_at=_database_time(row[5]))
    return receipt


def apply_fixture_act(conn: Connection, registrar_context: CallerContextV1,
                      request: ActRequestV1) -> ActReceiptV1:
    """Own one append, or return the exact committed request without mutation."""
    if type(request) is not ActRequestV1:
        raise ValueError('ActRequestV1 required')
    _context_matches(registrar_context, request)
    requested_digest = _request_digest(request)
    _owned_connection(conn)
    with _transaction(conn):
        with conn.cursor() as cur:
            _session(cur, registrar_context.tenant_id)
            _lock_store(cur, request.tenant_id, revoke=request.act_kind == 'revoke')
            _execute(cur, 'SELECT tenant_id,act_id,request_id,bundle_id,revision,act_digest,'
                'recorded_at,request_digest FROM activation.notice_acts '
                'WHERE tenant_id=%s AND request_id=%s', (request.tenant_id, request.request_id))
            existing = cur.fetchone()
            if existing is not None:
                if len(existing) != 8:
                    raise ValueError('malformed request replay result')
                if not compare_digest(_database_bytes(existing[7]), requested_digest):
                    raise ActivationRefusal('REPLAY_MISMATCH')
                receipt = _act_receipt(existing[:7])
            else:
                _execute(cur, 'INSERT INTO activation.notice_acts '
                    '(tenant_id,request_id,act_id,bundle_id,act_kind,actor_operator_id,expected_revision,prior_act_id) '
                    'VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING '
                    'tenant_id,act_id,request_id,bundle_id,revision,act_digest,recorded_at',
                    (request.tenant_id, request.request_id, request.act_id, request.bundle_id,
                     request.act_kind, request.actor_operator_id, request.expected_revision,
                     request.prior_act_id))
                receipt = _act_receipt(cur.fetchone())
    return receipt


def require_notice_authority(cur: Cursor, witnessed_tenant: WitnessedTenantV1,
                             notice_id: UUID, approval_id: UUID) -> FixtureDecisionV1:
    """Read a guarded fixture decision in the caller's transaction, without writes.

    The caller retains transaction custody and must roll back after any native
    database error, including 40P01. There is no retry or boolean authority cache.
    """
    if type(witnessed_tenant) is not WitnessedTenantV1:
        raise ValueError('WitnessedTenantV1 required')
    witnessed_tenant.__post_init__()
    _uuid(notice_id)
    _uuid(approval_id)
    _execute(cur, 'SELECT * FROM activation.read_notice_authority_v1(%s,%s,%s)',
             (witnessed_tenant.tenant_id, notice_id, approval_id))
    row = cur.fetchone()
    if row is None or len(row) != 13 or type(row[0]) is not bool:
        raise ValueError('malformed authority reader result')
    observed_at = _database_time(row[12])
    if row[0] is False:
        if type(row[1]) is not str or row[1] not in _REFUSALS or any(value is not None for value in row[2:12]):
            raise ValueError('malformed authority refusal result')
        raise ActivationRefusal(row[1])
    if row[1] is not None or row[2:5] != (witnessed_tenant.tenant_id, notice_id, approval_id):
        raise ValueError('malformed authority scope result')
    return FixtureDecisionV1(tenant_id=row[2], notice_id=row[3], approval_id=row[4],
        bundle_id=row[5], authorize_act_id=row[6], authority_revision=row[7],
        source_epoch=row[8], global_source_epoch=row[9], bundle_digest=_database_bytes(row[10]),
        provenance_class=row[11], observed_at=observed_at)
