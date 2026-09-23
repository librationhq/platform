"""Two independently authored composition probes; finite historical fixture only."""
import json,sys,time,unittest
from pathlib import Path
import run_env as env
import probes
HERE=env.HERE;ROOT=env.ROOT
selected=list(unittest.defaultTestLoader.loadTestsFromTestCase(probes.IndependentComposition));assert len(selected)==2
output=HERE/'run01';output.mkdir();hashes=dict(env.hashes)
for path in (Path(__file__),HERE/'probes.py',HERE/'verify_source.py',HERE/'source-check.json'):
    hashes[str(path.relative_to(ROOT))]=env.sha(path)
for module in tuple(sys.modules.values()):
    filename=getattr(module,'__file__',None)
    if filename:
        path=Path(filename).resolve()
        if path.is_relative_to(ROOT) and path.suffix=='.py':hashes[str(path.relative_to(ROOT))]=env.sha(path)
(output/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
(output/'sources.json').write_text(json.dumps({n:{'path':str(p.relative_to(ROOT)),'sha256':env.sha(p)} for n,p in env.sources.items()},indent=2)+'\n')
(output/'migrations.json').write_text(json.dumps([{'path':str(p.relative_to(ROOT)),'sha256':env.sha(p)} for p in env.db_util.MIGRATIONS],indent=2)+'\n')
started=time.monotonic();result=None
try:
    with (output/'tests.txt').open('w') as stream:result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove();absent=not env.present();changes=[n for n,d in hashes.items() if env.sha(ROOT/n)!=d];unbound=[]
    for module in tuple(sys.modules.values()):
        filename=getattr(module,'__file__',None)
        if filename:
            p=Path(filename).resolve()
            if p.is_relative_to(ROOT) and p.suffix=='.py' and str(p.relative_to(ROOT)) not in hashes:unbound.append(str(p.relative_to(ROOT)))
    record={'run':result.testsRun if result else 0,'success':result.wasSuccessful() if result else False,'selected':[t.id() for t in selected],'failures':[(t.id(),d) for t,d in result.failures] if result else [],'errors':[(t.id(),d) for t,d in result.errors] if result else [],'skips':result.skipped if result else [],'seconds':time.monotonic()-started,'inputs_count':len(hashes),'input_changes':changes,'unbound_imports':sorted(set(unbound)),'owned_worker_absent':absent,'cleanup':env.events,'image':env.IMAGE,'python':sys.version,'observations':probes.observations,'scope':'Source selection plus two actual receipt/origin intersections; historical127+fold128+origin131; no full component/role/current migration/P0/API recovery/retention/landing qualification.'}
    (output/'results.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps({n:record[n] for n in ('run','success','seconds','inputs_count','input_changes','unbound_imports','owned_worker_absent')}),flush=True);assert absent and not changes and not unbound
raise SystemExit(0 if result and result.wasSuccessful() else 1)
