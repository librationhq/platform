"""Fictional durable currentness mechanics, never production dispatch authority.

No verifier/issuer policy is seated. Production entry points explicitly refuse.
All implemented writes require the separately granted scope's actual SQL issuer
role. Results are pending the caller's commit and are not reusable permissions.
No connections, commits, provider calls, keys, attempts or health mutation here.
"""
from dataclasses import dataclass
from uuid import UUID

import qualification_candidates as values
from packages.spine.tenancy import assert_tenant_transaction
from appeal_security_fence import enter_security_admission
from packages.spine.understand.router import PROVIDERS, route_in_force, NoRatifiedRoute, UnknownProvider

STAGES = frozenset(f'u{i}' for i in range(1,9))


class QualificationUnavailable(ValueError):
    """Bounded local refusal, not a provider or safety verdict."""


class ProductionQualificationUnavailable(QualificationUnavailable):
    """Production verifier/publication/current-use is deliberately unimplemented."""


def publish_configuration(*args, **kwargs):
    raise ProductionQualificationUnavailable('Production qualification issuer is not seated.')


def publish_qualification(*args, **kwargs):
    raise ProductionQualificationUnavailable('Production qualification issuer is not seated.')


def read_current_locked(*args, **kwargs):
    raise ProductionQualificationUnavailable('Production qualification current-use is not implemented.')


def _require(condition):
    if not condition:
        raise QualificationUnavailable('Fictional qualification is unavailable.')


def _enter(conn, tenant_id, scope_id):
    _require(type(tenant_id) is UUID and type(scope_id) is UUID)
    with conn.cursor() as cur:
        assert_tenant_transaction(cur,str(tenant_id))
    enter_security_admission(conn,tenant_id=tenant_id)
    row=conn.execute('SELECT s.kind FROM spine.inference_qualification_scopes s '
        'JOIN spine.tenants t ON t.tenant_id=s.tenant_id '
        'WHERE s.scope_id=%s AND s.tenant_id=%s AND t.synthetic',(scope_id,tenant_id)).fetchone()
    _require(row==('fictional',))


def _issuer(conn, scope_id):
    conn.execute('SELECT spine.assert_fictional_qualification_scope(%s,true)',(scope_id,))


def _artifact(value):
    _require(type(value) is values.ArtifactRef)
    value.__post_init__()
    return value.name,value.version,value.sha256


def _manifest(raw):
    try:
        return values.parse_manifest(bytes(raw))
    except values.CandidateRefused:
        raise QualificationUnavailable('Fictional configuration bytes are unavailable.') from None


def _envelope(raw):
    try:
        return values.parse_envelope(bytes(raw))
    except values.CandidateRefused:
        raise QualificationUnavailable('Fictional qualification bytes are unavailable.') from None


def _configured(conn, scope_id, configuration_id):
    row=conn.execute('SELECT stage,routing_id,manifest_bytes FROM spine.inference_configurations '
        'WHERE scope_id=%s AND configuration_id=%s',(scope_id,configuration_id)).fetchone()
    _require(row is not None)
    manifest=_manifest(row[2]); _require(manifest.scope.stage==row[0])
    return row[1],manifest


def _issuer_stages(conn, scope_id, stages):
    # Finite deterministic stage-before-qualification order also holds when
    # publication and activation share the same caller-owned transaction.
    for stage in sorted(set(stages)):
        conn.execute('INSERT INTO spine.inference_configuration_heads(scope_id,stage) '
            'VALUES(%s,%s) ON CONFLICT DO NOTHING',(scope_id,stage))
        conn.execute('SELECT configuration_epoch FROM spine.inference_configuration_heads '
            'WHERE scope_id=%s AND stage=%s FOR UPDATE NOWAIT',(scope_id,stage)).fetchone()


def _route_matches(conn, stage, routing_id, manifest):
    # The actual routing-revision SHARE lock excludes a new routing INSERT
    # throughout both reads. Reuse the real router's provider allowlist refusal.
    row=conn.execute("SELECT routing_id FROM spine.ai_model_routing WHERE authority='FOUNDER_RATIFIED' "
        'AND rank=0 AND (step=%s OR step IS NULL) '
        'ORDER BY (step IS NULL),ratified_at DESC,routing_id DESC LIMIT 1',(stage,)).fetchone()
    _require(row==(routing_id,))
    try:
        route=route_in_force(conn,stage)
    except (NoRatifiedRoute,UnknownProvider):
        raise QualificationUnavailable('Fictional effective route is unavailable.') from None
    _require(tuple(route)==(manifest.requested_provider,manifest.requested_model_id,manifest.requested_model_version))
    spec=PROVIDERS[route.provider]; settings=manifest.scope.settings
    _require((settings.host,settings.port,settings.path,settings.wire,settings.tls)==
             (spec.host,spec.port,spec.path,spec.wire,True))


def store_fictional_configuration(conn, *, tenant_id, scope_id, configuration_id, manifest, routing_id):
    _require(type(configuration_id) is UUID and type(routing_id) is int and routing_id>0)
    raw=values.manifest_bytes(manifest)
    _enter(conn,tenant_id,scope_id); _issuer(conn,scope_id)
    conn.execute('SELECT spine.lock_fictional_inference_routing(%s)',(scope_id,))
    _route_matches(conn,manifest.scope.stage,routing_id,manifest)
    conn.execute('INSERT INTO spine.inference_configurations '
        '(scope_id,configuration_id,stage,routing_id,manifest_bytes) VALUES(%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING',
        (scope_id,configuration_id,manifest.scope.stage,routing_id,raw))
    row=conn.execute('SELECT stage,routing_id,manifest_bytes FROM spine.inference_configurations '
        'WHERE scope_id=%s AND configuration_id=%s',(scope_id,configuration_id)).fetchone()
    _require(row is not None and (row[0],row[1],bytes(row[2]))==(manifest.scope.stage,routing_id,raw))
    return configuration_id


def publish_fictional_qualification(conn, *, tenant_id, scope_id, configuration_id, candidate,
                                    signature, verifier_evidence, expected_epoch):
    _require(type(configuration_id) is UUID and type(expected_epoch) is int and expected_epoch>=0)
    raw=values.envelope_bytes(candidate,signature); evidence=_artifact(verifier_evidence)
    _enter(conn,tenant_id,scope_id); _issuer(conn,scope_id)
    conn.execute('SELECT spine.lock_fictional_inference_routing(%s)',(scope_id,))
    routing_id,manifest=_configured(conn,scope_id,configuration_id)
    values.require_manifest_binding(candidate,manifest)
    _route_matches(conn,manifest.scope.stage,routing_id,manifest)
    linked=conn.execute('SELECT stage FROM spine.inference_configuration_heads '
        'WHERE scope_id=%s AND qualification_id=%s',(scope_id,candidate.qualification_id)).fetchall()
    _issuer_stages(conn,scope_id,[manifest.scope.stage]+[r[0] for r in linked])
    conn.execute('INSERT INTO spine.inference_qualification_heads(scope_id,qualification_id) '
        'VALUES(%s,%s) ON CONFLICT DO NOTHING',(scope_id,candidate.qualification_id))
    head=conn.execute('SELECT authorization_epoch FROM spine.inference_qualification_heads '
        'WHERE scope_id=%s AND qualification_id=%s FOR UPDATE NOWAIT',(scope_id,candidate.qualification_id)).fetchone()
    _require(head==(expected_epoch,))
    conn.execute('INSERT INTO spine.inference_qualifications '
        '(scope_id,qualification_id,candidate_generation,configuration_id,envelope_bytes,'
        'verifier_name,verifier_version,verifier_sha256) VALUES(%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING',
        (scope_id,candidate.qualification_id,candidate.generation,configuration_id,raw,*evidence))
    row=conn.execute('SELECT configuration_id,envelope_bytes,verifier_name,verifier_version,verifier_sha256 '
        'FROM spine.inference_qualifications WHERE scope_id=%s AND qualification_id=%s AND candidate_generation=%s',
        (scope_id,candidate.qualification_id,candidate.generation)).fetchone()
    _require(row is not None and (row[0],bytes(row[1]),*row[2:])==(configuration_id,raw,*evidence))
    epoch=expected_epoch+1
    conn.execute('INSERT INTO spine.inference_qualification_transitions '
        '(scope_id,qualification_id,authorization_epoch,candidate_generation,state,reason_name,reason_version,reason_sha256) '
        "VALUES(%s,%s,%s,%s,'active',%s,%s,%s)",(scope_id,candidate.qualification_id,epoch,candidate.generation,*evidence))
    conn.execute("UPDATE spine.inference_qualification_heads SET authorization_epoch=%s,candidate_generation=%s,state='active' "
        'WHERE scope_id=%s AND qualification_id=%s',(epoch,candidate.generation,scope_id,candidate.qualification_id))
    return epoch


def activate_fictional_configuration(conn, *, tenant_id, scope_id, stage, configuration_id,
                                     qualification_id, expected_epoch):
    _require(type(stage) is str and stage in STAGES and type(configuration_id) is UUID
             and type(qualification_id) is UUID and type(expected_epoch) is int and expected_epoch>=0)
    _enter(conn,tenant_id,scope_id); _issuer(conn,scope_id)
    conn.execute('SELECT spine.lock_fictional_inference_routing(%s)',(scope_id,))
    conn.execute('INSERT INTO spine.inference_configuration_heads(scope_id,stage) VALUES(%s,%s) ON CONFLICT DO NOTHING',
                 (scope_id,stage))
    head=conn.execute('SELECT configuration_epoch FROM spine.inference_configuration_heads '
        'WHERE scope_id=%s AND stage=%s FOR UPDATE NOWAIT',(scope_id,stage)).fetchone()
    _require(head==(expected_epoch,))
    q=conn.execute('SELECT candidate_generation,state FROM spine.inference_qualification_heads '
        'WHERE scope_id=%s AND qualification_id=%s FOR SHARE NOWAIT',(scope_id,qualification_id)).fetchone()
    _require(q is not None and q[1]=='active')
    routing_id,manifest=_configured(conn,scope_id,configuration_id)
    _require(manifest.scope.stage==stage); _route_matches(conn,stage,routing_id,manifest)
    row=conn.execute('SELECT configuration_id,envelope_bytes FROM spine.inference_qualifications '
        'WHERE scope_id=%s AND qualification_id=%s AND candidate_generation=%s',
        (scope_id,qualification_id,q[0])).fetchone()
    _require(row is not None and row[0]==configuration_id)
    candidate,_=_envelope(row[1]); values.require_manifest_binding(candidate,manifest)
    _require((candidate.qualification_id,candidate.generation)==(qualification_id,q[0]))
    epoch=expected_epoch+1
    conn.execute('INSERT INTO spine.inference_configuration_transitions '
        '(scope_id,stage,configuration_epoch,configuration_id,qualification_id) VALUES(%s,%s,%s,%s,%s)',
        (scope_id,stage,epoch,configuration_id,qualification_id))
    conn.execute('UPDATE spine.inference_configuration_heads SET configuration_epoch=%s,configuration_id=%s,qualification_id=%s '
        'WHERE scope_id=%s AND stage=%s',(epoch,configuration_id,qualification_id,scope_id,stage))
    return epoch


def withdraw_fictional_qualification(conn, *, tenant_id, scope_id, qualification_id, expected_epoch, reason_evidence):
    _require(type(qualification_id) is UUID and type(expected_epoch) is int and expected_epoch>0)
    evidence=_artifact(reason_evidence)
    _enter(conn,tenant_id,scope_id); _issuer(conn,scope_id)
    conn.execute('SELECT spine.lock_fictional_inference_routing(%s)',(scope_id,))
    linked=conn.execute('SELECT stage FROM spine.inference_configuration_heads '
        'WHERE scope_id=%s AND qualification_id=%s',(scope_id,qualification_id)).fetchall()
    _issuer_stages(conn,scope_id,[r[0] for r in linked])
    row=conn.execute('SELECT authorization_epoch,candidate_generation,state FROM spine.inference_qualification_heads '
        'WHERE scope_id=%s AND qualification_id=%s FOR UPDATE NOWAIT',(scope_id,qualification_id)).fetchone()
    _require(row is not None and row[0]==expected_epoch and row[2]=='active')
    epoch=expected_epoch+1
    conn.execute('INSERT INTO spine.inference_qualification_transitions '
        '(scope_id,qualification_id,authorization_epoch,candidate_generation,state,reason_name,reason_version,reason_sha256) '
        "VALUES(%s,%s,%s,%s,'withdrawn',%s,%s,%s)",(scope_id,qualification_id,epoch,row[1],*evidence))
    conn.execute("UPDATE spine.inference_qualification_heads SET authorization_epoch=%s,state='withdrawn' "
        'WHERE scope_id=%s AND qualification_id=%s',(epoch,scope_id,qualification_id))
    return epoch


@dataclass(frozen=True,slots=True,repr=False)
class FictionalCurrentQualification:
    """Observed locked fictional state, not an eligible/verified dispatch token."""
    scope_id: UUID
    stage: str
    configuration_id: UUID
    configuration_epoch: int
    authorization_epoch: int
    candidate_generation: int
    routing_revision: int
    routing_id: int
    manifest: values.BackendManifestCandidate
    qualification: values.QualificationCandidate
    signature: values.UnverifiedSignature
    verifier_evidence: values.ArtifactRef
    evidence_kind: str
    checked_at_ms: int


def read_fictional_current_locked(conn, *, tenant_id, scope_id, stages):
    _require(type(stages) is tuple and 1<=len(stages)<=8
             and all(type(s) is str and s in STAGES for s in stages) and len(set(stages))==len(stages))
    _enter(conn,tenant_id,scope_id)
    ordered=sorted(stages)
    revision=conn.execute('SELECT spine.lock_fictional_inference_current(%s,%s::text[])',
                         (scope_id,ordered)).fetchone()[0]
    # One bounded read under the same complete head/routing locks. Each stage's
    # effective route keeps rank/authority/exact-step precedence and its tie-break.
    rows=conn.execute('SELECT h.stage,c.configuration_id,h.configuration_epoch,qh.authorization_epoch,'
        'qh.candidate_generation,c.routing_id,c.manifest_bytes,q.envelope_bytes,q.verifier_name,'
        'q.verifier_version,q.verifier_sha256,q.evidence_kind,qh.qualification_id,'
        'effective.routing_id,effective.provider,effective.model_id,effective.model_version '
        'FROM spine.inference_configuration_heads h JOIN spine.inference_configurations c '
        'ON c.scope_id=h.scope_id AND c.configuration_id=h.configuration_id '
        'JOIN spine.inference_qualification_heads qh ON qh.scope_id=h.scope_id AND qh.qualification_id=h.qualification_id '
        'JOIN spine.inference_qualifications q ON q.scope_id=qh.scope_id AND q.qualification_id=qh.qualification_id '
        'AND q.candidate_generation=qh.candidate_generation '
        'LEFT JOIN LATERAL (SELECT routing_id,provider,model_id,model_version FROM spine.ai_model_routing '
        "WHERE authority='FOUNDER_RATIFIED' AND rank=0 AND (step=h.stage OR step IS NULL) "
        'ORDER BY (step IS NULL),ratified_at DESC,routing_id DESC LIMIT 1) effective ON true '
        "WHERE h.scope_id=%s AND h.stage=ANY(%s::text[]) AND c.stage=h.stage AND qh.state='active' "
        'AND q.configuration_id=c.configuration_id ORDER BY h.stage',(scope_id,ordered)).fetchall()
    _require([v[0] for v in rows]==ordered)
    pending=[]
    for value in rows:
        stage,row,effective=value[0],value[1:13],value[13:]
        manifest=_manifest(row[5]); candidate,signature=_envelope(row[6])
        try:
            values.require_manifest_binding(candidate,manifest)
            verifier=values.ArtifactRef(*row[7:10])
        except values.CandidateRefused:
            raise QualificationUnavailable('Fictional stored qualification binding is unavailable.') from None
        _require(manifest.scope.stage==stage and (candidate.qualification_id,candidate.generation)==(row[11],row[3])
                 and row[10]=='fictional-unverified')
        # The same code allowlist and exact manifest endpoint remain mandatory;
        # the database route cannot grant a new provider or egress destination.
        _require(effective[0]==row[4])
        if effective[0] is None or effective[1] not in PROVIDERS:
            raise QualificationUnavailable('Fictional effective route is unavailable.')
        _require(effective[1:]==(manifest.requested_provider,manifest.requested_model_id,manifest.requested_model_version))
        spec=PROVIDERS[effective[1]]; settings=manifest.scope.settings
        _require((settings.host,settings.port,settings.path,settings.wire,settings.tls)==
                 (spec.host,spec.port,spec.path,spec.wire,True))
        pending.append((stage,row,manifest,candidate,signature,verifier))
    # Fresh database wall time after all waits and canonical parsing; no cached
    # permission survives this owner or replaces a later accepted-use check.
    now=conn.execute('SELECT floor(extract(epoch FROM clock_timestamp())*1000)::bigint').fetchone()[0]
    result=[]
    for stage,row,manifest,candidate,signature,verifier in pending:
        _require(candidate.not_before_ms<=now<candidate.expires_at_ms)
        result.append(FictionalCurrentQualification(scope_id,stage,row[0],row[1],row[2],row[3],
            revision,row[4],manifest,candidate,signature,verifier,row[10],now))
    return tuple(result)
