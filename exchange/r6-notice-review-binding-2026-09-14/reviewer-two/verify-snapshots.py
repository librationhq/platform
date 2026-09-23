"""Reconstruct both frozen patches in reviewer-owned finite directories."""
from pathlib import Path
import hashlib
import json
import subprocess

HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=PACKET.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
manifest=json.loads((PACKET/'source-manifest.json').read_text())
expected={'candidate.patch':'5275a42863a2b676c16e1c26a9c5126cf2e631067d0bae23f4a095dabbb27827','notice-only.patch':'0ac47cbefd0b7b35b44371f78ec35eb64ef040856f77b6c3aaad7b1e1d51d161','source-manifest.json':'465e0e06b41bf19e9f663952c13b2d0025dd9766285aa56eb561805bcc974350','README.md':'fa593334051b800f30d0bf648f3466e0581b53d97d0dffd52d5a422771fdcb81'}
for name,digest in expected.items():assert sha((PACKET/name).read_bytes())==digest,name
prior={}
for dep,digest in manifest['dependency_patch_sha256'].items():
    folder=ROOT/'exchange'/dep
    assert sha((folder/'candidate.patch').read_bytes())==digest,dep
    dm=json.loads((folder/'source-manifest.json').read_text())
    for name,h in dm['files'].items():
        path=folder/'files'/name if dep.startswith('r6-') else folder/'candidate'/Path(name).name
        data=path.read_bytes()
        assert sha(data)==h['candidate_sha256'],name
        prior[name]=data
results={}
for label,patchname in [('cumulative','candidate.patch'),('own-delta','notice-only.patch')]:
    directory=HERE/('snapshot-'+label)
    directory.mkdir(exist_ok=False)
    for name,h in manifest['files'].items():
        actual=ROOT/name
        base=actual.read_bytes() if actual.exists() else None
        assert (sha(base) if base is not None else None)==h['source_sha256'],name
        if label=='own-delta':base=prior.get(name,base)
        if base is not None:
            target=directory/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(base)
    completed=subprocess.run(['/usr/bin/patch','--batch','-p1','-d',str(directory)], input=(PACKET/patchname).read_bytes(), capture_output=True)
    assert completed.returncode==0,completed.stdout.decode()+completed.stderr.decode()
    matches={name:sha((directory/name).read_bytes()) for name in manifest['files']}
    for name,digest in matches.items():assert digest==manifest['files'][name]['candidate_sha256'],name
    results[label]={'patch':expected[patchname],'targets':len(matches),'reconstructed':matches,'patch_exit':completed.returncode}
results['runtime_dependencies']={}
for name,digest in manifest['runtime_dependency_files'].items():
    measured=sha((ROOT/name).read_bytes());assert measured==digest,name
    results['runtime_dependencies'][name]=measured
results['packet_hashes']=expected
(HERE/'snapshot-verification.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps({'both_reconstructions_match':True,'each_target_count':18,'runtime_dependency_count':len(results['runtime_dependencies']),'verification_sha256':sha((HERE/'snapshot-verification.json').read_bytes())}))
