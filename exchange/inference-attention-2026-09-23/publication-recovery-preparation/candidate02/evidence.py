"""Fictional Q5 evidence only: no human delivery, state change or dispatch grant.

Caller owns the short transaction. New publications use the original observation
UUID; retained associations survive raw cleanup, with the existing fold receipt.
Queue facts come from immutable evidence, never current qualification or health.
"""
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

import inference_attempt_store as attempts
import qualification_store as registry
from packages.spine.understand.pass_basis import PassHandle
from packages.spine.store.fold_receipts import FoldBinding, resolve_fold_receipt

_CAUSES = frozenset(('breaker_open', 'card_deadline', 'first_progress', 'hard_timeout',
    'invalid_output', 'low_confidence', 'not_dispatched', 'qualification_unavailable',
    'refusal', 'spend_ceiling', 'transport_error'))
_STEPS = frozenset(f'u{i}' for i in range(1, 9))
_ACTOR = {'type': 'system_job', 'ref': 'understand.attempt_observer'}
_LITERAL = 'understand.attempt_observed'


class EvidenceUnavailable(ValueError):
    """Evidence/scoped access unavailable; never a provider or human verdict."""


def _require(value):
    if not value:
        raise EvidenceUnavailable('Inference attention evidence is unavailable.')


def _uuid(*values):
    _require(all(type(v) is UUID for v in values))


def _sorted_tuple(value, allowed):
    _require(type(value) is tuple and all(type(v) is str and v in allowed for v in value)
             and value == tuple(sorted(set(value))))


@dataclass(frozen=True, slots=True, repr=False)
class QueueBasis:
    causes: tuple[str, ...]
    steps_degraded: tuple[str, ...]
    evidenced_gated_at_u1: bool | None
    unresolved_attempt_ids: tuple[UUID, ...]
    runs: tuple[tuple[str, UUID], ...]
    attempts: tuple[tuple[str, UUID, UUID | None], ...]

    def __post_init__(self):
        _sorted_tuple(self.causes, _CAUSES)
        _sorted_tuple(self.steps_degraded, _STEPS)
        _require(self.evidenced_gated_at_u1 is None or type(self.evidenced_gated_at_u1) is bool)
        _require(type(self.unresolved_attempt_ids) is tuple)
        _uuid(*self.unresolved_attempt_ids)
        _require(self.unresolved_attempt_ids == tuple(sorted(set(self.unresolved_attempt_ids))))
        for rows, size in ((self.runs, 2), (self.attempts, 3)):
            _require(type(rows) is tuple and len(rows) <= 8)
            steps = []
            for row in rows:
                _require(type(row) is tuple and len(row) == size and type(row[0]) is str and row[0] in _STEPS)
                _uuid(row[1])
                if size == 3 and row[2] is not None:
                    _uuid(row[2])
                steps.append(row[0])
            _require(steps == sorted(set(steps)))
        _require(set(self.unresolved_attempt_ids) <= {row[1] for row in self.attempts})


@dataclass(frozen=True, slots=True, repr=False)
class RetainedQueueBasis:
    conclusion_id: UUID
    basis: QueueBasis
    recorded_gated_at_u1: bool
    source_created_at: datetime

    def __post_init__(self):
        _uuid(self.conclusion_id)
        _require(type(self.basis) is QueueBasis and type(self.recorded_gated_at_u1) is bool)
        self.basis.__post_init__()
        _require(type(self.source_created_at) is datetime and self.source_created_at.utcoffset() is not None)
        _require(self.basis.evidenced_gated_at_u1 is None
                 or self.basis.evidenced_gated_at_u1 == self.recorded_gated_at_u1)


@dataclass(frozen=True, slots=True, repr=False)
class ObservationPublication:
    tenant_id: UUID
    observation_id: UUID
    attempt_id: UUID
    settlement_id: UUID
    run_id: UUID
    card_id: UUID
    pass_id: UUID
    staging_id: UUID
    staging_seq: int
    source_recorded_at: datetime

    def __post_init__(self):
        _uuid(self.tenant_id, self.observation_id, self.attempt_id, self.settlement_id,
              self.run_id, self.card_id, self.pass_id, self.staging_id)
        _require(self.observation_id == self.staging_id)
        _require(type(self.staging_seq) is int and self.staging_seq > 0)
        _require(type(self.source_recorded_at) is datetime and self.source_recorded_at.utcoffset() is not None)

    @property
    def fold_binding(self):
        return FoldBinding(str(self.staging_id), str(self.card_id), _LITERAL, dict(_ACTOR))


def _basis(value):
    _require(type(value) is dict and set(value) == {'version', 'causes', 'steps_degraded',
        'evidenced_gated_at_u1', 'unresolved_attempt_ids', 'runs', 'attempts'}
        and type(value['version']) is int and value['version'] == 1)
    _require(all(type(value[k]) is list for k in
        ('causes', 'steps_degraded', 'unresolved_attempt_ids', 'runs', 'attempts')))
    try:
        return QueueBasis(tuple(value['causes']), tuple(value['steps_degraded']),
            value['evidenced_gated_at_u1'], tuple(UUID(v) for v in value['unresolved_attempt_ids']),
            tuple((v[0], UUID(v[1])) for v in value['runs'] if _row(v, 2)),
            tuple((v[0], UUID(v[1]), None if v[2] is None else UUID(v[2]))
                  for v in value['attempts'] if _row(v, 3)))
    except (ValueError, TypeError, AttributeError, IndexError) as exc:
        raise EvidenceUnavailable('Inference attention evidence is unavailable.') from exc


def _row(value, count):
    _require(type(value) is list and len(value) == count)
    return True


def _pass_arguments(conn, pass_handle, scope_id):
    _require(type(pass_handle) is PassHandle)
    _uuid(pass_handle.tenant_id, pass_handle.card_id, pass_handle.pass_id, scope_id)
    attempts._enter(conn, pass_handle.tenant_id)
    # The immutable handle generation is checked, not silently ignored.
    conn.execute('SELECT spine.lock_fictional_queue_pass(%s,%s,%s,%s)',
        (pass_handle.tenant_id, pass_handle.card_id, pass_handle.pass_id, scope_id))
    row = conn.execute('SELECT generation FROM spine.understanding_passes '
        'WHERE tenant_id=%s AND card_id=%s AND pass_id=%s',
        (pass_handle.tenant_id, pass_handle.card_id, pass_handle.pass_id)).fetchone()
    _require(row is not None and row[0] == pass_handle.generation)
    return pass_handle.tenant_id, pass_handle.card_id, pass_handle.pass_id, scope_id


def read_fictional_pass_queue_basis(conn, *, pass_handle, scope_id):
    args = _pass_arguments(conn, pass_handle, scope_id)
    row = conn.execute('SELECT spine.read_fictional_pass_queue_basis(%s,%s,%s,%s)', args).fetchone()
    _require(row is not None)
    return _basis(row[0])


def retain_fictional_pass_queue_basis(conn, *, pass_handle, scope_id, conclusion_id):
    _uuid(conclusion_id)
    args = _pass_arguments(conn, pass_handle, scope_id)
    row = conn.execute('SELECT conclusion_id,basis,recorded_gated_at_u1,source_created_at '
        'FROM spine.retain_fictional_pass_queue_basis(%s,%s,%s,%s,%s)', (*args, conclusion_id)).fetchone()
    _require(row is not None)
    return RetainedQueueBasis(row[0], _basis(row[1]), row[2], row[3])


def read_retained_queue_basis(conn, *, pass_handle, scope_id, conclusion_id):
    _uuid(conclusion_id)
    args = _pass_arguments(conn, pass_handle, scope_id)
    row = conn.execute('SELECT conclusion_id,basis,recorded_gated_at_u1,source_created_at '
        'FROM spine.inference_pass_queue_basis WHERE tenant_id=%s AND card_id=%s AND pass_id=%s '
        'AND conclusion_id=%s', (*args[:3], conclusion_id)).fetchone()
    return None if row is None else RetainedQueueBasis(row[0], _basis(row[1]), row[2], row[3])


def publish_fictional_observation(conn, *, tenant_id, observation_id):
    _uuid(tenant_id, observation_id)
    attempts._enter(conn, tenant_id)
    row = conn.execute('SELECT * FROM spine.publish_fictional_attempt_observation(%s,%s)',
                       (tenant_id, observation_id)).fetchone()
    _require(row is not None)
    return ObservationPublication(*row)


def read_fictional_publication(conn, *, tenant_id, observation_id):
    _uuid(tenant_id, observation_id)
    attempts._enter(conn, tenant_id)
    # Check source scope even when the publication is absent; unknown IDs do not
    # expose whether another tenant owns the observation.
    row = conn.execute('SELECT attempt_id FROM spine.inference_attempt_observations '
        'WHERE tenant_id=%s AND observation_id=%s', (tenant_id, observation_id)).fetchone()
    _require(row is not None)
    attempts._read(conn, tenant_id, row[0])
    row = conn.execute('SELECT tenant_id,observation_id,attempt_id,settlement_id,run_id,card_id,pass_id,'
        'staging_id,staging_seq,source_recorded_at FROM spine.inference_observation_publications '
        'WHERE tenant_id=%s AND observation_id=%s', (tenant_id, observation_id)).fetchone()
    return None if row is None else ObservationPublication(*row)


def observation_receipt(conn, *, tenant_id, observation_id):
    publication = read_fictional_publication(conn, tenant_id=tenant_id, observation_id=observation_id)
    if publication is None:
        return {'status': 'unavailable'}
    return resolve_fold_receipt(conn, tenant_id=str(tenant_id), binding=publication.fold_binding)


def list_unpublished_fictional_observations(conn, *, tenant_id, scope_id, limit=32):
    _uuid(tenant_id, scope_id)
    _require(type(limit) is int and 1 <= limit <= 100)
    attempts._enter(conn, tenant_id)
    conn.execute('SELECT spine.assert_fictional_attempt_scope(%s,%s)', (tenant_id, scope_id))
    rows = conn.execute('SELECT o.observation_id FROM spine.inference_attempt_observations o '
        'JOIN spine.inference_attempts a USING(tenant_id,attempt_id) '
        'WHERE o.tenant_id=%s AND a.scope_id=%s AND NOT EXISTS('
        'SELECT 1 FROM spine.inference_observation_publications p '
        'WHERE p.tenant_id=o.tenant_id AND p.observation_id=o.observation_id) '
        'ORDER BY o.recorded_at,o.observation_id LIMIT %s', (tenant_id, scope_id, limit)).fetchall()
    return tuple(row[0] for row in rows)


def publish_observation(*args, **kwargs):
    raise registry.ProductionQualificationUnavailable('Production attention evidence is not qualified.')


def retain_pass_queue_basis(*args, **kwargs):
    raise registry.ProductionQualificationUnavailable('Production attention evidence is not qualified.')


@dataclass(frozen=True, slots=True, order=True, repr=False)
class ObservationCursor:
    """Scheduling position only; never publication, consumption or delivery."""
    recorded_at: datetime
    observation_id: UUID

    def __post_init__(self):
        _uuid(self.observation_id)
        _require(type(self.recorded_at) is datetime and self.recorded_at.utcoffset() is not None)


def upper_unpublished_fictional_observation(conn, *, tenant_id, scope_id):
    """Actual finite-cycle scheduling bound, not proof of enduring zero debt.

    Later commits below this key are picked up by the next finite cycle. New
    higher keys cannot move this cycle's bound or postpone its wrap forever.
    """
    _uuid(tenant_id, scope_id)
    attempts._enter(conn, tenant_id)
    conn.execute('SELECT spine.assert_fictional_attempt_scope(%s,%s)', (tenant_id, scope_id))
    row = conn.execute('SELECT o.recorded_at,o.observation_id FROM spine.inference_attempt_observations o '
        'JOIN spine.inference_attempts a USING(tenant_id,attempt_id) '
        'WHERE o.tenant_id=%s AND a.scope_id=%s AND NOT EXISTS('
        'SELECT 1 FROM spine.inference_observation_publications p '
        'WHERE p.tenant_id=o.tenant_id AND p.observation_id=o.observation_id) '
        'ORDER BY o.recorded_at DESC,o.observation_id DESC LIMIT 1', (tenant_id, scope_id)).fetchone()
    return None if row is None else ObservationCursor(*row)


def page_unpublished_fictional_observations(conn, *, tenant_id, scope_id, after=None, upper=None, limit=32):
    _uuid(tenant_id, scope_id)
    _require(type(limit) is int and 1 <= limit <= 100)
    _require(after is None or type(after) is ObservationCursor)
    if after is not None:
        after.__post_init__()
    _require(upper is None or type(upper) is ObservationCursor)
    if upper is not None:
        upper.__post_init__()
    attempts._enter(conn, tenant_id)
    conn.execute('SELECT spine.assert_fictional_attempt_scope(%s,%s)', (tenant_id, scope_id))
    condition = '' if after is None else 'AND (o.recorded_at,o.observation_id) > (%s,%s) '
    values = (tenant_id, scope_id) if after is None else (tenant_id, scope_id, after.recorded_at, after.observation_id)
    if upper is not None:
        condition += 'AND (o.recorded_at,o.observation_id) <= (%s,%s) '
        values += (upper.recorded_at, upper.observation_id)
    rows = conn.execute('SELECT o.recorded_at,o.observation_id FROM spine.inference_attempt_observations o '
        'JOIN spine.inference_attempts a USING(tenant_id,attempt_id) '
        'WHERE o.tenant_id=%s AND a.scope_id=%s AND NOT EXISTS('
        'SELECT 1 FROM spine.inference_observation_publications p '
        'WHERE p.tenant_id=o.tenant_id AND p.observation_id=o.observation_id) '
        + condition + 'ORDER BY o.recorded_at,o.observation_id LIMIT %s', (*values, limit)).fetchall()
    return tuple(ObservationCursor(*row) for row in rows)
