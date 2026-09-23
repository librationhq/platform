"""Freeze and reconstruct only the explicit source union; never touch product."""
import difflib
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=ROOT/'exchange/terminal-hold-invariants-2026-09-15/state-candidate'
OWN=(
 'packages/spine/criteria/people.py','packages/spine/notify/confession.py',
 'packages/spine/notify/compose.py','packages/spine/notify/send.py',
 'packages/spine/correction_origin.py','packages/spine/tests/test_correction_origin.py',
 'packages/spine/tests/test_c1c_uuid_identity.py','db/migrations/0127_correction_snapshot_origin.sql',
)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
assert not (HERE/'source-manifest.json').exists(),'Frozen manifest already exists'
assert sha(BASE/'source-manifest.json')=='c7cfbd5115b9b2b1df9042c5fda0e3bdf32c8698800ce8b8645b243df53a79a8'
assert sha(BASE/'candidate.patch')=='c4462c1c07093cafbb37168a7429b30b2032e0804751b1aa72b5e1c05b609adb'
base=json.loads((BASE/'source-manifest.json').read_text())
files={}
for target,item in base['files'].items():
    candidate=ROOT/item['candidate_path']
    assert sha(candidate)==item['candidate_sha256'],target
    original=ROOT/target
    assert (sha(original) if original.exists() else None)==item['source_sha256'],target
    files[target]={**item,'delta_base_sha256':item['candidate_sha256']}
for target in OWN:
    candidate=HERE/'files'/target
    original=ROOT/target
    predecessor=ROOT/base['files'][target]['candidate_path'] if target in base['files'] else original
    recorded=HERE/'predecessor'/target
    if recorded.exists(): assert sha(recorded)==sha(predecessor),('predecessor changed',target)
    files[target]=dict(candidate_path=str(candidate.relative_to(ROOT)),candidate_sha256=sha(candidate),
        source_sha256=sha(original) if original.exists() else None,
        delta_base_sha256=sha(predecessor) if predecessor.exists() else None)
assert len(files)==45

def diff(target,before,after):
    return ''.join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),
        fromfile='a/'+target if before else '/dev/null',tofile='b/'+target))
cumulative='';narrow=''
for target,item in sorted(files.items()):
    actual=ROOT/target
    before=actual.read_text() if actual.exists() else ''
    after=(ROOT/item['candidate_path']).read_text()
    cumulative+=diff(target,before,after)
    if target in OWN:
        prior=ROOT/base['files'][target]['candidate_path'] if target in base['files'] else actual
        narrow+=diff(target,prior.read_text() if prior.exists() else '',after)
(HERE/'candidate.patch').write_text(cumulative)
(HERE/'origin-only.patch').write_text(narrow)

def reconstruct(kind,targets,patch):
    with tempfile.TemporaryDirectory(prefix='reconstruct-'+kind+'-',dir=HERE) as directory:
        checkout=Path(directory)
        for target in targets:
            out=checkout/target;out.parent.mkdir(parents=True,exist_ok=True)
            source=ROOT/target
            if kind=='narrow' and target in base['files']:
                source=ROOT/base['files'][target]['candidate_path']
            if source.exists():shutil.copyfile(source,out)
        result=subprocess.run(['patch','-s','-p1','--batch','-d',str(checkout),'-i',str(patch)],
            text=True,capture_output=True)
        assert result.returncode==0,(kind,result.stdout,result.stderr)
        for target in targets:
            assert sha(checkout/target)==files[target]['candidate_sha256'],(kind,target)
    return dict(targets=len(targets),exact=True,patch_sha256=sha(patch))
reconstruction=dict(cumulative=reconstruct('cumulative',list(files),HERE/'candidate.patch'),
                    narrow=reconstruct('narrow',OWN,HERE/'origin-only.patch'))
proof=json.loads((HERE/'qualified-pg-result.json').read_text())
assert (proof['methods'],proof['errors'],proof['failures'])==(53,0,0)
for item in files.values():
    assert proof['source_bindings'][item['candidate_path']]==item['candidate_sha256']
dependencies={key:value for key,value in proof['source_bindings'].items()
              if not key.startswith('exchange/')}
manifest=dict(format='correction-audience-anchor-candidate/v1',base_manifest_sha256=sha(BASE/'source-manifest.json'),
    base_patch_sha256=sha(BASE/'candidate.patch'),own_targets=list(OWN),files=files,
    dependencies=dependencies,migration_bootstrap=base['migration_bootstrap'],
    candidate_patch_sha256=sha(HERE/'candidate.patch'),origin_only_patch_sha256=sha(HERE/'origin-only.patch'))
(HERE/'source-manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
(HERE/'reconstruction.json').write_text(json.dumps(reconstruction,indent=2,sort_keys=True)+'\n')
print(json.dumps(dict(targets=len(files),own_targets=len(OWN),manifest_sha256=sha(HERE/'source-manifest.json'),
    **reconstruction),indent=2))
