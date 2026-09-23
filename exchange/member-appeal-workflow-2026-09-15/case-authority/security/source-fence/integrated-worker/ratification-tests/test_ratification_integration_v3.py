"""Real selected producer/consumer functions; fictional local PostgreSQL only.

Full module imports, no target replacement or SQL mock, no fold/provider call.
No import-time execution. Configure through the separately reviewed launcher.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import hashlib
import json
import sys
import threading
import time
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb
import appeal_security_fence as fence
from packages.spine import tenancy, worker
from packages.spine.triage import ratify as producer
from packages.spine.store import fold, anchor
from packages.spine.understand import router, provider, client

NOW = datetime(2026,8,1,4,0,tzinfo=timezone.utc)
ENTITY = 'ratification-integration-space'
SEAT = 'ratification-integration-seat'
ONTOLOGY = 'synthetic-campus-ontology/v0'
SENTINEL = 'FICTIONAL-SENSITIVE-RATIFICATION-CONTENT'
_CONFIG = None


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn,user,password in ((admin_dsn,'postgres','test'),
            (app_dsn,'spine_app','fictional-integrated-ratification')):
        value=urlparse(dsn)
        if (value.scheme not in {'postgres','postgresql'} or value.hostname!='127.0.0.1'
                or value.port!=9851 or value.path!='/postgres' or value.fragment
                or value.username!=user or value.password!=password
                or parse_qsl(value.query,keep_blank_values=True)!=[('connect_timeout','3')]):
            raise ValueError('Use only the exact fictional loopback 9851 fixture credentials.')
    _CONFIG=admin_dsn,app_dsn


class RollbackFixture(Exception):
    pass


class Job:
    def __init__(self, connect, dsn, operation):
        self.name='r-'+uuid4().hex
        self.ready,self.done,self.release=threading.Event(),threading.Event(),threading.Event()
        self.connection=self.pid=self.result=self.error=None
        def run():
            try:
                self.connection=connect(make_conninfo(dsn,application_name=self.name+'-legacy'))
                self.pid=self.connection.info.backend_pid
                self.ready.set()
                self.result=operation(self.connection,self)
            except BaseException as exc:
                self.error=exc
            finally:
                self.ready.set()
                try:
                    if self.connection is not None:self.connection.close()
                finally:self.done.set()
        self.thread=threading.Thread(target=run,name=self.name,daemon=False)
        self.thread.start()


class RatificationIntegrationContracts(unittest.TestCase):
    def setUp(self):
        if _CONFIG is None:raise RuntimeError('Use the separately reviewed finite DB launcher.')
        self.admin_dsn,self.app_dsn=_CONFIG
        self.metadata_dsn=make_conninfo(self.app_dsn,user='ratification_metadata',
                                       password='fictional-ratification-metadata')
        self.eraser_dsn=make_conninfo(self.app_dsn,user='ratification_eraser',
                                     password='fictional-ratification-eraser')
        self.jobs=[]
        for name,dsn in (('admin',self.admin_dsn),('observer',self.admin_dsn),
                         ('app',self.app_dsn),('legacy',self.app_dsn),('metadata',self.metadata_dsn),
                         ('eraser',self.eraser_dsn)):
            conn=self.connect(dsn);setattr(self,name,conn);self.addCleanup(conn.close)
        self.addCleanup(self.cleanup_jobs)
        self.tenant=self.new_tenant(covered=True)
        self.release_id='ratification-integration/'+self.tenant
        self.seed_graph()
        self.legacy.execute("SELECT set_config('app.tenant_id',%s,false)",(self.tenant,))
        for conn,role in ((self.app,'spine_app'),(self.metadata,'ratification_metadata'),
                          (self.eraser,'ratification_eraser')):
            self.assertEqual(conn.execute('SELECT current_user,rolsuper,rolbypassrls FROM pg_roles '
                'WHERE rolname=current_user').fetchone(),(role,False,False))
        self.assertIs(worker.RATIFICATION_LITERALS,producer.RATIFICATION_LITERALS)
        self.assertIs(worker.enter_security_admission,fence.enter_security_admission)
        self.assertIs(producer.enter_security_admission,fence.enter_security_admission)
        self.check_eraser_scope()

    @staticmethod
    def connect(dsn):
        return psycopg.connect(make_conninfo(dsn,connect_timeout=3,
            options='-c statement_timeout=16000 -c lock_timeout=13000'),autocommit=True)

    @staticmethod
    def record(kind,**values):
        print('RATIFICATION_OBSERVATION '+json.dumps({'kind':kind,**values},sort_keys=True),flush=True)

    def cleanup_jobs(self):
        for job in self.jobs:
            job.release.set()
            job.thread.join(1)
            if job.thread.is_alive():
                self.observer.execute('SELECT pg_cancel_backend(pid) FROM pg_stat_activity '
                    'WHERE application_name=ANY(%s) AND pid<>pg_backend_pid()',
                    ([job.name+'-legacy',job.name+'-owner','ratification-commit-refusal-'+job.name],))
                job.thread.join(3)
            self.assertFalse(job.thread.is_alive(),'Owned integration database thread remains alive.')

    def start(self,operation,*,dsn=None):
        job=Job(self.connect,dsn or self.app_dsn,operation);self.jobs.append(job)
        self.assertTrue(job.ready.wait(3));self.assertIsNotNone(job.pid,repr(job.error));return job

    def finish(self,job,*,error=None,message=None):
        self.assertTrue(job.done.wait(5),'Database job did not finish after release.')
        job.thread.join(1);self.assertFalse(job.thread.is_alive())
        if error is None:
            if job.error is not None:raise job.error
        else:
            self.assertIsInstance(job.error,error)
            if message is not None:self.assertIn(message,str(job.error))
        return job.result

    def blocked(self,job,owner_pid,*,schedule,owner_name=None):
        deadline,throttle=time.monotonic()+3,threading.Event()
        while time.monotonic()<deadline:
            if owner_name is None:
                rows=self.observer.execute('SELECT pid,pg_blocking_pids(pid),wait_event_type,wait_event '
                    'FROM pg_stat_activity WHERE pid=%s',(job.pid,)).fetchall()
            else:
                rows=self.observer.execute('SELECT pid,pg_blocking_pids(pid),wait_event_type,wait_event '
                    'FROM pg_stat_activity WHERE application_name=%s',(owner_name,)).fetchall()
            for pid,blockers,kind,event in rows:
                if owner_pid in blockers:
                    self.assertEqual(kind,'Lock')
                    self.record('blocked',schedule=schedule,waiting_pid=pid,owner_pid=owner_pid,
                                blockers=blockers,wait_event=event);return
            self.assertFalse(job.done.is_set(),'Required blocker absent: '+repr(job.error))
            throttle.wait(.02)
        self.fail('PostgreSQL did not establish the required blocker.')

    @contextmanager
    def held(self,conn,tenant,*,commit=True):
        try:
            with tenancy.tenant_transaction(conn,tenant_id=tenant):
                yield conn
                if not commit:raise RollbackFixture()
        except RollbackFixture:pass

    @contextmanager
    def observed(self,hook=None,trace_hook=None):
        observations={'owners':[],'exceptions':[],'forbidden':[]}
        forbidden={f.__code__ for f in (worker.beat,worker.main,worker.run_forever,worker._seal,worker._dispatch,worker._understand,
            worker.assemble_understanding,fold.fold_staging,anchor.checkpoint_card,anchor.checkpoint_tenant,
            router.build_call,provider.make_anthropic_call,provider.make_openai_compat_call,client.stream_call)}
        previous=sys.getprofile();trace_before=sys.gettrace()
        self.assertIsNone(previous);self.assertIsNone(trace_before)
        def profile(frame,event,arg):
            if event=='call' and frame.f_code in forbidden:
                observations['forbidden'].append(frame.f_code.co_name)
                raise AssertionError('Forbidden integration entry: '+frame.f_code.co_name)
            if event=='call' and frame.f_code is worker._route_ratified_owned.__code__:
                parent=frame.f_back
                if parent.f_code is worker._route_ratified.__code__:
                    self.assertIsNone(parent.f_locals['rows'].gi_frame,'Queue stream remains open at owned use.')
                observations['owners'].append(frame.f_locals['card_id'])
            if hook is not None:hook(frame,event,arg)
        def trace(frame,event,arg):
            if trace_hook is not None:trace_hook(frame,event,arg)
            if frame.f_code is not worker._route_ratified_owned.__code__:
                return trace if trace_hook is not None else None
            if event=='exception' and isinstance(arg[1],psycopg.Error):
                observations['exceptions'].append(arg[1])
            return trace
        sys.setprofile(profile);sys.settrace(trace)
        try:yield observations
        finally:
            sys.settrace(trace_before);sys.setprofile(previous)
            self.assertEqual(observations['forbidden'],[])

    def new_tenant(self,*,covered):
        tenant=str(uuid4())
        with tenancy.tenant_transaction(self.admin,tenant_id=tenant):
            self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                "VALUES(%s,%s,'Fictional ratification integration campus',true)",
                (tenant,'ratification-integration-'+tenant))
            if covered:self.admin.execute('INSERT INTO spine.case_security_fences '
                '(tenant_id,ratification_capture_complete) VALUES(%s,true)',(tenant,))
            else:self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)',(tenant,))
        return tenant

    def seed_graph(self):
        with tenancy.tenant_transaction(self.admin,tenant_id=self.tenant):
            fence.enter_security_admission(self.admin,tenant_id=self.tenant)
            self.admin.execute('INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) '
                "VALUES(%s,'graph','fictional fixture','2026-08-12','Fictional integration graph')",(self.release_id,))
            self.admin.execute('INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) '
                'VALUES(%s,%s,%s,%s)',(self.tenant,self.release_id,ONTOLOGY,Jsonb({'source':'fictional fixture'})))
            for node,kind in ((ENTITY,'space'),(SEAT,'duty_seat')):
                self.admin.execute('INSERT INTO spine.graph_nodes(tenant_id,release_id,ontology_release,node_id,'
                    'node_type,label,epistemic_class,provenance) '
                    "VALUES(%s,%s,%s,%s,%s,'Fictional integration node','asserted_fact',%s)",
                    (self.tenant,self.release_id,ONTOLOGY,node,kind,Jsonb({'source_document':'fictional-plan.pdf','page':1})))
            self.admin.execute('INSERT INTO spine.graph_edges(tenant_id,release_id,ontology_release,edge_type,'
                'src_node,dst_node,epistemic_class,provenance,attrs) '
                "VALUES(%s,%s,%s,'route_to',%s,%s,'asserted_fact',%s,%s)",
                (self.tenant,self.release_id,ONTOLOGY,ENTITY,SEAT,Jsonb({'source_document':'fictional-plan.pdf','page':1}),
                 Jsonb({'issue_class':'access.entrance'})))
            for i in range(3):
                self.admin.execute('INSERT INTO spine.memberships(tenant_id,member_ref,entity_ref,relation,'
                    'valid_from,source,as_of,mirrored_at) '
                    "VALUES(%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                    (self.tenant,'fictional-integration-member-'+str(i),ENTITY,NOW-timedelta(days=30),
                     NOW-timedelta(hours=1),NOW))

    def owned(self,conn,operation,*,tenant=None):
        with tenancy.tenant_transaction(conn,tenant_id=tenant or self.tenant):return operation(conn)

    def card(self,*,tenant=None,card=None,order=0,base='triage_review'):
        tenant=tenant or self.tenant;card=card or str(uuid4())
        self.owned(self.admin,lambda c:c.execute('INSERT INTO spine.cards(tenant_id,card_id,base,created_at) '
            'VALUES(%s,%s,%s,%s)',(tenant,card,base,NOW+timedelta(seconds=order))),tenant=tenant)
        return card

    def ratify(self,conn,card,*,tenant=None,actor='fictional-current-keeper',reason=' Fictional reason as typed '):
        producer.ratify(conn,tenant_id=tenant or self.tenant,card_id=card,issue_class='access.entrance',
            entity_ref=ENTITY,urgency='routine',safety_adjacent=True,actor_ref=actor,reason=reason)

    def stage_actual(self,card,*,tenant=None,actor='fictional-current-keeper'):
        tenant=tenant or self.tenant
        self.owned(self.app,lambda c:self.ratify(c,card,tenant=tenant,actor=actor),tenant=tenant)
        return self.owned(self.app,lambda c:c.execute('SELECT staging_id::text,literal,payload FROM spine.event_staging '
            "WHERE tenant_id=%s AND card_id=%s AND literal IN ('claim.ratified','claim.reratified') "
            'ORDER BY staging_seq DESC LIMIT 1',(tenant,card)).fetchone(),tenant=tenant)

    def raw(self,card,*,actor=None,literal='claim.ratified',tenant=None):
        tenant=tenant or self.tenant;identity=str(uuid4())
        payload={'issue_class':'access.entrance','entities':[ENTITY],'urgency':'routine',
                 'safety_adjacent':True,'ratification_reason':'Fictional adverse source'}
        if actor is not None:payload['_actor']=actor
        self.owned(self.app,lambda c:c.execute('INSERT INTO spine.event_staging '
            '(staging_id,tenant_id,card_id,literal,payload) VALUES(%s,%s,%s,%s,%s)',
            (identity,tenant,card,literal,Jsonb(payload))),tenant=tenant)
        return identity

    def publish(self,identity,*,tenant=None,conn=None):
        tenant=tenant or self.tenant
        def write(c):
            # Direct exact SQL binding, deliberately not the full fold/hash proof.
            row=c.execute('SELECT card_id,literal,payload FROM spine.event_staging '
                'WHERE tenant_id=%s AND staging_id=%s FOR UPDATE',(tenant,identity)).fetchone()
            card,literal,raw=row;actor=raw['_actor'];body={k:v for k,v in raw.items() if k!='_actor'}
            blob=b'Fictional structural event, not a verified chain'
            event,seq=c.execute('INSERT INTO spine.events(tenant_id,seq,card_id,literal,actor_type,actor_ref,'
                'payload,canonical_bytes,row_hash,fold_staging_id) VALUES(%s,'
                '(SELECT coalesce(max(seq),0)+1 FROM spine.events WHERE tenant_id=%s),%s,%s,%s,%s,%s,%s,%s,%s) '
                'RETURNING event_id::text,seq',(tenant,tenant,card,literal,actor['type'],actor['ref'],
                Jsonb(body),blob,hashlib.sha256(blob).digest(),identity)).fetchone()
            c.execute('UPDATE spine.event_staging SET folded=true WHERE staging_id=%s',(identity,))
            return {'event_id':event,'seq':seq,'literal':literal}
        return write(conn) if conn is not None else self.owned(self.app,write,tenant=tenant)

    def published(self,card,*,actor='fictional-current-keeper'):
        identity,_,_=self.stage_actual(card,actor=actor);return identity,self.publish(identity)

    def quarantine(self,identity):
        def write(c):
            c.execute('INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason,fold_staging_id) '
                "SELECT tenant_id,jsonb_build_object('staging_id',staging_id::text,'card_id',card_id::text,"
                "'literal',literal,'payload',payload),'Fictional terminal source',staging_id "
                'FROM spine.event_staging WHERE staging_id=%s',(identity,))
            c.execute('UPDATE spine.event_staging SET folded=true WHERE staging_id=%s',(identity,))
        self.owned(self.app,write)

    def check_eraser_scope(self):
        # These controls use separate fictional tenants, never queue fixtures.
        row=self.eraser.execute('SELECT rolsuper,rolbypassrls,rolcreatedb,rolcreaterole,'
            'rolinherit,rolreplication FROM pg_roles WHERE rolname=current_user').fetchone()
        self.assertEqual(row,(False,False,False,False,False,False))
        self.assertEqual(self.eraser.execute("SELECT count(*) FROM pg_roles WHERE "
            "(rolsuper OR rolbypassrls OR rolname='ratification_source_writer') "
            "AND pg_has_role(current_user,oid,'MEMBER')").fetchone(),(0,))
        self.assertEqual(self.eraser.execute("SELECT relrowsecurity,relforcerowsecurity,"
            "pg_has_role(current_user,relowner,'MEMBER') FROM pg_class "
            "WHERE oid='spine.event_staging'::regclass").fetchone(),(True,True,False))
        self.assertEqual(self.eraser.execute("SELECT current_setting('row_security')").fetchone(),('on',))
        for role,conn,allowed in (('spine_app',self.app,False),('ratification_eraser',self.eraser,True)):
            self.assertEqual(conn.execute("SELECT has_table_privilege(current_user,"
                "'spine.event_staging','DELETE')").fetchone(),(allowed,),role)
        self.assertEqual(self.eraser.execute("SELECT has_column_privilege(current_user,"
            "'spine.event_staging','staging_id','SELECT'),has_column_privilege(current_user,"
            "'spine.event_staging','tenant_id','SELECT'),has_function_privilege(current_user,"
            "'spine.current_tenant()','EXECUTE')").fetchone(),(True,True,True))
        for privilege in ('INSERT','UPDATE','TRUNCATE'):
            self.assertFalse(self.eraser.execute("SELECT has_table_privilege(current_user,"
                "'spine.event_staging',%s)",(privilege,)).fetchone()[0])
        self.assertEqual(self.eraser.execute("SELECT has_column_privilege(current_user,"
            "'spine.event_staging','payload','SELECT'),has_column_privilege(current_user,"
            "'spine.event_staging','payload','UPDATE'),has_function_privilege(current_user,"
            "'spine.invalidate_ratification_capture(uuid)','EXECUTE')").fetchone(),(False,False,False))
        tenant=self.new_tenant(covered=True);other=self.new_tenant(covered=True)
        own=self.raw(self.card(tenant=tenant),tenant=tenant,actor={'type':'human','ref':'fictional-control'})
        foreign=self.raw(self.card(tenant=other),tenant=other,actor={'type':'human','ref':'fictional-control'})
        with self.assertRaises(psycopg.errors.InsufficientPrivilege) as denied:
            self.owned(self.app,lambda c:c.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',
                                                   (own,)),tenant=tenant)
        self.assertEqual(denied.exception.sqlstate,'42501')
        with self.held(self.eraser,tenant,commit=False):
            self.assertEqual(self.eraser.execute('SELECT spine.current_tenant()::text').fetchone(),(tenant,))
            self.assertEqual(self.eraser.execute('SELECT staging_id::text FROM spine.event_staging').fetchall(),[(own,)])
            self.assertEqual(self.eraser.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',
                                                 (foreign,)).rowcount,0)
            self.assertEqual(self.eraser.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',
                                                 (own,)).rowcount,1)
        for target,identity in ((tenant,own),(other,foreign)):
            self.assertEqual(self.owned(self.observer,lambda c:c.execute('SELECT count(*) FROM spine.event_staging '
                'WHERE staging_id=%s',(identity,)).fetchone(),tenant=target),(1,))
        self.assertEqual(self.eraser.info.transaction_status,TransactionStatus.IDLE)

    def erase(self,identity):
        count=self.owned(self.eraser,lambda c:c.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',
                                                        (identity,)).rowcount)
        self.assertEqual(count,1,'The ordinary eraser must remove the actual selected raw row.')

    def state(self,card,*,tenant=None):
        tenant=tenant or self.tenant
        def read(c):
            state=c.execute('SELECT base,resolve,protect FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
                            (tenant,card)).fetchone()
            staged=c.execute('SELECT staging_id::text,literal,payload,folded FROM spine.event_staging '
                'WHERE tenant_id=%s AND card_id=%s ORDER BY staging_seq',(tenant,card)).fetchall()
            events=c.execute('SELECT event_id::text,seq,literal,actor_type,actor_ref,payload FROM spine.events '
                'WHERE tenant_id=%s AND card_id=%s ORDER BY seq',(tenant,card)).fetchall()
            witnesses=c.execute('SELECT staging_id::text,literal FROM spine.ratification_staging_sources '
                'WHERE tenant_id=%s AND card_id=%s ORDER BY staging_id',(tenant,card)).fetchall()
            counts=tuple(c.execute('SELECT count(*) FROM spine.'+table+' WHERE tenant_id=%s AND card_id=%s',
                (tenant,card)).fetchone()[0] for table in ('impact_snapshots','audiences','notices'))
            return state,staged,events,witnesses,counts
        return self.owned(self.observer,read,tenant=tenant)

    def selected(self,card,*,metadata=False):
        def read(c):
            fence.enter_security_admission(c,tenant_id=self.tenant)
            return worker._ratified_claims(c,tenant_id=self.tenant,card_id=card)
        return self.owned(self.metadata if metadata else self.app,read)

    def queue(self,*,dsn=None):
        return worker._route_ratified(self.legacy,tenant_id=self.tenant,window_at=lambda _: 'business_hours',
                                     now=NOW,draft_dsn=dsn or self.app_dsn)

    def assert_idle(self):
        self.assertFalse(self.legacy.closed);self.assertTrue(self.legacy.autocommit)
        self.assertEqual(self.legacy.info.transaction_status,TransactionStatus.IDLE)
        self.assertEqual(self.legacy.execute("SELECT current_setting('app.tenant_id'),42").fetchone(),(self.tenant,42))

    def test_actual_producer_first_pending_repeat_and_exact_published_pointer(self):
        card=self.card();first=self.stage_actual(card,actor='  fictional-keeper-A  ')
        self.assertEqual(first[1],'claim.ratified');self.assertNotIn('supersedes_seq',first[2])
        self.assertEqual(first[2]['_actor'],{'type':'human','ref':'  fictional-keeper-A  '})
        self.assertEqual(first[2]['ratification_reason'],' Fictional reason as typed ')
        second=self.stage_actual(card)
        self.assertEqual((second[1],second[2]['supersedes_seq']),('claim.reratified',None))
        self.publish(first[0]);second_event=self.publish(second[0]);self.erase(first[0]);self.erase(second[0])
        third=self.stage_actual(card)
        self.assertEqual((third[1],third[2]['supersedes_seq']),('claim.reratified',second_event['seq']))
        fourth=self.stage_actual(card)
        self.assertEqual((fourth[1],fourth[2]['supersedes_seq']),('claim.reratified',None))
        self.assertTrue(self.selected(card)['deferred'])
        self.assertEqual(self.state(card)[0],('triaged','none','none'))

    def test_producer_refuses_unclassifiable_or_uncovered_history_without_new_act(self):
        shapes=[None,False,{'type':'human','ref':'\u200b'}, {'type':'human','ref':12},
                {'type':'human','ref':'fictional-A','extra':True},{'type':'system_job','ref':'fictional-machine'}]
        for actor in shapes:
            with self.subTest(actor=actor):
                card=self.card();self.raw(card,actor=actor);before=self.state(card)
                with self.assertRaisesRegex(ValueError,'cannot be classified'):
                    self.stage_actual(card)
                self.assertEqual(self.state(card),before)
        for mode in ('quarantined','quarantined_erased','pending_erased','published_machine','unknown'):
            with self.subTest(mode=mode):
                if mode=='unknown':
                    tenant=self.new_tenant(covered=False);card=self.card(tenant=tenant)
                    before=self.state(card,tenant=tenant)
                    with self.assertRaisesRegex(ValueError,'coverage is unavailable'):
                        self.stage_actual(card,tenant=tenant)
                    self.assertEqual(self.state(card,tenant=tenant),before);continue
                card=self.card();identity=self.raw(card,actor={'type':'system_job','ref':'fictional-machine'}
                    if mode=='published_machine' else {'type':'human','ref':'fictional-past-keeper'})
                if mode.startswith('quarantined'):self.quarantine(identity)
                if mode.endswith('erased'):self.erase(identity)
                if mode=='published_machine':self.publish(identity)
                before=self.state(card)
                with self.assertRaises(ValueError):self.stage_actual(card)
                self.assertEqual(self.state(card),before)

    def test_newest_invalid_never_falls_back_or_reads_payload_before_admission(self):
        self.assertFalse(self.metadata.execute("SELECT has_column_privilege(current_user,'spine.events','payload','SELECT')").fetchone()[0])
        for actor_type,actor_ref in (('system_job','fictional-job'),('ai_run','fictional-run'),
                                     ('human',''),('human','\u200b')):
            with self.subTest(actor=(actor_type,actor_ref)):
                card=self.card();_,old=self.published(card)
                fresh=self.raw(card,actor={'type':actor_type,'ref':actor_ref},literal='claim.reratified')
                latest=self.publish(fresh);self.assertGreater(latest['seq'],old['seq'])
                before=self.state(card)
                with self.observed():answer=self.selected(card,metadata=True)
                self.assertEqual(answer,{'deferred':True,'defer_reason':'ratification_actor_unestablished',
                                        'ratification':None,'claims':None})
                self.assertEqual(self.state(card),before)
        card=self.card();_,event=self.published(card,actor='fictional\u200b-keeper')
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):self.selected(card,metadata=True)
        answer=self.selected(card);self.assertFalse(answer['deferred']);self.assertEqual(answer['ratification'],event)
        self.assertEqual(answer['claims']['entities'],[ENTITY])
        self.raw(card,actor={'type':'human','ref':'fictional-next'})
        self.assertEqual(self.selected(card,metadata=True)['defer_reason'],'unpublished_ratification')
        self.owned(self.admin,lambda c:c.execute('SELECT spine.invalidate_ratification_capture(%s)',(self.tenant,)))
        self.assertEqual(self.selected(card,metadata=True)['defer_reason'],'capture_unqualified')

    def test_queue_skips_early_invalid_rows_counts_all_and_commits_first_ten_once(self):
        invalid=[]
        for i in range(11):
            card=self.card(order=i,base='triaged');identity=self.raw(card,actor={'type':'system_job','ref':'fictional-job'})
            self.publish(identity);invalid.append(card)
        unclaimed=self.card(order=20,base='triaged')
        pending=self.card(order=21);self.stage_actual(pending)
        held=self.card(order=22);self.published(held);self.stage_actual(held)
        valid=[];identities={}
        for i in range(12):
            card=self.card(order=100+i);_,event=self.published(card);valid.append(card);identities[card]=event
        with self.observed() as observed:result=self.queue()
        self.assertEqual(observed['owners'],valid[:10])
        self.assertEqual({k:result[k] for k in ('routed','drafted','unclaimed','deferred_at_queue','deferred_during_route')},
                         dict(routed=10,drafted=10,unclaimed=2,deferred_at_queue=12,deferred_during_route=0))
        self.assertEqual(result['failures'],[])
        self.assertEqual(result['ratifications'],[{'card_id':card,**identities[card]} for card in valid[:10]])
        for card in valid[:10]:
            state=self.state(card);self.assertEqual(state[0],('active','owner_assigned','impact_assessing'))
            self.assertEqual(state[4],(1,1,1))
        self.assertEqual([self.state(c)[0][0] for c in valid[10:]],['triaged','triaged'])
        second=self.queue();self.assertEqual((second['routed'],second['drafted']),(2,2))
        before={c:self.state(c) for c in valid}
        third=self.queue();self.assertEqual((third['routed'],third['drafted'],third['unclaimed'],third['deferred_at_queue']),(0,0,2,12))
        self.assertEqual({c:self.state(c) for c in valid},before)
        self.assert_idle()

    def test_partial_stream_closes_on_observer_injected_real_sql_error_before_any_route(self):
        cards=[self.card(order=i) for i in range(3)]
        for card in cards:self.published(card)
        before={c:self.state(c) for c in cards};captured={};calls=0
        def trace(frame,event,arg):
            nonlocal calls
            if event=='call' and frame.f_code is worker._declares_named_human.__code__:
                calls+=1
                if calls==2:
                    parent=frame.f_back
                    self.assertIs(parent.f_code,worker._route_ratified.__code__)
                    captured['stream']=parent.f_locals['rows'];captured['cards']=list(parent.f_locals['cards'])
                    # The observer produces the real SQL error. This is an
                    # explicitly injected classifier-boundary failure, not a
                    # claim that product classification generated this query.
                    self.observer.execute('SELECT 1/0')
        with self.observed(trace_hook=trace) as evidence:
            with self.assertRaises(psycopg.errors.DivisionByZero) as raised:self.queue()
        self.assertEqual(evidence['owners'],[])
        self.assertEqual(raised.exception.sqlstate,'22012');self.assertEqual(captured['cards'],cards[:1])
        self.assertIsNone(captured['stream'].gi_frame)
        self.assertEqual({c:self.state(c) for c in cards},before);self.assert_idle()
        with self.observed():retried=self.queue()
        self.assertEqual((retried['routed'],retried['drafted']),(3,3));self.assertEqual(retried['failures'],[])
        self.record('stream_failure_cleanup',sqlstate='22012',injection='observer at second classifier call',
                    selected_before_error=1,stream_closed=True,checkout_reused=True)

    def test_owned_recheck_defers_new_invalid_publication_after_queue_selection(self):
        card=self.card();_,old=self.published(card);new=[]
        def hook(frame,event,arg):
            if event=='call' and frame.f_code is worker._route_ratified_owned.__code__ and not new:
                identity=self.raw(card,actor={'type':'system_job','ref':'fictional-new-job'},literal='claim.reratified')
                new.append(self.publish(identity))
        with self.observed(hook):result=self.queue()
        self.assertGreater(new[0]['seq'],old['seq'])
        self.assertEqual((result['routed'],result['drafted'],result['deferred_at_queue'],result['deferred_during_route']),(0,0,0,1))
        self.assertEqual(result['ratifications'],[]);self.assertEqual(result['failures'],[])
        self.assertEqual(self.state(card)[4],(0,0,0));self.assertEqual(self.state(card)[0][0],'triaged')
        later=self.queue();self.assertEqual((later['deferred_at_queue'],later['deferred_during_route']),(1,0))

    def test_pending_share_and_raw_mutation_reverse_orders_recheck_current_evidence(self):
        for first in ('producer','mutation'):
            for change in ('delete','actor'):
                for commit in (True,False):
                    schedule=dict(first=first,change=change,commit=commit)
                    with self.subTest(**schedule):
                        card=self.card();identity,_,_=self.stage_actual(card)
                        def mutate(c):
                            if change=='delete':
                                self.assertEqual(c.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(identity,)).rowcount,1)
                            else:c.execute("UPDATE spine.event_staging SET payload=jsonb_set(payload,'{_actor}',%s) "
                                'WHERE staging_id=%s',(Jsonb({'type':'system_job','ref':'fictional-edit'}),identity))
                        def contender(c,job,*,first=first,card=card,identity=identity,change=change):
                            with tenancy.tenant_transaction(c,tenant_id=self.tenant):
                                if first=='mutation':self.ratify(c,card)
                                elif change=='delete':
                                    self.assertEqual(c.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(identity,)).rowcount,1)
                                else:c.execute("UPDATE spine.event_staging SET payload=jsonb_set(payload,'{_actor}',%s) "
                                    'WHERE staging_id=%s',(Jsonb({'type':'system_job','ref':'fictional-edit'}),identity))
                            return 'committed'
                        owner_conn=self.eraser if first=='mutation' and change=='delete' else self.app
                        contender_dsn=self.eraser_dsn if first=='producer' and change=='delete' else self.app_dsn
                        with self.held(owner_conn,self.tenant,commit=commit):
                            if first=='producer':self.ratify(owner_conn,card)
                            else:mutate(owner_conn)
                            job=self.start(contender,dsn=contender_dsn)
                            self.blocked(job,owner_conn.info.backend_pid,schedule=schedule)
                        if first=='mutation' and commit:
                            self.finish(job,error=ValueError,message='cannot be classified')
                            expected=1
                        else:
                            self.assertEqual(self.finish(job),'committed')
                            expected=2 if first=='mutation' or commit else 1
                        state=self.state(card)
                        self.assertEqual(len(state[3]),expected)
                        self.assertEqual(state[4],(0,0,0))
                        self.record('pending_row_result',**schedule,witness_count=expected,
                                    producer_refused=first=='mutation' and commit)

    def test_producer_and_route_actual_x_orders_commit_and_rollback(self):
        for first in ('producer','route'):
            for commit in (True,False):
                with self.subTest(first=first,commit=commit):
                    fixed='00000000-0000-4000-8000-000000009510' if first=='route' and not commit else None
                    card=self.card(card=fixed);self.published(card)
                    if first=='producer':
                        def route_job(c,job,*,card=card):
                            c.execute("SELECT set_config('app.tenant_id',%s,false)",(self.tenant,))
                            return worker._route_ratified_owned(c,tenant_id=self.tenant,card_id=card,
                                draft_dsn=make_conninfo(self.app_dsn,application_name=job.name+'-owner'),
                                calendar_window='business_hours',now=NOW)
                        with self.held(self.app,self.tenant,commit=commit):
                            self.ratify(self.app,card);job=self.start(route_job)
                            self.blocked(job,self.app.info.backend_pid,schedule={'first':first,'commit':commit},
                                         owner_name=job.name+'-owner')
                        result=self.finish(job)
                        self.assertEqual((result['routed'],result['drafted'],result['deferred']),
                                         (0,0,1) if commit else (1,1,0))
                    else:
                        held=threading.Event();owner_pid=[]
                        def route_job(c,job,*,card=card,commit=commit,held=held,owner_pid=owner_pid):
                            c.execute("SELECT set_config('app.tenant_id',%s,false)",(self.tenant,))
                            def pause(frame,event,arg):
                                if event=='return' and frame.f_code is worker._ratified_claims.__code__ and arg and not arg['deferred']:
                                    owner_pid.append(frame.f_locals['conn'].info.backend_pid);held.set()
                                    if not job.release.wait(8):raise AssertionError('Fixture owner release missing.')
                            dsn=make_conninfo(self.app_dsn,application_name=(job.name+'-owner' if commit
                                else 'ratification-commit-refusal-'+job.name))
                            with self.observed(pause):return worker._route_ratified_owned(c,tenant_id=self.tenant,
                                card_id=card,draft_dsn=dsn,calendar_window='business_hours',now=NOW)
                        owner=self.start(route_job)
                        try:
                            self.assertTrue(held.wait(4));self.assertEqual(len(owner_pid),1)
                            def producer_job(c,job,*,card=card):
                                with tenancy.tenant_transaction(c,tenant_id=self.tenant):self.ratify(c,card)
                                return 'committed'
                            waiting=self.start(producer_job)
                            self.blocked(waiting,owner_pid[0],schedule={'first':first,'commit':commit})
                        finally:owner.release.set()
                        if commit:
                            self.assertEqual(self.finish(owner)['routed'],1)
                            self.finish(waiting,error=ValueError,message='cannot be ratified')
                        else:
                            self.finish(owner,error=psycopg.errors.RaiseException,message='Fictional ratification commit refusal')
                            self.assertEqual(self.finish(waiting),'committed')
                    state=self.state(card)
                    routed=(first=='producer' and not commit) or (first=='route' and commit)
                    self.assertEqual(state[0][0],'active' if routed else 'triaged')
                    self.assertEqual(state[4],(1,1,1) if routed else (0,0,0))
                    self.record('source_x_result',first=first,commit=commit,routed=routed)

    def test_commit_failure_keeps_truthful_counts_and_private_diagnostics_then_retries_once(self):
        card=self.card(card='00000000-0000-4000-8000-000000009520');self.published(card)
        before=self.state(card)
        dsn=make_conninfo(self.app_dsn,application_name='ratification-commit-refusal')
        with self.observed() as evidence:result=self.queue(dsn=dsn)
        self.assertTrue(any(isinstance(e,psycopg.errors.RaiseException)
            and 'Fictional ratification commit refusal' in str(e) and SENTINEL in str(e)
            for e in evidence['exceptions']),'The exact real fixture exception was not observed.')
        self.assertEqual((result['routed'],result['drafted']),(0,0));self.assertEqual(result['ratifications'],[])
        self.assertEqual(self.state(card),before)
        self.assertEqual(result['failures'],[{'card_id':card,'error':'route: RaiseException'}])
        self.assertNotIn(SENTINEL,repr(result));self.assert_idle()
        retry=self.queue();self.assertEqual((retry['routed'],retry['drafted']),(1,1));self.assertEqual(retry['failures'],[])
        after=self.state(card);self.assertEqual(after[4],(1,1,1))
        again=self.queue();self.assertEqual((again['routed'],again['drafted']),(0,0));self.assertEqual(self.state(card),after)
