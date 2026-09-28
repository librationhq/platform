*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import os,sys,json,subprocess,threading,time,socket,hashlib
from pathlib import Path
from datetime import datetime,timezone
sys.dont_write_bytecode=True
w=Path('~/.codex/worktrees/records-part14/Libration AI Platform'); out=Path(__file__).parent
head='f72717b4c8a455beaee9dde87a918c98c0165fab';base='ac26388c7d8173a6d0942dbbfb351a58ace913b3'
name='spine-intake-test-pg-4645';port=10146; env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',SPINE_TEST_WORKER='4645')
commands=[];guard=threading.Lock()
def run(argv,cwd=w,log=None,timeout=60):
 started=datetime.now(timezone.utc).isoformat()
 if log:
  with (out/log).open('w') as f:r=subprocess.run(argv,cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT,text=True,timeout=timeout)
  rec={'argv':argv,'cwd':str(cwd),'exit':r.returncode,'log':log,'started':started,'finished':datetime.now(timezone.utc).isoformat()}
 else:
  r=subprocess.run(argv,cwd=cwd,env=env,capture_output=True,text=True,timeout=timeout)
  rec={'argv':argv,'cwd':str(cwd),'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr,'started':started,'finished':datetime.now(timezone.utc).isoformat()}
 with guard:
  commands.append(rec);(out/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
 return r
def docker(*args):return run(['docker',*args])
def git(*args):return run(['git','-C',str(w),*args])
assert git('rev-parse','HEAD').stdout.strip()==head
assert git('status','--porcelain').stdout==''
assert git('rev-parse','codex/accessibility-matrix').stdout.strip()=='7eb613638f5528fc7c4924041c3501348a40de1d'
assert docker('info','--format','{{.ServerVersion}}').returncode==0
assert docker('image','inspect','pgvector/pgvector:pg18','--format','{{.Id}}').returncode==0
r=docker('container','inspect',name);assert r.returncode and 'No such container' in r.stderr,r.stderr
with socket.socket() as sock:sock.bind(('127.0.0.1',port))
(out/'preflight.json').write_text(json.dumps({'worker':4645,'name':name,'port':port,'name_absent':True,'port_bind_free':True,'at':datetime.now(timezone.utc).isoformat()})+'\n')
records={};errors=[];done=threading.Event()
def observe():
 r=docker('container','inspect',name)
 if r.returncode==0:
  d=json.loads(r.stdout)[0];records[d['Id']]={'id':d['Id'],'name':d['Name'],'created':d['Created'],'volumes':[m['Name'] for m in d['Mounts'] if m['Type']=='volume']}
 elif 'No such container' not in r.stderr:errors.append(r.stderr)
def monitor():
 while not done.is_set():
  try:observe()
  except Exception as e:errors.append(repr(e))
  done.wait(.25)
thread=threading.Thread(target=monitor);thread.start();r=None
try:r=run([sys.executable,'-m','unittest','-v','packages.spine.tests.test_notice_page'],log='routes.log',timeout=1200)
finally:
 done.set();thread.join();observe();closures=[]
 for ident,rec in records.items():
  chk=docker('container','inspect',ident)
  if chk.returncode==0:
   assert json.loads(chk.stdout)[0]['Name']=='/'+name
   rm=docker('rm','-f','-v',ident);assert rm.returncode==0,rm.stderr
  else:assert 'No such container' in chk.stderr,chk.stderr
  for typ,item in [('container',ident)]+[('volume',v) for v in rec['volumes']]:
   chk=docker(typ,'inspect',item);assert chk.returncode and 'no such' in chk.stderr.lower(),chk.stderr
   closures.append({'type':typ,'id':item,'absent':True,'stderr':chk.stderr})
 chk=docker('container','inspect',name);assert chk.returncode and 'No such container' in chk.stderr
 with socket.socket() as sock:sock.bind(('127.0.0.1',port))
 (out/'resources.json').write_text(json.dumps({'worker':4645,'port':port,'observed':list(records.values()),'closures':closures,'observer_errors':errors,'post_name_absent':True,'post_port_free':True,'limits':'250ms name polling, no complete process-tree claim'},indent=2)+'\n')
assert r is not None and r.returncode==0
assert len(records)==2 and not errors,(records,errors)
print('Routes pass; two acquired containers plus their volumes verified absent; port free.',flush=True)
r=run([sys.executable,'-m','unittest','-v','packages.spine.tests.test_console_lexicon','packages.spine.tests.test_console_design','packages.spine.tests.test_console_panel_sentences'],log='static.log',timeout=600);assert r.returncode==0
print('Static pass.',flush=True)
target=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules');link=w/'web/node_modules';assert target.is_dir();assert not link.exists() and not link.is_symlink()
matched={}
for n in ['package.json','package-lock.json']:
 a=(w/'web'/n).read_bytes();b=(target.parent/n).read_bytes();assert a==b; matched[n]=hashlib.sha256(a).hexdigest()
(out/'dependencies.json').write_text(json.dumps({'target':str(target),'matched_sha256':matched},indent=2)+'\n')
link.symlink_to(target,target_is_directory=True)
try:
 r=run(['npm','test'],cwd=w/'web',log='web.log',timeout=600);assert r.returncode==0
finally:
 assert link.is_symlink() and link.resolve()==target;link.unlink();assert not link.is_symlink() and target.is_dir()
print('Web pass; owned dependency symlink removed; original target retained.',flush=True)
r=run([sys.executable,'evals/check_landing.py','--base',base,'--head',head],log='all-five.log',timeout=300);assert r.returncode==0
assert git('status','--porcelain').stdout==''
assert git('rev-parse','HEAD').stdout.strip()==head
assert git('rev-parse','codex/accessibility-matrix').stdout.strip()=='7eb613638f5528fc7c4924041c3501348a40de1d'
print('All-five pass; exact head and clean W3 verified; matrix branch preserved.',flush=True)
