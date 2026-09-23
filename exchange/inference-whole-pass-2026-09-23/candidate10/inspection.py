"""Exact-attempt protected-source observations, never dispatch permission.

Caller owns a short actual tenant transaction. No provider, raw report/model
text, key bytes, person refs, content hashes, persistent clearance or new grant.
SQL/owner/fence failures propagate; missing/bounded facts are never a safe set.
"""
from dataclasses import dataclass
from uuid import UUID

from appeal_security_fence import enter_security_admission
from packages.spine.context_sources import MAX_SOURCES
from packages.spine.understand.pass_basis import PassHandle
from packages.spine.understand.prompts import MAX_CAPTURE_RELATIONSHIPS


class DispatchSourcesUnavailable(ValueError):
    """Malformed/unbound/over-bound inspection, not a provider-policy verdict."""


def _require(condition):
    if not condition:
        raise DispatchSourcesUnavailable('Exact attempt source inspection is unavailable.')


def _uuid(value):
    _require(type(value) is str and len(value)==36)
    try:
        parsed=UUID(value)
    except ValueError:
        raise DispatchSourcesUnavailable('Exact attempt source inspection is unavailable.') from None
    _require(str(parsed)==value)
    return parsed


def _rows(conn, sql, params, maximum=MAX_SOURCES):
    rows=conn.execute(sql+' LIMIT %s',(*params,maximum+1)).fetchall()
    _require(len(rows)<=maximum)
    return rows


@dataclass(frozen=True,slots=True,repr=False)
class SourceIssue:
    status: str
    code: str
    kind: str
    source_id: UUID


@dataclass(frozen=True,slots=True,repr=False)
class ReportObservation:
    report_id: UUID
    card_id: UUID
    origin_card_id: UUID | None
    receipt_id: UUID | None
    shield: str | None


@dataclass(frozen=True,slots=True,repr=False)
class ReceiptObservation:
    receipt_id: UUID
    comparison_available: bool


@dataclass(frozen=True,slots=True,repr=False)
class DEKObservation:
    dek_id: UUID
    card_id: UUID | None
    shredded: bool
    hold_scoped: bool
    key_material_present: bool


@dataclass(frozen=True,slots=True,repr=False)
class SourceVersionObservation:
    kind: str
    source_id: UUID
    captured_revision: int | None
    observed_revision: int | None
    live: bool | None


@dataclass(frozen=True,slots=True,repr=False)
class DispatchSourceObservation:
    tenant_id: UUID
    attempt_id: UUID
    pass_handle: PassHandle
    capture_id: UUID
    pass_head_status: str
    source_status: str
    reports: tuple[ReportObservation,...]
    receipts: tuple[ReceiptObservation,...]
    ancestry: tuple[tuple[UUID,UUID],...]
    cards: tuple[tuple[UUID,str],...]
    deks: tuple[DEKObservation,...]
    versions: tuple[SourceVersionObservation,...]
    dependency_run_ids: tuple[UUID,...]
    issues: tuple[SourceIssue,...]
    flow_authority: str = 'not_established'
    protection_history: str = 'not_established'


def _captured(basis, card):
    """Validate only the retained source projection; never reread input prose."""
    _require(type(basis) is dict and set(basis)=={'reports','receipts','deks','cards','ancestry','versions'})
    for key, items in basis.items():
        _require(type(items) is list and len(items)<=
                 (MAX_CAPTURE_RELATIONSHIPS if key=='ancestry' else MAX_SOURCES))
    def tuples(key, width, nullable=()):
        result=[]
        for row in basis[key]:
            _require(type(row) is list and len(row)==width)
            result.append(tuple(None if value is None and index in nullable else _uuid(value)
                                for index,value in enumerate(row)))
        _require(len(set(result))==len(result))
        return tuple(result)
    reports=tuples('reports',3,(2,)); receipts=tuples('receipts',3)
    deks=tuples('deks',2); ancestry=tuples('ancestry',2)
    cards=tuple(_uuid(value) for value in basis['cards'])
    _require(reports and cards and len(set(cards))==len(cards))
    report_ids={r[0] for r in reports}; receipt_ids={r[2] for r in reports if r[2] is not None}
    _require(len(report_ids)==len(reports) and len({d[0] for d in deks})==len(deks))
    _require({r[0] for r in receipts}==receipt_ids and len(receipts)==len(receipt_ids))
    _require(set(cards)=={card}|{r[1] for r in reports}|{c for _,c in ancestry})
    _require(all(r in report_ids for r,_ in ancestry))
    _require(all((r,card) in ancestry and (r,o) in ancestry for r,o,_ in reports))
    _require(all(c in cards for _,c in deks))
    by_receipt={r[0]:r[1:] for r in receipts}
    _require(all(i is None or by_receipt[i]==(r,o) for r,o,i in reports))
    versions={}
    for row in basis['versions']:
        _require(type(row) is list and len(row)==4 and type(row[0]) is str
                 and row[0] in ('report','receipt','dek') and type(row[2]) is int
                 and 0<row[2]<2**63 and row[3] is True)
        key=(row[0],_uuid(row[1]));_require(key not in versions);versions[key]=row[2]
    expected=({('report',r) for r in report_ids}|{('receipt',r) for r in receipt_ids}
              |{('dek',d) for d,_ in deks})
    _require(set(versions)==expected)
    return reports,receipts,deks,set(cards),set(ancestry),versions


def inspect_dispatch_sources(conn, *, tenant_id, attempt_id):
    """Inspect one actual attempt in this owner; no reusable permission."""
    return inspect_dispatch_sources_batch(conn, tenant_id=tenant_id,
                                          attempt_ids=(attempt_id,))[0]


def inspect_dispatch_sources_batch(conn, *, tenant_id, attempt_ids):
    """Observe up to eight exact attempts from one captured pass together.

    All reads occur under the same actual admission owner. Shared protected
    source inventory is read once; attempt membership, dependency associations,
    issues and version bounds remain exact for each returned observation.
    No observation is reused across calls, owners, writes or savepoint rollback.
    """
    _require(type(tenant_id) is UUID and type(attempt_ids) is tuple
             and 0<len(attempt_ids)<=8 and all(type(v) is UUID for v in attempt_ids)
             and len(set(attempt_ids))==len(attempt_ids))
    # The fence itself performs the actual tenant/owner assertions before and
    # inside its savepoint. Do not add a third identical assertion here.
    enter_security_admission(conn,tenant_id=tenant_id)
    attempt_rows=_rows(conn,'SELECT attempt_id,scope_id,card_id,pass_id,pass_generation,dependency_run_ids '
        'FROM spine.inference_attempts WHERE tenant_id=%s AND attempt_id=ANY(%s::uuid[]) '
        'ORDER BY attempt_id',(tenant_id,list(attempt_ids)),8)
    _require(len(attempt_rows)==len(attempt_ids)
             and {r[0] for r in attempt_rows}==set(attempt_ids))
    scopes=set(); handles=set(); dependencies={}
    for identity,scope,card,pass_id,generation,deps in attempt_rows:
        _require(all(type(v) is UUID for v in (scope,card,pass_id)) and type(deps) is list
                 and len(deps)<=8 and all(type(v) is UUID for v in deps)
                 and len(set(deps))==len(deps))
        handles.add(PassHandle(tenant_id,card,pass_id,generation))
        scopes.add(scope);dependencies[identity]=tuple(deps)
    _require(len(scopes)==1 and len(handles)==1)
    scope=scopes.pop(); handle=handles.pop()
    card,pass_id,generation=handle.card_id,handle.pass_id,handle.generation
    conn.execute('SELECT spine.assert_fictional_attempt_scope(%s,%s)',(tenant_id,scope))
    row=conn.execute("SELECT generation,capture_id,jsonb_build_object('reports',basis->'reports',"
        "'receipts',basis->'receipts','deks',basis->'deks','cards',basis->'cards',"
        "'ancestry',basis->'ancestry','versions',basis->'versions') "
        'FROM spine.understanding_passes WHERE tenant_id=%s AND card_id=%s AND pass_id=%s',
        (tenant_id,card,pass_id)).fetchone()
    _require(row is not None and row[0]==generation and type(row[1]) is UUID)
    capture_id=row[1]
    original_reports,original_receipts,original_deks,cards,captured_ancestry,captured_versions=_captured(row[2],card)
    head=conn.execute('SELECT generation,pass_id FROM spine.understanding_pass_heads '
                      'WHERE tenant_id=%s AND card_id=%s',(tenant_id,card)).fetchone()
    head_status='unknown' if head is None else ('current' if head==(generation,pass_id) else 'superseded')
    issues=set()
    def issue(status,code,kind,identity):
        issues.add(SourceIssue(status,code,kind,identity))
    if head_status=='unknown':issue('unknown','pass_head_missing','card',card)
    report_ids={r for r,_,_ in original_reports}
    expected_refs=['report:'+str(r) for r,_,_ in original_reports]
    all_deps=set().union(*(set(deps) for deps in dependencies.values()))
    runs=_rows(conn,'SELECT run_id,card_id,understanding_pass_id,source_refs=to_jsonb(%s::text[]) FROM spine.ai_runs '
        'WHERE tenant_id=%s AND run_id=ANY(%s::uuid[]) ORDER BY run_id',
        (expected_refs,tenant_id,sorted(all_deps,key=str)),64)
    by_run={r[0]:r[1:] for r in runs}
    reports=_rows(conn,'SELECT report_id,card_id,origin_card_id,intake_receipt_id,shield_level '
        'FROM spine.reports WHERE tenant_id=%s AND report_id=ANY(%s::uuid[]) ORDER BY report_id',
        (tenant_id,sorted(report_ids,key=str)))
    by_report={r[0]:r for r in reports}
    for missing in report_ids-set(by_report):issue('unavailable','report_missing','report',missing)
    ancestry=set(_rows(conn,'SELECT report_id,card_id FROM spine.report_card_ancestry '
        'WHERE tenant_id=%s AND report_id=ANY(%s::uuid[]) ORDER BY report_id,card_id',
        (tenant_id,sorted(report_ids,key=str)),MAX_CAPTURE_RELATIONSHIPS))
    _require(all(type(r) is UUID and type(c) is UUID for r,c in ancestry))
    for report,_ in captured_ancestry-ancestry:issue('unavailable','captured_ancestry_missing','report',report)
    ancestry|=captured_ancestry
    _require(len(ancestry)<=MAX_CAPTURE_RELATIONSHIPS)
    cards.update(c for _,c in ancestry)
    report_facts=[]
    for report,origin,receipt in original_reports:
        current=by_report.get(report)
        if current is None:continue
        _,now_card,now_origin,now_receipt,shield=current
        _require(type(now_card) is UUID)
        cards.add(now_card)
        if now_origin!=origin:issue('unavailable','report_origin_mismatch','report',report)
        if now_receipt!=receipt:issue('unavailable','report_receipt_mismatch','report',report)
        if (report,now_card) not in ancestry or (report,origin) not in ancestry:
            issue('unavailable','report_ancestry_missing','report',report)
        if shield not in ('default','elevated'):
            issue('unknown','shield_shape_unknown','report',report);shield=None
        report_facts.append(ReportObservation(report,now_card,now_origin,now_receipt,shield))
    _require(len(cards)<=MAX_SOURCES)
    card_rows=_rows(conn,"SELECT card_id,CASE WHEN implicated_refs IS NULL THEN 'absent' "
        "WHEN array_ndims(implicated_refs)>1 OR EXISTS(SELECT 1 FROM unnest(implicated_refs) r "
        "WHERE r IS NULL OR r='') THEN 'unknown' WHEN cardinality(implicated_refs)=0 THEN 'absent' "
        "ELSE 'present' END FROM spine.cards WHERE tenant_id=%s AND card_id=ANY(%s::uuid[]) ORDER BY card_id",
        (tenant_id,sorted(cards,key=str)))
    for missing in cards-{r[0] for r in card_rows}:issue('unavailable','ancestor_card_missing','card',missing)
    for identity,state in card_rows:
        if state=='unknown':issue('unknown','implicated_context_shape_unknown','card',identity)
    receipt_ids={r[0] for r in original_receipts}
    receipt_rows=_rows(conn,'SELECT receipt_id,report_id,original_card_id,comparison_available '
        'FROM spine.intake_receipts WHERE tenant_id=%s AND receipt_id=ANY(%s::uuid[]) ORDER BY receipt_id',
        (tenant_id,sorted(receipt_ids,key=str)))
    by_receipt={r[0]:r for r in receipt_rows}
    receipt_facts=[]
    for identity,report,origin in original_receipts:
        current=by_receipt.get(identity)
        if current is None:issue('unavailable','receipt_missing','receipt',identity);continue
        if current[1:3]!=(report,origin):issue('unavailable','receipt_association_mismatch','receipt',identity)
        _require(type(current[3]) is bool)
        receipt_facts.append(ReceiptObservation(identity,current[3]))
    captured_deks=dict(original_deks)
    dek_rows=_rows(conn,'SELECT dek_id,card_id,shredded_at IS NOT NULL,hold_scoped_rewrap,'
        'octet_length(wrapped_dek)>0 FROM spine.dek_registry WHERE tenant_id=%s '
        'AND (card_id=ANY(%s::uuid[]) OR dek_id=ANY(%s::uuid[])) ORDER BY dek_id',
        (tenant_id,sorted(cards,key=str),sorted(captured_deks,key=str)))
    by_dek={r[0]:r for r in dek_rows}
    for missing in set(captured_deks)-set(by_dek):issue('unavailable','captured_dek_missing','dek',missing)
    for empty in cards-{r[1] for r in dek_rows}:issue('unknown','dek_inventory_empty','card',empty)
    dek_facts=[]
    for identity,owner,shredded,held,key_present in dek_rows:
        _require(type(identity) is UUID and (owner is None or type(owner) is UUID)
                 and all(type(v) is bool for v in (shredded,held,key_present)))
        if owner not in cards or (identity in captured_deks and owner!=captured_deks[identity]):
            issue('unavailable','dek_association_mismatch','dek',identity)
        if shredded:issue('unavailable','dek_shredded','dek',identity)
        if not key_present:issue('unavailable','dek_key_unavailable','dek',identity)
        if held:issue('unknown','hold_scope_authority_unknown','dek',identity)
        dek_facts.append(DEKObservation(identity,owner,shredded,held,key_present))
    common_inventory={'report':report_ids,'receipt':receipt_ids,'card':cards,'dek':set(by_dek)|set(captured_deks)}
    _require(all(sum(map(len,common_inventory.values()))+len(deps)<=MAX_SOURCES
                 for deps in dependencies.values()))
    inventory={**common_inventory,'ai_run':all_deps}
    source_keys=[(kind,identity) for kind,identities in inventory.items()
                 for identity in sorted(identities,key=str)]
    rows=_rows(conn,'SELECT source_kind,source_id,revision,live FROM spine.case_security_source_versions '
        'WHERE tenant_id=%s AND (source_kind,source_id) IN '
        '(SELECT * FROM unnest(%s::text[],%s::uuid[])) ORDER BY source_kind,source_id',
        (tenant_id,[kind for kind,_ in source_keys],[identity for _,identity in source_keys]),MAX_SOURCES+64)
    found={(r[0],r[1]):r[2:] for r in rows}
    observations=[]
    common_issues=issues
    for attempt_id in attempt_ids:
        deps=dependencies[attempt_id]
        issues=set(common_issues)
        for missing in set(deps)-set(by_run):
            issue('unavailable','dependency_missing','ai_run',missing)
        for run in deps:
            current=by_run.get(run)
            if current is not None:
                owner,run_pass,refs_match=current
                if owner!=card or run_pass!=pass_id or refs_match is not True:
                    issue('unavailable','dependency_source_mismatch','ai_run',run)
        versions=[]
        for kind,identities in {**common_inventory,'ai_run':set(deps)}.items():
            for identity in sorted(identities,key=str):
                captured=captured_versions.get((kind,identity)); observed=found.get((kind,identity))
                if observed is None:
                    issue('unknown','source_witness_missing',kind,identity)
                    versions.append(SourceVersionObservation(kind,identity,captured,None,None));continue
                revision,live=observed
                _require(type(revision) is int and 0<revision<2**63 and type(live) is bool)
                if not live:issue('unavailable','source_witness_not_live',kind,identity)
                if captured is not None and revision<captured:issue('unavailable','source_revision_regressed',kind,identity)
                versions.append(SourceVersionObservation(kind,identity,captured,revision,live))
        status='unavailable' if any(i.status=='unavailable' for i in issues) else ('unknown' if issues else 'observed')
        observations.append(DispatchSourceObservation(tenant_id,attempt_id,handle,capture_id,head_status,status,
            tuple(report_facts),tuple(receipt_facts),tuple(sorted(ancestry,key=lambda p:(str(p[0]),str(p[1])))),
            tuple(card_rows),tuple(dek_facts),tuple(versions),deps,
            tuple(sorted(issues,key=lambda i:(i.status,i.code,i.kind,str(i.source_id))))))
    return tuple(observations)
