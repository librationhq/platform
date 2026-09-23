"""Frozen successor binding/reconstruction and exact adopted-test provenance."""
import ast
import copy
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
expected={'source-manifest.json':'351f462cc96b4f2ad8d3a42a9cbc40fa52999717b52c4a464967216d47c62112',
 'README.md':'9572e463ef4f8723f941b43be22538f96e3cef09a8663cfea8445068d6af2208',
 'evidence-manifest.json':'c4bfa537baaf8d02e754748b691e8c97f68111eef3bb6018479f9914115f6b98'}
hashes={}
for name,digest in expected.items():
    assert sha(PACKET/name)==digest,name;hashes[str((PACKET/name).relative_to(ROOT))]=digest
m=json.loads((PACKET/'source-manifest.json').read_text());sources={}
for name,digest in m['parents'].items():
    assert sha(ROOT/name)==digest;hashes[name]=digest
parent=json.loads((ROOT/next(iter(m['parents']))).read_text())
compiled=[]
for target,e in m['files'].items():
    path=ROOT/e['candidate_path'];assert sha(path)==e['candidate_sha256'],target
    sources[target]=path;hashes[e['candidate_path']]=sha(path)
    if target not in m['own_targets']:assert e['candidate_sha256']==parent['files'][target]['candidate_sha256'],target
    if target.endswith('.py'):compile(path.read_bytes(),str(path),'exec');compiled.append(target)
for name,entries in [('own-delta.patch',m['own_delta_files']),
                     ('candidate.patch',{t:m['files'][t] for t in m['cumulative_targets']})]:
    patch=PACKET/name;assert sha(patch)==m['patches'][name]['sha256'];hashes[str(patch.relative_to(ROOT))]=sha(patch)
    work=Path(tempfile.mkdtemp(prefix='dispatch-tenant-v2-review-one-reconstruct-',dir='/private/tmp'))
    for target,e in entries.items():
        (work/target).parent.mkdir(parents=True,exist_ok=True)
        if e['original_path']:
            original=ROOT/e['original_path'];assert sha(original)==e['original_sha256'],target
            hashes[e['original_path']]=sha(original);shutil.copyfile(original,work/target)
    result=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(patch)],cwd=work,capture_output=True,text=True)
    (HERE/(name+'.reconstruction.txt')).write_text(result.stdout+result.stderr)
    assert result.returncode==0 and 'offset' not in result.stdout.lower() and 'fuzz' not in result.stdout.lower()
    assert {str(p.relative_to(work)) for p in work.rglob('*') if p.is_file()}==set(entries)
    for target,e in entries.items():assert sha(work/target)==e['candidate_sha256'],target
dump=lambda n:ast.dump(n,include_attributes=False)
api='packages/spine/api/console_api.py';e=m['own_delta_files'][api]
old=ast.parse((ROOT/e['original_path']).read_text());new=ast.parse(sources[api].read_text())
of=next(n for n in old.body if getattr(n,'name',None)=='_dispatch_review_or_act')
nf=next(n for n in new.body if getattr(n,'name',None)=='_dispatch_review_or_act')
outer=next(n for n in nf.body if isinstance(n,ast.Try));inner=outer.body[0].body[0]
assert isinstance(inner,ast.Try) and len(inner.handlers)==1
handler=inner.handlers[0]
assert dump(handler.type)==dump(ast.parse('(LookupError,PermissionError,ValueError)',mode='eval').body)
assert [dump(n) for n in handler.body]==[dump(n) for n in ast.parse('_require_operator_in_transaction(conn, session_cookie)\nraise').body]
outer.body[0].body=inner.body
assert dump(old)==dump(new),'only the narrow inner handler should differ'
test='packages/spine/tests/test_dispatch_transactions.py';e=m['own_delta_files'][test]
ot=ast.parse((ROOT/e['original_path']).read_text());nt=ast.parse(sources[test].read_text())
nodes=lambda t:{n.name:n for n in ast.walk(t) if isinstance(n,ast.FunctionDef)}
a,b=nodes(ot),nodes(nt)
for name,node in a.items():assert dump(node)==dump(b[name]),name
auth=m['test_authorship'];original=ROOT/auth['source_path'];assert sha(original)==auth['source_sha256']
hashes[auth['source_path']]=sha(original)
original_nodes=nodes(ast.parse(original.read_text()))
for name in auth['methods']:assert dump(original_nodes[name])==dump(b[name]),name

class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        path=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,path) if path else None
sys.meta_path.insert(0,Overlay())
def flatten(s):
    for t in s:
        if isinstance(t,unittest.TestSuite):yield from flatten(t)
        else:yield t
tests=['packages/spine/tests/test_console_dispatch.py',test];inventory=[]
for target in tests:
    name=target[:-3].replace('/','.');module=importlib.import_module(name)
    ids=[t.id() for t in flatten(unittest.defaultTestLoader.loadTestsFromModule(module))]
    defined={name+'.'+c.name+'.'+f.name for c in ast.parse(sources[target].read_text()).body if isinstance(c,ast.ClassDef)
        for f in c.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test')}
    assert set(ids)==defined and len(ids)==len(defined)
    inventory.append({'module':name,'defined':len(defined),'loaded':len(ids),'ids':ids})
assert sum(x['loaded'] for x in inventory)==26
instrument=ROOT/'packages/spine/tests/test_suite_integrity.py'
assert sha(instrument)=='126a6ebe5058226ef95ee0b5a549413cb42b38438d8e48a82a860c8e00bcbc01'
hashes[str(instrument.relative_to(ROOT))]=sha(instrument)
spec=importlib.util.spec_from_file_location('bounded_dispatch_v2_integrity',instrument)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class TwoFiles:
    def glob(self,pattern):
        assert pattern=='test*.py';return [sources[t] for t in tests]
module.TESTS=TwoFiles()
names=['test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE','test_every_DEFINED_test_is_actually_COLLECTED']
with (HERE/'integrity.txt').open('w') as stream:
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(module.SuiteIntegrityTest(n) for n in names))
record={'subject':expected,'selected_count':len(sources),'compiled_count':len(compiled),'both_patches_reconstruct_exact':True,
    'runtime_changes_only_narrow_inner_handler':True,'all_old_test_methods_unchanged':True,
    'adopted_methods_ast_identical':auth['methods'],'not_maker_of_none':True,'inventory':inventory,
    'ordinary_unique_count':26,'integrity_methods':names,'integrity_run':result.testsRun,
    'integrity_failures':len(result.failures),'integrity_errors':len(result.errors),
    'input_changes':[n for n,d in hashes.items() if sha(ROOT/n)!=d],'inputs':hashes,
    'scope':'Runtime/P1 disposition; test author is not an independent whole-delta reviewer. Finite sources only.'}
(HERE/'source-check.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:record[k] for k in ('selected_count','compiled_count','ordinary_unique_count','integrity_failures','integrity_errors','input_changes')},indent=2))
assert not record['input_changes'];raise SystemExit(0 if result.wasSuccessful() else 1)
