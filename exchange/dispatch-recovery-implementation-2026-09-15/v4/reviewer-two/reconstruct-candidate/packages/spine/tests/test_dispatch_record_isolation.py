"""Stored-record isolation with unchanged approval hash encodings."""
import copy
from datetime import timedelta
import json
import unittest
import uuid
from unittest.mock import patch

from packages.spine.notify import compose, send
from packages.spine.tests import test_dispatch_recovery as fixture
from packages.spine.tests import test_send_worker as legacy
from packages.spine.notify.draft import assess_and_draft
from packages.spine.store.fold import fold_staging
from packages.spine.worker import _dispatch

T=fixture.T
observations=[]
BASE={'recipient_count': 0, 'criteria_version': 'criteria/v1', 'snapshot_id': '00000000-0000-4000-8000-000000000001', 'criteria_trace': [], 'sample': [], 'sample_suppressed': None, 'k_threshold': 5, 'template_release': None, 'template_id': None, 'template_slots': None, 'instruction': None, 'rendered_body': 'Fictional guidance.', 'link_rule': 'fictional link rule'}

class ArtifactInputs(unittest.TestCase):
    def test_historical_null_encoding_stays_exact(self):
        self.assertEqual(compose.artifact_hash(BASE).hex(), '70e59a7ee9b98348429d6d0af5d49b762bb48b0c0f491d0dd6224c0deebfd219')
        extended={**BASE,'unsigned_historical_extension':{'fictional':True}}
        self.assertEqual(compose.artifact_hash(extended),compose.artifact_hash(BASE))

    def test_required_hash_fields_and_text_types_are_explicit(self):
        cases=[]
        for key in BASE:
            value=copy.deepcopy(BASE);del value[key];cases.append(value)
        for key in ('criteria_version','snapshot_id','rendered_body','link_rule'):
            for invalid in (None,5,[],{}):
                cases.append({**BASE,key:invalid})
        for artifact in cases:
            with self.subTest(artifact_keys=list(artifact)):
                error=None
                try:compose.artifact_hash(artifact)
                except Exception as exc:error=exc
                self.assertIsInstance(error,getattr(compose,'InvalidApprovalArtifact',()),
                                      'Unprocessable stored hash inputs need a data-specific refusal')

    def test_hash_engine_errors_remain_engine_errors(self):
        for error in (ValueError('fictional engine failure'),KeyError('fictional internal key'),RuntimeError('fictional failure')):
            with patch.object(compose,'commit_fields',side_effect=error):
                with self.assertRaises(type(error)) as caught:compose.artifact_hash(BASE)
                self.assertIs(caught.exception,error)
                self.assertNotIsInstance(caught.exception,getattr(compose,'InvalidApprovalArtifact',()))

class StoredApprovalRecovery(unittest.TestCase):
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
    recovery_record=fixture.DispatchRecovery.recovery_record
    _dispatching_with_hand_minted_approval=legacy.SendWorker._dispatching_with_hand_minted_approval

    def stored_due(self, change):
        """Build the normal draft, then INSERT its incomplete legacy approval."""
        suffix=uuid.uuid4().hex.translate(str.maketrans('0123456789','ghijklmnop'))
        space='record-recovery-'+suffix
        self.conn.execute('INSERT INTO spine.graph_nodes '
            '(tenant_id,release_id,ontology_release,node_id,node_type,label,epistemic_class,provenance) '
            "VALUES(%s,%s,%s,%s,'space','Fictional recovery hall','asserted_fact',"
            "'{\"source_document\":\"fictional.pdf\"}')",(T,legacy.RELEASE,self.ontology,space))
        card=str(self.conn.execute("INSERT INTO spine.cards(tenant_id,base) VALUES(%s,'triaged') RETURNING card_id",(T,)).fetchone()[0])
        self.conn.execute('INSERT INTO spine.memberships '
            '(tenant_id,member_ref,entity_ref,relation,valid_from,source,as_of,mirrored_at) '
            "VALUES(%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
            (T,'fictional-'+suffix,space,legacy.NOW-timedelta(days=30),legacy.NOW-timedelta(hours=1),legacy.NOW))
        draft=assess_and_draft(self.conn,tenant_id=T,card_id=card,entities=[space],owner_ref='fictional-operator',now=legacy.NOW)
        notice=draft['notice_id']
        snapshot=str(self.conn.execute('SELECT snapshot_id FROM spine.impact_snapshots WHERE tenant_id=%s AND card_id=%s',(T,card)).fetchone()[0])
        artifact=compose.rendering_artifact(self.conn,tenant_id=T,snapshot_id=snapshot,notice_id=notice)
        change(artifact)
        try:digest=compose.artifact_hash(artifact)
        except (ValueError,KeyError,TypeError,AttributeError):digest=b'\0'*32
        approval=self.conn.execute('INSERT INTO spine.approvals '
            '(tenant_id,card_id,approver_ref,reason,rendering_hash,artifact) '
            "VALUES(%s,%s,%s,'Fictional stored-record compatibility witness',%s,%s) RETURNING approval_id",
            (T,card,legacy.APPROVER,digest,json.dumps(artifact))).fetchone()[0]
        self.conn.execute("UPDATE spine.notices SET state='approved',approval_id=%s WHERE notice_id=%s",(approval,notice))
        self.conn.execute("UPDATE spine.notices SET state='dispatching' WHERE notice_id=%s",(notice,))
        self.conn.execute('INSERT INTO spine.delivery_projections '
            '(tenant_id,notice_id,recipient_ref,channel,endpoint,state) '
            "VALUES(%s,%s,'fictional-incomplete','sms','+15550199','queued')",(T,notice))
        return card,notice

    def test_other_record_shapes_preserve_later_work_and_exact_refusals(self):
        cases=[
            (lambda a:a.update(criteria_version=None),'invalid text hash inputs'),
            (lambda a:a.update(rendered_body=7),'invalid text hash inputs'),
            (lambda a:a.update(artifact_format='fictional-unknown-format'),'format or origin is unavailable'),
            (lambda a:a.update(artifact_format=compose.CORRECTION_FORMAT,correction_origin={}),
             'requires its exact origin and target anchor'),
            (lambda a:a.update(snapshot_id='fictional-not-a-uuid'),'unsupported database UUID spelling'),
        ]
        bad=[(*self.stored_due(change),message) for change,message in cases]
        before={notice:self.recovery_record(notice) for _,notice,_ in bad}
        staged={card:self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone() for card,_,_ in bad}
        good=self.authorized();delivery=self.prepare(good)[0]
        self.conn.execute("UPDATE spine.delivery_projections SET deferred_until=clock_timestamp()-interval '1 second' WHERE delivery_id=%s",(delivery[0],))
        adapter=fixture.CheckedAdapter(self.conn)
        with patch.object(send,'dispatch_recovery_debt',wraps=send.dispatch_recovery_debt) as debt:
            for beat in range(2):
                errors=[];result=None
                try:result=_dispatch(self.conn,tenant_id=T,adapter=adapter,claimant='fictional-record-recovery')
                except Exception as exc:errors.append(type(exc).__name__+': '+str(exc))
                observations.append({'case':'other-record-shapes','beat':beat,'errors':errors,'calls':list(adapter.sent)})
                self.assertEqual(errors,[])
                entries={entry['notice_id']:entry for entry in result['released']}
                for card,notice,message in bad:
                    self.assertIn(message,entries[notice]['record_refused'])
                    self.assertEqual(self.recovery_record(notice),before[notice])
                    self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone(),staged[card])
                if beat==0:
                    order=[entry['notice_id'] for entry in result['released']]
                    self.assertTrue(all(order.index(notice)<order.index(good[1]) for _,notice,_ in bad))
                    fold_staging(self.conn,tenant_id=T)
                else:self.assertIn(good[2],result['receipts']['acknowledged_outbox_ids'])
            self.assertEqual(debt.call_count,2)
        self.assertEqual(adapter.sent,[str(delivery[0])])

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

    def test_urn_snapshot_does_not_abort_unrelated_queued_and_receipt_recovery(self):
        complete=self.authorized();send.run_send(self.conn,tenant_id=T,outbox_id=complete[2],claimant='fictional-complete',adapter=fixture.CheckedAdapter(self.conn))
        fold_staging(self.conn,tenant_id=T)
        self.assertEqual(self.snapshot(complete)[0],'executed')
        captured={}
        def urn(artifact):
            captured['canonical']=artifact['snapshot_id']
            artifact['snapshot_id']='urn:uuid:'+artifact['snapshot_id']
            captured['raw']=artifact['snapshot_id']
        bad=self.stored_due(urn);before=self.recovery_record(bad[1])
        good=self.authorized();delivery=self.prepare(good)[0]
        self.conn.execute("UPDATE spine.delivery_projections SET deferred_until=clock_timestamp()-interval '1 second' WHERE delivery_id=%s",(delivery[0],))
        self.assertEqual(str(uuid.UUID(captured['raw'])),captured['canonical'])
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.impact_snapshots WHERE tenant_id=%s AND snapshot_id=%s',(T,captured['canonical'])).fetchone(),(1,))
        adapter=fixture.CheckedAdapter(self.conn);resume_error=None
        try:send.resume_send(self.conn,tenant_id=T,notice_id=bad[1],adapter=adapter)
        except Exception as exc:resume_error={'type':type(exc).__name__,'detail':str(exc),'record_refusal':isinstance(exc,send.ApprovalRecordRefused)}
        errors=[];states=[];results=[]
        with patch.object(send,'dispatch_recovery_debt',wraps=send.dispatch_recovery_debt) as debt:
            for _ in range(2):
                try:results.append(_dispatch(self.conn,tenant_id=T,adapter=adapter,claimant='fictional-urn-worker'))
                except Exception as exc:errors.append({'type':type(exc).__name__,'detail':str(exc)})
                states.append(self.snapshot(complete)[0])
            debt_calls=debt.call_count
        prior_manual=self.snapshot(complete)[0]
        manual=send._reconcile_dispatch_receipt(self.conn,tenant_id=T,outbox_id=complete[2])
        obs={'python_uuid_accepts':True,'raw':captured['raw'],'canonical':captured['canonical'],
             'resume_error':resume_error,'worker_errors':errors,'receipt_states_before_manual':states,
             'debt_calls':debt_calls,'adapter_calls':adapter.sent,'good_delivery_state':self.conn.execute('SELECT state FROM spine.delivery_projections WHERE delivery_id=%s',(delivery[0],)).fetchone()[0],
             'bad_record_unchanged':self.recovery_record(bad[1])==before,'manual_receipt':manual,
             'receipt_state_after_manual':self.snapshot(complete)[0]}
        observations.append(obs);print(json.dumps(obs),flush=True)
        self.assertEqual(before,self.recovery_record(bad[1]))
        self.assertEqual(errors,[],'A stored snapshot spelling must not abort independent worker recovery')
        self.assertEqual(states,['acknowledged','acknowledged'])
        self.assertEqual(debt_calls,2)
        self.assertEqual(adapter.sent,[str(delivery[0])])


class DatabaseUUIDSpelling(unittest.TestCase):
    """Parser compatibility only; no adapter, activation or initial mint claim."""
    @classmethod
    def setUpClass(cls):
        StoredApprovalRecovery.setUpClass()
        cls.conn = StoredApprovalRecovery.conn
        cls.ontology = StoredApprovalRecovery.ontology

    @classmethod
    def tearDownClass(cls):
        StoredApprovalRecovery.tearDownClass()

    setUp = StoredApprovalRecovery.setUp
    stored_due = StoredApprovalRecovery.stored_due
    recovery_record = StoredApprovalRecovery.recovery_record

    def test_database_spellings_preserve_hashes_and_restore_idle_after_refusal(self):
        spellings = [
            ('canonical', lambda value: value, True),
            ('uppercase', str.upper, True),
            ('no hyphens', lambda value: value.replace('-', ''), True),
            ('braced', lambda value: '{' + value + '}', True),
            ('four digit groups', lambda value: '-'.join(
                value.replace('-', '')[i:i + 4] for i in range(0, 32, 4)), True),
            ('URN', lambda value: 'urn:uuid:' + value, False),
            ('opening brace only', lambda value: '{' + value, False),
            ('closing brace only', lambda value: value + '}', False),
            ('double braces', lambda value: '{{' + value + '}}', False),
        ]
        for name, spelling, valid in spellings:
            with self.subTest(spelling=name):
                def change(artifact):
                    artifact['snapshot_id'] = spelling(artifact['snapshot_id'])
                card, notice = self.stored_due(change)
                before = self.recovery_record(notice)
                staged = self.conn.execute(
                    'SELECT count(*) FROM spine.event_staging WHERE card_id=%s',
                    (card,)).fetchone()
                def drive():
                    return send._drive_queued(self.conn, tenant_id=T,
                        card_id=card, notice_id=notice, adapters={'sms': None})
                if valid:
                    self.assertEqual(drive()['unroutable'], 1)
                else:
                    with self.assertRaisesRegex(send.ApprovalRecordRefused,
                                                'unsupported database UUID spelling'):
                        drive()
                self.assertEqual(self.conn.info.transaction_status,
                                 fixture.psycopg.pq.TransactionStatus.IDLE)
                self.assertEqual(self.recovery_record(notice), before)
                self.assertEqual(self.conn.execute(
                    'SELECT count(*) FROM spine.event_staging WHERE card_id=%s',
                    (card,)).fetchone(), staged)
