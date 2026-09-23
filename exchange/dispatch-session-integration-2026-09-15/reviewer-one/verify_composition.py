"""Independent exact parent selection and patch reconstruction, no scanner."""
import ast,difflib,hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;PACKET=HERE.parent;ROOT=HERE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PACKET/'source-manifest.json')=='b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11'
assert sha(PACKET/'candidate.patch')=='6593f422113080780545c2d62e0f3fef3fba1dee47af8585e8a5062c98c5a113'
m=json.loads((PACKET/'source-manifest.json').read_text());parents={}
for name,digest in m['parents'].items():assert sha(ROOT/name)==digest;parents[name]=json.loads((ROOT/name).read_text())
base=parents['exchange/tenant-session-integration-2026-09-15/v2/source-manifest.json']
dispatch=parents['exchange/dispatch-tenant-unit-2026-09-15/v2/source-manifest.json']
identity=parents['exchange/session-claim-uuid-cure-2026-09-15/source-manifest.json']
dtargets=dispatch['cumulative_targets'];itargets=identity['own_targets'];targets=dtargets+itargets
assert len(set(targets))==len(targets)==5
assert m['own_targets']==targets
expected={}
for name in set(base['files'])|set(targets):
    source=dispatch if name in dtargets else identity if name in itargets else base
    expected[name]=source['files'][name]
assert m['files']==expected
assert len(base['files'])==59 and len(expected)==61
for parent,delta in ((dispatch,dtargets),(identity,itargets)):
    for name,entry in parent['files'].items():
        if name not in delta:assert entry['candidate_sha256']==base['files'][name]['candidate_sha256']
compiled=0
for name,entry in expected.items():
    p=ROOT/entry['candidate_path'];assert sha(p)==entry['candidate_sha256']
    if name.endswith('.py'):compile(p.read_bytes(),name,'exec');compiled+=1
patch=[];dest=HERE/'reconstruction';dest.mkdir()
for name in targets:
    old=(ROOT/base['files'][name]['candidate_path']).read_text() if name in base['files'] else ''
    new=(ROOT/expected[name]['candidate_path']).read_text()
    patch.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+name if name in base['files'] else '/dev/null',tofile='b/'+name))
    if name in base['files']:
        p=dest/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((ROOT/base['files'][name]['candidate_path']).read_bytes())
assert ''.join(patch).encode()==(PACKET/'candidate.patch').read_bytes()
r=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(PACKET/'candidate.patch')],cwd=dest,capture_output=True,text=True)
assert r.returncode==0 and 'offset' not in r.stdout and 'fuzz' not in r.stdout,r.stdout+r.stderr
for name in targets:assert sha(dest/name)==expected[name]['candidate_sha256']
# Only the existing shared operator SQL boundary changes in the UUID runtime delta.
session='packages/spine/api/session.py'
a=ast.parse((ROOT/base['files'][session]['candidate_path']).read_text());b=ast.parse((ROOT/expected[session]['candidate_path']).read_text())
dump=lambda x:ast.dump(x,include_attributes=False)
assert [dump(n) for n in a.body if getattr(n,'name',None)!='_read_operator']==[dump(n) for n in b.body if getattr(n,'name',None)!='_read_operator']
record={'manifest_sha256':sha(PACKET/'source-manifest.json'),'compose_source_sha256':sha(PACKET/'compose.py'),'patch_sha256':sha(PACKET/'candidate.patch'),'parents':m['parents'],'base_sources':59,'selected_sources':61,'python_compiled':compiled,'delta_targets':{n:expected[n] for n in targets},'new_paths':sorted(set(expected)-set(base['files'])),'inherited_entries_equal_base':True,'peer_delta_entries_exact':True,'independent_patch_bytes_exact':True,'patch_reconstruction_output':r.stdout,'only_uuid_runtime_function_changed':'_read_operator'}
(HERE/'composition-check.json').write_text(json.dumps(record,indent=2)+'\n')
s=(PACKET/'run_env.py').read_text().replace('ROOT = HERE.parents[1]','ROOT = HERE.parents[2]').replace("selected=HERE/'source-manifest.json'","selected=PACKET/'source-manifest.json'")
s=s.replace("'4320'","'4321'").replace('spine-intake-test-pg-4320','spine-intake-test-pg-4321').replace('PORT = 9821','PORT = 9822').replace('dispatch-session-integration-20260915-4320','dispatch-session-reviewer-one-20260915-4321')
(HERE/'run_env.py').write_text(s)
print(json.dumps({'selection_exact':True,'selected_sources':61,'compiled':compiled,'patch_reconstruction_exact':True,'delta_targets':5}))
