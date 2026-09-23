"""Independent producer identity/compatibility probes; fictional PG only."""
import json
import unittest
from uuid import uuid4

import psycopg
from packages.spine.tests import test_correction_receipt as fixture
from packages.spine.tests import db_util
from packages.spine.notify.correction import stage_correction,issue_correction
from packages.spine.store.fold import fold_staging


class ProducerBoundary(unittest.TestCase):
    setUpClass=classmethod(fixture.CorrectionReceipt.setUpClass.__func__)
    tearDownClass=classmethod(fixture.CorrectionReceipt.tearDownClass.__func__)
    setUp=fixture.CorrectionReceipt.setUp
    resolve=fixture.CorrectionReceipt.resolve

    def test_actual_returning_survives_rewritten_id_and_later_equal_insert(self):
        expected=str(uuid4());name='reviewer_two_correction_'+uuid4().hex
        with psycopg.connect(db_util.DSN,autocommit=True) as owner:
            owner.execute(f"CREATE FUNCTION spine.{name}_before() RETURNS trigger LANGUAGE plpgsql AS $$ "
                f"BEGIN IF NEW.literal='correction.issued' AND pg_trigger_depth()=1 THEN NEW.staging_id='{expected}'::uuid; END IF; RETURN NEW; END $$")
            owner.execute(f"CREATE FUNCTION spine.{name}_after() RETURNS trigger LANGUAGE plpgsql AS $$ "
                "BEGIN IF NEW.literal='correction.issued' AND pg_trigger_depth()=1 THEN "
                "INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(NEW.tenant_id,NEW.card_id,NEW.literal,NEW.payload); "
                "END IF; RETURN NEW; END $$")
            owner.execute(f'CREATE TRIGGER {name}_before BEFORE INSERT ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION spine.{name}_before()')
            owner.execute(f'CREATE TRIGGER {name}_after AFTER INSERT ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION spine.{name}_after()')
            try:
                staged=stage_correction(self.conn,**self.args)
                rows=self.conn.execute("SELECT staging_id,payload FROM spine.event_staging WHERE tenant_id=%s AND literal='correction.issued' ORDER BY staging_seq",(self.tenant,)).fetchall()
                self.assertEqual(len(rows),2)
                self.assertEqual(str(rows[0][0]),expected)
                self.assertEqual(rows[0][1],rows[1][1])
                self.assertNotEqual(str(rows[1][0]),expected)
                self.assertEqual(staged.binding.staging_id,expected)
                self.assertEqual(self.resolve(staged),{'status':'pending'})
                self.assertEqual(fold_staging(self.conn,tenant_id=self.tenant),{'sealed':2,'quarantined':0})
                outcome=self.resolve(staged)
                actual=self.conn.execute('SELECT fold_staging_id,actor_ref,payload FROM spine.events WHERE event_id=%s',(outcome['event_id'],)).fetchone()
                self.assertEqual(str(actual[0]),expected)
                self.assertEqual(actual[1],self.args['actor_ref'])
                self.assertEqual(actual[2]['corrects_event_id'],self.original)
            finally:
                owner.execute(f'DROP TRIGGER {name}_before ON spine.event_staging')
                owner.execute(f'DROP TRIGGER {name}_after ON spine.event_staging')
                owner.execute(f'DROP FUNCTION spine.{name}_before()')
                owner.execute(f'DROP FUNCTION spine.{name}_after()')

    def test_receipt_and_boolean_preserve_raw_values_and_uuid_spelling(self):
        args={**self.args,'tenant_id':self.tenant.upper(),'card_id':self.card.upper(),
              'corrects_event_id':self.original.upper(),'reason':'\u00a0 Fictional correction reason. \u3000',
              'harmed_recipients':[' ','member.fixture','','member.fixture']}
        staged=stage_correction(self.conn,**args)
        self.assertEqual(staged.tenant_id,args['tenant_id']);self.assertEqual(staged.binding.card_id,args['card_id'])
        self.assertEqual(staged.binding.actor,{'type':'human','ref':args['actor_ref']});self.assertIs(staged.harm_correction,True)
        source=self.conn.execute('SELECT payload FROM spine.event_staging WHERE staging_id=%s',(staged.binding.staging_id,)).fetchone()[0]
        self.assertEqual(source,{'corrects_event_id':args['corrects_event_id'],'reason':args['reason'],
            'harmed_recipients':['member.fixture','member.fixture'],'_actor':staged.binding.actor})
        self.assertEqual(self.resolve(staged),{'status':'pending'})
        self.assertIs(issue_correction(self.conn,**{**args,'harmed_recipients':None}),False)
        self.assertIs(issue_correction(self.conn,**args),True)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='correction.issued' AND NOT folded",(self.tenant,)).fetchone()[0],3)
        self.assertEqual(fold_staging(self.conn,tenant_id=self.tenant),{'sealed':3,'quarantined':0})
        self.assertEqual(self.resolve(staged)['status'],'sealed')

    def test_both_entry_points_refuse_without_damaging_a_callers_other_work(self):
        snapshots=[]
        for call in (stage_correction,issue_correction):
            for change in [{'actor_ref':'\u00a0'},{'reason':'\u3000'},{'harmed_recipients':['',' ']},
                           {'corrects_event_id':str(uuid4())},{'corrects_notice_id':str(uuid4())}]:
                with self.subTest(call=call.__name__,change=change),self.conn.transaction():
                    valid=stage_correction(self.conn,**self.args)
                    before=self.conn.execute('SELECT staging_id,payload FROM spine.event_staging WHERE tenant_id=%s ORDER BY staging_seq',(self.tenant,)).fetchall()
                    with self.assertRaises(ValueError):call(self.conn,**{**self.args,**change})
                    self.assertEqual(self.conn.execute('SELECT staging_id,payload FROM spine.event_staging WHERE tenant_id=%s ORDER BY staging_seq',(self.tenant,)).fetchall(),before)
                    self.assertEqual(self.resolve(valid),{'status':'pending'})
                    snapshots.append(valid.binding.staging_id)
        self.assertEqual(len(set(snapshots)),10)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='correction.issued'",(self.tenant,)).fetchone()[0],10)
