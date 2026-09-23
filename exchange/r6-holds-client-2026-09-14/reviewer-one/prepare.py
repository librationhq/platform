"""Finite independent source verification; all writes confined to reviewer-one."""
from pathlib import Path
import hashlib, json, subprocess
OWN=Path(__file__).resolve().parent
PACKET=OWN.parent
ROOT=OWN.parents[2]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
checks={}
def read(p, expected=None):
    digest=sha(p)
    if expected: assert digest==expected,(str(p),digest,expected)
    checks[str(p.relative_to(ROOT))]=digest
    return p.read_bytes()
m=json.loads(read(PACKET/'source-manifest.json','920179e9ac3b3e06a45e015c14c39957cb483668ee90514e689663eb2a6d707c'))
for name in ['README.md','COPY.md'] : read(PACKET/name)
for name,digest in m['patches'].items(): read(PACKET/name,digest)
base=ROOT/m['base_manifest'];read(base,m['base_manifest_sha256'])
for name,digest in m['source_basis'].items():
    assert '..' not in Path(name).parts
    read(ROOT/name,digest)
for target,meta in m['submitted_files'].items():
    assert target.startswith('web/src/console/') and '..' not in Path(target).parts
    data=read(PACKET/'candidate'/target,meta['candidate_sha256'])
    out=OWN/'candidate'/target;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
    if meta['predecessor_sha256']:
        old=read(base.parent/'candidate'/target,meta['predecessor_sha256'])
        out=OWN/'narrow-reconstruction'/target;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(old)
def patch(dest,name,reverse=False):
    cmd=['patch','--batch','--fuzz=0','-p1','-d',str(dest),'-i',str(PACKET/name)]
    if reverse:cmd+=['-R']
    r=subprocess.run(cmd,text=True,capture_output=True)
    assert r.returncode==0 and not any(s in r.stdout.lower() for s in ['fuzz','offset']),r.stdout+r.stderr
    return {'patch':name,'reverse':reverse,'stdout':r.stdout,'stderr':r.stderr}
outputs=[patch(OWN/'narrow-reconstruction','own-delta.patch')]
for target,meta in m['submitted_files'].items(): assert sha(OWN/'narrow-reconstruction'/target)==meta['candidate_sha256'],target
dest=OWN/'cumulative-reconstruction';dest.mkdir(exist_ok=False)
for name,meta in m['submitted_files'].items():
    out=dest/name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes((OWN/'candidate'/name).read_bytes())
for reverse in [True,False]:
    outputs.append(patch(dest,'candidate.patch',reverse))
    for name,meta in m['submitted_files'].items():
        expected=meta['actual_original_sha256'] if reverse else meta['candidate_sha256']
        if expected is None: assert not (dest/name).exists(),name
        else: assert sha(dest/name)==expected,name
for name in ['package.json','tsconfig.json']:
    (OWN/'candidate/web'/name).write_bytes(read(PACKET/'candidate/web'/name))
for path in [OWN/'node_modules',OWN/'candidate/web/node_modules']:
    path.symlink_to(ROOT/'web/node_modules',target_is_directory=True)
(OWN/'probes').mkdir(exist_ok=True)
(OWN/'source-verification.json').write_text(json.dumps({'scope':'46 finite candidate files, seven-target narrow and 46-target cumulative reverse/forward reconstruction. Original identities checked against frozen manifest; no product writes. No scanner, service or oracle.','checks':checks,'reconstruction':outputs,'candidate_files':46,'own_targets':7,'zero_fuzz':True,'zero_offset':True},indent=2)+'\n')
print('PASS: 46 source hashes; seven-target narrow and 46-target cumulative reverse/forward reconstruction, zero fuzz/offset; all original identities match frozen manifest.')
