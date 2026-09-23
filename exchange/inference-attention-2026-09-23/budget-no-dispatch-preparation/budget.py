"""Unselected fictional pass-level budget stop, with no fabricated inference.

Caller owns the actual short transaction and any independently guarded card
landing. Returned records are pending until caller COMMIT. On an uncertain
owner use read_fictional_budget_stop only; absence is not proof of noncommit.
No production, calls, usage, qualification or human-delivery grant is implied.
"""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from uuid import UUID

import psycopg
import inference_attempt_store as attempts
import inference_attention_evidence as attention
import qualification_store as registry
from packages.spine.understand.pass_basis import PassHandle
from packages.spine.understand.spend import AccountingUnavailable, EffectiveSpend

COUNTS = ('terminal_count', 'legacy_run_count', 'estimated_terminal_count',
    'unresolved_terminal_count', 'conflicting_terminal_count', 'unallocated_legacy_count',
    'unsettled_attempt_count', 'flagged_late_field_count', 'pricing_unavailable_count')
SPEND_KEYS = frozenset(('month_start', 'month_end', 'ceiling_usd', 'known_subtotal_usd',
    'policy_version', 'policy_rate_in', 'policy_rate_out', *COUNTS))
BUDGET_STEPS = ('u1', 'u2', 'u3', 'u4', 'u6', 'u7', 'u8')


class BudgetUnavailable(ValueError):
    """Local evidence/identity refusal, never a model outcome or zero usage."""


def _require(condition):
    if not condition:
        raise BudgetUnavailable('The fictional budget disposition is unavailable.')


def _time(value):
    _require(type(value) is str)
    try:
        result = datetime.fromisoformat(value)
    except ValueError as exc:
        raise BudgetUnavailable('Budget time is unavailable.') from exc
    _require(result.utcoffset() is not None)
    return result


def _number(value):
    if value is None:
        return None
    _require(type(value) is str)
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise BudgetUnavailable('Budget numeric metadata is unavailable.') from exc
    _require(result.is_finite() and result >= 0)
    return result


def _spend(value):
    _require(type(value) is dict and set(value) == SPEND_KEYS)
    _require(all(type(value[k]) is int and value[k] >= 0 for k in COUNTS))
    _require(value['policy_version'] is None or type(value['policy_version']) is int)
    # These are preserved price metadata, not a second accounting computation.
    # The current policy shape admits finite nonnegative numeric fallback rates.
    _number(value['policy_rate_in']); _number(value['policy_rate_out'])
    start, end = _time(value['month_start']), _time(value['month_end'])
    _require(start < end)
    return EffectiveSpend(start, end, _number(value['ceiling_usd']),
        _number(value['known_subtotal_usd']), *(value[k] for k in COUNTS))


@dataclass(frozen=True, slots=True, repr=False)
class PendingBudgetStop:
    conclusion_id: UUID
    observed_at: datetime
    observation: EffectiveSpend
    basis: attention.QueueBasis
    source_created_at: datetime
    replayed: bool

    def __post_init__(self):
        _require(type(self.conclusion_id) is UUID and type(self.observation) is EffectiveSpend
            and type(self.basis) is attention.QueueBasis and type(self.replayed) is bool)
        _require(self.observation.status == 'resolved'
            and self.observation.known_subtotal_usd >= self.observation.ceiling_usd)
        _require(self.basis.causes == ('spend_ceiling',) and self.basis.steps_degraded == BUDGET_STEPS
            and self.basis.evidenced_gated_at_u1 is None and not self.basis.runs
            and not self.basis.attempts and not self.basis.unresolved_attempt_ids)
        _require(type(self.observed_at) is datetime and self.observed_at.utcoffset() is not None
            and type(self.source_created_at) is datetime and self.source_created_at.utcoffset() is not None
            and self.observation.month_start <= self.observed_at < self.observation.month_end)


@dataclass(frozen=True, slots=True, repr=False)
class BudgetNotStopped:
    """Only this budget check did not stop; not dispatch or current-use authority."""
    observed_at: datetime
    observation: EffectiveSpend


def _arguments(conn, pass_handle, scope_id, conclusion_id):
    _require(type(pass_handle) is PassHandle and type(scope_id) is UUID and type(conclusion_id) is UUID)
    _require(all(type(v) is UUID for v in (pass_handle.tenant_id, pass_handle.card_id, pass_handle.pass_id)))
    attempts._enter(conn, pass_handle.tenant_id)
    return (pass_handle.tenant_id, pass_handle.card_id, pass_handle.pass_id, scope_id,
            pass_handle.generation, conclusion_id)


def _decode(value, pass_handle, scope_id, conclusion_id):
    _require(type(value) is dict and type(value.get('status')) is str)
    if value['status'] in ('not_stopped', 'accounting_unavailable'):
        _require(set(value) == {'status', 'spend', 'observed_at'})
        observation = _spend(value['spend'])
        observed = _time(value['observed_at'])
        _require(observation.month_start <= observed < observation.month_end)
        if value['status'] == 'accounting_unavailable':
            _require(observation.status == 'unavailable')
            raise AccountingUnavailable(observation)
        _require(observation.status == 'no_ceiling' or
            (observation.status == 'resolved' and observation.known_subtotal_usd < observation.ceiling_usd))
        return BudgetNotStopped(observed, observation)
    _require(value['status'] == 'recorded' and set(value) ==
        {'status', 'replayed', 'conclusion_id', 'budget', 'basis', 'source_created_at'})
    b = value['budget']
    _require(type(b) is dict and set(b) == {'version', 'scope_id', 'pass_generation',
        'observed_at', 'spend', 'structurally_unasked_steps'}
        and type(b['version']) is int and b['version'] == 1
        and type(b['pass_generation']) is int and b['pass_generation'] == pass_handle.generation
        and b['scope_id'] == str(scope_id) and b['structurally_unasked_steps'] == ['u5']
        and value['conclusion_id'] == str(conclusion_id))
    return PendingBudgetStop(conclusion_id, _time(b['observed_at']), _spend(b['spend']),
        attention._basis(value['basis']), _time(value['source_created_at']), value['replayed'])


def _call(conn, function, args):
    try:
        row = conn.execute('SELECT spine.' + function + '(%s,%s,%s,%s,%s,%s)', args).fetchone()
    except psycopg.Error as exc:
        if exc.sqlstate == 'PIB01':
            raise BudgetUnavailable('The fictional budget disposition is unavailable.') from exc
        raise  # SQL/transport/COMMIT faults never become a budget/model verdict.
    _require(row is not None)
    return row[0]


def record_fictional_budget_stop(conn, *, pass_handle, scope_id, conclusion_id):
    """First finalization only, or existing exact committed identity.

    Do not use this to guess recovery from a possibly live prior owner. A
    conclusively rolled-back earlier frozen intent requires a fresh ID chosen
    by the owning pipeline, never reprice/reassign its old frozen identity.
    """
    args = _arguments(conn, pass_handle, scope_id, conclusion_id)
    value = _call(conn, 'record_fictional_budget_stop', args)
    return _decode(value, pass_handle, scope_id, conclusion_id)


def read_fictional_budget_stop(conn, *, pass_handle, scope_id, conclusion_id):
    """Read-only exact replay/absence; owns no retry, commit, or card effect."""
    args = _arguments(conn, pass_handle, scope_id, conclusion_id)
    value = _call(conn, 'read_fictional_budget_stop', args)
    return None if value is None else _decode(value, pass_handle, scope_id, conclusion_id)


def record_budget_stop(*args, **kwargs):
    raise registry.ProductionQualificationUnavailable('Production budget finalization is not qualified.')
