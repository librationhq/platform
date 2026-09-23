"""Bounded exact four-target review; ordinary loading and two existing checks only."""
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

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];PACKET=HERE.parent
sys.dont_write_bytecode=True;sys.path.insert(0,str(ROOT))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'README.md':'39cb6d22c6ae1cec61d971b3816c85c2ae39cdbd0670266930a136ceeadf2b5c',
'source-manifest.json':'0a9708b80be1fcf9f667dc9e24d3c17dbe4dcb99d9cc2fa3279a56a0e50dc054',
'evidence-manifest.json':'f7b9a4ae5b6c32e57a270473e3de50def66e63a9823ed16bde5a1873ab6690a2'}
hashes={}
def bind(path,digest):
    assert sha(path)==digest,str(path);hashes[str(path.relative_to(ROOT))]=digest
for name,d in expected.items():bind(PACKET/name,d)
m=json.loads((PACKET/'source-manifest.json').read_text())
for name,d in m['parents'].items():bind(ROOT/name,d)
parent=json.loads((ROOT/next(iter(m['parents']))).read_text())
for name,d in parent['parents'].items():bind(ROOT/name,d)
common=json.loads((ROOT/next(iter(parent['parents']))).read_text())
for name,d in json.loads((PACKET/'evidence-manifest.json').read_text())['files'].items():bind(ROOT/name,d)
sources={};compiled=[]
for target,e in m['files'].items():
    path=ROOT/e['candidate_path'];bind(path,e['candidate_sha256']);sources[target]=path
    if target not in m['cumulative_targets']:assert e['candidate_sha256']==common['files'][target]['candidate_sha256'],target
    if target.endswith('.py'):compile(path.read_bytes(),str(path),'exec');compiled.append(target)
assert len(sources)==62
for name,targets,originals in [('candidate.patch',m['own_targets'],m['files']),
                               ('cumulative.patch',m['cumulative_targets'],parent['files'])]:
    patch=PACKET/name;bind(patch,m['patches'][name])
    work=Path(tempfile.mkdtemp(prefix='holds-tenant-v2-review-one-reconstruct-',dir='/private/tmp'))
    for target in targets:
        e=originals[target];(work/target).parent.mkdir(parents=True,exist_ok=True)
        if e['original_path']:
            p=ROOT/e['original_path'];bind(p,e['original_sha256']);shutil.copyfile(p,work/target)
    result=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(patch)],cwd=work,capture_output=True,text=True)
    (HERE/(name+'.reconstruction.txt')).write_text(result.stdout+result.stderr)
    assert result.returncode==0 and 'offset' not in result.stdout.lower() and 'fuzz' not in result.stdout.lower()
    assert {str(p.relative_to(work)) for p in work.rglob('*') if p.is_file()}==set(targets)
    for target in targets:assert sha(work/target)==m['files'][target]['candidate_sha256'],target
D=lambda n:ast.dump(n,include_attributes=False)
api='packages/spine/api/console_api.py'
a=ast.parse((ROOT/parent['files'][api]['original_path']).read_text());b=ast.parse(sources[api].read_text())
fa=next(n for n in a.body if getattr(n,'name',None)=='_holds_review_or_act');fb=next(n for n in b.body if getattr(n,'name',None)=='_holds_review_or_act')
a.body.remove(fa);b.body.remove(fb);assert D(a)==D(b),'runtime changes outside Holds'
assert [n.value for n in ast.walk(fa) if isinstance(n,ast.Constant) and isinstance(n.value,str)]==[n.value for n in ast.walk(fb) if isinstance(n,ast.Constant) and isinstance(n.value,str)],'changed runtime literal'
base='packages/spine/tests/test_console_holds.py'
a=ast.parse((ROOT/parent['files'][base]['original_path']).read_text());b=ast.parse(sources[base].read_text())
oldclass=next(n for n in a.body if isinstance(n,ast.ClassDef) and n.name=='Holds')
newclass=next(n for n in b.body if isinstance(n,ast.ClassDef) and n.name=='Holds')
oldsetup=next(n for n in oldclass.body if getattr(n,'name',None)=='setUpClass')
seed=next(n for n in b.body if getattr(n,'name',None)=='prepare_holds_fixture')
assert [D(n) for n in oldsetup.body[1:]]==[D(n) for n in seed.body],'seed extraction drift'
allowed={'setUpClass','test_a_card_still_holding_ONE_of_the_four_is_still_REFUSED'}
newmethods={n.name:n for n in newclass.body if isinstance(n,ast.FunctionDef)}
for f in oldclass.body:
    if isinstance(f,ast.FunctionDef) and f.name not in allowed:assert D(f)==D(newmethods[f.name]),f.name
class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        source=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,source) if source else None
sys.meta_path.insert(0,Overlay())
def flatten(s):
    for t in s:
        if isinstance(t,unittest.TestSuite):yield from flatten(t)
        else:yield t
tests=[base,'packages/spine/tests/test_holds_review.py','packages/spine/tests/test_holds_transactions.py'];inventory=[]
for target in tests:
    name=target[:-3].replace('/','.');module=importlib.import_module(name)
    ids=[t.id() for t in flatten(unittest.defaultTestLoader.loadTestsFromModule(module))]
    defined={name+'.'+c.name+'.'+f.name for c in ast.parse(sources[target].read_text()).body if isinstance(c,ast.ClassDef)
        for f in c.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test')}
    assert set(ids)==defined and len(ids)==len(defined)
    inventory.append({'module':name,'defined':len(defined),'loaded':len(ids),'ids':ids})
assert [i['loaded'] for i in inventory]==[19,29,5]
instrument=ROOT/'packages/spine/tests/test_suite_integrity.py'
bind(instrument,'126a6ebe5058226ef95ee0b5a549413cb42b38438d8e48a82a860c8e00bcbc01')
spec=importlib.util.spec_from_file_location('holds_review_one_finite_integrity',instrument)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class ThreeFiles:
    def glob(self,pattern):
        assert pattern=='test*.py';return [sources[t] for t in tests]
module.TESTS=ThreeFiles()
names=['test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE','test_every_DEFINED_test_is_actually_COLLECTED']
with (HERE/'integrity.txt').open('w') as stream:
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(module.SuiteIntegrityTest(n) for n in names))
record={'subject':expected,'selected_count':len(sources),'compiled_count':len(compiled),
'both_patches_reconstruct_exact':True,'only_four_targets_differ_from_common61':True,
'only_runtime_function_changed':'_holds_review_or_act','runtime_string_literals_unchanged':True,
'fixture_seed_ast_exact':True,'inventory':inventory,'ordinary_unique_count':53,
'integrity_methods':names,'integrity_run':result.testsRun,'integrity_failures':len(result.failures),'integrity_errors':len(result.errors),
'input_changes':[n for n,d in hashes.items() if sha(ROOT/n)!=d],'inputs':hashes}
(HERE/'source-check.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:record[k] for k in ('selected_count','compiled_count','ordinary_unique_count','integrity_failures','integrity_errors','input_changes')},indent=2))
assert not record['input_changes'];raise SystemExit(0 if result.wasSuccessful() else 1)
