*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import ast
import hashlib
import json
from pathlib import Path
import subprocess
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
HERE=Path(__file__).resolve().parent
ROOT=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
BASE='52e3e4b2e1e2c3e7d5cf1ffd87927e1b02299a1a'
HEAD='9c875128be99377346803c818cdd4c4a1a7d999d'
TEST='packages/spine/tests/test_audience_delta.py'; PRODUCT='packages/spine/notify/audience_delta.py'
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args],timeout=60)
def receipt(p):
    b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def tree(ref):return {v.split(b'\t',1)[1].decode():v.split(b'\t',1)[0].decode() for v in git('ls-tree','-rz','--full-tree',ref).split(b'\0') if v}
old,new=tree(BASE),tree(HEAD)
changed=sorted(k for k in old if old[k]!=new.get(k))
assert changed==[PRODUCT,TEST] and set(old)==set(new)
oldtext=git('show',BASE+':'+TEST).decode();newtext=git('show',HEAD+':'+TEST).decode()
def methods(t):
    cls=next(n for n in ast.parse(t).body if isinstance(n,ast.ClassDef) and n.name=='AudienceDiagnosticContract')
    return {n.name:ast.get_source_segment(t,n) for n in cls.body if isinstance(n,ast.FunctionDef)}
a,b=methods(oldtext),methods(newtext)
assert all(b[k]==v for k,v in a.items())
oldmanifest=S/'doors/audience-diagnostic-source-DOOR-4645-artifacts/manifest.json'
originals=json.loads(oldmanifest.read_text())
for e in originals:
    f=receipt(Path(e['path']));assert f==e
maker=S/'audience-diagnostic-cure-r1'
for rel,before,after in [(PRODUCT,'source-before.py','source-after.py'),(TEST,'test-before.py','test-after.py')]:
    assert (maker/before).read_bytes()==git('show',BASE+':'+rel)
    assert (maker/after).read_bytes()==git('show',HEAD+':'+rel)==(ROOT/rel).read_bytes()
assert git('show','a7c9fb0459c94dd180d309213f3d2ad7daab0820:'+PRODUCT)==git('show',BASE+':'+PRODUCT)
assert git('show','a7c9fb0459c94dd180d309213f3d2ad7daab0820:'+TEST)==git('show',HEAD+':'+TEST)
red=json.loads((maker/'red-result.json').read_text());final=json.loads((maker/'result.json').read_text())
assert red['source_sha256']==receipt(maker/'source-before.py')['sha256']
assert red['test_sha256']==receipt(maker/'test-after.py')['sha256']
assert final['source_sha256']==receipt(maker/'source-after.py')['sha256'] and final['test_sha256']==receipt(maker/'test-after.py')['sha256']
r=(maker/'red.stderr').read_text();assert r.count('AssertionError:')==4 and 'Ran 2 tests' in r and 'FAILED (failures=4)' in r and 'ERROR:' not in r
g=(maker/'green.stderr').read_text();assert 'Ran 14 tests' in g and '\nOK\n' in g
prior=json.loads((HERE/'original-18.stdout').read_text());assert prior['total']==prior['matched']==18
delete=json.loads((HERE/'original-deletion.stdout').read_text());assert all(c['deletion']=='TypeError' and c['after']['length']==c['before_length'] for c in delete)
bindings=json.loads((HERE/'bindings.stdout').read_text());assert len(bindings)==4 and all(c['passed'] for c in bindings)
out=dict(head=git('rev-parse','HEAD').decode().strip(),tree=git('rev-parse',HEAD+'^{tree}').decode().strip(),status=git('status','--porcelain=v1').decode(),commits=git('rev-list','--reverse',BASE+'..'+HEAD).decode().splitlines(),numstat=git('diff','--numstat',BASE,HEAD).decode(),old_paths=len(old),unchanged_paths=len(old)-len(changed),changed_paths=changed,added_paths=[],removed_paths=[],old_test_methods_preserved=sorted(k for k in a if k.startswith('test_')),other_old_class_methods_preserved=sorted(k for k in a if not k.startswith('test_')),new_test_methods=sorted(set(b)-set(a)),map_unchanged=old['ARCHITECTURE_MAP.md']==new['ARCHITECTURE_MAP.md'],old_refusal_manifest=receipt(oldmanifest),old_refusal_entries_verified=len(originals),source_receipts=[receipt(ROOT/PRODUCT),receipt(ROOT/TEST)],maker_receipts=[receipt(p) for p in sorted(maker.iterdir()) if p.is_file()],maker_source_before_matches_refused=True,maker_source_after_matches_final=True,test_only_commit_preserves_old_product=True,own_probe_counts=dict(original=18,deletion=2,raw_binding=4),limitations='Metadata/source/witness recheck only; old mutants, full generator/all-five and full oracle not rerun.')
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='maker_receipts'},indent=2))
