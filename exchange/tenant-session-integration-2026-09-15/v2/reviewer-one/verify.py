"""Finite exact-source, patch, AST and unchanged-checker verification."""
import ast
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=PACKET.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=PACKET/'source-manifest.json'
assert sha(manifest)=='e0889aae147e2b16f4d4974a10c5d6649a2dae3e015bb40b8ffef256a8e68e06'
m=json.loads(manifest.read_text())
parent=json.loads((PACKET.parent/'source-manifest.json').read_text())
for p,h in m['parents'].items():assert sha(ROOT/p)==h,p
compiled=[]
for target,e in m['files'].items():
    assert sha(ROOT/e['candidate_path'])==e['candidate_sha256'],target
    if e.get('original_path'):assert sha(ROOT/e['original_path'])==e['original_sha256'],target
    if target.endswith('.py'):compile((ROOT/e['candidate_path']).read_text(),target,'exec');compiled.append(target)
assert len(m['files'])==59
preserved=[]
for target,e in parent['files'].items():
    if target not in m['own_targets']:
        assert e['candidate_sha256']==m['files'][target]['candidate_sha256'],target
        preserved.append(target)
patches={}
for name,entries in (('own-delta.patch',m['own_delta_files']),
                     ('candidate.patch',{t:m['files'][t] for t in m['cumulative_targets']})):
    assert sha(PACKET/name)==m['patches'][name]['sha256']
    dest=HERE/('reconstructed-'+name);assert not dest.exists();dest.mkdir()
    for target,e in entries.items():
        path=dest/target;path.parent.mkdir(parents=True,exist_ok=True)
        if e.get('original_path'):
            assert sha(ROOT/e['original_path'])==e['original_sha256']
            shutil.copyfile(ROOT/e['original_path'],path)
    proc=subprocess.run(['patch','-p1','--batch','--fuzz=0','-i',str(PACKET/name)],cwd=dest,capture_output=True,text=True)
    assert proc.returncode==0 and 'offset' not in (proc.stdout+proc.stderr).lower(),proc.stdout+proc.stderr
    for target,e in entries.items():assert sha(dest/target)==e['candidate_sha256'],target
    patches[name]={'sha256':sha(PACKET/name),'targets':len(entries),'exact':True,'stdout':proc.stdout,'stderr':proc.stderr}

entry=m['own_delta_files']['packages/spine/tests/test_notice_action_review.py']
old=ast.parse((ROOT/entry['original_path']).read_text())
new=ast.parse((ROOT/entry['candidate_path']).read_text())
class Qualify(ast.NodeTransformer):
    def visit_Name(self,node):
        if node.id=='ApprovalReview':return ast.Attribute(value=ast.Name(id='approval_fixture',ctx=ast.Load()),attr='ApprovalReview',ctx=node.ctx)
        return node
old_class=next(n for n in old.body if isinstance(n,ast.ClassDef))
new_class=next(n for n in new.body if isinstance(n,ast.ClassDef))
assert ast.dump(Qualify().visit(old_class),include_attributes=False)==ast.dump(new_class,include_attributes=False)
earlier=json.loads((HERE/'method-comparison.json').read_text())
for p,h in earlier['sources'].items():assert sha(ROOT/p)==h,p

# The child flag skips only Docker inventory in this read/import process.
# No test fixture is started here; the existing checker merely collects it.
sys.argv.extend(['--candidate','--child'])
import run_env as env
from packages.spine.tests import test_approval_review as approval
from packages.spine.tests import test_notice_action_review as notice
from packages.spine.tests import test_session_transactions as sessions
from packages.spine.tests import test_tenant_transaction as foundation
modules=[approval,notice,sessions,foundation]
def flatten(suite):
    for item in suite:
        if isinstance(item,unittest.TestSuite):yield from flatten(item)
        else:yield item
collected={module.__name__:[case.id() for case in flatten(unittest.defaultTestLoader.loadTestsFromModule(module))] for module in modules}
ids=[i for found in collected.values() for i in found]
assert [len(v) for v in collected.values()]==[15,18,5,29]
assert len(ids)==len(set(ids))==67
assert all(case.__class__.__module__==module.__name__ for module in modules for case in flatten(unittest.defaultTestLoader.loadTestsFromModule(module)))
checker=ROOT/'packages/spine/tests/test_suite_integrity.py'
assert sha(checker)=='126a6ebe5058226ef95ee0b5a549413cb42b38438d8e48a82a860c8e00bcbc01'
spec=importlib.util.spec_from_file_location('finite_integrity',checker)
integrity=importlib.util.module_from_spec(spec);spec.loader.exec_module(integrity)
class FiniteFiles:
    def glob(self,pattern):
        assert pattern=='test*.py'
        return iter(ROOT/m['files'][t]['candidate_path'] for t in m['own_targets'])
integrity.TESTS=FiniteFiles()
names=['test_every_DEFINED_test_is_actually_COLLECTED','test_NO_test_METHOD_is_DEFINED_TWICE',
       'test_NO_test_is_STRUCTURALLY_UNREACHABLE','test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL',
       'test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE']
text=io.StringIO()
result=unittest.TextTestRunner(stream=text,verbosity=2).run(unittest.TestSuite(integrity.SuiteIntegrityTest(n) for n in names))
assert result.testsRun==5 and result.wasSuccessful() and not result.skipped,text.getvalue()
assert sha(checker)=='126a6ebe5058226ef95ee0b5a549413cb42b38438d8e48a82a860c8e00bcbc01'
out={'manifest_sha256':sha(manifest),'selected_sources':59,'compiled_python':len(compiled),'preserved_parent_targets':preserved,
     'patches':patches,'notice_class_exact_after_module_qualification':True,
     'earlier_AST_checks_rebound_to_final_sources':True,'ordinary_ids':collected,
     'ordinary_unique_total':67,'imported_testcase_duplicates':0,
     'checker_sha256':sha(checker),'finite_checker_methods':5,'checker_output':text.getvalue(),
     'checker_scope':'only four named files, unchanged existing methods; not the full suite/oracle'}
(HERE/'source-verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ('selected_sources','compiled_python','ordinary_unique_total','imported_testcase_duplicates','finite_checker_methods')},indent=2))
