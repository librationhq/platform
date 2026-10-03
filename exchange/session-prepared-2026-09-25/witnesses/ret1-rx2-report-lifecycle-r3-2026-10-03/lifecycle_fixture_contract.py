"""R3 three-predicate successor; prior R2 controls RW-F1–F6 retained. SOURCE ONLY / UNRUN.

ADDITIONAL EXHAUSTIVE INDEPENDENT QUERY CONTRACT (bodies UNBOUND):
enumerate_members(subject, *, conn=None) returns closed mapping:
 reports: every applicable report ID -> {body,commitment,...retained identity};
 prose: EVERY source-derived stored version ID (including superseded) ->
 {body,commitment,dek_id,clock_id,origin,policy_ref,policy_version,
 source_receipt_id,source_version,source_projection_at,source_deadline};
 keys: EVERY applicable report_content/ai_prose registry ID -> {wrapped,...};
 clock: independently queried receipt_at,authorized_intervals,projection_at,
 intervals_at_projection_revision,projection_revision,bridge_deadline_at_projection,
 retained_source_versions, intentionally_mismatched (fixture negative only);
 history: closed families receipt,commitment,transfer,resolution,retention_event,
 each -> full immutable raw row bytes keyed by exact identity;
 scope: actual retained authorized tenant/card/person/source-lineage scope.
Enumeration derives scope from the retained source act and original receipt,
then joins every applicable report/home and registry member within that scope,
including superseded versions. Never filter using caller-supplied result IDs,
current version alone, LIMIT, two newest homes or nonempty bodies. Independently
compare all three sets with observations; do not treat a subset as exhaustive.
Reports/prose commitments survive erasure; key bytes do not. Snapshot connection
and lock/read isolation must capture one coherent scope/clock view. Query bodies
and concrete table/column mappings remain exact future source-review debt.

policy_binding(selection=campus|exercise) reads independent immutable fixture
artifact bytes, expected public ref/version, FICTIONAL_ONLY scope and SHA256.
Exact refs/versions/artifact bytes are UNBOUND until reviewed installation;
the fixture must pin them independently before calling evaluator. PS110=30days,
PS113=2seconds are expected D. Missing policy has no positive default. Expected
union arithmetic below never supplies the actual result.

act_details(subject, *, act) queries exact subject/version/act/cause/purpose,
verified actor and approvals, keep_id/status, clock_tolling_intervals and original
overdue_duty_id/deadline. Keep must have genuine independent authority, including
non-hold causes; names do not grant it. Lift exposes the same original duty.
transaction(*,kind,subject=None,expected_version=None,erasure_resolution_id=None)
returns actual affected identity, reached producer boundary, exact retained
attempt/terminal/result/staging identities and multiplicities from fresh queries.
post-erasure calls must target supplied subject/version/erasure ID. Exact allowed
per-operation outcomes remain UNBOUND_RESULT_CONTRACT; require a separately
reviewed literal outcome_binding(kind), not an adapter-provided success boolean.
A missing outcome/error mapping raises SetupNotQualified before it can qualify.
Lost-ack reconciliation compares retained exact operation result, including
missing-result UNKNOWN_COMMIT; never replay/delete/advance origin.
Race application-first requires actual row/version/commit observation before the
correction, plus retained application history afterward; winner flags cannot
replace those facts. Authorization, query/serializer and synchronization source
must be reviewed. No new retained product archive is prescribed.

UNBOUND error cases clock_mismatch/foreign_tenant and lifecycle result grammar
remain finite ordinary binding inputs. No union of SQLSTATE classes qualifies
an unknown operation. U4 protected SQL permission/cancel projections are from
accepted final49–59; direct grants require real42501/InsufficientPrivilege.
This source does not invent/observe a future wrapper's class/category.
"""

from __future__ import annotations

ADAPTER_CONTRACT = """Finite fixture transport, SOURCE ONLY / UNRUN.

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

import hashlib
import importlib.util
import os
from pathlib import Path
import unittest
from datetime import datetime, timedelta
import traceback
import json

PREDECESSOR_SHA256 = '03aa583b33c904fde96963a88f443e14b8a21be8a9fcf05b7069fc9a79a693c8'
OBSERVATION = frozenset(('tenant_id','card_id','report_id','source_dek_id',
 'receipt_id','received_staging_id','source_version','policy_ref','policy_version',
 'scope','clock_id','origin','as_of','projection_at','stored_deadline','deadline',
 'running','remaining','intervals','revision','eligibility','hold','source_text',
 'prose','keys','source_commitment','history','responsibility','sealed_event_id',
 'prose_ids','registry_ids','policy_artifact_sha256','policy_scope','scope_act_id',
 'duration','erasure_resolution_id'))

class SetupNotQualified(RuntimeError):
    pass


class CleanupFailure(RuntimeError):
    pass

def drain_registered(delegate, *, class_level=False):
    """Drain exactly one delegated unittest cleanup stack, reporting failures."""
    stack=delegate._class_cleanups if class_level else delegate._cleanups
    failures=[]
    while stack:
        fn,args,kwargs=stack.pop()
        try: fn(*args,**kwargs)
        except BaseException as error: failures.append(type(error).__name__)
    if failures:
        raise CleanupFailure('RET1 owned cleanup failures: '+','.join(failures))

def method_cleanup(delegate):
    # Capture only connections actually returned into our fixture attributes.
    # Drain once, then close any still-open connection missed by partial setup.
    connections=[]
    for name in ('app','owner'):
        conn=getattr(delegate,name,None)
        if conn is not None and all(conn is not x for x in connections):
            connections.append(conn)
    failures=[]
    try: drain_registered(delegate)
    except BaseException as error: failures.append(type(error).__name__)
    for conn in connections:
        try:
            if not conn.closed: conn.close()
        except BaseException as error: failures.append(type(error).__name__)
    if failures:
        raise CleanupFailure('RET1 partial-method cleanup failures: '+','.join(failures))

def union_duration(intervals, origin, instant):
    """Independent expected arithmetic, never the actual evaluator result."""
    spans=[]
    for start,end in intervals:
        stop=instant if end is None else min(end,instant)
        start=max(start,origin)
        if stop>start:spans.append((start,stop))
    spans.sort();total=timedelta();left=right=None
    for start,stop in spans:
        if left is None:left,right=start,stop
        elif start<=right:right=max(right,stop)
        else:total+=right-left;left,right=start,stop
    if left is not None:total+=right-left
    return total

# This witness table is grounded in the accepted U4 final lines49–59 and
# ordinary direct PostgreSQL privilege denial. Unknown lifecycle mappings are
# not filled by the adapter's claimed category; they block setup until an
# independently reviewed literal successor supplies them.
ERROR_BINDINGS={
 'direct_privilege':{'type':'InsufficientPrivilege','sqlstate':'42501',
                     'primary':None,'boundary':'direct_sql'},
 'permission':{'type':'InsufficientPrivilege','sqlstate':'42501',
               'primary':'OV_DATABASE_FAILURE','boundary':'protected_sql'},
 'cancellation':{'type':'QueryCanceled','sqlstate':'57014',
                 'primary':'OV_DATABASE_FAILURE','boundary':'protected_sql'},
 'clock_mismatch':None, 'foreign_tenant':None,
}

def exposed_error_text(error):
    # Inspect actual objects, not adapter-provided sanitized public_error.
    pending=[error];seen=set();parts=[]
    while pending:
        item=pending.pop()
        if id(item) in seen:continue
        seen.add(id(item))
        parts.extend((str(item),repr(item),repr(item.args),
                      repr(getattr(item,'__notes__',())),
                      repr(getattr(item,'__dict__',{}))))
        diag=getattr(item,'diag',None)
        if diag is not None:
            for name in ('message_primary','message_detail','message_hint',
                         'context','internal_query','statement_position',
                         'internal_position','schema_name','table_name',
                         'column_name','datatype_name','constraint_name'):
                parts.append(repr(getattr(diag,name,None)))
        parts.append(repr(getattr(item,'pgresult',None)))
        parts.append(repr(getattr(item,'cursor',None)))
        pending.extend(x for x in (item.__cause__,item.__context__) if x is not None)
    parts.extend(traceback.TracebackException.from_exception(
        error,limit=0,capture_locals=False).format(chain=True))
    return '\n'.join(parts)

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
        cls.addClassCleanup(drain_registered,cls.base,class_level=True)
        cls.base.setUpClass()
        cls.adapter_module=_load('RET1_FIXTURE_SOURCE','RET1_FIXTURE_SHA256')
        if not callable(getattr(cls.adapter_module,'make_fixture',None)):
            raise SetupNotQualified('RET1_READINESS: concrete adapter absent')

    def setUp(self):
        self.db=self.base(methodName='runTest')
        self.addCleanup(method_cleanup,self.db)
        # unittest preserves the original setup error and reports cleanup
        # failures separately; our registered cleanup covers partial setup.
        self.db.setUp()
        self._selections={}
        self._required_authority=set()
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
        members=self.fx.enumerate_members(subject,conn=conn)
        # Query may not accept supplied member IDs or filter current version.
        if set(members)!= {'reports','prose','keys','clock','history','scope'}:
            raise SetupNotQualified('RET1_READINESS: exhaustive query grammar absent')
        self.assertEqual(tuple(sorted(members['prose'])),tuple(sorted(row['prose_ids'])))
        self.assertEqual(tuple(sorted(members['keys'])),tuple(sorted(row['registry_ids'])))
        self.assertEqual(tuple(sorted(members['keys'])),tuple(sorted(k for k,_ in row['keys'])))
        self.assertEqual(tuple(members['prose'][k]['body'] for k in sorted(members['prose'])),row['prose'])
        self.assertIn(row['report_id'],members['reports'])
        self.assertEqual(row['source_text'],members['reports'][row['report_id']]['body'])
        self.assertEqual(members['scope']['tenant_id'],self.db.tenant)
        self.assertIn(row['card_id'],members['scope']['card_ids'])
        self._members=members
        selection=self._selections.get(id(subject),'exercise')
        required=id(subject) in self._required_authority
        if required:
            self.assertIsNotNone(row['policy_ref'])
            self.assertIsNotNone(row['policy_version'])
            self.assertTrue(row['policy_artifact_sha256'])
            self.assertIsNotNone(members['clock'])
            self.assertTrue(row['scope_act_id'])
        if required or row['policy_ref'] is not None:
            expected=self.fx.policy_binding(selection=selection)
            self.assertEqual(set(expected),{'ref','version','scope','artifact_bytes','sha256'})
            self.assertEqual(hashlib.sha256(expected['artifact_bytes']).hexdigest(),expected['sha256'])
            self.assertEqual(expected['scope'],'FICTIONAL_ONLY')
            self.assertEqual((row['policy_ref'],row['policy_version'],row['policy_scope'],
                row['policy_artifact_sha256']),(expected['ref'],expected['version'],
                expected['scope'],expected['sha256']))
            # Expected D comes from PS110/113 selection, NOT evaluator output.
            duration=timedelta(days=30) if selection=='campus' else timedelta(seconds=2)
            self.assertEqual(row['duration'],duration)
            clock=members['clock']
            # For independently qualified positives this branch is mandatory:
            # the assertion above has already rejected an absent real clock.
            if required or clock is not None:
                self.assertEqual(row['origin'],clock['receipt_at'])
                intervals=clock['authorized_intervals']
                toll=union_duration(intervals,clock['receipt_at'],row['as_of'])
                running=row['as_of']-clock['receipt_at']-toll
                self.assertEqual(row['running'],running)
                self.assertEqual(row['remaining'],max(duration-running,timedelta()))
                self.assertEqual(row['deadline'],clock['receipt_at']+duration+toll)
                projected=clock['receipt_at']+duration+union_duration(
                    clock['intervals_at_projection_revision'],clock['receipt_at'],clock['projection_at'])
                self.assertEqual(row['projection_at'],clock['projection_at'])
                if not clock['intentionally_mismatched']:
                    self.assertEqual(row['stored_deadline'],projected)
                    self.assertEqual(clock['bridge_deadline_at_projection'],projected)
                    self.assertEqual(row['revision'],clock['projection_revision'])
                else:self.assertEqual(row['eligibility'],'UNOBSERVABLE')
                for derived in members['prose'].values():
                    self.assertEqual(derived['clock_id'],row['clock_id'])
                    self.assertEqual(derived['origin'],clock['receipt_at'])
                    self.assertEqual((derived['policy_ref'],derived['policy_version']),
                                     (expected['ref'],expected['version']))
                    self.assertEqual(derived['source_receipt_id'],row['receipt_id'])
                    self.assertIn((row['report_id'],derived['source_version']),clock['retained_source_versions'])
                    self.assertEqual(derived['source_deadline'],clock['receipt_at']+duration+
                        union_duration(intervals,clock['receipt_at'],derived['source_projection_at']))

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
        subject=self.birth_subject(policy=policy,scope='authorized',path=path)
        row=self.observation(subject)
        self.assertEqual(row['eligibility'],'ELIGIBLE')
        self.assertTrue(row['source_text']);self.assertTrue(row['source_commitment'])
        self.assertTrue(row['receipt_id']);self.assertTrue(row['received_staging_id'])
        self.assertTrue(row['clock_id']);self.assertEqual(row['source_version'],1)
        self.assertTrue(row['scope_act_id']);self.assertEqual(row['scope'],'SINGLE_SEGMENT')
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
        self.assertTrue(all(v['body'] for v in self._members['reports'].values()))
        self.assertTrue(all(v['body'] for v in self._members['prose'].values()))
        self.assertTrue(all(v['wrapped'] for v in self._members['keys'].values()))
        return subject

    def no_new_prose(self, subject, before):
        after=self.observation(subject)
        self.assertEqual(after['prose'],before['prose'])
        self.assertEqual(after['keys'],before['keys'])
        self.assertEqual(after['source_commitment'],before['source_commitment'])
        return after

    def assert_refusal(self,error,*,binding='direct_privilege',forbidden=()):
        expected=ERROR_BINDINGS[binding]
        if expected is None:
            raise SetupNotQualified('RET1_READINESS: exact error mapping unbound')
        self.assertEqual(type(error).__name__,expected['type'])
        self.assertEqual(getattr(error,'sqlstate',None),expected['sqlstate'])
        if expected['primary'] is not None:
            self.assertEqual(error.diag.message_primary,expected['primary'])
            self.assertIn(error.diag.message_detail,(None,''))
            self.assertIn(error.diag.message_hint,(None,''))
        exposed=exposed_error_text(error)
        for marker in forbidden:self.assertNotIn(marker,exposed)
        if expected['boundary']=='protected_sql':
            # Direct driver SQL boundary may expose projected diagnostics. A
            # neutral Python wrapper, when selected, instead must retain NO
            # raw native cause/context/object; it needs its own exact binding.
            self.assertIsNone(error.__cause__)
            self.assertIsNone(error.__context__)


    def birth_subject(self, *, policy,scope,path):
        subject=self.fx.birth(policy=policy,scope=scope,path=path)
        self._selections[id(subject)]='exercise' if policy=='exercise' else 'campus'
        if policy in ('campus','exercise') and scope=='authorized' and path!='legacy':
            self.require_positive_authority(subject,selection=self._selections[id(subject)])
        return subject

    def complete_snapshot(self,subject):
        self.observation(subject)
        return self._members

    def assert_history_preserved(self,before,after,*,allowed_new):
        self.assertEqual(set(before),set(after))
        self.assertEqual(set(allowed_new),set(before))
        for family,rows in before.items():
            self.assertTrue(set(rows).issubset(after[family]))
            for identity,payload in rows.items():
                self.assertEqual(after[family][identity],payload)
            self.assertEqual(set(after[family])-set(rows),set(allowed_new[family]))

    def assert_whole_clear(self,before,after):
        for family in ('reports','prose','keys'):
            self.assertEqual(set(after[family]),set(before[family]))
        for row in after['reports'].values():self.assertEqual(row['body'],'')
        for row in after['prose'].values():self.assertEqual(row['body'],'')
        for row in after['keys'].values():self.assertEqual(row['wrapped'],b'')
        for family in ('reports','prose'):
            for identity in before[family]:
                self.assertEqual(after[family][identity]['commitment'],before[family][identity]['commitment'])

    def require_positive_authority(self,subject,*,selection):
        # Witness expectation from independently qualified fixture selection.
        # This never grants product authority or accepts a caller approval flag.
        # The fixture's actual policy/scope producer source must first qualify;
        # observation then requires the resulting independently retained facts.
        self._selections[id(subject)]=selection
        self._required_authority.add(id(subject))

# R3 race transport clarification (fixture query/instrument bodies UNBOUND):
# complete_before = independent coherent pre-barrier slice; before = its actual
# source observation. For storage-first only, complete_after_writer_commit is
# a SECOND exhaustive query after acknowledged writer COMMIT and before any
# erase mutation, never reconstructed by adding predicted IDs to complete_before.
# storage_first_window identifies writer_commit_observed_at,
# membership_observed_at, erase_started_at and membership_backend_id; actual
# committed_writer_prose_ids/new_registry_ids/affected_registry_ids derive from
# the real writer row/return lineage, not the after-diff chosen to match.
# writer_appended_fact_ids and erasure_appended_fact_ids bind only actual lawful
# additions from those exact operation identities. Old immutable raw rows stay
# byte-identical. All independent queries use actual tenant/card/person/source
# scope and include superseded versions. Source qualification must prove each
# query/commit barrier; supplied booleans or conveniently selected snapshots are
# never sufficient. Erase-first retains its genuine pre-erasure set.
# Qualified positive race births call require_positive_authority explicitly;
# their expected policy selection cannot be inferred from evaluator presence.
