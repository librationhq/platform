"""Finite independent reviewer run, owned worker 4318 / loopback 9819 only."""
import importlib.util
import json
from pathlib import Path
import sys
import time
import unittest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parents[1]
MANIFEST = ROOT/'exchange/r3-intake-engagement-2026-09-15/iterations/iteration-06/source-manifest.json'
EXPECTED = 'f0ea3464fa33b7935ab899a033a393de94ecb9de34f4d1e2931f05da493b3eec'
output = HERE/'successor-06/run-extra-02'
assert not output.exists()
spec = importlib.util.spec_from_file_location('review_env',HERE/'run_env.py')
env = importlib.util.module_from_spec(spec)
spec.loader.exec_module(env)
assert env.sha(MANIFEST)==EXPECTED
m=json.loads(MANIFEST.read_text())
for logical,entry in m['files'].items():
    source=ROOT/entry['candidate_path']
    assert env.sha(source)==entry['candidate_sha256'],logical
    env.sources[logical]=source
    env.hashes[entry['candidate_path']]=env.sha(source)
env.hashes[str(MANIFEST.relative_to(ROOT))]=EXPECTED
migrations={p.name:p for p in env.db_util.MIGRATIONS}
for logical,path in env.sources.items():
    if logical.endswith('.sql'):
        migrations[path.name]=path
env.db_util.MIGRATIONS=[migrations[name] for name in sorted(migrations)]
assert len(env.db_util.MIGRATIONS)==130
spec=importlib.util.spec_from_file_location('independent_probe',HERE/'successor-06/test_transaction_identity_v2.py')
probe=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=probe
spec.loader.exec_module(probe)
suite=unittest.TestSuite([probe.TransferTransaction('test_savepoint_identity_fence_and_later_cleanup')])
assert suite.countTestCases()==1
hashes=dict(env.hashes)
for path in (Path(__file__),HERE/'run_env.py',HERE/'test_independent.py'):
    hashes[str(path.relative_to(ROOT))]=env.sha(path)
for module in tuple(sys.modules.values()):
    filename=getattr(module,'__file__',None)
    if filename:
        path=Path(filename).resolve()
        if path.is_relative_to(ROOT) and path.suffix=='.py':
            hashes[str(path.relative_to(ROOT))]=env.sha(path)
output.mkdir()
(output/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
(output/'sources.json').write_text(json.dumps({n:{'path':str(p.relative_to(ROOT)),'sha256':env.sha(p)} for n,p in env.sources.items()},indent=2)+'\n')
result=None
started=time.monotonic()
try:
    with (output/'tests.txt').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
finally:
    env.remove()
    absent=not env.present()
    changes=[n for n,h in hashes.items() if env.sha(ROOT/n)!=h]
    unbound=[]
    for module in tuple(sys.modules.values()):
        filename=getattr(module,'__file__',None)
        if filename:
            path=Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix=='.py' and str(path.relative_to(ROOT)) not in hashes:
                unbound.append(str(path.relative_to(ROOT)))
    record={'run':result.testsRun if result else 0,'success':result.wasSuccessful() if result else False,
        'failures':[(t.id(),d) for t,d in result.failures] if result else [],
        'errors':[(t.id(),d) for t,d in result.errors] if result else [],
        'skips':result.skipped if result else [],'seconds':time.monotonic()-started,
        'inputs':len(hashes),'input_changes':changes,'unbound_imports':sorted(set(unbound)),
        'owned_worker_absent':absent,'cleanup':env.events,'image':env.IMAGE,'python':sys.version,
        'subject_manifest':str(MANIFEST.relative_to(ROOT)),'subject_sha256':EXPECTED,
        'scope':m['migration_limit'],'observations':probe.OBSERVATIONS}
    (output/'results.json').write_text(json.dumps(record,indent=2,default=str)+'\n')
    print(json.dumps({k:record[k] for k in ('run','success','seconds','inputs','input_changes','unbound_imports','owned_worker_absent')}),flush=True)
    assert absent and not changes and not unbound
raise SystemExit(0 if result and result.wasSuccessful() else 1)
