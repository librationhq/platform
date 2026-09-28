*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import ast
import difflib
import hashlib
import json
import pathlib
import re
import subprocess

S=pathlib.Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
HERE=pathlib.Path(__file__).resolve().parent
ROOT=pathlib.Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
BASE='25b48aef2bdf9ff39e5f97ef9dab211c354ff136'
HEAD='52e3e4b2e1e2c3e7d5cf1ffd87927e1b02299a1a'
def git(*args):
    return subprocess.check_output(['git','-C',str(ROOT),*args],timeout=60)
def digest(p):
    b=p.read_bytes(); return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def tree(ref):
    return {entry.split(b'\t',1)[1].decode():entry.split(b'\t',1)[0].decode() for entry in git('ls-tree','-rz','--full-tree',ref).split(b'\0') if entry}
old,new=tree(BASE),tree(HEAD)
conservation=dict(base_count=len(old),head_count=len(new),added=sorted(set(new)-set(old)),removed=sorted(set(old)-set(new)),changed=sorted(k for k in old.keys()&new.keys() if old[k]!=new[k]),unchanged_old_paths=sum(new.get(k)==v for k,v in old.items()))
spec_receipts=[]
for path in ['doors/living-audience-DESIGN-R2-4651-artifacts/manifest.json','doors/living-audience-DESIGN-R2-CLARIFICATION-4651-artifacts/manifest.json']:
    p=S/path; m=json.loads(p.read_text()); entries=m if type(m) is list else m['artifacts']
    for e in entries:
        found=digest(pathlib.Path(e['path'])); assert all(found[k]==e[k] for k in ('bytes','sha256')); spec_receipts.append(found)
    spec_receipts.append(digest(p))
manifest=S/'audience-diagnostic-witnesses-r1-manifest.json'
observations=[]
for e in json.loads(manifest.read_text())['artifacts']:
    p=S/e['path']; actual=digest(p)
    assert actual['sha256']==e['sha256'] and actual['bytes']==e['bytes']
    observations.append(actual)
product='packages/spine/notify/audience_delta.py'; tests='packages/spine/tests/test_audience_delta.py'
for rel,original in [(product,'original.py'),(tests,'test-original.py')]:
    assert (ROOT/rel).read_bytes()==git('show',HEAD+':'+rel)==(S/'audience-diagnostic-witnesses-r1'/original).read_bytes()
original=(ROOT/product).read_text()
result=json.loads((S/'audience-diagnostic-witnesses-r1/result.json').read_text())
mutants=[]
for r in result['records']:
    label=r['label']; folder=S/'audience-diagnostic-witnesses-r1'
    stdout=json.loads((folder/(label+'.stdout')).read_text())
    stderr=(folder/(label+'.stderr')).read_text()
    assert stdout==r['unittest']
    if label=='unchanged-candidate':
        assert stdout==dict(discovered=12,run=12,failures=0,errors=0,success=True)
        assert '\nOK\n' in stderr
        continue
    variant=(folder/(label+'.py')).read_text()
    ops=[op for op in difflib.SequenceMatcher(a=original.splitlines(),b=variant.splitlines(),autojunk=False).get_opcodes() if op[0]!='equal']
    computed=''.join(difflib.unified_diff(original.splitlines(True),variant.splitlines(True),fromfile='a/'+product,tofile='b/'+product))
    assert computed==(folder/(label+'.patch')).read_text()
    assert len(ops)==1 and ops[0][0]=='replace' and ops[0][2]-ops[0][1]==ops[0][4]-ops[0][3]==1
    assert stdout['run']==stdout['discovered']==1 and stdout['errors']==0 and stdout['failures']>0 and stdout['success'] is False
    assert 'AssertionError:' in stderr and 'FAILED (failures=' in stderr and 'ERROR:' not in stderr
    mutants.append(dict(label=label,selector=r['selector'],one_line_replacement=ops[0],assertion_failures=stdout['failures'],errors=stdout['errors'],exit=r['exit_code'],recorded_direct_child_reaped=r['direct_child_reaped']))
# Static map delta: module/test census; all map edits accounted for by this one module/test.
files=[p for p in new if p.startswith('packages/spine/') and p.endswith('.py')]
modules=[p for p in files if not p.startswith('packages/spine/tests/')]
symbols=sum(sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and not n.name.startswith('_') for n in ast.parse(git('show',HEAD+':'+p)).body) for p in modules)
testfiles=[p for p in files if p.startswith('packages/spine/tests/') and p.count('/')==3]
map_counts=dict(modules=len(modules),public_symbols=symbols,direct_test_py_files=len(testfiles),swept_test_names=sum(pathlib.PurePosixPath(p).name.startswith('test') for p in testfiles))
other_receipts=[digest(p) for p in sorted((S/'audience-diagnostic-root-local-commit').iterdir()) if p.is_file()]
source_receipts=[digest(ROOT/p) for p in (product,tests,'ARCHITECTURE_MAP.md')]
out=dict(head=git('rev-parse','HEAD').decode().strip(),tree=git('rev-parse',HEAD+'^{tree}').decode().strip(),branch=git('branch','--show-current').decode().strip(),status=git('status','--porcelain=v1').decode(),commits=git('rev-list','--reverse',BASE+'..'+HEAD).decode().splitlines(),conservation=conservation,source_receipts=source_receipts,spec_receipts=spec_receipts,maker_manifest=digest(manifest),maker_artifacts_verified=observations,mutants=mutants,maker_total_assertion_failures=sum(x['assertion_failures'] for x in mutants),map_static_census=map_counts,generator_unchanged=old['tools/archmap.py']==new['tools/archmap.py'],maker_local_commit_artifacts=other_receipts,limits='Blob conservation is metadata only. Map census is static; unchanged full generator not executed. Maker process closure audited as recorded, not probed retrospectively.')
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ('maker_artifacts_verified','spec_receipts','maker_local_commit_artifacts')},indent=2))
