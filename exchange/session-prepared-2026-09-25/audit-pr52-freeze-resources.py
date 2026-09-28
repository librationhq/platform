*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,hashlib,socket
s=Path(__file__).parent;w='~/.codex/worktrees/percard-sort-door/Libration AI Platform'
manifest=json.loads((s/'makers/as-recorded-ledger-MAKER-4650-artifacts/manifest.json').read_text())
for e in manifest:
 b=Path(e['path']).read_bytes();assert len(b)==e['bytes'] and hashlib.sha256(b).hexdigest()==e['sha256'],e['path']
assert subprocess.check_output(['git','-C',w,'rev-parse','HEAD'],text=True).strip()=='7ef5c855734d926c152624986eb66adfa2ca677c'
assert not subprocess.check_output(['git','-C',w,'status','--porcelain'],text=True).strip()
r=json.loads((s/'makers/as-recorded-ledger-MAKER-4650-artifacts/resource-summary.json').read_text());checks=[]
for o in r['objects']:
 for kind,identity in [('container',o['id'])]+[('volume',v) for v in o['volumes']]:
  p=subprocess.run(['docker',kind,'inspect',identity],text=True,capture_output=True);assert p.returncode!=0 and ('No such' in p.stderr or 'no such' in p.stderr),(kind,identity,p.stderr);checks.append({'kind':kind,'id':identity,'exit':p.returncode,'stderr':p.stderr.strip()})
for worker,port in [('4650',10151),('4651',10152)]:
 p=subprocess.run(['docker','container','inspect','spine-intake-test-pg-'+worker],text=True,capture_output=True);assert p.returncode!=0 and ('No such' in p.stderr or 'no such' in p.stderr),p.stderr
 with socket.socket() as q:assert q.connect_ex(('127.0.0.1',port))!=0
(s/'pr52-parent-freeze-resource-audit.json').write_text(json.dumps({'checked_at':datetime.now(timezone.utc).isoformat(),'source':'7ef5c855734d926c152624986eb66adfa2ca677c','manifest_entries':len(manifest),'closure_checks':checks,'source_clean':True,'workers_initially_absent':['4650','4651'],'ports_free':[10151,10152],'initial_sandbox_attempt':'Docker socket permission denied; not an absence measurement. Same read-only checks retried with approved socket access.'},indent=2)+'\n')
print('PR52:25 artifact hashes verified; exact source clean;12 owned-object absence checks;4650 and4651 names absent/ports free.')
