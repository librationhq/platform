"""Complete scoped raw observations, independent of evaluator result-selected IDs.
SOURCE ONLY. Actual future imports/connections require different review.
"""
from __future__ import annotations
import json
from contextlib import contextmanager
from datetime import datetime,timedelta
import hashlib
from uuid import UUID
from psycopg import rows
from psycopg.pq import TransactionStatus

class FixtureReadiness(RuntimeError):
    pass

def canon(value):
    if isinstance(value,UUID):return str(value)
    if isinstance(value,memoryview):return bytes(value)
    if isinstance(value,dict):return {k:canon(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return tuple(canon(v) for v in value)
    return value

def one(conn,statement,params=()):
    with conn.cursor(row_factory=rows.dict_row) as cur:
        cur.execute(statement,params);r=cur.fetchone()
        if r is None or cur.fetchone() is not None:raise FixtureReadiness('RET1_QUERY_CARDINALITY')
        return canon(r)

def all_rows(conn,statement,params=()):
    with conn.cursor(row_factory=rows.dict_row) as cur:
        cur.execute(statement,params)
        return [canon(r) for r in cur.fetchall()]

@contextmanager
def snapshot(conn):
    if conn.closed:raise FixtureReadiness('RET1_QUERY_CLOSED')
    if conn.info.transaction_status==TransactionStatus.IDLE:
        with conn.transaction():
            conn.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
            yield conn
    elif conn.info.transaction_status==TransactionStatus.INTRANS:
        # A caller-owned mutation snapshot must retain that transaction; never
        # commit it or silently change isolation. The caller proves its locks.
        yield conn
    else:raise FixtureReadiness('RET1_QUERY_TRANSACTION')

# Expected arithmetic is independent witness arithmetic, not actual evaluator.
def union_duration(intervals,origin,instant):
    spans=sorted((max(origin,a),min(instant,b or instant)) for a,b in intervals
                 if min(instant,b or instant)>max(origin,a))
    total=timedelta();start=end=None
    for a,b in spans:
        if start is None:start,end=a,b
        elif a<=end:end=max(end,b)
        else:total+=end-start;start,end=a,b
    return total+(end-start if start is not None else timedelta())

def controlled_adverse(subject,head,tenant):
    proof=subject.adverse_provenance
    if proof is None:return False
    required={'kind','tenant_id','report_id','column','before_head','after_head','restored','construction'}
    if type(proof) is not dict or set(proof)!=required:raise FixtureReadiness('RET1_ADVERSE_PROVENANCE_SCHEMA')
    if proof['restored']:return False
    if proof['tenant_id']!=str(tenant) or proof['report_id']!=subject.report_id or proof['after_head']!=head:
        raise FixtureReadiness('RET1_ADVERSE_PROVENANCE_IDENTITY')
    prior=proof['before_head'];expected=dict(prior)
    if proof['kind']=='projection' and proof['column']=='projected_deadline':
        expected['projected_deadline']=prior['projected_deadline']+timedelta(microseconds=1)
    elif proof['kind']=='revision' and proof['column']=='revision':expected['revision']=prior['revision']+1
    elif proof['kind']=='interval_authority' and proof['column']=='scope_act_id' and prior['scope_act_id'] is not None:expected['scope_act_id']=None
    elif proof['kind']=='missing_scope' and proof['column']=='scope_act_id' and proof['construction']=='native_birth_without_scope' and prior['scope_act_id'] is None:pass
    else:raise FixtureReadiness('RET1_ADVERSE_PROVENANCE_SELECTOR')
    if expected!=head:raise FixtureReadiness('RET1_ADVERSE_PROVENANCE_MUTATION')
    return True

class QueryObserver:
    def __init__(self,*,case):self.case=case

    def source_rows(self,conn,subject):
        report=one(conn,'SELECT r.*,r.provenance::text AS provenance_lexical FROM spine.reports r WHERE tenant_id=%s AND report_id=%s',(self.case.tenant,subject.report_id))
        heads=all_rows(conn,'SELECT s.* FROM retention_private.sources s WHERE s.tenant_id=%s AND s.card_id=%s AND coalesce(s.person_ref,\'anonymous\')=coalesce(%s,\'anonymous\') ORDER BY s.report_id',(self.case.tenant,report['card_id'],report['reporter_ref']))
        selected=[r for r in heads if r['report_id']==report['report_id']]
        if not selected and subject.path=='legacy':return report,None,heads,None,None,None
        if len(selected)!=1:raise FixtureReadiness('RET1_NATIVE_SOURCE_UNAVAILABLE')
        head=selected[0]
        receipt=one(conn,'SELECT * FROM retention_private.receipts WHERE tenant_id=%s AND receipt_id=%s',(self.case.tenant,head['receipt_id']))
        policy=all_rows(conn,'SELECT * FROM retention_private.policies WHERE tenant_id=%s AND policy_id=%s',(self.case.tenant,head['policy_id']))
        act=all_rows(conn,'SELECT * FROM retention_private.acts WHERE tenant_id=%s AND act_id=%s',(self.case.tenant,head['scope_act_id']))
        return report,head,heads,receipt,policy[0] if policy else None,act[0] if act else None

    def _history(self,conn,card,person):
        # The complete physical slice is established by actual report/card/
        # person membership, not a list copied from a performer result.
        query={
          'receipt':('SELECT x.receipt_id::text AS id,row_to_json(x)::text AS raw FROM retention_private.receipts x JOIN retention_private.sources s ON s.tenant_id=x.tenant_id AND s.receipt_id=x.receipt_id WHERE s.tenant_id=%s AND s.card_id=%s AND coalesce(s.person_ref,\'anonymous\')=coalesce(%s,\'anonymous\') ORDER BY x.receipt_id',(self.case.tenant,card,person)),
          'resolution':('SELECT x.resolution_id::text AS id,row_to_json(x)::text AS raw FROM retention_private.resolutions x JOIN spine.reports r ON r.tenant_id=x.tenant_id AND r.report_id=x.report_id WHERE r.tenant_id=%s AND r.card_id=%s AND coalesce(r.reporter_ref,\'anonymous\')=coalesce(%s,\'anonymous\') ORDER BY x.resolution_id',(self.case.tenant,card,person)),
          'transfer':('SELECT x.claim_id::text AS id,row_to_json(x)::text AS raw FROM spine.overflow_transfers x JOIN spine.reports r ON r.tenant_id=x.tenant_id AND r.report_id=x.report_id WHERE r.tenant_id=%s AND r.card_id=%s AND coalesce(r.reporter_ref,\'anonymous\')=coalesce(%s,\'anonymous\') ORDER BY x.claim_id',(self.case.tenant,card,person)),
          'commitment':('SELECT x.run_id::text AS id,row_to_json(x)::text AS raw FROM spine.ai_runs x JOIN spine.ai_prose p ON p.tenant_id=x.tenant_id AND p.run_id=x.run_id WHERE p.tenant_id=%s AND p.card_id=%s AND coalesce(p.person_ref,\'anonymous\')=coalesce(%s,\'anonymous\') ORDER BY x.run_id',(self.case.tenant,card,person)),
          'retention_event':('SELECT x.staging_id::text AS id,row_to_json(x)::text AS raw FROM spine.event_staging x WHERE x.tenant_id=%s AND x.card_id=%s AND x.literal LIKE \'retention.%%\' ORDER BY x.staging_id',(self.case.tenant,card)),
        }
        out={}
        for family,(sql,args) in query.items():
            rs=all_rows(conn,sql,args)
            if len({r['id'] for r in rs})!=len(rs):raise FixtureReadiness('RET1_HISTORY_DUPLICATE')
            out[family]={r['id']:r['raw'].encode('utf-8') for r in rs}
        return out

    def members(self,conn,subject):
        report,head,heads,receipt,policy,act=self.source_rows(conn,subject)
        if head is None:return self.legacy_members(conn,subject,report)
        tenant=self.case.tenant;card=report['card_id'];person=report['reporter_ref']
        if act is None or act['scope_person']!=person or act['scope_kind']!='SINGLE_SEGMENT':
            # Missing scope is not a fabricated SINGLE_SEGMENT positive. Raw
            # observed members still come from the actual physical report row.
            scope_kind=None
        else:scope_kind=act['scope_kind']
        reports=all_rows(conn,'SELECT r.*,r.provenance::text AS provenance_lexical FROM spine.reports r WHERE tenant_id=%s AND card_id=%s AND coalesce(reporter_ref,\'anonymous\')=coalesce(%s,\'anonymous\') ORDER BY report_id',(tenant,card,person))
        keys=all_rows(conn,'SELECT k.* FROM spine.dek_registry k WHERE tenant_id=%s AND card_id=%s AND coalesce(person_ref,\'anonymous\')=coalesce(%s,\'anonymous\') AND data_class IN (\'report_content\',\'ai_prose\') ORDER BY dek_id',(tenant,card,person))
        prose=all_rows(conn,'SELECT p.*,p.prose::text AS storage_lexical,r.output,r.source_refs FROM spine.ai_prose p JOIN spine.ai_runs r ON r.tenant_id=p.tenant_id AND r.run_id=p.run_id WHERE p.tenant_id=%s AND p.card_id=%s AND coalesce(p.person_ref,\'anonymous\')=coalesce(%s,\'anonymous\') ORDER BY p.run_id',(tenant,card,person))
        births=all_rows(conn,"SELECT b.report_id,b.received_staging_id FROM retention_private.ordinary_births b JOIN spine.reports r USING(tenant_id,report_id) WHERE r.tenant_id=%s AND r.card_id=%s AND coalesce(r.reporter_ref,'anonymous')=coalesce(%s,'anonymous') UNION ALL SELECT t.report_id,t.received_staging_id FROM spine.overflow_transfers t JOIN spine.reports r USING(tenant_id,report_id) WHERE r.tenant_id=%s AND r.card_id=%s AND coalesce(r.reporter_ref,'anonymous')=coalesce(%s,'anonymous') ORDER BY report_id",(tenant,card,person,tenant,card,person))
        bmap={}
        for birth in births:
            if birth['report_id'] in bmap:raise FixtureReadiness('RET1_NATIVE_BIRTH_DUPLICATE')
            bmap[birth['report_id']]=birth['received_staging_id']
        if set(bmap)!={r['report_id'] for r in reports} or any(x is None for x in bmap.values()):
            raise FixtureReadiness('RET1_NATIVE_BIRTH_UNAVAILABLE')
        rmap={}
        for r in reports:
            event=one(conn,"SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s AND card_id=%s AND literal='report.received'",(tenant,bmap[r['report_id']],card))
            commitment=event['payload'].get('content_commitment')
            if commitment is None:raise FixtureReadiness('RET1_SOURCE_COMMITMENT_UNAVAILABLE')
            rmap[r['report_id']]={**r,'body':r['content_text'],'commitment':commitment,
                                 'received_staging_id':bmap[r['report_id']]}
        kmap={k['dek_id']:{**k,'wrapped':bytes(k['wrapped_dek'])} for k in keys}
        lineage=all_rows(conn,"SELECT l.*,p.policy_ref,p.policy_version,q.first_received_at FROM retention_private.report_prose_lineage l JOIN retention_private.policies p USING(tenant_id,policy_id) JOIN retention_private.receipts q USING(tenant_id,receipt_id) JOIN spine.reports r ON r.tenant_id=l.tenant_id AND r.report_id=l.report_id WHERE r.tenant_id=%s AND r.card_id=%s AND coalesce(r.reporter_ref,'anonymous')=coalesce(%s,'anonymous') ORDER BY l.run_id",(tenant,card,person))
        lmap={x['run_id']:x for x in lineage}
        if len(lmap)!=len(lineage) or set(lmap)!={x['run_id'] for x in prose}:
            raise FixtureReadiness('RET1_DERIVED_VINTAGE_UNAVAILABLE')
        pmap={}
        for item in prose:
            old=lmap[item['run_id']];commitment=item['output'].get('_prose_commitment')
            if commitment is None:raise FixtureReadiness('RET1_PROSE_COMMITMENT_UNAVAILABLE')
            # JSON scaffolding {} is semantically empty, with its exact lexical
            # store retained separately. Never delete a raw storage field.
            pmap[item['run_id']]={**item,'body':'' if item['prose']=={} else item['storage_lexical'],
                'commitment':commitment,'dek_id':old['prose_dek_id'],'clock_id':old['clock_id'],
                'origin':old['first_received_at'],'policy_ref':old['policy_ref'],
                'policy_version':old['policy_version'],'source_receipt_id':old['receipt_id'],
                'source_version':old['source_version'],'source_projection_at':old['source_projection_at'],
                'source_deadline':old['source_deadline'],'native_lineage':old,'report_id':old['report_id']}
        intervals=all_rows(conn,'SELECT i.*,a.actor_login,a.actor_ref,a.second_login,a.second_actor_ref,a.operation AS act_operation FROM retention_private.intervals i JOIN retention_private.acts a ON a.tenant_id=i.tenant_id AND a.act_id=i.act_id WHERE i.tenant_id=%s AND i.report_id=%s ORDER BY i.started_at,i.pause_id',(tenant,subject.report_id))
        toll=tuple((x['started_at'],x['ended_at']) for x in intervals if x['tolling'])
        versions=all_rows(conn,'SELECT v.* FROM retention_private.versions v JOIN spine.reports r ON r.tenant_id=v.tenant_id AND r.report_id=v.report_id WHERE r.tenant_id=%s AND r.card_id=%s AND coalesce(r.reporter_ref,\'anonymous\')=coalesce(%s,\'anonymous\') ORDER BY v.report_id,v.source_version',(tenant,card,person))
        clock=None
        if head['clock_id'] is not None:
            c=one(conn,'SELECT * FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s',(tenant,head['clock_id']))
            bridges=all_rows(conn,'SELECT * FROM spine.report_content_eligibility WHERE tenant_id=%s AND report_id=%s',(tenant,subject.report_id))
            if len(bridges)!=1:raise FixtureReadiness('RET1_BRIDGE_CARDINALITY')
            bridge=bridges[0]
            clock={'receipt_at':receipt['first_received_at'],'authorized_intervals':toll,
                   'projection_at':head['projection_at'],'intervals_at_projection_revision':toll,
                   'projection_revision':bridge['revision'],'bridge_deadline_at_projection':bridge['effective_deadline'],
                   'retained_source_versions':tuple((v['report_id'],v['source_version']) for v in versions),
                   'intentionally_mismatched':controlled_adverse(subject,head,self.case.tenant),
                    'adverse_provenance':subject.adverse_provenance,
                   'raw_clock':c,'raw_head':head,'raw_intervals':tuple(intervals),'raw_bridge':bridge}
        return {'reports':rmap,'prose':pmap,'keys':kmap,'clock':clock,
                'history':self._history(conn,card,person),
                'scope':{'tenant_id':tenant,'card_ids':(card,),'person_ref':person,'scope_act_id':head['scope_act_id'],'scope_kind':scope_kind}}

    def observation(self,conn,subject):
        report,head,heads,receipt,policy,act=self.source_rows(conn,subject)
        if head is None:return self.legacy_observation(conn,subject,report)
        m=self.members(conn,subject)
        instant=one(conn,'SELECT clock_timestamp() AS instant')['instant']
        e=one(conn,'SELECT * FROM retention_private.evaluate(%s::uuid,%s::uuid,%s::timestamptz)',(self.case.tenant,subject.report_id,instant))
        clock=m['clock'];duration=policy['lifetime'] if policy else None
        toll=union_duration(clock['authorized_intervals'],receipt['first_received_at'],instant) if clock else timedelta()
        # Running/remaining are observable witness arithmetic from retained facts;
        # deadline/clock_state are actual evaluator output kept independently.
        running=instant-receipt['first_received_at']-toll if clock else None
        remaining=max(duration-running,timedelta()) if duration is not None and running is not None else None
        key=m['keys'].get(head['source_dek_id'])
        stage={'staging_id':m['reports'][subject.report_id]['received_staging_id']}
        return {'tenant_id':self.case.tenant,'card_id':report['card_id'],'report_id':subject.report_id,
          'source_dek_id':head['source_dek_id'],'receipt_id':head['receipt_id'],'received_staging_id':stage['staging_id'],
          'source_version':head['source_version'],'policy_ref':None if policy is None else policy['policy_ref'],
          'policy_version':None if policy is None else policy['policy_version'],'scope':None if act is None else act['scope_kind'],
          'clock_id':head['clock_id'],'origin':receipt['first_received_at'],'as_of':instant,'projection_at':head['projection_at'],
          'stored_deadline':head['projected_deadline'],'deadline':e['deadline'],'running':running,'remaining':remaining,
          'intervals':() if clock is None else clock['authorized_intervals'],'revision':head['revision'],
          'eligibility':'UNOBSERVABLE' if e['clock_state']=='UNOBSERVABLE' or (clock is not None and clock['raw_head']['revision']!=clock['raw_bridge']['revision']) else 'WITHHELD' if e['clock_state']=='EXPIRED' or head['erasure_state']!='LIVE' else 'ELIGIBLE',
          'hold':'ACTIVE' if any(x['cause']=='hold' and x['ended_at'] is None for x in (() if clock is None else clock['raw_intervals'])) else 'NONE',
          'source_text':report['content_text'],'prose':tuple(m['prose'][k]['body'] for k in sorted(m['prose'])),
          'keys':tuple((k,m['keys'][k]['wrapped']) for k in sorted(m['keys'])),
          'source_commitment':m['reports'][subject.report_id]['commitment'],'history':m['history'],
          'responsibility':bool(head['resolution_id']),'sealed_event_id':None,'prose_ids':tuple(sorted(m['prose'])),
          'registry_ids':tuple(sorted(m['keys'])),'policy_artifact_sha256':None if policy is None else bytes(policy['artifact_sha256']).hex(),
          'policy_scope':None if policy is None else policy['scope'],'scope_act_id':head['scope_act_id'],'duration':duration,
          'erasure_resolution_id':head['erasure_resolution_id']}

    def legacy_members(self,conn,subject,report):
        tenant=self.case.tenant;card=report['card_id'];person=report['reporter_ref']
        event=one(conn,"SELECT * FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s AND card_id=%s AND literal='report.received'",(tenant,subject.legacy_stage_id,card))
        if event['payload']['_actor']!={'type':'human','ref':person} or event['payload']['provenance']!=report['provenance']:
            raise FixtureReadiness('RET1_LEGACY_NATIVE_STAGE_BINDING')
        commitment=event['payload'].get('content_commitment')
        if commitment is None:raise FixtureReadiness('RET1_LEGACY_COMMITMENT_ABSENT')
        reports=all_rows(conn,"SELECT r.*,r.provenance::text AS provenance_lexical FROM spine.reports r WHERE tenant_id=%s AND card_id=%s AND coalesce(reporter_ref,'anonymous')=coalesce(%s,'anonymous') ORDER BY report_id",(tenant,card,person))
        if len(reports)!=1 or reports[0]['report_id']!=subject.report_id:raise FixtureReadiness('RET1_LEGACY_SCOPE_MEMBERSHIP')
        keys=all_rows(conn,"SELECT * FROM spine.dek_registry WHERE tenant_id=%s AND card_id=%s AND coalesce(person_ref,'anonymous')=coalesce(%s,'anonymous') ORDER BY dek_id",(tenant,card,person))
        prose=all_rows(conn,"SELECT * FROM spine.ai_prose WHERE tenant_id=%s AND card_id=%s AND coalesce(person_ref,'anonymous')=coalesce(%s,'anonymous')",(tenant,card,person))
        if prose:raise FixtureReadiness('RET1_LEGACY_PROSE_VINTAGE_UNBOUND')
        return {'reports':{subject.report_id:{**reports[0],'body':report['content_text'],'commitment':commitment,'received_staging_id':subject.legacy_stage_id}},
            'prose':{},'keys':{k['dek_id']:{**k,'wrapped':bytes(k['wrapped_dek'])} for k in keys},'clock':None,
            'history':self._history(conn,card,person),'scope':{'tenant_id':tenant,'card_ids':(card,),'person_ref':person,'scope_act_id':None,'scope_kind':None}}

    def legacy_observation(self,conn,subject,report):
        m=self.legacy_members(conn,subject,report);instant=one(conn,'SELECT clock_timestamp() AS t')['t']
        return {'tenant_id':self.case.tenant,'card_id':report['card_id'],'report_id':subject.report_id,
            'source_dek_id':m['reports'][subject.report_id]['commitment']['dek_ref'],'receipt_id':None,
            'received_staging_id':subject.legacy_stage_id,'source_version':None,'policy_ref':None,'policy_version':None,
            'scope':None,'clock_id':None,'origin':None,'as_of':instant,'projection_at':None,'stored_deadline':None,
            'deadline':None,'running':None,'remaining':None,'intervals':(),'revision':None,'eligibility':'UNOBSERVABLE',
            'hold':'NONE','source_text':report['content_text'],'prose':(),'keys':tuple((k,m['keys'][k]['wrapped']) for k in sorted(m['keys'])),
            'source_commitment':m['reports'][subject.report_id]['commitment'],'history':m['history'],
            'responsibility':bool(subject.legacy_stage_id),'sealed_event_id':None,'prose_ids':(),'registry_ids':tuple(sorted(m['keys'])),
            'policy_artifact_sha256':None,'policy_scope':None,'scope_act_id':None,'duration':None,'erasure_resolution_id':None}

    def retained(self,conn,subject):
        return retained_tenant(conn,self.case.tenant)

def retained_tenant(conn,tenant):
        # Full tenant rows, independent of producer result IDs.
        out={}
        for name in ('principals','policies','receipts','ordinary_births','acts','resolutions','sources','versions','intervals','attempts','report_prose_lineage'):
            rs=all_rows(conn,'SELECT row_to_json(x)::text AS raw FROM retention_private.'+name+' x WHERE tenant_id=%s ORDER BY row_to_json(x)::text',(tenant,))
            out['private.'+name]=tuple(r['raw'].encode() for r in rs)
        for name in ('cards','reports','dek_registry','ai_runs','ai_prose','event_staging','intake_overflow','overflow_transfers','report_content_eligibility','retention_clocks','retention_pauses','legal_holds'):
            rs=all_rows(conn,'SELECT row_to_json(x)::text AS raw FROM spine.'+name+' x WHERE tenant_id=%s ORDER BY row_to_json(x)::text',(tenant,))
            out['spine.'+name]=tuple(r['raw'].encode() for r in rs)
        return out


def ack_effects(before,after,*,tenant,report,card,person,result,committed):
    """Independent complete retained comparison; result IDs cannot hide extras."""
    if set(before)!=set(after):raise FixtureReadiness('RET1_ACK_TABLE_SET_DRIFT')
    if not committed:
        if before!=after:raise FixtureReadiness('RET1_ACK_ABORT_RETAINED_DRIFT')
        return {'replay_count':len(set(after['private.attempts'])-set(before['private.attempts'])),
                'new_origin_count':sum(len(set(after[f])-set(before[f])) for f in ('private.receipts','private.ordinary_births','spine.retention_clocks')),
                'added':{},'changed':{}}
    added={};changed={}
    additions={'private.acts':'act_id','private.attempts':'attempt_id','private.resolutions':'resolution_id','spine.event_staging':'staging_id'}
    mutable={'private.sources':{'revision','resolution_id','erasure_resolution_id','erasure_state'},
        'spine.report_content_eligibility':{'revision','resolution_id','erasure_resolution_id','erasure_state','clock_state'},
        'spine.reports':{'content_text'},'spine.ai_prose':{'prose'},'spine.dek_registry':{'wrapped_dek','shredded_at'}}
    ids={'private.sources':'report_id','spine.report_content_eligibility':'report_id','spine.reports':'report_id',
         'spine.ai_prose':'run_id','spine.dek_registry':'dek_id',**additions}
    for family in before:
        old=[json.loads(x) for x in before[family]];new=[json.loads(x) for x in after[family]]
        if family not in additions and family not in mutable:
            if old!=new:raise FixtureReadiness('RET1_ACK_UNPERMITTED_RETAINED_CHANGE')
            continue
        key=ids[family];a={r[key]:r for r in old};b={r[key]:r for r in new}
        if len(a)!=len(old) or len(b)!=len(new) or not set(a)<=set(b):raise FixtureReadiness('RET1_ACK_MEMBER_LOSS_OR_DUPLICATE')
        extra=set(b)-set(a)
        if family in additions:
            if len(extra)!=1:raise FixtureReadiness('RET1_ACK_EXTRA_OPERATION_ID')
            if any(a[k]!=b[k] for k in a):raise FixtureReadiness('RET1_ACK_OLD_HISTORY_MUTATED')
            added[family]=tuple(b[k] for k in sorted(extra))
        elif extra:raise FixtureReadiness('RET1_ACK_NEW_MEMBER_OR_ORIGIN')
        deltas=[]
        for k in a:
            if a[k]==b[k]:continue
            if family not in mutable:raise FixtureReadiness('RET1_ACK_HISTORY_REPLACEMENT')
            x,y=a[k],b[k]
            if x.get('tenant_id')!=str(tenant) or (family!='spine.report_content_eligibility' and x.get('card_id')!=str(card)):raise FixtureReadiness('RET1_ACK_FOREIGN_MUTATION')
            if family in ('private.sources','spine.report_content_eligibility'):
                if x['report_id']!=str(report) or y['revision']!=x['revision']+1 or y['resolution_id']!=result['resolution_id'] or y['erasure_resolution_id']!=result['resolution_id'] or y['erasure_state']!='LAWFULLY_CLOCK_ERASED':raise FixtureReadiness('RET1_ACK_HEAD_ERASURE_IDENTITY')
                if family=='spine.report_content_eligibility' and y['clock_state']!='EXPIRED':raise FixtureReadiness('RET1_ACK_BRIDGE_CLOCK')
            elif family=='spine.reports':
                if x['report_id']!=str(report) or not x['content_text'] or y['content_text']!='':raise FixtureReadiness('RET1_ACK_REPORT_SCRUB')
            elif family=='spine.ai_prose':
                if x.get('person_ref')!=person or not x['prose'] or y['prose']!={}:raise FixtureReadiness('RET1_ACK_PROSE_SCRUB')
            else:
                if x.get('person_ref')!=(person or 'anonymous') or x['data_class'] not in ('report_content','ai_prose') or not x['wrapped_dek'] or y['wrapped_dek']!='\\x' or y['shredded_at'] is None:raise FixtureReadiness('RET1_ACK_KEY_SCRUB')
            stable=set(x)-mutable[family]
            if set(x)!=set(y) or any(x[z]!=y[z] for z in stable):raise FixtureReadiness('RET1_ACK_UNPERMITTED_FIELD_CHANGE')
            deltas.append((k,x,y))
        if family in mutable:
            if not deltas:raise FixtureReadiness('RET1_ACK_REQUIRED_EFFECT_ABSENT')
            changed[family]=tuple(deltas)
    a=added['private.acts'][0];attempt=added['private.attempts'][0];res=added['private.resolutions'][0];event=added['spine.event_staging'][0]
    if attempt['attempt_id']!=result['attempt_id'] or attempt['resolution_id']!=result['resolution_id'] or attempt['staging_id']!=result['staging_id'] or attempt['status']!='PREPARED' or attempt['source_version']!=result['source_version'] or attempt['revision']!=result['revision']:raise FixtureReadiness('RET1_ACK_ATTEMPT_IDENTITY')
    if attempt['act_id']!=a['act_id'] or a['operation']!='ERASE' or a['report_id']!=str(report) or a['source_version']!=result['source_version']:raise FixtureReadiness('RET1_ACK_ACT_IDENTITY')
    if res['resolution_id']!=result['resolution_id'] or res['report_id']!=str(report) or res['act_id']!=a['act_id'] or res['operation']!='ERASE' or res['staging_id']!=result['staging_id']:raise FixtureReadiness('RET1_ACK_RESOLUTION_IDENTITY')
    if event['staging_id']!=result['staging_id'] or event['card_id']!=str(card) or event['literal']!='retention.shredded' or event['payload']['report_id']!=str(report) or event['payload']['act_id']!=a['act_id']:raise FixtureReadiness('RET1_ACK_EVENT_IDENTITY')
    origins=sum(len(set(after[f])-set(before[f])) for f in ('private.receipts','private.ordinary_births','spine.retention_clocks'))
    return {'replay_count':len(added['private.attempts'])-1,'new_origin_count':origins,'added':added,'changed':changed}
