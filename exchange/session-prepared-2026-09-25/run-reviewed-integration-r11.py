*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,os,sys,json,threading,socket,time
from datetime import datetime,timezone
s=Path(__file__).parent;w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');target=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules')
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
# Root writes this only after reading both complete independent accounts and lease closure.
proof=json.loads((s/'integration-r11-independent-reviews-read.json').read_text())
assert proof['source']=='b7f67b8a6a5f91b23826306ae8e1ca43da71e095' and proof['ordinary_bounded_safe'] and proof['bypass_bounded_safe'] and proof['all_leases_released'] and proof['composition_bounded_safe']
import hashlib
for record in proof['reports']:
 assert hashlib.sha256(Path(record['path']).read_bytes()).hexdigest()==record['sha256']
head=(s/'local-integration-r11-head.txt').read_text().strip();assert git('rev-parse','HEAD')==head and not git('status','--porcelain')
assert os.environ.get('SPINE_SHARD_INDEX') is None,'do not run a partial oracle'
n=max(1,min(int(os.environ.get('SPINE_SHARDS') or min(6,(os.cpu_count() or 3)-2)),16));assert n==6,n
workers=[0,*range(1,n+1),7000];names=['spine-intake-test-pg'+(f'-{k}' if k else '') for k in workers]+['spine-scratch-pg'];ports=[5501+k for k in workers]
def docker(*args):return subprocess.run(['docker',*args],capture_output=True,text=True,timeout=30)
def inspect_all():
 p=docker('container','inspect',*names)
 if p.returncode:
  assert p.stderr.strip() and all('no such' in line.lower() for line in p.stderr.splitlines() if line.strip()),p.stderr
 return json.loads(p.stdout or '[]')
assert not inspect_all()
for port in ports:
 with socket.socket() as sock:sock.bind(('127.0.0.1',port))
for name in ['package.json','package-lock.json']:assert (w/'web'/name).read_bytes()==(target.parent/name).read_bytes()
link=w/'web/node_modules';assert not link.exists() and not link.is_symlink();assert target.is_dir()
context=docker('context','show');assert context.returncode==0
journal=s/'reviewed-local-integration-r11-resources.jsonl';assert not journal.exists()
observed={};errors=[];stop=threading.Event();lock=threading.Lock()
def append(obj):
 with lock:
  with journal.open('a') as f:f.write(json.dumps(obj)+'\n');f.flush();os.fsync(f.fileno())
append({'event':'reserved','time':datetime.now(timezone.utc).isoformat(),'source':head,'names':names,'ports':ports,'docker_context':context.stdout.strip(),'limits':'cooperative root reservation; exact-name external 350ms observations, no universal descendant/host-loss guarantee'})
def observe():
 for d in inspect_all():
  if d['Id'] not in observed:
   row={'event':'acquired','id':d['Id'],'name':d['Name'],'created':d['Created'],'volumes':[m['Name'] for m in d['Mounts'] if m['Type']=='volume']};observed[d['Id']]=row;append(row)
def monitor():
 while not stop.is_set():
  try:observe()
  except Exception as e:errors.append(repr(e));append({'event':'observer_error','error':repr(e)})
  stop.wait(.35)
link.symlink_to(target,target_is_directory=True);thread=threading.Thread(target=monitor);thread.start();result=None
print('Exact source',head,'; reserved legacy0, workers1-6/7000 and fixed spine-scratch-pg; all names absent/ports free; owned dependency link prepared.',flush=True)
try:
 result=subprocess.run([sys.executable,'evals/run_evals.py'],cwd=w,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',SPINE_TEST_WORKER='7000'))
finally:
 stop.set();thread.join();observe()
 closures=[]
 # Run completion precedes cleanup; never treat unknown resources as ours.
 if result is not None:
  for id,row in observed.items():
   p=docker('container','inspect',id)
   if p.returncode==0:
    d=json.loads(p.stdout)[0];assert d['Name']==row['name'] and d['Created']==row['created'];r=docker('rm','-f','-v',id);assert r.returncode==0,r.stderr
   else:assert 'no such' in p.stderr.lower(),p.stderr
   for typ,identity in [('container',id)]+[('volume',v) for v in row['volumes']]:
    chk=docker(typ,'inspect',identity);absent=chk.returncode!=0 and 'no such' in chk.stderr.lower();closures.append({'type':typ,'id':identity,'absent':absent,'stderr':chk.stderr});assert absent,(typ,identity,chk.stderr)
  assert not inspect_all()
 else:errors.append('outer invocation interrupted; descendants and owned resource cleanup not inferred')
 assert link.is_symlink() and link.resolve()==target;link.unlink()
 final={'source':head,'oracle_exit':None if result is None else result.returncode,'observed':list(observed.values()),'closures':closures,'errors':errors,'source_clean':not git('status','--porcelain'),'finished':datetime.now(timezone.utc).isoformat()}
 (s/'reviewed-local-integration-r11-closure.json').write_text(json.dumps(final,indent=2)+'\n');append({'event':'closed','oracle_exit':final['oracle_exit'],'observed_containers':len(observed),'observed_volumes':sum(len(v['volumes']) for v in observed.values()),'errors':errors})
 print('Removed owned dependency link; target retained. Observed fixtures',len(observed),'closure errors',len(errors),'source clean',final['source_clean'],flush=True)
if errors:raise SystemExit(2)
raise SystemExit(result.returncode)
