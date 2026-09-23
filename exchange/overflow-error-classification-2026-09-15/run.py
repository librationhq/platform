"""Finite app-role classification witnesses; no full oracle or broad scanner."""
import json
from pathlib import Path
import sys
import time
import unittest

import run_env as env
from packages.spine.tests import test_overflow_error_classification as own

HERE=Path(__file__).resolve().parent
output=HERE/sys.argv[sys.argv.index('--output')+1]
assert output.parent==HERE and not output.exists()
output.mkdir()
selected=list(unittest.defaultTestLoader.loadTestsFromTestCase(own.OverflowErrorClassification))
hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    filename=getattr(module,'__file__',None)
    if filename:
        path=Path(filename).resolve()
        if path.is_relative_to(env.ROOT) and path.suffix=='.py':
            hashes[str(path.relative_to(env.ROOT))]=env.sha(path)
(output/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
(output/'runtime-sources.json').write_text(json.dumps({k:{'path':str(p.relative_to(env.ROOT)),'sha256':env.sha(p)} for k,p in env.sources.items()},indent=2)+'\n')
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
            'skips':result.skipped if result else [],'selected':[t.id() for t in selected],
            'seconds':time.monotonic()-started,'input_count':len(hashes),'input_changes':changes,
            'owned_worker_absent':absent,'cleanup':env.events,'image':env.IMAGE,'python':sys.version,
            'scope':'Historical127/common61, explicit fixture-only overflow DELETE grant to isolate error classification; not whole-role or migration qualification'}
    (output/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ['run','success','seconds','input_count','input_changes','owned_worker_absent']},indent=2),flush=True)
    assert absent and not changes
raise SystemExit(0 if result and result.wasSuccessful() else 1)
