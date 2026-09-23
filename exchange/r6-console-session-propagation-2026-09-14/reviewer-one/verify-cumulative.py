"""Reverse/forward the exact cumulative patch in reviewer-owned copies only."""
from pathlib import Path
import hashlib,json,subprocess
own=Path(__file__).resolve().parent;p=own.parent
h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads((p/'source-manifest.json').read_text())['files']
assert h(p/'candidate.patch')=='824aba003d54acff245d8a6f611c8e606f98c064a54e20b1cd4d3cb8ca9c681b'
dest=own/'cumulative-reconstruction';dest.mkdir(exist_ok=False)
for name,e in m.items():
    source=own/'candidate'/name;assert h(source)==e['candidate_sha256']
    target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(source.read_bytes())
outputs=[]
for reverse in [True,False]:
    cmd=['patch','--batch','--fuzz=0','-p1','-d',str(dest),'-i',str(p/'candidate.patch')]
    if reverse:cmd.append('-R')
    r=subprocess.run(cmd,capture_output=True,text=True)
    assert r.returncode==0 and 'fuzz' not in r.stdout and 'offset' not in r.stdout,r.stdout+r.stderr
    outputs.append({'reverse':reverse,'stdout':r.stdout})
    for name,e in m.items():
        expected=e['product_base_sha256'] if reverse else e['candidate_sha256']
        if expected is None:assert not (dest/name).exists(),name
        else:assert h(dest/name)==expected,name
(own/'cumulative-reconstruction.json').write_text(json.dumps({'scope':'Reverse proves original-byte identities against frozen manifest, then forward reconstructs candidate; no actual product source was read by this instrument.','files':len(m),'passes':outputs},indent=2)+'\n')
print('Reverse/forward cumulative reconstruction: all41 candidate targets, zero fuzz/offset; reverse original identities match frozen manifest.')
