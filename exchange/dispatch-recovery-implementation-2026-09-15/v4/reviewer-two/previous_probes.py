"""Independent dispatch v2 counterexamples and selected maintained controls."""
from concurrent.futures import ThreadPoolExecutor
import json
import ast
import copy
import traceback
from pathlib import Path
import threading
import time
import unittest
import uuid
from unittest.mock import patch

from packages.spine.tests import test_dispatch_recovery as fixture
from packages.spine.tests import test_send_worker as legacy
from packages.spine.notify import send, compose, dispatch
from packages.spine.notify.token import issue_token
from packages.spine.tests import test_dispatch_record_isolation as isolation
from packages.spine.store.fold import fold_staging
from packages.spine.worker import _dispatch

T=fixture.T
observations=[]


class Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture.DispatchRecovery.setUpClass()
        cls.conn=fixture.DispatchRecovery.conn
        cls.ontology=fixture.DispatchRecovery.ontology
        cls.counter=0
    @classmethod
    def tearDownClass(cls):fixture.DispatchRecovery.tearDownClass()
    setUp=fixture.DispatchRecovery.setUp
    authorized=fixture.DispatchRecovery.authorized
    connect=fixture.DispatchRecovery.connect
    prepare=fixture.DispatchRecovery.prepare
    snapshot=fixture.DispatchRecovery.snapshot
    legacy_due=fixture.DispatchRecovery.legacy_due
    recovery_record=fixture.DispatchRecovery.recovery_record
    stored_due=isolation.StoredApprovalRecovery.stored_due
    blocked_drive=fixture.DispatchRecovery.blocked_drive
    wait_blocked=fixture.DispatchRecovery.wait_blocked
    test_f_current_token_after_wait=fixture.DispatchRecovery.test_case_token_revocation_during_row_wait_refuses_entry
    _dispatching_with_hand_minted_approval=legacy.SendWorker._dispatching_with_hand_minted_approval

    # Explicitly reused unchanged maintained methods, not independent authorship.
    test_b_unrelated_faults_remain_visible=fixture.DispatchRecovery.test_release_keeps_unrelated_valueerror_and_actual_database_fault_visible
    test_c_missing_body_worker_progress=fixture.DispatchRecovery.test_legacy_refusal_does_not_block_independent_receipt_and_debt
    test_d_later_queued_neighbor_progress=fixture.DispatchRecovery.test_legacy_refusal_keeps_later_queued_neighbor_releasing

    def wait_for(self, owner_pid, waiter_pid):
        until=time.monotonic()+4
        while time.monotonic()<until:
            if self.conn.execute('SELECT %s=ANY(pg_blocking_pids(%s))',
                                 (owner_pid,waiter_pid)).fetchone()[0]:return
            time.sleep(.01)
        self.fail('Activation did not block on the real delivery-entry transaction')

    def test_a_actual_entry_commit_is_seen_after_activation_wait(self):
        item=self.authorized()
        row=self.prepare(item)[0]
        traces=self.conn.execute('SELECT s.inclusion_traces FROM spine.notices n '
            'JOIN spine.approvals a ON a.approval_id=n.approval_id '
            "JOIN spine.impact_snapshots s ON s.snapshot_id=(a.artifact->>'snapshot_id')::uuid "
            'WHERE n.notice_id=%s',(item[1],)).fetchone()[0]
        entered=threading.Event();release=threading.Event();activating=threading.Event();state={}
        original=send._move
        def delayed(conn,**kwargs):
            out=original(conn,**kwargs)
            if str(kwargs.get('delivery_id'))==str(row[0]) and kwargs.get('to')=='sending':
                state['entry_pid']=conn.info.backend_pid
                entered.set()
                if not release.wait(5):raise AssertionError('Review fixture timed out before releasing entry')
            return out
        def enter():
            with self.connect() as conn:
                return send._begin_delivery(conn,tenant_id=T,card_id=item[0],notice_id=item[1],
                    delivery_id=row[0],recipient_ref=row[1],endpoint=row[2],channel=row[3],traces=traces)
        def activate():
            with self.connect() as conn:
                state['activation_pid']=conn.info.backend_pid;activating.set()
                return send._activate(conn,tenant_id=T,notice_id=item[1])
        with patch.object(send,'_move',side_effect=delayed),ThreadPoolExecutor(max_workers=2) as pool:
            entry=pool.submit(enter)
            try:
                self.assertTrue(entered.wait(4))
                activation=pool.submit(activate)
                self.assertTrue(activating.wait(4))
                self.wait_for(state['entry_pid'],state['activation_pid'])
            finally:release.set()
            entry_result=entry.result(timeout=6)
            activated=activation.result(timeout=6)
        state.update(entry_result=entry_result,activated=activated,
                     notice=self.snapshot(item)[1],
                     delivery=self.conn.execute('SELECT state FROM spine.delivery_projections '
                         'WHERE delivery_id=%s',(row[0],)).fetchone()[0])
        observations.append({'case':'actual-entry-wait',**state});print(json.dumps(observations[-1]),flush=True)
        self.assertIsNone(entry_result)
        self.assertFalse(activated)
        self.assertEqual((state['notice'],state['delivery']),('dispatching','sending'))

    def test_z_missing_link_rule_is_record_local_not_a_worker_abort(self):
        ready=self.authorized();initial=fixture.CheckedAdapter(self.conn)
        send.run_send(self.conn,tenant_id=T,outbox_id=ready[2],claimant='fictional-ready',adapter=initial)
        self.assertEqual(len(initial.sent),1)
        fold_staging(self.conn,tenant_id=T)
        self.assertEqual(self.snapshot(ready)[0],'executed')
        artifact=self.conn.execute('SELECT artifact FROM spine.approvals WHERE approval_id=%s',
                                   (ready[3],)).fetchone()[0]
        self.assertIsInstance(artifact['rendered_body'],str)
        del artifact['link_rule']
        suffix='independent-'+uuid.uuid4().hex.translate(str.maketrans('0123456789','ghijklmnop'))
        self.conn.execute('INSERT INTO spine.graph_nodes '
            '(tenant_id,release_id,ontology_release,node_id,node_type,label,epistemic_class,provenance) '
            "VALUES(%s,%s,%s,%s,'space','Fictional incomplete-record hall','asserted_fact',"
            "'{\"source_document\":\"fictional.pdf\"}')",(T,legacy.RELEASE,self.ontology,'space-d1-'+suffix))
        card,notice=self._dispatching_with_hand_minted_approval(suffix,artifact,b'\0'*32)
        self.conn.execute('INSERT INTO spine.delivery_projections '
            '(tenant_id,notice_id,recipient_ref,channel,endpoint,state) '
            "VALUES(%s,%s,'fictional-incomplete','sms','+15550199','queued')",(T,notice))
        original=self.recovery_record(notice)
        adapter=fixture.CheckedAdapter(self.conn);errors=[];states=[];results=[]
        with patch.object(send,'dispatch_recovery_debt',wraps=send.dispatch_recovery_debt) as debt:
            for _ in range(2):
                try:results.append(_dispatch(self.conn,tenant_id=T,adapter=adapter,claimant='fictional-incomplete'))
                except Exception as exc:errors.append({'type':type(exc).__name__,'detail':str(exc)})
                states.append(self.snapshot(ready)[0])
            debt_calls=debt.call_count
        manual=send._reconcile_dispatch_receipt(self.conn,tenant_id=T,outbox_id=ready[2])
        # A direct acknowledgement after worker failure proves the healthy
        # receipt is consumable. A cured worker already acknowledges it.
        if manual is None:self.assertEqual(states[-1],'acknowledged')
        else:self.assertEqual(manual.get('handoff'),'acknowledged')
        obs={'case':'missing-link-rule','worker_errors':errors,'healthy_states':states,
             'debt_calls':debt_calls,'new_calls':len(adapter.sent),'direct_receipt':manual,
             'incomplete_record_unchanged':self.recovery_record(notice)==original}
        observations.append(obs);print(json.dumps(obs),flush=True)
        self.assertEqual(adapter.sent,[])
        self.assertEqual(self.recovery_record(notice),original)
        self.assertEqual(errors,[],'A missing stored hash-input field is record-local; preserve refusal and independent recovery')
        self.assertEqual(states,['acknowledged','acknowledged'])
        self.assertEqual(debt_calls,2)


    def test_e_moved_epoch_check_retains_resume_and_release_refusals(self):
        item=self.authorized();row=self.prepare(item)[0]
        token=issue_token(self.conn,tenant_id=T,approval_id=item[3],kind='case')
        self.conn.execute('UPDATE spine.approval_tokens SET revoked_at=clock_timestamp() WHERE token_id=%s',(token,))
        adapter=fixture.CheckedAdapter(self.conn)
        staged=lambda:self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE card_id=%s AND literal='delivery.release_refused'",(item[0],)).fetchone()[0]
        before=staged()
        with self.assertRaises(dispatch.EpochStale) as caught:
            send.resume_send(self.conn,tenant_id=T,notice_id=item[1],adapter=adapter)
        self.assertIn('REVOKED',str(caught.exception))
        self.assertEqual(staged(),before)
        result=send.release_deferred(self.conn,tenant_id=T,adapter=adapter)
        entry=next(r for r in result if r['notice_id']==item[1])
        self.assertIn('REVOKED',entry['epoch_refused'])
        self.assertNotIn('record_refused',entry)
        self.assertEqual(staged(),before+1)
        self.assertEqual(self.conn.execute('SELECT state FROM spine.delivery_projections WHERE delivery_id=%s',(row[0],)).fetchone(),('queued',))
        self.assertEqual(adapter.sent,[])
        observations.append({'case':'epoch-public-entry','resume':'EpochStale','release':entry,'release_refusal_delta':staged()-before,'calls':0})

    def test_g_uppercase_uuid_shape_matches_postgres_before_no_adapter_drive(self):
        card,notice=self.stored_due(lambda a:a.update(snapshot_id=a['snapshot_id'].upper()))
        artifact=self.conn.execute('SELECT a.artifact FROM spine.approvals a JOIN spine.notices n ON n.approval_id=a.approval_id WHERE n.notice_id=%s',(notice,)).fetchone()[0]
        canonical=str(uuid.UUID(artifact['snapshot_id']))
        pg=str(self.conn.execute('SELECT %s::uuid',(artifact['snapshot_id'],)).fetchone()[0])
        self.assertEqual(pg,canonical)
        result=send._drive_queued(self.conn,tenant_id=T,card_id=card,notice_id=notice,adapters={})
        self.assertEqual(result['unroutable'],1)
        self.assertEqual(result['accepted'],0)
        observations.append({'case':'uppercase-snapshot','python_uuid':canonical,'postgres_uuid':pg,'result':result})

    def test_zz_urn_snapshot_cannot_abort_independent_worker_recovery(self):
        ready=self.authorized();initial=fixture.CheckedAdapter(self.conn)
        send.run_send(self.conn,tenant_id=T,outbox_id=ready[2],claimant='fictional-urn-ready',adapter=initial)
        fold_staging(self.conn,tenant_id=T)
        self.assertEqual(self.snapshot(ready)[0],'executed')
        card,notice=self.stored_due(lambda a:a.update(snapshot_id='urn:uuid:'+a['snapshot_id']))
        artifact,digest=self.conn.execute('SELECT a.artifact,a.rendering_hash FROM spine.approvals a JOIN spine.notices n ON n.approval_id=a.approval_id WHERE n.notice_id=%s',(notice,)).fetchone()
        self.assertEqual(compose.artifact_hash(artifact),bytes(digest))
        canonical=str(uuid.UUID(artifact['snapshot_id']))
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.impact_snapshots WHERE snapshot_id=%s',(canonical,)).fetchone(),(1,))
        bad_before=self.recovery_record(notice)
        stage_before=self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0]
        healthy=self.authorized();delivery=self.prepare(healthy)[0]
        self.conn.execute("UPDATE spine.delivery_projections SET deferred_until=clock_timestamp()-interval '1 second' WHERE delivery_id=%s",(delivery[0],))
        adapter=fixture.CheckedAdapter(self.conn);errors=[];states=[];outcomes=[]
        with patch.object(send,'dispatch_recovery_debt',wraps=send.dispatch_recovery_debt) as debt:
            for _ in range(2):
                try:outcomes.append(_dispatch(self.conn,tenant_id=T,adapter=adapter,claimant='fictional-urn-review'))
                except Exception as exc:errors.append({'type':type(exc).__name__,'sqlstate':getattr(exc,'sqlstate',None),'detail':str(exc),'traceback':traceback.format_exc()})
                states.append({'ready':self.snapshot(ready)[0],'healthy_delivery':self.conn.execute('SELECT state FROM spine.delivery_projections WHERE delivery_id=%s',(delivery[0],)).fetchone()[0]})
            debt_calls=debt.call_count
        calls_before_manual=list(adapter.sent)
        manual_receipt=send._reconcile_dispatch_receipt(self.conn,tenant_id=T,outbox_id=ready[2])
        manual_send=None
        if self.snapshot(healthy)[1]=='dispatching':
            manual_send=send.resume_send(self.conn,tenant_id=T,notice_id=healthy[1],adapter=adapter)
        else:
            self.assertEqual(self.snapshot(healthy)[1],'notice_active')
            self.assertIn(str(delivery[0]),adapter.sent)
        unchanged=self.recovery_record(notice)==bad_before
        observation={'case':'urn-snapshot-worker','artifact':artifact,'rendering_hash':bytes(digest).hex(),
            'python_uuid':canonical,'worker_errors':errors,'states':states,'debt_calls':debt_calls,
            'worker_calls':calls_before_manual,'manual_receipt':manual_receipt,'manual_send':manual_send,
            'manual_final_calls':list(adapter.sent),'bad_unchanged':unchanged,
            'bad_stage_delta':self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0]-stage_before}
        observations.append(observation);print(json.dumps(observation),flush=True)
        self.assertTrue(unchanged)
        self.assertEqual(observation['bad_stage_delta'],0)
        self.assertEqual(adapter.sent,[str(delivery[0])])
        self.assertEqual(errors,[],'Stored snapshot spelling must be data-local, not abort independent recovery')
        self.assertEqual(debt_calls,2)
        self.assertEqual([s['ready'] for s in states],['acknowledged','acknowledged'])


class HashCompatibility(unittest.TestCase):
    def test_independent_prior_encoding_vectors_and_engine_failure(self):
        root=Path(__file__).resolve().parents[4]
        parent=root/'exchange/console-server-composition-2026-09-15/v3/files/packages/spine/notify/compose.py'
        syntax=ast.parse(parent.read_text())
        defs=[n for n in syntax.body if isinstance(n,ast.FunctionDef) and n.name in ('artifact_hash','_legacy_artifact_hash')]
        prior=dict(vars(compose));exec(compile(ast.Module(body=defs,type_ignores=[]),'exact-prior-functions','exec'),prior)
        baseline=copy.deepcopy(isolation.BASE);cases=[]
        for key,values in {'recipient_count':[None,0,False,2], 'sample_suppressed':[None,False,True],
                'template_release':[None,'fictional/r2'], 'instruction':[None,'Fictional café — guidance.'],
                'sample':[[],[{'fictional':'sample'}]],'criteria_trace':[None,[],{'fictional':['b','a']}],
                'snapshot_id':[baseline['snapshot_id'],baseline['snapshot_id'].upper(),'urn:uuid:'+baseline['snapshot_id']]}.items():
            for value in values:cases.append({**baseline,key:value,'unsigned_extra':{'fictional':True}})
        for value in cases:self.assertEqual(compose.artifact_hash(value),prior['artifact_hash'](value))
        for error in (TypeError('fictional engine type failure'), RuntimeError('fictional engine crash')):
            with patch.object(compose,'commit_fields',side_effect=error):
                with self.assertRaises(type(error)) as caught:compose.artifact_hash(baseline)
                self.assertIs(caught.exception,error)
                self.assertNotIsInstance(caught.exception,compose.InvalidApprovalArtifact)
        observations.append({'case':'historical-hash-comparison','vectors':len(cases),'typed_engine_controls':2})
