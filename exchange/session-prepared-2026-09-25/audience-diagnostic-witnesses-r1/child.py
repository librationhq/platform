from pathlib import Path
import importlib.util,json,sys,types,unittest
workspace,product,test_file,selector=sys.argv[1:]
sys.path.insert(0,workspace)
name='packages.spine.notify.audience_delta'
module=types.ModuleType(name);module.__file__=product;module.__package__='packages.spine.notify'
sys.modules[name]=module
exec(compile(Path(product).read_text(),product,'exec'),module.__dict__)
spec=importlib.util.spec_from_file_location('audience_contract_witnesses',test_file)
witnesses=importlib.util.module_from_spec(spec);spec.loader.exec_module(witnesses)
loader=unittest.TestLoader()
suite=loader.loadTestsFromModule(witnesses) if selector=='all' else loader.loadTestsFromName(selector,witnesses)
count=suite.countTestCases()
result=unittest.TextTestRunner(verbosity=2).run(suite)
print(json.dumps({'discovered':count,'run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'success':result.wasSuccessful()}),flush=True)
raise SystemExit(0 if result.wasSuccessful() else 1)
