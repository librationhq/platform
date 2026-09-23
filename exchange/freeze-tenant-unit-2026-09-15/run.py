"""Exact freeze classes plus owned-unit regressions; no full scanner/oracle."""
import json,sys,time,unittest
from pathlib import Path
import run_env as env
from packages.spine.tests import test_console_freeze as base,test_freeze_review as review,test_freeze_transactions as own
class NamedWeb:
    def rglob(self,pattern):
        assert pattern=='*.tsx'
        return [env.ROOT/'web/src/console/ConsoleShell.tsx']
base.WEB=NamedWeb()
if '--baseline' in sys.argv:
    selected=[own.FreezeTransactions('test_both_reviewed_acts_use_one_owned_backend_and_exact_receipts')]
else:
    selected=[]
    for cls in (base.FreezeRoute,review.FreezeReview,own.FreezeTransactions):selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(cls))
assert len(selected)==len({t.id() for t in selected})
output=Path(sys.argv[sys.argv.index('--output')+1]).resolve();assert output.parent==env.HERE and not output.exists();output.mkdir()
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
    env.remove();absent=not env.present();changed=[n for n,d in hashes.items() if env.sha(env.ROOT/n)!=d]
    record={'run':result.testsRun if result else 0,'success':result.wasSuccessful() if result else False,'selected':[t.id() for t in selected],'failures':[(t.id(),d) for t,d in result.failures] if result else [],'errors':[(t.id(),d) for t,d in result.errors] if result else [],'skips':result.skipped if result else [],'seconds':time.monotonic()-started,'observations':own.observations,'inputs_count':len(hashes),'input_changes':changed,'owned_worker_absent':absent,'cleanup':env.events,'image':env.IMAGE,'python':sys.version,'source_mode':'legacy API with maintained fixtures' if '--baseline' in sys.argv else 'candidate API and maintained fixtures','scope':'Historical127 freeze matrices and tenant-unit controls only. Legacy timed UI exact ConsoleShell input, not untimed R6 qualification.'}
    (output/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('run','success','seconds','inputs_count','input_changes','owned_worker_absent')}),flush=True)
    assert absent and not changed
raise SystemExit(0 if result and result.wasSuccessful() else 1)
