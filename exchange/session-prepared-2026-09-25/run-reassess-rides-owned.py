*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,os,json,hashlib,time,threading,socket,sys,signal
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
label=sys.argv[1];selectors=sys.argv[2:];assert selectors
folder=s/label;folder.mkdir(exist_ok=False)
name='spine-intake-test-pg-81';port=5582
stamp=lambda:datetime.now(timezone.utc).isoformat()
def run(args):return subprocess.run(args,capture_output=True,text=True,timeout=30)
pre=run(['docker','ps','-a','--filter',f'name=^/{name}$','--format','{{.ID}}']);assert pre.returncode==0 and not pre.stdout.strip(),pre
im=run(['docker','image','inspect','pgvector/pgvector:pg18']);assert im.returncode==0,im.stderr
sock=socket.socket();sock.bind(('127.0.0.1',port));sock.close()
(folder/'preflight.json').write_text(json.dumps({'at':stamp(),'name_absent':True,'port_free':True,'image':json.loads(im.stdout)[0]['Id'],'name':name,'port':port},indent=2)+'\n')
owned={};observations=[];stop=threading.Event();errors=[]
def inspect_once():
 r=run(['docker','inspect',name])
 if r.returncode==0:
  item=json.loads(r.stdout)[0];cid=item['Id'];vs={x['Name'] for x in item.get('Mounts',[]) if x.get('Type')=='volume'}
  old=owned.setdefault(cid,set());old.update(vs)
  observations.append({'at':stamp(),'id':cid,'volumes':sorted(vs)})
 elif 'no such object' not in r.stderr.lower():errors.append(r.stderr)
def watch():
 while not stop.is_set():
  try:inspect_once()
  except Exception as e:errors.append(str(e))
  stop.wait(.35)
env=dict(os.environ,SPINE_TEST_WORKER='81',PYTHONDONTWRITEBYTECODE='1')
argv=['python3','-B','-m','unittest','-v',*selectors]
start=stamp();tick=time.monotonic();p=subprocess.Popen(argv,cwd=w,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
t=threading.Thread(target=watch);t.start();timeout=False
try:
 try:out,err=p.communicate(timeout=600)
 except subprocess.TimeoutExpired:
  timeout=True;os.killpg(p.pid,signal.SIGTERM)
  try:out,err=p.communicate(timeout=10)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=10)
finally:
 stop.set();t.join(35);assert not t.is_alive();inspect_once()
elapsed=time.monotonic()-tick
(folder/'stdout.txt').write_text(out);(folder/'stderr.txt').write_text(err)
(folder/'observations.json').write_text(json.dumps(observations,indent=2)+'\n')
(folder/'pre-cleanup.json').write_text(json.dumps({'at':stamp(),'pid':p.pid,'returncode':p.returncode,'reaped':p.poll() is not None,'started':start,'elapsed_seconds':elapsed,'owned_containers':{k:sorted(v) for k,v in owned.items()}},indent=2)+'\n')
cleanup=[]
for cid,volumes in owned.items():
 r=run(['docker','inspect',cid])
 if r.returncode==0:
  item=json.loads(r.stdout)[0];assert item['Name']=='/'+name
  volumes.update(x['Name'] for x in item.get('Mounts',[]) if x.get('Type')=='volume')
  removed=run(['docker','rm','-f','-v',cid]);assert removed.returncode==0,removed.stderr
 check=run(['docker','inspect',cid]);assert check.returncode!=0 and 'no such object' in check.stderr.lower()
 cleanup.append({'kind':'container','id':cid,'absent':True})
 for v in volumes:
  r=run(['docker','volume','inspect',v]);assert r.returncode!=0 and 'no such volume' in r.stderr.lower(),r
  cleanup.append({'kind':'volume','id':v,'absent':True})
assert owned,'No runtime container was observed; resource provenance is incomplete'
post=run(['docker','ps','-a','--filter',f'name=^/{name}$','--format','{{.ID}}']);assert post.returncode==0 and not post.stdout.strip()
sock=socket.socket();sock.bind(('127.0.0.1',port));sock.close()
result={'started':start,'completed':stamp(),'argv':argv,'pid':p.pid,'returncode':p.returncode,'reaped':p.poll() is not None,'timeout':timeout,'elapsed_seconds':elapsed,'owned_containers':{k:sorted(v) for k,v in owned.items()},'cleanup':cleanup,'monitor_errors':errors,'port_free_after':True,'product_sha256':hashlib.sha256((w/'packages/spine/notify/reassess.py').read_bytes()).hexdigest(),'test_sha256':hashlib.sha256((w/'packages/spine/tests/test_reassess_rides_order.py').read_bytes()).hexdigest(),'head':run(['git','-C',str(w),'rev-parse','HEAD']).stdout.strip()}
(folder/'result.json').write_text(json.dumps(result,indent=2)+'\n');(folder/'observations.json').write_text(json.dumps(observations,indent=2)+'\n')
print(json.dumps(result,indent=2));print(err)
