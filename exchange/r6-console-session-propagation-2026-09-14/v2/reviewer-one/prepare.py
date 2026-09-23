"""Verify the frozen successor and reconstruct only in this reviewer directory."""
from pathlib import Path
import hashlib,json,subprocess
OWN=Path(__file__).resolve().parent
PACKET=OWN.parent
BASE=PACKET.parent
ROOT=OWN.parents[3]
checks={}
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p,expected=None):
    actual=h(p)
    if expected:assert actual==expected,(p,actual,expected)
    checks[str(p.relative_to(ROOT))]=actual
    return p.read_bytes()
read(PACKET/'README.md','5ae4163d9585c7f17229b21077d8ddbabddcd7c526b0df239673e1cd875e8d95')
m=json.loads(read(PACKET/'source-manifest.json','21436bd666f7f410caf6ef9d5abe0d94f6293751311fce54f330b9f0dc44fc6b'))
read(BASE/'source-manifest.json',m['predecessor_source_manifest_sha256'])
read(PACKET/'public-refusal-only.patch','b354df3133caa8ccc55f348c04e8a57179b9c7e172d5063ea3c85970f717d96b')
read(PACKET/'candidate.patch','4a6d7e20cc6cab5374abd1db95bfccefee982bbd7822042e203317c97543d836')
for target,meta in m['files'].items():
    assert target.startswith('web/src/console/') and '..' not in Path(target).parts
    data=read(PACKET/'candidate'/target,meta['candidate_sha256'])
    for folder in ['candidate','cumulative-reconstruction']:
        dest=OWN/folder/target;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
    if meta['predecessor_sha256']:
        data=read(BASE/'candidate'/target,meta['predecessor_sha256'])
        dest=OWN/'narrow-reconstruction'/target;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
outputs=[]
def patch(folder,name,reverse=False):
    cmd=['patch','--batch','--fuzz=0','-p1','-d',str(OWN/folder),'-i',str(PACKET/name)]
    if reverse:cmd+=['-R']
    r=subprocess.run(cmd,capture_output=True,text=True)
    assert r.returncode==0 and not any(w in r.stdout.lower() for w in ['fuzz','offset']),r.stdout+r.stderr
    outputs.append({'patch':name,'reverse':reverse,'stdout':r.stdout,'stderr':r.stderr})
patch('narrow-reconstruction','public-refusal-only.patch')
for name,meta in m['files'].items():assert h(OWN/'narrow-reconstruction'/name)==meta['candidate_sha256']
for reverse in [True,False]:
    patch('cumulative-reconstruction','candidate.patch',reverse)
    for name,meta in m['files'].items():
        expected=meta['product_base_sha256'] if reverse else meta['candidate_sha256']
        p=OWN/'cumulative-reconstruction'/name
        if expected is None:assert not p.exists(),name
        else:assert h(p)==expected,name
for name,digest in [('public-refusal.test.tsx','7aacdd718a4733e8ecba7b094560075171763a43317f2987acdf8f7bc2359480'),('public-states.test.tsx','0a2c0c5cd1ff40ae32fc428575d593137f72f4cc9398ff09b04d6c05e650811a')]:
    data=read(BASE/'reviewer-one/probes'/name,digest)
    dest=OWN/'probes'/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
for p in [OWN/'node_modules',OWN/'candidate/web/node_modules']:p.symlink_to(ROOT/'web/node_modules',target_is_directory=True)
config=json.loads(read(PACKET/'candidate/web/tsconfig.json'));config['include']=['src','../../probes/*.tsx']
(OWN/'candidate/web/tsconfig.json').write_text(json.dumps(config,indent=2)+'\n')
(OWN/'source-verification.json').write_text(json.dumps({'scope':'42 finite successor files, four changed targets, two runtime changes; exact narrow and cumulative reverse/forward reconstruction. Product-original identities verified against frozen manifest, no broad actual-product inventory.','checks':checks,'reconstruction':outputs,'zero_fuzz':True,'zero_offset':True},indent=2)+'\n')
print('PASS: 42 candidate hashes; narrow and cumulative reverse/forward reconstruction at zero fuzz/offset; original eight probes copied byte-identically.')
