"""Precisely three independent composition methods, one owned local fixture."""
import json,sys,time,unittest
from pathlib import Path
import run_env as env
import probes
from packages.spine.tests import test_dispatch_transactions as candidate
selected=list(unittest.defaultTestLoader.loadTestsFromTestCase(probes.ComposedIdentityDispatch))
output=env.HERE/'run01';output.mkdir()
hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    filename=getattr(module,'__file__',None)
    if filename:
        path=Path(filename).resolve()
        if path.is_relative_to(env.ROOT) and path.suffix=='.py':hashes[str(path.relative_to(env.ROOT))]=env.sha(path)
(output/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
(output/'runtime-sources.json').write_text(json.dumps({n:{'path':str(p.relative_to(env.ROOT)),'sha256':env.sha(p)} for n,p in env.sources.items()},indent=2)+'\n')
started=time.monotonic();result=None
try:
    with (output/'tests.txt').open('w') as stream:result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove();absent=not env.present();changes=[n for n,d in hashes.items() if env.sha(env.ROOT/n)!=d]
    record={'run':result.testsRun if result else 0,'success':result.wasSuccessful() if result else False,'selected':[t.id() for t in selected],'failures':[(t.id(),d) for t,d in result.failures] if result else [],'errors':[(t.id(),d) for t,d in result.errors] if result else [],'skips':result.skipped if result else [],'seconds':time.monotonic()-started,'observations':probes.observations,'pool_observations':candidate.observations,'inputs_count':len(hashes),'input_changes':changes,'owned_worker_absent':absent,'cleanup':env.events,'image':env.IMAGE,'python':sys.version,'scope':'Three independent methods on exact selected61 historical127; source composition interactions only.'}
    (output/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('run','success','seconds','inputs_count','input_changes','owned_worker_absent')}),flush=True)
    assert absent and not changes
raise SystemExit(0 if result and result.wasSuccessful() else 1)
