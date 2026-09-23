"""Nine focused independent recheck methods on exact cumulative successor."""
import ast,json,sys,time,unittest
from pathlib import Path
sys.argv.append('--candidate')
import run_env as env
from packages.spine.tests import test_overflow_error_classification as candidate
import probes
selected=list(unittest.defaultTestLoader.loadTestsFromTestCase(candidate.QuarantineReporterValidation))+list(unittest.defaultTestLoader.loadTestsFromTestCase(probes.IndependentOverflow))
output=env.HERE/'run01';output.mkdir();hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
 filename=getattr(module,'__file__',None)
 if filename:
  p=Path(filename).resolve()
  if p.is_relative_to(env.ROOT) and p.suffix=='.py':hashes[str(p.relative_to(env.ROOT))]=env.sha(p)
(output/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
(output/'runtime-sources.json').write_text(json.dumps({n:{'path':str(p.relative_to(env.ROOT)),'sha256':env.sha(p)} for n,p in env.sources.items()},indent=2)+'\n')
def flatten(suite):
 for t in suite:
  if isinstance(t,unittest.TestSuite):yield from flatten(t)
  else:yield t
collected=[t.id() for t in flatten(unittest.defaultTestLoader.loadTestsFromModule(candidate))]
assert len(collected)==len(set(collected))==10
assert all(n.startswith(candidate.__name__+'.') for n in collected)
(output/'discovery.json').write_text(json.dumps({'ordinary_unique_tests':10,'ids':collected,'scope':'Exact changed ordinary module only; no scanner/gate.'},indent=2)+'\n')
start=time.monotonic();result=None
try:
 with (output/'tests.txt').open('w') as stream:result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
 env.remove();absent=not env.present();changes=[n for n,d in hashes.items() if env.sha(env.ROOT/n)!=d]
 r={'run':result.testsRun if result else 0,'success':result.wasSuccessful() if result else False,'selected':[t.id() for t in selected],'failures':[(t.id(),d) for t,d in result.failures] if result else [],'errors':[(t.id(),d) for t,d in result.errors] if result else [],'skips':result.skipped if result else [],'seconds':time.monotonic()-start,'observations':probes.observations,'inputs_count':len(hashes),'input_changes':changes,'owned_worker_absent':absent,'cleanup':env.events,'image':env.IMAGE,'python':sys.version,'scope':'Exact cumulative3 recheck; original six reviewer probes with only preparation expectation corrected plus successor three ordinary regressions; historical127, hypothetical fixture DELETE grant and legacy HTTP limits persist.'}
 (output/'results.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({n:r[n] for n in ('run','success','seconds','inputs_count','input_changes','owned_worker_absent')}),flush=True);assert absent and not changes
raise SystemExit(0 if result and result.wasSuccessful() else 1)
