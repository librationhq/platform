"""Freeze the single test import delta; no runtime edits or Git."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];V2=HERE.parent/'v2'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(V2/'source-manifest.json')=='49fa010fec4dd986d902fece90dc98b458c0325f2f18738da55ff93d48592d58'
parent=json.loads((V2/'source-manifest.json').read_text())
for t,e in (parent['historical_base_files']|parent['files']).items():
    assert sha(ROOT/e['candidate_path'])==e['candidate_sha256'],t
review=V2/'reviewer-one/REPORT.md'
assert sha(review)=='74fa631613e4e1b4bc0adf18a0a943d3f0156a6ac83ceaefc38a3b428190327c'
target='packages/spine/tests/test_report_visits.py'
before=ROOT/parent['files'][target]['candidate_path'];after=HERE/'files'/target
def methods(p):
    c=next(n for n in ast.parse(p.read_text()).body if isinstance(n,ast.ClassDef) and n.name=='ReportVisits')
    return {n.name:ast.dump(n,include_attributes=False) for n in c.body if isinstance(n,ast.FunctionDef)}
assert methods(before)==methods(after)
patch=HERE/'v3-only.patch'
assert not patch.exists()
patch.write_text(''.join(difflib.unified_diff(before.read_text().splitlines(keepends=True),
    after.read_text().splitlines(keepends=True),fromfile='a/'+target,tofile='b/'+target)))
work=HERE/'reconstruction';assert not work.exists()
p=work/target;p.parent.mkdir(parents=True);p.write_bytes(before.read_bytes())
r=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(patch)],cwd=work,capture_output=True,text=True)
(HERE/'reconstruction.txt').write_text(r.stdout+r.stderr)
assert r.returncode==0 and 'fuzz' not in r.stdout.lower() and 'offset' not in r.stdout.lower()
assert sha(p)==sha(after)
records={n:json.loads((HERE/n/'summary.json').read_text()) for n in ['baseline-01','discovery-01','pg-01']}
discovery={n:json.loads((HERE/n/'discovery.json').read_text()) for n in records}
assert discovery['baseline-01']['ordinary_visit_count']==32
assert len(discovery['baseline-01']['overlap'])==22
for n in ['discovery-01','pg-01']:
    assert discovery[n]['ordinary_visit_count']==10 and discovery[n]['ordinary_origin_count']==22
    assert not discovery[n]['overlap'] and all(discovery[n]['helper_identity'].values())
assert (records['pg-01']['run'],records['pg-01']['failures'],records['pg-01']['errors'])==(10,0,0)
assert records['pg-01']['container_absent'] and all(r['all_inputs_unchanged'] for r in records.values())
inputs=json.loads((HERE/'pg-01/inputs.json').read_text())['hashes']
assert all(sha(ROOT/n)==d for n,d in inputs.items())
evidence={}
for n in records:
    for p in (HERE/n).iterdir():
        if p.is_file():evidence[str(p.relative_to(HERE))]=sha(p)
for n in ['run.py','freeze.py','reconstruction.txt']:evidence[n]=sha(HERE/n)
files=dict(parent['files'])
files[target]={'candidate_path':str(after.relative_to(ROOT)),'candidate_sha256':sha(after),
               'previous_path':str(before.relative_to(ROOT)),'previous_sha256':sha(before)}
manifest={'status':'Frozen exchange-only v3 test-discovery cure; independent recheck owed',
    'parent':{str((V2/'source-manifest.json').relative_to(ROOT)):sha(V2/'source-manifest.json')},
    'historical_base_files':parent['historical_base_files'],'files':files,'own_targets':[target],
    'patches':{'v3-only.patch':sha(patch)},
    'refusal':{str(review.relative_to(ROOT)):sha(review)},'evidence':evidence,
    'scope':'One test module import/helper qualification only; unchanged v2 SQL and runtime. No migration/P0/current authority qualification.'}
(HERE/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
verification={'source_manifest_sha256':sha(HERE/'source-manifest.json'),
    'v3_only_patch_sha256':sha(patch),'test_report_visits_sha256':sha(after),
    'migration_sha256':files['db/migrations/0131_report_origins_do_not_move.sql']['candidate_sha256'],
    'all_parent_sources_verified_unchanged':True,'all_ReportVisits_method_bodies_AST_identical':True,
    'ordinary_discovery_before':32,'ordinary_discovery_after':10,'origin_module_unchanged_count':22,
    'discovered_overlap_after':0,'seven_named_helpers_same_objects':True,
    'actual_pg_methods':10,'failures':0,'errors':0,'zero_fuzz_reconstruction':True,
    'container_and_volumes_removed':True,'container_absent':True,'limits':manifest['scope']}
(HERE/'verification.json').write_text(json.dumps(verification,indent=2)+'\n')
print(json.dumps(verification,indent=2))
