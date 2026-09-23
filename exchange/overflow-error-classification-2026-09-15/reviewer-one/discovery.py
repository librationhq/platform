"""Ordinary discovery of exactly the new test module, without a database."""
import ast,importlib,json,sys,unittest
sys.argv.extend(['--candidate','--child'])
import run_env as env
name='packages.spine.tests.test_overflow_error_classification';module=importlib.import_module(name)
path=env.sources[name.replace('.','/')+'.py']
def flat(s):
    for t in s:
        if isinstance(t,unittest.TestSuite):yield from flat(t)
        else:yield t
loaded=list(flat(unittest.defaultTestLoader.loadTestsFromModule(module)));ids=[t.id() for t in loaded]
expected=[name+'.'+c.name+'.'+f.name for c in ast.parse(path.read_text()).body if isinstance(c,ast.ClassDef) for f in c.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test')]
assert sorted(ids)==sorted(expected);assert len(ids)==len(set(ids))==7
assert all(type(t).__module__==name for t in loaded)
(env.HERE/'discovery.json').write_text(json.dumps({'path':str(path.relative_to(env.ROOT)),'sha256':env.sha(path),'ordinary_unique_tests':len(ids),'ids':ids,'scope':'Exact new module only; no fixture started, checker, gate or repository scan.'},indent=2)+'\n')
print(json.dumps({'ordinary_unique_tests':len(ids),'no_foreign_testcase_discovery':True}))
