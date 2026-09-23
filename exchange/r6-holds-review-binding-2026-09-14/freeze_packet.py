"""Bind and reconstruct a finite candidate; never modify actual source paths."""
from pathlib import Path
import difflib,hashlib,json,subprocess,tempfile,shutil
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
BASE=ROOT/'exchange/r6-freeze-review-binding-2026-09-14/composition-v2'
hash_bytes=lambda b:hashlib.sha256(b).hexdigest()
hash_file=lambda p:hash_bytes(p.read_bytes())
assert hash_file(BASE/'candidate.patch')=='311ff185c750d2a26f6f90155d6f3f15b843398242b12547c59beaae44b342fe'
assert hash_file(BASE/'source-manifest.json')=='2cd0f4a05434b9a9e8162ec507d540ace99589d44f4a063e2a26fecc82fbc32b'
base=json.loads((BASE/'source-manifest.json').read_text())
own=sorted(str(p.relative_to(HERE/'files')) for p in (HERE/'files').rglob('*') if p.is_file())
expected={'packages/spine/api/console_api.py','packages/spine/console/holds_review.py','packages/spine/escalation.py','packages/spine/notify/lifecycle.py','packages/spine/protect.py','packages/spine/tests/test_console_holds.py','packages/spine/tests/test_holds_review.py','packages/spine/tests/test_reason_visible.py'}
assert set(own)==expected
files=dict(base['files']);delta=[]
for name in own:
    original=ROOT/name
    before=ROOT/base['files'][name]['candidate_path'] if name in base['files'] else original
    before_bytes=before.read_bytes() if before.exists() else b''
    after=HERE/'files'/name
    delta.extend(difflib.unified_diff(before_bytes.decode().splitlines(keepends=True),after.read_text().splitlines(keepends=True),fromfile='a/'+name if before.exists() else '/dev/null',tofile='b/'+name))
    files[name]={'source_sha256':hash_file(original) if original.exists() else None,
                 'candidate_sha256':hash_file(after),'candidate_path':str(after.relative_to(ROOT)),
                 'delta_base_sha256':hash_bytes(before_bytes) if before.exists() else None}
(HERE/'own-delta.patch').write_text(''.join(delta))
patch=[]
for name,item in sorted(files.items()):
    original=ROOT/name;candidate=ROOT/item['candidate_path']
    assert (hash_file(original) if original.exists() else None)==item['source_sha256'],name
    assert hash_file(candidate)==item['candidate_sha256'],name
    before=original.read_text() if original.exists() else ''
    patch.extend(difflib.unified_diff(before.splitlines(keepends=True),candidate.read_text().splitlines(keepends=True),fromfile='a/'+name if original.exists() else '/dev/null',tofile='b/'+name))
(HERE/'candidate.patch').write_text(''.join(patch))
for name,digest in base['frozen_originals'].items():assert hash_file(ROOT/name)==digest,name
manifest={'scope':'Report-only three-act Holds plus root-approved direct stale resolver correction; no enactment.',
    'base_manifest_sha256':hash_file(BASE/'source-manifest.json'),
    'base_patch_sha256':hash_file(BASE/'candidate.patch'),
    'candidate_patch_sha256':hash_file(HERE/'candidate.patch'),
    'own_delta_patch_sha256':hash_file(HERE/'own-delta.patch'),
    'dependencies':dict(base['dependencies'],**{str((BASE/n).relative_to(ROOT)):hash_file(BASE/n) for n in ('candidate.patch','source-manifest.json')}),
    'delta_files':own,'files':files,'frozen_originals':base['frozen_originals']}
(HERE/'source-manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
copy=Path(tempfile.mkdtemp(prefix='r6-holds-patch-reconstruction-',dir='/private/tmp'))
try:
    for name,item in files.items():
        target=copy/name;target.parent.mkdir(parents=True,exist_ok=True)
        if item['source_sha256'] is not None:target.write_bytes((ROOT/name).read_bytes())
    result=subprocess.run(['/usr/bin/patch','--batch','-p1','--fuzz=0','-i',str(HERE/'candidate.patch')],cwd=copy,text=True,capture_output=True)
    assert result.returncode==0,(result.stdout,result.stderr)
    for name,item in files.items():assert hash_file(copy/name)==item['candidate_sha256'],name
    report={'targets':len(files),'own_delta_targets':len(own),'patch_exit_code':result.returncode,'all_reconstructed_hashes_match':True,'frozen_originals_verified':len(base['frozen_originals'])}
finally:
    assert copy.parent==Path('/private/tmp') and copy.name.startswith('r6-holds-patch-reconstruction-')
    shutil.rmtree(copy)
report['temporary_reconstruction_removed']=not copy.exists()
(HERE/'reconstruction.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
print('candidate.patch',hash_file(HERE/'candidate.patch'))
print('own-delta.patch',hash_file(HERE/'own-delta.patch'))
print('source-manifest.json',hash_file(HERE/'source-manifest.json'))
