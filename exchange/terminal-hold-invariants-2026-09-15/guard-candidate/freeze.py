"""Bind this finite candidate to exact public originals and reviewed dependencies."""
from pathlib import Path
import ast,difflib,hashlib,json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
BASE=ROOT/'exchange/r6-holds-review-binding-2026-09-14'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
base=json.loads((BASE/'source-manifest.json').read_text())
assert digest(BASE/'candidate.patch')=='88a5499af1e7a40be362a5c919051c22b7da0f2fe715ebdb2373fa9338a0a6d8'
files={key:dict(value) for key,value in base['files'].items()}
for key,item in files.items():
    assert digest(ROOT/item['candidate_path'])==item['candidate_sha256'],key
    assert (digest(ROOT/key) if (ROOT/key).exists() else None)==item['source_sha256'],key
own=[];deltas=[]
for path in sorted((HERE/'files').rglob('*')):
    if not path.is_file():continue
    key=str(path.relative_to(HERE/'files'));own.append(key)
    old=ROOT/files[key]['candidate_path'] if key in files else ROOT/key
    prior=old.read_text() if old.exists() else ''
    deltas.extend(difflib.unified_diff(prior.splitlines(True),path.read_text().splitlines(True),
        fromfile='a/'+key if old.exists() else '/dev/null',tofile='b/'+key))
    files[key]=dict(candidate_path=str(path.relative_to(ROOT)),candidate_sha256=digest(path),
        source_sha256=digest(ROOT/key) if (ROOT/key).exists() else None,
        delta_base_sha256=digest(old) if old.exists() else None)
    if path.suffix=='.py':ast.parse(path.read_text())
cumulative=[]
for key,item in sorted(files.items()):
    original=ROOT/key;candidate=ROOT/item['candidate_path']
    cumulative.extend(difflib.unified_diff(original.read_text().splitlines(True) if original.exists() else [],
        candidate.read_text().splitlines(True),fromfile='a/'+key if original.exists() else '/dev/null',tofile='b/'+key))
(HERE/'own-delta.patch').write_text(''.join(deltas))
(HERE/'candidate.patch').write_text(''.join(cumulative))
dependencies={str(path.relative_to(ROOT)):digest(path) for path in (
    BASE/'source-manifest.json',BASE/'candidate.patch',
    HERE.parent/'INDEPENDENT-ENFORCEMENT-DESIGN.md',HERE.parent/'ROOT-PROTOCOL-NOTE.md',
    ROOT/'packages/spine/statespec/model.py',ROOT/'packages/spine/statespec/explore.py',
    ROOT/'packages/spine/route/apply.py',ROOT/'packages/spine/notify/confession.py',
    ROOT/'packages/spine/approval_lock.py',ROOT/'packages/spine/tenancy.py',
    ROOT/'packages/spine/tests/db_util.py',ROOT/'packages/spine/tests/test_confession.py',
    ROOT/'db/apply_harness.py')}
# These exact public migration files are the owned fixture bootstrap inputs.
migrations={str(path.relative_to(ROOT)):digest(path) for path in sorted((ROOT/'db/migrations').glob('[0-9]*.sql'))}
out=dict(scope='T0 exchange-only storage/protocol slice; not deployable independently of coupled correction and workflow refinements',
    base_patch_sha256=digest(BASE/'candidate.patch'),dependencies=dependencies,
    migration_bootstrap=migrations,own_targets=own,files=files,
    frozen_originals=base['frozen_originals'],candidate_patch_sha256=digest(HERE/'candidate.patch'),
    own_delta_patch_sha256=digest(HERE/'own-delta.patch'))
(HERE/'source-manifest.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(dict(own_targets=len(own),cumulative_targets=len(files),
    candidate_patch_sha256=out['candidate_patch_sha256'],own_delta_patch_sha256=out['own_delta_patch_sha256'],
    manifest_sha256=digest(HERE/'source-manifest.json')),indent=2))
