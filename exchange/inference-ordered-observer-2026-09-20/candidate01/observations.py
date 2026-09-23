"""One linked late snapshot: content-free evidence, never provider authentication.

Caller owns the short transaction. No network, health/settlement mutation,
accepted-result rewrite or implicit dispatch/retry. The eventual Q5 event and
responsibility consumer must use this SAME observation UUID and stored snapshot.
"""
from dataclasses import dataclass, fields
from datetime import datetime
from decimal import Decimal
import json
from uuid import UUID

from psycopg.types.json import Jsonb
import inference_attempt_store as attempts
import qualification_store as registry
from packages.spine.understand.client import ObservationFacts, WireObservation, UsageCursor


class ObservationUnavailable(ValueError):
    """Bounded structural/scope refusal; not a provider or accounting verdict."""


def _require(condition):
    if not condition:
        raise ObservationUnavailable('Linked observation is unavailable.')


@dataclass(frozen=True, slots=True, repr=False)
class LateObservation:
    tenant_id: UUID
    attempt_id: UUID
    settlement_id: UUID
    run_id: UUID
    observation_id: UUID
    observed_at_ms: int
    facts: ObservationFacts
    cursor: UsageCursor | None = None

    def __post_init__(self):
        _require(all(type(v) is UUID for v in (self.tenant_id, self.attempt_id,
            self.settlement_id, self.run_id, self.observation_id)))
        _require(type(self.observed_at_ms) is int and 0 <= self.observed_at_ms <= (1 << 63) - 1)
        _require(type(self.facts) is ObservationFacts)
        self.facts.__post_init__()
        _require(self.facts.exit_code != 'in_progress')
        if self.cursor is not None:
            _require(type(self.cursor) is UsageCursor)
            self.cursor.__post_init__()
            _require(self.cursor.frame_count == self.facts.frame_count)
            _require(all((getattr(self.cursor, name + '_frame') is None) ==
                         (getattr(self.facts, name) is None) for name in ('tokens_in', 'tokens_out')))

    @property
    def version(self):
        return 1 if self.cursor is None else 2

    def wire(self):
        # Existing ObservationFacts is closed, bounded and content-free. No raw
        # IdentityObservation value or raw response survives this projection.
        return {field.name: getattr(self.facts, field.name) for field in fields(ObservationFacts)}


def capture_late_observation(*, tenant_id, attempt_id, settlement_id, run_id,
                             observation_id, observed_at_ms, observation):
    """Called by the trusted actual observer, not an authorization constructor.

    This validates exact owned types and preserves one snapshot. It cannot prove
    transport provenance or whether a reported cumulative counter is final.
    """
    _require(type(observation) is WireObservation)
    observation.__post_init__()
    return LateObservation(tenant_id, attempt_id, settlement_id, run_id,
                           observation_id, observed_at_ms, observation.facts, observation.cursor)


@dataclass(frozen=True, slots=True, repr=False)
class StoredObservation:
    observation: LateObservation
    recorded_at: datetime
    observation_version: int

    def __post_init__(self):
        _require(type(self.observation) is LateObservation)
        self.observation.__post_init__()
        _require(type(self.recorded_at) is datetime and self.recorded_at.utcoffset() is not None)
        _require(type(self.observation_version) is int
                 and self.observation_version == self.observation.version)


def _convert(row):
    if row is None:
        return None
    # Read the historical JSON text before the driver can round an admitted
    # format1 integral decimal through a binary float. Representation changes
    # are not new evidence; PostgreSQL exact retry compares numeric values.
    body = json.loads(row[6], parse_float=Decimal)
    for name in ('frame_count', 'stream_bytes', 'identity_count', 'empty_identity_count',
                 'invalid_identity_count', 'answer_chars', 'tokens_in', 'tokens_out', 'http_status'):
        value = body[name]
        if type(value) is Decimal:
            _require(value.is_finite() and value == value.to_integral_value()
                     and 0 <= value <= (1 << 63) - 1)
            body[name] = int(value)
    for name in ('conflicting_identity_kinds', 'refusal_signals',
                 'invalid_usage_fields', 'overflow_usage_fields'):
        body[name] = tuple(body[name])
    cursor = None
    if row[9] is not None:
        value = dict(row[9])
        value['request_id'] = UUID(value['request_id'])
        cursor = UsageCursor(**value)
    return StoredObservation(LateObservation(*row[:6], ObservationFacts(**body), cursor), row[7], row[8])


def read_fictional_observation(conn, *, tenant_id, attempt_id, settlement_id, run_id, observation_id):
    """Historical exact-ID reconciliation, including after withdrawal.

    Missing data is not proof of no wire activity and never permission to call.
    """
    _require(all(type(v) is UUID for v in (tenant_id, attempt_id, settlement_id, run_id, observation_id)))
    attempts._enter(conn, tenant_id)
    attempts._read(conn, tenant_id, attempt_id)
    row = conn.execute('SELECT tenant_id,attempt_id,settlement_id,run_id,observation_id,observed_at_ms,facts::text,recorded_at,observation_version,observer_cursor '
        'FROM spine.inference_attempt_observations WHERE tenant_id=%s AND observation_id=%s',
        (tenant_id, observation_id)).fetchone()
    value = _convert(row)
    if value is not None:
        _require((value.observation.attempt_id, value.observation.settlement_id, value.observation.run_id) ==
                 (attempt_id, settlement_id, run_id))
    return value


def record_fictional_observation(conn, *, observation):
    _require(type(observation) is LateObservation)
    observation.__post_init__()
    snapshot = observation
    attempts._enter(conn, snapshot.tenant_id)
    arguments = (snapshot.tenant_id, snapshot.attempt_id, snapshot.settlement_id, snapshot.run_id,
                 snapshot.observation_id, snapshot.observed_at_ms, Jsonb(snapshot.wire()))
    if snapshot.version == 1:
        conn.execute('SELECT spine.store_fictional_attempt_observation(%s,%s,%s,%s,%s,%s,%s)', arguments)
    else:
        conn.execute('SELECT spine.store_fictional_ordered_observation(%s,%s,%s,%s,%s,%s,%s,%s)',
                     (*arguments, Jsonb(snapshot.cursor.wire())))
    return read_fictional_observation(conn, tenant_id=snapshot.tenant_id, attempt_id=snapshot.attempt_id,
        settlement_id=snapshot.settlement_id, run_id=snapshot.run_id, observation_id=snapshot.observation_id)


def list_fictional_observation_ids(conn, *, tenant_id, attempt_id, after_observation_id=None, limit=32):
    """Bounded identity discovery for exact historical reads, no clearance result.

    Return up to limit IDs; callers can request the next page after the last ID.
    Concurrent observations with earlier UUIDs require a fresh scan, not a claim
    that this cursor preserves a frozen collection.
    """
    _require(type(tenant_id) is UUID and type(attempt_id) is UUID)
    _require(after_observation_id is None or type(after_observation_id) is UUID)
    _require(type(limit) is int and 1 <= limit <= 100)
    attempts._enter(conn, tenant_id)
    attempts._read(conn, tenant_id, attempt_id)
    rows = conn.execute('SELECT observation_id FROM spine.inference_attempt_observations '
        'WHERE tenant_id=%s AND attempt_id=%s AND (%s::uuid IS NULL OR observation_id>%s::uuid) '
        'ORDER BY observation_id LIMIT %s',
        (tenant_id, attempt_id, after_observation_id, after_observation_id, limit)).fetchall()
    return tuple(row[0] for row in rows)


def record_observation(*args, **kwargs):
    raise registry.ProductionQualificationUnavailable('Production late-observation provenance is unavailable.')
