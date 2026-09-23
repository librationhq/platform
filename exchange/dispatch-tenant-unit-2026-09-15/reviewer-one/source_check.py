"""Exact three-target reconstruction, fixture AST and two-module discovery."""
import ast
import hashlib
import importlib
import importlib.abc
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];PACKET=HERE.parent
sys.dont_write_bytecode=True;sys.path.insert(0,str(ROOT))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=PACKET/'source-manifest.json'
assert sha(manifest)=='6e915a77f357fa886ecf929790d3ead7a4927bc8e570fff93a8ca15f840516d2'
assert sha(PACKET/'README.md')=='e2ff22f1b3abed33824e9585772a08fd08af5a7326d9453add41e423d5683c66'
assert sha(PACKET/'evidence-manifest.json')=='df308ea3c961a9a450e400f6cc282b61a1dbc23ad73b4b005eeea3390dedfd61'
m=json.loads(manifest.read_text());sources={};hashes={}
for name in ('README.md','source-manifest.json','candidate.patch','evidence-manifest.json'):
    hashes[str((PACKET/name).relative_to(ROOT))]=sha(PACKET/name)
for name,digest in m['parents'].items():
    assert sha(ROOT/name)==digest,name;hashes[name]=digest
parent=json.loads((ROOT/next(iter(m['parents']))).read_text())
compiled=[]
for target,e in m['files'].items():
    path=ROOT/e['candidate_path'];assert sha(path)==e['candidate_sha256'],target
    sources[target]=path;hashes[e['candidate_path']]=sha(path)
    if target not in m['own_targets']:
        assert e['candidate_sha256']==parent['files'][target]['candidate_sha256'],target
    if target.endswith('.py'):
        compile(path.read_bytes(),str(path),'exec');compiled.append(target)
patch=PACKET/'candidate.patch'
assert sha(patch)=='20b6b6b4a5f5b4e75e69f4c18bba2f61967dbc31a083f645368805227df27d3e'
work=Path(tempfile.mkdtemp(prefix='dispatch-tenant-review-one-reconstruct-',dir='/private/tmp'))
for target,e in m['own_delta_files'].items():
    (work/target).parent.mkdir(parents=True,exist_ok=True)
    if e['original_path']:
        original=ROOT/e['original_path'];assert sha(original)==e['original_sha256'],target
        hashes[e['original_path']]=sha(original);shutil.copyfile(original,work/target)
completed=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(patch)],cwd=work,capture_output=True,text=True)
(HERE/'reconstruction.txt').write_text(completed.stdout+completed.stderr)
assert completed.returncode==0 and 'offset' not in completed.stdout.lower() and 'fuzz' not in completed.stdout.lower()
assert {str(p.relative_to(work)) for p in work.rglob('*') if p.is_file()}==set(m['own_targets'])
for target,e in m['own_delta_files'].items():assert sha(work/target)==e['candidate_sha256'],target
dump=lambda n:ast.dump(n,include_attributes=False)
api='packages/spine/api/console_api.py';e=m['own_delta_files'][api]
old=ast.parse((ROOT/e['original_path']).read_text());new=ast.parse(sources[api].read_text())
assert [dump(n) for n in old.body if getattr(n,'name',None)!='_dispatch_review_or_act']==[dump(n) for n in new.body if getattr(n,'name',None)!='_dispatch_review_or_act']
target='packages/spine/tests/test_console_dispatch.py';e=m['own_delta_files'][target]
old=ast.parse((ROOT/e['original_path']).read_text());new=ast.parse(sources[target].read_text())
oc=next(n for n in old.body if isinstance(n,ast.ClassDef) and n.name=='Dispatch')
nc=next(n for n in new.body if isinstance(n,ast.ClassDef) and n.name=='Dispatch')
setup=next(n for n in oc.body if getattr(n,'name',None)=='setUpClass')
seed=next(n for n in new.body if getattr(n,'name',None)=='prepare_dispatch_fixture')
assert [dump(n) for n in setup.body[1:]]==[dump(n) for n in seed.body]
assert [dump(n) for n in oc.body if getattr(n,'name',None)!='setUpClass']==[dump(n) for n in nc.body if getattr(n,'name',None)!='setUpClass']

class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        p=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,p) if p else None
sys.meta_path.insert(0,Overlay())
def flatten(s):
    for t in s:
        if isinstance(t,unittest.TestSuite):yield from flatten(t)
        else:yield t
tests=[t for t in m['own_targets'] if '/tests/' in t]
inventory=[]
for target in tests:
    name=target[:-3].replace('/','.');module=importlib.import_module(name)
    ids=[t.id() for t in flatten(unittest.defaultTestLoader.loadTestsFromModule(module))]
    defined={name+'.'+c.name+'.'+f.name for c in ast.parse(sources[target].read_text()).body if isinstance(c,ast.ClassDef)
        for f in c.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test')}
    assert set(ids)==defined and len(ids)==len(defined)
    inventory.append({'module':name,'defined':len(defined),'loaded':len(ids),'ids':ids})
assert sum(v['loaded'] for v in inventory)==24
instrument=ROOT/'packages/spine/tests/test_suite_integrity.py'
assert sha(instrument)=='126a6ebe5058226ef95ee0b5a549413cb42b38438d8e48a82a860c8e00bcbc01'
hashes[str(instrument.relative_to(ROOT))]=sha(instrument)
spec=importlib.util.spec_from_file_location('bounded_dispatch_integrity',instrument)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class TwoFiles:
    def glob(self,pattern):
        assert pattern=='test*.py'
        return [sources[t] for t in tests]
module.TESTS=TwoFiles()
names=['test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE','test_every_DEFINED_test_is_actually_COLLECTED']
with (HERE/'integrity.txt').open('w') as stream:
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(module.SuiteIntegrityTest(n) for n in names))
old_review=ROOT/'exchange/r6-dispatch-server-2026-09-14/files/packages/spine/tests/test_dispatch_review.py'
current=sources['packages/spine/tests/test_dispatch_review.py']
hashes[str(old_review.relative_to(ROOT))]=sha(old_review)
hashes[str(current.relative_to(ROOT))]=sha(current)
reuse=['test_roundtrip_five_acts_and_exact_actor_attribution','test_real_card_lock_wait_expiry_refuses_and_valid_control_succeeds']
method_nodes=lambda p:{n.name:n for n in ast.walk(ast.parse(p.read_text())) if isinstance(n,ast.FunctionDef)}
a,b=method_nodes(old_review),method_nodes(current)
for n in reuse:assert dump(a[n])==dump(b[n]),n
record={'manifest':sha(manifest),'selected_count':len(sources),'compiled_count':len(compiled),'patch_reconstructed_exact':True,
    'only_dispatch_function_changed':True,'fixture_seed_exact_ast':True,'existing_dispatch_tests_unchanged':True,
    'inventory':inventory,'ordinary_unique_count':24,'integrity_methods':names,'integrity_runs':result.testsRun,
    'integrity_failures':len(result.failures),'integrity_errors':len(result.errors),
    'authorship':{'reviewer_authored_none_of_three_targets':True,'reviewer_did_not_author_reused_methods':reuse,
        'reused_methods_ast_identical_to_original_dispatch_packet':True},
    'input_changes':[n for n,d in hashes.items() if sha(ROOT/n)!=d],'inputs':hashes,
    'scope':'Exact named source checks and two ordinary module inventories, no DB or full scanner/oracle.'}
(HERE/'source-check.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:record[k] for k in ('selected_count','compiled_count','ordinary_unique_count','integrity_failures','integrity_errors','input_changes')},indent=2))
assert not record['input_changes']
raise SystemExit(0 if result.wasSuccessful() else 1)
