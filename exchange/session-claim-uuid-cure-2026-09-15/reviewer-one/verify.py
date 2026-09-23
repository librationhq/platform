"""Exact two-file delta and finite ordinary-test structural recheck."""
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

HERE=Path(__file__).resolve().parent;PACKET=HERE.parent;ROOT=PACKET.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pins={'README.md':'0869e732c4c16f12fd66e107c5a1a498fdb8a86ffca7aa148ff92401818617a5',
      'source-manifest.json':'3d892b17e7840cd252c744a29bfb51bf85dfb848a88d06c527da18415a3e1e7a',
      'candidate.patch':'4ed9afab41eb42c5ef5d3f06f1835433375643440482cebcbd9554062dea1048',
      'FREEZE.json':'30dab09c00a46200e8f069642b48b334f6d53260aba3cc380be30c322a5592cc'}
for p,h in pins.items():assert sha(PACKET/p)==h,p
m=json.loads((PACKET/'source-manifest.json').read_text())
freeze=json.loads((PACKET/'FREEZE.json').read_text())
for p,h in freeze['files'].items():assert sha(PACKET/p)==h,p
parent_path=ROOT/'exchange/tenant-session-integration-2026-09-15/v2/source-manifest.json'
assert sha(parent_path)=='e0889aae147e2b16f4d4974a10c5d6649a2dae3e015bb40b8ffef256a8e68e06'
parent=json.loads(parent_path.read_text());compiled=0;preserved=[]
for target,e in m['files'].items():
    assert sha(ROOT/e['candidate_path'])==e['candidate_sha256'],target
    if target.endswith('.py'):compile((ROOT/e['candidate_path']).read_text(),target,'exec');compiled+=1
for target,e in parent['files'].items():
    if target!='packages/spine/api/session.py':
        assert m['files'][target]['candidate_sha256']==e['candidate_sha256'],target
        preserved.append(target)
assert len(m['files'])==60 and len(preserved)==58
session_entry=m['files']['packages/spine/api/session.py']
old=ROOT/session_entry['original_path'];new=ROOT/session_entry['candidate_path']
assert sha(old)==session_entry['original_sha256']
old_tree=ast.parse(old.read_text());new_tree=ast.parse(new.read_text())
fn=next(n for n in new_tree.body if isinstance(n,ast.FunctionDef) and n.name=='_read_operator')
body=fn.body[0].body
assert ast.unparse(body[0])=='assert_tenant_transaction(cur, tenant_id)'
assert ast.unparse(body[1])=='canonical_operator_id = str(uuid.UUID(str(operator_id)))'
del body[1]
assert isinstance(body[1],ast.Expr)
body[1].value.args[1].elts[1]=ast.Name(id='operator_id',ctx=ast.Load())
assert ast.dump(old_tree,include_attributes=False)==ast.dump(new_tree,include_attributes=False)
assert [n.value for n in ast.walk(ast.parse(old.read_text())) if isinstance(n,ast.Constant) and isinstance(n.value,str)]==[n.value for n in ast.walk(ast.parse(new.read_text())) if isinstance(n,ast.Constant) and isinstance(n.value,str)]
reconstructed={}
targets=['packages/spine/api/session.py','packages/spine/tests/test_session_claim_uuid.py']
for patch_name,selected in (('candidate.patch',targets),('runtime-delta.patch',targets[:1])):
    assert sha(PACKET/patch_name)==m['patches'][patch_name]
    dest=HERE/('reconstructed-'+patch_name);assert not dest.exists();dest.mkdir()
    for t in selected:
        p=dest/t;p.parent.mkdir(parents=True,exist_ok=True)
        if m['files'][t].get('original_path'):shutil.copyfile(ROOT/m['files'][t]['original_path'],p)
    result=subprocess.run(['patch','-p1','--batch','--fuzz=0','-i',str(PACKET/patch_name)],cwd=dest,capture_output=True,text=True)
    assert result.returncode==0 and 'offset' not in (result.stdout+result.stderr).lower(),result.stdout+result.stderr
    for t in selected:assert sha(dest/t)==m['files'][t]['candidate_sha256'],t
    reconstructed[patch_name]={'exact':True,'targets':len(selected),'stdout':result.stdout,'stderr':result.stderr}

sys.argv.extend(['--candidate','--child'])
import run_env as env
from packages.spine.tests import test_session_claim_uuid as subject
def flatten(suite):
    for case in suite:
        if isinstance(case,unittest.TestSuite):yield from flatten(case)
        else:yield case
cases=list(flatten(unittest.defaultTestLoader.loadTestsFromModule(subject)))
assert len(cases)==len({c.id() for c in cases})==14
assert all(c.__class__.__module__==subject.__name__ for c in cases)
checker=ROOT/'packages/spine/tests/test_suite_integrity.py'
assert sha(checker)=='126a6ebe5058226ef95ee0b5a549413cb42b38438d8e48a82a860c8e00bcbc01'
spec=importlib.util.spec_from_file_location('finite_integrity',checker);integrity=importlib.util.module_from_spec(spec);spec.loader.exec_module(integrity)
class OneFile:
    def glob(self,pattern):
        assert pattern=='test*.py'
        return iter([ROOT/m['files'][targets[1]]['candidate_path']])
integrity.TESTS=OneFile()
names=['test_every_DEFINED_test_is_actually_COLLECTED','test_NO_test_METHOD_is_DEFINED_TWICE','test_NO_test_is_STRUCTURALLY_UNREACHABLE','test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL','test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE']
stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(integrity.SuiteIntegrityTest(n) for n in names))
assert result.testsRun==5 and result.wasSuccessful() and not result.skipped,stream.getvalue()
out={'pins':pins,'selected_sources':60,'compiled_python':compiled,'preserved_parent_targets':preserved,
     'sole_runtime_change_after_guard':'canonical operator SQL parameter','remaining_complete_AST_identical':True,
     'production_string_constants_unchanged':True,'patches':reconstructed,
     'maker_freeze_bindings_verified':len(freeze['files']),'ordinary_ids':[c.id() for c in cases],
     'checker_sha256':sha(checker),'five_finite_checker_methods':stream.getvalue(),
     'peer_report_source_basis_not_read':'exchange/tenant-session-integration-2026-09-15/reviewer-three/REPORT.md'}
(HERE/'source-verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ('selected_sources','compiled_python','remaining_complete_AST_identical','production_string_constants_unchanged','maker_freeze_bindings_verified')},indent=2))
