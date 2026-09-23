"""Bind four disjoint posture targets and the frozen 21-target core dependency."""
import difflib
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
CORE=HERE.parents[1]
CORE_PATCH='0752a314671243cf0aa620ca05d2398266efa79a24340a527b2dc97333e93ed1'
CORE_MANIFEST='44db8c73aba9b10ec071d116ce11479cbf16be0b3d4c9a3438be791a9d392649'
assert hashlib.sha256((CORE/'candidate.patch').read_bytes()).hexdigest()==CORE_PATCH
assert hashlib.sha256((CORE/'source-manifest.json').read_bytes()).hexdigest()==CORE_MANIFEST
core=json.loads((CORE/'source-manifest.json').read_text())
for name,record in core['files'].items():
    assert hashlib.sha256((CORE/'files'/name).read_bytes()).hexdigest()==record['candidate_sha256'],name
    original=ROOT/name
    assert (hashlib.sha256(original.read_bytes()).hexdigest() if original.exists() else None)==record['source_sha256'],name
for name,digest in json.loads((CORE/'evidence-manifest.json').read_text()).items():
    assert hashlib.sha256((CORE/name).read_bytes()).hexdigest()==digest,name
for name,digest in core['frozen_approval_submitted_files'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
for name,digest in json.loads((HERE/'read-inputs.json').read_text()).items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
entries={};patch=[]
for file in sorted((HERE/'files').rglob('*')):
    if not file.is_file():continue
    name=file.relative_to(HERE/'files').as_posix()
    assert name not in core['files'],name
    original=ROOT/name;before=original.read_bytes() if original.exists() else b'';after=file.read_bytes()
    entries[name]={'source_sha256':hashlib.sha256(before).hexdigest() if original.exists() else None,'candidate_sha256':hashlib.sha256(after).hexdigest()}
    if before!=after:
        patch.append(f'diff --git a/{name} b/{name}\n'+('' if original.exists() else 'new file mode 100644\n')+''.join(difflib.unified_diff(before.decode().splitlines(keepends=True),after.decode().splitlines(keepends=True),fromfile=f'a/{name}' if original.exists() else '/dev/null',tofile=f'b/{name}')))
data=''.join(patch).encode();(HERE/'candidate.patch').write_bytes(data)
combined=(CORE/'candidate.patch').read_bytes()+data;(HERE/'cumulative-core-v1.patch').write_bytes(combined)
manifest={'core_patch_sha256':CORE_PATCH,'core_manifest_sha256':CORE_MANIFEST,'files':entries,'core_candidate_files':{k:v['candidate_sha256'] for k,v in core['files'].items()},'candidate_patch_sha256':hashlib.sha256(data).hexdigest(),'cumulative_core_v1_patch_sha256':hashlib.sha256(combined).hexdigest(),'frozen_approval_submitted_files':core['frozen_approval_submitted_files']}
(HERE/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'own_targets':len(entries),'cumulative_targets':len(entries)+len(core['files']),'patch':manifest['candidate_patch_sha256'],'cumulative':manifest['cumulative_core_v1_patch_sha256']}))
