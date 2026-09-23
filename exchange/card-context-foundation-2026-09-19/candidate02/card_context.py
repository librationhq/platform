"""Current internal evidence for a card; no permission or qualified verdict.

Call only inside the eventual action's actual tenant owner. The caller keeps
that owner through its decision; this result is not a transferable capability.
No raw report, model prose, confidence or reporter identity is selected.
"""
from dataclasses import dataclass, field
from uuid import UUID

from appeal_security_fence import enter_security_admission
from packages.spine import context_sources
from packages.spine.tenancy import assert_tenant_transaction
from packages.spine.understand import pass_basis


class CardContextUnavailable(ValueError):
    def __init__(self):
        super().__init__('Card context is unavailable.')


@dataclass(frozen=True, slots=True, repr=False)
class ConcernObservation:
    step: str
    run_id: UUID
    source_revision: int
    status: str
    person_implicating: bool | None
    source_coverage: str
    requested_model_id: str
    requested_model_version: str
    recorded_provider: str | None
    recorded_served_identifier: str | None


@dataclass(frozen=True, slots=True, repr=False)
class CurrentCardContext:
    tenant_id: UUID
    card_id: UUID
    source_versions: tuple[tuple[str, UUID, int], ...]
    existing_elevation: bool
    recorded_implicated_refs: tuple[str, ...]
    retained_pass: pass_basis.CurrentPassBasis
    concern_observations: tuple[ConcernObservation, ...]
    source_status: str = field(default='complete', init=False)
    qualification_status: str = field(default='not_established', init=False)
    concern_status: str = field(default='unknown', init=False)
    original_jurisdiction_status: str = field(default='unknown', init=False)
    own_chain_status: str = field(default='unknown', init=False)


def _observation_status(*, object_type, has_flag, flag_type, flag,
                        has_abstention, abstention_type, abstention, has_cause, cause_type):
    """Describe exact recorded JSON; never turn absent evidence into false."""
    if object_type != 'object':
        return 'malformed', None
    if has_abstention:
        if (abstention_type == 'boolean' and abstention is True
                and not has_flag and has_cause and cause_type == 'string'):
            return 'recorded_abstention', None
        return 'malformed', None
    if has_cause:
        return 'malformed', None
    if not has_flag:
        return 'missing', None
    if flag_type == 'null':
        return 'null', None
    if flag_type != 'boolean' or type(flag) is not bool:
        return 'malformed', None
    return 'recorded_boolean', flag


def _observations(conn, tenant, card, retained, versions):
    if retained.handle is None or retained.receipt_status not in ('pending', 'sealed'):
        return ()
    report_refs = {'report:' + source for kind, source, _ in versions if kind == 'report'}
    run_versions = {source: revision for kind, source, revision in versions if kind == 'ai_run'}
    result = []
    for step, run_id in retained.run_refs:
        if step not in ('u1', 'u4'):
            continue
        row = conn.execute(
            'SELECT source_refs,model_id,model_version,provider,model_served,'
            "jsonb_typeof(output),output ? 'person_implicating',jsonb_typeof(output->'person_implicating'),"
            "CASE WHEN jsonb_typeof(output->'person_implicating')='boolean' "
            "THEN output->'person_implicating' ELSE NULL END,"
            "output ? 'abstained',jsonb_typeof(output->'abstained'),"
            "CASE WHEN jsonb_typeof(output->'abstained')='boolean' "
            "THEN output->'abstained' ELSE NULL END,"
            "output ? 'cause',jsonb_typeof(output->'cause') "
            'FROM spine.ai_runs WHERE tenant_id=%s AND card_id=%s '
            'AND understanding_pass_id=%s AND run_id=%s AND step=%s',
            (tenant, card, retained.handle.pass_id, run_id, step)).fetchone()
        if row is None or str(run_id) not in run_versions:
            raise CardContextUnavailable()
        refs, model, version, provider, served, *shape = row
        if (not isinstance(refs, list) or not refs
                or any(type(ref) is not str or ref not in report_refs for ref in refs)):
            raise CardContextUnavailable()
        status, flag = _observation_status(**dict(zip(
            ('object_type', 'has_flag', 'flag_type', 'flag', 'has_abstention',
             'abstention_type', 'abstention', 'has_cause', 'cause_type'), shape)))
        result.append(ConcernObservation(
            step, run_id, run_versions[str(run_id)], status, flag,
            'complete' if set(refs) == report_refs else 'partial',
            model, version, provider, served))
    return tuple(result)


def read_current_card_context(conn, *, tenant_id, card_id):
    """Read complete current ancestry and exact pass observations under admission.

    Database failures, including taxonomy NOWAIT, propagate through the owner.
    A missing qualification/own-chain/jurisdiction producer stays explicitly
    unknown. Existing elevation and exclusions survive every model observation.
    """
    if type(tenant_id) is not UUID or type(card_id) is not UUID:
        raise CardContextUnavailable()
    with conn.cursor() as cur:
        assert_tenant_transaction(cur, str(tenant_id))
    enter_security_admission(conn, tenant_id=tenant_id)
    row = conn.execute('SELECT card_id FROM spine.cards '
        'WHERE tenant_id=%s AND card_id=%s FOR UPDATE', (tenant_id, card_id)).fetchone()
    if row != (card_id,):
        raise CardContextUnavailable()
    ids = {kind: set() for kind in ('report', 'receipt', 'card', 'dek', 'ai_run', 'notice')}
    ids['card'].add(str(card_id))
    try:
        with conn.cursor() as cur:
            versions, elevated, implicated = context_sources.source_closure(cur, str(tenant_id), ids)
        retained = pass_basis.read_current_pass_basis(conn, tenant_id=tenant_id, card_id=card_id)
    except (context_sources.ContextUnavailable, pass_basis.PassBasisUnavailable):
        raise CardContextUnavailable() from None
    observations = _observations(conn, tenant_id, card_id, retained, versions)
    return CurrentCardContext(
        tenant_id, card_id,
        tuple((kind, UUID(source), revision) for kind, source, revision in sorted(versions)),
        elevated, tuple(sorted(implicated)), retained, observations)
