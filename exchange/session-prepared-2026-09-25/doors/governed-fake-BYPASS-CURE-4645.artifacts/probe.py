*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import sys,types,tempfile,unittest,io,json,hashlib,difflib
from pathlib import Path
A=Path(__file__).resolve().parent;mode=sys.argv[1];assert mode in ('baseline','mutant')
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');sys.path.insert(0,str(W))
fixtures=A/(mode+'-fixtures');fixtures.mkdir();tempfile.tempdir=str(fixtures)
source=(A/'product.source').read_text();needle='hashlib.sha256(_canonical(bare)).hexdigest() != digest';assert source.count(needle)==1
if mode=='mutant':
 changed=source.replace(needle,'False  # private BF-1 comparator omission')
 (A/'mutant.diff').write_text(''.join(difflib.unified_diff(source.splitlines(True),changed.splitlines(True),fromfile='original',tofile='private-mutant')));source=changed
 (A/'mutant.source').write_text(source)
name='packages.spine.triage.handoff_fake';module=types.ModuleType(name);module.__file__=str(A/'product.source');sys.modules[name]=module;exec(compile(source,module.__file__,'exec'),module.__dict__)
stock=types.ModuleType('owned_stock');stock.__file__=str(A/'test.source');exec(compile((A/'test.source').read_text(),stock.__file__,'exec'),stock.__dict__)
method='test_corrupt_original_entry_digest_refuses_lookup_and_accept';case=stock.GovernedFakeReceiptTest(method);tracked=[];original_setup=case.setUp
def setup():
 original_setup();tracked.append(str(case.directory))
case.setUp=setup
stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite([case]));(A/(mode+'.unittest.txt')).write_text(stream.getvalue())
obs={'mode':mode,'tests':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'skips':len(r.skipped),'successful':r.wasSuccessful(),'failure_test_ids':[x.id() for x,_ in r.failures],'fixtures':[{'path':p,'absent':not Path(p).exists()} for p in tracked],'fixture_parent_empty':not any(fixtures.iterdir()),'python':sys.version}
(A/(mode+'.json')).write_text(json.dumps(obs,indent=2)+'\n');print(json.dumps(obs,indent=2));assert obs['fixture_parent_empty'] and all(x['absent'] for x in obs['fixtures'])
assert r.testsRun==1 and not r.errors and not r.skipped
if mode=='baseline':assert r.wasSuccessful()
else:assert len(r.failures)==2 and all('AssertionError' in msg for _,msg in r.failures) and {x.params['operation'] for x,_ in r.failures}=={'lookup','accept'}
