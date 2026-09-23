"""Only normal discovery and two unchanged integrity checks on three paths."""
import ast
import importlib
import importlib.util
import json
import sys
import unittest
sys.argv.append('--child')
import run_env as env

def flatten(suite):
    for value in suite:
        if isinstance(value, unittest.TestSuite): yield from flatten(value)
        else: yield value

names = ('test_console_escalations','test_restore_reach_review','test_restore_reach_transactions')
records, paths, all_ids = {}, [], []
for name in names:
    module = importlib.import_module('packages.spine.tests.'+name)
    path = env.sources['packages/spine/tests/'+name+'.py']; paths.append(path)
    tree = ast.parse(path.read_text())
    declared = [module.__name__+'.'+cls.name+'.'+method.name for cls in tree.body if isinstance(cls,ast.ClassDef)
        for method in cls.body if isinstance(method,ast.FunctionDef) and method.name.startswith('test')]
    collected = [t.id() for t in flatten(unittest.defaultTestLoader.loadTestsFromModule(module))]
    assert sorted(declared)==sorted(collected) and len(collected)==len(set(collected))
    all_ids += collected
    records[name] = {'defined':len(declared),'collected':len(collected),'ids':collected,'source_sha256':env.sha(path)}
assert len(all_ids)==len(set(all_ids))
checker = env.ROOT/'packages/spine/tests/test_suite_integrity.py'
assert env.sha(checker)=='126a6ebe5058226ef95ee0b5a549413cb42b38438d8e48a82a860c8e00bcbc01'
spec = importlib.util.spec_from_file_location('finite_restore_integrity',checker)
integrity=importlib.util.module_from_spec(spec);spec.loader.exec_module(integrity)
class OnlyNamed:
    def glob(self,pattern):
        assert pattern=='test*.py'
        return paths
integrity.TESTS=OnlyNamed()
methods=('test_every_DEFINED_test_is_actually_COLLECTED','test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE')
with (env.HERE/'integrity.txt').open('w') as stream:
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(integrity.SuiteIntegrityTest(n) for n in methods))
assert result.wasSuccessful()
before=ast.parse((env.PACKET.parent/'originals/packages/spine/tests/test_console_escalations.py').read_text())
after=ast.parse(env.sources['packages/spine/tests/test_console_escalations.py'].read_text())
setup=next(n for cls in before.body if isinstance(cls,ast.ClassDef) and cls.name=='Escalations' for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='setUpClass')
helper=next(n for n in after.body if isinstance(n,ast.FunctionDef) and n.name=='prepare_escalations_fixture')
assert [ast.dump(n,include_attributes=False) for n in setup.body[1:]]==[ast.dump(n,include_attributes=False) for n in helper.body]
record={'modules':records,'normal_unique_cases':len(all_ids),'finite_checks':list(methods),'passed_checks':result.testsRun,
    'checker_sha256':env.sha(checker),'paths':[str(p.relative_to(env.ROOT)) for p in paths],'fixture_body_ast_unchanged':True}
(env.HERE/'structure.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'normal_unique_cases':len(all_ids),'module_counts':{n:r['collected'] for n,r in records.items()},'finite_checks':result.testsRun}))
