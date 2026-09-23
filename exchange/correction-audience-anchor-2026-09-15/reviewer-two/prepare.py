from pathlib import Path
import hashlib,json,shutil,subprocess
p=Path(__file__).resolve().parent;parent=p.parent;root=parent.parents[1]
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
expected={'source-manifest.json':'e34dae782e1b070b3b4c80ed0dab7b03f9a9c2c7c2584725f8c041651c4b41d1','candidate.patch':'989d86d4013f4dbf30c5d757be43ed2cc818b76ccf4261d6c62dc32f9f660b79','origin-only.patch':'1dbbd69940b075639c50ad28d84fc32e38197764703ea3e14d8cfbef7aba650e','README.md':'9053a67b3ec7dc18b9a0727aa344b0df19a73608cc525200293d7ff530f4c4dd','CONTRACT-PROPOSAL.md':'11b924ffa79cd59e85a9fad6f2ceeac39669ac336797d8c94118bca09a583c43'}
for n,h in expected.items():assert sha(parent/n)==h,n
m=json.loads((parent/'source-manifest.json').read_text());base=json.loads((root/'exchange/terminal-hold-invariants-2026-09-15/state-candidate/source-manifest.json').read_text())
for name,h in m['dependencies'].items():assert sha(root/name)==h,name
for name,v in m['files'].items():
 source=root/v['candidate_path'];assert sha(source)==v['candidate_sha256'],name
 actual=root/name;assert (sha(actual) if actual.exists() else None)==v['source_sha256'],name
 dest=p/'runtime'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)
for kind,patch in [('cumulative','candidate.patch'),('delta','origin-only.patch')]:
 dest=p/'reconstruction'/kind;dest.mkdir(parents=True)
 for name,v in m['files'].items():
  src=root/name if kind=='cumulative' else root/base['files'][name]['candidate_path'] if name in base['files'] else root/name
  if src.exists():out=dest/name;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,out)
 run=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(parent/patch)],cwd=dest,capture_output=True,text=True)
 (p/(kind+'-patch.txt')).write_text(run.stdout+run.stderr)
 assert run.returncode==0 and 'offset' not in run.stdout and 'fuzz' not in run.stdout,(kind,run.stdout)
 for name,v in m['files'].items():assert sha(dest/name)==v['candidate_sha256'],(kind,name)
(p/'source-verification.json').write_text(json.dumps({'subject':expected,'targets':45,'dependencies':len(m['dependencies']),'both_patches_match':True,'runtime':{n:v['candidate_sha256'] for n,v in m['files'].items()}},indent=2)+'\n')
print('45targets,196finite dependencies and bothpatch reconstructions verified.')
