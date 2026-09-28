*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Own synchronous fixture resource bookkeeping; semantic unittest source unchanged."""
import datetime,hashlib,importlib.util,json,os,re,socket,subprocess,sys,time,unittest
from pathlib import Path
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
A=Path(__file__).parent;HEAD='2e140b58cd1e5432bf1260c780740799262f2356'
NAME='spine-intake-test-pg-4645';PORT=10146;phase=sys.argv[1]
assert phase in ('red','final','boundary')
os.environ['SPINE_TEST_WORKER']='4645';os.environ['PYTHONDONTWRITEBYTECODE']='1'
sys.path.insert(0,str(W))
owned=[];current=None;commands=[]
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save():
 (A/(phase+'-ownership.json')).write_text(json.dumps({'owned':owned,'current':current,'commands':commands},indent=2)+'\n')
def call(args,stdin=None,timeout=30):
 start=time.monotonic();r=subprocess.run(args,input=stdin,capture_output=True,timeout=timeout)
 commands.append({'argv':list(args),'exit':r.returncode,'seconds':time.monotonic()-start,
                  'stdin_sha256':hashlib.sha256(stdin).hexdigest() if stdin else None,
                  'stdout':r.stdout.decode(errors='replace'),'stderr':r.stderr.decode(errors='replace')});save();return r
def docker(*args):return call(['docker','--context','desktop-linux',*args])
def inspect(ident):
 r=docker('inspect',ident)
 if r.returncode:
  assert 'no such object' in r.stderr.decode().lower() or 'no such container' in r.stderr.decode().lower(),r.stderr
  return None
 data=json.loads(r.stdout);assert len(data)==1;return data[0]
def portfree():
 with socket.socket() as s:s.bind(('127.0.0.1',PORT))
def same(obj,record):return obj and obj['Id']==record['id'] and obj['Created']==record['created'] and obj['Name']=='/'+NAME
def close_owned():
 global current
 if current is None:
  assert inspect(NAME) is None,'unexpected unowned name occupied';return subprocess.CompletedProcess(['owned-noop'],0,b'',b'')
 live=inspect(current['id']);assert same(live,current),'ownership changed'
 assert same(inspect(NAME),current),'name changed'
 assert sorted(m['Name'] for m in live['Mounts'] if m['Type']=='volume')==sorted(current['volumes'])
 r=docker('rm','-f','-v',current['id']);assert r.returncode==0,r.stderr
 assert inspect(current['id']) is None
 checks=[{'kind':'container','id':current['id'],'absent':True}]
 for vol in current['volumes']:
  q=docker('volume','inspect',vol);assert q.returncode and 'no such volume' in q.stderr.decode().lower(),q.stderr
  checks.append({'kind':'volume','id':vol,'absent':True})
 current.update(closure=checks,closed_at=now());current=None;save();return r
def git(*args):return subprocess.check_output(['git','-C',str(W),*args]).decode().strip()
assert git('rev-parse','HEAD')==HEAD and not git('status','--porcelain')
assert inspect(NAME) is None;portfree()
im=docker('image','inspect','pgvector/pgvector:pg18');assert im.returncode==0,'local image required; never pull'
image=json.loads(im.stdout)[0]['Id'];assert re.fullmatch('sha256:[0-9a-f]{64}',image)
(A/(phase+'-image.json')).write_bytes(im.stdout)
from packages.spine.tests import db_util
assert db_util.CONTAINER==NAME and db_util.PORT==PORT and db_util.WORKER==4645
def guarded_run(*args,stdin=None,timeout=120):
 global current
 assert args[0]=='docker',args
 if args[1]=='rm':
  assert tuple(args[1:])==('rm','-f','-v',NAME),args
  return close_owned()
 if args[1]=='run':
  assert current is None and inspect(NAME) is None
  assert args[args.index('--name')+1]==NAME and args[args.index('-p')+1]==str(PORT)+':5432'
  argv=list(args[1:]);argv.insert(1,'--pull=never');argv[argv.index(db_util.IMAGE)]=image
  r=call(['docker','--context','desktop-linux',*argv],stdin=stdin,timeout=min(timeout,60))
  assert r.returncode==0,r.stderr
  cid=r.stdout.decode().strip();assert re.fullmatch('[0-9a-f]{64}',cid)
  obj=inspect(cid);assert obj['Id']==cid and obj['Name']=='/'+NAME and obj['Image']==image
  current={'id':cid,'created':obj['Created'],'name':NAME,'image':image,'volumes':[m['Name'] for m in obj['Mounts'] if m['Type']=='volume'],'captured_at':now()}
  owned.append(current);save();return r
 assert args[1]=='exec' and current is not None and NAME in args,args
 argv=list(args[1:]);argv[argv.index(NAME)]=current['id']
 return call(['docker','--context','desktop-linux',*argv],stdin=stdin,timeout=min(timeout,120))
db_util._run=guarded_run
from packages.spine.tests import test_delivery_receipt_matrix as matrix
if phase=='red':
 oldref='fab50cd56a2703dc4ed8c9f3385b619ea7f86d73'
 raw=subprocess.check_output(['git','-C',str(W),'show',oldref+':packages/spine/notify/send.py'])
 oldpath=A/'isolated-fab50-send.py'
 if oldpath.exists():assert oldpath.read_bytes()==raw
 else:oldpath.write_bytes(raw)
 spec=importlib.util.spec_from_file_location('packages.spine.notify.send_door4645_old',oldpath)
 old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
 matrix.send=old
 names=['test_retry_recovers_only_same_notice_recipient_queued_sibling','test_concurrent_recovery_cancels_once_without_second_primary_seal','test_retry_uses_current_queued_sibling_without_inventing_a_time_cutoff']
 suite=unittest.TestSuite(matrix.DeliveryReceiptMatrix(n) for n in names)
 binding={'old_ref':oldref,'old_send_sha256':hashlib.sha256(raw).hexdigest(),'test_source':HEAD,'replacement':'only matrix.send module binding; no disk source edit'}
elif phase=='final':
 names=['packages.spine.tests.test_delivery_receipt_matrix','packages.spine.tests.test_send_worker','packages.spine.tests.test_cascade_cancel','packages.spine.tests.test_notice_page','packages.spine.tests.test_suite_integrity','packages.spine.tests.test_tenancy_guard.CensusDetectionTest']
 suite=unittest.defaultTestLoader.loadTestsFromNames(names);binding={'all_production_and_tests':HEAD}
else:
 spec=importlib.util.spec_from_file_location('door4645_boundary',A/'boundary.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 names=['Boundary.test_cancellation_transaction_refusal_then_current_state_retry']
 suite=unittest.TestSuite([mod.Boundary('test_cancellation_transaction_refusal_then_current_state_retry')]);binding={'production':HEAD,'independent_boundary':str(A/'boundary.py')}
result={'phase':phase,'source':HEAD,'binding':binding,'test_names':names,'env':{'SPINE_TEST_WORKER':'4645','PYTHONDONTWRITEBYTECODE':'1'},'image_id':image,'preflight_name_absent':True,'preflight_port_free':PORT,'started':now()}
start=time.monotonic()
try:
 run=unittest.TextTestRunner(verbosity=2).run(suite)
 result.update(tests=run.testsRun,failures=len(run.failures),errors=len(run.errors),success=run.wasSuccessful(),test_seconds=time.monotonic()-start)
finally:
 close_owned();assert inspect(NAME) is None;portfree()
 result.update(completed=now(),owned_count=len(owned),closed_count=sum('closed_at' in o for o in owned),final_name_absent=True,final_port_free=PORT,head=git('rev-parse','HEAD'),status=git('status','--porcelain'))
 assert not result['status'] and result['head']==HEAD
 (A/(phase+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
 print('DOOR_RESULT '+json.dumps(result,sort_keys=True),flush=True)
sys.exit(0 if result['success'] else 1)
