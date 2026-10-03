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
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
from uuid import uuid4
import psycopg
from psycopg import sql
from psycopg.conninfo import make_conninfo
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
    if p.is_symlink() or not p.is_file():raise AdapterReadiness('RET1_SOURCE_TYPE')
    raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=ref['sha256']:raise AdapterReadiness('RET1_SOURCE_DRIFT')
    return raw


def _support(ref,name):
    _pin(ref)
    if name in sys.modules:raise AdapterReadiness('RET1_SUPPORT_ALREADY_LOADED')
    spec=importlib.util.spec_from_file_location(name,ref['path'])
    if spec is None or spec.loader is None:raise AdapterReadiness('RET1_SUPPORT_ENTRY')
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module
    try:spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name,None);raise
    return module


class ReportFixture:
    def __init__(self,*,case):
        self.case=case;self.subjects=[];self.owned_connections=[];self.roles=[]
        case.addCleanup(self.close)
        path=os.environ.get('RET1_FIXTURE_BINDINGS');digest=os.environ.get('RET1_FIXTURE_BINDINGS_SHA256')
        if not path or not digest:raise AdapterReadiness('RET1_FIXTURE_BINDINGS_UNBOUND')
        config=json.loads(_pin({'path':path,'sha256':digest}),object_pairs_hook=_pairs)
        if type(config) is not dict or set(config)!={'version','query_source','driver_source','schedule','sql_successor'} or type(config['version']) is not int or config['version']!=1:
            raise AdapterReadiness('RET1_FIXTURE_BINDINGS_SCHEMA')
        if config['schedule']['sha256']!=SCHEDULE_SHA256 or config['sql_successor']['sha256']!=SQL_R2_SHA256:
            raise AdapterReadiness('RET1_LITERAL_PRODUCT_BINDING_UNBOUND')
        _pin(config['sql_successor'])
        # Exact bytes alone do not make SQL R2 accepted. The future dispatch
        # must bind its independent source verdict and actual installer receipt.
        self.schedule=_pin(config['schedule']);self.doc=json.loads(self.schedule,object_pairs_hook=_pairs)
        unique=uuid4().hex
        self.query=_support(config['query_source'],'_ret1_query_'+unique)
        self.driver=_support(config['driver_source'],'_ret1_driver_'+unique)
        self.observer=self.query.QueryObserver(case=case)
        self.selection=None;self.acts={}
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
        if path=='legacy':raise AdapterReadiness('RET1_PREINSTALL_LEGACY_FIXTURE_UNBOUND')
        if path not in ('immediate','protected') or scope not in ('authorized','missing'):
            raise AdapterReadiness('RET1_BIRTH_SELECTOR')
        self._install(policy)
        marker='Fictional report source '+uuid4().hex
        if path=='immediate':
            self.case.wait_full_headroom()
            out=damper.submit_report(self.case.app,tenant_id=self.case.tenant,source_channel='web',
                reporter_ref='fictional-person-'+uuid4().hex,verification_tier='unverified',
                content_text=marker,provenance={})
            if out['disposition']!='admitted':raise AdapterReadiness('RET1_IMMEDIATE_SETUP_NOT_ADMITTED')
        else:
            self.case.wait_full_headroom()
            oid=str(self.case.real_overflow(text=marker,ref='fictional-person-'+uuid4().hex))
            self.case.wait_full_headroom()
            outs=damper.drain_overflow(self.case.app,tenant_id=self.case.tenant,source_channel='web',limit=1)
            matches=[x for x in outs if str(x['overflow_id'])==oid]
            if len(matches)!=1:raise AdapterReadiness('RET1_PROTECTED_SETUP_IDENTITY')
            out=matches[0]
        subject=Subject(str(out['report_id']),str(out['card_id']),path,marker)
        self.subjects.append(subject)
        if scope=='authorized':self._scope(subject,operation='SCOPE',expected_version=1)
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
        if type(marker) is not str or not marker:raise AdapterReadiness('RET1_PROSE_FIXTURE_MARKER')
        # Genuine public parser and actual origin-selected private writer.
        runs.record_step(conn or self.case.app,tenant_id=self.case.tenant,card_id=subject.card_id,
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
            token=self._act(subject,'HOLD_PLACE' if cause=='hold' else 'PAUSE',cause=cause,two=cause=='hold')
            with self.op1.transaction():
                if cause=='hold':
                    result=authority.place_source_hold(self.op1,tenant_id=self.case.tenant,report_id=subject.report_id,
                        expected_revision=head['revision'],scope_act_id=head['scope_act_id'],two_person_act_id=token)
                else:result=authority.pause_source(self.op1,tenant_id=self.case.tenant,report_id=subject.report_id,
                        expected_revision=head['revision'],act_id=token,cause=cause)
            intervals=self.query.all_rows(self.case.owner,'SELECT * FROM retention_private.intervals WHERE tenant_id=%s AND report_id=%s AND act_id=%s',(self.case.tenant,subject.report_id,token))
            if len(intervals)!=1:raise AdapterReadiness('RET1_CONTROL_INTERVAL_CARDINALITY')
            self.acts[token]={'cause':cause,'interval':intervals[0],'subject':subject,'result':result}
            return token
        if act not in self.acts or self.acts[act]['subject'] is not subject or self.acts[act]['cause']!=cause:
            raise AdapterReadiness('RET1_CONTROL_ACT_IDENTITY')
        old=self.acts[act]['interval'];token=self._act(subject,'HOLD_LIFT' if cause=='hold' else 'RESUME',two=cause=='hold')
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
                if prep['status']!='READY':return prep
                result=lifecycle.erase_report_slice(conn,tenant_id=self.case.tenant,report_id=subject.report_id,
                    expected_source_version=head['source_version'],expected_revision=head['revision'],erasure_act_id=prep['erasure_act_id'])
        subject.last_result=result;return result

    def wait(self,subject,*,boundary):
        if boundary not in ('expired','past_projection'):raise AdapterReadiness('RET1_WAIT_BOUNDARY')
        deadline=time.monotonic()+15
        while True:
            with self.query.snapshot(self.case.owner) as conn:
                head=self._head(subject);instant=self.query.one(conn,'SELECT clock_timestamp() AS t')['t']
                e=self.query.one(conn,'SELECT * FROM retention_private.evaluate(%s::uuid,%s::uuid,%s::timestamptz)',(self.case.tenant,subject.report_id,instant))
            if boundary=='past_projection' and head['projection_at'] is not None and instant>head['projection_at']:return
            if boundary=='expired' and e['clock_state']=='EXPIRED':return
            if e['clock_state']=='UNOBSERVABLE':raise AdapterReadiness('RET1_WAIT_UNOBSERVABLE')
            if time.monotonic()>=deadline:raise AdapterReadiness('RET1_WAIT_TIMEOUT')
            time.sleep(0.01)

    def application_history(self,subject,*,row_id):
        members=self.enumerate_members(subject)
        if row_id not in members['prose']:raise AdapterReadiness('RET1_APPLICATION_ROW_UNAVAILABLE')
        return members['prose'][row_id]

    def transfer_trace(self,subject):
        rs=self.query.all_rows(self.case.owner,'SELECT t.*,q.source_receipt_id,q.drained_at,q.payload FROM spine.overflow_transfers t JOIN spine.intake_overflow q USING(tenant_id,overflow_id) WHERE t.tenant_id=%s AND t.report_id=%s',(self.case.tenant,subject.report_id))
        if len(rs)!=1:raise AdapterReadiness('RET1_TRANSFER_TRACE_IDENTITY')
        return rs[0]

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

    # The remaining methods are closed, specifically refused setup boundaries.
    # No arbitrary supplier callable or result-shaped fixture fallback is allowed.
    def negative(self,subject,*,kind):
        raise AdapterReadiness('RET1_NATIVE_NEGATIVE_CONSTRUCTOR_UNBOUND:'+kind)
    def receipt_wait(self,*,path):
        raise AdapterReadiness('RET1_ADMISSION_RENDEZVOUS_UNBOUND:'+path)
    def interrupt(self,*,boundary,nesting):
        raise AdapterReadiness('RET1_BOUNDARY_INJECTION_UNBOUND:'+boundary+':'+nesting)
    def race(self,*,kind,winner):
        raise AdapterReadiness('RET1_LAWFUL_RACE_CONSTRUCTOR_UNBOUND:'+kind+':'+winner)
    def transaction(self,*,kind,subject=None,expected_version=None,erasure_resolution_id=None):
        raise AdapterReadiness('RET1_OUTCOME_AND_ACK_FAULT_BINDING_UNBOUND:'+kind)
    def privacy(self,subject,*,kind):
        raise AdapterReadiness('RET1_DRIVER_ERROR_BOUNDARY_UNBOUND:'+kind)
    def refusing_member(self,subject):
        return None  # Frozen witness converts this to its explicit C27 readiness refusal.
    def act_details(self,subject,*,act):
        raise AdapterReadiness('RET1_NATIVE_OVERDUE_DUTY_IDENTITY_UNBOUND')
    def outcome_binding(self,kind):
        raise AdapterReadiness('RET1_WITNESS_OUTCOME_BINDING_UNAPPROVED:'+kind)


def make_fixture(*,case):return ReportFixture(case=case)
