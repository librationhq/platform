"""Command candidate causal witnesses: ALL UNRUN in static maker interval.

Missing imports on MAIN are not causal RED. For qualification apply migration,
then sabotage one explicit guarantee at a time (duplicate parser, SQL privacy,
lock order, INSERT RETURNING link, final uniqueness, outer commit). Retained
SQLite/restore/worker acceptance is separately owed; these do not prove it.
"""
import json
import os
from pathlib import Path
import sys
import threading
import unittest
import uuid
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import psycopg
from packages.spine.tests import db_util
from packages.spine.triage import commands as tc
from packages.spine.triage.ratify import ratify

CLAIMS = {'issue_class': 'access', 'entity_ref': 'fictional-door',
          'urgency': 'routine', 'safety_adjacent': False, 'reason': 'Human reason.'}

class CommandValidationTest(unittest.TestCase):
    def test_closed_duplicate_aware_parser_and_no_coercion(self):
        card = str(uuid.uuid4())
        good = {'card_id': card, 'operation': 'ratify', 'claims': CLAIMS}
        self.assertEqual(tc.parse_request('prepare', json.dumps(good).encode()), good)
        bad = [b'{}', b'[]', b'NaN', b'\xff', b' ' * 16385,
               json.dumps(good | {'actor': 'forged'}).encode(),
               json.dumps(good | {'claims': CLAIMS | {'safety_adjacent': 0}}).encode(),
               json.dumps(good | {'claims': CLAIMS | {'reason': '\x00'}}).encode(),
               json.dumps(good | {'claims': CLAIMS | {'reason': '\u200b'}}).encode(),
               json.dumps(good | {'claims': CLAIMS | {'reason': 'x'*513}}).encode(),
               ('{"card_id":"'+card+'","card_id":"'+card+'",'
                '"operation":"ratify","claims":'+json.dumps(CLAIMS)+'}').encode()]
        for raw in bad:
            with self.subTest(raw=raw[:32]), self.assertRaises(tc.InvalidInput):
                tc.parse_request('prepare',raw)

    def test_canonical_binding_equivalent_escape_and_actual_difference(self):
        ids=[str(uuid.uuid4()) for _ in range(5)]
        body=tc.binding_bytes(*ids[:4], 'ratify', [ids[4]], CLAIMS)
        self.assertEqual(body,tc.binding_bytes(*ids[:4], 'ratify', [ids[4]],
                         json.loads(json.dumps(CLAIMS,ensure_ascii=True))))
        self.assertNotEqual(body,tc.binding_bytes(*ids[:4], 'ratify', [ids[4]],
                                                CLAIMS | {'reason':'Human reason. '}))
        ring=tc.TestOnlyBindingKeyRing()
        with ring.lease_current(ids[0],tc.PURPOSE,1) as lease:
            self.assertEqual(tc.digest_binding(lease,body),tc.digest_binding(lease,body))
            self.assertNotIn('0123456789abcdef',repr(lease))
        with self.assertRaises(tc.ServiceUnavailable):
            _=lease.bytes

class CommandPostgresTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn=psycopg.connect(db_util.DSN,autocommit=True)
    @classmethod
    def tearDownClass(cls):
        cls.conn.close(); db_util.stop_db()
    def setUp(self):
        self.tenant=str(uuid.uuid4());self.operator=str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,'Command Example Campus',true)",(self.tenant,'tc-'+self.tenant))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",(self.tenant,))
            cur.execute("INSERT INTO spine.operators(tenant_id,operator_id,handle,display_name,password_hash) VALUES(%s,%s,'example-operator','Example Operator',crypt('fictional-unused-passphrase',gen_salt('bf')))",(self.tenant,self.operator))
            cur.execute("INSERT INTO spine.triage_command_retention_control(tenant_id,restore_epoch,mode,inventory_revision) VALUES(%s,%s,'ready',1)",(self.tenant,str(uuid.uuid4())))
            cur.execute("INSERT INTO spine.triage_command_keys_private(tenant_id,purpose,key_id,state,inventory_revision) VALUES(%s,%s,%s,'current',1)",(self.tenant,tc.PURPOSE,tc.TEST_KEY_ID))
        from tempfile import TemporaryDirectory
        from packages.spine.triage.command_retained_fixture import FictionalRetainedAccounting
        directory=TemporaryDirectory();self.addCleanup(directory.cleanup)
        retained=FictionalRetainedAccounting(Path(directory.name)/'independent.sqlite',store_id=str(uuid.uuid4()))
        self.addCleanup(retained.close)
        with self.conn.cursor() as cur:
            cur.execute('SELECT restore_epoch FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));epoch=str(cur.fetchone()[0])
        retained.admit_baseline(tenant=self.tenant,epoch=epoch,checkpoint=0,active_safety_state=[],remaining_ms=5000)
        self.service=tc.CommandService(tc.TestOnlyBindingKeyRing(),retained=retained)
    def card(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards(tenant_id,base) VALUES(%s,'triage_review') RETURNING card_id",(self.tenant,));card=str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.reports(tenant_id,card_id,source_channel,verification_tier,content_text,provenance,intake_priority) VALUES(%s,%s,'member_web','unverified','Fictional concern.','{}','normal')",(self.tenant,card))
        return card
    def call(self,route,body,conn=None):
        return self.service.handle(conn or self.conn,tenant_id=self.tenant,operator_id=self.operator,route=route,body=body)
    def prepared(self,card):
        return self.call('prepare',{'card_id':card,'operation':'ratify','claims':CLAIMS})
    def execute(self,card,command):
        return self.call('execute',{'card_id':card,'command_id':command,'operation':'ratify','claims':CLAIMS})
    def test_prepare_loss_replay_one_slot_and_mismatch(self):
        card=self.card();first=self.prepared(card);same=self.prepared(card)
        self.assertEqual(first,same)
        with self.assertRaises(tc.BindingMismatch):
            self.call('prepare',{'card_id':card,'operation':'ratify','claims':CLAIMS|{'reason':'Different.'}})
        result=self.execute(card,first['command_id']);self.assertEqual(result['outcome'],'committed')
        self.assertEqual(self.execute(card,first['command_id']),result)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND payload->>'operator_command_id'=%s",(self.tenant,first['command_id']))
            self.assertEqual(cur.fetchone()[0],1)
            cur.execute("SELECT e.staging_id=s.staging_id FROM spine.triage_command_events_private e JOIN spine.event_staging s USING(tenant_id,staging_id) WHERE e.tenant_id=%s AND e.command_id=%s AND e.event_kind='committed'",(self.tenant,first['command_id']))
            self.assertEqual(cur.fetchone(),(True,))
    def test_terminal_discover_recover_ack_without_second_judgment(self):
        card=self.card();claims={'reason':'Not this fictional campus.'}
        prepared=self.call('prepare',{'card_id':card,'operation':'not-campus','claims':claims})
        result=self.call('execute',{'card_id':card,'command_id':prepared['command_id'],'operation':'not-campus','claims':claims})
        self.assertEqual(result['outcome'],'committed')
        self.assertEqual(self.call('discover',{})['commands'],[result])
        self.assertEqual(self.call('recover',{'card_id':card}),result)
        self.call('acknowledge',{'card_id':card,'command_id':prepared['command_id']})
        self.assertEqual(self.call('discover',{})['commands'],[])
    def test_current_source_move_elevation_blocks_recovery_and_audit_has_no_miss_id(self):
        card=self.card();prepared=self.prepared(card);other=self.card()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET card_id=%s,shield_level='elevated' WHERE tenant_id=%s AND card_id=%s",(other,self.tenant,card))
        with self.assertRaises(tc.CommandUnavailable):self.call('recover',{'card_id':card})
        self.assertEqual(self.call('discover',{})['commands'],[])
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.triage_command_access_targets_private t JOIN spine.triage_command_access_private a USING(tenant_id,audit_id) WHERE a.tenant_id=%s AND a.disposition='unavailable'",(self.tenant,))
            self.assertEqual(cur.fetchone()[0],0)
    def test_captured_source_moved_to_another_card_still_governs_recovery(self):
        card=self.card();other=self.card()
        with self.conn.cursor() as cur:
            cur.execute('SELECT report_id FROM spine.reports WHERE tenant_id=%s AND card_id=%s',(self.tenant,card));source=str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.reports(tenant_id,card_id,source_channel,verification_tier,content_text,provenance,intake_priority) VALUES(%s,%s,'member_web','unverified','Second fictional report.','{}','normal')",(self.tenant,card))
        prepared=self.prepared(card)
        with self.conn.cursor() as cur:
            cur.execute('UPDATE spine.reports SET card_id=%s WHERE tenant_id=%s AND report_id=%s',(other,self.tenant,source))
        self.assertEqual(self.call('recover',{'card_id':card}),prepared)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET shield_level='elevated' WHERE tenant_id=%s AND report_id=%s",(self.tenant,source))
            cur.execute('SELECT count(*) FROM spine.reports WHERE tenant_id=%s AND card_id=%s',(self.tenant,card));self.assertEqual(cur.fetchone()[0],1)
        with self.assertRaises(tc.CommandUnavailable):self.call('recover',{'card_id':card})

    def test_actual_shred_revokes_previously_visible_recovery(self):
        from packages.spine.store.envelope import ensure_envelope,shred_envelope
        card=self.card()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET reporter_ref='command.member@example.edu' WHERE tenant_id=%s AND card_id=%s",(self.tenant,card))
        prepared=self.prepared(card)
        self.assertEqual(self.call('recover',{'card_id':card}),prepared)
        envelope,_salt=ensure_envelope(self.conn,tenant_id=self.tenant,
            person_ref='command.member@example.edu',data_class='report_content',card_id=card)
        shred_envelope(self.conn,tenant_id=self.tenant,dek_id=envelope)
        with self.assertRaises(tc.CommandUnavailable):self.call('recover',{'card_id':card})
        self.assertEqual(self.call('discover',{})['commands'],[])

    def test_acknowledging_prepared_is_a_phase_conflict_and_keeps_slot(self):
        card=self.card();prepared=self.prepared(card)
        with self.assertRaises(tc.CommandNotFinal):
            self.call('acknowledge',{'card_id':card,'command_id':prepared['command_id']})
        self.assertEqual(self.call('recover',{'card_id':card}),prepared)

    def test_ack_replay_releases_slot_and_explicit_new_identical_judgment_is_new(self):
        card=self.card();first=self.prepared(card);result=self.execute(card,first['command_id'])
        self.call('acknowledge',{'card_id':card,'command_id':first['command_id']})
        self.assertEqual(self.call('acknowledge',{'card_id':card,'command_id':first['command_id']}),result)
        second=self.prepared(card)
        self.assertNotEqual(second['command_id'],first['command_id'])
        self.assertEqual(self.execute(card,second['command_id'])['outcome'],'committed')
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s ORDER BY staging_seq",(self.tenant,card))
            self.assertEqual([r[0] for r in cur.fetchall()],['claim.ratified','claim.reratified'])

    def test_unclassified_error_rolls_back_card_stage_and_receipt(self):
        card=self.card();prepared=self.prepared(card)
        from packages.spine.triage import ratify as module
        real=module.ratify
        def fail(*args,**kwargs):real(*args,**kwargs);raise ValueError('synthetic private sentinel')
        with mock.patch.object(module,'ratify',fail),self.assertRaises(tc.ServiceUnavailable):self.execute(card,prepared['command_id'])
        self.assertEqual(self.call('recover',{'card_id':card})['outcome'],'prepared')
        with self.conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s",(self.tenant,card));self.assertEqual(cur.fetchone()[0],'triage_review')
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s",(self.tenant,card));self.assertEqual(cur.fetchone()[0],0)
    def test_placeholder_cannot_commit_and_busy_connection_refuses(self):
        with self.assertRaises(psycopg.Error):
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute("INSERT INTO spine.triage_command_slots_private(tenant_id,owner_operator_id,card_id) VALUES(%s,%s,%s)",(self.tenant,self.operator,self.card()))
        with self.conn.transaction(),self.assertRaises(tc.ServiceUnavailable):self.call('discover',{})
    def test_actual_outer_deferred_failure_does_not_leave_committed_action(self):
        card=self.card();prepared=self.prepared(card)
        function='tc_fail_'+uuid.uuid4().hex
        with self.conn.cursor() as cur:
            cur.execute('CREATE FUNCTION spine.'+function+"() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.event_kind='committed' THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='synthetic deferred private sentinel'; END IF; RETURN NULL; END; $$")
            cur.execute('CREATE CONSTRAINT TRIGGER '+function+' AFTER INSERT ON spine.triage_command_events_private DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.'+function+'()')
        try:
            with self.assertRaises(tc.ServiceUnavailable):self.execute(card,prepared['command_id'])
        finally:
            with self.conn.cursor() as cur:
                cur.execute('DROP TRIGGER '+function+' ON spine.triage_command_events_private')
                cur.execute('DROP FUNCTION spine.'+function+'()')
        self.assertEqual(self.call('recover',{'card_id':card})['outcome'],'prepared')
        with self.conn.cursor() as cur:
            cur.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(self.tenant,card));self.assertEqual(cur.fetchone()[0],'triage_review')
            cur.execute('SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s',(self.tenant,card));self.assertEqual(cur.fetchone()[0],0)

    def test_two_first_prepares_reselect_the_same_bound_slot_after_wait(self):
        card=self.card();barrier=threading.Barrier(2);results=[];errors=[]
        def prepare_one():
            try:
                with psycopg.connect(db_util.DSN,autocommit=True) as conn:
                    barrier.wait()
                    results.append(self.call('prepare',{'card_id':card,'operation':'ratify','claims':CLAIMS},conn=conn))
            except Exception as exc:errors.append(type(exc).__name__)
        threads=[threading.Thread(target=prepare_one) for _ in range(2)]
        for thread in threads:thread.start()
        for thread in threads:thread.join(timeout=10)
        self.assertFalse(any(t.is_alive() for t in threads))
        self.assertEqual(errors,[])
        self.assertEqual(len(results),2)
        self.assertEqual(results[0],results[1])

    def test_two_connections_execute_same_intent_produce_one_receipt_and_stage(self):
        card=self.card();prepared=self.prepared(card);barrier=threading.Barrier(2);results=[];errors=[]
        def execute_one():
            try:
                with psycopg.connect(db_util.DSN,autocommit=True) as conn:
                    barrier.wait()
                    results.append(self.execute_on(conn,card,prepared['command_id']))
            except Exception as exc:errors.append(type(exc).__name__)
        threads=[threading.Thread(target=execute_one) for _ in range(2)]
        for thread in threads:thread.start()
        for thread in threads:thread.join(timeout=10)
        self.assertFalse(any(t.is_alive() for t in threads))
        self.assertEqual(errors,[])
        self.assertEqual(len(results),2)
        self.assertEqual(results[0],results[1])
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND payload->>'operator_command_id'=%s",(self.tenant,prepared['command_id']))
            self.assertEqual(cur.fetchone()[0],1)

    def execute_on(self,conn,card,command):
        return self.call('execute',{'card_id':card,'command_id':command,'operation':'ratify','claims':CLAIMS},conn=conn)

    def test_recovery_map_deletion_does_not_cascade_access_audit_target(self):
        # This case pins schema independence directly. The focused purge case
        # below exercises binding cleanup; full recovery/audit cleanup still
        # needs actual causal execution and additional qualification.
        card=self.card();prepared=self.prepared(card)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM pg_constraint WHERE conrelid='spine.triage_command_access_targets_private'::regclass AND confrelid='spine.triage_commands_private'::regclass")
            self.assertEqual(cur.fetchone()[0],0)
            cur.execute('SELECT count(*) FROM spine.triage_command_access_targets_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,prepared['command_id']))
            self.assertEqual(cur.fetchone()[0],1)

    def test_expired_prepare_never_performs_with_explicit_clock_adapter(self):
        # This test deliberately substitutes only the wall observation. It
        # witnesses the protocol branch with actual PG writes, not actual
        # elapsed600s or lock-wait expiry. Those causal timing tests are owed.
        from datetime import timedelta
        card=self.card();prepared=self.prepared(card)
        with self.conn.cursor() as cur:
            cur.execute('SELECT execute_until FROM spine.triage_commands_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,prepared['command_id']))
            expired_at=cur.fetchone()[0]+timedelta(seconds=1)
        with mock.patch.object(tc,'_now',return_value=expired_at):
            self.assertEqual(self.execute(card,prepared['command_id'])['outcome'],'expired')
        with self.conn.cursor() as cur:
            cur.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(self.tenant,card))
            self.assertEqual(cur.fetchone()[0],'triage_review')

    def test_retirement_inventory_includes_retained_hidden_bindings(self):
        card=self.card();self.prepared(card)
        # Retirement of a referenced key must refuse regardless of current
        # visibility or body deadline; inventory does not apply UI predicates.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET shield_level='elevated' WHERE tenant_id=%s AND card_id=%s",(self.tenant,card))
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.triage_command_keys_private SET created_at=clock_timestamp()-interval '25 hours' WHERE tenant_id=%s",(self.tenant,))
        tc.rotate_or_retire_fictional_key(self.conn,tenant_id=self.tenant,
            keyring=self.service.keyring,new_key_id='TEST_ONLY_TRIAGE_BINDING_V2',
            synthetic_bytes=b'fedcba9876543210fedcba9876543210',retained=self.service.retained)
        with self.assertRaises(tc.ServiceUnavailable):
            tc.rotate_or_retire_fictional_key(self.conn,tenant_id=self.tenant,
                keyring=self.service.keyring,retire_key_id=tc.TEST_KEY_ID,retained=self.service.retained)
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM spine.triage_command_binding_private WHERE tenant_id=%s',(self.tenant,))
            self.assertEqual(cur.fetchone()[0],1)

    def test_injected_driver_deadlock_or_timeout_is_unknown_not_refused(self):
        card=self.card();prepared=self.prepared(card)
        from packages.spine.triage import ratify as module
        # Inject the actual driver failure class only at the performer boundary;
        # actual lock-wait and deadlock scheduling remain separate owed tests.
        for failure in (psycopg.errors.DeadlockDetected,psycopg.errors.QueryCanceled):
            with mock.patch.object(module,'ratify',side_effect=failure('private driver sentinel')):
                with self.assertRaises(tc.ServiceUnavailable) as raised:self.execute(card,prepared['command_id'])
                self.assertNotIn('private driver sentinel',str(raised.exception))
            self.assertEqual(self.call('recover',{'card_id':card})['outcome'],'prepared')

    def test_mutation_forces_read_committed_even_if_connection_default_is_stronger(self):
        card=self.card()
        with psycopg.connect(db_util.DSN,autocommit=True) as conn:
            conn.execute("SET default_transaction_isolation='repeatable read'")
            seen=[]
            original=self.service._prepare
            def inspect_prepare(cur,*args):
                cur.execute('SHOW transaction_isolation');seen.append(cur.fetchone()[0])
                return original(cur,*args)
            with mock.patch.object(self.service,'_prepare',side_effect=inspect_prepare):
                self.call('prepare',{'card_id':card,'operation':'ratify','claims':CLAIMS},conn=conn)
            self.assertEqual(seen,['read committed'])

class CommandHttpContractTest(unittest.TestCase):
    def test_constant_route_validation_headers_and_no_database_on_bad_input(self):
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        from packages.spine.api import console_commands as api
        from packages.spine.api.session import require_operator,WitnessedOperator
        operator=WitnessedOperator(operator_id=str(uuid.uuid4()),tenant_id=str(uuid.uuid4()),
            handle='example-operator',display_name='Example Operator',campus='Example Campus')
        previous=app.dependency_overrides.copy()
        app.dependency_overrides[require_operator]=lambda:operator
        try:
            client=TestClient(app)
            with mock.patch.object(api,'_conn',side_effect=AssertionError('invalid input reached DB')) as connect:
                for raw in (b'{"card_id":"private-reflection-sentinel"}',b'{"card_id":"x","card_id":"y"}',b'\xff',b'x'*16385):
                    response=client.post('/api/console/triage-command/prepare',content=raw)
                    self.assertEqual(response.status_code,422)
                    self.assertEqual(response.json(),{'detail':'Invalid command input.'})
                    self.assertEqual(response.headers['cache-control'],'no-store')
                    self.assertEqual(response.headers['referrer-policy'],'no-referrer')
                connect.assert_not_called()
        finally:app.dependency_overrides.clear();app.dependency_overrides.update(previous)
    def test_existing_unwitnessed_401_is_no_store_without_body_reflection(self):
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        response=TestClient(app).post('/api/console/triage-command/discover',json={})
        self.assertEqual(response.status_code,401)
        self.assertEqual(response.headers['cache-control'],'no-store')
        self.assertEqual(response.headers['referrer-policy'],'no-referrer')

class CommandPurgePostgresTest(unittest.TestCase):
    # Reuse only the actual fixture methods, not its unrelated test methods.
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    card=CommandPostgresTest.card
    call=CommandPostgresTest.call
    prepared=CommandPostgresTest.prepared
    def test_actual_binding_purge_has_durable_pre_intention_and_keeps_recovery_map(self):
        from packages.spine.triage.command_retained_fixture import FictionalRetainedAccounting
        from tempfile import TemporaryDirectory
        from datetime import timedelta
        card=self.card()
        with self.conn.cursor() as cur:
            cur.execute('SELECT clock_timestamp()');historical=cur.fetchone()[0]-timedelta(hours=25)
        # Explicit clock-observation adapter produces coherent historical map
        # and binding anchors through the real preparation writer. It does not
        # claim25h actual elapsed wall-time or rewrite immutable map history.
        with mock.patch.object(tc,'_now',return_value=historical):prepared=self.prepared(card)
        with self.conn.cursor() as cur:
            cur.execute('SELECT restore_epoch FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));epoch=str(cur.fetchone()[0])
        with TemporaryDirectory() as directory:
            store=FictionalRetainedAccounting(Path(directory)/'retained.sqlite',store_id=str(uuid.uuid4()))
            store.admit_baseline(tenant=self.tenant,epoch=epoch,checkpoint=0,active_safety_state=[],remaining_ms=5000)
            maintenance=tc.CommandMaintenance(store)
            progress=tc.MaintenanceProgress()
            maintenance.visit(self.conn,tenant_id=self.tenant,budget=tc.Budget.start(),progress=progress)
            self.assertEqual(progress.committed_command_groups,1)
            with self.conn.cursor() as cur:
                cur.execute('SELECT count(*) FROM spine.triage_command_binding_private WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],0)
                cur.execute('SELECT count(*) FROM spine.triage_commands_private WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],1)
                cur.execute('SELECT operation_id FROM spine.triage_command_purge_private WHERE tenant_id=%s',(self.tenant,));operation=str(cur.fetchone()[0])
            self.assertEqual(store.lookup(operation,remaining_ms=5000)['completion'],'completed')
            self.assertEqual(self.call('recover',{'card_id':card})['outcome'],'expired')
            with self.conn.cursor() as cur:
                cur.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(self.tenant,card));self.assertEqual(cur.fetchone()[0],'triage_review')
                cur.execute("SELECT count(*) FROM spine.triage_command_events_private WHERE tenant_id=%s AND command_id=%s AND event_kind='committed'",(self.tenant,prepared['command_id']));self.assertEqual(cur.fetchone()[0],0)
            store.close()

# Exact restore parity/finalization are NOT implemented by the admission test.
# This actual PG/SQLite witness prevents normal old-epoch act/purge admission;
# it must not be relabelled complete restored deletion parity.
class CommandRestoreAdmissionTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    card=CommandPostgresTest.card
    call=CommandPostgresTest.call
    prepared=CommandPostgresTest.prepared
    def test_restore_admission_reuses_external_identity_and_old_command_is_indeterminate(self):
        from packages.spine.triage.command_retained_fixture import FictionalRetainedAccounting
        from tempfile import TemporaryDirectory
        card=self.card();prepared=self.prepared(card)
        with self.conn.cursor() as cur:
            cur.execute('SELECT restore_epoch FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));epoch=str(cur.fetchone()[0])
        with TemporaryDirectory() as directory:
            retained=FictionalRetainedAccounting(Path(directory)/'retained.sqlite',store_id=str(uuid.uuid4()))
            retained.admit_baseline(tenant=self.tenant,epoch=epoch,checkpoint=0,active_safety_state=[],remaining_ms=5000)
            self.service.retained=retained
            session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=retained)
            self.assertEqual(tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=retained),session)
            self.assertEqual(self.call('recover',{'card_id':card})['outcome'],'indeterminate')
            with self.assertRaises(tc.ServiceUnavailable):self.call('prepare',{'card_id':card,'operation':'ratify','claims':CLAIMS})
            retained.close()

class CommandRestoreLifecyclePostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    card=CommandPostgresTest.card
    call=CommandPostgresTest.call
    prepared=CommandPostgresTest.prepared
    execute=CommandPostgresTest.execute
    def retained(self):
        from tempfile import TemporaryDirectory
        from packages.spine.triage.command_retained_fixture import FictionalRetainedAccounting
        directory=TemporaryDirectory();self.addCleanup(directory.cleanup)
        store=FictionalRetainedAccounting(Path(directory.name)/'independent.sqlite',store_id=str(uuid.uuid4()))
        self.addCleanup(store.close)
        with self.conn.cursor() as cur:
            cur.execute('SELECT restore_epoch FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));epoch=str(cur.fetchone()[0])
        store.admit_baseline(tenant=self.tenant,epoch=epoch,checkpoint=0,active_safety_state=[],remaining_ms=5000)
        self.service.retained=store
        return store
    def test_binding_resurrection_reconciliation_idempotence_and_audit_survival(self):
        from datetime import timedelta
        store=self.retained();card=self.card()
        with self.conn.cursor() as cur:cur.execute('SELECT clock_timestamp()');past=cur.fetchone()[0]-timedelta(days=2)
        with mock.patch.object(tc,'_now',return_value=past):prepared=self.prepared(card)
        snapshots=[]
        with self.conn.cursor() as cur:
            cur.execute('SELECT binding_clock_id FROM spine.triage_command_binding_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,prepared['command_id']));clock=cur.fetchone()[0]
            for table,where,value in [('retention_clocks','clock_id',clock),('triage_command_clock_basis_private','clock_id',clock),('triage_command_binding_private','command_id',prepared['command_id'])]:
                cur.execute('SELECT * FROM spine.'+table+' WHERE tenant_id=%s AND '+where+'=%s',(self.tenant,value))
                snapshots.append((table,[d.name for d in cur.description],cur.fetchone()))
        progress=tc.MaintenanceProgress();tc.CommandMaintenance(store).visit(self.conn,tenant_id=self.tenant,budget=tc.Budget.start(),progress=progress)
        self.assertEqual(progress.committed_command_groups,1)
        with self.conn.cursor() as cur:
            cur.execute('SELECT operation_id FROM spine.triage_command_purge_private WHERE tenant_id=%s',(self.tenant,));operation=str(cur.fetchone()[0])
            # Exact fictional pre-purge rows simulate this narrow backup's resurrection;
            # full process/PITR qualification remains a separate executor witness.
            for table,columns,row in snapshots:
                cur.execute('INSERT INTO spine.'+table+'('+','.join(columns)+') VALUES('+','.join(['%s']*len(columns))+')',row)
        session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        self.assertEqual(tc.reconcile_retained_deletion(self.conn,tenant_id=self.tenant,session_id=session,operation_id=operation,retained=store),'reconstructed_deleted')
        self.assertEqual(tc.reconcile_retained_deletion(self.conn,tenant_id=self.tenant,session_id=session,operation_id=operation,retained=store),'reconstructed_deleted')
        ready=tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        self.assertEqual(tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store),ready)
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM spine.triage_command_binding_private WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],0)
            cur.execute('SELECT count(*) FROM spine.triage_command_access_private WHERE tenant_id=%s',(self.tenant,));self.assertGreater(cur.fetchone()[0],0)
            cur.execute('SELECT count(*) FROM spine.retention_pauses p JOIN spine.triage_command_restore_barriers_private b USING(tenant_id,pause_id) WHERE b.tenant_id=%s AND b.session_id=%s AND p.resumed_at IS NULL',(self.tenant,session));self.assertEqual(cur.fetchone()[0],0)
        with self.conn.cursor() as cur:
            cur.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(self.tenant,card));before=cur.fetchone()[0]
            cur.execute('SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s',(self.tenant,));staged=cur.fetchone()[0]
        with mock.patch.object(tc.performer,'ratify',wraps=tc.performer.ratify) as performer:
            with self.assertRaises(tc.CommandUnavailable):self.execute(card,prepared['command_id'])
            performer.assert_not_called()
        with self.conn.cursor() as cur:
            cur.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(self.tenant,card));self.assertEqual(cur.fetchone()[0],before)
            cur.execute('SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],staged)
    def test_external_pending_admission_local_rollback_blocks_actual_service(self):
        store=self.retained();card=self.card();prepared=self.prepared(card)
        # A real PostgreSQL deferred trigger aborts the local admission COMMIT
        # after the independent store has durably registered pending admission.
        with self.conn.cursor() as cur:
            cur.execute("CREATE FUNCTION pg_temp.tc_admission_abort() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'fictional local admission abort'; END; $$")
            cur.execute('CREATE CONSTRAINT TRIGGER tc_abort_admission AFTER INSERT ON spine.triage_command_restore_sessions_private DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION pg_temp.tc_admission_abort()')
        try:
            with self.assertRaises(tc.ServiceUnavailable):tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        finally:
            with self.conn.cursor() as cur:cur.execute('DROP TRIGGER tc_abort_admission ON spine.triage_command_restore_sessions_private')
        with self.assertRaises(tc.ServiceUnavailable):self.call('recover',{'card_id':card})
        with self.assertRaises(tc.ServiceUnavailable):self.execute(card,prepared['command_id'])
        session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        self.assertEqual(self.call('recover',{'card_id':card})['outcome'],'indeterminate')
        self.assertTrue(session)
    def test_pending_hold_stays_required_operation_and_refuses_ready(self):
        from datetime import timedelta
        store=self.retained();card=self.card()
        with self.conn.cursor() as cur:cur.execute('SELECT clock_timestamp()');past=cur.fetchone()[0]-timedelta(days=2)
        with mock.patch.object(tc,'_now',return_value=past):prepared=self.prepared(card)
        # Orphan intention: independently retained before any local deletion.
        with self.conn.cursor() as cur:
            cur.execute('SELECT binding_clock_id FROM spine.triage_command_binding_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,prepared['command_id']));clock=str(cur.fetchone()[0])
            fact=tc.CommandMaintenance(store)._facts(cur,self.tenant,clock,prepared['command_id'])
            cur.execute('SELECT restore_epoch,clock_timestamp() FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));epoch,now=cur.fetchone()
        operation=str(uuid.uuid4());store.retain_intention({'tenant':self.tenant,'epoch':str(epoch),'operation_id':operation,'kind':'binding','subject_id':prepared['command_id'],'clocks':[fact],'observed_at':now.isoformat(),'policy_ref':tc.POLICY_REF},remaining_ms=5000)
        session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        safety=str(uuid.uuid4());tc.open_command_safety(self.conn,tenant_id=self.tenant,safety_id=safety,cause='hold',retained=store)
        self.assertEqual(tc.reconcile_retained_deletion(self.conn,tenant_id=self.tenant,session_id=session,operation_id=operation,retained=store),'stayed_for_safety')
        with self.assertRaises(tc.ServiceUnavailable):tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        tc.close_command_safety(self.conn,tenant_id=self.tenant,safety_id=safety,retained=store)
        # This interval started after the binding was already due; closing it
        # must not invent another24h grace period or leave a blanket restore stay.
        self.assertEqual(tc.reconcile_retained_deletion(self.conn,tenant_id=self.tenant,session_id=session,operation_id=operation,retained=store),'reconstructed_deleted')
        tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)

class CommandOwnedLifecyclePostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    card=CommandPostgresTest.card
    call=CommandPostgresTest.call
    prepared=CommandPostgresTest.prepared
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_owned_debt_is_idempotent_and_disabled_owner_is_unassigned(self):
        from datetime import timedelta
        store=self.retained();self.prepared(self.card())
        session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        with self.conn.cursor() as cur:
            cur.execute('SELECT clock_timestamp()');future=cur.fetchone()[0]+timedelta(days=2)
        with mock.patch.object(tc,'_now',return_value=future):
            tc.command_lifecycle_maintenance(self.conn,tenant_id=self.tenant,retained=store,retention_owner_operator_id=self.operator)
            tc.command_lifecycle_maintenance(self.conn,tenant_id=self.tenant,retained=store,retention_owner_operator_id=self.operator)
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*),min(assignment_state) FROM spine.triage_command_debts_private WHERE tenant_id=%s AND subject_id=%s',(self.tenant,session));self.assertEqual(cur.fetchone(),(1,'assigned'))
            cur.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s',(self.tenant,self.operator))
        with mock.patch.object(tc,'_now',return_value=future):tc.command_lifecycle_maintenance(self.conn,tenant_id=self.tenant,retained=store,retention_owner_operator_id=self.operator)
        with self.conn.cursor() as cur:
            cur.execute('SELECT assignment_state,outcome FROM spine.triage_command_debts_private WHERE tenant_id=%s AND subject_id=%s',(self.tenant,session));self.assertEqual(cur.fetchone(),('unassigned','unresolved'))
            cur.execute('SELECT mode FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],'reconciling')
    def test_restore_closes_only_owned_barriers_once_and_keeps_foreign_pause(self):
        store=self.retained();self.prepared(self.card());foreign=str(uuid.uuid4())
        tc.open_command_safety(self.conn,tenant_id=self.tenant,safety_id=foreign,cause='restore',retained=store)
        session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        first=tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        with self.conn.cursor() as cur:
            cur.execute('SELECT clock_id,expires_at FROM spine.retention_clocks WHERE tenant_id=%s ORDER BY clock_id',(self.tenant,));deadlines=cur.fetchall()
            cur.execute("SELECT count(*) FROM spine.retention_pauses WHERE tenant_id=%s AND cause='restore' AND resumed_at IS NULL",(self.tenant,));self.assertGreater(cur.fetchone()[0],0)
        self.assertEqual(tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store),first)
        with self.conn.cursor() as cur:
            cur.execute('SELECT clock_id,expires_at FROM spine.retention_clocks WHERE tenant_id=%s ORDER BY clock_id',(self.tenant,));self.assertEqual(cur.fetchall(),deadlines)

class CommandRestoreCrashAndShorteningPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    card=CommandPostgresTest.card
    call=CommandPostgresTest.call
    prepared=CommandPostgresTest.prepared
    execute=CommandPostgresTest.execute
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_durable_pending_baseline_then_local_commit_abort_restarts_without_double_extension(self):
        store=self.retained();self.prepared(self.card())
        session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        with self.conn.cursor() as cur:
            cur.execute("CREATE FUNCTION pg_temp.tc_ready_abort() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.state='ready' THEN RAISE EXCEPTION 'fictional ready abort'; END IF; RETURN NULL; END; $$")
            cur.execute('CREATE CONSTRAINT TRIGGER tc_abort_ready AFTER UPDATE ON spine.triage_command_restore_sessions_private DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION pg_temp.tc_ready_abort()')
        try:
            with self.assertRaises(tc.ServiceUnavailable):tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        finally:
            with self.conn.cursor() as cur:cur.execute('DROP TRIGGER tc_abort_ready ON spine.triage_command_restore_sessions_private')
        pending=store.lookup_baseline(self.tenant,session,remaining_ms=5000)
        self.assertFalse(pending['established'])
        with self.conn.cursor() as cur:
            cur.execute('SELECT mode FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],'reconciling')
        ready=tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        self.assertEqual(ready['version'],2)
        with self.conn.cursor() as cur:
            cur.execute('SELECT clock_id,expires_at FROM spine.retention_clocks WHERE tenant_id=%s ORDER BY clock_id',(self.tenant,));before=cur.fetchall()
        tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        with self.conn.cursor() as cur:
            cur.execute('SELECT clock_id,expires_at FROM spine.retention_clocks WHERE tenant_id=%s ORDER BY clock_id',(self.tenant,));self.assertEqual(cur.fetchall(),before)
    def test_missing_committed_ack_reconstructs_shortened_map_and_keeps30day_audit(self):
        from datetime import timedelta
        store=self.retained();card=self.card()
        with self.conn.cursor() as cur:cur.execute('SELECT clock_timestamp()');origin=cur.fetchone()[0]-timedelta(days=3)
        # Explicit observation adapter supplies coherent day0/day1 anchors;
        # neither this fixture nor a row replay is real elapsed-time/PITR proof.
        with mock.patch.object(tc,'_now',return_value=origin):
            prepared=self.prepared(card);self.execute(card,prepared['command_id'])
        command=prepared['command_id'];snapshots=[]
        with self.conn.cursor() as cur:
            for table,field in [('retention_clocks','subject_ref'),('triage_command_clock_basis_private','subject_id'),('triage_commands_private','command_id'),('triage_command_sources_private','command_id'),('triage_command_binding_private','command_id'),('triage_command_events_private','command_id'),('triage_command_slots_private','command_id')]:
                cur.execute('SELECT * FROM spine.'+table+' WHERE tenant_id=%s AND '+field+'=%s',(self.tenant,command))
                snapshots.append((table,[d.name for d in cur.description],cur.fetchall()))
        with mock.patch.object(tc,'_now',return_value=origin+timedelta(days=1)):
            self.call('acknowledge',{'card_id':card,'command_id':command})
        tc.CommandMaintenance(store).visit(self.conn,tenant_id=self.tenant,budget=tc.Budget.start(),progress=tc.MaintenanceProgress())
        with self.conn.cursor() as cur:
            cur.execute("SELECT operation_id FROM spine.triage_command_purge_private WHERE tenant_id=%s AND group_kind='recovery'",(self.tenant,));operation=str(cur.fetchone()[0])
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                for table,columns,rows in snapshots:
                    for row in rows:cur.execute('INSERT INTO spine.'+table+'('+','.join(columns)+') VALUES('+','.join(['%s']*len(columns))+')',row)
        session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        # Replay any binding-only predecessor before the complete recovery map.
        with self.conn.cursor() as cur:
            cur.execute('SELECT source_epoch,upper_checkpoint FROM spine.triage_command_restore_sessions_private WHERE tenant_id=%s AND session_id=%s',(self.tenant,session));source,upper=cur.fetchone()
        manifest=store.freeze_coverage(tenant=self.tenant,source_epoch=str(source),source_checkpoint=0,target_session=session,upper_checkpoint=upper,remaining_ms=5000)
        operations=[r['record']['operation_id'] for r in manifest['records'] if r['kind']=='intention']
        for identity in operations:tc.reconcile_retained_deletion(self.conn,tenant_id=self.tenant,session_id=session,operation_id=identity,retained=store)
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM spine.triage_commands_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,command));self.assertEqual(cur.fetchone()[0],0)
            cur.execute('SELECT count(*) FROM spine.triage_command_access_private WHERE tenant_id=%s',(self.tenant,));self.assertGreater(cur.fetchone()[0],0)
        tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)

class CommandFictionalCadencePostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    card=CommandPostgresTest.card
    call=CommandPostgresTest.call
    prepared=CommandPostgresTest.prepared
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_actual_fictional_cadence_rotates_once_and_retains_old_binding_key(self):
        from datetime import timedelta
        store=self.retained();prepared=self.prepared(self.card());ring=self.service.keyring
        with self.conn.cursor() as cur:
            cur.execute('SELECT clock_timestamp()');future=cur.fetchone()[0]+timedelta(hours=25)
        with mock.patch.object(tc,'_now',return_value=future):
            tc.command_lifecycle_maintenance(self.conn,tenant_id=self.tenant,retained=store,keyring=ring,retention_owner_operator_id=self.operator)
            tc.command_lifecycle_maintenance(self.conn,tenant_id=self.tenant,retained=store,keyring=ring,retention_owner_operator_id=self.operator)
        with self.conn.cursor() as cur:
            cur.execute('SELECT key_id,state FROM spine.triage_command_keys_private WHERE tenant_id=%s ORDER BY state',(self.tenant,));keys=cur.fetchall()
        self.assertEqual(len(keys),2);self.assertIn((tc.TEST_KEY_ID,'lookup'),keys)
        self.assertEqual(sum(state=='current' for _,state in keys),1)

class CommandMidRestoreAuditPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    card=CommandPostgresTest.card
    call=CommandPostgresTest.call
    prepared=CommandPostgresTest.prepared
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_indeterminate_recovery_audit_gets_its_own_durable_new_clock_barrier(self):
        store=self.retained();card=self.card();self.prepared(card)
        session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        self.assertEqual(self.call('recover',{'card_id':card})['outcome'],'indeterminate')
        with self.conn.cursor() as cur:
            cur.execute("SELECT c.clock_id FROM spine.retention_clocks c JOIN spine.triage_command_access_private a USING(tenant_id,clock_id) WHERE c.tenant_id=%s AND a.purpose='result_recovery'",(self.tenant,));clock=str(cur.fetchone()[0])
            cur.execute('SELECT count(*) FROM spine.triage_command_restore_barriers_private WHERE tenant_id=%s AND session_id=%s AND clock_id=%s',(self.tenant,session,clock));self.assertEqual(cur.fetchone()[0],1)
        ready=tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        baseline=store.lookup_baseline(self.tenant,session,ready['version'],remaining_ms=5000)
        self.assertIn(clock,{value['clock_id'] for value in baseline['payload']['closures']})

class CommandLifecycleAccountingPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_ready_restore_accounting_expires_nonrecursively_after_supported_floor_moves(self):
        from datetime import timedelta
        store=self.retained()
        with self.conn.cursor() as cur:cur.execute('SELECT clock_timestamp()');origin=cur.fetchone()[0]-timedelta(days=40)
        with mock.patch.object(tc,'_now',return_value=origin):session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        with mock.patch.object(tc,'_now',return_value=origin+timedelta(days=1)):tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        progress=tc.MaintenanceProgress();tc.CommandMaintenance(store).visit(self.conn,tenant_id=self.tenant,budget=tc.Budget.start(),progress=progress)
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM spine.triage_command_restore_sessions_private WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],0)
            cur.execute('SELECT count(*) FROM spine.triage_command_purge_private WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],0)
        self.assertEqual(progress.committed_accounting_groups,1)
        self.assertEqual(store._db.execute('SELECT count(*) FROM retained_records WHERE tenant=?',(self.tenant,)).fetchone()[0],0)
    def test_closed_safety_accounting_keeps_registered_clock_then_cleans_without_successor(self):
        from datetime import timedelta
        store=self.retained();identity=str(uuid.uuid4())
        with self.conn.cursor() as cur:cur.execute('SELECT clock_timestamp()');origin=cur.fetchone()[0]-timedelta(days=40)
        with mock.patch.object(tc,'_now',return_value=origin):tc.open_command_safety(self.conn,tenant_id=self.tenant,safety_id=identity,cause='hold',retained=store)
        with mock.patch.object(tc,'_now',return_value=origin+timedelta(days=1)):tc.close_command_safety(self.conn,tenant_id=self.tenant,safety_id=identity,retained=store)
        progress=tc.MaintenanceProgress();tc.CommandMaintenance(store).visit(self.conn,tenant_id=self.tenant,budget=tc.Budget.start(),progress=progress)
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM spine.triage_command_safety_private WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],0)
            cur.execute('SELECT count(*) FROM spine.triage_command_purge_private WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],0)
        self.assertEqual(progress.committed_accounting_groups,1)

class CommandRestoreWorkerPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_real_restore_visitor_reaches_ready_through_sanitized_boundary(self):
        store=self.retained()
        session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        result=tc.command_restore_for_worker(self.conn,tenant_id=self.tenant,restore=tc.CommandRestore(store,session_id=session))
        self.assertEqual(result,tc.MaintenanceProgress().report())
        with self.conn.cursor() as cur:
            cur.execute('SELECT mode FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],'ready')

class CommandRestoreBarrierOwnershipPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    card=CommandPostgresTest.card
    call=CommandPostgresTest.call
    prepared=CommandPostgresTest.prepared
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_foreign_pause_cannot_be_excluded_by_corrupt_owned_barrier_projection(self):
        store=self.retained();self.prepared(self.card())
        session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        with self.conn.cursor() as cur:
            cur.execute('SELECT pause_id FROM spine.triage_command_restore_barriers_private WHERE tenant_id=%s AND session_id=%s LIMIT 1',(self.tenant,session));pause=cur.fetchone()[0]
            cur.execute("UPDATE spine.retention_pauses SET cause='discovery' WHERE tenant_id=%s AND pause_id=%s",(self.tenant,pause))
        with self.assertRaises(tc.ServiceUnavailable):tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        with self.conn.cursor() as cur:
            cur.execute('SELECT mode FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],'reconciling')

class CommandReadyAcknowledgementLossPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    card=CommandPostgresTest.card
    call=CommandPostgresTest.call
    prepared=CommandPostgresTest.prepared
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_local_ready_survives_lost_completion_ack_and_exact_retry_does_not_extend_again(self):
        store=self.retained();card=self.card();self.prepared(card)
        session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        with mock.patch.object(store,'complete_restore',side_effect=tc.ServiceUnavailable()):
            with self.assertRaises(tc.ServiceUnavailable):tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        with self.conn.cursor() as cur:
            cur.execute('SELECT mode FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],'ready')
            cur.execute('SELECT clock_id,expires_at FROM spine.retention_clocks WHERE tenant_id=%s ORDER BY clock_id',(self.tenant,));before=cur.fetchall()
        # Local ready plus its exact retained baseline activates that receipt;
        # an external pending record alone never does so.
        self.assertEqual(self.call('recover',{'card_id':card})['outcome'],'indeterminate')
        ready=tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        self.assertTrue(store.lookup_baseline(self.tenant,session,ready['version'],remaining_ms=5000)['established'])
        with self.conn.cursor() as cur:
            cur.execute('SELECT clock_id,expires_at FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=ANY(%s::uuid[]) ORDER BY clock_id',(self.tenant,[v[0] for v in before]));self.assertEqual(cur.fetchall(),before)

class CommandWholeWorkerPrivacyPostgresTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Main's suite law (test_suite_integrity): the class builds its own database.
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    def test_actual_beat_and_log_keep_real_prior_commit_without_raw_driver_sentinels(self):
        from packages.spine import worker
        sentinel='fictional-owner-card-source-digest-sentinel'
        with self.conn.cursor() as cur:cur.execute('CREATE TEMP TABLE tc_worker_commits(value boolean)')
        class FailAfterCommit:
            def visit(inner,conn,*,tenant_id,budget,progress):
                with conn.transaction():
                    with conn.cursor() as cur:cur.execute('INSERT INTO tc_worker_commits VALUES(true)')
                progress.committed_accounting_groups+=1
                with conn.transaction():
                    with conn.cursor() as cur:cur.execute("DO $$ BEGIN RAISE EXCEPTION 'fictional-owner-card-source-digest-sentinel'; END; $$")
        with mock.patch.object(worker,'_stop_requested',return_value=False),self.assertLogs(worker.log,level='INFO') as captured:
            out=worker.beat(self.conn,tenant_id=self.tenant,command_maintenance=FailAfterCommit())
            worker._log_beat(out)
        encoded=json.dumps(out)+''.join(captured.output)
        self.assertNotIn(sentinel,encoded)
        self.assertEqual(out['command_maintenance']['committed_accounting_groups'],1)
        self.assertEqual(out['errors']['command_maintenance'],'command maintenance unavailable')
        self.assertEqual(self.conn.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM tc_worker_commits');self.assertEqual(cur.fetchone()[0],1)
            cur.execute('DROP TABLE tc_worker_commits')
    def test_actual_run_forever_reconnects_after_closed_command_world_without_raw_exception(self):
        from packages.spine import worker
        sentinel='fictional-reconnect-private-sentinel';connections=[];real_connect=worker._connect
        def connect(dsn,tenant):
            conn=real_connect(dsn,tenant);connections.append(conn);return conn
        class CloseOnce:
            calls=0
            def visit(inner,conn,**kwargs):
                inner.calls+=1
                if inner.calls==1:
                    conn.close();raise psycopg.OperationalError(sentinel)
        task=CloseOnce()
        # Only sleep/stop scheduling is adapted. Actual beat, _log_beat,
        # PostgreSQL connections and run_forever's World branch execute.
        with mock.patch.object(worker,'_connect',side_effect=connect),mock.patch.object(worker,'_stop_requested',return_value=False),mock.patch.object(worker,'_sleep_unless_stopped',side_effect=[False,True]),self.assertLogs(worker.log,level='INFO') as captured:
            out=worker.run_forever(db_util.DSN,tenant_id=self.tenant,command_maintenance=task)
        self.assertEqual(len(connections),2);self.assertEqual(task.calls,2)
        self.assertTrue(all(conn.closed for conn in connections))
        self.assertNotIn(sentinel,json.dumps(out)+''.join(captured.output))

class CommandRestoreOverlapPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_reconstructed_accounting_clocks_receive_all_overlapping_closed_global_intervals(self):
        from datetime import timedelta
        store=self.retained();first=str(uuid.uuid4());second=str(uuid.uuid4())
        with self.conn.cursor() as cur:cur.execute('SELECT clock_timestamp()');origin=cur.fetchone()[0]-timedelta(days=40)
        for offset,action,identity in [(0,'open',first),(1,'open',second),(2,'close',first),(3,'close',second)]:
            with mock.patch.object(tc,'_now',return_value=origin+timedelta(days=offset)):
                if action=='open':tc.open_command_safety(self.conn,tenant_id=self.tenant,safety_id=identity,cause='hold',retained=store)
                else:tc.close_command_safety(self.conn,tenant_id=self.tenant,safety_id=identity,retained=store)
        # Narrow fictional pre-safety backup resurrection adapter: the retained
        # SQLite history survives removal of only this tenant's local clock set.
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute('DELETE FROM spine.triage_command_safety_private WHERE tenant_id=%s',(self.tenant,))
                cur.execute('DELETE FROM spine.triage_command_clock_basis_private WHERE tenant_id=%s',(self.tenant,))
                cur.execute('DELETE FROM spine.retention_pauses WHERE tenant_id=%s',(self.tenant,))
                cur.execute('DELETE FROM spine.retention_clocks WHERE tenant_id=%s',(self.tenant,))
        session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        with self.conn.cursor() as cur:
            cur.execute('SELECT c.expires_at FROM spine.triage_command_safety_private s JOIN spine.retention_clocks c ON c.tenant_id=s.tenant_id AND c.clock_id=s.accounting_clock_id WHERE s.tenant_id=%s ORDER BY s.safety_id',(self.tenant,))
            self.assertEqual(cur.fetchall(),[(origin+timedelta(days=33),)]*2)

class CommandAmbiguousReadyCommitPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_real_ready_commit_then_lost_reply_reuses_exact_baseline_and_closure(self):
        store=self.retained();session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        class CommitThenLoseReply:
            def __init__(inner,real):inner.real=real;inner.lost=False
            def __getattr__(inner,name):return getattr(inner.real,name)
            def transaction(inner):
                real=inner.real.transaction()
                class Transaction:
                    def __enter__(self):return real.__enter__()
                    def __exit__(self,*args):
                        result=real.__exit__(*args)
                        if args[0] is None and not inner.lost:
                            inner.lost=True;raise psycopg.OperationalError('fictional COMMIT reply lost')
                        return result
                return Transaction()
        with self.assertRaises(tc.ServiceUnavailable):tc.finalize_command_restore(CommitThenLoseReply(self.conn),tenant_id=self.tenant,session_id=session,retained=store)
        with self.conn.cursor() as cur:
            cur.execute('SELECT state,baseline_version FROM spine.triage_command_restore_sessions_private WHERE tenant_id=%s AND session_id=%s',(self.tenant,session));self.assertEqual(cur.fetchone(),('ready',1))
            cur.execute('SELECT clock_id,expires_at FROM spine.retention_clocks WHERE tenant_id=%s ORDER BY clock_id',(self.tenant,));before=cur.fetchall()
        ready=tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        self.assertEqual(ready['version'],1)
        with self.conn.cursor() as cur:
            cur.execute('SELECT clock_id,expires_at FROM spine.retention_clocks WHERE tenant_id=%s ORDER BY clock_id',(self.tenant,));self.assertEqual(cur.fetchall(),before)

class CommandExactStagingLinkPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    card=CommandPostgresTest.card
    call=CommandPostgresTest.call
    prepared=CommandPostgresTest.prepared
    execute=CommandPostgresTest.execute
    def test_real_returning_link_with_wrong_card_cannot_commit_action_or_receipt(self):
        card=self.card();other=self.card();prepared=self.prepared(card)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tc_wrong_card',%s,false)",(other,))
            cur.execute("CREATE FUNCTION pg_temp.tc_corrupt_staging_card() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.payload ? 'operator_command_id' THEN NEW.card_id=current_setting('app.tc_wrong_card')::uuid; END IF; RETURN NEW; END; $$")
            cur.execute('CREATE TRIGGER tc_wrong_card BEFORE INSERT ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION pg_temp.tc_corrupt_staging_card()')
        try:
            with self.assertRaises(tc.ServiceUnavailable):self.execute(card,prepared['command_id'])
        finally:
            with self.conn.cursor() as cur:cur.execute('DROP TRIGGER tc_wrong_card ON spine.event_staging')
        with self.conn.cursor() as cur:
            cur.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(self.tenant,card));self.assertEqual(cur.fetchone()[0],'triage_review')
            cur.execute("SELECT count(*) FROM spine.triage_command_events_private WHERE tenant_id=%s AND command_id=%s AND event_kind='committed'",(self.tenant,prepared['command_id']));self.assertEqual(cur.fetchone()[0],0)

class CommandSuccessorSessionPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    card=CommandPostgresTest.card
    call=CommandPostgresTest.call
    prepared=CommandPostgresTest.prepared
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_second_restore_keeps_source_ready_receipt_separate_from_current_reconciling_session(self):
        store=self.retained();card=self.card();self.prepared(card)
        first=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=first,retained=store)
        checkpoint=store.checkpoint(self.tenant,remaining_ms=5000)
        second=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=checkpoint,retained=store)
        self.assertNotEqual(first,second)
        self.assertEqual(self.call('recover',{'card_id':card})['outcome'],'indeterminate')
        tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=second,retained=store)

class CommandActualBudgetPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    card=CommandPostgresTest.card
    call=CommandPostgresTest.call
    prepared=CommandPostgresTest.prepared
    def test_more_than_one_batch_preserves_actual_aggregate_cap_and_committed_progress(self):
        from datetime import timedelta
        from packages.spine import worker
        store=self.service.retained;count=tc.SETTINGS['TC-PURGE'][1]+1
        with self.conn.cursor() as cur:cur.execute('SELECT clock_timestamp()');origin=cur.fetchone()[0]-timedelta(hours=25)
        with mock.patch.object(tc,'_now',return_value=origin):
            for _ in range(count):self.prepared(self.card())
        with mock.patch.object(worker,'_stop_requested',return_value=False):
            out=worker.beat(self.conn,tenant_id=self.tenant,command_maintenance=tc.CommandMaintenance(store))
        report=out['command_maintenance']
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM spine.triage_command_binding_private WHERE tenant_id=%s',(self.tenant,));remaining=cur.fetchone()[0]
        moved=count-remaining
        self.assertEqual(report['committed_command_groups'],moved)
        self.assertLessEqual(moved,tc.SETTINGS['TC-PURGE'][1]);self.assertGreater(remaining,0)
        self.assertTrue(report['visit_budget_exhausted'] or moved==tc.SETTINGS['TC-PURGE'][1])
    def test_actual_statement_timeout_rolls_back_to_idle_and_real_worker_mark_still_runs(self):
        from packages.spine import worker
        class Timeout:
            def visit(inner,conn,*,budget,**kwargs):
                with conn.transaction():
                    with conn.cursor() as cur:
                        cur.execute("SELECT set_config('statement_timeout',%s,true)",(str(tc.SETTINGS['TC-DB'][1][1])+'ms',))
                        cur.execute('SELECT pg_sleep(5)')
        with mock.patch.object(worker,'_stop_requested',return_value=False),mock.patch.object(worker,'_mark_beat',wraps=worker._mark_beat) as mark:
            out=worker.beat(self.conn,tenant_id=self.tenant,command_maintenance=Timeout())
        self.assertEqual(out['errors']['command_maintenance'],'command maintenance unavailable')
        self.assertNotIn('statement timeout',json.dumps(out));self.assertEqual(mark.call_count,1)
        self.assertNotIn('last_beat',out['errors'])
        self.assertEqual(self.conn.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)

class CommandSafetyCloseAcknowledgementPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    card=CommandPostgresTest.card
    call=CommandPostgresTest.call
    prepared=CommandPostgresTest.prepared
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_lost_retained_close_ack_then_new_clock_retries_without_backward_pause_or_double_extension(self):
        store=self.retained();safety=str(uuid.uuid4())
        tc.open_command_safety(self.conn,tenant_id=self.tenant,safety_id=safety,cause='hold',retained=store)
        with mock.patch.object(store,'retain_safety_close',side_effect=tc.ServiceUnavailable()):
            with self.assertRaises(tc.ServiceUnavailable):tc.close_command_safety(self.conn,tenant_id=self.tenant,safety_id=safety,retained=store)
        prepared=self.prepared(self.card())
        with self.conn.cursor() as cur:
            cur.execute('SELECT c.expires_at FROM spine.triage_command_binding_private b JOIN spine.retention_clocks c ON c.tenant_id=b.tenant_id AND c.clock_id=b.binding_clock_id WHERE b.tenant_id=%s AND b.command_id=%s',(self.tenant,prepared['command_id']));before=cur.fetchone()[0]
        tc.close_command_safety(self.conn,tenant_id=self.tenant,safety_id=safety,retained=store)
        with self.conn.cursor() as cur:
            cur.execute('SELECT c.expires_at FROM spine.triage_command_binding_private b JOIN spine.retention_clocks c ON c.tenant_id=b.tenant_id AND c.clock_id=b.binding_clock_id WHERE b.tenant_id=%s AND b.command_id=%s',(self.tenant,prepared['command_id']));self.assertEqual(cur.fetchone()[0],before)
            cur.execute('SELECT count(*) FROM spine.retention_pauses WHERE tenant_id=%s AND resumed_at<paused_at',(self.tenant,));self.assertEqual(cur.fetchone()[0],0)
        self.assertEqual(store.safety_snapshot(self.tenant,remaining_ms=5000)['active_safety'],[])

class CommandScopedSafetyAccountingPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    card=CommandPostgresTest.card
    call=CommandPostgresTest.call
    prepared=CommandPostgresTest.prepared
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_scoped_hold_closes_its_accounting_clock_without_resuming_other_pauses(self):
        store=self.retained();prepared=self.prepared(self.card());identity=str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute('SELECT binding_clock_id FROM spine.triage_command_binding_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,prepared['command_id']));clock=str(cur.fetchone()[0])
        tc.open_command_safety(self.conn,tenant_id=self.tenant,safety_id=identity,cause='hold',clock_id=clock,retained=store)
        tc.close_command_safety(self.conn,tenant_id=self.tenant,safety_id=identity,retained=store)
        with self.conn.cursor() as cur:
            cur.execute('SELECT c.state FROM spine.triage_command_safety_private s JOIN spine.retention_clocks c ON c.tenant_id=s.tenant_id AND c.clock_id=s.accounting_clock_id WHERE s.tenant_id=%s AND s.safety_id=%s',(self.tenant,identity));self.assertEqual(cur.fetchone()[0],'running')

class CommandExternalAdmissionDebtPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_external_only_pending_admission_keeps_owned_debt_when_key_cadence_is_configured(self):
        from datetime import timedelta
        store=self.retained()
        with self.conn.cursor() as cur:
            cur.execute('SELECT restore_epoch,clock_timestamp() FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));source,now=cur.fetchone()
        accounting=str(uuid.uuid4());identity=str(uuid.uuid4())
        record={'tenant':self.tenant,'session_id':identity,'source_epoch':str(source),'target_epoch':str(uuid.uuid4()),
            'source_checkpoint':0,'upper_checkpoint':1,'entry_at':(now-timedelta(days=2)).isoformat(),
            'safety_revision':2,'barriers':[{'clock_id':accounting,'pause_id':str(uuid.uuid4())}],'accounting_clock_id':accounting}
        store.register_restore_session(record,remaining_ms=5000)
        result=tc.command_lifecycle_maintenance(self.conn,tenant_id=self.tenant,retained=store,keyring=self.service.keyring,retention_owner_operator_id=self.operator)
        self.assertEqual(result['mode'],'reconciling')
        with self.conn.cursor() as cur:
            cur.execute('SELECT assignment_state,outcome FROM spine.triage_command_debts_private WHERE tenant_id=%s AND subject_id=%s',(self.tenant,identity));self.assertEqual(cur.fetchone(),('assigned','unresolved'))
        self.assertEqual(tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store),identity)

class CommandRecreatedClockRetryPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_held_clock_materialization_reuses_durable_barrier_after_actual_ready_abort(self):
        store=self.retained();safety=str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute('SELECT restore_epoch,clock_timestamp() FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));source,now=cur.fetchone()
        store.retain_safety_open({'tenant':self.tenant,'epoch':str(source),'safety_id':safety,'clock_id':None,'cause':'hold','observed_at':now.isoformat()},remaining_ms=5000)
        session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        with self.conn.cursor() as cur:
            cur.execute("CREATE FUNCTION pg_temp.tc_recreated_abort() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.state='ready' THEN RAISE EXCEPTION 'fictional ready abort'; END IF; RETURN NULL; END; $$")
            cur.execute('CREATE CONSTRAINT TRIGGER tc_recreated_abort AFTER UPDATE ON spine.triage_command_restore_sessions_private DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION pg_temp.tc_recreated_abort()')
        try:
            with self.assertRaises(tc.ServiceUnavailable):tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        finally:
            with self.conn.cursor() as cur:cur.execute('DROP TRIGGER tc_recreated_abort ON spine.triage_command_restore_sessions_private')
        before=store.restore_barriers(self.tenant,session,remaining_ms=5000)
        tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        self.assertEqual(store.restore_barriers(self.tenant,session,remaining_ms=5000),before)
        with self.conn.cursor() as cur:
            cur.execute('SELECT closed_at FROM spine.triage_command_safety_private WHERE tenant_id=%s AND safety_id=%s',(self.tenant,safety));self.assertIsNone(cur.fetchone()[0])

class CommandPendingSafetyRevisionPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    retained=CommandRestoreLifecyclePostgresTest.retained
    def test_external_pending_admission_keeps_identity_after_actual_intervening_hold(self):
        store=self.retained();session=str(uuid.uuid4());accounting=str(uuid.uuid4());safety=str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute('SELECT restore_epoch,safety_revision,clock_timestamp() FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));source,revision,now=cur.fetchone()
        record={'tenant':self.tenant,'session_id':session,'source_epoch':str(source),'target_epoch':str(uuid.uuid4()),
            'source_checkpoint':0,'upper_checkpoint':1,'entry_at':now.isoformat(),'safety_revision':revision+1,
            'barriers':[{'clock_id':accounting,'pause_id':str(uuid.uuid4())}],'accounting_clock_id':accounting}
        store.register_restore_session(record,remaining_ms=5000)
        tc.open_command_safety(self.conn,tenant_id=self.tenant,safety_id=safety,cause='hold',retained=store)
        self.assertEqual(tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store),session)
        tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        with self.conn.cursor() as cur:
            cur.execute('SELECT closed_at FROM spine.triage_command_safety_private WHERE tenant_id=%s AND safety_id=%s',(self.tenant,safety));self.assertIsNone(cur.fetchone()[0])
            cur.execute('SELECT safety_revision,ready_safety_revision FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));current,ready=cur.fetchone()
        self.assertGreater(current,record['safety_revision']);self.assertEqual(current,ready)
    def test_external_only_safety_materialization_advances_ready_revision(self):
        store=self.retained();safety=str(uuid.uuid4())
        session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=store)
        with self.conn.cursor() as cur:
            cur.execute('SELECT restore_epoch,safety_revision,clock_timestamp() FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));epoch,before,now=cur.fetchone()
        store.retain_safety_open({'tenant':self.tenant,'epoch':str(epoch),'safety_id':safety,'clock_id':None,'cause':'discovery','observed_at':now.isoformat()},remaining_ms=5000)
        tc.finalize_command_restore(self.conn,tenant_id=self.tenant,session_id=session,retained=store)
        with self.conn.cursor() as cur:
            cur.execute('SELECT safety_revision,ready_safety_revision FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,));current,ready=cur.fetchone()
        self.assertGreater(current,before);self.assertEqual(current,ready)


class CommandLogicalRecoveryExpiryPostgresTest(unittest.TestCase):
    setUpClass=classmethod(CommandPostgresTest.setUpClass.__func__)
    tearDownClass=classmethod(CommandPostgresTest.tearDownClass.__func__)
    setUp=CommandPostgresTest.setUp
    card=CommandPostgresTest.card
    call=CommandPostgresTest.call
    prepared=CommandPostgresTest.prepared
    execute=CommandPostgresTest.execute
    def observed(self,instant):
        # Deterministic SQL observation only: same authorization statement,
        # actual PostgreSQL rows/predicates, no fake authorization decision.
        literal=psycopg.sql.Literal(instant).as_string(self.conn)+'::timestamptz'
        return mock.patch.object(tc,'_DISCLOSURE',tc._DISCLOSURE.replace('statement_timestamp()',literal))
    def eligible(self,command,instant):
        with self.observed(instant),self.conn.cursor() as cur:
            cur.execute('SELECT 1 FROM spine.triage_commands_private c WHERE '+tc._DISCLOSURE+' AND c.command_id=%s',(self.tenant,self.operator,command))
            return cur.fetchone() is not None
    def clock(self,command):
        with self.conn.cursor() as cur:
            cur.execute('SELECT recover_clock_id,prepare_at FROM spine.triage_commands_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,command));clock,origin=cur.fetchone()
        return str(clock),origin
    def test_overdue_intact_committed_and_unexecuted_maps_withhold_point_discovery_cursor_and_audit_targets(self):
        from datetime import timedelta
        with self.conn.cursor() as cur:cur.execute('SELECT clock_timestamp()');now=cur.fetchone()[0]
        origin=now-timedelta(days=8);card=self.card();other=self.card()
        with self.observed(origin),mock.patch.object(tc,'_now',return_value=origin):
            prepared=self.prepared(card);self.execute(card,prepared['command_id']);pending=self.prepared(other)
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM spine.triage_commands_private WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],2)
            cur.execute('SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s',(self.tenant,));staging=cur.fetchone()[0]
        for target,command in ((card,prepared['command_id']),(other,pending['command_id'])):
            with self.assertRaises(tc.CommandUnavailable):self.call('recover',{'card_id':target,'command_id':command})
            with self.assertRaises(tc.CommandUnavailable):self.call('discover',{'after_command_id':command})
        self.assertEqual(self.call('discover',{}),{'commands':[],'next_command_id':None})
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM spine.triage_command_access_targets_private x JOIN spine.triage_command_access_private a USING(tenant_id,audit_id) WHERE a.tenant_id=%s AND a.observed_at>=%s',(self.tenant,now));self.assertEqual(cur.fetchone()[0],0)
            cur.execute('SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],staging)
            cur.execute('SELECT count(*) FROM spine.triage_commands_private WHERE tenant_id=%s',(self.tenant,));self.assertEqual(cur.fetchone()[0],2)
    def test_pause_union_before_expiry_equality_and_late_hold_never_revives_access(self):
        from datetime import timedelta
        prepared=self.prepared(self.card());clock,origin=self.clock(prepared['command_id'])
        with self.conn.cursor() as cur:
            for start,end,cause in ((6,8,'hold'),(7,9,'discovery')):
                cur.execute('INSERT INTO spine.retention_pauses(tenant_id,pause_id,clock_id,cause,paused_at,resumed_at) VALUES(%s,%s,%s,%s,%s,%s)',(self.tenant,str(uuid.uuid4()),clock,cause,origin+timedelta(days=start),origin+timedelta(days=end)))
            self.service._recompute_clock(cur,self.tenant,clock)
        self.assertTrue(self.eligible(prepared['command_id'],origin+timedelta(days=10,microseconds=-1)))
        self.assertFalse(self.eligible(prepared['command_id'],origin+timedelta(days=10)))
        late=self.prepared(self.card());lateclock,lateorigin=self.clock(late['command_id'])
        before=self.prepared(self.card());beforeclock,beforeorigin=self.clock(before['command_id'])
        with self.conn.cursor() as cur:
            for value,start in ((lateclock,lateorigin+timedelta(days=8)),(beforeclock,beforeorigin+timedelta(days=6))):
                cur.execute("INSERT INTO spine.retention_pauses(tenant_id,pause_id,clock_id,cause,paused_at) VALUES(%s,%s,%s,'hold',%s)",(self.tenant,str(uuid.uuid4()),value,start))
                cur.execute("UPDATE spine.retention_clocks SET state='paused' WHERE tenant_id=%s AND clock_id=%s",(self.tenant,value))
        self.assertFalse(self.eligible(late['command_id'],lateorigin+timedelta(days=30)))
        self.assertTrue(self.eligible(before['command_id'],beforeorigin+timedelta(days=30)))
    def test_committed_ack_shortening_is_a_hard_disclosure_boundary_before_map_purge(self):
        from datetime import timedelta
        card=self.card();prepared=self.prepared(card);clock,origin=self.clock(prepared['command_id'])
        self.execute(card,prepared['command_id']);ack=origin+timedelta(hours=1)
        with self.observed(ack),mock.patch.object(tc,'_now',return_value=ack):self.call('acknowledge',{'card_id':card,'command_id':prepared['command_id']})
        self.assertTrue(self.eligible(prepared['command_id'],ack+timedelta(days=1,microseconds=-1)))
        self.assertFalse(self.eligible(prepared['command_id'],ack+timedelta(days=1)))
        with self.observed(ack+timedelta(days=1)):
            with self.assertRaises(tc.CommandUnavailable):self.call('recover',{'card_id':card,'command_id':prepared['command_id']})
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM spine.triage_commands_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,prepared['command_id']));self.assertEqual(cur.fetchone()[0],1)
    def test_missing_or_mismatched_clock_basis_and_policy_refuse_disclosure(self):
        prepared=self.prepared(self.card());clock,origin=self.clock(prepared['command_id'])
        with self.conn.cursor() as cur:
            cur.execute('DELETE FROM spine.triage_command_clock_basis_private WHERE tenant_id=%s AND clock_id=%s',(self.tenant,clock))
        self.assertFalse(self.eligible(prepared['command_id'],origin))
        other=self.prepared(self.card());clock,origin=self.clock(other['command_id'])
        with self.conn.cursor() as cur:
            cur.execute('UPDATE spine.retention_clocks SET subject_ref=%s WHERE tenant_id=%s AND clock_id=%s',(str(uuid.uuid4()),self.tenant,clock))
        self.assertFalse(self.eligible(other['command_id'],origin))

        badpolicy=self.prepared(self.card());clock,origin=self.clock(badpolicy['command_id'])
        with self.conn.cursor() as cur:
            cur.execute('UPDATE spine.triage_command_clock_basis_private SET policy_revision=3 WHERE tenant_id=%s AND clock_id=%s',(self.tenant,clock))
        self.assertFalse(self.eligible(badpolicy['command_id'],origin))
        badclass=self.prepared(self.card());clock,origin=self.clock(badclass['command_id'])
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.triage_command_clock_basis_private SET data_class='triage_command_binding_private',lifetime_seconds=86400 WHERE tenant_id=%s AND clock_id=%s",(self.tenant,clock))
        self.assertFalse(self.eligible(badclass['command_id'],origin))

        baddeadline=self.prepared(self.card());clock,origin=self.clock(baddeadline['command_id'])
        from datetime import timedelta
        with self.conn.cursor() as cur:
            cur.execute('UPDATE spine.retention_clocks SET expires_at=%s WHERE tenant_id=%s AND clock_id=%s',(origin+timedelta(days=6),self.tenant,clock))
        self.assertFalse(self.eligible(baddeadline['command_id'],origin))
