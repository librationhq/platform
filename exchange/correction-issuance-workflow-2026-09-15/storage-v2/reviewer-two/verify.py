"""Independent exact finite reconstruction, no Git or source mutation."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

HERE=Path(__file__).resolve().parent
SUBJECT=HERE.parent
ROOT=SUBJECT.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((SUBJECT/'source-manifest.json').read_text())
assert sha(SUBJECT/'source-manifest.json')=='1de9a6f99dadc9490f310e51b285aec70b6e4defb4dd7db2ef18edc8f6a8d1e3'
assert sha(SUBJECT/'README.md')=='61872c9440df84b2bc362927b2520c2b031aae3cdd7b8e52a28a92d0dae59cd5'
assert sha(SUBJECT/'dependency-manifest.json')==manifest['dependency_manifest_sha256']
dep=json.loads((SUBJECT/'dependency-manifest.json').read_text())
parent=ROOT/manifest['parent_manifest']
assert sha(parent)==manifest['parent_manifest_sha256']
assert json.loads(parent.read_text())['files']==dep['parent_files']
for name,ent in dep['parent_files'].items():
    assert sha(ROOT/ent['candidate_path'])==ent['candidate_sha256'],name
for ent in manifest['submitted_files']:
    assert not (ROOT/ent['target']).exists()
    assert sha(ROOT/ent['candidate_path'])==ent['candidate_sha256']
    assert sha(ROOT/ent['checkpoint_path'])==ent['checkpoint_sha256']
    if ent['target'].endswith('.py'):compile((ROOT/ent['candidate_path']).read_text(),ent['target'],'exec')
for name,digest in manifest['patches'].items():assert sha(SUBJECT/name)==digest
results={}
for mode in ('candidate','guard'):
    dest=HERE/('reconstruction-'+mode)
    assert not dest.exists()
    dest.mkdir()
    if mode=='guard':
        for ent in manifest['submitted_files']:
            target=ent['target'].replace('/0130_','/0129_')
            (dest/target).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/ent['checkpoint_path'],dest/target)
    patch=SUBJECT/('candidate.patch' if mode=='candidate' else 'guard-only.patch')
    run=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(patch)],cwd=dest,text=True,capture_output=True)
    results[mode]={'exit':run.returncode,'stdout':run.stdout,'stderr':run.stderr}
    assert run.returncode==0 and 'offset' not in run.stdout.lower() and 'fuzz' not in run.stdout.lower()
    for ent in manifest['submitted_files']:
        target=ent['target'].replace('/0130_','/0129_') if mode=='guard' else ent['target']
        actual=(dest/target).read_text()
        expected=(ROOT/ent['candidate_path']).read_text()
        if mode=='guard' and target.endswith('.sql'):
            expected=expected.replace("VALUES ('0130',","VALUES ('0129',").replace('-- 0129 atomically','-- 0128 atomically')
        assert actual==expected,target
final_sql=ROOT/manifest['submitted_files'][0]['candidate_path']
expected=final_sql.read_text().replace("VALUES ('0130',","VALUES ('0129',").replace('-- 0129 atomically','-- 0128 atomically')
assert expected==(ROOT/manifest['historical_runtime_migration']['actual_test_path']).read_text()
old=ROOT/manifest['submitted_files'][2]['checkpoint_path']
new=ROOT/manifest['submitted_files'][2]['candidate_path']
def methods(path):
    return {c.name+'.'+f.name:ast.dump(f) for c in ast.parse(path.read_text()).body if isinstance(c,ast.ClassDef)
            for f in c.body if isinstance(f,ast.FunctionDef)}
before,after=methods(old),methods(new)
assert all(after.get(n)==v for n,v in before.items())
report={'manifest_sha256':sha(SUBJECT/'source-manifest.json'),'parent_sources':len(dep['parent_files']),
    'submitted_sources':len(manifest['submitted_files']),'originals_absent':True,
    'unchanged_predecessor_methods':len(before),'patch_reconstructions':results,
    'historical_sql_exact':True,'helper_unchanged':manifest['submitted_files'][1]['changed_from_checkpoint'] is False,
    'hashes':{n:sha(SUBJECT/n) for n in ('README.md','source-manifest.json','dependency-manifest.json','candidate.patch','guard-only.patch')}}
(HERE/'source-check.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
