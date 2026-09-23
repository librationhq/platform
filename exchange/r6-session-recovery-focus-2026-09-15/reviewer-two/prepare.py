from pathlib import Path
import hashlib,json,subprocess
OWN=Path(__file__).resolve().parent;PACKET=OWN.parent;ROOT=OWN.parents[2];PRE=ROOT/'exchange/r6-holds-client-2026-09-14/v3'
checks={};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def read(p,h=None):
 v=sha(p)
 if h:assert v==h,(p,v,h)
 checks[str(p.relative_to(ROOT))]=v;return p.read_bytes()
m=json.loads(read(PACKET/'source-manifest.json','81d7c107a105f198b10e215a21bf38542770ad1a6de5d74e3da940e3d8225c12'))
read(PACKET/'README.md')
for name,d in m['patches'].items():read(PACKET/name,d['sha256'])
for n,d in m['submitted_files'].items():
 assert n.startswith('web/src/console/') and '..' not in Path(n).parts
 data=read(PACKET/'candidate'/n,d['candidate_sha256'])
 for f in ['candidate','cumulative-reconstruction']:
  p=OWN/f/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 if d['predecessor_sha256']:
  p=OWN/'focus-reconstruction'/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(read(PRE/'candidate'/n,d['predecessor_sha256']))
outputs=[]
def patch(folder,name,reverse=False):
 c=['patch','--batch','--fuzz=0','-p1','-d',str(OWN/folder),'-i',str(PACKET/name)]
 if reverse:c+=['-R']
 r=subprocess.run(c,text=True,capture_output=True);assert r.returncode==0 and not any(x in r.stdout.lower() for x in ['fuzz','offset']),r.stdout+r.stderr
 outputs.append({'name':name,'reverse':reverse,'output':r.stdout})
patch('focus-reconstruction','focus-only.patch')
for n,d in m['submitted_files'].items():assert sha(OWN/'focus-reconstruction'/n)==d['candidate_sha256']
for reverse in [True,False]:
 patch('cumulative-reconstruction','candidate.patch',reverse)
 for n,d in m['submitted_files'].items():
  p=OWN/'cumulative-reconstruction'/n;expected=d['actual_original_sha256'] if reverse else d['candidate_sha256']
  if expected:assert sha(p)==expected,n
  else:assert not p.exists(),n
for p in [OWN/'node_modules',OWN/'candidate/web/node_modules']:p.symlink_to(ROOT/'web/node_modules',target_is_directory=True)
config=json.loads(read(PACKET/'candidate/web/tsconfig.json'));config['include']=['src','../../probes/*.tsx']
(OWN/'candidate/web/tsconfig.json').write_text(json.dumps(config,indent=2)+'\n')
(OWN/'probes').mkdir()
(OWN/'source-verification.json').write_text(json.dumps({'checks':checks,'reconstruction':outputs,'zero_fuzz':True,'zero_offset':True,'note':'All51 candidates and50 predecessors, declared original hashes via reverse application; no broad actual product inventory.'},indent=2)+'\n')
print('PASS51 exact sources and both patches; zero fuzz/offset.')
