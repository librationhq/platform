"""Exact four-target reconstruction, AST boundaries and finite ordinary discovery."""
import ast
from collections import Counter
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
expected={'README.md':'79cbe78d0910f2581cf667938320396e264243095b042b277d0c006a361a91e1',
'source-manifest.json':'44ee832286bb24b0c4c7243f926ecc4ca571da04d48001ebe85d59a50334361b',
'evidence-manifest.json':'296f7c797db4298674ad5f2d2694f9971a6e0efebc61a8e834617dacaaa657a8'}
hashes={}
def bind(p,d):
    assert sha(p)==d,str(p);hashes[str(p.relative_to(ROOT))]=d
for n,d in expected.items():bind(PACKET/n,d)
m=json.loads((PACKET/'source-manifest.json').read_text())
for n,d in m['parents'].items():bind(ROOT/n,d)
parent=json.loads((ROOT/next(iter(m['parents']))).read_text())
for n,d in json.loads((PACKET/'evidence-manifest.json').read_text())['files'].items():
    assert not Path(n).is_absolute() and '..' not in Path(n).parts
    bind(PACKET/n,d)
for n,d in m['named_supporting_inputs'].items():bind(ROOT/n,d)
sources={};compiled=[]
for t,e in m['files'].items():
    p=ROOT/e['candidate_path'];bind(p,e['candidate_sha256']);sources[t]=p
    if t not in m['own_targets']:assert e['candidate_sha256']==parent['files'][t]['candidate_sha256'],t
    if t.endswith('.py'):compile(p.read_bytes(),str(p),'exec');compiled.append(t)
patch=PACKET/'candidate.patch';bind(patch,m['patches']['candidate.patch'])
work=Path(tempfile.mkdtemp(prefix='freeze-tenant-review-one-reconstruct-',dir='/private/tmp'))
for t in m['own_targets']:
    e=m['files'][t];(work/t).parent.mkdir(parents=True,exist_ok=True)
    if e['original_path']:
        p=ROOT/e['original_path'];bind(p,e['original_sha256']);shutil.copyfile(p,work/t)
r=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(patch)],cwd=work,capture_output=True,text=True)
(HERE/'reconstruction.txt').write_text(r.stdout+r.stderr)
assert r.returncode==0 and 'offset' not in r.stdout.lower() and 'fuzz' not in r.stdout.lower()
assert {str(p.relative_to(work)) for p in work.rglob('*') if p.is_file()}==set(m['own_targets'])
for t in m['own_targets']:assert sha(work/t)==m['files'][t]['candidate_sha256'],t
D=lambda n:ast.dump(n,include_attributes=False)
api='packages/spine/api/console_api.py';e=m['files'][api]
a=ast.parse((ROOT/e['original_path']).read_text());b=ast.parse(sources[api].read_text())
fa=next(n for n in a.body if getattr(n,'name',None)=='_move_switch');fb=next(n for n in b.body if getattr(n,'name',None)=='_move_switch')
a.body.remove(fa);b.body.remove(fb);assert D(a)==D(b),'outside runtime function changed'
strings=lambda f:Counter(n.value for n in ast.walk(f) if isinstance(n,ast.Constant) and isinstance(n.value,str))
assert strings(fa)==strings(fb),'runtime string changed'
# Revert exactly the three structural edits to prove the full function matches.
oldwith=next(n for n in fa.body if isinstance(n,ast.With));oldtry=oldwith.body[0]
newtry=next(n for n in fb.body if isinstance(n,ast.Try));newwith=newtry.body[0]
assert len(newtry.handlers)==2 and [D(h) for h in oldtry.handlers]==[D(h) for h in newtry.handlers]
newwith.items[0].context_expr=ast.parse('_conn()',mode='eval').body
for n in ast.walk(newwith):
    if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='_require_operator_in_transaction':
        n.func.id='require_operator';n.args=n.args[1:]
newtry.body=newwith.body;newwith.body=[newtry]
fb.body[fb.body.index(newtry)]=newwith
assert D(fa)==D(fb),'additional runtime function drift'
base='packages/spine/tests/test_console_freeze.py';e=m['files'][base]
a=ast.parse((ROOT/e['original_path']).read_text());b=ast.parse(sources[base].read_text())
oldclass=next(n for n in a.body if isinstance(n,ast.ClassDef) and n.name=='FreezeRoute')
newclass=next(n for n in b.body if isinstance(n,ast.ClassDef) and n.name=='FreezeRoute')
oldsetup=next(n for n in oldclass.body if getattr(n,'name',None)=='setUpClass')
seed=next(n for n in b.body if getattr(n,'name',None)=='prepare_freeze_fixture')
assert [D(n) for n in oldsetup.body[1:]]==[D(n) for n in seed.body]
newmethods={n.name:n for n in newclass.body if isinstance(n,ast.FunctionDef)}
for f in oldclass.body:
    if isinstance(f,ast.FunctionDef) and f.name!='setUpClass':assert D(f)==D(newmethods[f.name]),f.name
class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        p=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,p) if p else None
sys.meta_path.insert(0,Overlay())
def flatten(s):
    for t in s:
        if isinstance(t,unittest.TestSuite):yield from flatten(t)
        else:yield t
tests=[base,'packages/spine/tests/test_freeze_review.py','packages/spine/tests/test_freeze_transactions.py'];inventory=[]
for t in tests:
    name=t[:-3].replace('/','.');mod=importlib.import_module(name)
    ids=[x.id() for x in flatten(unittest.defaultTestLoader.loadTestsFromModule(mod))]
    defined={name+'.'+c.name+'.'+f.name for c in ast.parse(sources[t].read_text()).body if isinstance(c,ast.ClassDef)
             for f in c.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test')}
    assert set(ids)==defined and len(ids)==len(defined)
    inventory.append({'module':name,'defined':len(defined),'loaded':len(ids),'ids':ids})
assert [i['loaded'] for i in inventory]==[15,15,3]
instrument=ROOT/'packages/spine/tests/test_suite_integrity.py'
spec=importlib.util.spec_from_file_location('freeze_review_one_finite_integrity',instrument)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class ThreeFiles:
    def glob(self,pattern):
        assert pattern=='test*.py';return [sources[t] for t in tests]
module.TESTS=ThreeFiles()
names=['test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE','test_every_DEFINED_test_is_actually_COLLECTED']
with (HERE/'integrity.txt').open('w') as stream:
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(module.SuiteIntegrityTest(n) for n in names))
record={'subject':expected,'selected_count':len(sources),'compiled_count':len(compiled),
'exact_four_target_reconstruction':True,'only_four_targets_differ_from_common61':True,
'exact_runtime_delta':'owner wraps existing domain; same-connection reauthorization; unchanged handlers enclose COMMIT',
'runtime_string_literals_unchanged':True,'fixture_seed_ast_exact':True,'all_base_test_methods_unchanged':True,
'inventory':inventory,'ordinary_unique_count':33,'integrity_methods':names,'integrity_run':result.testsRun,
'integrity_failures':len(result.failures),'integrity_errors':len(result.errors),
'input_changes':[n for n,d in hashes.items() if sha(ROOT/n)!=d],'inputs':hashes}
(HERE/'source-check.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:record[k] for k in ('selected_count','compiled_count','ordinary_unique_count','integrity_failures','integrity_errors','input_changes')},indent=2))
assert not record['input_changes'];raise SystemExit(0 if result.wasSuccessful() else 1)
