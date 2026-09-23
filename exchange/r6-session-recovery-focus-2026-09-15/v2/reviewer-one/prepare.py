from pathlib import Path
import hashlib,json,subprocess
OWN=Path(__file__).resolve().parent;PACKET=OWN.parent;PRE=PACKET.parent;ROOT=OWN.parents[3]
checks={};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def read(p,h=None):
 v=sha(p)
 if h:assert v==h,(p,v,h)
 checks[str(p.relative_to(ROOT))]=v;return p.read_bytes()
m=json.loads(read(PACKET/'source-manifest.json','41600fa4cfbf908fe8f49b4591327aef545d97788f9d8231d161319ed192b7ff'))
read(PACKET/'README.md',m['evidence']['README.md'])
read(PRE/'source-manifest.json',m['predecessor_manifest_sha256'])
for n,d in m['patches'].items():read(PACKET/n,d['sha256'])
for n,d in m['submitted_files'].items():
 assert n.startswith('web/src/console/') and '..' not in Path(n).parts
 data=read(PACKET/'candidate'/n,d['candidate_sha256'])
 for folder in ['candidate','cumulative-reconstruction']:
  p=OWN/folder/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 if d['predecessor_sha256']:
  p=OWN/'focus-reconstruction'/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(read(PRE/'candidate'/n,d['predecessor_sha256']))
outputs=[]
def patch(folder,name,reverse=False):
 c=['patch','--batch','--fuzz=0','-p1','-d',str(OWN/folder),'-i',str(PACKET/name)]+(['-R'] if reverse else [])
 r=subprocess.run(c,text=True,capture_output=True);assert r.returncode==0 and not any(x in r.stdout.lower() for x in ['fuzz','offset']),r.stdout+r.stderr
 outputs.append({'name':name,'reverse':reverse,'output':r.stdout})
patch('focus-reconstruction','focus-departure.patch')
for n,d in m['submitted_files'].items():assert sha(OWN/'focus-reconstruction'/n)==d['candidate_sha256']
for reverse in [True,False]:
 patch('cumulative-reconstruction','candidate.patch',reverse)
 for n,d in m['submitted_files'].items():
  p=OWN/'cumulative-reconstruction'/n;expected=d['actual_original_sha256'] if reverse else d['candidate_sha256']
  if expected:assert sha(p)==expected,n
  else:assert not p.exists(),n
for p in [OWN/'node_modules',OWN/'candidate/web/node_modules']:p.symlink_to(ROOT/'web/node_modules',target_is_directory=True)
config=json.loads(read(PACKET/'candidate/web/tsconfig.json',m['evidence']['candidate/web/tsconfig.json']));config['include']=['src','../../probes/*.tsx']
(OWN/'candidate/web/tsconfig.json').write_text(json.dumps(config,indent=2)+'\n')
(OWN/'probes').mkdir()
(OWN/'probes/independent-session-focus.test.tsx').write_bytes(read(PRE/'reviewer-two/probes/independent-session-focus.test.tsx','307ef433491b784efb19262d0dca8e3fa56fcd62413a1b4e4ae5c5eb867d5dc6'))
(OWN/'source-verification.json').write_text(json.dumps({'checks':checks,'reconstruction':outputs,'zero_fuzz':True,'zero_offset':True,'note':'All52 candidates and51 predecessors; declared original hashes via reverse application. No new actual product inventory.'},indent=2)+'\n')
print('PASS52source+51predecessor hashes and zero-fuzz/no-offset reconstructions.')
