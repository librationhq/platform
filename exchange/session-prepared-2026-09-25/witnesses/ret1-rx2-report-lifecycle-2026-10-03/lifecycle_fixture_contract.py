"""Finite fixture transport, SOURCE ONLY / UNRUN.

This is witness observation grammar, NOT a replacement product API/schema.
The concrete adapter is UNBOUND. Its entire source/query/import/role closure
must be independently admitted and frozen before execution. No adapter output
alone proves its provenance. No mock may supply eligibility, clock or commit.

Accepted product calls:
 register_report_source(conn, *, tenant_id, report_id, received_staging_id,
                        receipt_id)
 register_completed_overflow_source(conn, *, tenant_id, overflow_claim,
                                   report_id, receipt_id)
 correct_report_source(conn, *, tenant_id, report_id, expected_source_version,
                       verified_scope_act_id)
 pause_source(... expected_revision, act_id, cause)
 resume_source(... expected_revision, act_id, pause_id)
 place_source_hold(... scope_act_id, two_person_act_id)
 lift_source_hold(... hold_id, two_person_act_id)
 erase_report_slice(conn, *, tenant_id, report_id, expected_source_version,
                    expected_revision, erasure_act_id)
The ellipsis call bindings/control result columns remain UNBOUND; do not infer
positional arguments. Fixture commands below must wrap these real calls and
accepted U4 storage, never implement their decisions.

Adapter factory: make_fixture(case=OverflowFixture instance) -> adapter.
Commands (all keyword-only except observe(subject)):
 birth(policy='campus'|'exercise'|'missing', scope='authorized'|'missing',
       path='immediate'|'protected'|'legacy') -> subject opaque handle
 store(subject, *, marker=str, conn=None) -> None (real U4 writer)
 observe(subject, *, conn=None) -> dict with exactly OBSERVATION keys below
 correction(subject, *, expected_version=int) -> retained real-act operation
 control(subject, *, cause, action='start'|'close', act=None) -> actual act
 erase(subject, *, conn=None) -> actual performer result, not COMMIT itself
 wait(subject, *, boundary='past_projection'|'expired') -> bounded DB polling
 close_all(subject) -> close each actual operative interval via real controls
 retained(subject) -> immutable query-derived full ledger/bridge/stage/key tuple
 negative(subject, *, kind) -> controlled fixture-only missing/foreign fact
 receipt_wait(*, path) -> real two-connection admission barrier receipt record
 transfer_trace(subject) -> retained completed identity/actual-call seam trace
 interrupt(*, boundary, nesting) -> query-derived before/after/exception facts
 race(*, kind, winner) -> actual two-connection rendezvous/known commit record
  kind maps first/second operations respectively to storage/erase, hold/erase,
  pause/expiry, correction/stale-version. winner selects the operation committed
  first; actual backend/lock observations and commit trace must prove ordering.
  Return subject, independent before observation and concrete affected row IDs,
  new_prose_rows, new_prose_in_erased_members (retained member attribution),
  stale_application_disposition, current_bridge_source_version. Never an
  aggregate postcondition-success boolean. All sources remain to be qualified.
 transaction(*, kind) -> actual prepared/abort/unknown-commit/recovery record
 privilege(*, target) -> real valid-runtime direct-write attempt and raw error
 privacy(subject, *, kind) -> actual SQL/driver error and observation
 refusing_member(subject) -> lawful nonzero later-member constructor UNBOUND C27
No command accepts clock state, eligibility, actor approval booleans or results.

Observation values: canonical string IDs; aware database datetimes; timedelta
running/remaining values; tuples of actual prose/keys; closed strings matching
accepted eligibility/hold states. source_text/prose/keys come from independent
SQL under tenant+report/card bounds. keys is tuple[(dek_id,wrapped_dek bytes)].
source_commitment/history are retained raw query facts, never rewritten digests.
intervals is tuple[(start datetime, end datetime|None)] from actual authorized
rows; projection_at/stored_deadline/revision come from retained P/revision.
sealed_event_id is nullable and MUST be proved by actual correspondence, not
folded flag. readiness of the adapter is checked by its separate source door,
not a self-declared approved/REVIEWED attribute.

Every timing, polling, barrier and connection bound other than registered PS113
lifetime is UNBOUND pending ordinary registration. No wall-time shortcut,
backdated receipt, trigger disable, positive bridge fixture write or fake result.
"""
from __future__ import annotations
import hashlib
import importlib.util
import os
from pathlib import Path
import unittest
from datetime import datetime, timedelta

PREDECESSOR_SHA256 = '03aa583b33c904fde96963a88f443e14b8a21be8a9fcf05b7069fc9a79a693c8'
OBSERVATION = frozenset(('tenant_id','card_id','report_id','source_dek_id',
 'receipt_id','received_staging_id','source_version','policy_ref','policy_version',
 'scope','clock_id','origin','as_of','projection_at','stored_deadline','deadline',
 'running','remaining','intervals','revision','eligibility','hold','source_text',
 'prose','keys','source_commitment','history','responsibility','sealed_event_id'))

class SetupNotQualified(RuntimeError):
    pass

def _load(path_key, hash_key, *, expected=None):
    path=os.environ.get(path_key); pin=os.environ.get(hash_key)
    if not path or not pin or len(pin)!=64:
        raise SetupNotQualified('RET1_READINESS: exact fixture source binding absent')
    b=Path(path).read_bytes()
    if hashlib.sha256(b).hexdigest()!=pin or (expected and pin!=expected):
        raise SetupNotQualified('RET1_READINESS: fixture source identity mismatch')
    spec=importlib.util.spec_from_file_location('_ret1_'+path_key, path)
    if spec is None or spec.loader is None:
        raise SetupNotQualified('RET1_READINESS: fixture module unavailable')
    module=importlib.util.module_from_spec(spec)
    # FUTURE authorized runtime only. This file was never imported to author it.
    import sys
    sys.modules[spec.name]=module
    spec.loader.exec_module(module)
    return module

# A future dedicated selector loads only these two new test modules. The
# predecessor is a namespace dependency, never a second discovered test module.
# Its 50 methods are not copied or modified; only the test-free fixture is used.
def fixture_base():
    module=_load('RET1_OV_PREDECESSOR','RET1_OV_PREDECESSOR_SHA256',
                 expected=PREDECESSOR_SHA256)
    return module.OverflowFixture

# Deferred fixture loading avoids import-time DB setup. Missing bindings raise
# an explicit setup error; no skip/xfail or passing fallback is supplied.
class LifecycleCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=fixture_base()
        cls.base.setUpClass()
        cls.addClassCleanup(cls.base.doClassCleanups)
        cls.adapter_module=_load('RET1_FIXTURE_SOURCE','RET1_FIXTURE_SHA256')
        if not callable(getattr(cls.adapter_module,'make_fixture',None)):
            raise SetupNotQualified('RET1_READINESS: concrete adapter absent')

    def setUp(self):
        self.db=self.base(methodName='runTest')
        self.db.setUp()
        self.addCleanup(self.db.doCleanups)
        self.fx=self.adapter_module.make_fixture(case=self.db)
        # Real incumbent fixture asserts authenticated non-owner role and IDLE.
        self.db.assert_runtime_principal(self.db.app)

    def observation(self, subject, *, conn=None):
        row=self.fx.observe(subject,conn=conn)
        if type(row) is not dict or set(row)!=OBSERVATION:
            raise SetupNotQualified('RET1_READINESS: exact observation transport absent')
        for key in ('origin','as_of','projection_at','stored_deadline','deadline'):
            if row[key] is not None and (not isinstance(row[key],datetime) or
                                        row[key].utcoffset() is None):
                raise SetupNotQualified('RET1_READINESS: aware database time required')
        self.assertEqual(row['tenant_id'],self.db.tenant)
        # Independent existing-table observation: an adapter cannot invent words.
        actual=self.db.owner.execute('SELECT card_id,content_text FROM spine.reports '
            'WHERE tenant_id=%s AND report_id=%s',
            (self.db.tenant,row['report_id'])).fetchone()
        self.assertIsNotNone(actual)
        self.assertEqual(str(actual[0]),row['card_id'])
        self.assertEqual(actual[1],row['source_text'])
        for did,wrapped in row['keys']:
            actual_key=self.db.owner.execute('SELECT wrapped_dek FROM spine.dek_registry '
                'WHERE tenant_id=%s AND dek_id=%s',(self.db.tenant,did)).fetchone()
            self.assertIsNotNone(actual_key)
            self.assertEqual(bytes(actual_key[0]),wrapped)
        return row

    def live(self, *, path='immediate', policy='exercise'):
        subject=self.fx.birth(policy=policy,scope='authorized',path=path)
        row=self.observation(subject)
        self.assertEqual(row['eligibility'],'ELIGIBLE')
        self.assertTrue(row['source_text']);self.assertTrue(row['source_commitment'])
        self.assertTrue(row['receipt_id']);self.assertTrue(row['received_staging_id'])
        self.assertTrue(row['clock_id']);self.assertEqual(row['source_version'],1)
        return subject

    def populated(self):
        subject=self.live()
        self.fx.store(subject,marker='Fictional derived access observation A.')
        self.fx.store(subject,marker='Fictional derived access observation B.')
        row=self.observation(subject)
        self.assertGreaterEqual(len(row['prose']),2)
        self.assertTrue(all(row['prose']))
        self.assertGreaterEqual(len(row['keys']),2)
        self.assertTrue(all(wrapped for _,wrapped in row['keys']))
        return subject

    def no_new_prose(self, subject, before):
        after=self.observation(subject)
        self.assertEqual(after['prose'],before['prose'])
        self.assertEqual(after['keys'],before['keys'])
        self.assertEqual(after['source_commitment'],before['source_commitment'])
        return after

    def assert_refusal(self,error):
        # No schema/import/backend/connection error can satisfy the oracle.
        self.assertIn(getattr(error,'sqlstate',None),('42501','23514','P0001'))
        self.assertNotIn('Fictional derived access observation',str(error))
