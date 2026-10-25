"""5758 prospective causal witnesses. ALL UNRUN; no acceptance claimed.

Uses existing explicit fictional runtime/genesis fixture and actual HTTP/session/
PostgreSQL service. It does not run the inherited test methods a second time.
Controlled response loss is an omitted observation, not a real socket failure.
No new threads or resource lifetimes are introduced by this suite.
"""
from contextlib import ExitStack
from datetime import datetime,timedelta,timezone
import hashlib
import json
from pathlib import Path
import unittest
import uuid
from unittest import mock
from packages.spine.tests import test_command_runtime as rt
from packages.spine.api import report_surface
from packages.spine.triage import commands as tc
from packages.spine.triage import holds_commands as hc
from packages.spine.triage.holds_command_fixture import install_or_reopen_fictional_holds

class HoldsParserTest(unittest.TestCase):
    def test_closed_child_binding_and_family_domains(self):
        ids=[str(uuid.uuid4()) for _ in range(5)]
        body={'card_id':ids[2],'operation':'stale-resolve','claims':{'reason':'Fictional answer.','task_id':ids[4]}}
        self.assertEqual(hc.parse_request('prepare',json.dumps(body).encode()),body)
        for changed in [body|{'tenant_id':ids[0]},body|{'operation':'ratify'},body|{'claims':body['claims']|{'actor':'forged'}},body|{'claims':{'reason':'x','task_id':1}}]:
            with self.assertRaises(tc.InvalidInput):hc.validate_request('prepare',changed)
        payload=hc.binding_bytes(*ids[:4],body['operation'],[],body['claims'])
        self.assertNotEqual(payload,hc.binding_bytes(*ids[:4],body['operation'],[],body['claims']|{'reason':'Fictional answer. '}))
        self.assertNotEqual(payload,hc.binding_bytes(*ids[:4],body['operation'],[],body['claims']|{'task_id':ids[0]}))
        raw=json.dumps(body)[:-1]+',"operation":"stale-resolve"}'
        with self.assertRaises(tc.InvalidInput):hc.parse_request('prepare',raw.encode())
        for bad in [True,-1,1.0,'0']:
            with self.assertRaises(tc.InvalidInput):hc.validate_request('prepare',{'card_id':ids[2],'operation':'audience-discharge','claims':{'reason':'Fictional.','audience_idx':bad}})

class HoldsPostgresTest(rt._RuntimeFixtureCustody,unittest.TestCase):
    setUpClass=rt.CommandRuntimePostgresTest.__dict__['setUpClass']
    add_operator=rt.CommandRuntimePostgresTest.add_operator
    login=rt.CommandRuntimePostgresTest.login
    new_client=rt.CommandRuntimePostgresTest.new_client
    connection=rt.CommandRuntimePostgresTest.connection
    def setUp(self):
        original=rt.profile_document
        def opted_profile(*args,**kwargs):
            return original(*args,**kwargs)|{
                'format':'fictional-triage-holds-command/v2',
                'holds_initial_key_id':hc.TEST_KEY_ID,
                'holds_synthetic_material_hex':b'public-HOLDS-fixture-material-00'.hex(),
                'holds_policy_sha256':hc.POLICY_SHA256}
        with mock.patch.object(rt,'profile_document',side_effect=opted_profile):
            rt.CommandRuntimePostgresTest.setUp(self)
        owner=rt.CommandRuntimePostgresTest.start_api(self)
        self.holds=owner.holds_service
        self.assertIs(self.app.state.holds_command_service,self.holds)
        self.assertIs(self.holds.keyring,owner.installation)
        self.login()
    def post_holds(self,route,body,*,status=200):
        who=self.client.get('/api/console/session/whoami');proof=who.headers[report_surface.HEADER]
        response=self.client.post('/api/console/holds-command/'+route,json=body,headers={report_surface.HEADER:proof})
        self.assertEqual(response.status_code,status,response.text)
        self.assertEqual(response.headers.get('cache-control'),'no-store')
        self.assertEqual(response.headers.get('referrer-policy'),'no-referrer')
        return response.json()
    def card(self,*,overlay='none',reports=False):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards(tenant_id,base,overlay,protect) VALUES(%s,'active',%s,'guiding') RETURNING card_id",(self.tenant,overlay));card=str(cur.fetchone()[0])
            if reports:
                cur.execute("INSERT INTO spine.reports(tenant_id,card_id,source_channel,verification_tier,content_text,provenance,intake_priority) VALUES(%s,%s,'member_sms','unverified','Fictional concern.','{}','normal')",(self.tenant,card))
        return card
    def intent(self,op,card,**target):
        return {'card_id':card,'operation':op,'claims':{'reason':'Fictional human action.',**target}}
    def execute(self,intent):
        prepared=self.post_holds('prepare',intent)
        body=intent|{'command_id':prepared['command_id']}
        return prepared,body,self.post_holds('execute',body)
    def stages(self,command):
        with self.conn.cursor() as cur:
            cur.execute("SELECT staging_id,literal FROM spine.event_staging WHERE tenant_id=%s AND payload->>'operator_command_id'=%s ORDER BY staging_id",(self.tenant,command));return cur.fetchall()
    def audience(self,card,idx=0):
        with self.conn.cursor() as cur:cur.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES(%s,%s,%s)',(self.tenant,card,idx))
    def notice(self,card,idx=0):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.approvals(tenant_id,card_id,approver_ref,reason,rendering_hash,artifact) VALUES(%s,%s,%s,'Fictional approval.',decode('00','hex'),'{}') RETURNING approval_id",(self.tenant,card,self.handle));approval=cur.fetchone()[0]
            cur.execute("INSERT INTO spine.notices(tenant_id,card_id,audience_idx,state,owner_ref,approval_id,expiry) VALUES(%s,%s,%s,'notice_active','fictional-owner',%s,now()+interval '2 days') RETURNING notice_id",(self.tenant,card,idx,approval));return str(cur.fetchone()[0])
    def task(self,card,kind='waiting_card'):
        from packages.spine.escalation import open_task
        with self.conn.transaction():
            with self.conn.cursor() as cur:return open_task(cur,tenant_id=self.tenant,card_id=card,kind=kind)
    def private_command_snapshot(self,command_id):
        """Fixture-only whole old group; never part of a client projection."""
        result={}
        with self.conn.cursor() as cur:
            for table in ('triage_commands_private','triage_command_sources_private',
                          'triage_command_binding_private','triage_command_events_private',
                          'triage_command_slots_private','holds_command_task_effects_private'):
                cur.execute('SELECT * FROM spine.'+table+' WHERE tenant_id=%s AND command_id=%s ORDER BY 1,2,3',(self.tenant,command_id))
                result[table]=cur.fetchall()
            cur.execute('SELECT recover_clock_id FROM spine.triage_commands_private WHERE tenant_id=%s AND command_id=%s UNION SELECT binding_clock_id FROM spine.triage_command_binding_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,command_id,self.tenant,command_id))
            clocks=[r[0] for r in cur.fetchall()]
            for table in ('triage_command_clock_basis_private','retention_clocks','retention_pauses'):
                cur.execute('SELECT * FROM spine.'+table+' WHERE tenant_id=%s AND clock_id=ANY(%s::uuid[]) ORDER BY 1,2',(self.tenant,clocks))
                result[table]=cur.fetchall()
        return result
    def test_ordinary_migration_registration_and_exact_installer_admission(self):
        # Common db_util applied real SQL and reconciled ONLY existing rows;
        # setUp reached actual explicit genesis and the real owned lifespan.
        migration=Path(__file__).resolve().parents[3]/'db/migrations/0138_holds_command_family.sql'
        expected=hashlib.sha256(migration.read_bytes()).hexdigest()
        installation=self.holds.runtime.installation
        self.assertEqual(expected,rt.installation.HOLDS_SCHEMA_SHA256)
        with self.conn.transaction():
            with self.conn.cursor() as raw:
                raw.execute("SELECT version,file_sha256 FROM spine.schema_migrations WHERE version='0138'")
                self.assertEqual(raw.fetchall(),[('0138',expected)])
                budget=tc.Budget.start();cur=tc._BudgetCursor(raw,budget,tc._BudgetConnection(self.conn,budget))
                installation._schema_owner(cur)
                cur.execute("UPDATE spine.schema_migrations SET file_sha256=%s WHERE version='0138'",('0'*64,))
                with self.assertRaises(tc.ServiceUnavailable):installation._schema_owner(cur)
                cur.execute("UPDATE spine.schema_migrations SET file_sha256=%s WHERE version='0138'",(expected,))
                installation._schema_owner(cur)
    def test_lost_contact_reply_replays_once_then_deliberate_identical_new(self):
        card=self.card(overlay='engaged',reports=True);intent=self.intent('contact-attempt',card)
        prepared=self.post_holds('prepare',intent);body=intent|{'command_id':prepared['command_id']}
        self.post_holds('execute',body) # response deliberately ignored
        recovered=self.post_holds('recover',{'card_id':card})
        self.assertEqual(recovered['outcome'],'committed')
        self.assertEqual(self.post_holds('execute',body),recovered)
        self.assertEqual(len(self.stages(prepared['command_id'])),1)
        self.post_holds('acknowledge',{'card_id':card,'command_id':prepared['command_id']})
        second,_,result=self.execute(intent)
        self.assertNotEqual(second['command_id'],prepared['command_id'])
        self.assertEqual(result['outcome'],'committed')
        self.assertEqual(len(self.stages(second['command_id'])),1)
    def test_handoff_discharge_notice_primary_witnesses_are_actual_rows(self):
        card=self.card(overlay='contact_attempted',reports=True)
        _,_,handoff=self.execute(self.intent('handoff-confirm',card))
        card2=self.card();self.audience(card2)
        _,_,discharged=self.execute(self.intent('audience-discharge',card2,audience_idx=0))
        card3=self.card();self.audience(card3);notice=self.notice(card3)
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.delivery_projections(tenant_id,notice_id,recipient_ref,channel,endpoint,state,detail) VALUES(%s,%s,'recipient@example.edu','email','recipient@example.edu','queued','fictional hold')",(self.tenant,notice))
        _,_,resolved=self.execute(self.intent('notice-resolve',card3,notice_id=notice))
        for receipt,literal in [(handoff,'redirect.handoff_confirmed'),(discharged,'protect.obligation_discharged'),(resolved,'notice.resolved')]:
            self.assertEqual(receipt['outcome'],'committed')
            self.assertEqual([v[1] for v in self.stages(receipt['command_id'])],[literal])
            with self.conn.cursor() as cur:
                cur.execute("SELECT e.staging_id=s.staging_id FROM spine.triage_command_events_private e JOIN spine.event_staging s USING(tenant_id,staging_id) WHERE e.tenant_id=%s AND e.command_id=%s AND e.event_kind='committed'",(self.tenant,receipt['command_id']));self.assertEqual(cur.fetchone(),(True,))
        with self.conn.cursor() as cur:
            cur.execute('SELECT state FROM spine.delivery_projections WHERE tenant_id=%s AND notice_id=%s',(self.tenant,notice));self.assertEqual(cur.fetchone(),('endpoint_suppressed',))
            cur.execute('SELECT status FROM spine.audiences WHERE tenant_id=%s AND card_id=%s',(self.tenant,card3));self.assertEqual(cur.fetchone(),('served',))
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='delivery.endpoint_suppressed'",(self.tenant,card3));self.assertEqual(cur.fetchone(),(1,))
    def test_zero_report_stale_is_internal_and_other_open_task_keeps_axis(self):
        card=self.card();task=self.task(card);self.task(card,'notice_draft')
        _,body,result=self.execute(self.intent('stale-resolve',card,task_id=task))
        self.assertEqual(result['outcome'],'committed');self.assertEqual(self.stages(result['command_id']),[])
        self.assertEqual(self.post_holds('execute',body),result)
        with self.conn.cursor() as cur:
            cur.execute("SELECT e.staging_id,e.effect_kind,x.task_id=t.task_id,x.resolved_at=t.resolved_at,c.stale_pending FROM spine.triage_command_events_private e JOIN spine.holds_command_task_effects_private x USING(tenant_id,command_id) JOIN spine.escalation_tasks t USING(tenant_id,task_id) JOIN spine.cards c ON c.tenant_id=x.tenant_id AND c.card_id=x.card_id WHERE e.tenant_id=%s AND e.command_id=%s AND e.event_kind='committed'",(self.tenant,result['command_id']));self.assertEqual(cur.fetchone(),(None,'task',True,True,True))
    def test_named_refusal_is_final_but_arbitrary_after_effect_failure_rolls_back_unknown(self):
        wrong=self.card(overlay='engaged',reports=True)
        _,_,refused=self.execute(self.intent('handoff-confirm',wrong));self.assertEqual(refused['outcome'],'refused');self.assertEqual(self.stages(refused['command_id']),[])
        card=self.card(overlay='engaged',reports=True);intent=self.intent('contact-attempt',card);prepared=self.post_holds('prepare',intent);body=intent|{'command_id':prepared['command_id']}
        with mock.patch.object(self.holds,'_final',side_effect=ValueError('unexpected after performer')):
            unknown=self.post_holds('execute',body,status=503)
        self.assertEqual(unknown['code'],'COMMAND_OUTCOME_UNKNOWN');self.assertEqual(self.stages(prepared['command_id']),[])
        self.assertEqual(self.post_holds('recover',{'card_id':card})['outcome'],'prepared')
        with self.conn.cursor() as cur:
            cur.execute('SELECT overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(self.tenant,card));self.assertEqual(cur.fetchone(),('engaged',))
    def test_foreign_child_is_unavailable_without_a_dangling_slot(self):
        card=self.card();other=self.card();task=self.task(other)
        unavailable=self.post_holds('prepare',self.intent('stale-resolve',card,task_id=task),status=404)
        self.assertEqual(unavailable,{'code':'COMMAND_UNAVAILABLE','detail':'Command unavailable.'})
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.triage_command_slots_private WHERE tenant_id=%s AND card_id=%s AND family='holds'",(self.tenant,card));self.assertEqual(cur.fetchone(),(0,))
        with self.conn.cursor() as cur:
            cur.execute('SELECT resolved_at FROM spine.escalation_tasks WHERE tenant_id=%s AND task_id=%s',(self.tenant,task));self.assertEqual(cur.fetchone(),(None,))
    def test_all_five_legacy_refusals_have_fixed_shape_headers_and_no_effect(self):
        from packages.spine.api import console_api
        contact=self.card(overlay='engaged',reports=True)
        handoff=self.card(overlay='contact_attempted',reports=True)
        audience=self.card();self.audience(audience)
        noticed=self.card();self.audience(noticed);notice=self.notice(noticed)
        stale=self.card();task=self.task(stale)
        cards=[contact,handoff,audience,noticed,stale]
        def domain():
            with self.conn.cursor() as cur:
                cur.execute('SELECT card_id,overlay,stale_pending,protect FROM spine.cards WHERE tenant_id=%s AND card_id=ANY(%s::uuid[]) ORDER BY card_id',(self.tenant,cards));state=cur.fetchall()
                cur.execute('SELECT card_id,audience_idx,status,discharged_by,discharge_reason FROM spine.audiences WHERE tenant_id=%s AND card_id=ANY(%s::uuid[]) ORDER BY card_id,audience_idx',(self.tenant,cards));state+=cur.fetchall()
                cur.execute('SELECT notice_id,state FROM spine.notices WHERE tenant_id=%s AND notice_id=%s',(self.tenant,notice));state+=cur.fetchall()
                cur.execute('SELECT task_id,resolved_at,resolved_by,resolution_note FROM spine.escalation_tasks WHERE tenant_id=%s AND task_id=%s',(self.tenant,task));state+=cur.fetchall()
                cur.execute('SELECT staging_id,literal FROM spine.event_staging WHERE tenant_id=%s AND card_id=ANY(%s::uuid[]) ORDER BY staging_id',(self.tenant,cards));state+=cur.fetchall()
                return state
        before=domain()
        paths=[f'/cards/{contact}/contact-attempted',f'/cards/{handoff}/handoff-confirmed',f'/cards/{audience}/audiences/0/discharge',f'/notices/{notice}/resolve',f'/stale/{task}/resolve']
        with mock.patch.object(console_api,'_conn',side_effect=AssertionError('legacy performer connection opened')) as opened:
            for path in paths:
                with self.subTest(path=path):
                    response=self.client.post('/api/console'+path,json={'reason':'Fictional reason.'})
                    self.assertEqual(response.status_code,409,response.text)
                    self.assertEqual(response.json(),{'code':'PREPARED_COMMAND_REQUIRED','detail':'Use prepared Holds command.'})
                    self.assertEqual(response.headers.get('cache-control'),'no-store')
                    self.assertEqual(response.headers.get('referrer-policy'),'no-referrer')
        opened.assert_not_called()
        self.assertEqual(domain(),before)
    def test_cross_family_point_list_cancel_ack_and_execute_are_closed(self):
        card=self.card(overlay='engaged',reports=True);intent=self.intent('contact-attempt',card);held=self.post_holds('prepare',intent)
        triage={'card_id':card,'operation':'not-campus','claims':{'reason':'Fictional decision.'}}
        who=self.client.get('/api/console/session/whoami');headers={report_surface.HEADER:who.headers[report_surface.HEADER]}
        prepared=self.client.post('/api/console/triage-command/prepare',json=triage,headers=headers)
        self.assertEqual(prepared.status_code,200,prepared.text);triage_id=prepared.json()['command_id']
        for route in ['recover','cancel','acknowledge']:
            self.post_holds(route,{'card_id':card,'command_id':triage_id},status=404)
            response=self.client.post('/api/console/triage-command/'+route,json={'card_id':card,'command_id':held['command_id']},headers=headers)
            self.assertEqual(response.status_code,404,response.text)
        self.post_holds('execute',intent|{'command_id':triage_id},status=404)
        response=self.client.post('/api/console/triage-command/execute',json=triage|{'command_id':held['command_id']},headers=headers);self.assertEqual(response.status_code,404,response.text)
        self.assertEqual([x['command_id'] for x in self.post_holds('discover',{})['commands']],[held['command_id']])
        self.post_holds('discover',{'after_command_id':triage_id},status=404)
        response=self.client.post('/api/console/triage-command/discover',json={},headers=headers);self.assertEqual([x['command_id'] for x in response.json()['commands']],[triage_id])
        with self.conn.cursor() as cur:
            cur.execute('SELECT family FROM spine.triage_command_slots_private WHERE tenant_id=%s AND card_id=%s ORDER BY family',(self.tenant,card));self.assertEqual(cur.fetchall(),[('holds',),('triage',)])
    def test_owner_revocation_and_current_captured_ancestry_revoke_recovery(self):
        card=self.card(overlay='engaged',reports=True);held=self.post_holds('prepare',self.intent('contact-attempt',card))
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET shield_level='elevated' WHERE tenant_id=%s AND card_id=%s",(self.tenant,card))
        self.post_holds('recover',{'card_id':card,'command_id':held['command_id']},status=404)
        self.assertEqual(self.post_holds('discover',{})['commands'],[])

    def seed_historical_prepared(self,intent,age_seconds,*,physical_hold=False):
        """Fixture-only old preparation, without weakening the tested disclosure.

        Calls the actual preparation writer directly in an owned transaction;
        old timestamps are fixture facts, never an accepted HTTP prepare clock.
        """
        observed=datetime.now(timezone.utc)-timedelta(seconds=age_seconds)
        with self.holds.runtime.operation():
            with ExitStack() as leases:
                with self.conn.transaction():
                    with self.conn.cursor() as raw:
                        budget=tc.Budget.start();cur=tc._BudgetCursor(raw,budget,tc._BudgetConnection(self.conn,budget))
                        cur.execute('SELECT x.*,t.synthetic FROM spine.triage_command_retention_control x JOIN spine.tenants t USING(tenant_id) WHERE x.tenant_id=%s FOR SHARE OF x',(self.tenant,));control=tc._row(cur)
                        cur.execute("INSERT INTO spine.triage_command_slots_private(tenant_id,owner_operator_id,card_id,family) VALUES(%s,%s,%s,'holds')",(self.tenant,self.operator,intent['card_id']))
                        with mock.patch.object(tc,'_now',return_value=observed):
                            command=self.holds._prepare(cur,self.tenant,self.operator,intent,control,leases)
                        if physical_hold:
                            cur.execute('SELECT recover_clock_id FROM spine.triage_commands_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,command['command_id']));clock=cur.fetchone()[0]
                            cur.execute("INSERT INTO spine.retention_pauses(tenant_id,pause_id,clock_id,cause,paused_at) VALUES(%s,%s,%s,'hold',%s)",(self.tenant,str(uuid.uuid4()),clock,observed+timedelta(seconds=60)))
                            cur.execute("UPDATE spine.retention_clocks SET state='paused' WHERE tenant_id=%s AND clock_id=%s",(self.tenant,clock))
        return command
    def test_execution_expiry_remains_recoverable_but_hold_cannot_extend_disclosure(self):
        card=self.card();intent=self.intent('stale-resolve',card,task_id=self.task(card))
        expired=self.seed_historical_prepared(intent,601)
        point=self.post_holds('recover',{'card_id':card,'command_id':expired['command_id']})
        self.assertEqual(point['outcome'],'expired')
        self.assertEqual(self.post_holds('execute',intent|{'command_id':expired['command_id']})['outcome'],'expired')
        card2=self.card();intent2=self.intent('stale-resolve',card2,task_id=self.task(card2))
        old=self.seed_historical_prepared(intent2,604801,physical_hold=True)
        self.post_holds('recover',{'card_id':card2,'command_id':old['command_id']},status=404)
        self.assertNotIn(old['command_id'],[v['command_id'] for v in self.post_holds('discover',{})['commands']])
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM spine.triage_commands_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,old['command_id']));self.assertEqual(cur.fetchone(),(1,),'physical preservation is not operator access')
    def test_ack_removes_discovery_immediately_and_lost_ack_point_is_idempotent(self):
        card=self.card();intent=self.intent('stale-resolve',card,task_id=self.task(card))
        _,_,result=self.execute(intent);point={'card_id':card,'command_id':result['command_id']}
        self.post_holds('acknowledge',point) # omit observation
        self.assertEqual(self.post_holds('acknowledge',point),result)
        self.assertEqual(self.post_holds('recover',point),result)
        self.assertEqual(self.post_holds('discover',{})['commands'],[])
        # Reconstruct an ACK older than24h as an isolated fixture, leaving the
        # immutable source records/triggers intact in all actual request paths.
        historical_card=self.card();body=self.intent('stale-resolve',historical_card,task_id=self.task(historical_card))
        command=self.seed_historical_prepared(body,172800,physical_hold=True)
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute("SELECT prepare_at,recover_clock_id FROM spine.triage_commands_private WHERE tenant_id=%s AND command_id=%s",(self.tenant,command['command_id']));anchor,clock=cur.fetchone()
                ack=anchor+timedelta(seconds=600)
                cur.execute("INSERT INTO spine.triage_command_events_private(tenant_id,command_id,event_kind,observed_at) VALUES(%s,%s,'expired',%s)",(self.tenant,command['command_id'],ack))
                cur.execute("INSERT INTO spine.triage_command_events_private(tenant_id,command_id,event_kind,observed_at) VALUES(%s,%s,'acknowledged',%s)",(self.tenant,command['command_id'],ack))
                cur.execute('UPDATE spine.triage_command_clock_basis_private SET shortened_at=%s,policy_revision=2 WHERE tenant_id=%s AND clock_id=%s',(ack,self.tenant,clock))
                cur.execute('DELETE FROM spine.triage_command_slots_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,command['command_id']))
        self.post_holds('recover',{'card_id':historical_card,'command_id':command['command_id']},status=404)
    def test_restore_stale_exact_witness_or_indeterminate_without_fake_stage(self):
        card=self.card();_,_,result=self.execute(self.intent('stale-resolve',card,task_id=self.task(card)))
        with self.conn.cursor() as raw:
            raw.execute('SELECT * FROM spine.triage_commands_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,result['command_id']));command=tc._row(raw)
            budget=tc.Budget.start();cur=tc._BudgetCursor(raw,budget,tc._BudgetConnection(self.conn,budget))
            control={'mode':'ready','restore_epoch':uuid.uuid4()}
            self.assertEqual(self.holds._outcome(cur,self.tenant,command,control),'committed')
            with mock.patch.object(self.holds,'committed_evidence',return_value=False):
                self.assertEqual(self.holds._outcome(cur,self.tenant,command,control),'indeterminate')
        self.assertEqual(self.stages(result['command_id']),[])

    def test_v3_explicit_new_at_exact_cap_is_fresh_and_keeps_history_hold(self):
        card=self.card();intent=self.intent('stale-resolve',card,task_id=self.task(card))
        old=self.seed_historical_prepared(intent,604800,physical_hold=True)
        self.post_holds('prepare',intent,status=404)
        old_group=self.private_command_snapshot(old['command_id'])
        with self.conn.cursor() as cur:
            cur.execute('SELECT command_id,prepare_at,recover_clock_id FROM spine.triage_commands_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,old['command_id']));prior=cur.fetchone()
            cur.execute('SELECT pause_id,clock_id,cause,paused_at,resumed_at FROM spine.retention_pauses WHERE tenant_id=%s AND clock_id=%s ORDER BY pause_id',(self.tenant,prior[2]));pauses=cur.fetchall()
            cur.execute('SELECT event_kind,observed_at,staging_id FROM spine.triage_command_events_private WHERE tenant_id=%s AND command_id=%s ORDER BY event_kind',(self.tenant,old['command_id']));events=cur.fetchall()
        # Exact calendar boundary, not an inferred age from a miss. This is a
        # controlled fixture clock; actual wall-clock/race qualification is owed.
        with mock.patch.object(tc,'_now',return_value=prior[1]+timedelta(seconds=604800)):
            new=self.post_holds('prepare',intent|{'new_after_recovery_limit':True})
        self.assertNotEqual(new['command_id'],old['command_id']);self.assertEqual(new['outcome'],'prepared')
        after_group=self.private_command_snapshot(old['command_id'])
        self.assertEqual(after_group.pop('triage_command_slots_private'),[])
        old_group.pop('triage_command_slots_private')
        self.assertEqual(after_group,old_group,'only the old slot projection may detach')
        self.post_holds('recover',{'card_id':card,'command_id':old['command_id']},status=404)
        self.post_holds('execute',intent|{'command_id':old['command_id']},status=404)
        self.assertEqual(self.post_holds('recover',{'card_id':card}),new)
        with self.conn.cursor() as cur:
            cur.execute('SELECT command_id,prepare_at,recover_clock_id FROM spine.triage_commands_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,old['command_id']));self.assertEqual(cur.fetchone(),prior)
            cur.execute('SELECT pause_id,clock_id,cause,paused_at,resumed_at FROM spine.retention_pauses WHERE tenant_id=%s AND clock_id=%s ORDER BY pause_id',(self.tenant,prior[2]));self.assertEqual(cur.fetchall(),pauses)
            cur.execute('SELECT event_kind,observed_at,staging_id FROM spine.triage_command_events_private WHERE tenant_id=%s AND command_id=%s ORDER BY event_kind',(self.tenant,old['command_id']));self.assertEqual(cur.fetchall(),events)
            cur.execute('SELECT resolved_at FROM spine.escalation_tasks WHERE tenant_id=%s AND task_id=%s',(self.tenant,intent['claims']['task_id']));self.assertEqual(cur.fetchone(),(None,),'new preparation is not execution')
    def test_v3_under_cap_exact_or_different_new_is_flat_and_leaves_old_group(self):
        card=self.card();intent=self.intent('stale-resolve',card,task_id=self.task(card))
        held=self.post_holds('prepare',intent)
        before=self.private_command_snapshot(held['command_id'])
        unavailable={'code':'COMMAND_UNAVAILABLE','detail':'Command unavailable.'}
        for body in (intent,intent|{'claims':intent['claims']|{'reason':'Different fictional decision.'}}):
            self.assertEqual(self.post_holds('prepare',body|{'new_after_recovery_limit':True},status=404),unavailable)
            self.assertEqual(self.private_command_snapshot(held['command_id']),before)
        self.assertEqual(self.post_holds('prepare',intent),held,'absence of the flag preserves V1 matching')
        self.post_holds('prepare',intent|{'claims':intent['claims']|{'reason':'Different fictional decision.'}},status=409)
        self.assertEqual(self.private_command_snapshot(held['command_id']),before)
        # Execution expiry is not authority to replace a lawful occupied slot;
        # the just-before-cap case also must not finalize or alter the old group.
        for age in (601,604799):
            historical_card=self.card();historical=self.intent('stale-resolve',historical_card,task_id=self.task(historical_card))
            old=self.seed_historical_prepared(historical,age,physical_hold=True)
            snapshot=self.private_command_snapshot(old['command_id'])
            with self.conn.cursor() as cur:
                cur.execute('SELECT prepare_at FROM spine.triage_commands_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,old['command_id']));anchor=cur.fetchone()[0]
            observed=anchor+timedelta(seconds=age) if age==601 else anchor+timedelta(seconds=604800,microseconds=-1)
            with mock.patch.object(tc,'_now',return_value=observed):
                self.assertEqual(self.post_holds('prepare',historical|{'new_after_recovery_limit':True},status=404),unavailable)
            self.assertEqual(self.private_command_snapshot(old['command_id']),snapshot)
    def test_v3_after_explicit_ack_new_is_fresh_and_executes_only_new_command(self):
        card=self.card(overlay='engaged',reports=True);intent=self.intent('contact-attempt',card)
        old,_,committed=self.execute(intent);snapshot=self.private_command_snapshot(old['command_id'])
        self.post_holds('prepare',intent|{'new_after_recovery_limit':True},status=404)
        self.assertEqual(self.private_command_snapshot(old['command_id']),snapshot,'unacknowledged final also occupies the slot')
        self.assertEqual(self.post_holds('recover',{'card_id':card}),committed)
        self.post_holds('acknowledge',{'card_id':card,'command_id':old['command_id']})
        fresh=self.post_holds('prepare',intent|{'new_after_recovery_limit':True})
        self.assertEqual(fresh['outcome'],'prepared');self.assertNotEqual(fresh['command_id'],old['command_id'])
        result=self.post_holds('execute',intent|{'command_id':fresh['command_id']})
        self.assertEqual(result['outcome'],'committed')
        self.assertEqual(len(self.stages(old['command_id'])),1)
        self.assertEqual(len(self.stages(fresh['command_id'])),1)
    def test_v3_current_shield_and_nonprepare_flag_routes_remain_closed(self):
        card=self.card();intent=self.intent('stale-resolve',card,task_id=self.task(card))
        held=self.post_holds('prepare',intent)
        card2=self.card(reports=True);intent2=self.intent('stale-resolve',card2,task_id=self.task(card2))
        old=self.seed_historical_prepared(intent2,604801,physical_hold=True)
        with self.conn.cursor() as cur:cur.execute("UPDATE spine.reports SET shield_level='elevated' WHERE tenant_id=%s AND card_id=%s",(self.tenant,card2))
        self.post_holds('prepare',intent2|{'new_after_recovery_limit':True},status=404)
        with self.conn.cursor() as cur:
            cur.execute("SELECT command_id FROM spine.triage_command_slots_private WHERE tenant_id=%s AND card_id=%s AND family='holds'",(self.tenant,card2));self.assertEqual(str(cur.fetchone()[0]),old['command_id'])
        for route,body in [('execute',intent|{'command_id':held['command_id']}),('recover',{'card_id':card}),('discover',{}),('cancel',{'card_id':card,'command_id':held['command_id']}),('acknowledge',{'card_id':card,'command_id':held['command_id']})]:
            self.post_holds(route,body|{'new_after_recovery_limit':True},status=422)
        for flag in [False,None,1,'true']:
            self.post_holds('prepare',intent|{'new_after_recovery_limit':flag},status=422)
    def test_durable_reopen_uses_same_holds_key_and_stale_owner_refuses(self):
        card=self.card(overlay='engaged',reports=True);intent=self.intent('contact-attempt',card)
        held,body,result=self.execute(intent);old_service=self.holds
        self.api_stack.close()
        owner=rt.CommandRuntimePostgresTest.start_api(self);self.holds=owner.holds_service;self.login()
        self.assertIsNot(self.holds,old_service);self.assertIs(self.holds.keyring,owner.installation)
        self.assertEqual(self.post_holds('recover',{'card_id':card,'command_id':held['command_id']}),result)
        self.assertEqual(self.post_holds('execute',body),result)
        with self.assertRaises(tc.ServiceUnavailable):
            old_service.handle(self.conn,tenant_id=self.tenant,operator_id=self.operator,route='discover',body={},scope_context=None)
        self.assertEqual(len(self.stages(held['command_id'])),1)
        with owner.installation._transaction(tc.Budget.start(),read_only=True):
            committed,pending=owner.installation._state()
        self.assertIsNone(pending)
        self.assertEqual({rt.installation._purpose(k['key_id']) for k in committed['keys']},{tc.PURPOSE,hc.PURPOSE})
    def test_durable_holds_rotation_unknown_commit_is_not_startup_reconcile(self):
        from packages.spine.triage.holds_command_fixture import rotate_or_retire_fictional_holds_key
        card=self.card(overlay='engaged',reports=True);intent=self.intent('contact-attempt',card)
        held=self.post_holds('prepare',intent);installation=self.holds.runtime.installation
        future=datetime.now(timezone.utc)+timedelta(days=2)
        def lose_after_commit(label):
            if label=='pg_committed':raise RuntimeError('controlled unknown observation')
        with mock.patch.object(tc,'_now',return_value=future),mock.patch.object(installation,'_checkpoint',side_effect=lose_after_commit):
            with self.assertRaises(tc.ServiceUnavailable):rotate_or_retire_fictional_holds_key(self.conn,service=self.holds,new_key_id='TEST_ONLY_HOLDS_BINDING_V2',synthetic_bytes=b'public-HOLDS-fixture-material-01')
        self.api_stack.close();owner=rt.CommandRuntimePostgresTest.start_api(self);self.holds=owner.holds_service;self.login()
        # Open never reconciles the durable pending journal or claims rollback.
        self.post_holds('recover',{'card_id':card},status=503)
        owner.installation.reconcile(self.conn)
        self.assertEqual(self.post_holds('recover',{'card_id':card}),held)
        result=self.post_holds('execute',intent|{'command_id':held['command_id']})
        self.assertEqual(result['outcome'],'committed','old lookup key must survive rotation')
        with self.assertRaises(tc.ServiceUnavailable):rotate_or_retire_fictional_holds_key(self.conn,service=self.holds,retire_key_id=hc.TEST_KEY_ID)
        with self.conn.cursor() as cur:
            cur.execute('SELECT key_id,state FROM spine.triage_command_keys_private WHERE tenant_id=%s AND purpose=%s ORDER BY key_id',(self.tenant,hc.PURPOSE));self.assertEqual(cur.fetchall(),[(hc.TEST_KEY_ID,'lookup'),('TEST_ONLY_HOLDS_BINDING_V2','current')])
            cur.execute("SELECT key_id,state FROM spine.triage_command_keys_private WHERE tenant_id=%s AND purpose=%s",(self.tenant,tc.PURPOSE));self.assertEqual(cur.fetchone(),(tc.TEST_KEY_ID,'current'))
    def test_selected_older_pg_inventory_restores_both_purposes_and_typed_outcomes(self):
        """Actual restore adapters; selected row replay, not physical backup."""
        from packages.spine.triage.holds_command_fixture import rotate_or_retire_fictional_holds_key
        owner=self.holds.runtime.installation
        card=self.card();_,_,committed=self.execute(self.intent('stale-resolve',card,task_id=self.task(card)))
        pending_card=self.card(overlay='engaged',reports=True);intent=self.intent('contact-attempt',pending_card)
        pending=self.post_holds('prepare',intent)
        with self.conn.cursor() as cur:
            cur.execute('SELECT * FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));control=tc._row(cur)
            source={'inventory':owner._pg(cur,control),'receipt':tc._control_ready_receipt(control),
                    'checkpoint':owner.retained.checkpoint(self.tenant,remaining_ms=5000)}
        with mock.patch.object(tc,'_now',return_value=datetime.now(timezone.utc)+timedelta(days=2)):
            rotate_or_retire_fictional_holds_key(self.conn,service=self.holds,
                new_key_id='TEST_ONLY_HOLDS_BINDING_RESTORE',synthetic_bytes=b'public-HOLDS-fixture-material-02')
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                # Replay selected older HC metadata. The old lookup key remains
                # referenced; no binding/task effect/staging row is removed.
                cur.execute('DELETE FROM spine.triage_command_keys_private WHERE tenant_id=%s AND purpose=%s AND key_id<>%s',(self.tenant,hc.PURPOSE,hc.TEST_KEY_ID))
                cur.execute("UPDATE spine.triage_command_keys_private SET state='current',inventory_revision=1 WHERE tenant_id=%s AND purpose=%s",(self.tenant,hc.PURPOSE))
                cur.execute('UPDATE spine.triage_command_retention_control SET inventory_revision=1 WHERE tenant_id=%s',(self.tenant,))
        self.post_holds('recover',{'card_id':card},status=503)
        identity=owner.admit_restore(self.conn,source_checkpoint=source['checkpoint'],
            source_inventory=source['inventory'],source_ready_receipt=source['receipt'])
        tc.CommandRestore(owner.retained,session_id=identity,keyring=owner).visit(
            self.conn,tenant_id=self.tenant,budget=tc.Budget.start(),progress=tc.MaintenanceProgress())
        self.assertEqual(self.post_holds('recover',{'card_id':card,'command_id':committed['command_id']}),committed)
        indeterminate=self.post_holds('recover',{'card_id':pending_card,'command_id':pending['command_id']})
        self.assertEqual(indeterminate['outcome'],'indeterminate')
        self.post_holds('execute',intent|{'command_id':pending['command_id']},status=404)
        self.assertEqual(self.stages(pending['command_id']),[])
        self.assertEqual(self.stages(committed['command_id']),[],'stale never acquires a fake stage during restore')
        with self.conn.cursor() as cur:
            cur.execute('SELECT purpose,key_id,state FROM spine.triage_command_keys_private WHERE tenant_id=%s ORDER BY purpose,key_id',(self.tenant,))
            self.assertEqual(cur.fetchall(),[(hc.PURPOSE,'TEST_ONLY_HOLDS_BINDING_RESTORE','current'),(hc.PURPOSE,hc.TEST_KEY_ID,'lookup'),(tc.PURPOSE,tc.TEST_KEY_ID,'current')])
    def assert_durable_rotation_interruption(self,boundary,*,requires_reconcile):
        from packages.spine.triage.holds_command_fixture import rotate_or_retire_fictional_holds_key
        card=self.card(overlay='engaged',reports=True);intent=self.intent('contact-attempt',card)
        prepared=self.post_holds('prepare',intent);owner=self.holds.runtime.installation
        future=datetime.now(timezone.utc)+timedelta(days=2)
        def stop(label):
            if label==boundary:raise RuntimeError('controlled journal boundary')
        with mock.patch.object(tc,'_now',return_value=future),mock.patch.object(owner,'_checkpoint',side_effect=stop):
            with self.assertRaises(tc.ServiceUnavailable):rotate_or_retire_fictional_holds_key(self.conn,service=self.holds,new_key_id='TEST_ONLY_HOLDS_BINDING_INTERRUPTED',synthetic_bytes=b'public-HOLDS-fixture-material-03')
        self.api_stack.close();runtime_owner=rt.CommandRuntimePostgresTest.start_api(self)
        self.holds=runtime_owner.holds_service;self.login()
        if requires_reconcile:self.post_holds('recover',{'card_id':card},status=503)
        runtime_owner.installation.reconcile(self.conn)
        self.assertEqual(self.post_holds('recover',{'card_id':card}),prepared)
        result=self.post_holds('execute',intent|{'command_id':prepared['command_id']})
        self.assertEqual(result['outcome'],'committed');self.assertEqual(len(self.stages(prepared['command_id'])),1)
    def test_holds_rotation_durable_intent_before_pg_reopens_pending(self):
        self.assert_durable_rotation_interruption('intent_durable',requires_reconcile=True)
    def test_holds_rotation_pg_rollback_reconciles_only_exact_intention(self):
        self.assert_durable_rotation_interruption('pg_before_commit',requires_reconcile=True)
    def test_holds_rotation_applied_journal_loss_is_not_new_key_generation(self):
        self.assert_durable_rotation_interruption('inventory_committed',requires_reconcile=False)
    def test_v2_flag_is_not_accepted_by_triage_family(self):
        card=self.card(reports=True)
        who=self.client.get('/api/console/session/whoami')
        response=self.client.post('/api/console/triage-command/prepare',json={
            'card_id':card,'operation':'not-campus','claims':{'reason':'Fictional.'},
            'new_after_recovery_limit':True},headers={report_surface.HEADER:who.headers[report_surface.HEADER]})
        self.assertEqual(response.status_code,422,response.text)
