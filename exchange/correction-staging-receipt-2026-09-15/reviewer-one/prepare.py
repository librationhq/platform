import ast,hashlib,json,shutil,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[2];S=P.parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(S/'source-manifest.json')=='6c1522ef744daf1cb8b224074c6ada1438beec60353c8d24315455fdf7a233dd'
m=json.loads((S/'source-manifest.json').read_text());base={}
for n,h in m['base'].items():assert sha(R/n)==h;base.update(json.loads((R/n).read_text()))
for n,e in m['files'].items():
 assert sha(R/e['candidate_path'])==e['candidate_sha256'];assert (sha(R/n)if(R/n).exists()else None)==e['source_sha256']
 if n.endswith('.py'):compile((R/e['candidate_path']).read_bytes(),n,'exec')
assert len(m['files'])==60 and len(base['files'])==58
assert all(m['files'][n]['candidate_sha256']==e['candidate_sha256']for n,e in base['files'].items())
for n,h in m['evidence'].items():assert sha(S/n)==h
inputs=json.loads((S/'candidate-02/inputs.json').read_text())
assert all(sha(R/n)==h for n,h in inputs.items())
proof={}
for kind,targets in [('own-delta',m['own_targets']),('candidate',list(m['files']))]:
 patch=S/(kind+'.patch');assert sha(patch)==m['patches'][patch.name]
 d=P/'reconstruction'/kind;d.mkdir(parents=True)
 for n in targets:
  if(R/n).exists():out=d/n;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(R/n,out)
 result=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(patch)],cwd=d,text=True,capture_output=True)
 (P/(kind+'-patch.txt')).write_text(result.stdout+result.stderr)
 assert result.returncode==0 and 'offset'not in result.stdout and 'fuzz'not in result.stdout
 assert all(sha(d/n)==m['files'][n]['candidate_sha256']for n in targets)
 proof[kind]={'targets':len(targets),'sha256':sha(patch),'all_hashes_match':True,'offset':0,'fuzz':0}
def function(p,name):return next(n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)and n.name==name)
old=function(R/'packages/spine/notify/correction.py','issue_correction');new=function(R/m['files']['packages/spine/notify/correction.py']['candidate_path'],'stage_correction')
dump=lambda n:ast.dump(n,include_attributes=False)
assert dump(old.args)==dump(new.args)
assert list(map(dump,old.body[1:3]))==list(map(dump,new.body[1:3]))
a=old.body[3];b=new.body[3];assert isinstance(a,ast.With)and isinstance(b,ast.With)
assert list(map(dump,a.items))==list(map(dump,b.items))
assert list(map(dump,a.body[:-1]))==list(map(dump,b.body[:-2]))
(P/'source-verification.json').write_text(json.dumps({'subject_manifest':sha(S/'source-manifest.json'),'source_targets':60,'all58_parent_sources_exact':True,'maker261_inputs_verified':len(inputs),'patches':proof,'arguments_validation_payload_before_insert_AST_unchanged':True,'python_compile':'pass'},indent=2)+'\n')
print('60sources,58parentbytes,261makerinputs exact; bothpatches reconstructed; producer arguments and pre-insert validation/payload AST unchanged.')
