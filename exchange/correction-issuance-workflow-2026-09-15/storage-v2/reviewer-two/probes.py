"""Independent executor and transaction witnesses, fictional data only."""
from concurrent.futures import ThreadPoolExecutor
import json
import time
import unittest
from unittest import mock
from uuid import uuid4

import psycopg
from packages.spine.tests import test_correction_operations as fixture
from packages.spine.notify.correction import stage_correction
from packages.spine.notify import correction_operations as operations
from packages.spine.store import fold


class IndependentStorage(unittest.TestCase):
    setUpClass = classmethod(fixture.CorrectionOperations.setUpClass.__func__)
    tearDownClass = classmethod(fixture.CorrectionOperations.tearDownClass.__func__)
    setUp = fixture.CorrectionOperations.setUp
    connection = fixture.CorrectionOperations.connection
    associate = fixture.CorrectionOperations.associate
    outcome = fixture.CorrectionOperations.outcome

    def wait_for(self, owner, waiter):
        until = time.monotonic() + 3
        while time.monotonic() < until:
            if self.conn.execute('SELECT %s=ANY(pg_blocking_pids(%s))',
                    (owner.info.backend_pid, waiter.info.backend_pid)).fetchone()[0]:
                return
            time.sleep(.01)
        self.fail('The intended real backend wait was not reached')

    def hold_identity_then_delete(self, staged):
        owner = self.connection(app=False)
        owner.execute('BEGIN')
        operation = self.associate(owner, staged)
        owner.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',
                      (staged.binding.staging_id,))
        return owner, operation

    def test_upsert_after_wait_aborts_earlier_completed_sibling_transaction(self):
        target = stage_correction(self.conn, **self.args)
        payload = self.conn.execute('SELECT payload FROM spine.event_staging WHERE staging_id=%s',
                                   (target.binding.staging_id,)).fetchone()[0]
        owner, original_op = self.hold_identity_then_delete(target)
        writer = self.connection()
        recorded = {}
        payload['reason'] = 'A replacement fictional reason from UPSERT.'

        def attempt():
            try:
                with writer.transaction(), writer.cursor() as cur:
                    op = str(uuid4())
                    operations.lock_operation(cur, tenant_id=self.tenant, operation_id=op)
                    sibling = stage_correction(writer, **self.args)
                    operations.record_operation(cur, tenant_id=self.tenant, operation_id=op,
                        operator_id=self.operator, staged=sibling, captured=dict.fromkeys(operations.FIELDS))
                    recorded.update(operation=op, staging=sibling.binding.staging_id)
                    # Earlier work is real within the caller transaction, not merely a queued fixture.
                    cur.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) '
                        "VALUES(%s,%s,%s,'correction.issued',%s) ON CONFLICT(staging_id) "
                        'DO UPDATE SET payload=EXCLUDED.payload',
                        (target.binding.staging_id, self.tenant, self.card, json.dumps(payload)))
                return None
            except psycopg.Error as exc:
                return exc.sqlstate

        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(attempt)
            try:
                self.wait_for(owner, writer)
            finally:
                owner.execute('COMMIT')
            error = future.result(timeout=6)
        rows = self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE staging_id=%s',
                                 (recorded['staging'],)).fetchone()[0]
        op_rows = self.conn.execute('SELECT count(*) FROM spine.correction_issuance_operations '
                                   'WHERE operation_id=%s', (recorded['operation'],)).fetchone()[0]
        before = self.outcome(target)
        folded = fold.fold_staging(self.conn, tenant_id=self.tenant)
        print(json.dumps({'probe':'upsert', 'sqlstate':error, 'earlier_staging':rows,
            'earlier_operation':op_rows, 'target_before':before, 'fold':folded,
            'target_after':self.outcome(target)}), flush=True)
        self.assertEqual(error, 'P0001')
        self.assertEqual((rows, op_rows), (0, 0))
        self.assertEqual(before, {'status':'unavailable'})
        self.assertEqual(self.outcome(target), before)
        self.assertEqual(folded, {'sealed':0,'quarantined':0})
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.correction_issuance_operations '
                                          'WHERE operation_id=%s', (original_op,)).fetchone()[0], 1)

    def test_merge_identity_destination_after_actual_key_wait(self):
        target = stage_correction(self.conn, **self.args)
        other = stage_correction(self.conn, **{**self.args, 'reason':'A distinct MERGE source.'})
        owner, _ = self.hold_identity_then_delete(target)
        writer = self.connection()
        def attempt():
            try:
                writer.execute('MERGE INTO spine.event_staging AS target USING '
                    '(VALUES(%s::uuid,%s::uuid)) AS src(old_id,new_id) '
                    'ON target.staging_id=src.old_id WHEN MATCHED THEN '
                    'UPDATE SET staging_id=src.new_id',
                    (other.binding.staging_id, target.binding.staging_id))
                return None
            except psycopg.Error as exc:
                return exc.sqlstate
        with ThreadPoolExecutor(max_workers=1) as pool:
            future=pool.submit(attempt)
            try:self.wait_for(owner, writer)
            finally:owner.execute('COMMIT')
            error=future.result(timeout=6)
        result=fold.fold_staging(self.conn, tenant_id=self.tenant)
        print(json.dumps({'probe':'merge','sqlstate':error,'target':self.outcome(target),
                          'other':self.outcome(other),'fold':result}),flush=True)
        self.assertEqual(error, 'P0001')
        self.assertEqual(self.outcome(target), {'status':'unavailable'})
        self.assertEqual(self.outcome(other)['status'], 'sealed')
        self.assertEqual(result, {'sealed':1,'quarantined':0})

    def test_current_handle_after_source_wait_and_foreign_operator_rejected(self):
        staged=stage_correction(self.conn, **self.args)
        owner=self.connection(app=False);writer=self.connection()
        owner.execute('BEGIN')
        owner.execute('SELECT staging_id FROM spine.event_staging WHERE staging_id=%s FOR UPDATE',
                      (staged.binding.staging_id,))
        op=str(uuid4())
        def record():
            try:
                with writer.transaction(),writer.cursor() as cur:
                    operations.lock_operation(cur,tenant_id=self.tenant,operation_id=op)
                    operations.record_operation(cur,tenant_id=self.tenant,operation_id=op,
                        operator_id=self.operator,staged=staged,captured=dict.fromkeys(operations.FIELDS))
                return None
            except psycopg.Error as exc:return exc.sqlstate
        with ThreadPoolExecutor(max_workers=1) as pool:
            future=pool.submit(record)
            try:
                self.wait_for(owner,writer)
                owner.execute("UPDATE spine.operators SET handle='operator.changed' WHERE operator_id=%s",
                              (self.operator,))
            finally:owner.execute('COMMIT')
            error=future.result(timeout=6)
        self.assertEqual(error,'P0001')
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.correction_issuance_operations '
                                          'WHERE operation_id=%s',(op,)).fetchone()[0],0)
        self.assertEqual(self.outcome(staged),{'status':'pending'})
        tenant2=str(uuid4());operator2=str(uuid4())
        owner.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                      "VALUES(%s,%s,'Fictional other campus',true)",(tenant2,'review-other-'+tenant2))
        owner.execute('INSERT INTO spine.operators(tenant_id,operator_id,handle,display_name,password_hash) '
                      "VALUES(%s,%s,'operator.correction','Fictional other operator',crypt('fixture',gen_salt('bf')))",
                      (tenant2,operator2))
        with self.assertRaises(psycopg.Error):self.associate(self.conn,staged,operator=operator2)
        self.assertEqual(self.outcome(staged),{'status':'pending'})
        print(json.dumps({'probe':'postwait_actor','handle_change_refusal':error,
                          'foreign_same_handle_operator':'refused','source':'pending'}),flush=True)

    def test_same_transaction_two_outcomes_and_selective_raw_cleanup(self):
        real=fold._canonical
        def canonical(obj):
            if isinstance(obj,dict) and obj.get('payload',{}).get('reason')=='Fictional poison branch.':
                raise ValueError('Fictional canonicalization rejection')
            return real(obj)
        with self.conn.transaction():
            poison=stage_correction(self.conn,**{**self.args,'reason':'Fictional poison branch.'})
            good=stage_correction(self.conn,**self.args)
            self.associate(self.conn,poison);self.associate(self.conn,good)
            with mock.patch.object(fold,'_canonical',side_effect=canonical):
                folded=fold.fold_staging(self.conn,tenant_id=self.tenant)
            outcomes=[self.outcome(s) for s in (poison,good)]
        self.assertEqual(folded,{'sealed':1,'quarantined':1})
        self.assertEqual([o['status'] for o in outcomes],['quarantined','sealed'])
        owner=self.connection(app=False)
        owner.execute('DELETE FROM spine.event_staging WHERE staging_id=ANY(%s::uuid[])',
                      ([poison.binding.staging_id,good.binding.staging_id],))
        self.assertEqual([self.outcome(s) for s in (poison,good)],outcomes)
        owner.execute("UPDATE spine.staging_quarantine SET staging_row='{}' WHERE quarantine_id=%s",
                      (outcomes[0]['quarantine_id'],))
        self.assertEqual(self.outcome(poison),{'status':'unavailable'})
        self.assertEqual(self.outcome(good),outcomes[1])
        row=self.conn.execute('SELECT payload FROM spine.events WHERE event_id=%s',
                              (outcomes[1]['event_id'],)).fetchone()[0]
        self.assertEqual(row['reason'],self.args['reason'])
        print(json.dumps({'probe':'two_terminal_outcomes','fold':folded,
                          'after_selective_redaction':[self.outcome(s) for s in (poison,good)]}),flush=True)
