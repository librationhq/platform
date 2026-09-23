import hashlib,importlib.abc,importlib.util,json,os,socket,subprocess,sys,unittest
from pathlib import Path
H=Path(__file__).resolve().parent;P=H.parent;ROOT=P.parents[2]
sys.dont_write_bytecode=True;sys.path.insert(0,str(ROOT))
os.environ['SPINE_TEST_WORKER']='4302';os.environ['PYTHONDONTWRITEBYTECODE']='1'
m=json.loads((P/'source-manifest.json').read_text());sources={}
for n,x in m['files'].items():
 path=H/'candidate'/n;assert hashlib.sha256(path.read_bytes()).hexdigest()==x['candidate_sha256'],n;sources[n]=path
class Overlay(importlib.abc.MetaPathFinder):
 def find_spec(self,fullname,path=None,target=None):
  source=sources.get(fullname.replace('.','/')+'.py')
  return importlib.util.spec_from_file_location(fullname,source) if source else None
sys.meta_path.insert(0,Overlay())
from packages.spine.tests import db_util
migrations={}
for n,d in m['migration_bootstrap'].items():
 path=ROOT/n;assert hashlib.sha256(path.read_bytes()).hexdigest()==d,n;migrations[path.name]=path
for n,path in sources.items():
 if n.endswith('.sql'):migrations[path.name]=path
db_util.MIGRATIONS=[migrations[n] for n in sorted(migrations)]
name=db_util.CONTAINER;label='state-independent-review-one-20260915-4302'
assert db_util.PORT==9803
names=lambda:subprocess.run(['docker','ps','-a','--format','{{.Names}}'],check=True,capture_output=True,text=True).stdout.splitlines()
assert name not in names(),'Assigned worker is occupied'
with socket.socket() as sock:sock.bind(('127.0.0.1',9803))
image=subprocess.run(['docker','image','inspect',db_util.IMAGE,'--format','{{.Id}}'],check=True,capture_output=True,text=True).stdout.strip()
assert image=='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
def remove():
 r=subprocess.run(['docker','inspect','--format','{{index .Config.Labels "libration.candidate"}}',name],capture_output=True,text=True)
 if r.returncode:return
 assert r.stdout.strip()==label,'Cleanup refused: wrong ownership label'
 subprocess.run(['docker','rm','-f','-v',name],check=True,capture_output=True)
original=db_util._run
def bounded(*cmd,**kw):
 if cmd[:4]==('docker','rm','-f','-v'):
  assert cmd[4]==name;remove();return subprocess.CompletedProcess(cmd,0,b'',b'')
 if cmd[:3]==('docker','run','-d'):
  cmd=list(cmd);cmd[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label','libration.candidate='+label]
  cmd[cmd.index('-p')+1]='127.0.0.1:9803:5432'
 return original(*cmd,**kw)
db_util._run=bounded
import probes
from packages.spine.tests import test_assignment,test_workorder,test_verification
suite=unittest.TestLoader().loadTestsFromTestCase(probes.ActualStateReview)
for cls,method in [(test_assignment.AssignmentSchema,'test_the_ACK_ADVANCES_THE_CARDS_RESOLVE_AXIS_clocked_and_sealed'),(test_workorder.WorkOrderTest,'test_THEIR_close_BEFORE_the_ack_is_WALKED_by_the_ack'),(test_verification.Attestation,'test_a_card_at_WORK_DONE_reaches_VERIFIED_RESOLVED_by_attestation')]:suite.addTest(cls(method))
active=[False];last=[None];events=[];ids=[];start_db,stop_db=db_util.start_db,db_util.stop_db
def stop():stop_db();active[0]=False;events.append('stop')
def start():
 if active[0]:
  for attr in ('conn','rival'):
   c=getattr(last[0],attr,None)
   if c is not None:assert c.closed,(last[0].__name__,attr)
  stop()
 start_db();active[0]=True;events.append('start')
db_util.start_db=start;db_util.stop_db=stop
class Result(unittest.TextTestResult):
 def startTest(self,test):last[0]=type(test);ids.append(test.id());super().startTest(test)
try:
 print(f'Python {sys.version}; independent worker4302 on127.0.0.1:9803; image={image}',flush=True)
 result=unittest.TextTestRunner(verbosity=2,resultclass=Result).run(suite)
finally:
 if active[0]:stop()
 remove();assert name not in names();print('Owned worker4302 absent after label-checked cleanup.',flush=True)
(H/'result.json').write_text(json.dumps({'executed':len(ids),'unique':len(set(ids)),'ids':ids,'fixture_events':events,'image':image,'successful':result.wasSuccessful()},indent=2)+'\n')
raise SystemExit(0 if result.wasSuccessful() else 1)
