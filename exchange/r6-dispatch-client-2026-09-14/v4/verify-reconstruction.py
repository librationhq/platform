#!/usr/bin/env python3
"""Only named exchange copies are patched; no index/ref/product writes."""
from pathlib import Path
import hashlib,json,subprocess
HERE=Path(__file__).resolve().parent
REPO=HERE.parent.parent.parent
m=json.loads((HERE/'source-manifest.json').read_text())
root=HERE/'patch-checks';root.mkdir(exist_ok=False)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def apply(patch,dest):
 subprocess.run(['git','apply','--whitespace=error','--directory='+str(dest.relative_to(REPO)),str(HERE/patch)],cwd=REPO,check=True)
results={}
for name,cumulative in [('cumulative',True),('from-v3',False)]:
 dest=root/name;dest.mkdir()
 for target in m['candidate']:
  source=REPO/target if cumulative else HERE.parent/'v3/candidate'/target
  if source.is_file():
   out=dest/target;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(source.read_bytes())
 for target in m['shared_candidate']:
  source=REPO/'exchange/r6-native-confirmation-2026-09-14/v6/candidate'/target if cumulative else HERE.parent/'v3/shared-candidate'/target
  out=dest/target;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(source.read_bytes())
 apply('candidate.patch' if cumulative else 'cure-only.patch',dest)
 apply('shared-dependency.patch' if cumulative else 'shared-cure-only.patch',dest)
 expected={**m['candidate'],**m['shared_candidate']}
 got={target:sha(dest/target) for target in expected}
 assert got==expected,(name,got,expected)
 results[name]={'exact_reconstruction':True,'sha256':got}
subprocess.run(['git','apply','--check','--whitespace=error',str(HERE/'candidate.patch')],cwd=REPO,check=True)
results['product_originals_unchanged']={}
for target,expected in m['originals'].items():
 actual=sha(REPO/target) if (REPO/target).is_file() else None
 assert actual==expected,target
 results['product_originals_unchanged'][target]=actual
(HERE/'reconstruction.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps({'exact_reconstructions':2,'product_patch_check_exit':0,'named_product_originals_unchanged':True}))
