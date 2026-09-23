"""Finite frozen-source reconstruction and four-module collection check. No DB."""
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PACKET = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
manifest = PACKET / 'source-manifest.json'
assert sha(manifest) == 'e0889aae147e2b16f4d4974a10c5d6649a2dae3e015bb40b8ffef256a8e68e06'
m = json.loads(manifest.read_text())
hashes = {str(manifest.relative_to(ROOT)): sha(manifest)}
sources = {}
for name, digest in m['parents'].items():
    assert sha(ROOT/name) == digest, name
    hashes[name] = digest
for target, entry in m['files'].items():
    path = ROOT/entry['candidate_path']
    assert sha(path) == entry['candidate_sha256'], target
    sources[target] = path
    hashes[entry['candidate_path']] = sha(path)
initial = json.loads((PACKET.parent/'source-manifest.json').read_text())
runtime = ['packages/spine/tenancy.py', 'packages/spine/api/db.py',
           'packages/spine/api/session.py', 'packages/spine/api/console_api.py']
for target in runtime:
    assert sources[target].read_bytes() == (ROOT/initial['files'][target]['candidate_path']).read_bytes()

reconstruction = []
for filename, entries in [('own-delta.patch', m['own_delta_files']),
                          ('candidate.patch', {t:m['files'][t] for t in m['cumulative_targets']})]:
    patch = PACKET/filename
    hashes[str(patch.relative_to(ROOT))] = sha(patch)
    assert sha(patch) == m['patches'][filename]['sha256']
    work = Path(tempfile.mkdtemp(prefix='tenant-session-v2-r3-reconstruct-', dir='/private/tmp'))
    for target, entry in entries.items():
        out = work/target
        out.parent.mkdir(parents=True, exist_ok=True)
        if entry.get('original_path'):
            original = ROOT/entry['original_path']
            assert sha(original) == entry['original_sha256'], target
            hashes[entry['original_path']] = sha(original)
            shutil.copyfile(original, out)
    completed = subprocess.run(['patch', '--batch', '--fuzz=0', '-p1', '-i', str(patch)],
                               cwd=work, capture_output=True, text=True)
    (HERE/(filename+'.reconstruction.txt')).write_text(completed.stdout+completed.stderr)
    assert completed.returncode == 0, completed.stdout+completed.stderr
    assert 'offset' not in completed.stdout.lower() and 'fuzz' not in completed.stdout.lower()
    actual = {str(p.relative_to(work)) for p in work.rglob('*') if p.is_file()}
    assert actual == set(entries), (actual, set(entries))
    for target, entry in entries.items():
        assert sha(work/target) == entry['candidate_sha256'], target
    reconstruction.append({'patch':filename, 'targets':len(entries), 'zero_fuzz':True,
                           'actual_output_hashes_match':True, 'owned_temporary_path':str(work)})

def tree(target, original=False):
    entry=m['own_delta_files'][target]
    return ast.parse((ROOT/entry['original_path' if original else 'candidate_path']).read_text())
def cls(t, name):
    return next(n for n in t.body if isinstance(n,ast.ClassDef) and n.name==name)
def method(c, name):
    return next(n for n in c.body if isinstance(n,ast.FunctionDef) and n.name==name)
dump=lambda n:ast.dump(n,include_attributes=False)
approval='packages/spine/tests/test_approval_review.py'
old,new=tree(approval,True),tree(approval)
oc,nc=cls(old,'ApprovalReview'),cls(new,'ApprovalReview')
seed=next(n for n in new.body if isinstance(n,ast.FunctionDef) and n.name=='prepare_approval_review_fixture')
assert [dump(n) for n in method(oc,'setUpClass').body[1:]]==[dump(n) for n in seed.body[1:]]
assert [dump(n) for n in oc.body if getattr(n,'name',None)!='setUpClass']==[dump(n) for n in nc.body if getattr(n,'name',None)!='setUpClass']
session='packages/spine/tests/test_session_transactions.py'
oc,nc=cls(tree(session,True),'SessionTransactions'),cls(tree(session),'SessionTransactions')
assert [dump(n) for n in oc.body if not (isinstance(n,ast.Assign) and any(isinstance(v,ast.Name) and v.id=='setUpClass' for v in n.targets))]==[dump(n) for n in nc.body if getattr(n,'name',None)!='setUpClass']
for c in (cls(new,'ApprovalReview'),nc):
    assert [dump(n) for n in method(c,'setUpClass').body]==[dump(n) for n in ast.parse('db_util.start_db()\nprepare_approval_review_fixture(cls)').body]
class Unqualify(ast.NodeTransformer):
    def visit_Attribute(self,node):
        if isinstance(node.value,ast.Name) and node.value.id=='approval_fixture' and node.attr=='ApprovalReview':
            return ast.copy_location(ast.Name(id='ApprovalReview',ctx=node.ctx),node)
        return self.generic_visit(node)
notice='packages/spine/tests/test_notice_action_review.py'
assert dump(cls(tree(notice,True),'NoticeActionReview'))==dump(Unqualify().visit(cls(tree(notice),'NoticeActionReview')))

class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        p=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,p) if p else None
sys.meta_path.insert(0,Overlay())
def flatten(suite):
    for value in suite:
        if isinstance(value,unittest.TestSuite):yield from flatten(value)
        else:yield value
inventory=[]
for target in m['own_targets']:
    name=target[:-3].replace('/','.')
    module=importlib.import_module(name)
    path=sources[target]
    defined={name+'.'+c.name+'.'+f.name for c in ast.parse(path.read_text()).body
             if isinstance(c,ast.ClassDef) for f in c.body
             if isinstance(f,ast.FunctionDef) and f.name.startswith('test')}
    loaded=list(flatten(unittest.defaultTestLoader.loadTestsFromModule(module)))
    ids=[t.id() for t in loaded]
    assert set(ids)==defined and len(ids)==len(defined), (target,defined,ids)
    assert all(type(t).__module__==name for t in loaded)
    inventory.append({'target':target,'defined':len(defined),'loaded':len(ids),
                      'foreign':[],'ids':ids})
assert sum(r['loaded'] for r in inventory)==67
assert len({i for r in inventory for i in r['ids']})==67

instrument=ROOT/'packages/spine/tests/test_suite_integrity.py'
assert sha(instrument)=='126a6ebe5058226ef95ee0b5a549413cb42b38438d8e48a82a860c8e00bcbc01'
hashes[str(instrument.relative_to(ROOT))]=sha(instrument)
spec=importlib.util.spec_from_file_location('bounded_integrity_successor',instrument)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class FourFiles:
    def glob(self,pattern):
        assert pattern=='test*.py'
        return [sources[t] for t in m['own_targets']]
module.TESTS=FourFiles()
methods=['test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE',
         'test_every_DEFINED_test_is_actually_COLLECTED']
with (HERE/'structural-successor.txt').open('w') as stream:
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(
        unittest.TestSuite(module.SuiteIntegrityTest(n) for n in methods))
record={'manifest_sha256':sha(manifest),'selected_source_count':len(sources),
        'reconstruction':reconstruction,'runtime_bytes_unchanged':runtime,
        'exact_setup_body_extracted':True,'real_start_db_once_per_class':True,
        'notice_class_exact_after_identifier_projection':True,'inventory':inventory,
        'ordinary_unique_count':67,'integrity_methods':methods,'integrity_run':result.testsRun,
        'integrity_failures':len(result.failures),'integrity_errors':len(result.errors),
        'input_changes':[n for n,d in hashes.items() if sha(ROOT/n)!=d],
        'scope':'Four explicitly named modules only; no test bodies, DB or whole scanner/oracle.',
        'probe_sha256':sha(Path(__file__)),'inputs':hashes}
(HERE/'source-and-discovery.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:record[k] for k in ('selected_source_count','ordinary_unique_count','integrity_run','integrity_failures','integrity_errors','input_changes')},indent=2))
assert not record['input_changes']
raise SystemExit(0 if result.wasSuccessful() else 1)
