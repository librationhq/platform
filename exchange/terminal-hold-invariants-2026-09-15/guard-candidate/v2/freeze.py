"""A one-test-file successor over the untouched frozen guard composition."""
import ast,difflib,hashlib,json
from overlay import HERE,BASE,ROOT,TARGET,install
sources=install();base=json.loads((BASE/'source-manifest.json').read_text())
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
files={key:dict(value) for key,value in base['files'].items()}
path=sources[TARGET];old=ROOT/files[TARGET]['candidate_path'];ast.parse(path.read_text())
delta=''.join(difflib.unified_diff(old.read_text().splitlines(True),path.read_text().splitlines(True),fromfile='a/'+TARGET,tofile='b/'+TARGET))
files[TARGET]=dict(candidate_path=str(path.relative_to(ROOT)),candidate_sha256=sha(path),
    source_sha256=files[TARGET]['source_sha256'],delta_base_sha256=sha(old))
cumulative=[]
for name,item in sorted(files.items()):
    original=ROOT/name;candidate=ROOT/item['candidate_path']
    assert (sha(original) if original.exists() else None)==item['source_sha256'],name
    assert sha(candidate)==item['candidate_sha256'],name
    cumulative.extend(difflib.unified_diff(original.read_text().splitlines(True) if original.exists() else [],
        candidate.read_text().splitlines(True),fromfile='a/'+name if original.exists() else '/dev/null',tofile='b/'+name))
(HERE/'own-delta.patch').write_text(delta);(HERE/'candidate.patch').write_text(''.join(cumulative))
dependencies=dict(base['dependencies'])
dependencies.update({str(p.relative_to(ROOT)):sha(p) for p in (BASE/'source-manifest.json',BASE/'candidate.patch',BASE/'verification.json',BASE/'README.md')})
out=dict(scope='Only terminal-test discovery/fixture integration; runtime and policy unchanged from frozen guard candidate',
    own_targets=[TARGET],files=files,dependencies=dependencies,migration_bootstrap=base['migration_bootstrap'],
    frozen_originals=base['frozen_originals'],base_patch_sha256=sha(BASE/'candidate.patch'),
    candidate_patch_sha256=sha(HERE/'candidate.patch'),own_delta_patch_sha256=sha(HERE/'own-delta.patch'),
    unchanged_source_targets=sorted(set(files)-{TARGET}))
(HERE/'source-manifest.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(dict(own_targets=1,cumulative_targets=len(files),unchanged_targets=len(files)-1,
    candidate_patch_sha256=out['candidate_patch_sha256'],own_delta_patch_sha256=out['own_delta_patch_sha256'],
    source_manifest_sha256=sha(HERE/'source-manifest.json')),indent=2))
