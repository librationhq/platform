"""Eight focused maintained methods exercising all four successor fixtures."""
import json
from pathlib import Path
import sys
import time
import unittest

import run_env as env
from packages.spine.tests import test_approval_review as approval
from packages.spine.tests import test_notice_action_review as notice
from packages.spine.tests import test_session_transactions as session
from packages.spine.tests import test_tenant_transaction as tenant

selected=[approval.ApprovalReview('test_unchanged_review_seals_the_exact_artifact_and_witnessed_actor')]
selected.append(notice.NoticeActionReview(
    'test_correction_freeze_versions_and_absence_are_bound_but_ordinary_refusal_stay_available'))
selected.extend(session.SessionTransactions(n) for n in [
    'test_review_and_confirmation_do_not_need_a_second_checkout',
    'test_a_real_deferred_hold_refusal_keeps_http_mapping_and_rollback'])
selected.extend(tenant.TenantTransactionTest(n) for n in [
    'test_real_role_is_nonowner_and_rls_is_forced',
    'test_actual_client_pool_reuses_one_backend_without_tenant_residue',
    'test_deferred_commit_failure_cleans_ownership_for_next_durable_unit',
    'test_refused_ambient_owner_does_not_rollback_callers_work'])
out=env.HERE/'pg01';assert not out.exists();out.mkdir()
hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    name=getattr(module,'__file__',None)
    if name:
        p=Path(name).resolve()
        if p.is_relative_to(env.ROOT) and p.suffix=='.py':hashes[str(p.relative_to(env.ROOT))]=env.sha(p)
for target,entry in env.final['files'].items():
    assert env.sources[target]==env.ROOT/entry['candidate_path'],target
    assert env.sha(env.sources[target])==entry['candidate_sha256'],target
(out/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
start=time.monotonic();result=None
try:
    with (out/'tests.txt').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove();absent=not env.present()
    changed=[n for n,d in hashes.items() if env.sha(env.ROOT/n)!=d]
    record={'methods':result.testsRun if result else 0,'selected':[t.id() for t in selected],
        'failures':[(t.id(),e) for t,e in result.failures] if result else [],
        'errors':[(t.id(),e) for t,e in result.errors] if result else [],
        'skipped':[(t.id(),reason) for t,reason in result.skipped] if result else [],
        'seconds':time.monotonic()-start,'session_observations':session.observations,
        'tenant_observations':tenant.OBSERVATIONS,'input_changes':changed,
        'worker_absent':absent,'cleanup':env.events,'worker':env.NAME,'port':env.PORT,
        'label':env.LABEL,'python':sys.version,'image':env.IMAGE,
        'scope':'Focused final v2 fixture integration on historical127. Actual app login and client pool, no proxy/deployment/oracle qualification. Initial independent runtime probes are preserved, not counted as newly executed.'}
    (out/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('methods','seconds','failures','errors','skipped','input_changes','worker_absent')},indent=2))
    assert absent and not changed
raise SystemExit(0 if result and result.wasSuccessful() else 1)
