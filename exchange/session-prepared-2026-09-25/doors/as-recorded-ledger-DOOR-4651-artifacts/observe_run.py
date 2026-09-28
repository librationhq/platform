*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Codex checker4651: assigned-name observer, ordinary unittest result retained."""
import datetime, json, os, pathlib, socket, subprocess, time, traceback
W=pathlib.Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
E=pathlib.Path(__file__).parent
HEAD='7ef5c855734d926c152624986eb66adfa2ca677c'
NAME='spine-intake-test-pg-4651'; PORT=10152
owned={}; child=None; result={}; started=time.monotonic()
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def persist(): (E/'ordinary-result.json').write_text(json.dumps(result,indent=2)+'\n')
def journal(record):
 with (E/'resource-journal.jsonl').open('a') as f:
  f.write(json.dumps({'at':now(),**record})+'\n');f.flush();os.fsync(f.fileno())
def docker(*args):
 p=subprocess.run(['docker',*args],capture_output=True,text=True,timeout=30)
 journal({'argv':['docker',*args],'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
 return p
# Targeted formatting avoids retaining container environment/secrets.
def inspect(ident):
 p=docker('inspect','--format','{{json .Id}} {{json .Created}} {{json .Name}} {{json .Mounts}}',ident)
 if p.returncode:
  if 'no such object' in p.stderr.lower() or 'no such container' in p.stderr.lower():return None
  raise RuntimeError(p.stderr)
 decoder=json.JSONDecoder();values=[];s=p.stdout.strip()
 while s:
  value,end=decoder.raw_decode(s);values.append(value);s=s[end:].lstrip()
 return {'id':values[0],'created':values[1],'name':values[2],'volumes':[x['Name'] for x in values[3] if x['Type']=='volume']}
def capture():
 obj=inspect(NAME)
 if obj:
  if obj['id'] not in owned:
   owned[obj['id']]=obj;journal({'acquired':obj})
   (E/'owned.json').write_text(json.dumps(list(owned.values()),indent=2)+'\n')
 return obj
def freeport():
 with socket.socket() as s:s.bind(('127.0.0.1',PORT))
def git(*args):return subprocess.check_output(['git','-C',str(W),*args],text=True).strip()
try:
 assert git('rev-parse','HEAD')==HEAD
 assert not git('status','--porcelain')
 assert inspect(NAME) is None,'assigned name occupied; no cleanup permitted'
 freeport()
 assert docker('image','inspect','--format','{{.Id}}','pgvector/pgvector:pg18').returncode==0
 argv=['python3','-m','unittest','-v',*[f'packages.spine.tests.{name}' for name in ('test_ledger_as_recorded','test_console_ledger','test_console_route_guard','test_tenancy_guard','test_suite_integrity','test_session')]]
 env=os.environ.copy();env.update(SPINE_TEST_WORKER='4651',PYTHONDONTWRITEBYTECODE='1')
 result.update(head=HEAD,started=now(),argv=argv,cwd=str(W),environment={k:env.get(k) for k in ('SPINE_TEST_WORKER','SPINE_WORKER','PYTHONDONTWRITEBYTECODE','DOCKER_HOST','DOCKER_CONTEXT')},initial_name_absent=True,initial_port_free=PORT)
 persist()
 with (E/'ordinary-full.log').open('w') as f:
  child=subprocess.Popen(argv,cwd=W,env=env,stdout=f,stderr=subprocess.STDOUT)
  result['child_pid']=child.pid;persist()
  while child.poll() is None:capture();time.sleep(.2)
  result['child_exit']=child.wait();result['elapsed_seconds']=time.monotonic()-started
except BaseException:
 result['observer_error']=traceback.format_exc()
finally:
 try:
  if child is not None and child.poll() is None:
   result['closure_incomplete']='ordinary child still alive; resources not removed'
  else:
   obj=inspect(NAME)
   if obj:
    assert obj['id'] in owned and obj==owned[obj['id']],'unknown current identity; no removal'
    p=docker('rm','-f','-v',obj['id']);assert p.returncode==0
   checks=[]
   assert inspect(NAME) is None
   for ident,obj in owned.items():
    assert inspect(ident) is None;checks.append({'kind':'container','id':ident,'absent':True})
    for vol in obj['volumes']:
     p=docker('volume','inspect',vol)
     assert p.returncode and 'no such volume' in p.stderr.lower(),p.stdout+p.stderr
     checks.append({'kind':'volume','id':vol,'absent':True})
   freeport()
   result.update(owned=list(owned.values()),closure=checks,final_name_absent=True,final_port_free=PORT,final_head=git('rev-parse','HEAD'),final_status=git('status','--porcelain'),completed=now())
 except BaseException:result['closure_error']=traceback.format_exc()
 persist()
print(json.dumps(result,indent=2))
raise SystemExit(0 if result.get('child_exit')==0 and 'observer_error' not in result and 'closure_error' not in result and 'closure_incomplete' not in result else 1)
