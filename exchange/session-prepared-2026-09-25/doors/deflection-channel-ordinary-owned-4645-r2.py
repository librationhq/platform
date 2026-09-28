*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Finite PR79 ordinary lease capture. Never imports project code in supervisor."""
import datetime, hashlib, json, os, signal, socket, subprocess, sys, threading, time
from pathlib import Path
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
R=json.loads((S/'deflection-independent-runtime-release.json').read_text())
assert R['ordinary']['worker']==83 and R['ordinary']['port']==5584 and R['root_regressions_closed']
kind=sys.argv[1]
assert kind in ('predecessor','product','boundary')
repo=Path('~/.codex/worktrees/'+('tripwire-anchor' if kind=='predecessor' else 'platform-landing')+'/Libration AI Platform')
head=R['predecessor' if kind=='predecessor' else 'product']
folder=S/'doors'/('deflection-channel-ordinary-4645-'+kind+'-r2');folder.mkdir(exist_ok=False)
name='spine-intake-test-pg-83';port=5584
stamp=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def run(argv): return subprocess.run(argv,capture_output=True,text=True,timeout=25)
def git(*argv):
 q=run(['git','--no-optional-locks','-C',str(repo),*argv]);assert q.returncode==0,q.stderr;return q.stdout
assert git('rev-parse','HEAD').strip()==head
assert not git('status','--porcelain').strip()
q=run(['docker','ps','-a','--filter','name=^/'+name+'$','--format','{{.ID}}']);assert q.returncode==0 and not q.stdout.strip(),q.stderr
q=run(['docker','image','inspect','pgvector/pgvector:pg18']);assert q.returncode==0,q.stderr
image=json.loads(q.stdout)[0]['Id']
with socket.socket() as sock: sock.bind(('127.0.0.1',port))
start=stamp();owned={};errors=[];stop=threading.Event()
(folder/'preflight.json').write_text(json.dumps({'at':start,'head':head,'name_absent':True,'port_free':True,'image':image,'name':name,'port':port},indent=2)+'\n')
def record(row):
 with (folder/'observations.jsonl').open('a') as f:f.write(json.dumps(row)+'\n');f.flush();os.fsync(f.fileno())
def inspect():
 q=run(['docker','container','inspect',name])
 if q.returncode:
  if 'no such' not in q.stderr.lower():raise RuntimeError(q.stderr)
  return
 x=json.loads(q.stdout)[0];cid=x['Id'];assert x['Name']=='/'+name
 created=datetime.datetime.fromisoformat(x['Created'].replace('Z','+00:00'))
 assert created>=datetime.datetime.fromisoformat(start), 'Unowned preexisting creation'
 volumes={m['Name'] for m in x.get('Mounts',[]) if m.get('Type')=='volume'}
 if cid not in owned:
  owned[cid]={'name':x['Name'],'created':x['Created'],'volumes':set()}
  record({'at':stamp(),'event':'first_observation','id':cid,'name':x['Name'],'created':x['Created'],'volumes':sorted(volumes)})
 assert owned[cid]['created']==x['Created']
 added=volumes-owned[cid]['volumes']
 if added:record({'at':stamp(),'event':'volume_observation','id':cid,'volumes':sorted(added)})
 owned[cid]['volumes'].update(volumes)
def watch():
 while not stop.is_set():
  try:inspect()
  except Exception as e:errors.append(repr(e));record({'event':'observer_error','error':repr(e)})
  stop.wait(.15)
if kind=='boundary':argv=['python3','-B',str(S/'doors/deflection-channel-ordinary-boundary-4645.py')]
else:
 target='packages.spine.tests.test_deflection_channel'
 if kind=='predecessor':target+='.DeflectionChannel.test_real_sms_report_refuses_without_changing_state'
 argv=['python3','-B','-m','unittest','-v',target]
env=dict(os.environ,SPINE_TEST_WORKER='83',PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(repo))
tick=time.monotonic();p=subprocess.Popen(argv,cwd=repo,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
t=threading.Thread(target=watch);t.start();timed_out=False
try:
 try:out,err=p.communicate(timeout=300)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(p.pid,signal.SIGTERM)
  try:out,err=p.communicate(timeout=10)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=10)
finally:
 stop.set();t.join(30);assert not t.is_alive();inspect()
(folder/'stdout.txt').write_text(out);(folder/'stderr.txt').write_text(err)
try:os.killpg(p.pid,0);group_gone=False
except ProcessLookupError:group_gone=True
serial=lambda:{k:dict(v,volumes=sorted(v['volumes'])) for k,v in owned.items()}
receipt={'started':start,'head':head,'argv':argv,'pid':p.pid,'returncode':p.returncode,'elapsed_seconds':time.monotonic()-tick,'timeout':timed_out,'reaped':p.poll() is not None,'group_gone':group_gone,'owned':serial(),'observer_errors':errors}
(folder/'before-closure.json').write_text(json.dumps(receipt,indent=2)+'\n')
assert group_gone,'Owned group remains; stop and report'
closure=[]
for cid,known in owned.items():
 q=run(['docker','container','inspect',cid])
 if q.returncode==0:
  x=json.loads(q.stdout)[0];assert (x['Name'],x['Created'])==(known['name'],known['created'])
  known['volumes'].update(m['Name'] for m in x.get('Mounts',[]) if m.get('Type')=='volume')
  q=run(['docker','rm','-f','-v',cid]);assert q.returncode==0,q.stderr
 else:assert 'no such' in q.stderr.lower(),q.stderr
 for typ,ident in [('container',cid)]+[('volume',v) for v in sorted(known['volumes'])]:
  q=run(['docker',typ,'inspect',ident]);absent=q.returncode!=0 and 'no such' in q.stderr.lower()
  closure.append({'kind':typ,'id':ident,'absent':absent,'stderr':q.stderr});assert absent
q=run(['docker','ps','-a','--filter','name=^/'+name+'$','--format','{{.ID}}']);assert q.returncode==0 and not q.stdout.strip()
with socket.socket() as sock:sock.bind(('127.0.0.1',port))
assert git('rev-parse','HEAD').strip()==head and not git('status','--porcelain').strip()
receipt.update({'completed':stamp(),'owned':serial(),'closure':closure,'name_absent_after':True,'port_free_after':True,'source_clean_unchanged':True,'limits':'150ms name observations and observed volumes; not exhaustive acquisition/descendant/host-loss proof'})
(folder/'result.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
assert owned and not errors and not timed_out
raise SystemExit(p.returncode)
