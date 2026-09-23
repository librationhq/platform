from pathlib import Path
import hashlib,json,subprocess
p=Path(__file__).resolve().parent;packet=p.parent;root=p.parents[3];checks={};sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
def bind(q,h=None):
 got=sha(q)
 if h:assert got==h,(q,got,h)
 checks[str(q.relative_to(root))]=got;return q.read_bytes()
m=json.loads(bind(packet/'source-manifest.json','bf48a0c324f941c625232e9f951e20b1d6e56d77d6e103e31cfc3cee59f8871a'))
bind(packet/'candidate.patch',m['patch_sha256']);bind(packet/'README.md');bind(packet/'COPY-CLASSIFICATION.md')
bind(packet.parent/'INDEPENDENT-CAUSE-DESIGN.md','79def86f9bcc80b3901f9e94c4ec8ce83b6d33d64835e6d05978025c1a8bf4ec')
for name,item in m['candidate_files'].items():
 assert name.startswith(('web/src/console/','packages/spine/')) and '..' not in Path(name).parts
 data=bind(packet/'files'/name,item['sha256']);out=p/'candidate'/name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
 if item['baseline_sha256']:
  data=bind(packet/'baseline'/name,item['baseline_sha256']);out=p/'reconstruction'/name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
cmd=['patch','--batch','--fuzz=0','-p1','-d',str(p/'reconstruction'),'-i',str(packet/'candidate.patch')]
r=subprocess.run(cmd,text=True,capture_output=True);assert r.returncode==0 and not any(x in r.stdout.lower() for x in ['fuzz','offset']),r.stdout+r.stderr
for name,item in m['candidate_files'].items():assert sha(p/'reconstruction'/name)==item['sha256']
for name,item in m['read_only_originals_reverified'].items():bind(Path(name),item)
for filename in ['web-dependencies.json','web-dependencies-added.json']:
 for name,item in json.loads(bind(packet/filename)).items():
  data=bind(Path(item['source']),item['sha256']);name=name if name.startswith('web/') else 'web/src/console/'+name
  out=p/'candidate'/name
  if not out.exists():out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
(p/'candidate/web/node_modules').symlink_to(root/'web/node_modules',target_is_directory=True)
(p/'source-verification.json').write_text(json.dumps({'checks':checks,'reconstruction_stdout':r.stdout,'zero_fuzz':True,'zero_offset':True},indent=2)+'\n')
print('PASS7 exact patch targets and finite dependencies; zero fuzz/offset.')
