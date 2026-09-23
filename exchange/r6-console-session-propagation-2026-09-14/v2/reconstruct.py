from pathlib import Path
import hashlib,json,subprocess
p=Path(__file__).resolve().parent;root=p.parents[2]
m=json.loads((p/'source-manifest.json').read_text())['files'];sha=lambda b:hashlib.sha256(b).hexdigest()
for kind,patch in [('predecessor','public-refusal-only.patch'),('product','candidate.patch')]:
 out=p/('reconstruction-'+kind);out.mkdir(exist_ok=False)
 for n,e in m.items():
  h=e['predecessor_sha256' if kind=='predecessor' else 'product_base_sha256']
  if h is not None:
   b=((p/'base'/n) if kind=='predecessor' else root/n).read_bytes();assert sha(b)==h,n
   q=out/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
 subprocess.run(['patch','-p1','--batch','--fuzz=0','-i',str(p/patch)],cwd=out,check=True)
 for n,e in m.items():assert sha((out/n).read_bytes())==e['candidate_sha256'],n
 print(kind+': all '+str(len(m))+' finite targets reconstructed exactly')
