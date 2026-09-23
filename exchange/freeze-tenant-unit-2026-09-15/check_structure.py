"""Finite source, reconstruction and ordinary lifecycle/collection checks."""
import ast,importlib,importlib.util,json,subprocess,sys,unittest
sys.argv.append('--child')
import run_env as env
m=json.loads((env.HERE/'source-manifest.json').read_text())
base=json.loads((env.ROOT/'exchange/dispatch-session-integration-2026-09-15/source-manifest.json').read_text())
for logical,entry in m['files'].items():
    assert env.sha(env.ROOT/entry['candidate_path'])==entry['candidate_sha256']
    if logical not in m['own_targets']:assert entry==base['files'][logical]
dump=lambda n:ast.dump(n,include_attributes=False)
def parse(kind,name):return ast.parse((env.HERE/kind/name).read_text())
api='packages/spine/api/console_api.py'
a=parse('originals',api);b=parse('files',api)
assert [dump(n) for n in a.body if getattr(n,'name',None)!='_move_switch']==[dump(n) for n in b.body if getattr(n,'name',None)!='_move_switch']
name='packages/spine/tests/test_console_freeze.py';a=parse('originals',name);b=parse('files',name)
ac=next(n for n in a.body if isinstance(n,ast.ClassDef) and n.name=='FreezeRoute');bc=next(n for n in b.body if isinstance(n,ast.ClassDef) and n.name=='FreezeRoute')
setup=next(n for n in ac.body if getattr(n,'name',None)=='setUpClass');helper=next(n for n in b.body if getattr(n,'name',None)=='prepare_freeze_fixture')
assert [dump(n) for n in setup.body[1:]]==[dump(n) for n in helper.body]
assert [dump(n) for n in ac.body if getattr(n,'name',None)!='setUpClass']==[dump(n) for n in bc.body if getattr(n,'name',None)!='setUpClass']
compiled=0
for logical,entry in m['files'].items():
    if logical.endswith('.py'):compile((env.ROOT/entry['candidate_path']).read_bytes(),logical,'exec');compiled+=1
dest=env.HERE/'reconstruction';dest.mkdir()
for logical in m['own_targets']:
    entry=m['files'][logical]
    if entry.get('original_path'):
        p=dest/logical;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((env.ROOT/entry['original_path']).read_bytes())
r=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(env.HERE/'candidate.patch')],cwd=dest,text=True,capture_output=True)
assert r.returncode==0 and 'offset' not in r.stdout and 'fuzz' not in r.stdout,r.stdout+r.stderr
for logical in m['own_targets']:assert env.sha(dest/logical)==m['files'][logical]['candidate_sha256']
def flatten(suite):
    for t in suite:
        if isinstance(t,unittest.TestSuite):yield from flatten(t)
        else:yield t
records={};targets=[];allids=[]
for name in ('test_console_freeze','test_freeze_review','test_freeze_transactions'):
    logical='packages/spine/tests/'+name+'.py';p=env.sources[logical];targets.append(p)
    module=importlib.import_module('packages.spine.tests.'+name)
    defined=[module.__name__+'.'+cls.name+'.'+method.name for cls in ast.parse(p.read_text()).body if isinstance(cls,ast.ClassDef) for method in cls.body if isinstance(method,ast.FunctionDef) and method.name.startswith('test')]
    loaded=[t.id() for t in flatten(unittest.defaultTestLoader.loadTestsFromModule(module))]
    assert sorted(defined)==sorted(loaded);assert len(loaded)==len(set(loaded))
    records[name]={'defined':len(defined),'loaded':len(loaded),'ids':loaded};allids+=loaded
assert len(allids)==len(set(allids))==33
checker=env.ROOT/'packages/spine/tests/test_suite_integrity.py';assert env.sha(checker)=='126a6ebe5058226ef95ee0b5a549413cb42b38438d8e48a82a860c8e00bcbc01'
spec=importlib.util.spec_from_file_location('bounded_integrity',checker);integrity=importlib.util.module_from_spec(spec);spec.loader.exec_module(integrity)
class NamedTests:
    def glob(self,pattern):assert pattern=='test*.py';return targets
integrity.TESTS=NamedTests()
methods=['test_every_DEFINED_test_is_actually_COLLECTED','test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE']
with (env.HERE/'integrity.txt').open('w') as stream:result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite([integrity.SuiteIntegrityTest(method) for method in methods]))
assert result.wasSuccessful()
record={'manifest_sha256':env.sha(env.HERE/'source-manifest.json'),'patch_sha256':env.sha(env.HERE/'candidate.patch'),'unchanged_inherited_entries':len(m['files'])-len(m['own_targets']),'selected_files':len(m['files']),'python_compiled':compiled,'only_runtime_function_changed':'_move_switch','fixture_setup_ast_exact':True,'other_base_class_ast_exact':True,'reconstruction_output':r.stdout,'modules':records,'ordinary_unique_cases':len(allids),'integrity_methods':methods,'integrity_source_sha256':env.sha(checker),'integrity_run':result.testsRun,'integrity_success':True,'scope':'Only three changed test paths; no full scan/oracle.'}
(env.HERE/'structure.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'selected':len(m['files']),'compiled':compiled,'reconstruct_exact':True,'ordinary_unique_cases':len(allids),'integrity_success':True}))
