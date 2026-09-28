*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""One finite leased worker84 child, exact-resource observations and closure."""
from pathlib import Path
import subprocess, socket, json, os, time, datetime, threading, signal, hashlib, traceback
A=Path(__file__).parent
S=A.parents[1]
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
H='76ba356a48290a665aaa9a988f574b219e00e9ba'
name='spine-intake-test-pg-84';port=5585
release=json.loads((S/'deflection-c1-r2-runtime-release.json').read_text())
assert release['product']==H and release['worker']==84 and release['name']==name and release['port']==port
assert release['deadline_seconds']==300 and release['root_and_other_agents_no_DB']
assert release['probe_sha256']=='43b26f37c3fb834c039ff5250dcc26d1de9e23e3970eb5d29a67c4a84602564a'
R=A/'runtime-c1-r2';R.mkdir(exist_ok=False)
stamp=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def run(argv):
 return subprocess.run(argv,capture_output=True,text=True,timeout=15)
def git(*args):
 r=run(['git','-C',str(W),*args]);assert r.returncode==0,r.stderr;return r.stdout
assert git('rev-parse','HEAD').strip()==H
assert not git('status','--porcelain').strip()
bindings = {
 'packages/spine/api/app.py': '8eea063618e7bf36cc13f49d3b5783d7256701cde294098fc3fb5675a99e3686',
 'packages/spine/tests/test_deflection_channel.py': '94123a721ea22162ffb75c1912e9d40445c26375cf50d7078050791b0e6d3d4c',
}
for relative, expected in bindings.items():
 assert hashlib.sha256((W/relative).read_bytes()).hexdigest()==expected, relative
assert hashlib.sha256((A/'probe-c1-r2-proposed.py').read_bytes()).hexdigest()==release['probe_sha256']
release_sha256=hashlib.sha256((S/'deflection-c1-r2-runtime-release.json').read_bytes()).hexdigest()
pre=run(['docker','ps','-a','--filter',f'name=^/{name}$','--format','{{.ID}}']);assert pre.returncode==0 and not pre.stdout.strip(),pre.stderr
im=run(['docker','image','inspect','pgvector/pgvector:pg18']);assert im.returncode==0,im.stderr
with socket.socket() as sock:sock.bind(('127.0.0.1',port))
(R/'preflight.json').write_text(json.dumps({'at':stamp(),'head':H,'name':name,'name_absent':True,'port':port,'port_bind_free':True,'image_id':json.loads(im.stdout)[0]['Id'],'project_imports_started':False},indent=2)+'\n')
owned={};errors=[];stop=threading.Event()
def journal(row):
 with (R/'observations.jsonl').open('a') as f:f.write(json.dumps(row)+'\n');f.flush();os.fsync(f.fileno())
def observe():
 r=run(['docker','container','inspect',name])
 if r.returncode!=0:
  if 'no such' not in r.stderr.lower():raise RuntimeError(r.stderr)
  return
 item=json.loads(r.stdout)[0];cid=item['Id'];assert item['Name']=='/'+name
 volumes={m['Name'] for m in item.get('Mounts',[]) if m.get('Type')=='volume'}
 if cid not in owned:
  owned[cid]={'name':item['Name'],'created':item['Created'],'volumes':set()}
  journal({'event':'first_observation','at':stamp(),'id':cid,'name':item['Name'],'created':item['Created'],'volumes':sorted(volumes)})
 assert owned[cid]['created']==item['Created']
 added=volumes-owned[cid]['volumes']
 if added:journal({'event':'volume_observation','at':stamp(),'id':cid,'volumes':sorted(added)})
 owned[cid]['volumes'].update(volumes)
def watch():
 while not stop.is_set():
  try:observe()
  except Exception as exc:errors.append(repr(exc));journal({'event':'observer_error','at':stamp(),'error':repr(exc)})
  stop.wait(.35)
def serial():return {cid:dict(row,volumes=sorted(row['volumes'])) for cid,row in owned.items()}
env=dict(os.environ,SPINE_TEST_WORKER='84',PYTHONDONTWRITEBYTECODE='1')
argv=['python3','-B',str(A/'probe-c1-r2-proposed.py')]
receipt={'started':stamp(),'argv':argv,'cwd':str(W),'SPINE_TEST_WORKER':env['SPINE_TEST_WORKER'],'SPINE_WORKER':env.get('SPINE_WORKER'),'deadline_seconds':300,'release_sha256':release_sha256,'source_hashes':bindings,'probe_sha256':hashlib.sha256((A/'probe-c1-r2-proposed.py').read_bytes()).hexdigest(),'controller_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
(R/'invocation.json').write_text(json.dumps(receipt,indent=2)+'\n')
tick=time.monotonic();timeout=False
with (R/'stdout.txt').open('w') as out,(R/'stderr.txt').open('w') as err:
 child=subprocess.Popen(argv,cwd=W,env=env,stdout=out,stderr=err,start_new_session=True)
 watcher=threading.Thread(target=watch);watcher.start()
 try:
  try:child.wait(timeout=300)
  except subprocess.TimeoutExpired:
   timeout=True;os.killpg(child.pid,signal.SIGTERM)
   try:child.wait(timeout=10)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);child.wait(timeout=10)
 finally:
  stop.set();watcher.join(20)
  assert not watcher.is_alive()
  try:observe()
  except Exception as exc:errors.append(repr(exc))
try:os.killpg(child.pid,0);group_gone=False
except ProcessLookupError:group_gone=True
receipt.update({'pid':child.pid,'child_returncode':child.returncode,'reaped':child.poll() is not None,'group_gone':group_gone,'timeout':timeout,'elapsed_seconds':time.monotonic()-tick,'observed':serial(),'observer_errors':errors})
(R/'pre-cleanup.json').write_text(json.dumps(receipt,indent=2)+'\n')
cleanup=[]
for cid,row in owned.items():
 r=run(['docker','container','inspect',cid])
 if r.returncode==0:
  item=json.loads(r.stdout)[0];assert item['Name']==row['name'] and item['Created']==row['created']
  row['volumes'].update(m['Name'] for m in item.get('Mounts',[]) if m.get('Type')=='volume')
  removed=run(['docker','rm','-f','-v',cid]);assert removed.returncode==0,removed.stderr
 else:assert 'no such' in r.stderr.lower(),r.stderr
 for kind,identity in [('container',cid)]+[('volume',v) for v in sorted(row['volumes'])]:
  q=run(['docker',kind,'inspect',identity]);absence=q.returncode!=0 and 'no such' in q.stderr.lower()
  cleanup.append({'kind':kind,'id':identity,'absent':absence,'stdout':q.stdout,'stderr':q.stderr})
  assert absence,(kind,identity,q.stderr)
post=run(['docker','ps','-a','--filter',f'name=^/{name}$','--format','{{.ID}}']);assert post.returncode==0 and not post.stdout.strip()
with socket.socket() as sock:sock.bind(('127.0.0.1',port))
assert git('rev-parse','HEAD').strip()==H and not git('status','--porcelain').strip()
for relative, expected in bindings.items():
 assert hashlib.sha256((W/relative).read_bytes()).hexdigest()==expected, relative
assert hashlib.sha256((A/'probe-c1-r2-proposed.py').read_bytes()).hexdigest()==release['probe_sha256']
receipt.update({'completed':stamp(),'observed':serial(),'cleanup':cleanup,'port_free_after':True,'name_absent_after':True,'source_unchanged':True,'limits':'350ms exact-name observations, finite normal run; no arbitrary descendant/host-loss guarantee'})
(R/'result.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
assert owned and group_gone and not errors and not timeout
raise SystemExit(child.returncode)
