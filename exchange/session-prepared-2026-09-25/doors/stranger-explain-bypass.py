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
  capmod.invocation(case,label,subprocess.CompletedProcess(argv,code,variant_stdout(case.variant,label,code),''))
class NamedCase(unittest.TestCase):
 def id(self):return self.label
 def test_capture(self):
  if self.label in capmod.STORIES:fill_story(self,self.cap,self.fixture_root)
  with self.subTest(fictional='ordinary_success'):self.assertEqual(1,1)

# Exact prior observed stdout; no verifier or story is executed here.
source_events=Path(__file__).parent.parent/'reviewed-r8-stage1-replay/capture'
observed={}
for ep in sorted(source_events.glob('event-*.json')):
 e=json.loads(ep.read_bytes())
 if e['kind']=='original-cli' and e['data']['label'] in ('honest-ess.json','planted.json'):observed[e['data']['label']]=e['data']['stdout']
assert set(observed)=={'honest-ess.json','planted.json'}
variants=['ordinary','explained_positive','explained_negative','explained_both','duplicate_positive','contradictory_positive','embedded_only','indented_only','empty_conclusion','lookalike_status','trailing_unusable','negative_contradiction']
lawful={'ordinary','explained_positive','explained_negative','explained_both'}
def variant_stdout(mode,label,code):
 base='GREEN: head pinned and reached' if code==0 else 'RED [canonical]: fictional'
 if label=='honest-ess.json':
  return {'explained_positive':observed[label],'explained_both':observed[label],'duplicate_positive':base+'\n'+base,'contradictory_positive':base+'\nRED [timestamp]: fictional','embedded_only':'diagnostic '+base,'indented_only':'  '+base,'empty_conclusion':'GREEN:','lookalike_status':'GREENISH: head pinned and reached','trailing_unusable':base+'\nUNUSABLE: fictional'}.get(mode,base)
 if label=='planted.json':
  return {'explained_negative':observed[label],'explained_both':observed[label],'negative_contradiction':base+'\nGREEN: head pinned and reached'}.get(mode,base)
 return base

rows=[]
for boundary in ['completion','final_validation']:
 for mode in variants:
  root=o/(boundary+'-'+mode);root.mkdir();output=root/'child';output.mkdir()
  (root/'public-ca.txt').write_bytes(b'fictional public CA; no cryptographic authority')
  (root/'ess-shim').write_text('fictional emulation bytes')
  store=capmod.Store(output/'capture','explain-run')
  cap=capmod.Capture(store,stranger.check_source(),w/'verifier/verify_libration_export.py',sys.executable)
  cases=[]
  for label in capmod.REQUIRED:
   case=NamedCase('test_capture');case.label=label;case.variant=mode if boundary=='completion' else 'ordinary';case.cap=cap;case.fixture_root=root;case.conn=conn;cases.append(case)
  with capmod.activated(cap):report=stranger.run_suite(unittest.TestSuite(cases),list(capmod.REQUIRED),store)
  assert report['tests_complete'],report
  try:
   report['exports']=cap.complete_exports(lambda argv,**kw:subprocess.CompletedProcess(argv,0,'GREEN: head pinned and reached',''))
   report.update(evidence_complete=True,files=store.audit())
   if boundary=='final_validation':
    events=copy.deepcopy(store.events)
    for event in events:
     if event['kind']=='original-cli':
      d=event['data'];d['stdout']=variant_stdout(mode,d['label'],d['expected_returncode'])
    for i,event in enumerate(events):
     name=f'event-{i:05d}.json';body=capmod.encoded(event);(store.root/name).write_bytes(body);report['files'][name]=capmod.digest(body)
   stranger.write_json(output/'result.json',report)
   stranger.validate_child(output,'explain-run');outcome='ACCEPTED';error=None
  except Exception as e:outcome='REFUSED';error=type(e).__name__+': '+str(e)
  expected='ACCEPTED' if mode in lawful else 'REFUSED'
  rows.append({'boundary':boundary,'case':mode,'outcome':outcome,'expected':expected,'as_expected':outcome==expected,'error':error})
assert git('rev-parse','HEAD')==args.head and not git('status','--porcelain')
result={'source':args.head,'cases':rows,'all_expected':all(x['as_expected'] for x in rows),'scope':'Independent standard synthetic fixtures, no maker test imports; two actual retained explanation stdout samples in synthetic controls. Fake verifier results, no DB/TSA/network/real verifier; rehashed semantic variants only, original attempt untouched.'}
(o/'observations.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
