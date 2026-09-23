"""Independent source/patch binding with explicit historical-number mapping."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=HERE.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=PACKET/'source-manifest.json'
assert sha(manifest)=='1de9a6f99dadc9490f310e51b285aec70b6e4defb4dd7db2ef18edc8f6a8d1e3'
assert sha(PACKET/'README.md')=='61872c9440df84b2bc362927b2520c2b031aae3cdd7b8e52a28a92d0dae59cd5'
m=json.loads(manifest.read_text())
assert sha(ROOT/m['parent_manifest'])==m['parent_manifest_sha256']
assert sha(PACKET/'dependency-manifest.json')==m['dependency_manifest_sha256']
for entry in m['submitted_files']:
    p=ROOT/entry['candidate_path']
    assert sha(p)==entry['candidate_sha256']
    assert sha(ROOT/entry['checkpoint_path'])==entry['checkpoint_sha256']
    if p.suffix=='.py':ast.parse(p.read_text(),filename=str(p))
    assert not (ROOT/entry['target']).exists()
for name,expected in m['patches'].items():
    assert sha(PACKET/name)==expected
    directory=HERE/('reconstruction-'+name)
    assert not directory.exists()
    directory.mkdir()
    if name=='guard-only.patch':
        for entry in m['submitted_files']:
            if entry['changed_from_checkpoint']:
                target=entry['target'].replace('0130_correction','0129_correction')
                p=directory/target;p.parent.mkdir(parents=True,exist_ok=True)
                p.write_bytes((ROOT/entry['checkpoint_path']).read_bytes())
    run=subprocess.run(['patch','--batch','-p1','-i',str(PACKET/name)],cwd=directory,capture_output=True,text=True)
    (HERE/(name+'.reconstruction.txt')).write_text(run.stdout+run.stderr)
    assert run.returncode==0 and 'offset' not in run.stdout and 'fuzz' not in run.stdout
    for entry in m['submitted_files']:
        if name=='guard-only.patch' and not entry['changed_from_checkpoint']:continue
        target=entry['target']
        expected=entry['candidate_sha256']
        if name=='guard-only.patch' and target.endswith('.sql'):
            target=target.replace('0130_correction','0129_correction')
            expected=m['historical_runtime_migration']['actual_test_sha256']
        assert sha(directory/target)==expected,(name,target)
historical=m['historical_runtime_migration']
final=next(e for e in m['submitted_files'] if e['target']==historical['final_target'])
text=(ROOT/final['candidate_path']).read_text()
for item in historical['transformation']:
    assert text.count(item['from'])==1
    text=text.replace(item['from'],item['to'])
assert hashlib.sha256(text.encode()).hexdigest()==historical['actual_test_sha256']
assert sha(ROOT/historical['actual_test_path'])==historical['actual_test_sha256']

def methods(path,classname):
    tree=ast.parse(path.read_text())
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==classname)
    return {n.name:ast.dump(n,include_attributes=False) for n in cls.body if isinstance(n,ast.FunctionDef)}
old=methods(HERE/'upstream-probes.py','StorageReview')
new=methods(HERE/'probes.py','StorageReview')
assert all(new[n]==body for n,body in old.items())
test=next(e for e in m['submitted_files'] if e['target'].endswith('test_correction_operations.py'))
for classname in ('CorrectionOperations','CorrectionOperationSource'):
    oldmaker=methods(ROOT/test['checkpoint_path'],classname)
    newmaker=methods(ROOT/test['candidate_path'],classname)
    assert all(newmaker[n]==body for n,body in oldmaker.items())
result={'subject_manifest':sha(manifest),'submitted_files':3,'both_patches_reconstruct_exactly':True,
        'historical_transformation_exact':True,'unchanged_helper':True,
        'maintained_own_probe_bodies_unchanged':True,'predecessor_maker_test_bodies_unchanged':True,
        'python_syntax':'pass','scope':'historical component; no current-numbering or P0 qualification'}
(HERE/'source-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
