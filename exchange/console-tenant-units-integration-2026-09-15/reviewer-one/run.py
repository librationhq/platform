"""Execute one independent final65 cross-unit method on exclusive4319."""
import ast
import importlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import unittest

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=HERE.parents[2]
OUTPUT=HERE/sys.argv[sys.argv.index('--output')+1]
assert OUTPUT.parent==HERE
assert not OUTPUT.exists();OUTPUT.mkdir()
# This previously inspected finite helper owns4319, preflights before creating
# anything, and imports only db_util before the final map is installed.
sys.argv.append('--candidate')
helper=ROOT/'exchange/overflow-error-classification-2026-09-15/v2/run_env.py'
spec=importlib.util.spec_from_file_location('final_composition_review_env',helper)
env=importlib.util.module_from_spec(spec);sys.modules[spec.name]=env
spec.loader.exec_module(env)
env.LABEL='final-console-composition-review-one-20260915-4319-7b891e-'+OUTPUT.name
env.events.append('fresh preflight passed:4319 absent;9820 loopback free; exact cached image')
selected=PACKET/'source-manifest-with-intake.json'
assert env.sha(selected)=='ca21085de354d154725cf163a1d5ee686186cb477e07b406578fc26cf838a028'
manifest=json.loads(selected.read_text())
for name,entry in manifest['files'].items():
    source=ROOT/entry['candidate_path'];assert env.sha(source)==entry['candidate_sha256'],name
    env.sources[name]=source;env.hashes[entry['candidate_path']]=entry['candidate_sha256']
env.hashes[str(selected.relative_to(ROOT))]=env.sha(selected)
assert 'packages.spine.api.console_api' not in sys.modules
assert 'packages.spine.api.session' not in sys.modules
import probe

def flatten(suite):
    for child in suite:
        if isinstance(child,unittest.TestSuite):yield from flatten(child)
        else:yield child

discovery={}
for name in manifest['own_targets']:
    if name.startswith('packages/spine/tests/') and name.endswith('.py'):
        mod=importlib.import_module(name[:-3].replace('/','.'))
        ids=[t.id() for t in flatten(unittest.defaultTestLoader.loadTestsFromModule(mod))]
        assert len(ids)==len(set(ids))
        assert all(t.startswith(mod.__name__+'.') for t in ids)
        discovery[name]=ids
all_ids=[name for ids in discovery.values() for name in ids]
assert len(all_ids)==len(set(all_ids))
(OUTPUT/'ordinary-discovery-only.json').write_text(json.dumps(discovery,indent=2)+'\n')
tests=list(unittest.defaultTestLoader.loadTestsFromTestCase(probe.FinalComposition))
assert len(tests)==1
hashes=dict(env.hashes)
hashes[str(Path(__file__).relative_to(ROOT))]=env.sha(Path(__file__))
for module in tuple(sys.modules.values()):
    filename=getattr(module,'__file__',None)
    if filename:
        p=Path(filename).resolve()
        if p.is_relative_to(ROOT) and p.suffix=='.py':hashes[str(p.relative_to(ROOT))]=env.sha(p)
(OUTPUT/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
(OUTPUT/'sources.json').write_text(json.dumps({name:{'path':str(p.relative_to(ROOT)),'sha256':env.sha(p)}
    for name,p in env.sources.items()},indent=2)+'\n')
started=time.monotonic();result=None
try:
    with (OUTPUT/'tests.txt').open('w') as log:
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.TestSuite(tests))
finally:
    env.remove();absent=not env.present()
    changes=[name for name,digest in hashes.items() if env.sha(ROOT/name)!=digest]
    imported=set()
    for module in tuple(sys.modules.values()):
        filename=getattr(module,'__file__',None)
        if filename:
            p=Path(filename).resolve()
            if p.is_relative_to(ROOT) and p.suffix=='.py':imported.add(str(p.relative_to(ROOT)))
    unbound=sorted(imported-set(hashes))
    record=dict(run=result.testsRun if result else 0,success=bool(result and result.wasSuccessful()),
        selected=[t.id() for t in tests],ordinary_discovered=len(all_ids),ordinary_executed=0,
        failures=[(t.id(),msg) for t,msg in result.failures] if result else [],
        errors=[(t.id(),msg) for t,msg in result.errors] if result else [],skips=result.skipped if result else [],
        seconds=time.monotonic()-started,input_count=len(hashes),input_changes=changes,
        unbound_repository_imports=unbound,owned_worker_absent=absent,events=env.events,
        image=env.IMAGE,label=env.LABEL,python=sys.version,observations=probe.observations,
        scope='One new independent method with two subcases on exact final65; historical127 clientpool. No DELETE grant added; no legacy Quarantine-owner qualification; no current migration/full oracle/landing qualification.')
    (OUTPUT/'results.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record,indent=2),flush=True)
    assert absent and not changes and not unbound
raise SystemExit(0 if result and result.wasSuccessful() else 1)
