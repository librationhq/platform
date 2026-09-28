*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,os,sys,json,time,threading,socket
from datetime import datetime,timezone
s=Path(__file__).parent;w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');target=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules')
name='spine-intake-test-pg-7003';port=12504;env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',SPINE_TEST_WORKER='7003')
records={};stop=threading.Event();errors=[]
def docker(*args):return subprocess.run(['docker',*args],capture_output=True,text=True,timeout=30)
def observe():
 r=docker('container','inspect',name)
 if r.returncode==0:
  d=json.loads(r.stdout)[0];records[d['Id']]={'id':d['Id'],'name':d['Name'],'created':d['Created'],'volumes':[m['Name'] for m in d['Mounts'] if m['Type']=='volume']}
 elif 'No such container' not in r.stderr:errors.append(r.stderr)
def monitor():
 while not stop.is_set():
  try:observe()
  except Exception as e:errors.append(repr(e))
  stop.wait(.35)
r=docker('container','inspect',name);assert r.returncode and 'No such container' in r.stderr,(r.returncode,r.stderr)
with socket.socket() as sock:sock.bind(('127.0.0.1',port))
print('Reserved root worker7003 / port12504; name and port initially absent/free.',flush=True)
thread=threading.Thread(target=monitor);thread.start();started=datetime.now(timezone.utc).isoformat();result=None
try:
 with (s/'doors/store-writer-order-parent-green.log').open('w') as f:
  result=subprocess.run([sys.executable,'-m','unittest','-v','packages.spine.tests.test_writer_order','packages.spine.tests.test_lifecycle','packages.spine.tests.test_notify_compose','packages.spine.tests.test_reassess','packages.spine.tests.test_suite_integrity'],cwd=w,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=1200)
finally:
 stop.set();thread.join();observe()
 closures=[]
 for id,rec in records.items():
  r=docker('container','inspect',id)
  if r.returncode==0:
   assert json.loads(r.stdout)[0]['Name']=='/'+name
   rm=docker('rm','-f','-v',id);assert rm.returncode==0,rm.stderr
  else:assert 'No such container' in r.stderr,r.stderr
  for typ,identity in [('container',id)]+[('volume',v) for v in rec['volumes']]:
   chk=docker(typ,'inspect',identity);assert chk.returncode and ('No such' in chk.stderr or 'no such' in chk.stderr),(typ,identity,chk.stderr)
   closures.append({'type':typ,'identity':identity,'absent':True,'stderr':chk.stderr})
 (s/'doors/store-writer-order-parent-green-resources.json').write_text(json.dumps({'started':started,'finished':datetime.now(timezone.utc).isoformat(),'worker':7003,'port':port,'observed':list(records.values()),'closures':closures,'observer_errors':errors,'route_returncode':None if result is None else result.returncode,'boundary':'external name observer, 350ms intervals; four expected fixture starts; no complete process-tree claim'},indent=2)+'\n')
assert result is not None and result.returncode==0,result
assert len(records)==4 and not errors,(len(records),errors)
print('Independent candidate checks passed; four observed owned fixtures and volumes verified absent.',flush=True)
