"""Read finite frozen inputs; reconstruct only into this reviewer directory."""
from pathlib import Path
import hashlib,json,subprocess
OWN=Path(__file__).resolve().parent
PACKET=OWN.parent
ROOT=OWN.parents[2]
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
checks={}
def read(p,sha):
    actual=h(p);assert actual==sha,(p,actual,sha)
    checks[str(p.relative_to(ROOT))]=sha
    return p.read_bytes()
manifest=PACKET/'source-manifest.json'
read(manifest,'44d1e67efdfb2e44d72291cca8baf99e725347d969286c196722ff8c30a5a31e')
m=json.loads(manifest.read_text())
read(PACKET/'predecessor-manifest.json',m['predecessor_manifest_sha256'])
read(PACKET/'candidate.patch','824aba003d54acff245d8a6f611c8e606f98c064a54e20b1cd4d3cb8ca9c681b')
read(PACKET/'session-propagation-only.patch','816efb4bf12d2e1f53c09c7c221f7f993c6b8c3f771cd5b7d12db518c868e8b8')
recon=OWN/'reconstruction'
recon.mkdir(exist_ok=False)
for target,meta in m['files'].items():
    assert target.startswith('web/src/console/') and '..' not in Path(target).parts
    data=read(PACKET/'candidate'/target,meta['candidate_sha256'])
    out=OWN/'candidate'/target;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
    if meta['predecessor_sha256']:
        data=read(PACKET/'base'/target,meta['predecessor_sha256'])
        out=recon/target;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
r=subprocess.run(['patch','--batch','--fuzz=0','-p1','-d',str(recon),'-i',str(PACKET/'session-propagation-only.patch')],text=True,capture_output=True)
assert r.returncode==0 and 'offset' not in r.stdout and 'fuzz' not in r.stdout,r.stdout+r.stderr
for target,meta in m['files'].items():assert h(recon/target)==meta['candidate_sha256'],target
deps=ROOT/'web/node_modules'
for link in [OWN/'node_modules',OWN/'candidate/web/node_modules']:
    if not link.exists():link.symlink_to(deps,target_is_directory=True)
config=json.loads((PACKET/'candidate/web/tsconfig.json').read_text());config['include']=['src','../../probes/*.tsx']
(OWN/'candidate/web/tsconfig.json').write_text(json.dumps(config,indent=2)+'\n')
(OWN/'probes').mkdir(exist_ok=True)
(OWN/'source-verification.json').write_text(json.dumps({'checks':checks,'candidate_files':len(m['files']),'reconstruction_stdout':r.stdout,'zero_fuzz':True,'zero_offset':True},indent=2)+'\n')
print(f"Verified {len(checks)} input hashes; reconstructed all {len(m['files'])} files at zero fuzz/offset.")
