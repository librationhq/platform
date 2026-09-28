*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,os,sys,json,time,threading,socket
from datetime import datetime,timezone
s=Path(__file__).parent;w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');target=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules')
name='spine-intake-test-pg-7002';port=12503;env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',SPINE_TEST_WORKER='7002')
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
print('Reserved root worker7002 / port12503; name and port initially absent/free.',flush=True)
thread=threading.Thread(target=monitor);thread.start();started=datetime.now(timezone.utc).isoformat();result=None
try:
 with (s/'server-document-language-route-tests.log').open('w') as f:
  result=subprocess.run([sys.executable,'-m','unittest','-v','packages.spine.tests.test_notice_page'],cwd=w,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=1200)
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
 (s/'server-document-language-resources.json').write_text(json.dumps({'started':started,'finished':datetime.now(timezone.utc).isoformat(),'worker':7002,'port':port,'observed':list(records.values()),'closures':closures,'observer_errors':errors,'route_returncode':None if result is None else result.returncode,'boundary':'external name observer, 350ms intervals; two expected fixture starts; no complete process-tree claim'},indent=2)+'\n')
assert result is not None and result.returncode==0,result
assert len(records)==2 and not errors,(len(records),errors)
print('Affected route module passed; both observed fixture containers and their volumes verified absent.',flush=True)
for n in ['package.json','package-lock.json']:assert (w/'web'/n).read_bytes()==(target.parent/n).read_bytes()
link=w/'web/node_modules';assert not link.exists() and not link.is_symlink();link.symlink_to(target,target_is_directory=True)
try:
 commands=[('static',[sys.executable,'-m','unittest','-v','packages.spine.tests.test_console_lexicon','packages.spine.tests.test_console_design','packages.spine.tests.test_console_panel_sentences'],w),('web',['npm','test'],w/'web')]
 for label,argv,cwd in commands:
  with (s/('server-document-language-'+label+'.log')).open('w') as f:r=subprocess.run(argv,cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=600)
  print(label+' exit '+str(r.returncode),flush=True)
  if r.returncode:sys.exit(r.returncode)
finally:
 assert link.is_symlink() and link.resolve()==target;link.unlink();print('Removed owned temporary dependency link; target retained.',flush=True)
