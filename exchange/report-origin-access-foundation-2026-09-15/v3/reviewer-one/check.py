"""Independent import-only replay of the original discovery predicate."""
import ast,hashlib,importlib.abc,importlib.util,json,subprocess,sys,tempfile,unittest
from pathlib import Path
OWN=Path(__file__).resolve().parent
SUBJECT=OWN.parent
ROOT=SUBJECT.parents[2]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'README.md':'6129178e8cb78e7b91a3c6ce418392f6f092006925e21480cc090a4981fada31','source-manifest.json':'4c62b0fac6e27eee12d45df001ebad252f1747e2f317035e57323908583ef678','v3-only.patch':'5f81334b72f9c3fddf1dec9c489cfbcf5906f3723757ea049a0d5b4967bf3d30'}
hashes={}
def verify(p,h):
    assert sha(p)==h,str(p)
    hashes[str(p.relative_to(ROOT))]=h
for n,h in expected.items():verify(SUBJECT/n,h)
m=json.loads((SUBJECT/'source-manifest.json').read_text())
parent_path=next(iter(m['parent']));verify(ROOT/parent_path,m['parent'][parent_path]);old=json.loads((ROOT/parent_path).read_text())
assert m['historical_base_files']==old['historical_base_files']
sources={}
for n,e in (m['historical_base_files']|m['files']).items():
    p=ROOT/e['candidate_path'];verify(p,e['candidate_sha256']);sources[n]=p
for n,h in m['evidence'].items():verify(SUBJECT/n,h)
target='packages/spine/tests/test_report_visits.py'
for n,e in m['files'].items():
    if n!=target:assert e==old['files'][n],n
before=ROOT/old['files'][target]['candidate_path'];after=sources[target]
verify(before,old['files'][target]['candidate_sha256'])
expected_text=before.read_text().replace('from packages.spine.tests.test_report_origin import ReportOrigin','from packages.spine.tests import test_report_origin as origin_fixtures')
for name in ('setUp','tearDown','report','run_copy','evidence','app','wait_locked'):
    expected_text=expected_text.replace(name+'=ReportOrigin.'+name,name+'=origin_fixtures.ReportOrigin.'+name)
assert expected_text==after.read_text()
def methods(p):
    cls=next(n for n in ast.parse(p.read_text()).body if isinstance(n,ast.ClassDef) and n.name=='ReportVisits')
    return {n.name:ast.dump(n,include_attributes=False) for n in cls.body if isinstance(n,ast.FunctionDef)}
assert methods(before)==methods(after)
with tempfile.TemporaryDirectory(prefix='patch-',dir=OWN) as temp:
    p=Path(temp)/target;p.parent.mkdir(parents=True);p.write_bytes(before.read_bytes())
    r=subprocess.run(['/usr/bin/patch','--batch','-p1','-i',str(SUBJECT/'v3-only.patch')],cwd=temp,capture_output=True,text=True)
    assert r.returncode==0 and 'fuzz' not in r.stdout.lower() and 'offset' not in r.stdout.lower()
    assert p.read_bytes()==after.read_bytes()
patch_output={'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        p=sources.get(fullname.replace('.','/')+'.py')
        return importlib.util.spec_from_file_location(fullname,p) if p else None
sys.meta_path.insert(0,Overlay())
from packages.spine.tests import test_report_visits as visits,test_report_origin as origin
# Extract the exact unchanged original method; do not invoke its PG setup/class.
prior=SUBJECT.parent/'v2/reviewer-one/probes.py'
tree=ast.parse(prior.read_text())
cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='IndependentAncestry')
method=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='test_default_module_discovery_does_not_duplicate_imported_fixture_cases')
method_source=ast.get_source_segment(prior.read_text(),method)
(OWN/'predicate-used.py').write_text(method_source+'\n')
observations={};namespace={'unittest':unittest,'visit_fixture':visits,'observations':observations}
exec(compile(ast.Module(body=[method],type_ignores=[]),str(prior),'exec'),namespace)
Replay=type('OriginalDiscoveryPredicate',(unittest.TestCase,),{method.name:namespace[method.name]})
with (OWN/'test.txt').open('w') as stream:
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Replay))
assert result.wasSuccessful() and result.testsRun==1

def flatten(s):
    for t in s:
        if isinstance(t,unittest.TestSuite):yield from flatten(t)
        else:yield t
visit_tests=list(flatten(unittest.defaultTestLoader.loadTestsFromModule(visits)))
origin_tests=list(flatten(unittest.defaultTestLoader.loadTestsFromModule(origin)))
helpers={n:getattr(visits.ReportVisits,n) is getattr(origin.ReportOrigin,n) for n in ('setUp','tearDown','report','run_copy','evidence','app','wait_locked')}
assert all(helpers.values()) and all(type(t) is visits.ReportVisits for t in visit_tests)
assert len(origin_tests)==22 and len(visit_tests)==10
assert not set(t.id() for t in visit_tests)&set(t.id() for t in origin_tests)
for module in tuple(sys.modules.values()):
    filename=getattr(module,'__file__',None)
    if filename:
        p=Path(filename).resolve()
        if p.is_relative_to(ROOT) and p.suffix=='.py':hashes[str(p.relative_to(ROOT))]=sha(p)
changes=[n for n,h in hashes.items() if sha(ROOT/n)!=h];assert not changes
summary={'original_predicate_source':str(prior.relative_to(ROOT)),'original_predicate_source_sha256':sha(prior),'predicate_byte_segment_sha256':sha(OWN/'predicate-used.py'),'run':1,'failures':len(result.failures),'errors':len(result.errors),'observations':observations,'visit_ids':[t.id() for t in visit_tests],'origin_ids':[t.id() for t in origin_tests],'helper_identity':helpers,'patch_output':patch_output,'test_method_AST_unchanged':True,'delta_only_import_and_seven_references':True,'unchanged_SQL_sha256':m['files']['db/migrations/0131_report_origins_do_not_move.sql']['candidate_sha256'],'maker_PG_summary':json.loads((SUBJECT/'pg-01/summary.json').read_text()),'inputs':hashes,'input_changes':changes,'scope':'Independent discovery-only replay; no database or Docker was started.'}
(OWN/'verification.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({'run':1,'failures':0,'errors':0,'discovery':observations['discovery'],'helpers':helpers,'input_changes':changes,'no_Docker':True}))
