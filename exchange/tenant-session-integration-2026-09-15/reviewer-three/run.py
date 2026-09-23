"""Five independent controls plus three maintained compatibility witnesses."""
import json
from pathlib import Path
import sys
import time
import unittest

import run_env as env
import probes
from packages.spine.tests import test_session_transactions,test_notice_action_review

selected=list(unittest.defaultTestLoader.loadTestsFromTestCase(probes.IndependentSessions))
selected.extend(test_session_transactions.SessionTransactions(n) for n in [
    'test_a_real_deferred_hold_refusal_keeps_http_mapping_and_rollback',
    'test_directory_reads_follow_two_tenants_on_one_physical_backend'])
selected.append(test_notice_action_review.NoticeActionReview(
    'test_correction_freeze_versions_and_absence_are_bound_but_ordinary_refusal_stay_available'))
out=env.HERE/'pg01';assert not out.exists();out.mkdir()
hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    name=getattr(module,'__file__',None)
    if name:
        p=Path(name).resolve()
        if p.is_relative_to(env.ROOT) and p.suffix=='.py':hashes[str(p.relative_to(env.ROOT))]=env.sha(p)
original=env.PACKET/'originals/packages/spine/api/session.py'
hashes[str(original.relative_to(env.ROOT))]=env.sha(original)
manifest=json.loads((env.PACKET/'source-manifest.json').read_text())
for target,e in manifest['files'].items():
    assert env.sources[target]==env.ROOT/e['candidate_path'],target
    assert env.sha(env.sources[target])==e['candidate_sha256'],target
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
        'seconds':time.monotonic()-start,'independent_observations':probes.observations,
        'maintained_observations':test_session_transactions.observations,
        'input_changes':changed,'worker_absent':absent,'cleanup':env.events,
        'python':sys.version,'image':env.IMAGE,
        'scope':'Historical127 component, actual client pool, no proxy/deployment/full-oracle qualification.'}
    (out/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('methods','seconds','failures','errors','input_changes','worker_absent')},indent=2))
    assert absent and not changed
raise SystemExit(0 if result and result.wasSuccessful() else 1)
