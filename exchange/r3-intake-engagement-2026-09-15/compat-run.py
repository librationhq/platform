"""Explicit owned PG execution only after root authorizes this exact command."""
import importlib.util
import json
from pathlib import Path
import sys
import time
import unittest

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
args=sys.argv
manifest=(ROOT/args[args.index('--inputs')+1]).resolve()
assert manifest.is_relative_to(HERE/'iterations') and manifest.name=='source-manifest.json'
expected=args[args.index('--sha256')+1]
output=(ROOT/args[args.index('--output')+1]).resolve()
assert output.parent==HERE and not output.exists()
spec=importlib.util.spec_from_file_location('receipt_candidate_env',HERE/'run_env.py')
env=importlib.util.module_from_spec(spec);spec.loader.exec_module(env)
assert env.sha(manifest)==expected
m=json.loads(manifest.read_text())
for name,entry in m['files'].items():
 source=ROOT/entry['candidate_path'];assert env.sha(source)==entry['candidate_sha256'],name
 env.sources[name]=source;env.hashes[entry['candidate_path']]=env.sha(source)
env.hashes[str(manifest.relative_to(ROOT))]=env.sha(manifest)
migrations={p.name:p for p in env.db_util.MIGRATIONS}
for name,source in env.sources.items():
 if name.endswith('.sql'):migrations[source.name]=source
# No gap checker is weakened or invoked. This named component fixture alone
# includes reserved historical aliases and one unnumbered prospective script.
env.db_util.MIGRATIONS=[migrations[name] for name in sorted(migrations)]
assert len(env.db_util.MIGRATIONS)==130
for name,digest in {
 'packages/spine/tests/test_damper.py':'f39a5afb2ea389f56216b728cc8e2a2b8b2f98792eec3896cafa17561c9459ca',
 'packages/spine/tests/sqltext.py':'762ca834177ca666f82afb045787c6c723b83d576d7b52c0bdf7000a3117ea11',
}.items():
 assert env.sha(ROOT/name)==digest
 env.sources[name]=ROOT/name;env.hashes[name]=digest
spec=importlib.util.spec_from_file_location('receipt_compatibility',HERE/'compatibility.py')
compat=importlib.util.module_from_spec(spec);sys.modules[spec.name]=compat;spec.loader.exec_module(compat)
suite=compat.selected_suite()
assert suite.countTestCases()==7
output.mkdir()
hashes=dict(env.hashes)
for path in (Path(__file__),HERE/'run_env.py',HERE/'prepare-inputs.py'):
 hashes[str(path.relative_to(ROOT))]=env.sha(path)
for module in tuple(sys.modules.values()):
 filename=getattr(module,'__file__',None)
 if filename:
  path=Path(filename).resolve()
  if path.is_relative_to(ROOT) and path.suffix=='.py':hashes[str(path.relative_to(ROOT))]=env.sha(path)
(output/'inputs.json').write_text(json.dumps(hashes,indent=2)+'\n')
(output/'sources.json').write_text(json.dumps({name:{'path':str(path.relative_to(ROOT)),'sha256':env.sha(path)} for name,path in env.sources.items()},indent=2)+'\n')
started=time.monotonic();result=None
try:
 with (output/'tests.txt').open('w') as stream:
  result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
finally:
 env.remove();absent=not env.present()
 changes=[name for name,digest in hashes.items() if env.sha(ROOT/name)!=digest]
 unbound=[]
 for module in tuple(sys.modules.values()):
  filename=getattr(module,'__file__',None)
  if filename:
   path=Path(filename).resolve()
   if path.is_relative_to(ROOT) and path.suffix=='.py' and str(path.relative_to(ROOT)) not in hashes:
    unbound.append(str(path.relative_to(ROOT)))
 record={'run':result.testsRun if result else 0,'success':result.wasSuccessful() if result else False,
  'failures':[(test.id(),detail) for test,detail in result.failures] if result else [],
  'errors':[(test.id(),detail) for test,detail in result.errors] if result else [],
  'skips':result.skipped if result else [],'seconds':time.monotonic()-started,
  'inputs':len(hashes),'input_changes':changes,'unbound_imports':sorted(set(unbound)),
  'owned_worker_absent':absent,'cleanup':env.events,'image':env.IMAGE,'python':sys.version,
  'source_manifest':str(manifest.relative_to(ROOT)),'source_manifest_sha256':expected,
  'scope':m['migration_limit']+'; seven explicit maintained method bodies with fresh-tenant/app-class fixture; old threaded helper remains owner role',
  'selection':list(compat.METHODS)}
 (output/'results.json').write_text(json.dumps(record,indent=2)+'\n')
 print(json.dumps({k:record[k] for k in ('run','success','seconds','inputs','input_changes','unbound_imports','owned_worker_absent')}),flush=True)
 assert absent and not changes and not unbound
raise SystemExit(0 if result and result.wasSuccessful() else 1)
