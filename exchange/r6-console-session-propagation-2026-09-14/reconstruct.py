from pathlib import Path
import hashlib,json,subprocess,shutil
p=Path(__file__).resolve().parent;root=p.parents[1]
m=json.loads((p/'source-manifest.json').read_text())['files']
sha=lambda b:hashlib.sha256(b).hexdigest()
for kind,patch in [('predecessor','session-propagation-only.patch'),('product','candidate.patch')]:
 target=p/('reconstruction-'+kind);target.mkdir(exist_ok=False)
 for name,e in m.items():
  digest=e['predecessor_sha256' if kind=='predecessor' else 'product_base_sha256']
  if digest is not None:
   b=((p/'base'/name) if kind=='predecessor' else (root/name)).read_bytes();assert sha(b)==digest,name
   q=target/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
 subprocess.run(['patch','-p1','--batch','--fuzz=0','-i',str(p/patch)],cwd=target,check=True)
 for name,e in m.items():assert sha((target/name).read_bytes())==e['candidate_sha256'],name
 print(kind+': all '+str(len(m))+' finite candidate files reconstructed exactly')
