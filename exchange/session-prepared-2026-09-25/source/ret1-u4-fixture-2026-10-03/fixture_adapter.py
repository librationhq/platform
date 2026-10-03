"""Independent real RET1/U4 fixture commands. SOURCE ONLY / UNRUN.

This adapter refuses specifically unbound adverse/fault suppliers before their
setup. It never converts missing setup or product failure into behavioral red.
The SQL successor and all native transport must receive different review first.
"""
from __future__ import annotations
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import timedelta
import hashlib
import types
import json
import os
from pathlib import Path
import sys
import time
from threading import Thread,Event
from uuid import uuid4
import psycopg
from psycopg import sql
from psycopg.conninfo import make_conninfo,conninfo_to_dict
from psycopg.pq import TransactionStatus
from packages.spine.intake import damper
from packages.spine.retention import authority,lifecycle
from packages.spine.understand import runs

SCHEDULE_SHA256='a358116ce60703b29f80e5e4b914daf5b303edd4ba449179b44b454ea58b61d8'
SQL_R2_SHA256='9ac2ae9518f10b79ccac435f24e7f2eb93a78132f2867a5d1ac1ef7054245432'
REFUSED_SQL_SHA256='5403b7b9d7bea4a8c612c72623b13c8d018cf77536128434ce1c24b2a1638190'

class AdapterReadiness(RuntimeError):
    pass

@dataclass
class Subject:
    report_id:str
    card_id:str
    path:str
    source_marker:str
    negative_kind:str|None=None
    last_result:dict|None=None
    legacy_stage_id:str|None=None
    adverse_provenance:dict|None=None


def _pairs(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise AdapterReadiness('RET1_BINDING_DUPLICATE')
        result[k]=v
    return result


def _pin(ref):
    if type(ref) is not dict or set(ref)!={'path','sha256'}:
        raise AdapterReadiness('RET1_SOURCE_REF_UNBOUND')
    p=Path(ref['path'])
    if not p.is_absolute() or p.resolve(strict=True)!=p or any(x.is_symlink() for x in (p,*p.parents)) or not p.is_file():raise AdapterReadiness('RET1_SOURCE_TYPE')
    raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=ref['sha256']:raise AdapterReadiness('RET1_SOURCE_DRIFT')
    return raw


def _support(ref,name):
    raw=_pin(ref)
    p=Path(ref['path'])
    if not p.is_absolute() or p.resolve(strict=True)!=p or any(x.is_symlink() for x in (p,*p.parents)):
        raise AdapterReadiness('RET1_SUPPORT_CANONICAL_PATH')
    if name in sys.modules:raise AdapterReadiness('RET1_SUPPORT_ALREADY_LOADED')
    module=types.ModuleType(name);module.__file__=str(p);module.__package__=''
    sys.modules[name]=module
    try:exec(compile(raw,str(p),'exec'),module.__dict__)
    except BaseException:
        if sys.modules.get(name) is module:sys.modules.pop(name)
        raise
    return module


class ReportFixture:
    def __init__(self,*,case):
        self.case=case;self.subjects=[];self.owned_connections=[];self.roles=[];self.restorations=[];self.support_modules=[]
        case.addCleanup(self.close)
        path=os.environ.get('RET1_FIXTURE_BINDINGS');digest=os.environ.get('RET1_FIXTURE_BINDINGS_SHA256')
        if not path or not digest:raise AdapterReadiness('RET1_FIXTURE_BINDINGS_UNBOUND')
        config=json.loads(_pin({'path':path,'sha256':digest}),object_pairs_hook=_pairs)
        if type(config) is not dict or set(config)!={'version','query_source','driver_source','schedule','sql_successor','legacy_seed','ack_source'} or type(config['version']) is not int or config['version']!=1:
            raise AdapterReadiness('RET1_FIXTURE_BINDINGS_SCHEMA')
        if config['schedule']['sha256']!=SCHEDULE_SHA256 or config['sql_successor']['sha256']!=SQL_R2_SHA256:
            raise AdapterReadiness('RET1_LITERAL_PRODUCT_BINDING_UNBOUND')
        _pin(config['sql_successor'])
        # Exact bytes alone do not make SQL R2 accepted. The future dispatch
        # must bind its independent source verdict and actual installer receipt.
        self.schedule=_pin(config['schedule']);self.doc=json.loads(self.schedule,object_pairs_hook=_pairs)
        unique=uuid4().hex
        self.query=_support(config['query_source'],'_ret1_query_'+unique);self.support_modules.append(self.query)
        self.driver=_support(config['driver_source'],'_ret1_driver_'+unique);self.support_modules.append(self.driver)
        self.ack=_support(config['ack_source'],'_ret1_ack_'+unique);self.support_modules.append(self.ack)
        self.observer=self.query.QueryObserver(case=case)
        self.selection=None;self.acts={};self.legacy_rows=[];self.c27=None;self.last_erase=None;self.transfer_traces={}
        self.auxiliary_tenants=[]
        seed_ref=getattr(case,'ret1_legacy_seed_ref',config['legacy_seed'])
        if seed_ref is not None:
            seed=json.loads(_pin(seed_ref),object_pairs_hook=_pairs)
            if seed.get('version')!=1 or seed.get('basis')!='fixed-main-before-successor' or seed.get('tenant_id')!=str(case.tenant):
                raise AdapterReadiness('RET1_LEGACY_CASE_TENANT_BINDING')
            self.legacy_rows=list(seed['rows'])
        self.case.assert_runtime_principal(case.app)
        session=self.query.one(case.app,'SELECT SESSION_USER AS session_user,current_user AS current_user')
        if session['session_user']!=case.runtime_login or session['current_user']!='spine_app':
            raise AdapterReadiness('RET1_RUNTIME_IDENTITY')
        for purpose in ('INGRESS','WORKER'):
            self.query.one(case.owner,'SELECT spine.provision_retention_principal(%s::uuid,%s::name,%s::text,%s::text) AS id',
                           (case.tenant,case.runtime_login,'fictional-runtime-'+unique,purpose))
        self.op1=self._operator('fictional-operator-first-'+unique)
        self.op2=self._operator('fictional-operator-second-'+unique)

    def _operator(self,actor):
        name='ret1_op_'+uuid4().hex
        # This is a new LOGIN, not SET ROLE on the installer session.
        self.case.owner.execute(sql.SQL('CREATE ROLE {} LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD {}').format(sql.Identifier(name),sql.Literal('fictional-test')))
        oid=self.case.owner.execute('SELECT oid FROM pg_roles WHERE rolname=%s',(name,)).fetchone()[0]
        self.roles.append((name,oid))
        self.case.owner.execute(sql.SQL('GRANT spine_app TO {}').format(sql.Identifier(name)))
        self.query.one(self.case.owner,"SELECT spine.provision_retention_principal(%s::uuid,%s::name,%s::text,'OPERATOR'::text) AS id",(self.case.tenant,name,actor))
        # Preserve qualified fixture host/port/database; only credentials and
        # active runtime role differ from that actually bound DSN.
        from packages.spine.tests import db_util
        conn=psycopg.connect(make_conninfo(db_util.DSN,user=name,password='fictional-test',options='-c role=spine_app'),autocommit=True)
        self.owned_connections.append(conn)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)",(self.case.tenant,))
        role=self.query.one(conn,'SELECT SESSION_USER AS login,current_user AS runtime,r.rolsuper,r.rolbypassrls,r.rolcreatedb,r.rolcreaterole,r.rolreplication FROM pg_roles r WHERE r.rolname=SESSION_USER')
        if role['login']!=name or role['runtime']!='spine_app' or any(role[k] for k in ('rolsuper','rolbypassrls','rolcreatedb','rolcreaterole','rolreplication')):
            raise AdapterReadiness('RET1_OPERATOR_AUTHENTICATION')
        return conn

    def close(self):
        failures=[]
        for restore in reversed(self.restorations):
            try:restore()
            except BaseException as error:failures.append(type(error).__name__)
        self.restorations=[]
        for module in self.support_modules:
            if sys.modules.get(module.__name__) is module:sys.modules.pop(module.__name__)
        self.support_modules=[]
        for conn in reversed(self.owned_connections):
            try:
                if not conn.closed:conn.close()
            except BaseException as error:failures.append(type(error).__name__)
        self.owned_connections=[]
        for name,oid in reversed(self.roles):
            try:
                rows=self.case.owner.execute('SELECT oid FROM pg_roles WHERE rolname=%s',(name,)).fetchall()
                if rows!=[(oid,)]:raise AdapterReadiness('RET1_ROLE_CUSTODY_CHANGED')
                self.case.owner.execute(sql.SQL('DROP ROLE {}').format(sql.Identifier(name)))
                self.roles.remove((name,oid))
            except BaseException as error:failures.append(type(error).__name__)
        if failures:raise AdapterReadiness('RET1_FIXTURE_CLEANUP_FAILED:'+','.join(failures))

    def _install(self,selection):
        if selection=='missing':
            if self.selection is not None:raise AdapterReadiness('RET1_MISSING_POLICY_REQUIRES_NEW_TENANT')
            return
        if selection not in ('campus','exercise'):raise AdapterReadiness('RET1_POLICY_SELECTION')
        if self.selection is not None:
            if self.selection!=selection:raise AdapterReadiness('RET1_POLICY_SELECTION_REQUIRES_NEW_TENANT')
            return
        context={'campus':'FICTIONAL_CAMPUS','exercise':'FICTIONAL_EXERCISE'}[selection]
        self.query.one(self.case.owner,'SELECT spine.install_report_policy(%s::uuid,%s::text,%s::text) AS id',
                       (self.case.tenant,self.schedule.decode('utf-8'),context))
        self.selection=selection

    def policy_binding(self,selection):
        if selection not in ('campus','exercise'):raise AdapterReadiness('RET1_POLICY_SELECTION')
        definition=self.doc if selection=='campus' else self.doc['exercise']
        return {'ref':definition['policy_ref'],'version':definition['policy_version'],
                'scope':self.doc['scope'],'artifact_bytes':self.schedule,'sha256':SCHEDULE_SHA256}

    def birth(self,*,policy='campus',scope='authorized',path='immediate'):
        if path=='legacy':
            if not self.legacy_rows:raise AdapterReadiness('RET1_PREINSTALL_CASE_ALLOCATION_UNBOUND')
            row=self.legacy_rows.pop(0)
            if row['tenant_id']!=str(self.case.tenant):raise AdapterReadiness('RET1_LEGACY_FOREIGN_CASE')
            subject=Subject(row['report_id'],row['card_id'],'legacy',row['source_marker'],legacy_stage_id=row['received_staging_id'])
            self.subjects.append(subject)
            # Never seat a current receipt/scope/clock on this old birth.
            return subject
        if path not in ('immediate','protected') or scope not in ('authorized','missing'):
            raise AdapterReadiness('RET1_BIRTH_SELECTOR')
        self._install(policy)
        marker='Fictional report source '+uuid4().hex
        if path=='immediate':
            self.case.wait_full_headroom()
            out=damper.submit_report(self.case.app,tenant_id=self.case.tenant,source_channel='web',
                reporter_ref='fictional-person-'+uuid4().hex,verification_tier='unverified',
                content_text=marker,provenance={'source':'web','chain':['fictional local lifecycle witness']})
            if out['disposition']!='admitted':raise AdapterReadiness('RET1_IMMEDIATE_SETUP_NOT_ADMITTED')
        else:
            self.case.wait_full_headroom()
            oid=str(self.case.real_overflow(text=marker,ref='fictional-person-'+uuid4().hex))
            self.case.wait_full_headroom()
            trace=[];metadata={};positive=[];deletes=[]
            steps={'claim_overflow':'CLAIMED','overflow_create_card':'CARD_READY','overflow_create_envelope':'ENVELOPE_READY',
                'overflow_record_report':'REPORT_READY','overflow_record_received':'RECEIVED_READY',
                'finish_overflow_report':'FINISHED_REPORT','register_completed_overflow_source':'SOURCE_FINALIZED'}
            def before(probe,query):
                if 'DELETE FROM spine.intake_overflow' in str(query):deletes.append(str(query))
            def fetched(probe,query,row):
                if row is None:return
                text=str(query)
                step=next((v for k,v in steps.items() if k in text),None)
                if step is None:return
                if not isinstance(row,tuple):raise AdapterReadiness('RET1_PROTECTED_NATIVE_ROW')
                xid=probe.connection.execute('SELECT pg_current_xact_id()::text').fetchone()[0]
                trace.append((step,probe.connection.info.backend_pid,xid))
                if step=='REPORT_READY':metadata['report_id']=str(row[2])
                if step=='RECEIVED_READY':metadata['stage_from_insert']=str(row[2])
                if step!='FINISHED_REPORT' and 'report_id' in metadata and not any(x[0]=='FINISHED_REPORT' for x in trace):
                    rows=probe.connection.execute('SELECT report_id FROM spine.report_content_eligibility WHERE tenant_id=%s AND report_id=%s',(self.case.tenant,metadata['report_id'])).fetchall()
                    positive.append(bool(rows))
            probe=self.driver.ConnectionProbe(self.case.app,before=before,fetched=fetched)
            outs=damper.drain_overflow(probe,tenant_id=self.case.tenant,source_channel='web',limit=1)
            if not any(x['kind']=='OWNER_COMMIT_ACK' for x in probe.trace.entries):raise AdapterReadiness('RET1_PROTECTED_OWNER_COMMIT_UNOBSERVED')
            trace.append(('COMMIT',self.case.app.info.backend_pid,trace[-1][2] if trace else None))
            matches=[x for x in outs if str(x['overflow_id'])==oid]
            if len(matches)!=1:raise AdapterReadiness('RET1_PROTECTED_SETUP_IDENTITY')
            out=matches[0]
            self.transfer_traces[str(out['report_id'])]={'trace':tuple(trace),'metadata':metadata,'positive_before_finished':any(positive),'raw_delete_count':len(deletes),'public_result':{'card_id':str(out['card_id']),'report_id':str(out['report_id'])}}
        subject=Subject(str(out['report_id']),str(out['card_id']),path,marker)
        self.subjects.append(subject)
        if scope=='authorized':self._scope(subject,operation='SCOPE',expected_version=1)
        else:
            h=self._head(subject)
            subject.adverse_provenance={'kind':'missing_scope','tenant_id':str(self.case.tenant),'report_id':subject.report_id,
                'column':'scope_act_id','before_head':dict(h),'after_head':dict(h),'restored':False,'construction':'native_birth_without_scope'}
        return subject

    def _head(self,subject):
        return self.query.one(self.case.owner,'SELECT * FROM retention_private.sources WHERE tenant_id=%s AND report_id=%s',(self.case.tenant,subject.report_id))

    def _act(self,subject,operation,*,cause=None,two=False,version=None):
        head=self._head(subject);version=head['source_version'] if version is None else version
        act=str(self.query.one(self.op1,'SELECT spine.propose_report_act(%s::uuid,%s::uuid,%s::bigint,%s::text,%s::text,%s::text,%s::text) AS id',
            (self.case.tenant,subject.report_id,version,operation,'SINGLE_SEGMENT',head['person_ref'],cause))['id'])
        if two:self.query.one(self.op2,'SELECT spine.approve_report_act(%s::uuid,%s::uuid) AS id',(self.case.tenant,act))
        return act

    def _scope(self,subject,*,operation,expected_version):
        act=self._act(subject,operation,version=expected_version)
        with self.op1.transaction():
            result=authority.correct_report_source(self.op1,tenant_id=self.case.tenant,report_id=subject.report_id,
                expected_source_version=expected_version,verified_scope_act_id=act)
        subject.last_result=result
        return result

    def correction(self,subject,*,expected_version):
        return self._scope(subject,operation='SOURCE_CORRECTION',expected_version=expected_version)

    def store(self,subject,*,marker,conn=None):
        self._record(subject,marker=marker,conn=conn)

    def _record(self,subject,*,marker,conn=None):
        if type(marker) is not str or not marker:raise AdapterReadiness('RET1_PROSE_FIXTURE_MARKER')
        # Genuine public parser and actual origin-selected private writer.
        return runs.record_step(conn or self.case.app,tenant_id=self.case.tenant,card_id=subject.card_id,
            step='u1',model_id='fictional-local-u1',model_version='v1',prompt='Fictional local typed witness',
            input_refs=['report:'+subject.report_id],source_refs=['report:'+subject.report_id],
            response={'rationale':marker,'confidence':0.75,'campus_relevant':True,
                      'emergency_like':False,'person_implicating':False,'category_hint':None})

    def observe(self,subject,*,conn=None):
        with self.query.snapshot(conn or self.case.owner) as current:return self.observer.observation(current,subject)

    def enumerate_members(self,subject,*,conn=None):
        with self.query.snapshot(conn or self.case.owner) as current:return self.observer.members(current,subject)

    def retained(self,subject):
        with self.query.snapshot(self.case.owner) as current:return self.observer.retained(current,subject)

    def control(self,subject,*,cause,action='start',act=None):
        if cause not in ('hold','discovery','restore','exit') or action not in ('start','close'):
            raise AdapterReadiness('RET1_CONTROL_SELECTOR')
        head=self._head(subject)
        if action=='start':
            prior=self.query.one(self.case.owner,'SELECT * FROM retention_private.evaluate(%s::uuid,%s::uuid,clock_timestamp())',(self.case.tenant,subject.report_id))
            if prior['clock_state']=='EXPIRED':
                raise AdapterReadiness('RET1_OVERDUE_RESPONSIBILITY_PRODUCT_BINDING_UNBOUND')
            token=self._act(subject,'HOLD_PLACE' if cause=='hold' else 'PAUSE',cause=cause,two=cause=='hold')
            with self.op1.transaction():
                if cause=='hold':
                    result=authority.place_source_hold(self.op1,tenant_id=self.case.tenant,report_id=subject.report_id,
                        expected_revision=head['revision'],scope_act_id=head['scope_act_id'],two_person_act_id=token)
                else:result=authority.pause_source(self.op1,tenant_id=self.case.tenant,report_id=subject.report_id,
                        expected_revision=head['revision'],act_id=token,cause=cause)
            intervals=self.query.all_rows(self.case.owner,'SELECT * FROM retention_private.intervals WHERE tenant_id=%s AND report_id=%s AND act_id=%s',(self.case.tenant,subject.report_id,token))
            if len(intervals)!=1:raise AdapterReadiness('RET1_CONTROL_INTERVAL_CARDINALITY')
            self.acts[token]={'cause':cause,'interval':intervals[0],'subject':subject,'result':result,'prior_resolution_id':head['resolution_id'],'prior_deadline':prior['deadline'],'prior_clock_state':prior['clock_state'],'close_act':None}
            return token
        if act not in self.acts or self.acts[act]['subject'] is not subject or self.acts[act]['cause']!=cause:
            raise AdapterReadiness('RET1_CONTROL_ACT_IDENTITY')
        old=self.acts[act]['interval'];token=self.acts[act]['close_act']
        if token is None:
            token=self._act(subject,'HOLD_LIFT' if cause=='hold' else 'RESUME',two=cause=='hold');self.acts[act]['close_act']=token
        with self.op1.transaction():
            if cause=='hold':result=authority.lift_source_hold(self.op1,tenant_id=self.case.tenant,report_id=subject.report_id,
                expected_revision=head['revision'],hold_id=old['hold_id'],two_person_act_id=token)
            else:result=authority.resume_source(self.op1,tenant_id=self.case.tenant,report_id=subject.report_id,
                expected_revision=head['revision'],act_id=token,pause_id=old['pause_id'])
        subject.last_result=result
        return act

    def close_all(self,subject):
        for token,entry in tuple(self.acts.items()):
            if entry['subject'] is subject:
                row=self.query.one(self.case.owner,'SELECT ended_at FROM retention_private.intervals WHERE tenant_id=%s AND pause_id=%s',(self.case.tenant,entry['interval']['pause_id']))
                if row['ended_at'] is None:self.control(subject,cause=entry['cause'],action='close',act=token)

    def erase(self,subject,*,conn=None):
        head=self._head(subject)
        if conn is None:
            token=self._act(subject,'ERASE',two=True)
            current=self.op1
            with self.driver.borrowed_owner(current):
                result=lifecycle.erase_report_slice(current,tenant_id=self.case.tenant,report_id=subject.report_id,
                    expected_source_version=head['source_version'],expected_revision=head['revision'],erasure_act_id=token)
        else:
            # A real provisioned WORKER creates its READY act inside the same
            # caller transaction. No installer SET ROLE or human impersonation.
            with self.driver.borrowed_owner(conn):
                prep=lifecycle._prepare(conn,self.case.tenant,subject.report_id,head['source_version'],head['revision'])
                status,act,attempt=prep
                if status!='READY':return {'status':status,'erasure_act_id':act,'attempt_id':attempt}
                result=lifecycle.erase_report_slice(conn,tenant_id=self.case.tenant,report_id=subject.report_id,
                    expected_source_version=head['source_version'],expected_revision=head['revision'],erasure_act_id=act)
        subject.last_result=result;self.last_erase={'subject':subject,'result':result,'owner_completed':conn is None};return result

    def wait(self,subject,*,boundary):
        if boundary not in ('expired','past_projection'):raise AdapterReadiness('RET1_WAIT_BOUNDARY')
        deadline=time.monotonic()+15
        while True:
            with self.query.snapshot(self.case.owner) as conn:
                head=self._head(subject);instant=self.query.one(conn,'SELECT clock_timestamp() AS t')['t']
                e=self.query.one(conn,'SELECT * FROM retention_private.evaluate(%s::uuid,%s::uuid,%s::timestamptz)',(self.case.tenant,subject.report_id,instant))
            if boundary=='past_projection' and head['projected_deadline'] is not None and instant>head['projected_deadline']:return
            if boundary=='expired' and e['clock_state']=='EXPIRED':return
            if e['clock_state']=='UNOBSERVABLE':raise AdapterReadiness('RET1_WAIT_UNOBSERVABLE')
            if time.monotonic()>=deadline:raise AdapterReadiness('RET1_WAIT_TIMEOUT')
            time.sleep(0.01)

    def application_history(self,subject,*,row_id):
        members=self.enumerate_members(subject)
        if row_id not in members['prose']:raise AdapterReadiness('RET1_APPLICATION_ROW_UNAVAILABLE')
        return members['prose'][row_id]

    def transfer_trace(self,subject):
        rs=self.query.all_rows(self.case.owner,'SELECT t.*,q.source_receipt_id,q.drained_at,q.payload,q.enqueued_at FROM spine.overflow_transfers t JOIN spine.intake_overflow q USING(tenant_id,overflow_id) WHERE t.tenant_id=%s AND t.report_id=%s',(self.case.tenant,subject.report_id))
        if len(rs)!=1 or subject.report_id not in self.transfer_traces:raise AdapterReadiness('RET1_TRANSFER_TRACE_IDENTITY')
        row=rs[0];captured=self.transfer_traces[subject.report_id];trace=captured['trace'];head=self._head(subject)
        return {'operations':tuple(x[0] for x in trace),'connection_ids':tuple(x[1] for x in trace),'transaction_ids':tuple(x[2] for x in trace),
            'positive_before_finished':captured['positive_before_finished'],'tenant_id':row['tenant_id'],'card_id':row['card_id'],
            'report_id':row['report_id'],'source_dek_id':head['source_dek_id'],'received_staging_id':row['received_staging_id'],
            'queue_origin':row['enqueued_at'],'stage_from_insert':captured['metadata']['stage_from_insert'],
            'stage_from_completed_transfer':row['received_staging_id'],'public_result':captured['public_result'],
            'guarded_finish_count':sum(x[0]=='FINISHED_REPORT' for x in trace),'raw_delete_count':captured['raw_delete_count']}

    def privilege(self,*,target):
        statements={'policy':'UPDATE retention_private.policies SET policy_ref=policy_ref WHERE false',
          'bridge':'UPDATE spine.report_content_eligibility SET revision=revision WHERE false',
          'receipt':'UPDATE retention_private.receipts SET first_received_at=first_received_at WHERE false',
          'source_head':'UPDATE retention_private.sources SET revision=revision WHERE false',
          'resolution':'UPDATE retention_private.resolutions SET source_version=source_version WHERE false',
          'private_erase':'SELECT retention_private.scrub_slice(NULL::uuid,NULL::uuid,NULL::text)'}
        if target not in statements:raise AdapterReadiness('RET1_PRIVILEGE_TARGET')
        # Full retained before/after includes the new native birth/lineage rows.
        subject=self.birth(policy='campus',scope='authorized',path='immediate')
        before=self.retained(subject);role=self.query.one(self.case.app,'SELECT SESSION_USER AS session_user,current_user AS current_user,r.rolsuper AS superuser,r.rolbypassrls AS bypassrls FROM pg_roles r WHERE r.rolname=SESSION_USER')
        error=None
        try:
            with self.case.app.transaction():self.case.app.execute(statements[target])
        except BaseException as caught:error=caught
        return {**role,'attempt_reached':True,'error':error,'before':before,'after':self.retained(subject),
                'forbidden_markers':(subject.source_marker,)}

    def _runtime(self):
        conn=self.case.app_connection()
        self.owned_connections.append(conn)
        return conn

    def _native_fault(self,probe):
        # Genuine driver/server error, not a mocked producer result.
        probe.connection.execute('SELECT 1/0')

    def negative(self,subject,*,kind):
        if subject.path=='legacy':
            if self.query.all_rows(self.case.owner,'SELECT * FROM retention_private.sources WHERE tenant_id=%s AND report_id=%s',(self.case.tenant,subject.report_id)):
                raise AdapterReadiness('RET1_LEGACY_UNEXPECTED_REGISTERED_HEAD')
            if kind=='legacy_receipt':subject.negative_kind=kind;return None
            if kind not in ('foreign_receipt','foreign_policy','missing_version'):raise AdapterReadiness('RET1_NEGATIVE_SELECTOR')
            return self._legacy_authority_control(subject,kind=kind)
        head=self._head(subject)
        column,value={'projection':('projected_deadline',head['projected_deadline']+timedelta(microseconds=1)),
                      'revision':('revision',head['revision']+1),
                      'interval_authority':('scope_act_id',None)}.get(kind,(None,None))
        if column is None:raise AdapterReadiness('RET1_NEGATIVE_SELECTOR')
        if head[column] is None:raise AdapterReadiness('RET1_ADVERSE_PRIOR_FACT_ABSENT')
        statement=sql.SQL('UPDATE retention_private.sources SET {}=%s WHERE tenant_id=%s AND report_id=%s').format(sql.Identifier(column))
        self.case.owner.execute(statement,(value,self.case.tenant,subject.report_id))
        after=self._head(subject)
        expected=dict(head);expected[column]=value
        if after!=expected:raise AdapterReadiness('RET1_ADVERSE_MUTATION_NOT_EXACT')
        proof={'kind':kind,'tenant_id':str(self.case.tenant),'report_id':subject.report_id,'column':column,
               'before_head':dict(head),'after_head':dict(after),'restored':False,'construction':'owned_single_column_update'}
        subject.adverse_provenance=proof
        def restore():
            if self._head(subject)!=proof['after_head']:raise AdapterReadiness('RET1_ADVERSE_RESTORATION_CUSTODY')
            self.case.owner.execute(statement,(head[column],self.case.tenant,subject.report_id))
            if self._head(subject)!=proof['before_head']:raise AdapterReadiness('RET1_ADVERSE_RESTORATION_NOT_EXACT')
            proof['restored']=True
        self.restorations.append(restore);subject.negative_kind=kind
        return restore

    def receipt_wait(self,*,path):
        if path not in ('immediate','protected'):raise AdapterReadiness('RET1_RECEIPT_PATH')
        self._install('exercise');self.case.wait_full_headroom()
        if path=='protected':self.case.real_overflow(text='Fictional retained backlog',ref='fictional-backlog')
        holder=self.case.owner;producer=self._runtime();gate=Event();entered=Event();done=Event();result={};errors=[]
        deadline=time.monotonic()+15
        def after(probe,query):
            if 'pg_advisory_xact_lock' in str(query):
                entered.set()
                if not gate.wait(max(0,deadline-time.monotonic())):raise AdapterReadiness('RET1_ADMISSION_RELEASE_TIMEOUT')
        probe=self.driver.ConnectionProbe(producer,after=after)
        marker='Fictional admission wait '+uuid4().hex
        # Provenance is documentary and deliberately differs from native time.
        provenance={'source':'web','chain':['fictional documentary timestamp'],'at':'2001-01-01T00:00:00+00:00'}
        def send():
            try:result.update(damper.submit_report(probe,tenant_id=self.case.tenant,source_channel='web',reporter_ref='fictional-wait-'+uuid4().hex,
                verification_tier='unverified',content_text=marker,provenance=provenance))
            except BaseException as error:errors.append(error)
            finally:done.set()
        thread=Thread(target=send,name='ret1-admission-owner',daemon=False);primary=None
        try:
            with holder.transaction():
                holder.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(str(self.case.tenant)+':web',))
                thread.start()
                waited=self.driver.observed_blocking(observer=self.op1,blocker_pid=holder.info.backend_pid,blocked_pid=producer.info.backend_pid,deadline=deadline)
            released=self.query.one(self.op1,'SELECT clock_timestamp() AS t')['t']
            if not entered.wait(max(0,deadline-time.monotonic())):raise AdapterReadiness('RET1_ADMISSION_LOCK_RETURN_UNOBSERVED')
            gate.set()
            if not done.wait(max(0,deadline-time.monotonic())):raise AdapterReadiness('RET1_ADMISSION_OWNER_TIMEOUT')
            if errors:raise errors[0]
            if result.get('disposition')=='overflowed':
                oid=str(result['overflow_id']);self.case.wait_full_headroom()
                landed=damper.drain_overflow(producer,tenant_id=self.case.tenant,source_channel='web',limit=2)
                matches=[x for x in landed if str(x['overflow_id'])==oid]
                if len(matches)!=1:raise AdapterReadiness('RET1_WAIT_TARGET_TRANSFER')
                report_id=str(matches[0]['report_id'])
            elif result.get('disposition')=='admitted':report_id=str(result['report_id'])
            else:raise AdapterReadiness('RET1_WAIT_NATIVE_DISPOSITION')
            row=self.query.one(holder,'SELECT r.received_at,q.first_received_at FROM spine.reports r JOIN retention_private.sources s USING(tenant_id,report_id) JOIN retention_private.receipts q USING(tenant_id,receipt_id) WHERE r.tenant_id=%s AND r.report_id=%s',(self.case.tenant,report_id))
            return {'tenant_id':self.case.tenant,'separate_connections':holder.info.backend_pid!=producer.info.backend_pid,
                'lock_wait_observed':waited is not None,
                'receipt_at':row['first_received_at'],'wait_entered_at':waited,'lock_released_at':released,
                'desk_received_at':row['received_at'],'original_anchor':row['first_received_at'],'untrusted_provenance_at':provenance['at']}
        except BaseException as error:primary=error;raise
        finally:
            gate.set();cleanup=[]
            if thread.ident is not None:
                if thread.is_alive():
                    try:producer.cancel()
                    except BaseException as error:cleanup.append(error)
                thread.join(15)
                if thread.is_alive():cleanup.append(AdapterReadiness('RET1_ADMISSION_THREAD_LEAK'))
            if cleanup:raise BaseExceptionGroup('RET1_ADMISSION_PRIMARY_AND_CLEANUP',([primary] if primary else [])+cleanup) from None

    def interrupt(self,*,boundary,nesting):
        names={'receipt':'capture_report_receipt','card':'overflow_create_card','envelope':'overflow_create_envelope',
               'report':'overflow_record_report','received':'overflow_record_received','finish':'finish_overflow_report',
               'registration':'register_completed_overflow_source'}
        if boundary not in (*names,'deferred_validation') or nesting not in ('top_level','enclosing_savepoint'):
            raise AdapterReadiness('RET1_INTERRUPTION_SELECTOR')
        self._install('campus');self.case.wait_full_headroom()
        if boundary!='receipt':
            self.case.real_overflow(text='Fictional interruption target '+uuid4().hex,ref='fictional-interruption')
            self.case.wait_full_headroom()
        before=self.query.retained_tenant(self.case.owner,self.case.tenant);reached=[]
        def after(probe,query):
            if boundary in names and names[boundary] in str(query) and not reached:
                reached.append(boundary);self._native_fault(probe)
        def commit(probe):
            if boundary=='deferred_validation':
                probe.connection.execute('SET CONSTRAINTS ALL IMMEDIATE')
                reached.append(boundary);self._native_fault(probe)
        conn=self._runtime();probe=self.driver.ConnectionProbe(conn,after=after,before_commit=commit)
        error=None
        try:
            with probe.transaction():
                if nesting=='enclosing_savepoint':
                    with probe.transaction():self._interrupted_producer(probe,boundary)
                else:self._interrupted_producer(probe,boundary)
        except BaseException as caught:error=caught
        if error is None or not reached:raise AdapterReadiness('RET1_INTERRUPTION_BOUNDARY_NOT_REACHED')
        after_state=self.query.retained_tenant(self.case.owner,self.case.tenant)
        rollback=any(x['kind']=='OWNER_ROLLBACK_ACK' for x in probe.trace.entries)
        return {'injected_boundary_reached':bool(reached),'owner_rollback_observed':rollback,
            'queue_before':before['spine.intake_overflow'],'queue_after':after_state['spine.intake_overflow'],
            'receipt_before':before['private.receipts'],'receipt_after':after_state['private.receipts'],
            'new_attempt_rows_after':tuple(x for x in after_state['private.attempts'] if x not in before['private.attempts']),
            'positive_rows_after':tuple(x for x in after_state['spine.report_content_eligibility'] if x not in before['spine.report_content_eligibility']),
            'inner_commit':any(x['kind']=='OWNER_COMMIT_ACK' for x in probe.trace.entries),'error':error,'native_trace':tuple(probe.trace.entries)}

    def _interrupted_producer(self,conn,boundary):
        if boundary=='receipt':return damper.submit_report(conn,tenant_id=self.case.tenant,source_channel='web',reporter_ref='fictional-native-fault',verification_tier='unverified',content_text='Fictional native fault '+uuid4().hex,provenance={'source':'web','chain':['fictional source']})
        return damper.drain_overflow(conn,tenant_id=self.case.tenant,source_channel='web',limit=1)

    def privacy(self,subject,*,kind):
        if kind=='clock_mismatch':return self._clock_refusal(subject)
        if kind=='foreign_tenant':return self._foreign_tenant_refusal(subject)
        if kind not in ('permission','cancellation'):raise AdapterReadiness('RET1_PRIVACY_SELECTOR')
        return self._direct_protected_fault(subject,kind=kind)

    def _direct_protected_fault(self,subject,*,kind):
        if kind not in ('permission','cancellation','clock','schema'):raise AdapterReadiness('RET1_DIRECT_FAULT_SELECTOR')
        self.case.wait_full_headroom();self.case.real_overflow(text='Fictional direct protected error target',ref='fictional-protected-error')
        self.case.wait_full_headroom()
        schema='ret1_sql_fault_'+uuid4().hex;trigger='ret1_sql_fault_'+uuid4().hex;owner=self.case.owner
        with owner.transaction():
            owner.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(schema)))
            owner.execute(sql.SQL('CREATE TABLE {}.deny (value int)').format(sql.Identifier(schema)))
            action={'permission':sql.SQL('PERFORM value FROM {}.deny;').format(sql.Identifier(schema)),
                    'cancellation':sql.SQL('PERFORM pg_sleep(15);'),
                    'clock':sql.SQL('PERFORM clock_timestamp()+make_interval(years=>2147483647);'),
                    'schema':sql.SQL('PERFORM {}.genuinely_missing_routine();').format(sql.Identifier(schema))}[kind]
            owner.execute(sql.SQL("""CREATE FUNCTION {}.native_fault() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog AS $fault$
    BEGIN
     IF NEW.tenant_id={}::uuid AND NEW.overflow_claim_id IS NOT NULL THEN {} END IF;
     RETURN NEW;
    END;$fault$""").format(sql.Identifier(schema),sql.Literal(self.case.tenant),action))
            owner.execute(sql.SQL('CREATE TRIGGER {} AFTER INSERT ON spine.cards FOR EACH ROW EXECUTE FUNCTION {}.native_fault()').format(sql.Identifier(trigger),sql.Identifier(schema)))
            # Capture exact owned IDs before future cleanup; no existing resource is adopted.
            trigger_oid=owner.execute("SELECT oid FROM pg_trigger WHERE tgrelid='spine.cards'::regclass AND tgname=%s",(trigger,)).fetchone()[0]
            namespace_oid=owner.execute('SELECT oid FROM pg_namespace WHERE nspname=%s',(schema,)).fetchone()[0]
        def restore():
            if owner.execute("SELECT oid FROM pg_trigger WHERE tgrelid='spine.cards'::regclass AND tgname=%s",(trigger,)).fetchall()!=[(trigger_oid,)]:raise AdapterReadiness('RET1_SQL_FAULT_TRIGGER_CUSTODY')
            if owner.execute('SELECT oid FROM pg_namespace WHERE nspname=%s',(schema,)).fetchall()!=[(namespace_oid,)]:raise AdapterReadiness('RET1_SQL_FAULT_SCHEMA_CUSTODY')
            owner.execute(sql.SQL('DROP TRIGGER {} ON spine.cards').format(sql.Identifier(trigger)))
            owner.execute(sql.SQL('DROP FUNCTION {}.native_fault()').format(sql.Identifier(schema)))
            owner.execute(sql.SQL('DROP TABLE {}.deny').format(sql.Identifier(schema)))
            owner.execute(sql.SQL('DROP SCHEMA {}').format(sql.Identifier(schema)))
        self.restorations.append(restore)
        conn=self._runtime();error=None;claimed=None;thread=None;cancel_errors=[]
        before_state=self.query.retained_tenant(owner,self.case.tenant)
        def cancel_active():
            end=time.monotonic()+15
            try:
                while time.monotonic()<end:
                    r=owner.execute('SELECT state,query FROM pg_stat_activity WHERE pid=%s',(conn.info.backend_pid,)).fetchone()
                    if r and r[0]=='active' and 'overflow_create_card' in r[1]:
                        if owner.execute('SELECT pg_cancel_backend(%s)',(conn.info.backend_pid,)).fetchone()!=(True,):raise AdapterReadiness('RET1_NATIVE_CANCEL_NOT_SENT')
                        return
                    time.sleep(0.01)
                raise AdapterReadiness('RET1_NATIVE_CANCEL_BOUNDARY_UNOBSERVED')
            except BaseException as caught:cancel_errors.append(caught)
        try:
            with conn.transaction():
                selected=damper.claim_overflow(conn,tenant_id=self.case.tenant,source_channel='web')
                if selected['status']!='CLAIMED':raise AdapterReadiness('RET1_PRIVACY_CLAIM_UNAVAILABLE')
                claimed=selected['claim'][0]
                if kind=='cancellation':
                    thread=Thread(target=cancel_active,name='ret1-native-protected-cancel',daemon=False);thread.start()
                # Existing direct SQL protected boundary; intentionally no public
                # Python projection wrapper around the actual PostgreSQL Error.
                conn.execute('SELECT * FROM spine.overflow_create_card(%s::uuid,%s::text)',(claimed,'none'))
        except psycopg.Error as caught:error=caught
        finally:
            if thread is not None:
                thread.join(15)
                if thread.is_alive():cancel_errors.append(AdapterReadiness('RET1_NATIVE_CANCEL_THREAD_LEAK'))
            restore();self.restorations.remove(restore)
        if cancel_errors:raise BaseExceptionGroup('RET1_NATIVE_CANCEL_OBSERVER',cancel_errors) from None
        if error is None or claimed is None:raise AdapterReadiness('RET1_DIRECT_SQL_ERROR_NOT_REACHED')
        diag=error.diag
        disclosed=() if diag.message_detail in (None,'') and diag.message_hint in (None,'') else ('NONEMPTY_NATIVE_DIAGNOSTICS',)
        return {'real_consumer_reached':claimed is not None,'boundary':'protected_sql','poison':False,'error':error,
            'source_marker':subject.source_marker,'prose_marker':'Fictional direct protected error target','projection_person_fields':disclosed,
            'queue_before':before_state['spine.intake_overflow'],'queue_after':self.query.retained_tenant(owner,self.case.tenant)['spine.intake_overflow']}

    def public_u3_projection(self,subject,*,kind):
        if kind not in ('permission','cancellation','clock_mismatch','foreign_tenant'):raise AdapterReadiness('RET1_PRIVACY_SELECTOR')
        if kind in ('clock_mismatch','foreign_tenant'):
            raise AdapterReadiness('RET1_'+kind.upper()+'_EXACT_ERROR_SUCCESSOR_UNACCEPTED')
        marker='Fictional derived diagnostic '+uuid4().hex;reached=[]
        def before(probe,query):
            if 'record_report_prose' not in str(query) and 'record_overflow_prose' not in str(query):return
            reached.append(kind)
            if kind=='permission':
                # Native permission failure in the actual SQL consumer's cursor
                # before the statement; never replace that consumer's return.
                probe.connection.execute('SELECT * FROM retention_private.receipts LIMIT 1')
            else:
                # Real server cancellation, directed at this owned session.
                cancel_errors=[];done=Event()
                def cancel_active():
                    try:
                        end=time.monotonic()+15
                        while time.monotonic()<end:
                            r=self.case.owner.execute('SELECT state,query FROM pg_stat_activity WHERE pid=%s',(probe.connection.info.backend_pid,)).fetchone()
                            if r and r[0]=='active' and 'pg_sleep' in r[1]:
                                if self.case.owner.execute('SELECT pg_cancel_backend(%s)',(probe.connection.info.backend_pid,)).fetchone()!=(True,):raise AdapterReadiness('RET1_CANCEL_NOT_SENT')
                                return
                            time.sleep(0.01)
                        raise AdapterReadiness('RET1_CANCEL_ACTIVE_QUERY_UNOBSERVED')
                    except BaseException as error:cancel_errors.append(error)
                    finally:done.set()
                thread=Thread(target=cancel_active,name='ret1-owned-cancel',daemon=False);thread.start();primary=None
                try:probe.connection.execute('SELECT pg_sleep(15)')
                except BaseException as error:primary=error;raise
                finally:
                    thread.join(15)
                    if thread.is_alive():cancel_errors.append(AdapterReadiness('RET1_CANCEL_THREAD_LEAK'))
                    if cancel_errors:raise BaseExceptionGroup('RET1_CANCEL_PRIMARY_AND_OBSERVER',([primary] if primary else [])+cancel_errors) from None
        probe=self.driver.ConnectionProbe(self.case.app,before=before);error=None
        try:self.store(subject,marker=marker,conn=probe)
        except BaseException as caught:error=caught
        if error is None or not reached:raise AdapterReadiness('RET1_NATIVE_PRIVACY_ERROR_NOT_REACHED')
        return {'real_consumer_reached':bool(reached),'boundary':'public_u3_projection','poison':False,'error':error,
            'source_marker':subject.source_marker,'prose_marker':marker,
            'projection_surface':self._public_error_surface(error),
            'projection_person_fields':tuple(sorted(set(vars(error))-{'code','sqlstate','world_failure'}))}

    def refusing_member(self,subject):
        members=self.enumerate_members(subject)
        candidates=[(identity,row) for identity,row in members['prose'].items() if row['body'] and members['keys'].get(row['dek_id'],{}).get('wrapped')]
        if not candidates or not members['reports'][subject.report_id]['body']:raise AdapterReadiness('RET1_C27_NONZERO_NATIVE_BIRTH_ABSENT')
        run_id,row=candidates[0]
        if not row.get('native_lineage') or row['report_id']!=subject.report_id:raise AdapterReadiness('RET1_C27_LINEAGE_BINDING')
        schema='ret1_fault_'+uuid4().hex;trigger='ret1_later_'+uuid4().hex
        owner=self.case.owner
        with owner.transaction():
            owner.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(schema)))
            function=sql.SQL("""CREATE FUNCTION {}.reject_selected_later() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $fault$
    BEGIN
     IF OLD.tenant_id={}::uuid AND OLD.run_id={}::uuid AND OLD.prose::text<>'{{}}' AND NEW.prose::text='{{}}' AND
     EXISTS(SELECT 1 FROM spine.reports WHERE tenant_id={}::uuid AND report_id={}::uuid AND content_text='') THEN
     RAISE NOTICE 'RET1_C27_NATIVE_AFTER_REPORT_CLEAR';
     RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET1_C27_NATIVE_LATER_REFUSAL',DETAIL='',HINT='';
     END IF;RETURN NEW;
    END;$fault$""").format(sql.Identifier(schema),sql.Literal(self.case.tenant),sql.Literal(run_id),sql.Literal(self.case.tenant),sql.Literal(subject.report_id))
            owner.execute(function)
            owner.execute(sql.SQL('CREATE TRIGGER {} BEFORE UPDATE ON spine.ai_prose FOR EACH ROW EXECUTE FUNCTION {}.reject_selected_later()').format(sql.Identifier(trigger),sql.Identifier(schema)))
            oid=owner.execute("SELECT oid FROM pg_trigger WHERE tgrelid='spine.ai_prose'::regclass AND tgname=%s",(trigger,)).fetchone()[0]
            namespace=owner.execute('SELECT oid FROM pg_namespace WHERE nspname=%s',(schema,)).fetchone()[0]
        def restore():
            if owner.execute("SELECT oid FROM pg_trigger WHERE tgrelid='spine.ai_prose'::regclass AND tgname=%s",(trigger,)).fetchall()!=[(oid,)]:raise AdapterReadiness('RET1_C27_TRIGGER_CUSTODY')
            if owner.execute('SELECT oid FROM pg_namespace WHERE nspname=%s',(schema,)).fetchall()!=[(namespace,)]:raise AdapterReadiness('RET1_C27_NAMESPACE_CUSTODY')
            owner.execute(sql.SQL('DROP TRIGGER {} ON spine.ai_prose').format(sql.Identifier(trigger)))
            owner.execute(sql.SQL('DROP FUNCTION {}.reject_selected_later()').format(sql.Identifier(schema)))
            owner.execute(sql.SQL('DROP SCHEMA {}').format(sql.Identifier(schema)))
        self.restorations.append(restore);self.c27={'subject':subject,'run_id':run_id,'notice':'RET1_C27_NATIVE_AFTER_REPORT_CLEAR','act':self._act(subject,'ERASE',two=True)}
        return {'nonzero_later_member':bool(row['body']),'lawful_birth_proved':bool(row['native_lineage']),
                'selected_run_id':run_id,'selected_report_id':subject.report_id,'fixture_trigger_oid':oid}

    def _public_error_surface(self,error):
        # Actual instance and non-BaseException public class descriptors; no
        # canned empty surface. Independent witness checks the closed schema.
        inherited=set(dir(RuntimeError()))
        names=set(vars(error))|{x for x in dir(error) if not x.startswith('_') and x not in inherited}
        return {'instance':dict(vars(error)),'public':{x:getattr(error,x) for x in sorted(names)},'args':error.args}

    def _pair_retained(self,other):
        with self.query.snapshot(self.case.owner) as c:
            return {str(t):self.query.retained_tenant(c,t) for t in (self.case.tenant,other)}

    def _auxiliary(self):
        # New fictional auxiliary only; parent owned backend is its cleanup
        # boundary. Never delete immutable source/receipt rows to clean a test.
        t=str(uuid4());slug='ret1-native-aux-'+uuid4().hex
        self.case.owner.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,'Fictional RET1 native control',true)",(t,slug))
        self.auxiliary_tenants.append((t,slug))
        self.query.one(self.case.owner,'SELECT spine.install_report_policy(%s::uuid,%s::text,%s::text) AS id',(t,self.schedule.decode(),'FICTIONAL_CAMPUS'))
        for purpose in ('INGRESS','WORKER'):
            self.query.one(self.case.owner,'SELECT spine.provision_retention_principal(%s::uuid,%s::name,%s::text,%s::text) AS id',
                           (t,self.case.runtime_login,'fictional-aux-runtime-'+t,purpose))
        c=self._runtime();c.execute("SELECT set_config('app.tenant_id',%s,false)",(t,))
        result=damper.submit_report(c,tenant_id=t,source_channel='web',reporter_ref='fictional-aux-'+t,
            verification_tier='unverified',content_text='Fictional auxiliary original birth',provenance={'source':'web','chain':['fictional native control']})
        if result['disposition']!='admitted':raise AdapterReadiness('RET1_AUXILIARY_NOT_GENUINELY_BORN')
        head=self.query.one(self.case.owner,'SELECT * FROM retention_private.sources WHERE tenant_id=%s AND report_id=%s',(t,result['report_id']))
        return t,c,head

    def _native_error(self,conn,statement,args):
        error=None
        try:
            with conn.transaction():conn.execute(statement,args)
        except psycopg.Error as caught:error=caught
        return error

    def _legacy_authority_control(self,subject,*,kind):
        native=[];positive={};other=None
        if kind in ('foreign_receipt','foreign_policy'):
            other,aux,foreign=self._auxiliary()
        if kind=='foreign_receipt':
            before=self._pair_retained(other)
            error=self._native_error(self.case.app,'SELECT spine.register_report_source(%s::uuid,%s::uuid,%s::uuid,%s::uuid)',
                (self.case.tenant,subject.report_id,foreign['receipt_id'],subject.legacy_stage_id))
            native.append({'boundary':'register_report_source','error':error,'before':before,'after':self._pair_retained(other)})
            before=self._pair_retained(other);error=None;captured=None
            try:
                with self.case.app.transaction():
                    captured=authority.capture_receipt(self.case.app,tenant_id=self.case.tenant)
                    self.case.app.execute('SELECT spine.register_report_source(%s::uuid,%s::uuid,%s::uuid,%s::uuid)',
                        (self.case.tenant,subject.report_id,captured['receipt_id'],subject.legacy_stage_id))
            except psycopg.Error as caught:error=caught
            native.append({'boundary':'register_report_source_local_new','error':error,'before':before,'after':self._pair_retained(other),'capture':captured})
            fresh=self.birth(policy='campus',scope='authorized');h=self._head(fresh)
            positive={'head':h,'birth':self.query.one(self.case.owner,'SELECT * FROM retention_private.ordinary_births WHERE tenant_id=%s AND report_id=%s',(self.case.tenant,fresh.report_id)),
                'receipt':self.query.one(self.case.owner,'SELECT * FROM retention_private.receipts WHERE tenant_id=%s AND receipt_id=%s',(self.case.tenant,h['receipt_id']))}
        elif kind=='foreign_policy':
            fresh=self.birth(policy='campus',scope='authorized');before=self._pair_retained(other)
            error=self._native_error(self.case.owner,'UPDATE retention_private.sources SET policy_id=%s WHERE tenant_id=%s AND report_id=%s',
                (foreign['policy_id'],self.case.tenant,fresh.report_id))
            native.append({'boundary':'owner_only_compound_policy_fk','error':error,'before':before,'after':self._pair_retained(other)})
            pre=self.enumerate_members(fresh);self.store(fresh,marker='Fictional local-policy positive prose');post=self.enumerate_members(fresh)
            positive={'head':self._head(fresh),'before':pre,'after':post,'foreign_policy_id':foreign['policy_id']}
        else:
            before=self.retained(subject)
            person=self.query.one(self.case.owner,'SELECT reporter_ref FROM spine.reports WHERE tenant_id=%s AND report_id=%s',(self.case.tenant,subject.report_id))['reporter_ref']
            error=self._native_error(self.op1,'SELECT spine.propose_report_act(%s::uuid,%s::uuid,1::bigint,\'SCOPE\'::text,\'SINGLE_SEGMENT\'::text,%s::text,NULL::text)',(self.case.tenant,subject.report_id,person))
            native.append({'boundary':'propose_report_act_absent_version','error':error,'before':before,'after':self.retained(subject)})
            fresh=self.birth(policy='campus',scope='authorized');h=self._head(fresh);before=self.retained(fresh)
            error=self._native_error(self.case.owner,'DELETE FROM retention_private.versions WHERE tenant_id=%s AND report_id=%s AND source_version=%s',(self.case.tenant,fresh.report_id,h['source_version']))
            native.append({'boundary':'immutable_version_delete','error':error,'before':before,'after':self.retained(fresh)})
            positive={'head':h,'versions':self.query.all_rows(self.case.owner,'SELECT * FROM retention_private.versions WHERE tenant_id=%s AND report_id=%s',(self.case.tenant,fresh.report_id))}
        absent={x:tuple(self.query.all_rows(self.case.owner,'SELECT * FROM retention_private.'+x+' WHERE tenant_id=%s AND report_id=%s',(self.case.tenant,subject.report_id))) for x in ('sources','versions')}
        subject.negative_kind=kind
        return {'kind':kind,'attempts':tuple(native),'positive':positive,'legacy_absent':absent,'auxiliary_tenant':other}

    def _clock_refusal(self,subject):
        before=self._head(subject)
        restore=self.negative(subject,kind='projection');mutated=self._head(subject)
        retained=self.retained(subject);result=None;restored=None
        try:
            with self.case.app.transaction():
                result=self.query.one(self.case.app,'SELECT * FROM spine.prepare_due_report_act(%s::uuid,%s::uuid,%s::bigint,%s::bigint)',
                    (self.case.tenant,subject.report_id,mutated['source_version'],mutated['revision']))
            after=self.retained(subject)
        finally:
            restore();self.restorations.remove(restore);restored=self._head(subject)
        with self.case.app.transaction():
            positive=self.query.one(self.case.app,'SELECT * FROM spine.prepare_due_report_act(%s::uuid,%s::uuid,%s::bigint,%s::bigint)',
                (self.case.tenant,subject.report_id,restored['source_version'],restored['revision']))
        return {'real_consumer_reached':result is not None,'boundary':'prepare_due_report_act_typed','result':result,
            'before':retained,'after':after,'prior_head':before,'mutated_head':mutated,'restored_head':restored,
            'positive':positive,'adverse_provenance':subject.adverse_provenance}

    def _foreign_tenant_refusal(self,subject):
        other,aux,foreign=self._auxiliary();before=self._pair_retained(other)
        c=self._runtime();error=self._native_error(c,'SELECT * FROM spine.report_retention_work(%s::uuid)',(other,))
        after=self._pair_retained(other)
        positive=self.query.all_rows(c,'SELECT * FROM spine.report_retention_work(%s::uuid)',(self.case.tenant,))
        diag=None if error is None else error.diag
        fields=() if diag is not None and diag.message_detail in (None,'') and diag.message_hint in (None,'') else ('NONNEUTRAL_NATIVE_DIAGNOSTICS',)
        return {'real_consumer_reached':error is not None,'boundary':'retention_sql','poison':False,'error':error,
            'source_marker':subject.source_marker,'prose_marker':'Fictional foreign tenant control','projection_person_fields':fields,
            'before':before,'after':after,'positive':tuple(positive),
            'local_report_ids':tuple(r['report_id'] for r in self.query.all_rows(self.case.owner,'SELECT report_id FROM retention_private.sources WHERE tenant_id=%s',(self.case.tenant,))),
            'requested_tenant':other,'authenticated_tenant':str(self.case.tenant)}

    def act_details(self,subject,*,act):
        # Generic source/SCOPE resolutions are not an overdue owned duty.
        # Neither control nor delayed-COMMIT currently establishes that producer.
        raise AdapterReadiness('RET1_OVERDUE_RESPONSIBILITY_PRODUCT_BINDING_UNBOUND')

    def outcome_binding(self,kind):
        if kind not in ('post_erasure_pause','post_erasure_resume','post_erasure_hold_lift','post_erasure_source_correction','post_erasure_policy_correction'):
            raise AdapterReadiness('RET1_OUTCOME_SELECTOR')
        return {'boundary':{'post_erasure_pause':'control_report_source','post_erasure_resume':'control_report_source',
            'post_erasure_hold_lift':'hold_report_source','post_erasure_source_correction':'correct_report_source','post_erasure_policy_correction':'correct_report_source'}[kind],
            'outcome':'UNOBSERVABLE'}

    def transaction(self,*,kind,subject=None,expected_version=None,erasure_resolution_id=None):
        if kind=='last_erase_commit':
            if self.last_erase is None or not self.last_erase['owner_completed']:raise AdapterReadiness('RET1_LAST_ERASE_OWNER_UNOBSERVED')
            r=self.last_erase['result'];subject=self.last_erase['subject']
            at=self.query.one(self.case.owner,'SELECT * FROM retention_private.attempts WHERE tenant_id=%s AND attempt_id=%s',(self.case.tenant,r['attempt_id']))
            event=self.query.one(self.case.owner,'SELECT * FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s',(self.case.tenant,r['staging_id']))
            if at['status']!='PREPARED' or at['staging_id']!=event['staging_id'] or event['literal']!='retention.shredded':raise AdapterReadiness('RET1_LAST_ERASE_RETAINED_BINDING')
            return {'known_commit':True,'prepared_only':False,'retention_staging_id':event['staging_id'],'claimed_sealed_id_without_correspondence':None,
                    'actual_appended_erasure_fact_ids':{'receipt':(),'resolution':(r['resolution_id'],),'transfer':(),'commitment':(),'retention_event':(r['staging_id'],)}}
        if kind=='refusing_erase':
            if self.c27 is None:raise AdapterReadiness('RET1_C27_CONSTRUCTOR_ABSENT')
            subject=self.c27['subject'];notices=[];conn=self.op1
            def notice(diag):
                if diag.message_primary==self.c27['notice']:notices.append(diag.message_primary)
            conn.add_notice_handler(notice);error=None
            token=self.c27['act'];h=self._head(subject)
            try:
                with conn.transaction():
                    lifecycle.erase_report_slice(conn,tenant_id=self.case.tenant,report_id=subject.report_id,expected_source_version=h['source_version'],expected_revision=h['revision'],erasure_act_id=token)
            except BaseException as caught:error=caught
            finally:conn.remove_notice_handler(notice)
            if error is None or not notices:raise AdapterReadiness('RET1_C27_LATER_NATIVE_BOUNDARY_UNREACHED')
            after=self.query.all_rows(self.case.owner,"SELECT staging_id FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='retention.shredded'",(self.case.tenant,subject.card_id))
            return {'earlier_nonzero_scrub_reached':bool(notices),'later_refusal_reached':getattr(error,'sqlstate',None)=='23514',
                    'owner_rollback_observed':conn.info.transaction_status==TransactionStatus.IDLE,'committed_retention_events':tuple(x['staging_id'] for x in after),'error':error}
        if kind.startswith('post_erasure_'):
            if subject is None or expected_version is None or erasure_resolution_id is None:raise AdapterReadiness('RET1_POST_ERASE_BINDING')
            h=self._head(subject)
            if h['source_version']!=expected_version or h['erasure_resolution_id']!=erasure_resolution_id:raise AdapterReadiness('RET1_POST_ERASE_IDENTITY')
            operations={'post_erasure_pause':'PAUSE','post_erasure_resume':'RESUME','post_erasure_hold_lift':'HOLD_LIFT','post_erasure_source_correction':'SOURCE_CORRECTION','post_erasure_policy_correction':'POLICY_CORRECTION'}
            if kind not in operations:raise AdapterReadiness('RET1_POST_ERASE_SELECTOR')
            op=operations[kind];token=self._act(subject,op,cause='discovery' if op=='PAUSE' else None,two=op in ('HOLD_LIFT','POLICY_CORRECTION'))
            with self.op1.transaction():
                if op=='PAUSE':result=authority.pause_source(self.op1,tenant_id=self.case.tenant,report_id=subject.report_id,expected_revision=h['revision'],act_id=token,cause='discovery')
                elif op=='RESUME':result=authority.resume_source(self.op1,tenant_id=self.case.tenant,report_id=subject.report_id,expected_revision=h['revision'],act_id=token,pause_id=str(uuid4()))
                elif op=='HOLD_LIFT':result=authority.lift_source_hold(self.op1,tenant_id=self.case.tenant,report_id=subject.report_id,expected_revision=h['revision'],hold_id=str(uuid4()),two_person_act_id=token)
                else:result=authority.correct_report_source(self.op1,tenant_id=self.case.tenant,report_id=subject.report_id,expected_source_version=expected_version,verified_scope_act_id=token)
            return {'report_id':subject.report_id,'source_version':expected_version,'erasure_resolution_id':erasure_resolution_id,
                'reached_boundary':self.outcome_binding(kind)['boundary'],'actual_outcome':result['status'],
                'actual_appended_control_fact_ids':{x:() for x in ('receipt','resolution','transfer','commitment','retention_event')}}
        if kind=='prepared_outer_abort':
            subject=self.birth(policy='exercise');self.store(subject,marker='Fictional rollback prose');self.wait(subject,boundary='expired')
            before=self.retained(subject);conn=self._runtime();probe=self.driver.ConnectionProbe(conn);result=None
            try:
                with probe.transaction():
                    result=self.erase(subject,conn=probe)
                    conn.execute('SELECT 1/0')
            except psycopg.Error:pass
            if result is None or result.get('status')!='PREPARED':raise AdapterReadiness('RET1_ABORT_PREPARED_NOT_REACHED')
            return {'boundary_reached':True,'prepared_claimed_committed':False,'replay_count':0,'new_origin_count':0,
                'before':before,'after':self.retained(subject),'owner_rollback_observed':any(x['kind']=='OWNER_ROLLBACK_ACK' for x in probe.trace.entries)}
        if kind in ('lost_ack_reconcile','lost_ack_missing_result'):
            return self._lost_ack(kind)
        if kind=='deadline_before_outer_commit':
            raise AdapterReadiness('RET1_DELAYED_COMMIT_FOLLOWUP_PRODUCT_BINDING_UNBOUND')
        if kind in ('clock','schema','cancellation'):
            subject=self.birth(policy='campus')
            facts=self._direct_protected_fault(subject,kind=kind)
            return {'boundary_reached':facts['error'] is not None,'quiet_zero':False,'dead_lettered':False,
                'queue_before':facts['queue_before'],'queue_after':facts['queue_after'],'actual_error':facts['error']}
        if kind=='infrastructure':
            self.case.wait_full_headroom();self.case.real_overflow(text='Fictional infrastructure queue',ref='fictional-infrastructure');self.case.wait_full_headroom()
            before=self.query.retained_tenant(self.case.owner,self.case.tenant);conn=self._runtime();conn.close();error=None
            try:damper.drain_overflow(conn,tenant_id=self.case.tenant,source_channel='web',limit=1)
            except BaseException as caught:error=caught
            if error is None:raise AdapterReadiness('RET1_CLOSED_DRIVER_FAILURE_ABSENT')
            after=self.query.retained_tenant(self.case.owner,self.case.tenant)
            return {'boundary_reached':conn.closed,'quiet_zero':False,'dead_lettered':bool(set(after['spine.overflow_transfers'])-set(before['spine.overflow_transfers'])),
                'queue_before':before['spine.intake_overflow'],'queue_after':after['spine.intake_overflow'],'actual_error':error}
        if kind=='typed_input_poison':
            # New genuine queue birth under seated INGRESS login and native
            # receipt guards, via explicit adverse fixture INSERT. No UPDATE,
            # trigger disable, timestamp rewrite or fabricated claim result.
            self._install('campus');conn=self._runtime()
            payload={'source_channel':'sms','reporter_ref':'fictional-poison','verification_tier':'fictional-invalid-tier',
                'content_text':'Fictional exact typed poison','provenance':{'source':'sms','chain':['fictional typed fault']}}
            with conn.transaction():
                receipt=authority.capture_receipt(conn,tenant_id=self.case.tenant)
                oid=str(conn.execute("INSERT INTO spine.intake_overflow(tenant_id,payload,priority,binding_version,source_receipt_id) VALUES(%s,%s::jsonb,'normal',2,%s) RETURNING overflow_id",(self.case.tenant,json.dumps(payload),receipt['receipt_id'])).fetchone()[0])
            before=self.query.one(self.case.owner,'SELECT payload FROM spine.intake_overflow WHERE tenant_id=%s AND overflow_id=%s',(self.case.tenant,oid))
            probe=self.driver.ConnectionProbe(conn)
            result=damper.drain_overflow(probe,tenant_id=self.case.tenant,source_channel='sms',limit=1)
            tr=self.query.one(self.case.owner,'SELECT * FROM spine.overflow_transfers WHERE tenant_id=%s AND overflow_id=%s',(self.case.tenant,oid))
            row=self.query.one(self.case.owner,'SELECT * FROM spine.intake_overflow WHERE tenant_id=%s AND overflow_id=%s',(self.case.tenant,oid))
            trace=probe.trace.entries;rolls=[i for i,x in enumerate(trace) if x['kind']=='OWNER_ROLLBACK_ACK'];enters=[i for i,x in enumerate(trace) if x['kind']=='OWNER_ENTER']
            return {'boundary_reached':tr['state']=='FINISHED_DEAD_LETTER','quiet_zero':False,
                'owner_rollback_before_reacquire':bool(rolls) and any(i>rolls[0] for i in enters),
                'fresh_top_level_exact_input':before['payload']==payload and row['completed_claim_id']==tr['claim_id'] and row['payload']=={},
                'savepoint_as_owner_exit':any(x['kind']=='SAVEPOINT_EXIT_ACK' for x in trace) and not rolls,
                'actual_native_trace':tuple(trace),'actual_result':result,'actual_overflow_id':oid}
        raise AdapterReadiness('RET1_TRANSACTION_SELECTOR')

    def _lost_ack(self,kind):
        from packages.spine.tests import db_util
        from packages.spine.store.envelope import owner_transaction,OverflowCommitUnknown
        subject=self.birth(policy='exercise');self.store(subject,marker='Fictional native ACK-cut prose')
        self.wait(subject,boundary='expired')
        before=self.retained(subject)
        report=self.query.one(self.case.owner,'SELECT reporter_ref FROM spine.reports WHERE tenant_id=%s AND report_id=%s',(self.case.tenant,subject.report_id))
        operation_trace=[]
        def erase_trace(probe,query):
            for name in ('prepare_due_report_act','erase_report_slice'):
                if name in str(query):operation_trace.append(name)
        params=conninfo_to_dict(self.case.runtime_dsn)
        if params.get('host')!='127.0.0.1' or not params.get('port','').isdigit():
            raise AdapterReadiness('RET1_ACK_OWNED_LOOPBACK_DSN_UNBOUND')
        variant='missing' if kind=='lost_ack_missing_result' else 'retained'
        cut=self.ack.CommitAckCut(upstream_host='127.0.0.1',upstream_port=int(params['port']),variant=variant)
        conn=None;result=None;unknown=None;pid=None;failures=[];receipt=None
        try:
            port=cut.start()
            conn=psycopg.connect(make_conninfo(self.case.runtime_dsn,host='127.0.0.1',port=port,sslmode='disable',gssencmode='disable'),autocommit=True)
            # The actual fixture authentication helper/DSN password must agree;
            # this source never treats a failed login as a behavioral red.
            self.owned_connections.append(conn)
            conn.execute("SELECT set_config('app.tenant_id',%s,false)",(self.case.tenant,))
            self.case.assert_runtime_principal(conn);pid=conn.info.backend_pid
            try:
                with owner_transaction(conn):
                    result=self.erase(subject,conn=self.driver.ConnectionProbe(conn,before=erase_trace))
                    if result['status']!='PREPARED':raise AdapterReadiness('RET1_ACK_PREPARED_NOT_REACHED')
                    cut.arm()
            except OverflowCommitUnknown as error:unknown=error
            if unknown is None:raise AdapterReadiness('RET1_ACK_NATIVE_UNKNOWN_NOT_OBSERVED')
        except BaseException as error:failures.append(error)
        finally:
            if conn is not None:
                try:conn.close()
                except BaseException as error:failures.append(error)
            try:receipt=cut.finish()
            except BaseException as error:failures.append(error)
        if failures:raise BaseExceptionGroup('RET1_ACK_CONSTRUCTOR_FAILURE',failures) from None
        # A missing result is read only after the native upstream owner is gone,
        # never while its real transaction remains in flight.
        limit=time.monotonic()+15
        while self.query.all_rows(self.case.owner,'SELECT pid FROM pg_stat_activity WHERE pid=%s',(pid,)):
            if time.monotonic()>=limit:raise AdapterReadiness('RET1_ACK_UPSTREAM_OWNER_EXIT_UNOBSERVED')
            time.sleep(0.01)
        after_erase=self.retained(subject)
        fresh=[];recovery_trace=[]
        def read_trace(probe,query):
            text=str(query)
            if 'report_retained_attempt' in text:recovery_trace.append('report_retained_attempt')
            elif any(x in text.upper() for x in ('INSERT','UPDATE','DELETE','ERASE_REPORT_SLICE','PREPARE_DUE_REPORT_ACT')):recovery_trace.append('FORBIDDEN_RECOVERY_WRITE')
        def open_read():
            c=self._runtime();fresh.append(c.info.backend_pid);return self.driver.ConnectionProbe(c,before=read_trace)
        recovered=lifecycle.retained_attempt(open_read,tenant_id=self.case.tenant,attempt_id=result['attempt_id'],closed_attempt=conn)
        attempts=self.query.all_rows(self.case.owner,'SELECT * FROM retention_private.attempts WHERE tenant_id=%s AND attempt_id=%s',(self.case.tenant,result['attempt_id']))
        staging=self.query.all_rows(self.case.owner,'SELECT * FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s',(self.case.tenant,result['staging_id']))
        expected=0 if receipt==('COMMIT_NOT_FORWARDED',) else 1
        after_recovery=self.retained(subject)
        if after_recovery!=after_erase:raise AdapterReadiness('RET1_ACK_RECOVERY_RETAINED_MUTATION')
        if operation_trace!=['prepare_due_report_act','erase_report_slice'] or recovery_trace!=['report_retained_attempt']:raise AdapterReadiness('RET1_ACK_OPERATION_TRACE')
        effects=self.query.ack_effects(before,after_erase,tenant=self.case.tenant,report=subject.report_id,card=subject.card_id,person=report['reporter_ref'],result=result,committed=bool(expected))
        identity=lambda r:None if r is None else tuple(r[k] for k in ('attempt_id','resolution_id','source_version','revision','staging_id'))
        return {'boundary_reached':unknown is not None,'prepared_claimed_committed':False,'replay_count':effects['replay_count'],'new_origin_count':effects['new_origin_count'],
            'retained_before':before,'retained_after_erase':after_erase,'retained_after_recovery':after_recovery,'actual_effects':effects,
            'operation_trace':tuple(operation_trace),'recovery_trace':tuple(recovery_trace),
            'reported_outcome':'UNKNOWN_COMMIT','reconciled_attempt_id':recovered['attempt_id'],'original_attempt_id':result['attempt_id'],
            'fresh_authorized_read':len(fresh)==1 and fresh[0]!=pid,'lookup_attempt_id':result['attempt_id'],
            'erasure_result_count':len(attempts),'retention_staging_count':len(staging),'expected_retained_count':expected,
            'retained_result':recovered['result'],'reconciled_outcome':recovered['status'],'original_exact_result':result,
            'retained_terminal_identity':identity(recovered['result']),'original_terminal_identity':identity(result),
            'original_exact_outcome':'KNOWN_COMMIT','native_ack_receipt':receipt,'actual_error':unknown}

    def _act_on(self,conn,subject,operation,*,cause=None,two=False):
        h=self._head(subject)
        token=str(self.query.one(conn,'SELECT spine.propose_report_act(%s::uuid,%s::uuid,%s::bigint,%s::text,%s::text,%s::text,%s::text) AS id',
                (self.case.tenant,subject.report_id,h['source_version'],operation,'SINGLE_SEGMENT',h['person_ref'],cause))['id'])
        if two:
            other=self.op2 if conn is self.op1 else self.op1
            self.query.one(other,'SELECT spine.approve_report_act(%s::uuid,%s::uuid) AS id',(self.case.tenant,token))
        return token

    def race(self,*,kind,winner):
        if kind not in ('storage_erase','hold_erase','pause_expiry','correction_stale_version') or winner not in ('first','second'):
            raise AdapterReadiness('RET1_RACE_SELECTOR')
        if kind=='correction_stale_version' and winner=='first':
            raise AdapterReadiness('RET1_STALE_RESPONSE_VERSION_SUPPLIER_UNBOUND: record_step has no expected-version input; v2 deliberately WITHHELD, not CONFLICT')
        subject=self.birth(policy='exercise')
        self.store(subject,marker='Fictional prior race prose A');self.store(subject,marker='Fictional prior race prose B')
        h=self._head(subject);writer=self._runtime();facts={};operations={};native_started={}
        if kind=='storage_erase':
            eraser=self.op1;erase_act=self._act_on(eraser,subject,'ERASE',two=True)
            def store(conn):
                facts['writer_result']=self._record(subject,marker='Fictional committed race prose C',conn=conn);return facts['writer_result']
            def erase(conn):
                r=lifecycle.erase_report_slice(conn,tenant_id=self.case.tenant,report_id=subject.report_id,expected_source_version=h['source_version'],expected_revision=h['revision'],erasure_act_id=erase_act)
                facts['erase_result']=r;return r
            operations={'first':(writer,store),'second':(eraser,erase)}
        elif kind=='hold_erase':
            hold_act=self._act_on(self.op1,subject,'HOLD_PLACE',cause='hold',two=True)
            erase_act=self._act_on(self.op2,subject,'ERASE',two=True)
            def hold(conn):return authority.place_source_hold(conn,tenant_id=self.case.tenant,report_id=subject.report_id,expected_revision=h['revision'],scope_act_id=h['scope_act_id'],two_person_act_id=hold_act)
            def erase(conn):
                r=lifecycle.erase_report_slice(conn,tenant_id=self.case.tenant,report_id=subject.report_id,expected_source_version=h['source_version'],expected_revision=h['revision'],erasure_act_id=erase_act);facts['erase_result']=r;return r
            operations={'first':(self.op1,hold),'second':(self.op2,erase)}
        elif kind=='pause_expiry':
            pause_act=self._act_on(self.op1,subject,'PAUSE',cause='discovery')
            def pause(conn):return authority.pause_source(conn,tenant_id=self.case.tenant,report_id=subject.report_id,expected_revision=h['revision'],act_id=pause_act,cause='discovery')
            def expire(conn):
                # Actual database wait; never set/backdate an origin or clock.
                conn.execute('SELECT pg_sleep(2)')
                v=self.query.one(conn,'SELECT * FROM retention_private.evaluate(%s::uuid,%s::uuid,clock_timestamp())',(self.case.tenant,subject.report_id)) if conn is self.case.owner else None
                status,act,attempt=lifecycle._prepare(conn,self.case.tenant,subject.report_id,h['source_version'],h['revision'])
                if status=='READY':
                    r=lifecycle.erase_report_slice(conn,tenant_id=self.case.tenant,report_id=subject.report_id,expected_source_version=h['source_version'],expected_revision=h['revision'],erasure_act_id=act);facts['erase_result']=r;return r
                return {'status':status,'erasure_act_id':act,'attempt_id':attempt}
            operations={'first':(self.op1,pause),'second':(writer,expire)}
        else:
            correction_act=self._act_on(self.op1,subject,'SOURCE_CORRECTION')
            def correct(conn):return authority.correct_report_source(conn,tenant_id=self.case.tenant,report_id=subject.report_id,expected_source_version=h['source_version'],verified_scope_act_id=correction_act)
            def apply(conn):
                facts['writer_result']=self._record(subject,marker='Fictional pre-correction native response',conn=conn);return facts['writer_result']
            operations={'first':(self.op1,correct),'second':(writer,apply)}
        before=self.observe(subject);complete_before=self.enumerate_members(subject)
        first_conn,first_operation=operations[winner];loser='second' if winner=='first' else 'first';second_conn,second_operation=operations[loser]
        if first_conn.info.backend_pid==second_conn.info.backend_pid:raise AdapterReadiness('RET1_RACE_CONNECTION_COLLISION')
        def call_first(conn):
            native_started['first']=self.query.one(conn,'SELECT clock_timestamp() AS t')['t'];return first_operation(conn)
        def call_second(conn):
            native_started['second']=self.query.one(conn,'SELECT clock_timestamp() AS t')['t'];return second_operation(conn)
        def window():
            complete=self.enumerate_members(subject)
            at=self.query.one(self.case.owner,'SELECT clock_timestamp() AS t')['t']
            return {'complete':complete,'at':at,'backend_id':self.case.owner.info.backend_pid}
        result=self.driver.ordered_pair(first=first_conn,second=second_conn,observer=self.case.owner,
            lock_sql='SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE',
            lock_params=(self.case.tenant,subject.card_id),first_call=call_first,second_call=call_second,after_first_commit=window)
        complete_after=self.enumerate_members(subject);after=self.observe(subject)
        writer_result=facts.get('writer_result');writer_ids=() if writer_result is None else (str(writer_result[0]),)
        writer_members=result['after_first_commit']['complete'] if (kind=='storage_erase' and winner=='first') or kind=='correction_stale_version' else complete_after
        real_writer_ids=tuple(x for x in writer_ids if x in writer_members['prose'])
        new_keys=tuple(x for x in writer_members['keys'] if x not in complete_before['keys'])
        affected=tuple(sorted({writer_members['prose'][x]['dek_id'] for x in real_writer_ids}))
        empty={x:() for x in complete_before['history']}
        writer_append={**empty,'commitment':real_writer_ids}
        erase_result=facts.get('erase_result');erase_append=dict(empty)
        if erase_result and erase_result['status']=='PREPARED':erase_append.update(resolution=(erase_result['resolution_id'],),retention_event=(erase_result['staging_id'],))
        unexpected=[]
        if complete_after['scope']['tenant_id']!=complete_before['scope']['tenant_id']:unexpected.append('TENANT_SCOPE_CHANGED')
        if set(complete_after['reports'])!=set(complete_before['reports']):unexpected.append('REPORT_MEMBERSHIP_CHANGED')
        if after['receipt_id']!=before['receipt_id'] or after['origin']!=before['origin']:unexpected.append('ORIGINAL_RECEIPT_CHANGED')
        out={'subject':subject,'before':before,'complete_before':complete_before,'backend_ids':(first_conn.info.backend_pid,second_conn.info.backend_pid),
            'barrier_first_entered':result['blocked_at'] is not None,'blocked_second_observed':result['blocked_at'] is not None,
            'first_commit_before_second_revalidation':result['first_commit_at']<native_started['second'],
            'winner':winner,'loser_revalidated':'second' in native_started,'unexpected_mutations':tuple(unexpected),
            'new_prose_rows':real_writer_ids,'new_prose_in_erased_members':tuple(x for x in real_writer_ids if x in complete_after['prose']),
            'committed_writer_prose_ids':real_writer_ids,'committed_writer_new_registry_ids':new_keys,
            'committed_writer_affected_registry_ids':affected,'writer_appended_fact_ids':writer_append,'erasure_appended_fact_ids':erase_append,
            'writer_backend_id':writer.info.backend_pid,'complete_after_writer_commit':writer_members,
            'storage_first_window':{'writer_commit_observed_at':result['first_commit_at'],'membership_observed_at':result['after_first_commit']['at'],
                'erase_started_at':native_started['second'],'membership_backend_id':result['after_first_commit']['backend_id']},
            'current_bridge_source_version':self.query.one(self.case.owner,'SELECT source_version FROM spine.report_content_eligibility WHERE tenant_id=%s AND report_id=%s',(self.case.tenant,subject.report_id))['source_version']}
        if kind=='correction_stale_version':
            run=real_writer_ids[0] if len(real_writer_ids)==1 else None
            if run is None:raise AdapterReadiness('RET1_APPLICATION_BEFORE_CORRECTION_NOT_STORED')
            row=writer_members['prose'][run]
            out.update(application_observation={'source_version':row['source_version'],'actual_row_id':run,'body':row['body'],'report_id':row['report_id'],'retained_identity':row},
                application_commit_before_correction=result['first_commit_at']<native_started['second'],stale_application_disposition=None)
        return out


def make_fixture(*,case):return ReportFixture(case=case)
