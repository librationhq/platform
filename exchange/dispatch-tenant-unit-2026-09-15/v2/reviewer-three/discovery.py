"""Independent ordinary discovery on two exact modules; lifecycle on one exact file."""
import ast,importlib,importlib.util,json,sys,unittest
sys.argv.extend(['--child','--candidate'])
import run_env as env
m=json.loads((env.PACKET/'source-manifest.json').read_text())
def flatten(suite):
    for t in suite:
        if isinstance(t,unittest.TestSuite):yield from flatten(t)
        else:yield t
records={};targets=[];ids=[]
for name in ('test_console_dispatch','test_dispatch_transactions'):
    module=importlib.import_module('packages.spine.tests.'+name)
    path=env.sources['packages/spine/tests/'+name+'.py'];targets.append(path)
    tree=ast.parse(path.read_text())
    declared=[module.__name__+'.'+c.name+'.'+t.name for c in tree.body if isinstance(c,ast.ClassDef) for t in c.body if isinstance(t,ast.FunctionDef) and t.name.startswith('test')]
    found=[t.id() for t in flatten(unittest.defaultTestLoader.loadTestsFromModule(module))]
    assert sorted(found)==sorted(declared)
    assert len(found)==len(set(found))
    records[name]={'defined':len(declared),'discovered':len(found),'ids':found,'path':str(path.relative_to(env.ROOT)),'sha256':env.sha(path)};ids+=found
assert len(ids)==len(set(ids))==26
# This existing checker receives only the two listed paths, never a root scanner.
checker=env.ROOT/'packages/spine/tests/test_suite_integrity.py'
spec=importlib.util.spec_from_file_location('bounded_integrity',checker);integrity=importlib.util.module_from_spec(spec);spec.loader.exec_module(integrity)
class Exact:
    def __init__(self,paths):self.paths=paths
    def glob(self,pattern):assert pattern=='test*.py';return self.paths
checks=[]
with (env.HERE/'discovery-tests.txt').open('w') as stream:
    for method,paths in [('test_every_DEFINED_test_is_actually_COLLECTED',targets),('test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE',[targets[1]])]:
        integrity.TESTS=Exact(paths)
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite([integrity.SuiteIntegrityTest(method)]))
        assert result.wasSuccessful()
        checks.append({'method':method,'run':result.testsRun,'scope':[str(p.relative_to(env.ROOT)) for p in paths]})
# Only the named historical probe source is read for AST authorship comparison;
# no current peer report or verdict is read.
author=m['test_authorship'];source=env.ROOT/author['source_path'];assert env.sha(source)==author['source_sha256']
a=ast.parse(source.read_text());b=ast.parse(targets[1].read_text())
for name in author['methods']:
    aa=[n for n in ast.walk(a) if isinstance(n,ast.FunctionDef) and n.name==name];bb=[n for n in ast.walk(b) if isinstance(n,ast.FunctionDef) and n.name==name]
    assert len(aa)==len(bb)==1
    assert ast.dump(aa[0],include_attributes=False)==ast.dump(bb[0],include_attributes=False)
record={'modules':records,'total':len(ids),'integrity_source':{'path':str(checker.relative_to(env.ROOT)),'sha256':env.sha(checker)},'checks':checks,'probe_authorship_ast_exact':author}
(env.HERE/'discovery.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'ordinary_unique_cases':len(ids),'module_counts':{n:r['discovered'] for n,r in records.items()},'named_integrity_checks':len(checks),'adopted_probe_ast_exact':True}))
