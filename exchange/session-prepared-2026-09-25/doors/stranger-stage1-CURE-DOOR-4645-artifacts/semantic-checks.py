*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Independent ordinary semantic perturbations; no real fixture or verifier run."""
from pathlib import Path
import sys, tempfile, json, hashlib, copy, time
sys.dont_write_bytecode=True
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');O=Path(__file__).parent
sys.path.insert(0,str(W))
from tools import stranger
from packages.spine.tests import stranger_capture as c
from packages.spine.tests.test_stranger import StrangerInstrument
rows=[]
with tempfile.TemporaryDirectory(prefix='door4645-cure-synthetic-') as temp:
 f=StrangerInstrument();f.root=Path(temp)
 for mode in ('lawful','early_run_stop','capture_wrong_active_story','summary_bool_count','unknown_event','subtest_after_outcome'):
  start=time.monotonic();p=f.completed_child(mode);result=json.loads((p/'result.json').read_bytes());root=p/'capture';names=sorted(n for n in result['files'] if n.startswith('event-'));events=[json.loads((root/n).read_bytes()) for n in names]
  assert stranger.validate_child(p,'artifact-run')['evidence_complete']
  if mode=='early_run_stop':
   event=next(e for e in events if e['kind']=='stopTestRun');events.remove(event);events.insert(next(i for i,e in enumerate(events) if e['kind']=='startTest'),event)
  elif mode=='capture_wrong_active_story':
   group=[e for e in events if e['kind'] in c.ReplayLifecycle.ORIGINAL and e['data']['story']==c.STORIES[0]];events=[e for e in events if e not in group];i=next(i for i,e in enumerate(events) if e['kind']=='startTest' and e['data']['test_id']==c.STORIES[1]);events[i+1:i+1]=group
  elif mode=='summary_bool_count':result['ordinary_tests_run']=True
  elif mode in ('unknown_event','subtest_after_outcome'):
   i=next(i for i,e in enumerate(events) if e['kind']=='addSuccess');e=copy.deepcopy(events[i]);e['kind']='unexpectedFictionalCallback' if mode=='unknown_event' else 'addSubTest';e['data'].update(error=None,subtest='fictional after outcome');events.insert(i+1,e)
  for name in names:(root/name).unlink();del result['files'][name]
  for i,e in enumerate(events):
   e['sequence']=i;name=f'event-{i:05d}.json';b=c.encoded(e);(root/name).write_bytes(b);result['files'][name]=c.digest(b)
  (p/'result.json').write_bytes(c.encoded(result))
  assert set(result['files'])=={x.relative_to(root).as_posix() for x in root.rglob('*') if x.is_file()}
  assert all(c.digest((root/n).read_bytes())==h for n,h in result['files'].items())
  try:stranger.validate_child(p,'artifact-run');outcome='ACCEPTED';err=None
  except c.Refused as e:outcome='REFUSED';err=str(e)
  assert outcome==('ACCEPTED' if mode=='lawful' else 'REFUSED')
  rows.append(dict(case=mode,result=outcome,integrity_valid_before_semantic_check=True,error=err,error_characters=len(err or ''),events_sha256=c.digest(c.encoded(events)),manifest_sha256=c.digest(c.encoded(result['files'])),seconds=time.monotonic()-start))
 # Direct shared-state diagnostic test: one malformed event plus bounded extra
 # completions. No giant diagnostic or intermediate source is executed.
 diagnostic=[]
 for n in (5,10,20):
  state=c.ReplayLifecycle(['fictional.test']);state.observe({'kind':'unrecognized','data':{}})
  for _ in range(n):state.observe({'kind':'original-verified','data':{}})
  try:state.finish();raise AssertionError('invalid lifecycle passed')
  except c.Refused as e:message=str(e)
  diagnostic.append(dict(completions=n,error_characters=len(message),error_sha256=c.digest(message.encode())))
 assert diagnostic[2]['error_characters']-diagnostic[1]['error_characters']==2*(diagnostic[1]['error_characters']-diagnostic[0]['error_characters'])
 assert diagnostic[-1]['error_characters']<2000
output=dict(source='cc50e961636cac641338655e141c9eab8302ec02',cases=rows,diagnostic_linear_growth=diagnostic,limits='Synthetic fixture constructor reused from reviewed test_stranger; mutations and integrity checks independently authored here. Temporary trees removed by stdlib context. No platform fixtures or verifier execution. Source unchanged.')
(O/'semantic-results.json').write_text(json.dumps(output,indent=2)+'\n');print(json.dumps(output,indent=2))
