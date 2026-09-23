"""One independent successor control, with report and quarantine subcases.

The original nine methods are imported solely for reviewer-owned fixture helpers;
the runner explicitly selects this single new method.
"""
import importlib.util
from pathlib import Path
import sys

import psycopg
from packages.spine.intake import receipt_intake
from packages.spine.tenancy import tenant_transaction

spec = importlib.util.spec_from_file_location('original_reviewer_probe',Path(__file__).resolve().parent.parent/'test_independent.py')
original = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = original
spec.loader.exec_module(original)
OBSERVATIONS = []


class TransferTransaction(original.IndependentIntake):
    def test_savepoint_identity_fence_and_later_cleanup(self):
        for destination in ('report','quarantine'):
            with self.subTest(destination=destination):
                key = str(original.uuid4())
                accepted = self.accept(request_id=key, affirmative_emergency_request=True)
                row = self.source(accepted)
                table, pk = ('reports','report_id') if destination=='report' else ('staging_quarantine','quarantine_id')
                mutate = ("SET content_text=NULL" if destination=='report' else "SET staging_row='{}'::jsonb")
                with self.app() as conn, tenant_transaction(conn,tenant_id=self.tenant):
                    # Destination birth in a released subtransaction must still
                    # be protected through the actual enclosing commit.
                    with conn.transaction():
                        dest_id = self.transfer(conn,row,destination)
                    xid_equal = conn.execute('SELECT intake_transfer_xid=pg_current_xact_id() FROM spine.'+table+
                        ' WHERE tenant_id=%s AND '+pk+'=%s',(self.tenant,dest_id)).fetchone()[0]
                    self.assertTrue(xid_equal)
                    with self.assertRaises(psycopg.errors.CheckViolation):
                        with conn.transaction():
                            conn.execute("UPDATE spine."+table+" SET intake_transfer_xid='0'::xid8 WHERE tenant_id=%s AND "+pk+'=%s',
                                         (self.tenant,dest_id))
                    conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
                    with self.assertRaises(psycopg.errors.CheckViolation):
                        with conn.transaction():
                            conn.execute('UPDATE spine.'+table+' '+mutate+' WHERE tenant_id=%s AND '+pk+'=%s',
                                         (self.tenant,dest_id))
                # A caught subtransaction failure must not undo a valid transfer.
                self.assertIsNone(self.source(accepted))
                self.assertEqual(self.accept(request_id=key,affirmative_emergency_request=True),accepted)
                # Later cleanup remains possible without reviving retry equality.
                with self.app() as conn, tenant_transaction(conn,tenant_id=self.tenant):
                    conn.execute('UPDATE spine.'+table+' '+mutate+' WHERE tenant_id=%s AND '+pk+'=%s',
                                 (self.tenant,dest_id))
                with self.assertRaises(receipt_intake.ReceiptInputUnavailable):
                    self.accept(request_id=key,affirmative_emergency_request=True)
                state = self.owner.execute('SELECT source_kind,comparison_available FROM spine.intake_receipts WHERE tenant_id=%s AND receipt_id=%s',
                                          (self.tenant,accepted.receipt_id)).fetchone()
                self.assertEqual(state,(destination,False))
                work = self.owner.execute('SELECT count(*) FROM spine.emergency_engagements WHERE tenant_id=%s AND receipt_id=%s AND state=%s',
                                         (self.tenant,accepted.receipt_id,'open')).fetchone()[0]
                self.assertEqual(work,1)
                OBSERVATIONS.append({'destination':destination,'savepoint_birth_has_top_level_xid':xid_equal,
                    'xid_tamper_refused':True,'post_flush_raw_update_refused':True,'outer_valid_transfer_committed':True,
                    'later_cleanup_committed':True,'retry_comparison_unavailable':True,'open_engagements':work})
