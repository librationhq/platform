"""Bind this three-target delta; reconstruct it without Git or a product edit."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base_path=ROOT/'exchange/correction-staging-receipt-2026-09-15/source-manifest.json'
assert sha(base_path)=='6c1522ef744daf1cb8b224074c6ada1438beec60353c8d24315455fdf7a233dd'
base=json.loads(base_path.read_text())
for target,entry in base['files'].items():
    assert sha(ROOT/entry['candidate_path'])==entry['candidate_sha256'],target
targets=['db/migrations/0131_report_origins_do_not_move.sql',
         'packages/spine/tests/test_console.py','packages/spine/tests/test_report_origin.py']
files={}; diff=[]
for target in targets:
    before=ROOT/target; after=HERE/'files'/target
    old=before.read_text() if before.exists() else ''
    diff.extend(difflib.unified_diff(old.splitlines(keepends=True),
        after.read_text().splitlines(keepends=True),
        fromfile='a/'+target if before.exists() else '/dev/null',tofile='b/'+target))
    files[target]={'candidate_path':str(after.relative_to(ROOT)),
                   'candidate_sha256':sha(after),
                   'source_sha256':sha(before) if before.exists() else None}
(HERE/'own-delta.patch').write_text(''.join(diff))
work=HERE/'reconstruction'
assert not work.exists(), 'Keep prior reconstruction evidence'
work.mkdir()
for target,entry in files.items():
    if entry['source_sha256']:
        p=work/target; p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes((ROOT/target).read_bytes())
result=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(HERE/'own-delta.patch')],
                      cwd=work,capture_output=True,text=True)
(HERE/'reconstruction.txt').write_text(result.stdout+result.stderr)
assert result.returncode==0
assert 'fuzz' not in result.stdout.lower() and 'offset' not in result.stdout.lower()
assert all(sha(work/t)==e['candidate_sha256'] for t,e in files.items())

def methods(path):
    tree=ast.parse(path.read_text())
    c=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='ReportOrigin')
    return {n.name:ast.dump(n,include_attributes=False) for n in c.body if isinstance(n,ast.FunctionDef)}
previous=methods(HERE/'candidate-03/test_report_origin.py')
final=methods(HERE/'files/packages/spine/tests/test_report_origin.py')
assert all(final.get(n)==code for n,code in previous.items())
new=sorted(set(final)-set(previous))
assert new==['test_deleted_uuid_is_not_reusable_in_another_tenant',
             'test_uncommitted_birth_then_delete_cannot_lose_its_reservation']
evidence={}
for name in ['run.py','freeze.py','fixtures/legacy-before-origin.sql',
             'baseline-01/summary.json','baseline-02/summary.json','baseline-02/pg.txt',
             'baseline-02/test_report_origin.py',
             'baseline-03/summary.json','baseline-03/pg.txt','baseline-03/test_report_origin.py',
             'baseline-03/run.py','candidate-01/summary.json','candidate-01/pg.txt',
             'candidate-01/0131_report_origins_do_not_move.sql',
             'candidate-02/summary.json','candidate-02/pg.txt','candidate-02/test_report_origin.py',
             'candidate-02/0131_report_origins_do_not_move.sql','candidate-02/run.py',
             'candidate-03/inputs.json','candidate-03/summary.json','candidate-03/pg.txt',
             'candidate-03/test_report_origin.py','candidate-03/run.py',
             'candidate-04/inputs.json','candidate-04/summary.json','candidate-04/pg.txt',
             'reconstruction.txt']:
    evidence[name]=sha(HERE/name)
numbering=ROOT/'exchange/migration-numbering-successor-2026-09-15/source-manifest.json'
assert sha(numbering)=='6725aad0474ae044210ee4ded8d1cd2e2bfc9040ee6323eab11245ece1e7e7ed'
manifest={'status':'Frozen exchange-only three-target candidate; maker evidence, independent reviews owed',
    'base':{str(base_path.relative_to(ROOT)):sha(base_path)},
    'historical_base_files':base['files'],
    'numbering_reference_only':{str(numbering.relative_to(ROOT)):sha(numbering)},
    'files':files,'own_targets':targets,'patches':{'own-delta.patch':sha(HERE/'own-delta.patch')},
    'evidence':evidence,
    'scope':'0131 tested as isolated component after historical128 through approved aliases. Not a gapless migration/P0 or numbered67 composition qualification.'}
(HERE/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
verification={'source_manifest_sha256':sha(HERE/'source-manifest.json'),
    'own_delta_sha256':sha(HERE/'own-delta.patch'),'own_targets':len(files),
    'all_60_historical_candidate_bindings_verified':True,'zero_fuzz_reconstruction':True,
    'reconstructed_sources_match':True,'source_sql_sha256':files[targets[0]]['candidate_sha256'],
    'baseline_03':{'methods':3,'failures':3,'errors':0},
    'candidate_03':{'methods':25,'failures':0,'errors':0},
    'candidate_04':{'methods':2,'failures':0,'errors':0},
    'previous_20_own_methods_ast_unchanged_in_final_source':True,
    'final_additions':new,
    'total_distinct_methods':27,'split':{'new_identity_ancestry':22,'maintained_console':5},
    'limits':manifest['scope']}
(HERE/'verification.json').write_text(json.dumps(verification,indent=2)+'\n')
print(json.dumps(verification,indent=2))
