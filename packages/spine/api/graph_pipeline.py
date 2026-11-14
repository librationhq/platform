"""Authenticated graph review edge. New words are operator-review drafts."""
from __future__ import annotations

from uuid import UUID
from types import SimpleNamespace
from urllib.parse import unquote

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from packages.spine import graph_pipeline as graph
from packages.spine.api.session import WitnessedOperator, require_operator

router = APIRouter(prefix='/api/console/graph', tags=['graph-review'],
                   dependencies=[Depends(require_operator)])


class Input(BaseModel):
    model_config = ConfigDict(extra='forbid')


class SourceBundle(Input):
    documents: list[dict] = Field(min_length=1, max_length=20)
    ontology_release: str = Field(min_length=1, max_length=200)
    predecessor: UUID | None = None


class SectionReview(Input):
    candidate_digest: str = Field(pattern='^[a-f0-9]{64}$')
    section_digest: str = Field(pattern='^[a-f0-9]{64}$')
    reason: str = Field(min_length=1, max_length=2000)


class Publication(Input):
    candidate_digest: str = Field(pattern='^[a-f0-9]{64}$')
    permit_id: UUID


class ReviewDisposition(Input):
    reason: str = Field(min_length=1, max_length=2000)


def invoke(operator, function, *, task=False, **kwargs):
    try:
        with (graph.connection(operator, purpose='owned_task') if task else graph.connection(operator)) as conn:
            return function(conn, tenant_id=operator.tenant_id,
                            operator_id=operator.operator_id, **kwargs)
    except graph.Refused as exc:
        code = str(exc)
        status = 503 if code in ('graph_signer_unconfigured', 'graph_signer_unavailable', 'graph_task_unconfigured', 'graph_task_unavailable') else 409
        raise HTTPException(status_code=status, detail=code) from None


@router.post('/sources')
def ingest(body: SourceBundle, operator: WitnessedOperator = Depends(require_operator)):
    return invoke(operator, graph.prepare, documents=body.documents,
                  ontology_release=body.ontology_release,
                  predecessor=str(body.predecessor) if body.predecessor else None)


@router.get('/candidates')
def candidates(operator: WitnessedOperator = Depends(require_operator)):
    return invoke(operator, graph.candidates)


@router.get('/candidates/{candidate_id}')
def candidate(candidate_id: UUID, operator: WitnessedOperator = Depends(require_operator)):
    return invoke(operator, graph.read_candidate, candidate_id=str(candidate_id))


@router.post('/candidates/{candidate_id}/sections/{section_id:path}/ratifications')
def ratify(candidate_id: UUID, section_id: str, body: SectionReview,
           operator: WitnessedOperator = Depends(require_operator)):
    return invoke(operator, graph.ratify, candidate_id=str(candidate_id),
                  section=unquote(section_id), **body.model_dump())


@router.post('/candidates/{candidate_id}/publish')
def publish(candidate_id: UUID, body: Publication,
            operator: WitnessedOperator = Depends(require_operator)):
    expected = dict(candidate_id=str(candidate_id), candidate_digest=body.candidate_digest,
                    permit_id=str(body.permit_id))
    readiness = invoke(operator, graph.coverage_readiness, **expected)
    if 'publication' in readiness:
        return readiness['publication']
    receipts = []
    for owner in (readiness['owner_operator'], readiness['next_operator']):
        receipts.append(invoke(SimpleNamespace(operator_id=owner, tenant_id=operator.tenant_id),
                               graph.task_preflight, task=True,
                               coverage_policy_id=readiness['policy_id'], **expected))
    return invoke(operator, graph.publish, **expected, coverage_policy_id=readiness['policy_id'],
                  owner_receipt=receipts[0], next_receipt=receipts[1])


@router.get('/coverage-tasks')
def tasks(operator: WitnessedOperator = Depends(require_operator)):
    return invoke(operator, graph.coverage_tasks, task=True)


@router.get('/coverage-oversight')
def oversight(operator: WitnessedOperator = Depends(require_operator)):
    return invoke(operator, graph.coverage_oversight)


@router.get('/coverage-deferrals')
def deferrals(operator: WitnessedOperator = Depends(require_operator)):
    return invoke(operator, graph.coverage_deferrals)


@router.get('/coverage-tasks/{task_id}/context')
def task_context(task_id: UUID, operator: WitnessedOperator = Depends(require_operator)):
    return invoke(operator, graph.task_context, task=True, task_id=str(task_id))


@router.post('/coverage-tasks/{task_id}/disposition')
def disposition(task_id: UUID, body: ReviewDisposition,
                operator: WitnessedOperator = Depends(require_operator)):
    return invoke(operator, graph.disposition, task=True, task_id=str(task_id), reason=body.reason)


@router.get('/candidates/{candidate_id}/export')
def export(candidate_id: UUID, operator: WitnessedOperator = Depends(require_operator)):
    value = invoke(operator, graph.read_candidate, candidate_id=str(candidate_id))
    return JSONResponse(value, headers={'Content-Disposition':
                        f'attachment; filename="fictional-graph-{candidate_id}.json"'})
