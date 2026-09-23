import json,sys,time,unittest
from pathlib import Path
import run_env_v2 as env
import probes
record=env.HERE/'pg-02';assert not record.exists();record.mkdir()
hashes=dict(env.hashes)
for module in tuple(sys.modules.values()):
    name=getattr(module,'__file__',None)
    if name:
        p=Path(name).resolve()
        if p.is_relative_to(env.ROOT) and p.suffix=='.py':hashes[str(p.relative_to(env.ROOT))]=env.sha(p)
(record/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
result=None;started=time.monotonic()
try:
    with (record/'pg.txt').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(probes.Isolation))
finally:
    env.remove();absent=not env.present()
    unchanged=all(env.sha(env.ROOT/n)==h for n,h in hashes.items())
    data={'run':result.testsRun if result else 0,'failures':[(t.id(),s) for t,s in result.failures] if result else [],
          'errors':[(t.id(),s) for t,s in result.errors] if result else [],'seconds':time.monotonic()-started,
          'observations':probes.observations,'inputs':len(hashes),'inputs_unchanged':unchanged,
          'container_absent':absent,'events':env.events,'python':sys.version,
          'historical_aliases':'3d62e914820005156ac4139f4bd39b0e67e31367e2348a8a41e3488c3e2dc72f',
          'scope':'Exact historical128 sequence only; not successor migration/P0/full AC qualification'}
    (record/'results.json').write_text(json.dumps(data,indent=2)+'\n');print(json.dumps(data,indent=2))
    assert absent and unchanged
sys.exit(0 if result and result.wasSuccessful() else 1)
