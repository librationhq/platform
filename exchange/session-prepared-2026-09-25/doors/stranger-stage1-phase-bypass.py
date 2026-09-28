"""Independent fictional phase fixtures; never execute a platform story or verifier."""
from pathlib import Path
import sys,subprocess,json,copy,unittest,base64,argparse,types
sys.dont_write_bytecode=True
p=argparse.ArgumentParser();p.add_argument('--repo',required=True);p.add_argument('--head',required=True);p.add_argument('--output',required=True);args=p.parse_args()
w=Path(args.repo);o=Path(args.output);o.mkdir(exist_ok=False)
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
assert git('rev-parse','HEAD')==args.head and not git('status','--porcelain')
sys.path.insert(0,str(w))
from tools import stranger
from packages.spine.tests import stranger_capture as capmod
class Cursor:
 def __enter__(self):return self
 def __exit__(self,*args):pass
 def execute(self,*args):pass
 def fetchone(self):return (1,bytes(32))
conn=types.SimpleNamespace(cursor=Cursor)
def fill_story(case,cap,root):
 story=case.id();n=capmod.STORIES.index(story);ca=root/'public-ca.txt';shim=root/'ess-shim'
 for label in ('primary','secondary'):
  body=(json.dumps({'events':[{'seq':1,'row_hash':base64.b64encode(bytes(32)).decode()}],'fictional_story':n,'label':label},indent=2)+'\n').encode()
  before=capmod.before_response(case,'fictional-tenant')
  capmod.response(case,label,types.SimpleNamespace(content=body,status_code=200),ca,before)
 for label,(original,code,pinned,mode) in capmod.CONTROLS[story].items():
  body=cap.store.read_blob(cap.responses[story,original]['body'])
  if label!='primary':body=json.dumps(json.loads(body)).encode()
  path=root/f'input-{n}-{label}';path.write_bytes(body)
  argv=[sys.executable,str(cap.verifier),str(path),'--ca',str(ca)]
  if mode=='ESS-emulation':argv+=['--openssl',str(shim),'--explain']
  if pinned:argv+=['--head','1:'+bytes(32).hex()]
  capmod.before_invocation(case,label,argv)
  capmod.invocation(case,label,subprocess.CompletedProcess(argv,code,'GREEN: head pinned and reached' if code==0 else 'RED [canonical]: fictional',''))
class NamedCase(unittest.TestCase):
 def id(self):return self.label
 def test_capture(self):
  if self.label in capmod.STORIES:fill_story(self,self.cap,self.fixture_root)
  with self.subTest(fictional='ordinary_success'):self.assertEqual(1,1)
def altered(events,mode):
 events=copy.deepcopy(events)
 if mode=='run_stop_before_tests':
  e=next(e for e in events if e['kind']=='stopTestRun');events.remove(e);i=next(i for i,e in enumerate(events) if e['kind']=='startTestRun');events.insert(i+1,e)
 elif mode=='success_before_start':
  e=next(e for e in events if e['kind']=='addSuccess');events.remove(e);i=next(i for i,e in enumerate(events) if e['kind']=='startTest');events.insert(i,e)
 elif mode in ('capture_before_run','capture_wrong_active_story'):
  moved=[e for e in events if e['kind'] in ('original-response','cli-start','original-cli') and e['data']['story']==capmod.STORIES[0]]
  events=[e for e in events if e not in moved]
  i=next(i for i,e in enumerate(events) if (e['kind']=='startTestRun' if mode=='capture_before_run' else e['kind']=='startTest' and e['data']['test_id']==capmod.STORIES[1]))
  if mode=='capture_wrong_active_story':i+=1
  events[i:i]=moved
 elif mode=='unknown_event':events.append({'kind':'unknown-success-shaped-evidence','data':{'complete':True}})
 elif mode=='missing_success':events.remove(next(e for e in events if e['kind']=='addSuccess'))
 return events
rows=[]
for mode in ['ordinary','run_stop_before_tests','success_before_start','capture_before_run','capture_wrong_active_story','summary_count','summary_success','summary_callbacks','unknown_event','missing_success']:
 root=o/mode;root.mkdir();output=root/'child';output.mkdir()
 (root/'public-ca.txt').write_bytes(b'fictional public CA, not cryptographic trust')
 (root/'ess-shim').write_text('fictional emulation bytes')
 store=capmod.Store(output/'capture','phase-run')
 cap=capmod.Capture(store,stranger.check_source(),w/'verifier/verify_libration_export.py',sys.executable)
 cases=[]
 for label in capmod.REQUIRED:
  case=NamedCase('test_capture');case.label=label;case.cap=cap;case.fixture_root=root;case.conn=conn;cases.append(case)
 with capmod.activated(cap):report=stranger.run_suite(unittest.TestSuite(cases),list(capmod.REQUIRED),store)
 assert report['tests_complete']
 report['exports']=cap.complete_exports(lambda argv,**kw:subprocess.CompletedProcess(argv,0,'GREEN: head pinned and reached',''))
 report.update(evidence_complete=True,files=store.audit())
 events=altered(store.events,mode)
 for name in [n for n in report['files'] if n.startswith('event-')]:
  (store.root/name).unlink();del report['files'][name]
 for i,event in enumerate(events):
  event.update(sequence=i,stage=capmod.STAGE,run_id='phase-run');name=f'event-{i:05d}.json';body=capmod.encoded(event)
  (store.root/name).write_bytes(body);report['files'][name]=capmod.digest(body)
 if mode=='summary_count':report['ordinary_tests_run']=0
 elif mode=='summary_success':report['ordinary_was_successful']=False
 elif mode=='summary_callbacks':report['named_success_callbacks']=[]
 stranger.write_json(output/'result.json',report)
 try:stranger.validate_child(output,'phase-run');outcome='ACCEPTED';error=None
 except Exception as e:outcome='REFUSED';error=type(e).__name__+': '+str(e)
 rows.append({'case':mode,'outcome':outcome,'error':error})
assert git('rev-parse','HEAD')==args.head and not git('status','--porcelain')
(o/'observations.json').write_text(json.dumps({'source':args.head,'cases':rows,'scope':'standard synthetic cases, lawful baseline capture inside matching test, fake verifier results only; source/contract unchanged, rehashed semantic variants, no DB/TSA/network'},indent=2)+'\n')
print(json.dumps(rows,indent=2))
