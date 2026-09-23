"""Nine unchanged existing behavioral methods, no broad scanner/oracle."""
import json
from pathlib import Path
import sys
import time
import unittest

import run_env as env
from packages.spine.tests import test_damper, test_intake, test_intake_interstitial

HERE=Path(__file__).resolve().parent
output=HERE/'compat01';assert not output.exists();output.mkdir()
selected=[test_damper.DamperTest('test_any_undrainable_row_quarantines_door_r3a')]
selected += [test_intake.IntakeSliceTest(name) for name in (
    'test_report_lands_atomically','test_intake_is_one_transaction',
    'test_provenance_seals_with_its_law_shape','test_unverified_report_still_enters',
    'test_content_commitment_is_salted_door_f2')]
selected += [test_intake_interstitial.Interstitial(name) for name in (
    'test_a_closed_breaker_does_NOT_elevate','test_an_open_breaker_ELEVATES_the_safety_line',
    'test_an_UNREADABLE_breaker_ELEVATES_fail_toward_open')]
hashes=dict(env.hashes)
for path in (Path(__file__),Path(test_damper.__file__),Path(test_intake.__file__),
             Path(test_intake_interstitial.__file__)):
    hashes[str(path.relative_to(env.ROOT))]=env.sha(path)
(output/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
started=time.monotonic();result=None
try:
    with (output/'tests.txt').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove();absent=not env.present()
    changes=[p for p,h in hashes.items() if env.sha(env.ROOT/p)!=h]
    record={'run':result.testsRun if result else 0,'success':result.wasSuccessful() if result else False,
            'failures':[(t.id(),msg) for t,msg in result.failures] if result else [],
            'errors':[(t.id(),msg) for t,msg in result.errors] if result else [],
            'selected':[t.id() for t in selected],'seconds':time.monotonic()-started,
            'input_count':len(hashes),'input_changes':changes,'owned_worker_absent':absent,
            'cleanup':env.events,'image':env.IMAGE,'python':sys.version,
            'scope':'Nine unchanged selected behavioral methods on historical127; legacy superuser fixtures, no app-role claim or broad scanner'}
    (output/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ['run','success','seconds','input_count','input_changes','owned_worker_absent']},indent=2),flush=True)
    assert absent and not changes
raise SystemExit(0 if result and result.wasSuccessful() else 1)
