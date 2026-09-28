*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Independent checker4651, exact worker82 lease. No product source writes."""
import datetime, hashlib, json, os, pathlib, signal, socket, subprocess, time
D=pathlib.Path(__file__).resolve().parent
W=pathlib.Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
NAME='spine-intake-test-pg-82';PORT=5583
HEAD='a074ff4954224bd325c1e7c9dd2ed7b0bfefdb01'
FORMAT='{{json .Id}}\n{{json .Created}}\n{{json .Name}}\n{{json .Mounts}}\n{{json .State.Status}}'
owned={};calls=[]
def save(name,obj): (D/name).write_text(json.dumps(obj,indent=2)+'\n')
def call(argv):
 r=subprocess.run(argv,capture_output=True,text=True,timeout=5)
 x={'argv':argv,'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
 calls.append(x);save('docker-calls.json',calls);return x
def inspect(ref):
 x=call(['docker','inspect','--type','container','--format',FORMAT,ref])
 if x['returncode']:
  if 'No such' not in x['stderr']: raise RuntimeError(x)
  return None
 a=[json.loads(v) for v in x['stdout'].splitlines()]
 return dict(id=a[0],created=a[1],name=a[2],mounts=a[3],state=a[4])
def free():
 with socket.socket() as s:
  try:s.bind(('127.0.0.1',PORT));return True
  except OSError:return False
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=W,text=True).strip()==HEAD
assert subprocess.check_output(['git','diff','--name-only',HEAD,'--'],cwd=W,text=True)==''
assert inspect(NAME) is None,'leased name already occupied'
assert free(),'leased port occupied'
img=call(['docker','image','inspect','--format','{{.Id}}','pgvector/pgvector:pg18'])
assert img['returncode']==0 and img['stdout'].startswith('sha256:'),'local image required; no pull permitted'
selectors=['packages.spine.tests.test_reassess_rides_order',
 'packages.spine.tests.test_reassess',
 'packages.spine.tests.test_writer_order.WriterOrder.test_reassessment_cannot_replace_a_newer_baseline_approval']
argv=['python3','-B','-m','unittest','-v',*selectors]
env=os.environ.copy();env['SPINE_TEST_WORKER']='82';env['PYTHONDONTWRITEBYTECODE']='1'
start=time.monotonic();result={'head':HEAD,'argv':argv,'cwd':str(W),'started':datetime.datetime.now(datetime.timezone.utc).isoformat(),'environment':{k:env.get(k) for k in ['SPINE_TEST_WORKER','SPINE_WORKER','PYTHONDONTWRITEBYTECODE']},'image':img['stdout'].strip(),'preflight_name_absent':True,'preflight_port_free':True,'timeout_seconds':600}
save('run.json',result)
p=None
try:
 with (D/'stdout.txt').open('w') as out,(D/'stderr.txt').open('w') as err:
  p=subprocess.Popen(argv,cwd=W,env=env,stdout=out,stderr=err,start_new_session=True)
  result['pid']=p.pid;save('run.json',result)
  while p.poll() is None:
   obj=inspect(NAME)
   if obj:
    assert obj['name']=='/'+NAME
    if obj['id'] not in owned:
     owned[obj['id']]=obj;save('owned-identities.json',owned)
   if time.monotonic()-start>600:raise TimeoutError('test child exceeded 600 seconds')
   time.sleep(.25)
  result['returncode']=p.wait();result['direct_child_reaped']=True
except BaseException as exc:
 result['failure']=repr(exc)
 if p is not None and p.poll() is None:
  os.killpg(p.pid,signal.SIGTERM)
  try:p.wait(timeout=5)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=5)
  result['direct_child_reaped']=True;result['returncode']=p.returncode
finally:
 result['wall_seconds']=time.monotonic()-start
 result['completed']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 obj=inspect(NAME)
 if obj and obj['id'] not in owned:
  owned[obj['id']]=obj;save('owned-identities.json',owned)
 save('before-cleanup.json',{'owned':owned,'current_leased_name':obj})
 closure=[]
 for ident,prior in owned.items():
  now=inspect(ident)
  if now:
   assert now['created']==prior['created'] and now['name']=='/'+NAME,'identity mismatch, no cleanup'
   r=call(['docker','rm','-f','-v',ident]);assert r['returncode']==0,r
  assert inspect(ident) is None
  closure.append({'container':ident,'created':prior['created'],'absent':True})
  for m in prior['mounts']:
   if m.get('Type')=='volume':
    x=call(['docker','volume','inspect',m['Name']])
    absent=x['returncode']!=0 and 'No such volume' in x['stderr']
    assert absent, 'owned volume remains or absence uncertain; no broad cleanup'
    closure.append({'volume':m['Name'],'absent':True})
 result['closure']=closure;result['leased_name_absent']=inspect(NAME) is None;result['port_free_after']=free()
 result['head_after']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=W,text=True).strip()
 result['tracked_diff_after']=subprocess.check_output(['git','diff','--name-only',HEAD,'--'],cwd=W,text=True)
 save('run.json',result)
print(json.dumps(result,indent=2))
if result.get('returncode')!=0 or 'failure' in result:raise SystemExit(1)
