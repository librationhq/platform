"""5579 prospective durable installation witnesses. ALL UNRUN.

These use actual PostgreSQL/SQLite adapters when later authorized. Fault hooks
are controlled interruption points, not evidence of physical crash durability.
Independent handles are not a substitute for later separate-process execution.

5647 source successor: explicit coordinated-source negative, actual exclusive
creation seam and both read-only request-admission phases. ALL UNRUN.
"""
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
import sqlite3
import tempfile
import time
import unittest
import uuid
from unittest import mock
import psycopg
from packages.spine.tests import db_util
from packages.spine.tests import test_triage_commands as _command_tests
CLAIMS = _command_tests.CLAIMS
from packages.spine.triage import commands as tc
from packages.spine.triage import command_installation_fixture as installation_fixture
from packages.spine.triage.command_retained_fixture import FictionalRetainedAccounting
from packages.spine.triage.command_installation_fixture import (
    InstallationDeclaration, FictionalCommandInstallation, genesis)


class DurableInstallationPostgresTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Main's suite law (test_suite_integrity): the class builds its own database.
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
    tearDownClass = classmethod(_command_tests.CommandPostgresTest.tearDownClass.__func__)
    card = _command_tests.CommandPostgresTest.card
    call = _command_tests.CommandPostgresTest.call
    prepared = _command_tests.CommandPostgresTest.prepared
    execute = _command_tests.CommandPostgresTest.execute

    def setUp(self):
        self.tenant = str(uuid.uuid4()); self.operator = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,'Installation Example Campus',true)", (self.tenant, 'install-'+self.tenant))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
            cur.execute("INSERT INTO spine.operators(tenant_id,operator_id,handle,display_name,password_hash) VALUES(%s,%s,'fixture-operator','Fictional Operator',crypt('fictional-unused-passphrase',gen_salt('bf')))", (self.tenant,self.operator))
        directory = tempfile.TemporaryDirectory(); self.addCleanup(directory.cleanup)
        self.key_path = Path(directory.name)/'keys.sqlite'
        self.retained_path = Path(directory.name)/'retained.sqlite'
        self.declaration = InstallationDeclaration(
            tenant_id=self.tenant, installation_id=str(uuid.uuid4()),
            retained_store_id=str(uuid.uuid4()), owner_operator_id=self.operator,
            genesis_epoch=str(uuid.uuid4()), purpose=tc.PURPOSE,
            settings_sha256=tc.SETTINGS_RECORD_SHA256,
            initial_key_id=tc.TEST_KEY_ID,
            synthetic_bytes=b'0123456789abcdef0123456789abcdef')

    def install(self):
        installation = genesis(self.conn, declaration=self.declaration,
            key_path=self.key_path, retained_path=self.retained_path)
        self.addCleanup(installation.close)
        self.service = tc.CommandService(installation, retained=installation.retained)
        return installation

    def reopen(self):
        other = FictionalCommandInstallation.open_existing(
            declaration=self.declaration, key_path=self.key_path,
            retained_path=self.retained_path, budget=tc.Budget.start())
        self.addCleanup(other.close)
        return other

    def pg_inventory(self):
        with self.conn.cursor() as cur:
            cur.execute('SELECT inventory_revision,restore_epoch,mode FROM spine.triage_command_retention_control WHERE tenant_id=%s', (self.tenant,))
            control = cur.fetchone()
            cur.execute('SELECT key_id,state,inventory_revision,created_at FROM spine.triage_command_keys_private WHERE tenant_id=%s ORDER BY key_id', (self.tenant,))
            return control, cur.fetchall()

    def future(self):
        with self.conn.cursor() as cur:
            cur.execute('SELECT clock_timestamp()'); return cur.fetchone()[0]+timedelta(hours=25)

    def rotate(self, installation):
        tc.rotate_or_retire_fictional_key(self.conn,tenant_id=self.tenant,
            keyring=installation,retained=installation.retained,
            new_key_id='TEST_ONLY_TRIAGE_BINDING_SECOND',
            synthetic_bytes=b'fedcba9876543210fedcba9876543210')

    def test_explicit_genesis_idempotent_and_open_is_not_admission(self):
        first = self.install(); original = self.pg_inventory()
        again = self.install(); self.assertEqual(self.pg_inventory(), original)
        other = self.reopen()
        with self.assertRaises(tc.ServiceUnavailable):
            other.lease_current(self.tenant,tc.PURPOSE,1,remaining_ms=1000)
        other.reconcile(self.conn, budget=tc.Budget.start())
        with other.lease_current(self.tenant,tc.PURPOSE,1,remaining_ms=1000) as lease:
            self.assertEqual(lease.bytes,self.declaration.synthetic_bytes)
            self.assertNotIn('0123456789abcdef',repr(lease))
        with self.assertRaises(tc.ServiceUnavailable): _ = lease.bytes
        self.assertEqual(first.retained.store_id, again.retained.store_id)

    def test_wrong_declaration_and_non_synthetic_tenant_refuse(self):
        for changes in ({'purpose':'session-signing'}, {'settings_sha256':'0'*64}):
            with self.subTest(changes=changes), self.assertRaises(tc.ServiceUnavailable):
                genesis(self.conn,declaration=replace(self.declaration,**changes),
                    key_path=self.key_path,retained_path=self.retained_path)
        with self.conn.cursor() as cur:
            cur.execute('UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s',(self.tenant,))
        with self.assertRaises(tc.ServiceUnavailable): self.install()
        self.assertFalse(self.key_path.exists()); self.assertFalse(self.retained_path.exists())

    def test_wrong_owner_store_or_tenant_on_reopen_refuses(self):
        self.install()
        for field in ('tenant_id','installation_id','retained_store_id','owner_operator_id'):
            with self.subTest(field=field), self.assertRaises(tc.ServiceUnavailable):
                FictionalCommandInstallation.open_existing(
                    declaration=replace(self.declaration,**{field:str(uuid.uuid4())}),
                    key_path=self.key_path,retained_path=self.retained_path,budget=tc.Budget.start())

    def test_missing_existing_files_never_create(self):
        with self.assertRaises(tc.ServiceUnavailable): self.reopen()
        self.assertFalse(self.key_path.exists()); self.assertFalse(self.retained_path.exists())
        installation=self.install(); installation.close()
        self.retained_path.unlink()
        with self.assertRaises(tc.ServiceUnavailable): self.reopen()
        with self.assertRaises(tc.ServiceUnavailable): self.install()
        self.assertFalse(self.retained_path.exists())

    def test_existing_command_control_is_not_genesis(self):
        # This is the incumbent explicit single-process fixture, not our journal.
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.triage_command_retention_control(tenant_id,restore_epoch,mode,inventory_revision) VALUES(%s,%s,'ready',1)",(self.tenant,self.declaration.genesis_epoch))
        with self.assertRaises(tc.ServiceUnavailable): self.install()
        self.assertFalse(self.key_path.exists())

    def test_independent_owner_requires_reconciliation_after_rotation(self):
        first=self.install(); other=self.reopen(); other.reconcile(self.conn,budget=tc.Budget.start())
        command=self.prepared(self.card())
        with mock.patch.object(tc,'_now',return_value=self.future()): self.rotate(first)
        with self.assertRaises(tc.ServiceUnavailable):
            other.lease_current(self.tenant,tc.PURPOSE,2,remaining_ms=1000)
        other.reconcile(self.conn,budget=tc.Budget.start())
        with other.lease_lookup(self.tenant,tc.PURPOSE,tc.TEST_KEY_ID,2,remaining_ms=1000) as lease:
            self.assertEqual(lease.bytes,self.declaration.synthetic_bytes)
        with other.lease_current(self.tenant,tc.PURPOSE,2,remaining_ms=1000) as lease:
            self.assertEqual(lease.key_id,'TEST_ONLY_TRIAGE_BINDING_SECOND')
        self.assertEqual(sum(row[1]=='current' for row in self.pg_inventory()[1]),1)

    def test_retirement_checks_hidden_expired_binding_rows(self):
        installation=self.install(); card=self.card(); self.prepared(card)
        with mock.patch.object(tc,'_now',return_value=self.future()): self.rotate(installation)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET shield_level='elevated' WHERE tenant_id=%s AND card_id=%s",(self.tenant,card))
            cur.execute("UPDATE spine.retention_clocks SET expires_at=clock_timestamp()-interval '1 day' WHERE tenant_id=%s AND data_class='triage_command_binding_private'",(self.tenant,))
        before=self.pg_inventory()
        with self.assertRaises(tc.ServiceUnavailable):
            tc.rotate_or_retire_fictional_key(self.conn,tenant_id=self.tenant,keyring=installation,
                retained=installation.retained,retire_key_id=tc.TEST_KEY_ID)
        self.assertEqual(self.pg_inventory(),before)

    def test_cadence_and_remaining_budget_refuse_before_new_intent(self):
        installation=self.install(); before=self.pg_inventory()
        with self.assertRaises(tc.ServiceUnavailable): self.rotate(installation)
        with self.assertRaises(tc.ServiceUnavailable):
            installation.reconcile(self.conn,budget=tc.Budget(0))
        self.assertEqual(self.pg_inventory(),before)

    def test_actual_command_and_lifecycle_use_the_durable_capability(self):
        installation=self.install(); card=self.card(); command=self.prepared(card)
        result=self.execute(card,command['command_id']); self.assertEqual(result['outcome'],'committed')
        with mock.patch.object(tc,'_now',return_value=self.future()):
            tc.command_lifecycle_maintenance(self.conn,tenant_id=self.tenant,
                retained=installation.retained,keyring=installation,retention_owner_operator_id=self.operator)
        other=self.reopen(); other.reconcile(self.conn,budget=tc.Budget.start())
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND payload->>'operator_command_id'=%s",(self.tenant,command['command_id']))
            self.assertEqual(cur.fetchone(),(1,))

    def test_each_rotation_interruption_reconciles_same_intent(self):
        # Each subtest owns a fresh installation; no target process is killed here.
        for boundary in ('intent_durable','pg_before_commit','pg_committed','inventory_committed'):
            with self.subTest(boundary=boundary):
                self.setUp(); installation=self.install(); seen=[]
                def stop(label):
                    seen.append(label)
                    if label==boundary: raise RuntimeError('fictional interruption')
                with mock.patch.object(installation,'_checkpoint',side_effect=stop), mock.patch.object(tc,'_now',return_value=self.future()):
                    with self.assertRaises(tc.ServiceUnavailable): self.rotate(installation)
                self.assertIn(boundary,seen)
                other=self.reopen()
                with mock.patch.object(tc,'_now',return_value=self.future()):
                    other.reconcile(self.conn,budget=tc.Budget.start())
                self.assertEqual(self.pg_inventory()[0][0],2)
                self.assertEqual([r[0] for r in self.pg_inventory()[1]],
                    ['TEST_ONLY_TRIAGE_BINDING_SECOND',tc.TEST_KEY_ID])

    def test_genesis_interruption_preserves_same_declaration(self):
        for boundary in ('genesis_intent_durable','retained_baseline','pg_before_commit','pg_committed','inventory_committed'):
            with self.subTest(boundary=boundary):
                self.setUp();seen=[]
                def stop(_self,label):
                    seen.append(label)
                    if label==boundary:raise RuntimeError('fictional genesis interruption')
                with mock.patch.object(FictionalCommandInstallation,'_checkpoint',stop):
                    with self.assertRaises(tc.ServiceUnavailable):self.install()
                self.assertIn(boundary,seen)
                # A one-file partial is deliberately unavailable; it is not reset.
                if self.key_path.exists() != self.retained_path.exists():
                    with self.assertRaises(tc.ServiceUnavailable):self.install()
                else:
                    installation=self.install(); self.assertEqual(self.pg_inventory()[0][0],1)
                    self.assertEqual(installation.declaration,self.declaration)

    def test_real_pg_commit_then_lost_reply_reconciles_without_replacement(self):
        installation=self.install()
        class LostReply:
            def __init__(self,real):self.real=real;self.lost=False
            def __getattr__(self,name):return getattr(self.real,name)
            def transaction(self):
                real=self.real.transaction(); owner=self
                class Transaction:
                    def __enter__(self):return real.__enter__()
                    def __exit__(self,*args):
                        result=real.__exit__(*args)
                        if args[0] is None and not owner.lost:
                            owner.lost=True;raise psycopg.OperationalError('fictional commit reply lost')
                        return result
                return Transaction()
        with mock.patch.object(tc,'_now',return_value=self.future()), self.assertRaises(tc.ServiceUnavailable):
            tc.rotate_or_retire_fictional_key(LostReply(self.conn),tenant_id=self.tenant,
                keyring=installation,retained=installation.retained,
                new_key_id='TEST_ONLY_TRIAGE_BINDING_SECOND',synthetic_bytes=b'fedcba9876543210fedcba9876543210')
        self.assertEqual(self.pg_inventory()[0][0],2)
        other=self.reopen();other.reconcile(self.conn,budget=tc.Budget.start())
        self.assertEqual(self.pg_inventory()[0][0],2)

    def test_older_pg_revision_refuses_ordinary_reconcile_and_mismatched_restore_source(self):
        installation=self.install(); before=self.pg_inventory()
        checkpoint=installation.retained.checkpoint(self.tenant,remaining_ms=5000)
        with mock.patch.object(tc,'_now',return_value=self.future()):self.rotate(installation)
        with self.conn.cursor() as cur:
            cur.execute('SELECT * FROM spine.triage_command_retention_control WHERE tenant_id=%s',(self.tenant,))
            newer=installation._pg(cur,tc._row(cur))
            cur.execute('DELETE FROM spine.triage_command_keys_private WHERE tenant_id=%s',(self.tenant,))
            for key,state,revision,created in before[1]:
                cur.execute('INSERT INTO spine.triage_command_keys_private(tenant_id,purpose,key_id,state,inventory_revision,created_at) VALUES(%s,%s,%s,%s,%s,%s)',(self.tenant,tc.PURPOSE,key,state,revision,created))
            cur.execute('UPDATE spine.triage_command_retention_control SET inventory_revision=1 WHERE tenant_id=%s',(self.tenant,))
        other=self.reopen()
        with self.assertRaises(tc.ServiceUnavailable):other.reconcile(self.conn,budget=tc.Budget.start())
        self.assertEqual(self.pg_inventory(),before)
        journal=self.key_journal();retained_checkpoint=other.retained.checkpoint(self.tenant,remaining_ms=5000)
        real_source=other.restore_source;observed=[]
        def checked_source(cur,control,source_checkpoint,source_inventory,source_ready_receipt,**kwargs):
            self.assertEqual(control['inventory_revision'],1)
            self.assertEqual(source_checkpoint,checkpoint)
            self.assertEqual(source_inventory,newer)
            self.assertEqual(source_inventory['revision'],2)
            self.assertIsNone(source_ready_receipt)
            # Qualify the actual read-only source checker in the same fence:
            # this exact older inventory is known; the deliberately newer one
            # disagrees with restored PostgreSQL and must be refused.
            matching=other._pg(cur,control)
            self.assertIsNone(real_source(cur,control,source_checkpoint,matching,
                tc._control_ready_receipt(control),**kwargs))
            observed.append('matching_inventory_accepted')
            try:return real_source(cur,control,source_checkpoint,source_inventory,
                source_ready_receipt,**kwargs)
            except tc.ServiceUnavailable:
                observed.append('mismatched_inventory_refused');raise
        with mock.patch.object(other,'restore_source',side_effect=checked_source):
            with self.assertRaises(tc.ServiceUnavailable):
                other.admit_restore(self.conn,source_checkpoint=checkpoint,
                    source_inventory=newer,source_ready_receipt=None)
        self.assertEqual(observed,['matching_inventory_accepted','mismatched_inventory_refused'])
        self.assertEqual(self.pg_inventory(),before)
        self.assertEqual(self.key_journal(),journal)
        self.assertEqual(other.retained.checkpoint(self.tenant,remaining_ms=5000),retained_checkpoint)


    def test_contradictory_inventory_refuses_without_selecting_newest(self):
        installed=self.install(); before=self.pg_inventory()
        with sqlite3.connect(self.key_path) as local:
            local.execute("UPDATE inventory SET payload='{}' WHERE singleton=1")
        with self.assertRaises(tc.ServiceUnavailable):
            self.reopen().reconcile(self.conn,budget=tc.Budget.start())
        self.assertEqual(self.pg_inventory(),before)

    def test_wrong_retained_store_file_refuses_without_repair(self):
        installed=self.install(); installed.close()
        with sqlite3.connect(self.retained_path) as local:
            local.execute('UPDATE identity SET store_id=?',(str(uuid.uuid4()),))
        with self.assertRaises(tc.ServiceUnavailable): self.reopen()
        with sqlite3.connect(self.retained_path) as local:
            self.assertNotEqual(local.execute('SELECT store_id FROM identity').fetchone()[0],self.declaration.retained_store_id)

    def test_busy_key_store_uses_remaining_budget_and_keeps_pg_unchanged(self):
        installed=self.install(); before=self.pg_inventory()
        with sqlite3.connect(self.key_path,isolation_level=None) as blocked:
            blocked.execute('BEGIN IMMEDIATE')
            try:
                started=time.monotonic()
                with self.assertRaises(tc.ServiceUnavailable):
                    installed.lease_current(self.tenant,tc.PURPOSE,1,remaining_ms=30)
                self.assertLess(time.monotonic()-started,1.0)
                self.assertEqual(self.pg_inventory(),before)
            finally: blocked.execute('ROLLBACK')

    def test_existing_schema_receipt_mismatch_refuses_genesis_before_files(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT file_sha256 FROM spine.schema_migrations WHERE version='0133'"); prior=cur.fetchone()[0]
            cur.execute("UPDATE spine.schema_migrations SET file_sha256=%s WHERE version='0133'",('0'*64,))
        try:
            with self.assertRaises(tc.ServiceUnavailable): self.install()
            self.assertFalse(self.key_path.exists()); self.assertFalse(self.retained_path.exists())
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.schema_migrations SET file_sha256=%s WHERE version='0133'",(prior,))

    def test_durable_lease_remains_open_during_outer_commit(self):
        installed=self.install(); card=self.card(); command=self.prepared(card); real=self.conn
        body={'card_id':card,'command_id':command['command_id'],'operation':'ratify','claims':CLAIMS}
        seen=[]; original=installed.lease_lookup
        def tracked(*args,**kwargs):
            lease=original(*args,**kwargs); seen.append(lease); return lease
        class CommitObserver:
            autocommit=True
            def __getattr__(self,name):return getattr(real,name)
            @property
            def info(self): return real.info
            def cursor(self,*args,**kwargs): return real.cursor(*args,**kwargs)
            def transaction(self):
                inner=real.transaction()
                class Observed:
                    def __enter__(self): return inner.__enter__()
                    def __exit__(self,*exc):
                        self_outer.assertTrue(seen)
                        self_outer.assertEqual(seen[-1].bytes,installed.declaration.synthetic_bytes)
                        return inner.__exit__(*exc)
                return Observed()
        self_outer=self
        with mock.patch.object(installed,'lease_lookup',side_effect=tracked):
            result=self.service.handle(CommitObserver(),tenant_id=self.tenant,operator_id=self.operator,route='execute',body=body)
        self.assertEqual(result['outcome'],'committed')
        with self.assertRaises(tc.ServiceUnavailable): _=seen[-1].bytes

    def test_actual_shared_pg_fence_blocks_independent_rotation_within_budget(self):
        installed=self.install();other=self.reopen();other.reconcile(self.conn,budget=tc.Budget.start())
        before=self.pg_inventory();future=self.future()
        with psycopg.connect(db_util.DSN,autocommit=True) as contender:
            blocked_conn,refused=self.rotation_fence_observer(contender)
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute('SELECT tenant_id FROM spine.triage_command_retention_control WHERE tenant_id=%s FOR SHARE',(self.tenant,))
                    self.assertIsNotNone(cur.fetchone())
                with mock.patch.object(other,'_schema_owner',wraps=other._schema_owner) as schema:
                    with mock.patch.object(tc,'_now',return_value=future), self.assertRaises(tc.ServiceUnavailable):
                        tc.rotate_or_retire_fictional_key(blocked_conn,tenant_id=self.tenant,
                            keyring=other,retained=other.retained,new_key_id='TEST_ONLY_TRIAGE_BINDING_SECOND',
                            synthetic_bytes=b'fedcba9876543210fedcba9876543210',budget=tc.Budget.start())
                    self.assertEqual(refused,['entered',('lock_refused','55P03')])
                    schema.assert_not_called()
            self.assertEqual(self.pg_inventory(),before)
            other.reconcile(contender,budget=tc.Budget.start())
            success_conn,acquired=self.rotation_fence_observer(contender)
            with mock.patch.object(tc,'_now',return_value=future):
                tc.rotate_or_retire_fictional_key(success_conn,tenant_id=self.tenant,
                    keyring=other,retained=other.retained,new_key_id='TEST_ONLY_TRIAGE_BINDING_SECOND',
                    synthetic_bytes=b'fedcba9876543210fedcba9876543210',budget=tc.Budget.start())
            self.assertEqual(acquired,['entered','acquired','entered','acquired'])
        self.assertEqual(self.pg_inventory()[0][0],2)

    def test_short_remaining_budget_returns_promptly_with_shared_pg_fence(self):
        # Timing witness only; the default-budget arms prove the lock cause.
        self.install();other=self.reopen();other.reconcile(self.conn,budget=tc.Budget.start())
        before=self.pg_inventory();future=self.future()
        with psycopg.connect(db_util.DSN,autocommit=True) as contender:
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute('SELECT tenant_id FROM spine.triage_command_retention_control WHERE tenant_id=%s FOR SHARE',(self.tenant,))
                    self.assertIsNotNone(cur.fetchone())
                started=time.monotonic()
                with mock.patch.object(tc,'_now',return_value=future), self.assertRaises(tc.ServiceUnavailable):
                    tc.rotate_or_retire_fictional_key(contender,tenant_id=self.tenant,
                        keyring=other,retained=other.retained,new_key_id='TEST_ONLY_TRIAGE_BINDING_SECOND',
                        synthetic_bytes=b'fedcba9876543210fedcba9876543210',
                        budget=tc.Budget(time.monotonic()+0.03))
                self.assertLess(time.monotonic()-started,1.0)
            self.assertEqual(self.pg_inventory(),before)
            other.reconcile(contender,budget=tc.Budget.start())
            with mock.patch.object(tc,'_now',return_value=future):
                tc.rotate_or_retire_fictional_key(contender,tenant_id=self.tenant,
                    keyring=other,retained=other.retained,new_key_id='TEST_ONLY_TRIAGE_BINDING_SECOND',
                    synthetic_bytes=b'fedcba9876543210fedcba9876543210')
        self.assertEqual(self.pg_inventory()[0][0],2)

    def test_live_handle_refuses_unlinked_durable_store(self):
        for lost in ('key','retained'):
            with self.subTest(lost=lost):
                self.setUp(); installed=self.install(); before=self.pg_inventory()
                (self.key_path if lost=='key' else self.retained_path).unlink()
                with self.assertRaises(tc.ServiceUnavailable):
                    installed.reconcile(self.conn,budget=tc.Budget.start())
                self.assertEqual(self.pg_inventory(),before)

    def test_prior_staged_command_history_is_not_fresh_genesis(self):
        card=self.card()
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'claim.ratified',jsonb_build_object('operator_command_id',%s::text))",(self.tenant,card,str(uuid.uuid4())))
        with self.assertRaises(tc.ServiceUnavailable):self.install()
        self.assertFalse(self.key_path.exists());self.assertFalse(self.retained_path.exists())

    def test_pending_intent_cannot_cross_existing_restore_admission(self):
        installed=self.install()
        def stop(label):
            if label=='intent_durable':raise RuntimeError('fictional interrupted rotation')
        with mock.patch.object(installed,'_checkpoint',side_effect=stop), mock.patch.object(tc,'_now',return_value=self.future()):
            with self.assertRaises(tc.ServiceUnavailable):self.rotate(installed)
        session=tc.begin_command_restore(self.conn,tenant_id=self.tenant,
            source_checkpoint=0,retained=installed.retained)
        before=self.pg_inventory();other=self.reopen()
        with self.assertRaises(tc.ServiceUnavailable):other.reconcile(self.conn,budget=tc.Budget.start())
        self.assertEqual(self.pg_inventory(),before)
        self.assertEqual(before[0][2],'reconciling')
        self.assertIsInstance(session,str)

    def test_live_schema_unique_guard_loss_refuses_before_genesis_files(self):
        class RollbackFixture(Exception):pass
        try:
            with self.conn.transaction():
                with self.conn.cursor() as cur:cur.execute('DROP INDEX spine.tc_one_current_key')
                probe=FictionalCommandInstallation.__new__(FictionalCommandInstallation)
                probe.declaration=self.declaration
                with self.conn.cursor() as cur:
                    with self.assertRaises(tc.ServiceUnavailable):probe._schema_owner(cur)
                raise RollbackFixture()
        except RollbackFixture:pass
        self.assertFalse(self.key_path.exists());self.assertFalse(self.retained_path.exists())

    def test_resumed_transition_consumes_one_lifecycle_group(self):
        installed=self.install(); self.prepared(self.card())
        def stop(label):
            if label=='intent_durable':raise RuntimeError('fictional interrupted rotation')
        with mock.patch.object(installed,'_checkpoint',side_effect=stop), mock.patch.object(tc,'_now',return_value=self.future()):
            with self.assertRaises(tc.ServiceUnavailable):self.rotate(installed)
        other=self.reopen()
        with mock.patch.object(tc,'_now',return_value=self.future()):
            self.assertEqual(other.reconcile_lifecycle(self.conn,tenant_id=self.tenant,
                retained=other.retained,budget=tc.Budget.start()),1)
            self.assertEqual(other.reconcile_lifecycle(self.conn,tenant_id=self.tenant,
                retained=other.retained,budget=tc.Budget.start()),0)

    def test_external_only_restore_admission_blocks_pending_old_key_intent(self):
        installed=self.install()
        def stop(label):
            if label=='intent_durable':raise RuntimeError('fictional interrupted rotation')
        with mock.patch.object(installed,'_checkpoint',side_effect=stop), mock.patch.object(tc,'_now',return_value=self.future()):
            with self.assertRaises(tc.ServiceUnavailable):self.rotate(installed)
        original=installed.retained.register_restore_session
        def durable_then_lost(*args,**kwargs):
            original(*args,**kwargs)
            raise tc.ServiceUnavailable()
        with mock.patch.object(installed.retained,'register_restore_session',side_effect=durable_then_lost):
            with self.assertRaises(tc.ServiceUnavailable):
                tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=installed.retained)
        before=self.pg_inventory();self.assertEqual(before[0][2],'ready')
        self.assertEqual(len(installed.retained.pending_admissions(self.tenant,remaining_ms=1000)),1)
        other=self.reopen()
        with self.assertRaises(tc.ServiceUnavailable):other.reconcile(self.conn,budget=tc.Budget.start())
        self.assertEqual(self.pg_inventory(),before)

    def test_live_private_table_grant_refuses_schema_admission(self):
        class RollbackFixture(Exception):pass
        try:
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute('GRANT SELECT ON spine.triage_command_keys_private TO spine_console_reader')
                probe=FictionalCommandInstallation.__new__(FictionalCommandInstallation)
                probe.declaration=self.declaration
                with self.conn.cursor() as cur:
                    with self.assertRaises(tc.ServiceUnavailable):probe._schema_owner(cur)
                raise RollbackFixture()
        except RollbackFixture:pass
        self.assertFalse(self.key_path.exists());self.assertFalse(self.retained_path.exists())

    def test_unreferenced_lookup_retirement_reopens_exact_remaining_inventory(self):
        installed=self.install();other=self.reopen();other.reconcile(self.conn,budget=tc.Budget.start())
        with mock.patch.object(tc,'_now',return_value=self.future()):self.rotate(installed)
        tc.rotate_or_retire_fictional_key(self.conn,tenant_id=self.tenant,keyring=installed,
            retained=installed.retained,retire_key_id=tc.TEST_KEY_ID)
        self.assertEqual(self.pg_inventory()[0][0],3)
        self.assertEqual([r[0] for r in self.pg_inventory()[1]],['TEST_ONLY_TRIAGE_BINDING_SECOND'])
        with self.assertRaises(tc.ServiceUnavailable):other.lease_current(self.tenant,tc.PURPOSE,3,remaining_ms=1000)
        other.reconcile(self.conn,budget=tc.Budget.start())
        with self.assertRaises(tc.ServiceUnavailable):other.lease_lookup(self.tenant,tc.PURPOSE,tc.TEST_KEY_ID,3,remaining_ms=1000)
        with other.lease_current(self.tenant,tc.PURPOSE,3,remaining_ms=1000) as lease:
            self.assertEqual(lease.key_id,'TEST_ONLY_TRIAGE_BINDING_SECOND')

    def test_each_retirement_interruption_reconciles_same_intent(self):
        for boundary in ('intent_durable','pg_before_commit','pg_committed','inventory_committed'):
            with self.subTest(boundary=boundary):
                self.setUp();installed=self.install();seen=[]
                with mock.patch.object(tc,'_now',return_value=self.future()):self.rotate(installed)
                def stop(label):
                    seen.append(label)
                    if label==boundary:raise RuntimeError('fictional interrupted retirement')
                with mock.patch.object(installed,'_checkpoint',side_effect=stop):
                    with self.assertRaises(tc.ServiceUnavailable):
                        tc.rotate_or_retire_fictional_key(self.conn,tenant_id=self.tenant,
                            keyring=installed,retained=installed.retained,retire_key_id=tc.TEST_KEY_ID)
                self.assertIn(boundary,seen)
                other=self.reopen();other.reconcile(self.conn,budget=tc.Budget.start())
                self.assertEqual(self.pg_inventory()[0][0],3)
                self.assertEqual([r[0] for r in self.pg_inventory()[1]],['TEST_ONLY_TRIAGE_BINDING_SECOND'])

    def test_third_pg_inventory_is_not_reconciled_by_revision_guess(self):
        installed=self.install()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.triage_command_keys_private SET created_at=created_at-interval '1 second' WHERE tenant_id=%s",(self.tenant,))
        before=self.pg_inventory();other=self.reopen()
        with self.assertRaises(tc.ServiceUnavailable):other.reconcile(self.conn,budget=tc.Budget.start())
        self.assertEqual(self.pg_inventory(),before)

    def test_declaration_rejects_noncanonical_ids_before_setup(self):
        for field in ('tenant_id','installation_id','retained_store_id',
                      'owner_operator_id','genesis_epoch'):
            with self.subTest(field=field), self.assertRaises(tc.ServiceUnavailable):
                genesis(self.conn,declaration=replace(self.declaration,**{
                    field:'AAAAAAAA-AAAA-4AAA-8AAA-AAAAAAAAAAAA'}),
                    key_path=self.key_path,retained_path=self.retained_path)
            self.assertFalse(self.key_path.exists());self.assertFalse(self.retained_path.exists())
            self.assertEqual(self.pg_inventory(),(None,[]))
        with self.assertRaises(tc.ServiceUnavailable):
            genesis(self.conn,declaration=replace(self.declaration,genesis_epoch='invalid'),
                key_path=self.key_path,retained_path=self.retained_path)
        self.assertFalse(self.key_path.exists());self.assertFalse(self.retained_path.exists())
        self.assertEqual(self.pg_inventory(),(None,[]))
        self.install();self.assertEqual(self.pg_inventory()[0][0],1)

    def test_declaration_requires_explicit_distinct_absolute_paths(self):
        for key_path,retained_path in ((Path('keys.sqlite'),self.retained_path),
                (self.key_path,Path('retained.sqlite')),(self.key_path,self.key_path)):
            with self.subTest(key_path=key_path,retained_path=retained_path):
                with mock.patch.object(installation_fixture,'_create_exclusive_store_file',
                        side_effect=AssertionError('invalid declaration acquired a file')) as opened:
                    with self.assertRaises(tc.ServiceUnavailable):
                        genesis(self.conn,declaration=self.declaration,
                            key_path=key_path,retained_path=retained_path)
                    opened.assert_not_called()
                self.assertFalse(self.key_path.exists());self.assertFalse(self.retained_path.exists())
                self.assertEqual(self.pg_inventory(),(None,[]))
        with mock.patch.object(installation_fixture,'_create_exclusive_store_file',
                wraps=installation_fixture._create_exclusive_store_file) as opened:
            self.install();self.assertEqual(self.pg_inventory()[0][0],1)
        self.assertEqual(opened.call_args_list,[mock.call(self.key_path)])
        self.assertTrue(self.key_path.exists());self.assertTrue(self.retained_path.exists())


    def test_durable_key_refusal_does_not_suppress_restore_debt(self):
        for boundary in ('external','external_disabled','local'):
            with self.subTest(boundary=boundary):
                self.setUp();installed=self.install();before=self.pg_inventory()
                with self.conn.cursor() as cur:
                    cur.execute('SELECT clock_timestamp()');now=cur.fetchone()[0]
                if boundary=='local':
                    identity=tc.begin_command_restore(self.conn,tenant_id=self.tenant,
                        source_checkpoint=0,retained=installed.retained)
                else:
                    identity=str(uuid.uuid4());accounting=str(uuid.uuid4())
                    installed.retained.register_restore_session({
                        'tenant':self.tenant,'session_id':identity,
                        'source_epoch':self.declaration.genesis_epoch,
                        'target_epoch':str(uuid.uuid4()),'source_checkpoint':0,
                        'upper_checkpoint':1,'entry_at':now.isoformat(),
                        'safety_revision':2,'accounting_clock_id':accounting,
                        'barriers':[{'clock_id':accounting,'pause_id':str(uuid.uuid4())}]},
                        remaining_ms=5000)
                if boundary=='external_disabled':
                    with self.conn.cursor() as cur:
                        cur.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s',
                            (self.tenant,self.operator))
                with mock.patch.object(tc,'_now',return_value=now+timedelta(days=2)):
                    result=tc.command_lifecycle_maintenance(self.conn,tenant_id=self.tenant,
                        retained=installed.retained,keyring=installed,
                        retention_owner_operator_id=self.operator)
                self.assertEqual(result['mode'],'reconciling')
                self.assertEqual(self.pg_inventory()[1],before[1])
                with self.conn.cursor() as cur:
                    cur.execute('SELECT assignment_state,outcome FROM spine.triage_command_debts_private WHERE tenant_id=%s AND subject_id=%s',
                        (self.tenant,identity))
                    self.assertEqual(cur.fetchone(),('unassigned' if boundary=='external_disabled' else 'assigned','unresolved'))
                with self.assertRaises(tc.ServiceUnavailable):
                    installed.reconcile(self.conn,budget=tc.Budget.start())

    def test_disabled_key_owner_keeps_committed_unassigned_purge_debt(self):
        installed=self.install();self.prepared(self.card());before=self.pg_inventory()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.retention_clocks SET expires_at=clock_timestamp()-interval '2 days' WHERE tenant_id=%s AND data_class='triage_command_binding_private' RETURNING clock_id",(self.tenant,))
            clock=str(cur.fetchone()[0])
            cur.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s',
                (self.tenant,self.operator))
        with self.assertRaises(tc.ServiceUnavailable):
            tc.command_lifecycle_maintenance(self.conn,tenant_id=self.tenant,
                retained=installed.retained,keyring=installed,
                retention_owner_operator_id=self.operator)
        with self.conn.cursor() as cur:
            cur.execute('SELECT assignment_state,outcome FROM spine.triage_command_debts_private WHERE tenant_id=%s AND subject_id=%s',
                (self.tenant,clock))
            self.assertEqual(cur.fetchone(),('unassigned','unresolved'))
        self.assertEqual(self.pg_inventory(),before)

    def key_journal(self):
        with sqlite3.connect(self.key_path) as local:
            return {table:local.execute('SELECT * FROM '+table+' ORDER BY 1').fetchall()
                    for table in ('identity','inventory','transitions')}

    def command_owner(self,owner):
        self.service=tc.CommandService(owner,retained=owner.retained)

    def test_request_admits_reopened_inventory_without_lifecycle_or_key_writes(self):
        self.install();other=self.reopen();self.command_owner(other)
        before=self.key_journal();pg_before=self.pg_inventory();card=self.card()
        with mock.patch.object(other,'_reconcile',side_effect=AssertionError('request reconciled')) as reconcile:
            command=self.prepared(card)
            self.assertEqual(self.execute(card,command['command_id'])['outcome'],'committed')
            reconcile.assert_not_called()
        self.assertEqual(self.key_journal(),before);self.assertEqual(self.pg_inventory(),pg_before)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND payload->>'operator_command_id'=%s",(self.tenant,command['command_id']))
            self.assertEqual(cur.fetchone(),(1,))

    def test_request_refreshes_committed_rotation_and_keeps_old_binding_usable(self):
        worker=self.install();api=self.reopen();self.command_owner(api)
        card=self.card();command=self.prepared(card)
        with mock.patch.object(tc,'_now',return_value=self.future()):self.rotate(worker)
        before=self.key_journal();pg_before=self.pg_inventory()
        with self.assertRaises(tc.ServiceUnavailable):
            api.lease_current(self.tenant,tc.PURPOSE,2,remaining_ms=1000)
        with mock.patch.object(api,'_reconcile',side_effect=AssertionError('request reconciled')):
            self.assertEqual(self.execute(card,command['command_id'])['outcome'],'committed')
            next_command=self.prepared(self.card())
        with self.conn.cursor() as cur:
            cur.execute('SELECT key_id FROM spine.triage_command_binding_private WHERE tenant_id=%s AND command_id=%s',(self.tenant,next_command['command_id']))
            self.assertEqual(cur.fetchone(),('TEST_ONLY_TRIAGE_BINDING_SECOND',))
        self.assertEqual(self.key_journal(),before);self.assertEqual(self.pg_inventory(),pg_before)

    def test_request_refreshes_committed_retirement_without_recreating_old_key(self):
        worker=self.install();api=self.reopen();self.command_owner(api)
        self.assertEqual(self.call('discover',{})['commands'],[])
        with mock.patch.object(tc,'_now',return_value=self.future()):self.rotate(worker)
        tc.rotate_or_retire_fictional_key(self.conn,tenant_id=self.tenant,keyring=worker,
            retained=worker.retained,retire_key_id=tc.TEST_KEY_ID)
        before=self.key_journal();pg_before=self.pg_inventory()
        self.assertEqual(self.prepared(self.card())['outcome'],'prepared')
        with self.assertRaises(tc.ServiceUnavailable):
            api.lease_lookup(self.tenant,tc.PURPOSE,tc.TEST_KEY_ID,3,remaining_ms=1000)
        self.assertEqual(self.key_journal(),before);self.assertEqual(self.pg_inventory(),pg_before)

    def test_request_refuses_pending_old_or_new_without_finishing_transition(self):
        for boundary in ('intent_durable','pg_before_commit','pg_committed'):
            with self.subTest(boundary=boundary):
                self.setUp();worker=self.install();api=self.reopen();self.command_owner(api)
                self.assertEqual(self.call('discover',{})['commands'],[])
                def stop(label):
                    if label==boundary:raise RuntimeError('fictional interrupted rotation')
                with mock.patch.object(worker,'_checkpoint',side_effect=stop), mock.patch.object(tc,'_now',return_value=self.future()):
                    with self.assertRaises(tc.ServiceUnavailable):self.rotate(worker)
                before=self.key_journal();pg_before=self.pg_inventory()
                self.assertEqual(pg_before[0][0],2 if boundary=='pg_committed' else 1)
                with mock.patch.object(api,'_reconcile',side_effect=AssertionError('request reconciled')) as reconcile:
                    with self.assertRaises(tc.ServiceUnavailable):self.call('discover',{})
                    reconcile.assert_not_called()
                self.assertEqual(self.key_journal(),before);self.assertEqual(self.pg_inventory(),pg_before)
                # Only the explicit worker reconciles; then the same API works.
                with mock.patch.object(tc,'_now',return_value=self.future()):worker.reconcile(self.conn)
                self.assertEqual(self.call('discover',{})['commands'],[])

    def test_request_refuses_changed_pg_inventory_without_repair(self):
        self.install();api=self.reopen();self.command_owner(api)
        self.assertEqual(self.call('discover',{})['commands'],[])
        original_inventory=self.pg_inventory();original_key=original_inventory[1][0]
        with self.conn.cursor() as cur:
            cur.execute('SHOW search_path');original_path=cur.fetchone()[0]
        primary_error=None
        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('search_path','spine, public',false)")
                cur.execute("UPDATE spine.triage_command_keys_private SET created_at=created_at-interval '1 second' WHERE tenant_id=%s AND key_id=%s",(self.tenant,original_key[0]))
            before=self.key_journal();pg_before=self.pg_inventory();observed=[]
            original_pg=api._pg
            def observe_comparison(cur,control):
                value=original_pg(cur,control)
                observed.append((api._db.execute('PRAGMA query_only').fetchone(),api._db.in_transaction))
                return value
            with mock.patch.object(api,'_pg',side_effect=observe_comparison):
                with self.assertRaises(tc.ServiceUnavailable):self.call('discover',{})
            self.assertEqual(observed,[((1,),True)])
            self.assertFalse(api._db.in_transaction)
            self.assertEqual(api._db.execute('PRAGMA query_only').fetchone(),(0,))
            self.assertEqual(self.conn.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
            with self.conn.cursor() as cur:
                cur.execute('SHOW search_path');self.assertEqual(cur.fetchone(),('spine, public',))
            self.assertEqual(self.key_journal(),before);self.assertEqual(self.pg_inventory(),pg_before)
            # Explicit fixture correction, never an admission-side repair.
            with self.conn.cursor() as cur:
                cur.execute('UPDATE spine.triage_command_keys_private SET created_at=%s WHERE tenant_id=%s AND key_id=%s',(original_key[3],self.tenant,original_key[0]))
            self.assertEqual(self.pg_inventory(),original_inventory)
            # The same owner and connection must now complete real preparation.
            self.assertEqual(self.prepared(self.card())['outcome'],'prepared')
            self.assertEqual(self.key_journal(),before)
            self.assertEqual(self.pg_inventory(),original_inventory)
            self.assertFalse(api._db.in_transaction)
            self.assertEqual(self.conn.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
        except BaseException as error:
            primary_error=error
            raise
        finally:
            cleanup_errors=[]
            try:
                with self.conn.cursor() as cur:
                    cur.execute('UPDATE spine.triage_command_keys_private SET created_at=%s WHERE tenant_id=%s AND key_id=%s',(original_key[3],self.tenant,original_key[0]))
            except BaseException as error:
                cleanup_errors.append(error)
            try:
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('search_path',%s,false)",(original_path,))
            except BaseException as error:
                cleanup_errors.append(error)
            if cleanup_errors:
                # Keep the original failure and both independent cleanup errors.
                failures=([primary_error] if primary_error is not None else [])+cleanup_errors
                raise BaseExceptionGroup('Installation inventory witness cleanup failed',failures) from None

    def test_request_checks_live_declared_owner_and_schema_after_prior_admission(self):
        self.install();api=self.reopen();self.command_owner(api)
        self.assertEqual(self.call('discover',{})['commands'],[])
        with self.conn.cursor() as cur:
            cur.execute("SELECT file_sha256 FROM spine.schema_migrations WHERE version='0133'");original=cur.fetchone()[0]
        for changed in ('owner','schema'):
            with self.subTest(changed=changed):
                with self.conn.cursor() as cur:
                    if changed=='owner':
                        cur.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s',(self.tenant,self.operator))
                    else:cur.execute("UPDATE spine.schema_migrations SET file_sha256=%s WHERE version='0133'",('0'*64,))
                before=self.key_journal();pg_before=self.pg_inventory()
                try:
                    with self.assertRaises(tc.ServiceUnavailable):self.call('discover',{})
                    self.assertEqual(self.key_journal(),before);self.assertEqual(self.pg_inventory(),pg_before)
                finally:
                    with self.conn.cursor() as cur:
                        if changed=='owner':
                            cur.execute('UPDATE spine.operators SET active=true WHERE tenant_id=%s AND operator_id=%s',(self.tenant,self.operator))
                        else:cur.execute("UPDATE spine.schema_migrations SET file_sha256=%s WHERE version='0133'",(original,))
                self.assertEqual(self.call('discover',{})['commands'],[])

    def test_request_cannot_admit_external_pending_restore(self):
        worker=self.install();api=self.reopen();self.command_owner(api)
        self.assertEqual(self.call('discover',{})['commands'],[])
        original=worker.retained.register_restore_session
        def durable_then_lost(*args,**kwargs):
            original(*args,**kwargs);raise tc.ServiceUnavailable()
        with mock.patch.object(worker.retained,'register_restore_session',side_effect=durable_then_lost):
            with self.assertRaises(tc.ServiceUnavailable):
                tc.begin_command_restore(self.conn,tenant_id=self.tenant,source_checkpoint=0,retained=worker.retained)
        before=self.key_journal();pg_before=self.pg_inventory()
        self.assertEqual(pg_before[0][2],'ready')
        self.assertEqual(len(worker.retained.pending_admissions(self.tenant,remaining_ms=1000)),1)
        with self.assertRaises(tc.ServiceUnavailable):self.call('discover',{})
        self.assertEqual(self.key_journal(),before);self.assertEqual(self.pg_inventory(),pg_before)

    def test_request_admission_preserves_search_path_and_blocks_local_key_writes(self):
        self.install();api=self.reopen();self.command_owner(api);observed=[]
        original_state=api._state;original_discover=self.service._discover
        original_guard=api._guard;phase='inventory_match'
        def checked_guard(control,budget):
            nonlocal phase
            phase='restore_gate'
            try:return original_guard(control,budget)
            finally:phase='inventory_match'
        def checked_state():
            self.assertEqual(api._db.execute('PRAGMA query_only').fetchone(),(1,))
            with self.assertRaises(sqlite3.OperationalError) as refused:
                api._db.execute('UPDATE inventory SET digest=digest')
            self.assertEqual(refused.exception.sqlite_errorcode,sqlite3.SQLITE_READONLY)
            observed.append((phase,'write_refused'))
            return original_state()
        def checked_discover(cur,*args,**kwargs):
            self.assertEqual(observed,[('restore_gate','write_refused'),('inventory_match','write_refused')])
            cur.execute('SHOW search_path');self.assertEqual(cur.fetchone(),('spine, public',))
            return original_discover(cur,*args,**kwargs)
        with self.conn.cursor() as cur:
            cur.execute('SHOW search_path');original_path=cur.fetchone()[0]
            cur.execute("SELECT set_config('search_path','spine, public',false)")
        before=self.key_journal()
        try:
            with mock.patch.object(api,'_state',side_effect=checked_state), \
                 mock.patch.object(api,'_guard',side_effect=checked_guard) as guarded, \
                 mock.patch.object(self.service,'_discover',side_effect=checked_discover):
                self.assertEqual(self.call('discover',{})['commands'],[])
            self.assertEqual(guarded.call_count,1)
            self.assertEqual(observed,[('restore_gate','write_refused'),('inventory_match','write_refused')])
            self.assertEqual(api._db.execute('PRAGMA query_only').fetchone(),(0,))
            self.assertEqual(self.key_journal(),before)
            with self.conn.cursor() as cur:
                cur.execute('SHOW search_path');self.assertEqual(cur.fetchone(),('spine, public',))
        finally:
            with self.conn.cursor() as cur:cur.execute("SELECT set_config('search_path',%s,false)",(original_path,))


    def test_request_admission_uses_same_budget_without_restart(self):
        self.install();api=self.reopen();self.command_owner(api);before=self.key_journal()
        budget=tc.Budget.start();original=api._schema_owner;observed=[]
        def expire(cur):
            self.assertIs(cur.budget,budget);self.assertIs(cur.connection.budget,budget)
            original(cur);observed.append('schema_checked');budget.end=time.monotonic()-1
        with mock.patch.object(tc.Budget,'start',return_value=budget) as started, mock.patch.object(api,'_schema_owner',side_effect=expire):
            with self.assertRaises(tc.ServiceUnavailable):self.call('discover',{})
            self.assertEqual(started.call_count,1)
        self.assertEqual(observed,['schema_checked']);self.assertEqual(self.key_journal(),before)
        self.assertEqual(self.call('discover',{})['commands'],[])

    def test_request_admission_shared_fence_blocks_independent_rotation(self):
        worker=self.install();api=self.reopen();self.command_owner(api);observed=[]
        original=api._pg;future=self.future();before=self.key_journal()
        with psycopg.connect(db_util.DSN,autocommit=True) as contender:
            blocked_conn,refused=self.rotation_fence_observer(contender)
            def compare(cur,control):
                value=original(cur,control)
                with mock.patch.object(worker,'_schema_owner',wraps=worker._schema_owner) as schema:
                    with mock.patch.object(tc,'_now',return_value=future), self.assertRaises(tc.ServiceUnavailable):
                        tc.rotate_or_retire_fictional_key(blocked_conn,tenant_id=self.tenant,
                            keyring=worker,retained=worker.retained,new_key_id='TEST_ONLY_TRIAGE_BINDING_SECOND',
                            synthetic_bytes=b'fedcba9876543210fedcba9876543210',budget=tc.Budget.start())
                    self.assertEqual(refused,['entered',('lock_refused','55P03')])
                    schema.assert_not_called()
                observed.append('exclusive_fence_refused');return value
            with mock.patch.object(api,'_pg',side_effect=compare):
                self.assertEqual(self.call('discover',{})['commands'],[])
            self.assertEqual(observed,['exclusive_fence_refused']);self.assertEqual(self.key_journal(),before)
            worker.reconcile(contender,budget=tc.Budget.start())
            success_conn,acquired=self.rotation_fence_observer(contender)
            with mock.patch.object(tc,'_now',return_value=future):
                tc.rotate_or_retire_fictional_key(success_conn,tenant_id=self.tenant,
                    keyring=worker,retained=worker.retained,new_key_id='TEST_ONLY_TRIAGE_BINDING_SECOND',
                    synthetic_bytes=b'fedcba9876543210fedcba9876543210',budget=tc.Budget.start())
            self.assertEqual(acquired,['entered','acquired','entered','acquired'])
        self.assertEqual(self.pg_inventory()[0][0],2)
        self.assertEqual(self.call('discover',{})['commands'],[])

    def rotation_fence_observer(self,contender):
        """Wrap actual raw execute, observing only this tenant's exact fence."""
        events=[];tenant=self.tenant
        fence='SELECT x.*,t.synthetic FROM spine.triage_command_retention_control x JOIN spine.tenants t USING(tenant_id) WHERE x.tenant_id=%s FOR UPDATE OF x'
        class ObservedCursor:
            def __init__(self,raw):self.raw=raw
            def __getattr__(self,name):return getattr(self.raw,name)
            def __enter__(self):self.raw.__enter__();return self
            def __exit__(self,*args):return self.raw.__exit__(*args)
            def execute(self,statement,params=None):
                if statement!=fence or params!=(tenant,):
                    return self.raw.execute(statement,params)
                events.append('entered')
                try:result=self.raw.execute(statement,params)
                except psycopg.errors.LockNotAvailable as error:
                    events.append(('lock_refused',error.sqlstate));raise
                events.append('acquired');return result
        class ObservedConnection:
            def __getattr__(self,name):return getattr(contender,name)
            def cursor(self,*args,**kwargs):return ObservedCursor(contender.cursor(*args,**kwargs))
        return ObservedConnection(),events
