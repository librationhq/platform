import json,unittest
from packages.spine.tests import test_correction_origin as fixture
from packages.spine.notify.lifecycle import withdraw_from_approved_notice
from packages.spine.store.fold import fold_staging
T=fixture.T;ACTOR=fixture.ACTOR
class IndependentOrigin(unittest.TestCase):
 setUpClass=classmethod(fixture.CorrectionOrigin.setUpClass.__func__)
 tearDownClass=classmethod(fixture.CorrectionOrigin.tearDownClass.__func__)
 _n=0
 for name in ['_seed_member','_a_signed_notice','_mint_counts','source','mint','approve','artifact','end','reopen_fixture','connection','background','wait_blocked']:
  locals()[name]=getattr(fixture.CorrectionOrigin,name)
 def test_chained_correction_records_immediate_source_not_grandparent(self):
  card,source,old,person=self.source()
  first_snapshot=self.mint(card,source,person);first=self.approve(card,first_snapshot)
  second_snapshot=self.mint(card,first,person);second=self.approve(card,second_snapshot)
  first_artifact,_=self.artifact(first);second_artifact,_=self.artifact(second)
  first_approval=str(self.conn.execute('SELECT approval_id FROM spine.notices WHERE notice_id=%s',(first,)).fetchone()[0])
  origin=second_artifact['correction_origin']
  self.assertEqual(origin['source_notice_id'],first);self.assertEqual(origin['source_approval_id'],first_approval)
  self.assertEqual(origin['source_snapshot_id'],first_snapshot);self.assertNotEqual(origin['source_snapshot_id'],old)
  self.assertEqual(origin['source_audience_idx'],first_artifact['correction_origin']['anchor_audience_idx'])
  self.assertNotEqual(origin['anchor_audience_idx'],origin['source_audience_idx'])
  self.assertEqual(second_artifact['snapshot_id'],second_snapshot)
 def test_outer_transaction_rollback_removes_entire_constructor_effect(self):
  card,source,_,person=self.source();snapshot=self.mint(card,source,person);before=self._mint_counts(card)
  with self.assertRaisesRegex(RuntimeError,'caller rollback'):
   with self.conn.transaction():
    notice=self.approve(card,snapshot)
    self.assertIsNotNone(self.conn.execute('SELECT notice_id FROM spine.notices WHERE notice_id=%s',(notice,)).fetchone())
    raise RuntimeError('caller rollback')
  self.assertEqual(self._mint_counts(card),before)
 def test_c1b_refuses_parent_became_terminal_after_actual_wait(self):
  card,source,_,person=self.source();snapshot=self.mint(card,source,person);self.end(source)
  blocker=self.connection();worker=self.connection();before=self._mint_counts(card)
  with blocker.transaction():
   blocker.execute("UPDATE spine.cards SET base='resolved',resolve='verified_resolved',protect='protect_complete' WHERE card_id=%s",(card,))
   thread,out=self.background(lambda:self.approve(card,snapshot,conn=worker));self.wait_blocked(worker)
  thread.join(10);self.assertFalse(thread.is_alive());self.assertEqual(len(out),1)
  self.assertIsInstance(out[0],ValueError);self.assertIn('TERMINAL',str(out[0]));self.assertEqual(self._mint_counts(card),before)
 def test_valid_sealed_withdrawal_cannot_mask_contradictory_staged_witness(self):
  card,source,_,person=self.source();snapshot=self.mint(card,source,person)
  withdraw_from_approved_notice(self.conn,tenant_id=T,notice_id=source,actor_ref=ACTOR,reason='Withdraw this fictional guidance.')
  payload=self.conn.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='notice.withdrawn'",(T,card)).fetchone()[0]
  fold_staging(self.conn,tenant_id=T)
  # The event-writer trust ceiling is deliberate: inject conflicting stored
  # evidence to challenge all-witness validation, not to grant a real act.
  payload['reason']='\u200b'
  self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'notice.withdrawn',%s)",(T,card,json.dumps(payload)))
  before=self._mint_counts(card)
  with self.assertRaisesRegex(ValueError,'no matching approved-side withdrawal'):self.approve(card,snapshot)
  self.assertEqual(self._mint_counts(card),before)
