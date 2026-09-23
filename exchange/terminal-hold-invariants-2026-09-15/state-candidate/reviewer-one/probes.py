"""Independent complementary actual-state probes; fictional owned PG only."""
import json,time,unittest
from concurrent.futures import ThreadPoolExecutor
import psycopg
from packages.spine.route import apply
from packages.spine.tests import db_util
from packages.spine.tests import test_console_holds as fixture

T=fixture.TENANT
class ActualStateReview(unittest.TestCase):
    setUpClass=classmethod(fixture.Holds.setUpClass.__func__)
    tearDownClass=classmethod(fixture.Holds.tearDownClass.__func__)
    _card=fixture.Holds._card
    _audience=fixture.Holds._audience
    _live_notice=fixture.Holds._live_notice
    def conn2(self):
        c=psycopg.connect(db_util.DSN,autocommit=True)
        c.execute("SELECT set_config('app.tenant_id',%s,false)",(T,))
        c.execute("SET statement_timeout='8s'")
        return c
    def state(self,card):return self.conn.execute('SELECT base,resolve,protect,overlay,prior_terminal,stale_pending,implicated_refs FROM spine.cards WHERE card_id=%s',(card,)).fetchone()
    def events(self,card):return self.conn.execute('SELECT literal,payload FROM spine.event_staging WHERE card_id=%s ORDER BY staging_seq',(card,)).fetchall()
    def go(self,c,card,name='routing_exception',**kw):
        return apply.commit_action(c,T,card,name,kw.pop('payload',{'_actor':{'type':'human','ref':'reviewer@example.edu'}}),kw.pop('expect_base','triaged'),**kw)
    def wait(self,c,owner):
        end=time.monotonic()+4
        while time.monotonic()<end:
            if owner.info.backend_pid in self.conn.execute('SELECT pg_blocking_pids(%s)',(c.info.backend_pid,)).fetchone()[0]:return
            time.sleep(.01)
        self.fail('Expected actual database lock wait was not observed')
    def test_waiting_engine_uses_rolled_back_winner_state_not_dirty_candidate(self):
        card=self._card()
        with self.conn2() as left,self.conn2() as right,ThreadPoolExecutor(max_workers=1) as pool:
            left.execute('BEGIN');left.execute("UPDATE spine.cards SET resolve='work_done',protect='guiding' WHERE card_id=%s",(card,))
            future=pool.submit(self.go,right,card,expect_resolve='none')
            self.wait(right,left);left.rollback();future.result(5)
        self.assertEqual(self.state(card)[:3],('routing_exception','none','none'))
        self.assertEqual(len(self.events(card)),1)
    def test_waiting_terminal_observes_committed_hold_removal(self):
        card=self._card();self._audience(card,-500)
        with self.conn2() as left,self.conn2() as right,ThreadPoolExecutor(max_workers=1) as pool:
            left.execute('BEGIN');left.execute('SELECT card_id FROM spine.cards WHERE card_id=%s FOR UPDATE',(card,))
            left.execute("UPDATE spine.audiences SET status='discharged',discharged_by='reviewer@example.edu',discharge_reason='A fictional human excused this obligation.' WHERE card_id=%s",(card,))
            future=pool.submit(self.go,right,card,'early_not_campus')
            self.wait(right,left);left.commit();future.result(5)
        self.assertEqual(self.state(card)[0],'closed_not_campus');self.assertEqual([r[0] for r in self.events(card)],['report.dispositioned'])
    def test_bad_payload_savepoint_does_not_poison_or_erase_outer_work(self):
        card=self._card();self.conn.execute("UPDATE spine.cards SET resolve='work_done',protect='guiding',implicated_refs=ARRAY['prior'] WHERE card_id=%s",(card,))
        with self.conn.transaction():
            self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'claim.ratified','{}')",(T,card))
            before=self.state(card)
            with self.assertRaises(TypeError):self.go(self.conn,card,payload={'unserializable':object()},implicated_refs=['replacement'])
            self.assertEqual(self.state(card),before);self.assertEqual([r[0] for r in self.events(card)],['claim.ratified'])
            self.go(self.conn,card)
        self.assertEqual(self.state(card)[1:3],('work_done','guiding'));self.assertEqual(self.state(card)[6],['prior'])
        self.assertEqual([r[0] for r in self.events(card)],['claim.ratified','route.exception'])
    def test_nested_success_remains_invisible_and_rolls_back_with_outer_transaction(self):
        card=self._card()
        with self.conn2() as other:
            with self.assertRaisesRegex(RuntimeError,'abort surrounding act'):
                with self.conn.transaction():
                    self.go(self.conn,card)
                    self.assertEqual(other.execute('SELECT base FROM spine.cards WHERE card_id=%s',(card,)).fetchone()[0],'triaged')
                    self.assertEqual(other.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0],0)
                    raise RuntimeError('abort surrounding act')
        self.assertEqual(self.state(card)[0],'triaged');self.assertEqual(self.events(card),[])
    def test_two_actual_resolve_ack_callers_have_exactly_one_edge(self):
        card=self._card(base='active');self.conn.execute("UPDATE spine.cards SET resolve='owner_assigned',protect='guiding' WHERE card_id=%s",(card,))
        with self.conn2() as left,self.conn2() as right,ThreadPoolExecutor(max_workers=1) as pool:
            left.execute('BEGIN');self.go(left,card,'resolve_ack',expect_base='active',payload=None)
            future=pool.submit(self.go,right,card,'resolve_ack',expect_base='active',payload=None)
            self.wait(right,left);left.commit()
            with self.assertRaisesRegex(ValueError,'statespec forbids'):future.result(5)
        self.assertEqual(self.state(card)[1:3],('acknowledged','guiding'));self.assertEqual(self.events(card),[])
    def test_real_manual_override_changes_the_axes_its_model_act_intends(self):
        card=self._card(base='routing_exception',overlay='engaged',stale=True)
        self.conn.execute("UPDATE spine.cards SET resolve='work_done',protect='guiding' WHERE card_id=%s",(card,));self._audience(card,-77)
        apply.override(self.conn,tenant_id=T,card_id=card,owner_ref='desk@example.edu',actor_ref='reviewer@example.edu',reason='A fictional dispatch choice.')
        self.assertEqual(self.state(card)[:6],('active','owner_assigned','impact_assessing','engaged',None,True))
        event=self.events(card);self.assertEqual(len(event),1);self.assertEqual(event[0][0],'route.resolved');self.assertEqual(event[0][1]['_actor'],{'type':'human','ref':'reviewer@example.edu'})
    def test_model_scalar_walk_with_real_large_signed_child_references_preserves_children(self):
        card=self._card(base='active',overlay='engaged',stale=True)
        self.conn.execute("UPDATE spine.cards SET resolve='owner_assigned',protect='guiding' WHERE card_id=%s",(card,))
        for idx in (-2147483648,2147483647):self._audience(card,idx)
        self._live_notice(card,idx=2147483647)
        before=self.conn.execute('SELECT audience_idx,state FROM spine.notices WHERE card_id=%s',(card,)).fetchall()
        for name in ('resolve_ack','resolve_start','resolve_work_done','resolve_verified'):
            self.go(self.conn,card,name,expect_base='active')
        self.assertEqual(self.state(card)[:6],('active','verified_resolved','guiding','engaged',None,True))
        self.assertEqual(self.conn.execute('SELECT audience_idx,state FROM spine.notices WHERE card_id=%s',(card,)).fetchall(),before)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.audiences WHERE card_id=%s AND status=\'unserved\'',(card,)).fetchone()[0],2)
        self.assertEqual([x[0] for x in self.events(card)],['verification.confirmed'])
    def test_savepoint_rejection_keeps_transaction_usable_for_actual_named_disposition(self):
        from packages.spine.triage.ratify import dispose_not_campus
        card=self._card()
        with self.conn.transaction():
            with self.assertRaisesRegex(ValueError,'expected the card'):
                self.go(self.conn,card,expect_base='active')
            dispose_not_campus(self.conn,tenant_id=T,card_id=card,actor_ref='reviewer@example.edu',reason='The fictional request belongs to the neighboring fictional campus.')
        self.assertEqual(self.state(card)[0],'closed_not_campus')
        self.assertEqual([e[0] for e in self.events(card)],['report.dispositioned'])
    def test_scalar_and_unimplemented_effect_cannot_partially_commit(self):
        from dataclasses import replace
        from unittest.mock import patch
        from packages.spine.statespec.model import Overlay
        card=self._card();before=self.state(card)
        original=apply._action('routing_exception')
        with patch.object(apply,'_action',return_value=original._replace(effect=lambda state:replace(original.effect(state),overlay=Overlay.ENGAGED))):
            with self.assertRaisesRegex(ValueError,'unimplemented axes'):
                self.go(self.conn,card)
        self.assertEqual(self.state(card),before);self.assertEqual(self.events(card),[])
