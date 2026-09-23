"""Build a finite four-target delta and verify its 58-target source composition."""
from pathlib import Path
import ast
import difflib
import hashlib
import json
import shutil
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base_path=ROOT/'exchange/console-server-composition-2026-09-15/v3/source-manifest.json'
assert sha(base_path)=='de40bef4ba3ff5520ef27b154617ee5acdce98fd48d36dd01508e06b9352a8de'
base=json.loads(base_path.read_text())
own=['db/migrations/0128_fold_outcomes_keep_their_actual_source.sql',
     'packages/spine/store/fold.py','packages/spine/store/fold_receipts.py',
     'packages/spine/tests/test_fold_receipts.py']
files={k:dict(v) for k,v in base['files'].items()}
for target in own:
    assert target not in files
    p=HERE/'files'/target
    files[target]={'candidate_path':str(p.relative_to(ROOT)),'candidate_sha256':sha(p),
                  'source_sha256':sha(ROOT/target) if (ROOT/target).exists() else None,
                  'composition':'shared-fold-receipt-own-delta'}
assert len(files)==58
for target,item in files.items():
    assert '..' not in Path(target).parts and not Path(target).is_absolute()
    p=ROOT/item['candidate_path'];assert sha(p)==item['candidate_sha256'],target
    old=ROOT/target
    assert (sha(old) if old.exists() else None)==item['source_sha256'],target
    if p.suffix=='.py':ast.parse(p.read_text(),filename=target)
def patch_for(targets):
    chunks=[]
    for target in sorted(targets):
        item=files[target];old=ROOT/target;new=ROOT/item['candidate_path']
        chunks.extend(difflib.unified_diff(old.read_text().splitlines(keepends=True) if old.exists() else [],
            new.read_text().splitlines(keepends=True),
            fromfile='a/'+target if old.exists() else '/dev/null',tofile='b/'+target))
    return ''.join(chunks)
for name,targets in [('own-delta.patch',own),('candidate.patch',files)]:
    p=HERE/name
    assert not p.exists(),'Freeze output already exists'
    p.write_text(patch_for(targets))
reconstruction={}
for name,targets in [('own-delta.patch',own),('candidate.patch',files)]:
    with tempfile.TemporaryDirectory(prefix='libration-fold-receipt-patch-') as directory:
        work=Path(directory)
        for target in targets:
            if (ROOT/target).exists():
                dest=work/target;dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/target,dest)
        result=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(HERE/name)],
            cwd=work,text=True,capture_output=True)
        (HERE/(name+'.reconstruction.txt')).write_text(result.stdout+result.stderr)
        assert result.returncode==0,(name,result.stdout,result.stderr)
        assert 'offset' not in result.stdout.lower() and 'fuzz' not in result.stdout.lower()
        assert all(sha(work/t)==files[t]['candidate_sha256'] for t in targets)
        reconstruction[name]={'exit_code':0,'targets':len(targets),'offsets':0,'fuzz':0,
                              'all_result_hashes_match':True,'temporary_tree_removed':True}
inputs=json.loads((HERE/'candidate-01/inputs.json').read_text())
assert all(sha(ROOT/p)==digest for p,digest in inputs.items())
callers=['packages/spine/worker.py','packages/spine/notify/correction.py',
         'packages/spine/store/anchor.py','packages/spine/intake/damper.py',
         'packages/spine/api/console_api.py','packages/spine/proof/export.py',
         'packages/spine/store/envelope.py','packages/spine/tenancy.py',
         'db/migrations/0001_tenants_and_rls.sql','db/migrations/0002_sealed_store.sql',
         'db/migrations/0116_the_role_that_rls_binds.sql']
manifest={'status':'Frozen exchange-only candidate; no enactment, deployment or approval claim',
 'base':{str(base_path.relative_to(ROOT)):sha(base_path)},
 'own_targets':own,'files':files,
 'runtime_evidence_inputs':{str((HERE/'candidate-01/inputs.json').relative_to(ROOT)):sha(HERE/'candidate-01/inputs.json')},
 'finite_caller_schema_reads':{p:sha(ROOT/p) for p in callers},
 'patches':{p:sha(HERE/p) for p in ['own-delta.patch','candidate.patch']},
 'freeze_script_sha256':sha(Path(__file__))}
predecessor=HERE.parent/'source-manifest.json'
assert sha(predecessor)=='e7216fbc89d19be416e7408b8bebd601e2f64eb51730b5fcf97c8ecfd1726efe'
manifest['predecessor']={str(predecessor.relative_to(ROOT)):sha(predecessor)}
initial=json.loads((ROOT/'exchange/console-server-composition-2026-09-15/source-manifest.json').read_text())
changed=[p for p in base['files'] if base['files'][p]['candidate_sha256']!=initial['files'][p]['candidate_sha256']]
assert len(changed)==3 and all(p.startswith('packages/spine/tests/') for p in changed)
manifest['parent_test_only_changes']=changed
narrow=[]
for target in sorted(own):
    old=HERE.parent/'files'/target;new=HERE/'files'/target
    narrow.extend(difflib.unified_diff(old.read_text().splitlines(keepends=True),new.read_text().splitlines(keepends=True),fromfile='a/'+target,tofile='b/'+target))
(HERE/'v2-only.patch').write_text(''.join(narrow))
with tempfile.TemporaryDirectory(prefix='libration-fold-receipt-v2-patch-') as directory:
    work=Path(directory)
    for target in own:
        dest=work/target;dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(HERE.parent/'files'/target,dest)
    result=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(HERE/'v2-only.patch')],cwd=work,text=True,capture_output=True)
    (HERE/'v2-only.patch.reconstruction.txt').write_text(result.stdout+result.stderr)
    assert result.returncode==0 and 'offset' not in result.stdout.lower() and 'fuzz' not in result.stdout.lower()
    assert all(sha(work/t)==files[t]['candidate_sha256'] for t in own)
    reconstruction['v2-only.patch']={'exit_code':0,'targets':len(own),'offsets':0,'fuzz':0,'all_result_hashes_match':True,'temporary_tree_removed':True}
manifest['patches']['v2-only.patch']=sha(HERE/'v2-only.patch')
(HERE/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
verification={'source_manifest_sha256':sha(HERE/'source-manifest.json'),
 'own_runtime':{p:files[p]['candidate_sha256'] for p in own},
 'reconstruction':reconstruction,'finite_python_ast_parse':'pass',
 'test_runs':{name:{'summary_sha256':sha(HERE/name/'summary.json'),
                  'log_sha256':sha(HERE/name/'pg.txt'),
                  **json.loads((HERE/name/'summary.json').read_text())}
              for name in ['candidate-01']},
 'notes':['Frozen v1 remains preserved; its later retro-link red is recorded separately.',
          '38-case run: 30 maintained/new methods plus eight unchanged fold compatibility methods.',
          'Parent server54v3 differs from the initial server54 only in three test fixtures, verified separately.',
          'Immediate constraint override and source cleanup before fold transaction commit are measured atomic refusals, not supported successful modes.',
          'No full oracle, HTTP/access grant/provider/exported-proof or production SLO qualification.']}
(HERE/'verification.json').write_text(json.dumps(verification,indent=2)+'\n')
print(json.dumps({'manifest':sha(HERE/'source-manifest.json'),'verification':sha(HERE/'verification.json'),
                  'patches':manifest['patches'],'own':verification['own_runtime']},indent=2))
