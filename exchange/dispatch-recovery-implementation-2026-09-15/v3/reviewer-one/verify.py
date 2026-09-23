import ast,hashlib,json,subprocess,tempfile
from pathlib import Path
OWN=Path(__file__).resolve().parent
SUBJECT=OWN.parent
ROOT=SUBJECT.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'README.md':'8da2c561cdd43b64836d91441cbd8b27d2ec80b405f9300a78467c5f3cd34ffd','source-manifest.json':'1ac241aeb7e1f1386e4e3918cb5fbb77a1f53e25e12660288ab3dd93e17c91a8','evidence.json':'bf0bd02c93c635b4755b8af510c13e49797a18c6091b2b5ddc3cbb7c075856e5'}
for n,h in expected.items():assert sha(SUBJECT/n)==h,n
bindings={str((SUBJECT/n).relative_to(ROOT)):h for n,h in expected.items()}
evidence=json.loads((SUBJECT/'evidence.json').read_text())
for n,h in evidence['files'].items():
    assert sha(SUBJECT/n)==h,n
    bindings[str((SUBJECT/n).relative_to(ROOT))]=h
m=json.loads((SUBJECT/'source-manifest.json').read_text())
parent_path=next(iter(m['parents']));assert sha(ROOT/parent_path)==m['parents'][parent_path]
p=json.loads((ROOT/parent_path).read_text());parent=ROOT/parent_path
for mapping in (p['files'],m['files']):
    for n,e in mapping.items():
        assert sha(ROOT/e['candidate_path'])==e['candidate_sha256'],n
        bindings[e['candidate_path']]=e['candidate_sha256']
logs=[]
def install(d,mapping):
    for n,e in mapping.items():
        f=d/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes((ROOT/e['candidate_path']).read_bytes())
def apply(d,patch,reverse=False):
    r=subprocess.run(['/usr/bin/patch','--batch','-p1',*(['-R'] if reverse else []),'-i',str(patch)],cwd=d,capture_output=True,text=True)
    logs.append({'patch':str(patch.relative_to(ROOT)),'reverse':reverse,'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
    assert r.returncode==0 and 'offset' not in r.stdout.lower() and 'fuzz' not in r.stdout.lower()
with tempfile.TemporaryDirectory(dir=OWN,prefix='reconstruction-') as tmp:
    d=Path(tmp);install(d,p['files']);apply(d,parent.parent/'candidate.patch',True)
    for n,e in p['files'].items():assert (sha(d/n) if (d/n).exists() else None)==e['source_sha256'],n
    apply(d,SUBJECT/'candidate.patch')
    for n,e in m['files'].items():assert sha(d/n)==e['candidate_sha256'],n
with tempfile.TemporaryDirectory(dir=OWN,prefix='delta-') as tmp:
    d=Path(tmp);install(d,p['files']);apply(d,SUBJECT/'own-delta.patch')
    for n,e in m['files'].items():assert sha(d/n)==e['candidate_sha256'],n
compiled=0
for n,e in m['files'].items():
    if n.endswith('.py'):compile((ROOT/e['candidate_path']).read_text(),n,'exec');compiled+=1
old=ast.parse((ROOT/p['files']['packages/spine/notify/compose.py']['candidate_path']).read_text())
new=ast.parse((ROOT/m['files']['packages/spine/notify/compose.py']['candidate_path']).read_text())
lookup=lambda tree,name:ast.dump(next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name),include_attributes=False)
assert lookup(old,'_legacy_artifact_hash')==lookup(new,'_legacy_artifact_hash')
result={'frozen_bindings':bindings,'patch_reconstructions':logs,'cumulative_targets':len(m['files']),'own_targets':m['own_targets'],'compiled_python':compiled,'legacy_hash_ast_unchanged':True,'post_hash_changes':[n for n,h in bindings.items() if sha(ROOT/n)!=h]}
assert not result['post_hash_changes']
(OWN/'source-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('cumulative_targets','own_targets','compiled_python','legacy_hash_ast_unchanged','post_hash_changes')}))
