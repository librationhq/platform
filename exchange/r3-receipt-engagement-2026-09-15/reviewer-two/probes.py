"""Independent actual-PG receipt boundaries; fixture lifecycle/helpers only."""
from dataclasses import replace
import json
import unittest
from uuid import uuid4

import psycopg
from packages.spine.tests import test_fold_receipts as fixture
from packages.spine.store import fold
from packages.spine.store.fold_receipts import FoldBinding, FoldOutcomeWriteFailed, resolve_fold_receipt


class ReceiptBoundary(unittest.TestCase):
    setUpClass=classmethod(fixture.FoldReceipts.setUpClass.__func__)
    tearDownClass=classmethod(fixture.FoldReceipts.tearDownClass.__func__)
    setUp=fixture.FoldReceipts.setUp
    connection=fixture.FoldReceipts.connection
    stage=fixture.FoldReceipts.stage
    result=fixture.FoldReceipts.result
    count=fixture.FoldReceipts.count
    insert_origin_event=fixture.FoldReceipts.insert_origin_event

    def test_late_association_failure_rolls_back_prior_seal_and_poison_then_recovers(self):
        first=self.stage()
        poison=self.stage(literal='notice.approved',actor=None)
        last=self.stage(payload={'fixture':'last independent source'})
        # A real SQL trigger faults only the final source, after earlier sources
        # have actually received distinct successful/quarantined outcomes.
        name='reviewer_two_late_fault_'+uuid4().hex
        self.owner.execute(f"CREATE FUNCTION spine.{name}() RETURNS trigger LANGUAGE plpgsql AS $$ "
            f"BEGIN IF NEW.staging_id='{last.staging_id}'::uuid THEN "
            "IF (SELECT count(*) FROM spine.event_staging_outcomes WHERE tenant_id=NEW.tenant_id) <> 2 THEN "
            "RAISE EXCEPTION 'fixture did not reach its third outcome'; END IF; "
            "RAISE EXCEPTION 'fictional late association cancellation' USING ERRCODE='57014'; "
            "END IF; RETURN NEW; END $$")
        self.owner.execute(f'CREATE TRIGGER {name} BEFORE INSERT ON spine.event_staging_outcomes '
                           f'FOR EACH ROW EXECUTE FUNCTION spine.{name}()')
        try:
            with self.assertRaises(FoldOutcomeWriteFailed) as caught:
                fold.fold_staging(self.conn,tenant_id=self.tenant)
            self.assertEqual(str(caught.exception),'The exact fold outcome could not be recorded')
            self.assertEqual(caught.exception.__cause__.sqlstate,'P0F01')
            self.assertEqual(self.count('events'),0)
            self.assertEqual(self.count('staging_quarantine'),0)
            self.assertEqual(self.count('event_staging_outcomes'),0)
            self.assertIsNone(self.conn.execute('SELECT head_seq FROM spine.chain_state WHERE tenant_id=%s',(self.tenant,)).fetchone())
            for b in (first,poison,last):self.assertEqual(self.result(b),{'status':'pending'})
        finally:
            self.owner.execute(f'DROP TRIGGER {name} ON spine.event_staging_outcomes')
            self.owner.execute(f'DROP FUNCTION spine.{name}()')
        self.assertEqual(fold.fold_staging(self.conn,tenant_id=self.tenant),{'sealed':2,'quarantined':1})
        self.assertEqual([self.result(b)['status'] for b in (first,poison,last)],['sealed','quarantined','sealed'])

    def test_second_reader_never_sees_provisional_outcome_as_committed(self):
        b=self.stage()
        with self.connection() as observer:
            try:
                with self.conn.transaction():
                    fold.fold_staging(self.conn,tenant_id=self.tenant)
                    self.assertEqual(self.result(b)['status'],'sealed')
                    self.assertEqual(resolve_fold_receipt(observer,tenant_id=self.tenant,binding=b),{'status':'pending'})
                    raise RuntimeError('fictional outer rollback')
            except RuntimeError as e:self.assertEqual(str(e),'fictional outer rollback')
            self.assertEqual(resolve_fold_receipt(observer,tenant_id=self.tenant,binding=b),{'status':'pending'})
            fold.fold_staging(self.conn,tenant_id=self.tenant)
            committed=self.result(b)
            self.assertEqual(resolve_fold_receipt(observer,tenant_id=self.tenant,binding=b),committed)
            self.owner.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(b.staging_id,))
            self.assertEqual(resolve_fold_receipt(observer,tenant_id=self.tenant,binding=b),committed)
            self.assertEqual(resolve_fold_receipt(observer,tenant_id=self.tenant,binding=replace(b,actor=None)),{'status':'unavailable'})

    def test_copy_and_on_conflict_cannot_reuse_a_completed_source_identity(self):
        b=self.stage();fold.fold_staging(self.conn,tenant_id=self.tenant);receipt=self.result(b)
        self.owner.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(b.staging_id,))
        body=json.dumps({'fixture':'same fictional payload','_actor':b.actor})
        with self.assertRaises(psycopg.Error):
            with self.owner.cursor().copy('COPY spine.event_staging(tenant_id,staging_id,card_id,literal,payload,folded) FROM STDIN') as copy:
                copy.write_row((self.tenant,b.staging_id,b.card_id,b.literal,body,True))
        with self.assertRaises(psycopg.Error):
            self.conn.execute('INSERT INTO spine.event_staging(tenant_id,staging_id,card_id,literal,payload,folded) '
                'VALUES(%s,%s,%s,%s,%s,true) ON CONFLICT(staging_id) DO NOTHING',
                (self.tenant,b.staging_id,b.card_id,b.literal,body))
        other=self.stage()
        with self.assertRaises(psycopg.Error):
            self.conn.execute('INSERT INTO spine.event_staging(tenant_id,staging_id,card_id,literal,payload) '
                'VALUES(%s,%s,%s,%s,%s) ON CONFLICT(staging_id) DO UPDATE SET staging_id=%s',
                (self.tenant,other.staging_id,other.card_id,other.literal,body,b.staging_id))
        self.assertEqual(self.result(b),receipt)
        self.assertEqual(self.result(other),{'status':'pending'})
        self.assertEqual(self.count('event_staging_outcomes'),1)

    def test_always_guards_refuse_orphan_event_and_quarantine_reuse_under_replica_mode(self):
        missing=FoldBinding(str(uuid4()),self.card,'notice.drafted',{'type':'system_job','ref':'fixture.fold'})
        original_conn=self.conn
        self.owner.execute("SET session_replication_role='replica'")
        try:
            self.conn=self.owner
            with self.assertRaises(psycopg.Error) as caught:self.insert_origin_event(missing)
            self.assertEqual(caught.exception.sqlstate,'P0F01')
        finally:
            self.conn=original_conn
            self.owner.execute("SET session_replication_role='origin'")
        self.assertEqual(self.count('events'),0);self.assertEqual(self.count('event_staging_outcomes'),0)
        b=self.stage(literal='notice.approved',actor=None)
        fold.fold_staging(self.conn,tenant_id=self.tenant);qid=self.result(b)['quarantine_id']
        self.owner.execute('DELETE FROM spine.staging_quarantine WHERE quarantine_id=%s',(qid,))
        legacy=self.conn.execute("INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason) VALUES(%s,'{}','fictional legacy') RETURNING quarantine_id",(self.tenant,)).fetchone()[0]
        self.owner.execute("SET session_replication_role='replica'")
        try:
            with self.assertRaises(psycopg.Error):
                self.owner.execute('UPDATE spine.staging_quarantine SET quarantine_id=%s WHERE quarantine_id=%s',(qid,legacy))
        finally:self.owner.execute("SET session_replication_role='origin'")
        self.assertEqual(self.result(b),{'status':'unavailable'})

    def test_one_sql_statement_cannot_create_two_outcomes_for_the_same_pending_source(self):
        b=self.stage()
        # Deliberately SQL-shaped rows test association cardinality, not the
        # canonical exported proof. A second insertion must undo the first.
        with self.assertRaises(psycopg.Error) as caught,self.conn.transaction():
            self.conn.execute('INSERT INTO spine.events(tenant_id,seq,card_id,literal,actor_type,actor_ref,'
                'payload,canonical_bytes,row_hash,fold_staging_id) '
                "SELECT %s,i,%s,%s,'system_job','fixture.fold',%s,%s,%s,%s FROM generate_series(1,2) i",
                (self.tenant,self.card,b.literal,json.dumps({'fixture':'same fictional payload'}),b'fictional canonical placeholder',b'fictional digest',b.staging_id))
        self.assertEqual(caught.exception.sqlstate,'P0F01')
        self.assertEqual(self.count('events'),0);self.assertEqual(self.count('event_staging_outcomes'),0)
        self.assertEqual(self.result(b),{'status':'pending'})
        self.assertEqual(fold.fold_staging(self.conn,tenant_id=self.tenant),{'sealed':1,'quarantined':0})
        self.assertEqual(self.count('event_staging_outcomes'),1)

    def test_quarantine_loss_is_monotone_across_same_transaction_restore(self):
        b=self.stage(literal='notice.approved',actor=None);fold.fold_staging(self.conn,tenant_id=self.tenant)
        qid=self.result(b)['quarantine_id'];original=self.conn.execute('SELECT staging_row FROM spine.staging_quarantine WHERE quarantine_id=%s',(qid,)).fetchone()[0]
        with self.conn.transaction():
            self.conn.execute("UPDATE spine.staging_quarantine SET staging_row='{}' WHERE quarantine_id=%s",(qid,))
            self.conn.execute('UPDATE spine.staging_quarantine SET staging_row=%s,reconciled_at=now(),reconciled_reason=%s WHERE quarantine_id=%s',
                (json.dumps(original),'fictional authorized editorial correction',qid))
            self.assertEqual(self.result(b),{'status':'unavailable'})
        self.assertEqual(self.result(b),{'status':'unavailable'})
        self.assertEqual(self.count('event_staging_outcomes'),1)
        with self.assertRaises(psycopg.Error):
            self.conn.execute('UPDATE spine.staging_quarantine SET fold_binding_available=true WHERE quarantine_id=%s',(qid,))
