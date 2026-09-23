"""Independent finite controls; fixture modules never imported as TestCase classes."""
import copy
import unittest
import uuid
from unittest.mock import patch
import psycopg
from packages.spine.notify import compose, send, dispatch
from packages.spine.notify.freeze import set_freeze
from packages.spine.tests import test_dispatch_record_isolation as records
from packages.spine.tests import test_dispatch_recovery as recovery

observations=[]
T=recovery.T

class ArtifactBoundary(unittest.TestCase):
    def test_discovery_is_exact_and_nonduplicating(self):
        for module,want in ((records,5),(recovery,25)):
            suite=unittest.defaultTestLoader.loadTestsFromModule(module)
            def ids(s):
                for x in s:
                    if isinstance(x,unittest.TestSuite):yield from ids(x)
                    else:yield x.id()
            names=list(ids(suite));observations.append({'module':module.__name__,'discovered':names})
            self.assertEqual(len(names),want)
            self.assertEqual(len(names),len(set(names)))
            self.assertTrue(all(x.startswith(module.__name__+'.') for x in names))
    def test_legacy_json_shapes_preserve_exact_old_encoder(self):
        # These JSON shapes are encodable, not newly declared valid business data.
        for key in ('recipient_count','criteria_trace','sample','sample_suppressed','k_threshold',
                    'template_release','template_id','template_slots','instruction'):
            for value in (None,False,3,3.25,[],{},'fictional'):
                with self.subTest(key=key,value=value):
                    artifact={**records.BASE,key:value}
                    self.assertEqual(compose.artifact_hash(artifact),compose._legacy_artifact_hash(artifact))
    def test_correction_shape_rejections_and_engine_boundary(self):
        origin={k:str(uuid.uuid4()) for k in ('source_notice_id','source_approval_id','source_snapshot_id','anchor_card_id')}
        origin.update(source_audience_idx=-1,anchor_audience_idx=-2)
        good={**records.BASE,'artifact_format':compose.CORRECTION_FORMAT,'correction_origin':origin}
        self.assertIsInstance(compose.artifact_hash(good),bytes)
        for key,value in [('anchor_audience_idx',True),('source_audience_idx','-1'),('source_notice_id',[]),('anchor_card_id',None)]:
            with self.subTest(key=key):
                bad=copy.deepcopy(good);bad['correction_origin'][key]=value
                with self.assertRaises(compose.InvalidApprovalArtifact):compose.artifact_hash(bad)
        for exc in (TypeError('fictional engine type'),AttributeError('fictional engine attribute')):
            with patch.object(compose,'commit_fields',side_effect=exc):
                with self.assertRaises(type(exc)) as got:compose.artifact_hash(good)
                self.assertIs(got.exception,exc)
                self.assertNotIsInstance(got.exception,compose.InvalidApprovalArtifact)

class PublicPaths(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        records.StoredApprovalRecovery.setUpClass()
        cls.conn=records.StoredApprovalRecovery.conn
        cls.ontology=records.StoredApprovalRecovery.ontology
        cls.counter=0
    @classmethod
    def tearDownClass(cls):records.StoredApprovalRecovery.tearDownClass()
    setUp=records.StoredApprovalRecovery.setUp
    connect=records.StoredApprovalRecovery.connect
    authorized=records.StoredApprovalRecovery.authorized
    prepare=records.StoredApprovalRecovery.prepare
    snapshot=records.StoredApprovalRecovery.snapshot
    recovery_record=records.StoredApprovalRecovery.recovery_record
    stored_due=records.StoredApprovalRecovery.stored_due

    def test_resume_malformed_snapshot_refuses_before_epoch_sql_without_changes(self):
        card,notice=self.stored_due(lambda a:a.update(snapshot_id='fictional-not-uuid'))
        before=self.recovery_record(notice);adapter=recovery.CheckedAdapter(self.conn)
        with patch.object(send,'verify_hold_epoch',wraps=send.verify_hold_epoch) as epoch:
            with self.assertRaisesRegex(send.ApprovalRecordRefused,'snapshot identity is not a UUID'):
                send.resume_send(self.conn,tenant_id=T,notice_id=notice,adapter=adapter)
            self.assertEqual(epoch.call_count,0)
        self.assertEqual(self.conn.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
        self.assertEqual(before,self.recovery_record(notice));self.assertEqual(adapter.sent,[])
        observations.append({'public_resume_bad_uuid':'record refusal before epoch; unchanged; connection IDLE'})

    def test_public_tenant_and_connection_guards_precede_malformed_refusal(self):
        card,notice=self.stored_due(lambda a:a.pop('link_rule'))
        before=self.recovery_record(notice);adapter=recovery.CheckedAdapter()
        with self.connect() as c:
            c.execute("SELECT set_config('app.tenant_id',%s,false)",(str(uuid.uuid4()),))
            for action in (lambda:send.resume_send(c,tenant_id=T,notice_id=notice,adapter=adapter),
                           lambda:send.release_deferred(c,tenant_id=T,adapter=adapter)):
                with self.assertRaisesRegex(ValueError,"session's tenant") as got:action()
                self.assertNotIsInstance(got.exception,send.ApprovalRecordRefused)
        with self.conn.transaction():
            with self.assertRaisesRegex(ValueError,'transaction open') as got:
                send.resume_send(self.conn,tenant_id=T,notice_id=notice,adapter=adapter)
            self.assertNotIsInstance(got.exception,send.ApprovalRecordRefused)
        with self.connect() as c:
            c.execute("SET default_transaction_isolation='repeatable read'")
            with self.assertRaisesRegex(ValueError,'READ COMMITTED'):
                send.resume_send(c,tenant_id=T,notice_id=notice,adapter=adapter)
        self.assertEqual(before,self.recovery_record(notice));self.assertEqual(adapter.sent,[])

    def test_public_resume_real_freeze_then_lift_and_engine_error_propagation(self):
        item=self.authorized();self.prepare(item);adapter=recovery.CheckedAdapter(self.conn)
        before=self.recovery_record(item[1])
        set_freeze(self.conn,tenant_id=T,frozen=True,actor_ref='fictional-operator',reason='Fictional independent hold')
        try:
            with self.assertRaises(dispatch.EpochStale):
                send.resume_send(self.conn,tenant_id=T,notice_id=item[1],adapter=adapter)
            self.assertEqual(before,self.recovery_record(item[1]));self.assertEqual(adapter.sent,[])
        finally:
            set_freeze(self.conn,tenant_id=T,frozen=False,actor_ref='fictional-operator',reason='Fictional independent lift')
        for error in (KeyError('fictional engine key'),TypeError('fictional engine type')):
            with patch.object(send,'artifact_hash',side_effect=error):
                with self.assertRaises(type(error)) as got:
                    send.resume_send(self.conn,tenant_id=T,notice_id=item[1],adapter=adapter)
                self.assertIs(got.exception,error)
        result=send.resume_send(self.conn,tenant_id=T,notice_id=item[1],adapter=adapter)
        self.assertEqual(result['accepted'],1);self.assertEqual(len(adapter.sent),1)
        self.assertEqual(self.snapshot(item)[1],'notice_active')
        observations.append({'resume_after_freeze':'real freeze refused; lawful lift allowed one send'})

    def test_initial_drive_checks_artifact_then_current_epoch_before_adapter(self):
        item=self.authorized();seen=[];adapter=recovery.CheckedAdapter(self.conn)
        original_hash=send.artifact_hash;original_epoch=send.verify_hold_epoch
        def hash_it(artifact):seen.append('hash');return original_hash(artifact)
        def epoch(conn,**kw):seen.append('epoch');return original_epoch(conn,**kw)
        class Adapter:
            def send(self,**kw):seen.append('adapter');return adapter.send(**kw)
        with patch.object(send,'artifact_hash',side_effect=hash_it),patch.object(send,'verify_hold_epoch',side_effect=epoch):
            result=send.run_send(self.conn,tenant_id=T,outbox_id=item[2],claimant='fictional-review',adapter=Adapter())
        self.assertEqual(seen,['hash','epoch','adapter']);self.assertEqual(result['accepted'],1)
        self.assertEqual(self.snapshot(item),('executed','notice_active',1,1))
        observations.append({'initial_drive_order':seen,'result':result})
