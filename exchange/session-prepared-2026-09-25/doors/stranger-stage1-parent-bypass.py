*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import sys,subprocess,json,copy,unittest,hashlib
sys.dont_write_bytecode=True
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
s=Path(__file__).parent.parent;o=s/'doors/stranger-stage1-BYPASS-HAND-artifacts';o.mkdir(exist_ok=False)
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
assert git('rev-parse','HEAD')=='3a1c4021734d4eb02f7c47e78657bf5be7237631' and not git('status','--porcelain')
sys.path.insert(0,str(w))
from tools import stranger
from packages.spine.tests import stranger_capture as capture
from packages.spine.tests.test_stranger import StrangerInstrument
class NamedSynthetic(unittest.TestCase):
 def id(self):return self.label
 def test_example(self):self.assertTrue(True)
rows=[]
for mode in ['ordinary','run_stop_before_tests','success_before_start','contradictory_summary','missing_success_control']:
 root=o/mode;root.mkdir();fixture=StrangerInstrument();fixture.root=root
 output=root/'child';output.mkdir()
 cap=fixture.populated_capture('child/capture',stranger.check_source(),stranger.ROOT/'verifier/verify_libration_export.py')
 cases=[]
 for label in capture.REQUIRED:
  case=NamedSynthetic('test_example');case.label=label;cases.append(case)
 report=stranger.run_suite(unittest.TestSuite(cases),list(capture.REQUIRED),cap.store)
 report['exports']=cap.complete_exports(lambda argv,**kw:subprocess.CompletedProcess(argv,0,'GREEN: head pinned and reached',''))
 report.update(evidence_complete=True,files=cap.store.audit())
 events=copy.deepcopy(cap.store.events)
 if mode=='run_stop_before_tests':
  stop=next(e for e in events if e['kind']=='stopTestRun');events.remove(stop)
  start=next(i for i,e in enumerate(events) if e['kind']=='startTestRun');events.insert(start+1,stop)
 elif mode=='success_before_start':
  success=next(e for e in events if e['kind']=='addSuccess');events.remove(success)
  start=next(i for i,e in enumerate(events) if e['kind']=='startTest');events.insert(start,success)
 elif mode=='contradictory_summary':
  report.update(ordinary_tests_run=0,ordinary_was_successful=False,named_success_callbacks=[],text_output='Ran 0 tests\nFAILED\n')
 elif mode=='missing_success_control':
  events.remove(next(e for e in events if e['kind']=='addSuccess'))
 if events!=cap.store.events:
  # Synthetic evidence variants only, never instrument/source/verifier mutation.
  old_names=[n for n in report['files'] if n.startswith('event-')]
  for name in old_names:
   (cap.store.root/name).unlink();del report['files'][name]
  for i,event in enumerate(events):
   event['sequence']=i;name=f'event-{i:05d}.json';body=capture.encoded(event)
   (cap.store.root/name).write_bytes(body);report['files'][name]=capture.digest(body)
 stranger.write_json(output/'result.json',report)
 try:
  result=stranger.validate_child(output,'artifact-run');outcome='ACCEPTED';error=None
 except Exception as e:
  outcome='REFUSED';error=type(e).__name__+': '+str(e)
 rows.append({'case':mode,'outcome':outcome,'error':error,'source_unchanged':True,'ordinary_fixture_count':len(cases),'synthetic_only':True})
assert rows[0]['outcome']=='ACCEPTED' and rows[-1]['outcome']=='REFUSED',rows
assert git('rev-parse','HEAD')=='3a1c4021734d4eb02f7c47e78657bf5be7237631' and not git('status','--porcelain')
(o/'observations.json').write_text(json.dumps({'source':git('rev-parse','HEAD'),'cases':rows,'limits':'All response/control/CA data are synthetic. No platform fixture, Docker/TSA/network, actual verifier, full oracle, or production source mutation. Source-hash contract unchanged; evidence variants are rehashed to test semantic validation rather than hash corruption.'},indent=2)+'\n')
print(json.dumps(rows,indent=2))
