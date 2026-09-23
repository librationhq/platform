"""Freeze exact four-target delta over the named common61 selection."""
from pathlib import Path
import ast, difflib, hashlib, json, shutil, subprocess
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
parent=ROOT/'exchange/dispatch-session-integration-2026-09-15/source-manifest.json'
assert sha(parent)=='b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11'
m=json.loads(parent.read_text());files=dict(m['files'])
targets=['packages/spine/api/console_api.py','packages/spine/tests/test_console_holds.py',
         'packages/spine/tests/test_holds_review.py','packages/spine/tests/test_holds_transactions.py']
patch=[];deltas={}
for target in targets:
    candidate=HERE/'files'/target
    original=HERE/'originals'/target
    if target in m['files']:
        assert sha(original)==m['files'][target]['candidate_sha256']
        before=original.read_text().splitlines(True)
    else:
        assert not original.exists();before=[]
    entry={'candidate_path':str(candidate.relative_to(ROOT)),'candidate_sha256':sha(candidate),
        'original_path':str(original.relative_to(ROOT)) if original.exists() else None,
        'original_sha256':sha(original) if original.exists() else None}
    files[target]=entry;deltas[target]=entry
    patch.extend(difflib.unified_diff(before,candidate.read_text().splitlines(True),
        fromfile='a/'+target if original.exists() else '/dev/null',tofile='b/'+target))
patchpath=HERE/'candidate.patch';assert not patchpath.exists();patchpath.write_text(''.join(patch))
for target,entry in files.items():assert sha(ROOT/entry['candidate_path'])==entry['candidate_sha256']
manifest={'status':'Frozen maker candidate; independent review required; no landing',
    'parents':{str(parent.relative_to(ROOT)):sha(parent)},'own_targets':targets,
    'own_delta_files':deltas,'files':files,'selection_count':len(files),
    'patches':{'candidate.patch':sha(patchpath)},
    'scope':'Holds owned transaction and same-connection session guard; historical127 fictional schema only.'}
manifestpath=HERE/'source-manifest.json';assert not manifestpath.exists()
manifestpath.write_text(json.dumps(manifest,indent=2)+'\n')
# Reconstruct only the four explicit target paths, never the repository.
reconstruction=HERE/'patch-reconstruction';reconstruction.mkdir()
for target in targets:
    original=HERE/'originals'/target
    if original.exists():
        path=reconstruction/target;path.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(original,path)
r=subprocess.run(['patch','-p1','--fuzz=0','-i',str(patchpath.resolve())],cwd=reconstruction,text=True,capture_output=True)
(HERE/'patch-reconstruction.txt').write_text(r.stdout+r.stderr)
assert r.returncode==0 and 'offset' not in r.stdout and 'fuzz' not in r.stdout
for target in targets:assert sha(reconstruction/target)==deltas[target]['candidate_sha256']
compiled=0
for target,entry in files.items():
    if target.endswith('.py'):
        compile((ROOT/entry['candidate_path']).read_text(),target,'exec');compiled+=1
# No other production top-level AST, signature or literal value changes.
a=ast.parse((HERE/'originals/packages/spine/api/console_api.py').read_text())
b=ast.parse((HERE/'files/packages/spine/api/console_api.py').read_text())
assert len(a.body)==len(b.body)
changed=[]
for old,new in zip(a.body,b.body):
    if ast.dump(old,include_attributes=False)!=ast.dump(new,include_attributes=False):
        assert isinstance(old,ast.FunctionDef) and old.name=='_holds_review_or_act'
        assert ast.dump(old.args)==ast.dump(new.args)
        assert sorted(n.value for n in ast.walk(old) if isinstance(n,ast.Constant) and isinstance(n.value,str))==sorted(n.value for n in ast.walk(new) if isinstance(n,ast.Constant) and isinstance(n.value,str))
        changed.append(old.name)
assert changed==['_holds_review_or_act']
record={'source_manifest_sha256':sha(manifestpath),'patch_sha256':sha(patchpath),
    'selected':len(files),'compiled_python':compiled,'exact_patch_targets':targets,
    'changed_production_functions':changed,'runtime_signatures_and_literals_unchanged':True}
(HERE/'source-verification.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
