"""Exact narrow and cumulative reconstruction, preserving the original refusal."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
OLD = PACKET.parent
ROOT = HERE.parents[3]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
required = {'source-manifest.json':'dc3d6d47c87d47c8d1cb3ad3b569fdeb29d5b59c9dcce0892ab0e100c6722c28',
            'candidate.patch':'85920d8c99608a26c9a713eb4e6d0450654e09a275bd6d377dc44cc0f8df8dc9',
            'cumulative.patch':'4563e118e3632259530de7a93d3da58b07a9c01c8023488eb386b880a15e9710'}
for name,digest in required.items():
    assert sha(PACKET/name)==digest, name
m=json.loads((PACKET/'source-manifest.json').read_text())
old=json.loads((OLD/'source-manifest.json').read_text())
assert sha(OLD/'source-manifest.json')=='98509bc4e97ada29b56cd703a80827ac278dbf9a77cf929dc391cab4fcdb8a39'
for target,entry in m['files'].items():
    assert sha(ROOT/entry['candidate_path'])==entry['candidate_sha256'],target
changes=[k for k in old['files'] if old['files'][k]['candidate_sha256']!=m['files'][k]['candidate_sha256']]
assert set(changes)==set(m['own_targets']) and len(changes)==2

def reconstruct(label,patch,targets,originals):
    base=HERE/label
    base.mkdir()
    for target in targets:
        source=originals/target
        if source.exists():
            dest=base/target
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(source.read_bytes())
    result=subprocess.run(['patch','-p1','--fuzz=0','-i',str((PACKET/patch).resolve())],
                          cwd=base,capture_output=True,text=True)
    (HERE/(label+'.txt')).write_text(result.stdout+result.stderr)
    assert result.returncode==0 and 'offset' not in result.stdout.lower() and 'fuzz' not in result.stdout.lower()
    for target in targets:
        assert sha(base/target)==m['files'][target]['candidate_sha256'],target
        compile((base/target).read_text(),target,'exec')

reconstruct('narrow-reconstruction','candidate.patch',m['own_targets'],PACKET/'originals')
reconstruct('cumulative-reconstruction','cumulative.patch',m['cumulative_targets'],OLD/'originals')

def defs(path):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(path.read_text()).body
            if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
api='packages/spine/api/console_api.py'
before,after=defs(ROOT/old['files'][api]['candidate_path']),defs(ROOT/m['files'][api]['candidate_path'])
assert [k for k in before if before[k]!=after[k]]==['console_resolve_escalation']

def methods(path):
    return {c.name+'.'+n.name:ast.dump(n,include_attributes=False)
            for c in ast.parse(path.read_text()).body if isinstance(c,ast.ClassDef)
            for n in c.body if isinstance(n,ast.FunctionDef) and n.name.startswith('test')}
preserved={}
for target in m['cumulative_targets'][1:]:
    old_methods=methods(ROOT/old['files'][target]['candidate_path'])
    new_methods=methods(ROOT/m['files'][target]['candidate_path'])
    assert all(new_methods.get(k)==v for k,v in old_methods.items())
    preserved[target]={'old_unchanged':len(old_methods),'current':len(new_methods)}
frozen_prior={
    'reviewer-one/REPORT.md':'f7f3996b68552feb93c028f738d7ca2a17f6e948947a96c8702d9444f5dab42d',
    'reviewer-one/EVIDENCE.json':'f7478a85eb20d96150bfd7a7cf357c7db9fb31e0e190655578edd9805ed19f2d',
    'reviewer-one/probes02.py':'98343d908e442c8548a925e61e7f244a61c15f8259bf55ba0a176933b01f65d4',
    'reviewer-one/run02/results.json':'53eeb3322e0af0bd39b3bf188fc3c8ba9f3aae7ad1e9b53d0a6fb9a740898c0e'}
for path,digest in frozen_prior.items():
    assert sha(OLD/path)==digest,path
assert sha(HERE/'probes02.py')==frozen_prior['reviewer-one/probes02.py']
record={'subject':required,'selected_count':len(m['files']),'unchanged_selected':len(m['files'])-len(changes),
        'changed_targets':changes,'narrow_reconstruction':2,'cumulative_reconstruction':4,
        'patch_fuzz_offsets':0,'old_test_bodies_preserved':preserved,'prior_refusal_unchanged':frozen_prior,
        'metadata_note':'Frozen manifest patches.candidate.patch still identifies v1; explicit dispatched hashes used. Root clarification required.'}
(HERE/'source-checks.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
