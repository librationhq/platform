from pathlib import Path
import ast,hashlib,json,subprocess
H=Path(__file__).resolve().parent;P=H.parent;ROOT=P.parents[2]
sha=lambda b:hashlib.sha256(b).hexdigest()
m=json.loads((P/'source-manifest.json').read_text())
assert sha((P/'source-manifest.json').read_bytes())=='c7cfbd5115b9b2b1df9042c5fda0e3bdf32c8698800ce8b8645b243df53a79a8'
log={}
for n,x in m['files'].items():
 b=(ROOT/x['candidate_path']).read_bytes();assert sha(b)==x['candidate_sha256'],n
 d=H/'candidate'/n;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(b);log[n]=sha(b)
 for folder,field in [('cumulative-base','source_sha256'),('delta-base','delta_base_sha256')]:
  if x[field] is None:continue
  src=ROOT/n if folder=='cumulative-base' or n in m['own_targets'] else ROOT/x['candidate_path']
  a=src.read_bytes();assert sha(a)==x[field],(n,folder)
  dest=H/folder/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(a)
for n,s in m['dependencies'].items():assert sha((ROOT/n).read_bytes())==s,n
for n,s in m['migration_bootstrap'].items():assert sha((ROOT/n).read_bytes())==s,n
for folder,patchname in [('delta-base','own-delta.patch'),('cumulative-base','candidate.patch')]:
 r=subprocess.run(['patch','-p1','--fuzz=0','-i',str(P/patchname)],cwd=H/folder,text=True,capture_output=True)
 (H/(folder+'-reconstruction.txt')).write_text(r.stdout+r.stderr);assert r.returncode==0 and 'offset' not in r.stdout and 'fuzz' not in r.stdout
 for n,x in m['files'].items():assert sha((H/folder/n).read_bytes())==x['candidate_sha256'],n

def nodocs(path):
 t=ast.parse(path.read_text())
 for x in ast.walk(t):
  if isinstance(x,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and x.body and isinstance(x.body[0],ast.Expr) and isinstance(x.body[0].value,ast.Constant) and isinstance(x.body[0].value.value,str):x.body.pop(0)
 return ast.dump(t,include_attributes=False)
assert nodocs(P/'originals/packages/spine/triage/ratify.py')==nodocs(H/'candidate/packages/spine/triage/ratify.py')
(H/'source-verification.json').write_text(json.dumps({'manifest':sha((P/'source-manifest.json').read_bytes()),'subjects':log,'dependencies':m['dependencies'],'migration_bootstrap':m['migration_bootstrap'],'both_patches_exact':True,'triage_executable_AST_unchanged':True},indent=2)+'\n')
print('Verified38 candidate targets, dependencies, migration inputs, unchanged triage AST and two exact zero-fuzz reconstructions.')
