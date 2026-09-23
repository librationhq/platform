"""Thirty-six selected tests over the exact finite, frozen successor."""
import json
import os
from pathlib import Path
import shutil
import sys
import time
import unittest
from unittest.mock import patch
import run_env as env

os.environ.pop('SUBJECT_PATH',None)
os.environ.pop('TEST_DSN',None)
with patch.object(env.db_util,'start_db',side_effect=AssertionError('test import started database')) as startup, \
     patch('psycopg.connect',side_effect=AssertionError('test import opened database')) as connect:
    from packages.spine.tests import test_tenant_transaction as foundation
    from packages.spine.tests import test_session_transactions as sessions
    from packages.spine.tests import test_approval_review as approval
    from packages.spine.tests import test_notice_action_review as notice
assert startup.call_count==connect.call_count==0 and not env.owned
modules=[foundation,sessions,approval,notice]
counts={m.__name__:unittest.defaultTestLoader.loadTestsFromModule(m).countTestCases() for m in modules}
assert list(counts.values())==[29,5,15,18],counts
selected=list(unittest.defaultTestLoader.loadTestsFromTestCase(foundation.TenantTransactionTest))
selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(sessions.SessionTransactions))
selected.append(approval.ApprovalReview('test_unchanged_review_seals_the_exact_artifact_and_witnessed_actor'))
selected.append(notice.NoticeActionReview('test_artifact_only_cannot_approve_without_reviewed_reason_and_actor'))
assert len(selected)==36
HERE=Path(__file__).resolve().parent
out=HERE/sys.argv[sys.argv.index('--output')+1]
assert not out.exists();out.mkdir()
hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    filename=getattr(module,'__file__',None)
    if filename:
        path=Path(filename).resolve()
        if path.is_relative_to(env.ROOT) and path.suffix=='.py':hashes[str(path.relative_to(env.ROOT))]=env.sha(path)
(out/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
(out/'runtime-sources.json').write_text(json.dumps({n:{'path':str(p.relative_to(env.ROOT)),'sha256':env.sha(p)} for n,p in env.sources.items()},indent=2)+'\n')
(out/'historical-inputs.json').write_text(json.dumps(env.resolved_inputs,indent=2)+'\n')
for name in ('run.py','run_env.py'):shutil.copyfile(HERE/name,out/name)
started=time.monotonic();result=None
try:
    with (out/'tests.txt').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove()
    changes=[n for n,h in hashes.items() if env.sha(env.ROOT/n)!=h]
    record={'run':result.testsRun if result else 0,'success':result.wasSuccessful() if result else False,
        'failures':[(t.id(),s) for t,s in result.failures] if result else [],
        'errors':[(t.id(),s) for t,s in result.errors] if result else [],
        'skips':result.skipped if result else [],'seconds':time.monotonic()-started,
        'foundation_observations':foundation.OBSERVATIONS,'session_observations':sessions.observations,
        'ordinary_discovery':counts,'no_private_import_environment_required':True,'import_start_or_connect_calls':0,
        'input_count':len(hashes),'input_changes':changes,'owned_worker_absent':not env.present(),'cleanup':env.events,
        'python':sys.version,'image':env.IMAGE,'selected':[t.id() for t in selected]}
    (out/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('run','success','seconds','input_count','input_changes','owned_worker_absent')}),flush=True)
    assert not changes and record['owned_worker_absent']
raise SystemExit(0 if result and result.wasSuccessful() else 1)
