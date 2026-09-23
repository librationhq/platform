"""Verify named frozen files and reconstruct both patches without Git."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PACKET=HERE.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=PACKET/'source-manifest.json'
assert sha(manifest)=='7b42a43a07849c2b615136a21bf7278c9830259f9ca036c6aa31339f056d1291'
m=json.loads(manifest.read_text())
aliases_path=ROOT/'exchange/migration-numbering-successor-2026-09-15/historical-inputs.json'
assert sha(aliases_path)=='3d62e914820005156ac4139f4bd39b0e67e31367e2348a8a41e3488c3e2dc72f'
aliases=json.loads(aliases_path.read_text())['inputs']
def original(name):
    return ROOT/(aliases[name]['path'] if name in aliases else name)
checked={str(manifest.relative_to(ROOT)):sha(manifest)}
for name,digest in m['parents'].items():
    assert sha(ROOT/name)==digest
    checked[name]=digest
for target,entry in m['files'].items():
    p=ROOT/entry['candidate_path']
    assert sha(p)==entry['candidate_sha256'],target
    checked[entry['candidate_path']]=sha(p)
    if p.suffix=='.py': ast.parse(p.read_text(),filename=str(p))
for patch_name,expected,targets,basis in [
    ('own-delta.patch','3d06df1aff13bc391a53779a32ad85a266e124cc84372ced6356bf79a6ce3836',m['own_targets'],'selected_parent'),
    ('candidate.patch','52f781afecb02f6c169b9715efac6e590ba72cf98752afaa30cc95db0aa86e98',m['files'],'source'),
]:
    patch=PACKET/patch_name
    assert sha(patch)==expected
    destination=HERE/('reconstructed-'+basis)
    assert not destination.exists()
    destination.mkdir()
    for target in targets:
        entry=m['files'][target]
        digest=entry.get(basis+'_sha256')
        if digest is not None:
            source=(ROOT/entry['selected_parent_path']) if basis=='selected_parent' else original(target)
            assert sha(source)==digest,(target,basis)
            out=destination/target
            out.parent.mkdir(parents=True,exist_ok=True)
            out.write_bytes(source.read_bytes())
    run=subprocess.run(['patch','--batch','-p1','-i',str(patch)],cwd=destination,capture_output=True,text=True)
    (HERE/(patch_name+'.reconstruction.txt')).write_text(run.stdout+run.stderr)
    assert run.returncode==0,(patch_name,run.stdout,run.stderr)
    for target in targets:
        assert sha(destination/target)==m['files'][target]['candidate_sha256'],(patch_name,target)
    checked[str(patch.relative_to(ROOT))]=expected
report={'manifest':sha(manifest),'files':len(m['files']), 'own_targets':m['own_targets'],
        'patches_reconstruct_exactly':True,'python_syntax_valid':True,
        'historical_alias_manifest':sha(aliases_path),'checked':checked}
(HERE/'source-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='checked'},indent=2))
