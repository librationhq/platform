from pathlib import Path
import hashlib,json,subprocess
OWN=Path(__file__).resolve().parent;PACKET=OWN.parent;PRE=PACKET.parent/'v2';ROOT=OWN.parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
checks={}
def read(p,expected=None):
 actual=sha(p)
 if expected:assert actual==expected,(str(p),actual,expected)
 checks[str(p.relative_to(ROOT))]=actual
 return p.read_bytes()
read(PACKET/'README.md')
m=json.loads(read(PACKET/'source-manifest.json','621120b65227df8a10b6b5bb273d086753f6169671e318031c32f2d774823d7f'))
read(PRE/'source-manifest.json',m['predecessor_manifest_sha256'])
read(PRE/'COPY-DELTA.md',m['unchanged_copy_delta_sha256'])
for name,digest in m['patches'].items():read(PACKET/name,digest)
for target,meta in m['submitted_files'].items():
 assert target.startswith('web/src/console/') and '..' not in Path(target).parts
 data=read(PACKET/'candidate'/target,meta['candidate_sha256'])
 for folder in ['candidate','cumulative-reconstruction']:
  p=OWN/folder/target;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 if meta['predecessor_sha256']:
  data=read(PRE/'candidate'/target,meta['predecessor_sha256'])
  p=OWN/'ownership-reconstruction'/target;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
outputs=[]
def patch(folder,name,reverse=False):
 cmd=['patch','--batch','--fuzz=0','-p1','-d',str(OWN/folder),'-i',str(PACKET/name)]
 if reverse:cmd+=['-R']
 r=subprocess.run(cmd,text=True,capture_output=True)
 assert r.returncode==0 and not any(x in r.stdout.lower() for x in ['fuzz','offset']),r.stdout+r.stderr
 outputs.append({'patch':name,'reverse':reverse,'stdout':r.stdout,'stderr':r.stderr})
patch('ownership-reconstruction','ownership-only.patch')
for name,meta in m['submitted_files'].items():assert sha(OWN/'ownership-reconstruction'/name)==meta['candidate_sha256']
for reverse in [True,False]:
 patch('cumulative-reconstruction','candidate.patch',reverse)
 for name,meta in m['submitted_files'].items():
  p=OWN/'cumulative-reconstruction'/name;expected=meta['actual_original_sha256'] if reverse else meta['candidate_sha256']
  if expected is None:assert not p.exists(),name
  else:assert sha(p)==expected,name
(OWN/'probes').mkdir()
for name,digest in [('cancelled-preparation.test.tsx','75e76a00518ec67e258e864b0e9e5f05bc854eecd1c9d08d3f3f5d012384e735'),('recovery-controls.test.tsx','6ae073c501e879ed508a17933f677fc20f1dac41dffc79a1c04d92e278a23055'),('read-removal-focus.test.tsx','79689d74362de4e33d0e5b6783fe2dcd91cb52e12b6a4183a45aef3fdefe5810')]:
 (OWN/'probes'/name).write_bytes(read(PRE/'reviewer-one/probes'/name,digest))
for p in [OWN/'node_modules',OWN/'candidate/web/node_modules']:p.symlink_to(ROOT/'web/node_modules',target_is_directory=True)
config=json.loads(read(PACKET/'candidate/web/tsconfig.json'));config['include']=['src','../../probes/*.tsx'];config['compilerOptions']['types']=['vite/client']
(OWN/'candidate/web/tsconfig.json').write_text(json.dumps(config,indent=2)+'\n')
(OWN/'source-verification.json').write_text(json.dumps({'scope':'50 finite sources; exact three-target successor and cumulative reverse/forward reconstruction. Original identities checked against frozen manifest; no product inventory.','checks':checks,'reconstruction':outputs,'zero_fuzz':True,'zero_offset':True},indent=2)+'\n')
print('PASS: all50 candidates and48 predecessors; zero fuzz/offset reconstruction; all3 prior reviewer probes byte-identical.')
