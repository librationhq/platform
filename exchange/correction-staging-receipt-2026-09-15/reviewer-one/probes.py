"""Three independent producer checks; fixture source is a real sealed draft event."""
from uuid import uuid4
import psycopg
from packages.spine.notify.correction import stage_correction,issue_correction
from packages.spine.store.fold import fold_staging
from packages.spine.store.fold_receipts import resolve_fold_receipt
from packages.spine.tests.test_correction_receipt import CorrectionReceipt
from packages.spine.tests import db_util

class ProducerReview(CorrectionReceipt):
    def observer(self):
        conn=psycopg.connect(db_util.DSN,autocommit=True)
        conn.execute('SET ROLE spine_app')
        conn.execute("SELECT set_config('app.tenant_id',%s,false)",(self.tenant,))
        return conn

    def test_returned_receipt_is_not_visible_until_outer_commit_then_folds_exactly(self):
        with self.observer() as observer:
            with self.conn.transaction():
                staged=stage_correction(self.conn,**self.args)
                self.assertEqual(self.resolve(staged),{'status':'pending'})
                self.assertEqual(resolve_fold_receipt(observer,tenant_id=staged.tenant_id,binding=staged.binding),{'status':'unavailable'})
            self.assertEqual(resolve_fold_receipt(observer,tenant_id=staged.tenant_id,binding=staged.binding),{'status':'pending'})
            self.assertEqual(fold_staging(observer,tenant_id=staged.tenant_id),{'sealed':1,'quarantined':0})
            receipt=self.resolve(staged)
            self.assertEqual(receipt['status'],'sealed')
            self.assertEqual(self.conn.execute('SELECT fold_staging_id::text,payload->>\'corrects_event_id\' FROM spine.events WHERE event_id=%s',
                (receipt['event_id'],)).fetchone(),(staged.binding.staging_id,self.original))

    def test_nested_refused_producer_preserves_prior_receipt_and_boolean_sibling(self):
        with self.conn.transaction():
            staged=stage_correction(self.conn,**self.args)
            with self.assertRaisesRegex(ValueError,'does not exist on this card'):
                stage_correction(self.conn,**{**self.args,'corrects_event_id':str(uuid4())})
            self.assertEqual(self.resolve(staged),{'status':'pending'})
            self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='correction.issued'",
                (self.tenant,)).fetchone()[0],1)
            self.assertIs(issue_correction(self.conn,**{**self.args,'harmed_recipients':None}),False)
        self.assertEqual(fold_staging(self.conn,tenant_id=self.tenant),{'sealed':2,'quarantined':0})
        self.assertEqual(self.resolve(staged)['status'],'sealed')
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.events WHERE tenant_id=%s AND literal='correction.issued'",
            (self.tenant,)).fetchone()[0],2)

    def test_boolean_and_receipt_use_identical_raw_payload_and_snapshot_input_list(self):
        harms=['  ','member.fixture','','member.fixture']
        args={**self.args,'harmed_recipients':harms,'reason':'\u00a0 Exact fictional reason. \u3000','actor_ref':' operator.correction '}
        staged=stage_correction(self.conn,**args)
        self.assertIs(issue_correction(self.conn,**args),True)
        self.assertIs(staged.harm_correction,True)
        harms[:]=['member.changed.afterward']
        rows=self.conn.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND literal='correction.issued' ORDER BY staging_seq",
            (self.tenant,)).fetchall()
        self.assertEqual(len(rows),2)
        expected={'corrects_event_id':self.original,'reason':args['reason'],'harmed_recipients':['member.fixture','member.fixture'],
                  '_actor':{'type':'human','ref':args['actor_ref']}}
        self.assertEqual(rows,[(expected,),(expected,)])
        self.assertEqual(staged.binding.actor,expected['_actor'])
        self.assertEqual(fold_staging(self.conn,tenant_id=self.tenant),{'sealed':2,'quarantined':0})
        receipt=self.resolve(staged)
        self.assertEqual(receipt['status'],'sealed')
        self.assertEqual(self.conn.execute('SELECT actor_ref,payload FROM spine.events WHERE event_id=%s',
            (receipt['event_id'],)).fetchone(),(args['actor_ref'],{k:v for k,v in expected.items()if k!='_actor'}))
