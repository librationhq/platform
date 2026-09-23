"""Owned finite actual-PG run; parent execution selects only caller seam."""
import json
from pathlib import Path
import sys
import time
import unittest
import run_env as env
import probes
classes=[probes.QuarantineSeam]+([] if '--parent' in sys.argv else [probes.TransactionBoundary])
selected=[t for cls in classes for t in unittest.defaultTestLoader.loadTestsFromTestCase(cls)]
out=env.HERE/('parent01' if '--parent' in sys.argv else 'candidate01');assert not out.exists();out.mkdir()
hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
 name=getattr(module,'__file__',None)
 if name:
  p=Path(name).resolve()
  if p.is_relative_to(env.ROOT) and p.suffix=='.py':hashes[str(p.relative_to(env.ROOT))]=env.sha(p)
(out/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
started=time.monotonic();result=None
try:
 with (out/'tests.txt').open('w') as stream:result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
 env.remove();absent=not env.present();changes=[n for n,d in hashes.items() if env.sha(env.ROOT/n)!=d]
 record={'methods':result.testsRun if result else 0,'selected':[t.id() for t in selected],
 'failures':[(t.id(),e) for t,e in result.failures] if result else [],'errors':[(t.id(),e) for t,e in result.errors] if result else [],
 'observations':probes.observations,'seconds':time.monotonic()-started,'input_changes':changes,'worker_absent':absent,
 'cleanup':env.events,'image':env.IMAGE,'label':env.LABEL,'python':sys.version,
 'scope':'Independent historical127 component/caller diagnostic only; fixture-only overflow DELETE grant; no deployment qualification.'}
 (out/'results.json').write_text(json.dumps(record,indent=2)+'\n')
 print(json.dumps({k:record[k] for k in ['methods','seconds','worker_absent','input_changes']},indent=2))
 print('failures',len(record['failures']),'errors',len(record['errors']))
 assert absent and not changes
raise SystemExit(0 if result and result.wasSuccessful() else 1)
