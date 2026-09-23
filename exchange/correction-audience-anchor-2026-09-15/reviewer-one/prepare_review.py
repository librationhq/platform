from pathlib import Path
import hashlib,json,shutil,subprocess
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
PACKET=OUT.parent
BASE=ROOT/'exchange/terminal-hold-invariants-2026-09-15/state-candidate'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PACKET/'source-manifest.json')=='e34dae782e1b070b3b4c80ed0dab7b03f9a9c2c7c2584725f8c041651c4b41d1'
assert sha(PACKET/'candidate.patch')=='989d86d4013f4dbf30c5d757be43ed2cc818b76ccf4261d6c62dc32f9f660b79'
assert sha(PACKET/'origin-only.patch')=='1dbbd69940b075639c50ad28d84fc32e38197764703ea3e14d8cfbef7aba650e'
m=json.loads((PACKET/'source-manifest.json').read_text())
b=json.loads((BASE/'source-manifest.json').read_text())
assert sha(BASE/'source-manifest.json')==m['base_manifest_sha256']
assert sha(BASE/'candidate.patch')==m['base_patch_sha256']
assert len(m['files'])==45 and len(b['files'])==38 and len(m['own_targets'])==8
def copy(source,target):
 target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
for name,item in m['files'].items():
 assert name.startswith(('packages/spine/','db/migrations/')) and '..' not in Path(name).parts
 assert sha(ROOT/item['candidate_path'])==item['candidate_sha256'],name
 if item['source_sha256'] is None:assert not (ROOT/name).exists(),name
 else:assert sha(ROOT/name)==item['source_sha256'],name
 before=ROOT/b['files'][name]['candidate_path'] if name in b['files'] else ROOT/name
 if item['delta_base_sha256'] is None:assert not before.exists(),name
 else:assert sha(before)==item['delta_base_sha256'],name
 copy(ROOT/item['candidate_path'],OUT/'runtime'/name)
for category in ['dependencies','migration_bootstrap']:
 for name,digest in m[category].items():
  assert name.startswith(('packages/spine/','db/migrations/')) and '..' not in Path(name).parts
  assert sha(ROOT/name)==digest,name
recons={}
for label,patch,field in [('delta','origin-only.patch','delta_base_sha256'),('cumulative','candidate.patch','source_sha256')]:
 target=OUT/'reconstruction'/label
 assert not target.exists()
 for name,item in m['files'].items():
  if item[field] is not None:
   src=ROOT/b['files'][name]['candidate_path'] if label=='delta' and name in b['files'] else ROOT/name
   copy(src,target/name)
 result=subprocess.run(['/usr/bin/patch','-p1','--batch','-i',str(PACKET/patch)],cwd=target,capture_output=True,text=True)
 (OUT/f'{label}-reconstruction.txt').write_text(result.stdout+result.stderr)
 assert result.returncode==0,result.stdout+result.stderr
 for name,item in m['files'].items():assert sha(target/name)==item['candidate_sha256'],name
 recons[label]={'files':45,'patch_sha256':sha(PACKET/patch),'exit':result.returncode}
(OUT/'source-verification.json').write_text(json.dumps({'manifest':sha(PACKET/'source-manifest.json'),'files':m['files'],'reconstructions':recons,'dependency_count':len(m['dependencies']),'migration_bootstrap_count':len(m['migration_bootstrap'])},indent=2)+'\n')
print(json.dumps({'files':45,'own_targets':8,'reconstructions':recons},indent=2))
