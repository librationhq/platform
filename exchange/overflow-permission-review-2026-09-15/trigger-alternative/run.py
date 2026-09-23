"""Run only the independent disposable trigger-semantics cases."""
import json
from pathlib import Path
import sys
import time
import unittest

import trigger_env as env
import probe

HERE=Path(__file__).resolve().parent
output=HERE/'run01'
assert not output.exists()
output.mkdir()
hashes=dict(env.hashes)
for path in (HERE/'probe.py',HERE/'run.py',HERE/'trigger_env.py'):
    hashes[str(path.relative_to(env.ROOT))]=env.sha(path)
(output/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
selected=list(unittest.defaultTestLoader.loadTestsFromTestCase(probe.TriggerAlternative))
started=time.monotonic();result=None
try:
    with (output/'tests.txt').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove()
    absent=not env.present()
    changes=[p for p,h in hashes.items() if env.sha(env.ROOT/p)!=h]
    record={'run':result.testsRun if result else 0,'success':result.wasSuccessful() if result else False,
            'failures':[(t.id(),msg) for t,msg in result.failures] if result else [],
            'errors':[(t.id(),msg) for t,msg in result.errors] if result else [],
            'seconds':time.monotonic()-started,'observations':probe.OBSERVATIONS,
            'input_count':len(hashes),'input_changes':changes,'owned_worker_absent':absent,
            'cleanup':env.events,'image':env.IMAGE,'python':sys.version,
            'scope':'Historical127 plus hypothetical immediate invoker trigger; no production consume design or privilege qualification'}
    (output/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record,indent=2),flush=True)
    assert absent and not changes
raise SystemExit(0 if result and result.wasSuccessful() else 1)
