"""Freeze finite exchange candidates; never apply a patch to product or Git."""
import ast
import copy
import difflib
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base_name='exchange/console-server-composition-2026-09-15/v3/source-manifest.json'
receipt_name='exchange/r3-receipt-engagement-2026-09-15/v2/source-manifest.json'
assert sha(ROOT/base_name)=='de40bef4ba3ff5520ef27b154617ee5acdce98fd48d36dd01508e06b9352a8de'
assert sha(ROOT/receipt_name)=='8e6f7e69a91a5be3f720592b45b4979b5af743831a69e01ad69a53419f909b57'
receipt=json.loads((ROOT/receipt_name).read_text())
files=copy.deepcopy(receipt['files'])
own=('packages/spine/notify/dispatch.py','packages/spine/notify/send.py',
     'packages/spine/worker.py','packages/spine/tests/test_dispatch_recovery.py')
previous={}
for name in own:
    prev=ROOT/files[name]['candidate_path'] if name in files else ROOT/name
    previous[name]=prev if prev.exists() else None
    path=HERE/'files'/name
    files[name]={
        'candidate_path':str(path.relative_to(ROOT)),'candidate_sha256':sha(path),
        'source_sha256':sha(ROOT/name) if (ROOT/name).exists() else None,
        'selected_parent_path':str(prev.relative_to(ROOT)) if prev.exists() else None,
        'selected_parent_sha256':sha(prev) if prev.exists() else None,
        'composition':'dispatch-recovery-exchange-candidate'}
assert len(files)==61
for name,entry in files.items():
    assert name.startswith(('packages/spine/','db/migrations/')),name
    assert sha(ROOT/entry['candidate_path'])==entry['candidate_sha256'],name
    original=ROOT/name
    assert (sha(original) if original.exists() else None)==entry['source_sha256'],name
    if name.endswith('.py'):ast.parse((ROOT/entry['candidate_path']).read_text(),filename=name)

def delta(names,before):
    parts=[]
    for name in sorted(names):
        path=before(name)
        old=path.read_text() if path and path.exists() else ''
        new=(ROOT/files[name]['candidate_path']).read_text()
        parts.extend(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),
                     fromfile='a/'+name if path and path.exists() else '/dev/null',tofile='b/'+name))
    return ''.join(parts)

patches={'own-delta.patch':delta(own,lambda name:previous[name]),
         'candidate.patch':delta(files,lambda name:ROOT/name)}
for name,text in patches.items():
    assert not (HERE/name).exists(),'Preserve every frozen patch; use a successor'
    (HERE/name).write_text(text)
checks=[]
for patch_name,names,before in (
        ('own-delta.patch',own,lambda name:previous[name]),
        ('candidate.patch',files,lambda name:ROOT/name)):
    temporary=Path(tempfile.mkdtemp(prefix='.patch-verification-',dir=HERE))
    try:
        for name in names:
            path=before(name)
            if path and path.exists():
                target=temporary/name;target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(path.read_bytes())
        result=subprocess.run(['/usr/bin/patch','--batch','-p1','-i',str((HERE/patch_name).resolve())],
                              cwd=temporary,capture_output=True,text=True)
        assert result.returncode==0,(patch_name,result.stdout,result.stderr)
        assert 'fuzz' not in result.stdout.lower() and 'offset' not in result.stdout.lower(),result.stdout
        for name in names:assert sha(temporary/name)==files[name]['candidate_sha256'],name
        checks.append({'patch':patch_name,'sha256':sha(HERE/patch_name),
                       'targets_reconstructed':len(names),'exact':True,'fuzz_or_offset':False})
    finally:
        assert temporary.parent==HERE and temporary.name.startswith('.patch-verification-')
        shutil.rmtree(temporary)
for name,entry in files.items():
    original=ROOT/name
    assert (sha(original) if original.exists() else None)==entry['source_sha256'],name
    assert sha(ROOT/entry['candidate_path'])==entry['candidate_sha256'],name
manifest={'status':'T0/off-cliff exchange-only candidate; no enactment or full AC2/AC10 qualification',
          'parents':{base_name:sha(ROOT/base_name),receipt_name:sha(ROOT/receipt_name)},
          'own_targets':list(own),'files':files,
          'patches':{name:sha(HERE/name) for name in patches},
          'freeze_script_sha256':sha(Path(__file__)),
          'receipt_only_dependency':'shared 0128, fold.py and fold_receipts.py unchanged; no own migration',
          'unfinished_fence':'post-entry-commit invalidation counterexamples remain strict RED'}
assert not (HERE/'source-manifest.json').exists()
(HERE/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
verification={'checks':checks,'own_target_count':len(own),'composed_target_count':len(files),
              'originals_and_selected_candidates_post_unchanged':True,
              'all_python_targets_parse':True,'no_product_or_git_patch_application':True,
              'source_manifest_sha256':sha(HERE/'source-manifest.json')}
(HERE/'patch-verification.json').write_text(json.dumps(verification,indent=2)+'\n')
print(json.dumps(verification,indent=2))
