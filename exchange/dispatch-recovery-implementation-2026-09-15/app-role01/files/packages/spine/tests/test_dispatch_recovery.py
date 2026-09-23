"""Actual PG witnesses for owned preparation and fresh recovery entry.

Fictional fixtures. No provider call, full AC-10 claim, or hidden corpus.
"""
import json
import threading
import time
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from unittest.mock import patch

import psycopg
from packages.spine.notify import dispatch, send
from packages.spine.notify.compose import record_approval
from packages.spine.notify.draft import assess_and_draft
from packages.spine.notify.freeze import set_freeze
from packages.spine.notify.token import issue_token
from packages.spine.tests import db_util, test_send_worker as legacy
from packages.spine.worker import _dispatch

T=legacy.T1


class Prepared(Exception):
    pass


class CheckedAdapter:
    def __init__(self, conn=None):
        self.conn=conn
        self.sent=[]
    def send(self, *, endpoint, body, client_ref, subject=None):
        if self.conn is not None:
            assert self.conn.info.transaction_status == psycopg.pq.TransactionStatus.IDLE
            assert self.conn.autocommit
            row=self.conn.execute('SELECT state FROM spine.delivery_projections '
                                  'WHERE tenant_id=%s AND delivery_id=%s',(T,client_ref)).fetchone()
            assert row==('sending',), row
        self.sent.append(client_ref)
        return 'FAKE-'+client_ref


class DispatchRecovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        legacy.SendWorker.setUpClass()
        cls.conn=legacy.SendWorker.conn
        cls.ontology=legacy.SendWorker.ontology
        cls.counter=0
    @classmethod
    def tearDownClass(cls):
        legacy.SendWorker.tearDownClass()
        db_util.stop_db()
    def setUp(self):
        legacy.SendWorker.setUp(self)
    def connect(self):
        c=psycopg.connect(db_util.DSN,autocommit=True)
        c.execute("SELECT set_config('app.tenant_id',%s,false)",(T,))
        c.execute("SET statement_timeout='8s'")
        return c
    def authorized(self, people=1, declared=False):
        space='dispatch-recovery-'+uuid.uuid4().hex.translate(str.maketrans('0123456789','ghijklmnop'))
        c=self.conn
        c.execute("INSERT INTO spine.graph_nodes (tenant_id,release_id,ontology_release,node_id,node_type,label,epistemic_class,provenance) "
                  "VALUES (%s,%s,%s,%s,'space','Recovery Hall','asserted_fact','{\"source_document\":\"fictional.pdf\"}')",
                  (T,legacy.RELEASE,self.ontology,space))
        card=str(c.execute("INSERT INTO spine.cards (tenant_id,base) VALUES (%s,'triaged') RETURNING card_id",(T,)).fetchone()[0])
        dep=None;refs=[]
        for i in range(people):
            ref='fictional-'+str(uuid.uuid4());refs.append(ref)
            if declared:
                dep=c.execute("INSERT INTO spine.declared_dependencies (tenant_id,member_ref,target_ref,target_kind,relation,placed_at) "
                              "VALUES (%s,%s,%s,'space','depends on it',%s) RETURNING dep_id",(T,ref,space,legacy.NOW-timedelta(days=5))).fetchone()[0]
            else:
                c.execute("INSERT INTO spine.memberships (tenant_id,member_ref,entity_ref,relation,valid_from,source,as_of,mirrored_at) "
                          "VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                          (T,ref,space,legacy.NOW-timedelta(days=30),legacy.NOW-timedelta(hours=1),legacy.NOW))
            type(self).counter+=1
            endpoint=f'+155501{type(self).counter:02d}'
            c.execute("INSERT INTO spine.member_contacts (tenant_id,member_ref,channel,endpoint,source,as_of,mirrored_at) "
                      "VALUES (%s,%s,'sms',%s,'sis.contacts',%s,%s)",(T,ref,endpoint,legacy.NOW,legacy.NOW))
        drafted=assess_and_draft(c,tenant_id=T,card_id=card,entities=[space],owner_ref='fictional-operator',now=legacy.NOW)
        notice=drafted['notice_id']
        approval=record_approval(c,tenant_id=T,notice_id=notice,approver_ref=legacy.APPROVER,reason='Fictional recovery witness')
        outbox=str(c.execute("INSERT INTO spine.outbox (tenant_id,side_effect_type,payload_ref) VALUES (%s,'notice.dispatch',%s) RETURNING outbox_id",
                            (T,json.dumps({'notice_id':notice}))).fetchone()[0])
        return card,notice,outbox,approval,dep
    def prepare(self, item):
        with patch.object(send,'_drive_queued',side_effect=Prepared('after durable handoff')):
            with self.assertRaises(Prepared):
                send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='fictional-worker',adapter=CheckedAdapter())
        self.conn.execute("UPDATE spine.delivery_projections SET deferred_until=clock_timestamp()-interval '1 second' "
                          "WHERE tenant_id=%s AND notice_id=%s AND deferred_until IS NOT NULL",(T,item[1]))
        return self.conn.execute('SELECT delivery_id,recipient_ref,endpoint,channel FROM spine.delivery_projections '
                                 'WHERE tenant_id=%s AND notice_id=%s ORDER BY recipient_ref',(T,item[1])).fetchall()
    def snapshot(self,item):
        c=self.conn
        return (c.execute('SELECT state FROM spine.outbox WHERE outbox_id=%s',(item[2],)).fetchone()[0],
                c.execute('SELECT state FROM spine.notices WHERE notice_id=%s',(item[1],)).fetchone()[0],
                c.execute('SELECT count(*) FROM spine.delivery_projections WHERE notice_id=%s',(item[1],)).fetchone()[0],
                c.execute("SELECT count(*) FROM spine.event_staging WHERE card_id=%s AND literal='notice.dispatched'",(item[0],)).fetchone()[0])
    def wait_blocked(self,pid):
        end=time.monotonic()+5
        while time.monotonic()<end:
            row=self.conn.execute('SELECT wait_event_type FROM pg_stat_activity WHERE pid=%s',(pid,)).fetchone()
            if row==('Lock',):
                print(json.dumps({'observed_blocked_backend':pid}),flush=True)
                return
            time.sleep(.01)
        self.fail('The real backend did not reach a lock wait')
    def blocked_drive(self,item,change):
        row=self.prepare(item)[0]
        with self.connect() as blocker, ThreadPoolExecutor(max_workers=1) as pool:
            with blocker.transaction():
                blocker.execute('SELECT 1 FROM spine.delivery_projections WHERE delivery_id=%s FOR UPDATE',(row[0],))
                ready=threading.Event();state={}
                def work():
                    with self.connect() as c:
                        adapter=CheckedAdapter(c);state.update(pid=c.info.backend_pid,adapter=adapter);ready.set()
                        try:
                            state['result']=send._drive_queued(c,tenant_id=T,card_id=item[0],notice_id=item[1],adapters={'sms':adapter})
                        except Exception as exc:
                            state['exception']=exc
                future=pool.submit(work);self.assertTrue(ready.wait(3));self.wait_blocked(state['pid'])
                change(row)
            future.result(timeout=10)
        self.assertEqual(state['adapter'].sent,[])
        return state,row
    def test_preparation_exception_rolls_back_before_durable_release(self):
        item=self.authorized(people=2);adapter=CheckedAdapter(self.conn)
        original=send._seal
        def broken(cur,t,c,literal,payload):
            original(cur,t,c,literal,payload)
            if literal=='notice.dispatched': raise RuntimeError('fictional materialization failure')
        with patch.object(send,'_seal',side_effect=broken):
            with self.assertRaisesRegex(RuntimeError,'materialization failure'):
                send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='same-label',adapter=adapter)
        self.assertEqual(self.snapshot(item),('pending','approved',0,0))
        self.assertEqual(adapter.sent,[])
        self.assertEqual(self.conn.execute('SELECT attempt_count FROM spine.outbox WHERE outbox_id=%s',(item[2],)).fetchone()[0],1)
        send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='same-label',adapter=adapter)
        self.assertEqual(len(adapter.sent),2)
    def test_provider_entry_sees_durable_complete_fanout_and_idle_connection(self):
        item=self.authorized(people=3);adapter=CheckedAdapter(self.conn)
        send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='worker',adapter=adapter)
        self.assertEqual(self.snapshot(item),('executed','notice_active',3,1))
        self.assertEqual(len(set(adapter.sent)),3)
    def test_public_connection_contract_refuses_before_claim(self):
        item=self.authorized()
        with self.conn.transaction():
            with self.assertRaisesRegex(ValueError,'transaction open'):
                send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='worker',adapter=CheckedAdapter())
        self.assertEqual(self.snapshot(item),('pending','approved',0,0))
        with self.connect() as c:
            c.execute("SET default_transaction_isolation='repeatable read'")
            with self.assertRaisesRegex(ValueError,'READ COMMITTED'):
                send.run_send(c,tenant_id=T,outbox_id=item[2],claimant='worker',adapter=CheckedAdapter())
        self.assertEqual(self.snapshot(item),('pending','approved',0,0))
    def test_real_parent_wait_cannot_extend_one_second_lease(self):
        item=self.authorized();ready=threading.Event();state={}
        original=send.claim_for_send
        def short(conn,**kw):
            kw['lease_seconds']=1
            return original(conn,**kw)
        with self.connect() as blocker, ThreadPoolExecutor(max_workers=1) as pool:
            with blocker.transaction(),patch.object(send,'claim_for_send',side_effect=short):
                blocker.execute('SELECT 1 FROM spine.cards WHERE card_id=%s FOR NO KEY UPDATE',(item[0],))
                def work():
                    with self.connect() as c:
                        state['pid']=c.info.backend_pid;ready.set()
                        try: send.run_send(c,tenant_id=T,outbox_id=item[2],claimant='worker',adapter=CheckedAdapter(c))
                        except Exception as exc: state['exception']=exc
                f=pool.submit(work);self.assertTrue(ready.wait(3));self.wait_blocked(state['pid'])
                time.sleep(1.2)
            f.result(timeout=10)
        self.assertIsInstance(state.get('exception'),dispatch.EpochStale)
        self.assertEqual(self.snapshot(item),('pending','approved',0,0))
    def test_claim_reaper_excludes_live_locked_and_executed_work(self):
        items=[self.authorized() for _ in range(5)]
        for i,item in enumerate(items): dispatch.claim_for_send(self.conn,tenant_id=T,outbox_id=item[2],claimant=str(i),lease_seconds=-1 if i not in (1,4) else 60)
        dispatch.proceed_to_wire(self.conn,tenant_id=T,outbox_id=items[4][2],claimant='4')
        with self.connect() as blocker:
            with blocker.transaction():
                blocker.execute('SELECT 1 FROM spine.outbox WHERE outbox_id=%s FOR UPDATE',(items[0][2],))
                self.assertEqual(dispatch.recover_expired_claims(self.conn,tenant_id=T,limit=1),1)
                self.assertEqual(self.conn.execute('SELECT state FROM spine.outbox WHERE outbox_id=%s',(items[0][2],)).fetchone()[0],'claimed')
                self.assertEqual(self.conn.execute('SELECT state FROM spine.outbox WHERE outbox_id=%s',(items[1][2],)).fetchone()[0],'claimed')
                self.assertEqual(self.conn.execute('SELECT state FROM spine.outbox WHERE outbox_id=%s',(items[4][2],)).fetchone()[0],'executed')
        self.assertEqual(dispatch.recover_expired_claims(self.conn,tenant_id=T),2)
    def test_two_workers_consume_one_outbox_without_duplicate_recipients(self):
        item=self.authorized(people=2);barrier=threading.Barrier(2)
        def work():
            with self.connect() as c:
                adapter=CheckedAdapter(c);barrier.wait(timeout=3)
                try: send.run_send(c,tenant_id=T,outbox_id=item[2],claimant='shared-worker-label',adapter=adapter);out='sent'
                except dispatch.EpochStale: out='refused'
                return out,adapter.sent
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures=[pool.submit(work) for _ in range(2)];results=[f.result(timeout=10) for f in futures]
        self.assertEqual(sorted(r[0] for r in results),['refused','sent'])
        self.assertEqual(sum(len(r[1]) for r in results),2)
        self.assertEqual(self.snapshot(item),('executed','notice_active',2,1))
    def test_stop_that_wins_during_row_wait_is_withheld(self):
        item=self.authorized()
        def stop(row):
            with self.conn.transaction(),self.conn.cursor() as cur:
                send.record_endpoint_suppression(cur,tenant_id=T,channel='sms',endpoint=row[2],suppressed=True,source='fictional-stop')
        state,row=self.blocked_drive(item,stop)
        self.assertNotIn('exception',state)
        self.assertEqual(state['result']['withheld'],1)
        self.assertEqual(self.conn.execute('SELECT state,detail FROM spine.delivery_projections WHERE delivery_id=%s',(row[0],)).fetchone(),('endpoint_suppressed','opted_out'))
    def test_declaration_withdrawal_that_wins_during_wait_is_withheld(self):
        item=self.authorized(declared=True)
        state,row=self.blocked_drive(item,lambda r:self.conn.execute('UPDATE spine.declared_dependencies SET revoked_at=now() WHERE dep_id=%s',(item[4],)))
        self.assertNotIn('exception',state)
        self.assertEqual(state['result']['withheld'],1)
        self.assertEqual(self.conn.execute('SELECT state,detail FROM spine.delivery_projections WHERE delivery_id=%s',(row[0],)).fetchone(),('endpoint_suppressed','declaration_revoked'))
    def test_case_token_revocation_during_row_wait_refuses_entry(self):
        item=self.authorized();token=issue_token(self.conn,tenant_id=T,approval_id=item[3],kind='case')
        state,row=self.blocked_drive(item,lambda r:self.conn.execute('UPDATE spine.approval_tokens SET revoked_at=clock_timestamp() WHERE token_id=%s',(token,)))
        self.assertIsInstance(state.get('exception'),dispatch.EpochStale)
        self.assertEqual(self.conn.execute('SELECT state FROM spine.delivery_projections WHERE delivery_id=%s',(row[0],)).fetchone(),('queued',))
    def test_expiry_passing_during_row_wait_refuses_entry(self):
        item=self.authorized()
        self.conn.execute("UPDATE spine.notices SET expiry=clock_timestamp()+interval '1 second' WHERE notice_id=%s",(item[1],))
        state,row=self.blocked_drive(item,lambda r:time.sleep(1.2))
        self.assertIsInstance(state.get('exception'),dispatch.EpochStale)
        self.assertEqual(self.conn.execute('SELECT state FROM spine.delivery_projections WHERE delivery_id=%s',(row[0],)).fetchone(),('queued',))
    def test_supported_freeze_that_wins_during_row_wait_refuses_entry(self):
        item=self.authorized()
        state,row=self.blocked_drive(item,lambda r:set_freeze(self.conn,actor_ref='fictional-operator',reason='Fictional recovery hold',frozen=True,tenant_id=T))
        self.assertIsInstance(state.get('exception'),dispatch.EpochStale)
        self.assertEqual(self.conn.execute('SELECT state FROM spine.delivery_projections WHERE delivery_id=%s',(row[0],)).fetchone(),('queued',))
    def test_completed_dispatch_continues_under_later_freeze_idempotently(self):
        item=self.authorized();adapter=CheckedAdapter(self.conn)
        with patch.object(send,'_activate',side_effect=Prepared('after results')):
            with self.assertRaises(Prepared):send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='worker',adapter=adapter)
        before=self.conn.execute('SELECT delivery_id,state,receipt_ref FROM spine.delivery_projections WHERE notice_id=%s',(item[1],)).fetchall()
        set_freeze(self.conn,actor_ref='fictional-operator',reason='Fictional after-wire hold',frozen=True,tenant_id=T)
        fresh=CheckedAdapter(self.conn)
        send.continue_dispatching(self.conn,tenant_id=T,adapter=fresh)
        send.continue_dispatching(self.conn,tenant_id=T,adapter=fresh)
        self.assertEqual(fresh.sent,[])
        self.assertEqual(self.snapshot(item),('executed','notice_active',1,1))
        self.assertEqual(before,self.conn.execute('SELECT delivery_id,state,receipt_ref FROM spine.delivery_projections WHERE notice_id=%s',(item[1],)).fetchall())
    def test_sending_is_not_completed_or_reset_by_continuation(self):
        item=self.authorized();rows=self.prepare(item)
        send._move(self.conn,tenant_id=T,card_id=item[0],delivery_id=rows[0][0],expect='queued',to='sending')
        adapter=CheckedAdapter(self.conn)
        outputs=send.continue_dispatching(self.conn,tenant_id=T,adapter=adapter)
        output=next(x for x in outputs if x['notice_id']==item[1])
        self.assertEqual(output['unresolved_sending'],1)
        self.assertEqual(adapter.sent,[])
        self.assertEqual(self.snapshot(item),('executed','dispatching',1,1))
        self.assertEqual(self.conn.execute('SELECT state FROM spine.delivery_projections WHERE delivery_id=%s',(rows[0][0],)).fetchone(),('sending',))
        self.assertFalse(send._activate(self.conn,tenant_id=T,notice_id=item[1]))

    def receipt(self, item):
        rows=send.reconcile_dispatch_receipts(self.conn,tenant_id=T)
        return next((row for row in rows if row['outbox_id']==item[2]),None)
    def test_ack_requires_exact_fold_and_late_callback_still_lands(self):
        from packages.spine.store.fold import fold_staging
        item=self.authorized();adapter=CheckedAdapter(self.conn)
        send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='worker',adapter=adapter)
        reference=self.conn.execute("SELECT payload_ref->'dispatch_preparation' FROM spine.outbox WHERE outbox_id=%s",(item[2],)).fetchone()[0]
        self.assertEqual(reference['notice_id'],item[1])
        self.assertEqual(reference['approval_id'],str(item[3]))
        self.assertEqual(self.receipt(item),{'outbox_id':item[2],'proof':'pending'})
        self.assertEqual(self.snapshot(item)[0],'executed')
        fold_staging(self.conn,tenant_id=T)
        self.assertEqual(self.receipt(item),{'outbox_id':item[2],'proof':'sealed','handoff':'acknowledged'})
        self.assertEqual(self.snapshot(item)[0],'acknowledged')
        self.assertIsNone(self.receipt(item))
        send.record_dlr(self.conn,tenant_id=T,provider_ref='FAKE-'+adapter.sent[0],status='delivered')
        self.assertEqual(self.conn.execute('SELECT state FROM spine.delivery_projections WHERE delivery_id=%s',(adapter.sent[0],)).fetchone(),('carrier_delivered',))
        self.assertEqual(self.snapshot(item)[0],'acknowledged')
    def test_sealed_queued_sending_and_ambiguous_work_are_not_acknowledged(self):
        from packages.spine.store.fold import fold_staging
        items=[]
        for state in ('queued','sending','outcome_ambiguous'):
            item=self.authorized();row=self.prepare(item)[0];items.append(item)
            if state!='queued':
                send._move(self.conn,tenant_id=T,card_id=item[0],delivery_id=row[0],expect='queued',to='sending')
            if state=='outcome_ambiguous':
                send._move(self.conn,tenant_id=T,card_id=item[0],delivery_id=row[0],expect='sending',to='outcome_ambiguous',detail='Fictional lost provider response')
            if state!='sending':
                send._activate(self.conn,tenant_id=T,notice_id=item[1])
        fold_staging(self.conn,tenant_id=T)
        for item in items:
            self.assertEqual(self.receipt(item),{'outbox_id':item[2],'proof':'sealed','handoff':'incomplete'})
            self.assertEqual(self.snapshot(item)[0],'executed')
    def test_actual_quarantine_cannot_acknowledge_or_remint(self):
        from packages.spine.store import fold
        item=self.authorized();adapter=CheckedAdapter(self.conn)
        send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='worker',adapter=adapter)
        original=fold._canonical
        def poison(envelope):
            if envelope.get('payload',{}).get('dispatch_outbox_id')==item[2]:
                raise ValueError('Fictional row-local serialization failure')
            return original(envelope)
        # Inject only the row-local serializer failure; the actual fold writes
        # quarantine and the shared INSERT trigger binds its real identity.
        with patch.object(fold,'_canonical',side_effect=poison):
            fold.fold_staging(self.conn,tenant_id=T)
        self.assertEqual(self.receipt(item),{'outbox_id':item[2],'proof':'quarantined'})
        before=self.snapshot(item)
        self.assertEqual(dispatch.recover_expired_claims(self.conn,tenant_id=T),0)
        self.assertEqual(self.receipt(item),{'outbox_id':item[2],'proof':'quarantined'})
        self.assertEqual(self.snapshot(item),before)
        self.assertEqual(len(adapter.sent),1)
    def test_same_context_sibling_event_cannot_acknowledge_this_outbox(self):
        from packages.spine.store.fold import fold_staging
        item=self.authorized();adapter=CheckedAdapter(self.conn)
        send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='worker',adapter=adapter)
        # Same tenant/card/literal/actor, but a different actual outbox ID.
        # Neither a latest-event lookup nor actor/literal alone earns this ack.
        with self.conn.transaction(),self.conn.cursor() as cur:
            sibling=send._seal(cur,T,item[0],'notice.dispatched',
                {'notice_id':item[1],'approval_id':str(item[3]),'dispatch_outbox_id':str(uuid.uuid4())})
            cur.execute("UPDATE spine.outbox SET payload_ref=jsonb_set(payload_ref,'{dispatch_preparation,staging_id}',to_jsonb(%s::text)) WHERE outbox_id=%s",(sibling,item[2]))
        fold_staging(self.conn,tenant_id=T)
        self.assertEqual(self.receipt(item),{'outbox_id':item[2],'proof':'unavailable'})
        self.assertEqual(self.snapshot(item)[0],'executed')
    def test_legacy_or_malformed_binding_is_not_zero_effect_or_new_authority(self):
        item=self.authorized();adapter=CheckedAdapter(self.conn)
        send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='worker',adapter=adapter)
        self.conn.execute("UPDATE spine.outbox SET payload_ref=payload_ref-'dispatch_preparation' WHERE outbox_id=%s",(item[2],))
        self.assertEqual(self.receipt(item),{'outbox_id':item[2],'proof':'unavailable'})
        self.assertEqual(self.snapshot(item)[0],'executed')
        self.conn.execute("UPDATE spine.outbox SET payload_ref=jsonb_set(payload_ref,'{dispatch_preparation}','[]'::jsonb) WHERE outbox_id=%s",(item[2],))
        self.assertEqual(self.receipt(item),{'outbox_id':item[2],'proof':'unavailable'})
        self.assertEqual(self.snapshot(item)[0],'executed')
        with self.assertRaises(dispatch.EpochStale):
            send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='again',adapter=adapter)
        self.assertEqual(len(adapter.sent),1)
