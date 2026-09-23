"""Independently reconstruct the finite Holds successor in this owned directory."""
from pathlib import Path
import hashlib,json,subprocess
OWN=Path(__file__).resolve().parent;PACKET=OWN.parent;BASE=PACKET.parent;ROOT=OWN.parents[3]
checks={}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p,expected=None):
    actual=sha(p)
    if expected:assert actual==expected,(p,actual,expected)
    checks[str(p.relative_to(ROOT))]=actual;return p.read_bytes()
read(PACKET/'README.md','5f0218787e8d57fbe515046a24c0c825f464be1cc19075cc4cefcad5a8d1ccdb')
m=json.loads(read(PACKET/'source-manifest.json','18ed55b7e51b5e134ab29d7998d684f044bcc4a542e5f9ad28b156f8562bc633'))
read(BASE/'source-manifest.json',m['v1_manifest_sha256'])
session=ROOT/'exchange/r6-console-session-propagation-2026-09-14/v2';read(session/'source-manifest.json',m['session_v2_manifest_sha256'])
read(PACKET/'COPY-DELTA.md',m['copy_delta_sha256'])
read(ROOT/'exchange/r6-holds-live-transport-2026-09-14/live/README.md')
for name,digest in m['patches'].items():read(PACKET/name,digest)
for target,meta in m['submitted_files'].items():
    assert target.startswith('web/src/console/') and '..' not in Path(target).parts
    data=read(PACKET/'candidate'/target,meta['candidate_sha256'])
    for folder in ['candidate','cumulative-reconstruction']:
        out=OWN/folder/target;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
    if meta['v1_sha256']:
        data=read(BASE/'candidate'/target,meta['v1_sha256'])
        for folder in ['holds-reconstruction','successor-reconstruction']:
            out=OWN/folder/target;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
    if target in m['session_runtime_overrides']:read(session/'candidate'/target,meta['candidate_sha256'])
outputs=[]
def patch(folder,name,reverse=False):
    cmd=['patch','--batch','--fuzz=0','-p1','-d',str(OWN/folder),'-i',str(PACKET/name)]
    if reverse:cmd+=['-R']
    r=subprocess.run(cmd,text=True,capture_output=True)
    assert r.returncode==0 and not any(x in r.stdout.lower() for x in ['fuzz','offset']),r.stdout+r.stderr
    outputs.append({'patch':name,'reverse':reverse,'stdout':r.stdout,'stderr':r.stderr})
patch('holds-reconstruction','holds-only.patch')
patch('successor-reconstruction','successor.patch')
for name,meta in m['submitted_files'].items():
    assert sha(OWN/'successor-reconstruction'/name)==meta['candidate_sha256']
    expected=meta['v1_sha256'] if name in m['session_runtime_overrides'] else meta['candidate_sha256']
    assert sha(OWN/'holds-reconstruction'/name)==expected
for reverse in [True,False]:
    patch('cumulative-reconstruction','candidate.patch',reverse)
    for name,meta in m['submitted_files'].items():
        p=OWN/'cumulative-reconstruction'/name;expected=meta['actual_original_sha256'] if reverse else meta['candidate_sha256']
        if expected is None:assert not p.exists(),name
        else:assert sha(p)==expected,name
orig=ROOT/m['independent_probe']['original_source'];data=read(orig,m['independent_probe']['original_sha256'])
(OWN/'probes').mkdir(exist_ok=True);(OWN/'probes/read-removal-focus.test.tsx').write_bytes(data)
for p in [OWN/'node_modules',OWN/'candidate/web/node_modules']:p.symlink_to(ROOT/'web/node_modules',target_is_directory=True)
config=json.loads(read(PACKET/'candidate/web/tsconfig.json'));config['include']=['src','../../probes/*.tsx'];config['compilerOptions']['types']=['vite/client']
(OWN/'candidate/web/tsconfig.json').write_text(json.dumps(config,indent=2)+'\n')
(OWN/'source-verification.json').write_text(json.dumps({'scope':'48 finite sources; four-target Holds, six-target successor and cumulative reverse/forward reconstruction. Original identities checked against frozen manifest; no product inventory.','checks':checks,'reconstruction':outputs,'zero_fuzz':True,'zero_offset':True},indent=2)+'\n')
print('PASS: all48 candidates, exact session overrides and all three patches; zero fuzz/offset; original focus probe copied byte-identically.')
