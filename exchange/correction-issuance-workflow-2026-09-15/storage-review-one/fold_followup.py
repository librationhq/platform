"""Independent real-PG checkpoint probes; no public workflow qualification."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
import time
import unittest
from uuid import uuid4

import psycopg
import run_env as env
from packages.spine.notify.correction import stage_correction
from packages.spine.store.fold import fold_staging
from packages.spine.notify import correction_operations as operations
from packages.spine.tests.test_correction_operations import CorrectionOperations

observations={}


class StorageReview(unittest.TestCase):
    setUpClass=classmethod(CorrectionOperations.setUpClass.__func__)
    tearDownClass=classmethod(CorrectionOperations.tearDownClass.__func__)
    setUp=CorrectionOperations.setUp
    connection=CorrectionOperations.connection
    associate=CorrectionOperations.associate
    issue=CorrectionOperations.issue
    outcome=CorrectionOperations.outcome

    def blocked(self,owner,waiter):
        deadline=time.monotonic()+3
        while time.monotonic()<deadline:
            if self.conn.execute('SELECT %s=ANY(pg_blocking_pids(%s))',
                    (owner.info.backend_pid,waiter.info.backend_pid)).fetchone()[0]:
                return
            time.sleep(.01)
        self.fail('The expected real transaction wait did not occur')

    def reuse_during_commit(self,mode):
        staged=stage_correction(self.conn,**self.args)
        original=self.conn.execute('SELECT payload FROM spine.event_staging WHERE staging_id=%s',
                                   (staged.binding.staging_id,)).fetchone()[0]
        changed={**original,'reason':'A different fictional reason introduced during cleanup.'}
        other=stage_correction(self.conn,**{**self.args,'reason':changed['reason']}) if mode=='update' else None
        owner=self.connection(app=False)
        writer=self.connection()
        owner.execute('BEGIN')
        with owner.cursor() as cur:
            operation=str(uuid4())
            self.assertIsNone(operations.lock_operation(cur,tenant_id=self.tenant,operation_id=operation))
            operations.record_operation(cur,tenant_id=self.tenant,operation_id=operation,
                operator_id=self.operator,staged=staged,captured=dict.fromkeys(operations.FIELDS))
        # Raw pending deletion is explicitly allowed by this checkpoint. Keep
        # its deletion and new durable association in one uncommitted txn.
        owner.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(staged.binding.staging_id,))
        def write():
            try:
                if mode=='insert':
                    writer.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) '
                        "VALUES(%s,%s,%s,'correction.issued',%s)",
                        (staged.binding.staging_id,self.tenant,self.card,json.dumps(changed)))
                else:
                    writer.execute('UPDATE spine.event_staging SET staging_id=%s WHERE staging_id=%s',
                        (staged.binding.staging_id,other.binding.staging_id))
                return {'accepted':True}
            except psycopg.Error as exc:
                return {'accepted':False,'sqlstate':exc.sqlstate,'message':str(exc)}
        with ThreadPoolExecutor(max_workers=1) as pool:
            future=pool.submit(write)
            try:
                self.blocked(owner,writer)
            finally:
                owner.execute('COMMIT')
            result=future.result(timeout=6)
        result['outcome_before_fold']=self.outcome(staged)
        result['fold']=fold_staging(self.conn,tenant_id=self.tenant)
        result['outcome']=self.outcome(staged)
        if result['outcome']['status']=='sealed':
            result['sealed_reason']=self.conn.execute("SELECT payload->>'reason' FROM spine.events WHERE event_id=%s",(result['outcome']['event_id'],)).fetchone()[0]
        row=self.conn.execute("SELECT payload->>'reason' FROM spine.event_staging WHERE staging_id=%s",
                              (staged.binding.staging_id,)).fetchone()
        result['current_reason']=row[0] if row else None
        with self.conn.transaction(),self.conn.cursor() as cur:
            retained=operations.lock_operation(cur,tenant_id=self.tenant,operation_id=operation)
        result['retained_original_staging_id']=str(retained['staging_id'])
        observations[mode]=result
        print(json.dumps({mode:result}),flush=True)
        self.assertFalse(result['accepted'],'A write that passed its BEFORE check before commit must not reuse a now-owned deleted source')
        self.assertEqual(result['outcome'],{'status':'unavailable'})

    def test_insert_cannot_reuse_deleted_pending_id_after_commit_wait(self):
        self.reuse_during_commit('insert')

    def test_identity_update_cannot_reuse_deleted_pending_id_after_commit_wait(self):
        self.reuse_during_commit('update')

    def test_operator_deactivation_winning_row_wait_refuses_capture_and_rolls_back(self):
        owner=self.connection(app=False)
        writer=self.connection()
        owner.execute('BEGIN')
        owner.execute('SELECT 1 FROM spine.operators WHERE operator_id=%s FOR UPDATE',(self.operator,))
        operation=str(uuid4())
        staged_holder={}
        def issue():
            try:
                with writer.transaction(),writer.cursor() as cur:
                    operations.lock_operation(cur,tenant_id=self.tenant,operation_id=operation)
                    staged=stage_correction(writer,**self.args)
                    staged_holder['id']=staged.binding.staging_id
                    operations.record_operation(cur,tenant_id=self.tenant,operation_id=operation,
                        operator_id=self.operator,staged=staged,captured=dict.fromkeys(operations.FIELDS))
                return None
            except psycopg.Error as exc:
                return exc.sqlstate
        with ThreadPoolExecutor(max_workers=1) as pool:
            f=pool.submit(issue)
            try:
                self.blocked(owner,writer)
                owner.execute('UPDATE spine.operators SET active=false WHERE operator_id=%s',(self.operator,))
            finally:
                owner.execute('COMMIT')
            self.assertIsNotNone(f.result(timeout=6))
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.correction_issuance_operations WHERE operation_id=%s',(operation,)).fetchone(),(0,))
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE staging_id=%s',(staged_holder['id'],)).fetchone(),(0,))

    def test_foreign_session_cannot_read_or_lock_retained_operation(self):
        operation,staged=self.issue()
        foreign=self.connection()
        other=str(uuid4())
        foreign.execute("SELECT set_config('app.tenant_id',%s,false)",(other,))
        self.assertEqual(foreign.execute('SELECT operation_id FROM spine.correction_issuance_operations WHERE operation_id=%s',(operation,)).fetchall(),[])
        with self.assertRaises(Exception),foreign.transaction(),foreign.cursor() as cur:
            operations.lock_operation(cur,tenant_id=self.tenant,operation_id=operation)
        self.assertEqual(self.outcome(staged),{'status':'pending'})


selected=unittest.TestSuite([StorageReview('test_insert_cannot_reuse_deleted_pending_id_after_commit_wait'),StorageReview('test_identity_update_cannot_reuse_deleted_pending_id_after_commit_wait')])
hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    filename=getattr(module,'__file__',None)
    if filename:
        p=Path(filename).resolve()
        if p.is_relative_to(env.ROOT) and p.suffix=='.py':hashes[str(p.relative_to(env.ROOT))]=env.sha(p)
(env.record/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
(env.record/'historical-aliases.json').write_text(json.dumps(env.resolved,indent=2)+'\n')
start=time.monotonic();result=None
try:
    result=unittest.TextTestRunner(verbosity=2).run(selected)
finally:
    env.remove()
    assert not env.present()
    assert all(env.sha(env.ROOT/n)==h for n,h in hashes.items())
    summary={'run':result.testsRun if result else 0,'success':result.wasSuccessful() if result else False,
             'failures':[(t.id(),msg) for t,msg in result.failures] if result else [],
             'errors':[(t.id(),msg) for t,msg in result.errors] if result else [],
             'observations':observations,'seconds':time.monotonic()-start,
             'input_count':len(hashes),'all_inputs_unchanged':True,'owned_worker_absent':True,
             'cleanup':env.events,'migration_count':len(env.db_util.MIGRATIONS)}
    (env.record/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
raise SystemExit(0 if result and result.wasSuccessful() else 1)
