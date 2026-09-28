*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import sys,json,subprocess,hashlib
sys.dont_write_bytecode=True
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');E=Path(__file__).parent
assert subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],text=True).strip()=='3a1c4021734d4eb02f7c47e78657bf5be7237631'
assert not subprocess.check_output(['git','-C',str(W),'status','--porcelain'],text=True).strip()
for source,target,sha in [(S/'makers/stranger-stage1-MAKER-4651.md',E/'history/original-maker-52813.md','283cd0c22288aad7366ff0e97013f876d2a458f38b83dc0127100ad55dc01763'),(S/'makers/stranger-stage1-artifacts/artifact-manifest.json',E/'history/original-artifact-manifest-59.json','1d43fb74d9dd482f67d2d6415cb7693bb20e52a2d0c263668fbeeec974c09455')]:
 body=source.read_bytes();assert hashlib.sha256(body).hexdigest()==sha
 with target.open('xb') as f:f.write(body)
sys.path.insert(0,str(W));from tools import stranger
rows=[]
for mode in ['ordinary','run_stop_before_tests','success_before_start','contradictory_summary','missing_success_control']:
 root=S/'doors/stranger-stage1-BYPASS-HAND-artifacts'/mode/'child'
 report=json.loads((root/'result.json').read_bytes());events=[]
 for name,sha in sorted(report['files'].items()):
  body=(root/'capture'/name).read_bytes();assert hashlib.sha256(body).hexdigest()==sha
  if name.startswith('event-'):events.append(json.loads(body))
 active=None;outside=[]
 for e in events:
  if e['kind']=='startTest':active=e['data']['test_id']
  if e['kind']=='stopTest':active=None
  if e['kind'] in ('original-response','cli-start','original-cli') and active!=e['data']['story']:
   outside.append({'sequence':e['sequence'],'kind':e['kind'],'story':e['data']['story']})
 try:stranger.validate_child(root,'artifact-run');outcome='ACCEPTED';error=None
 except Exception as exc:outcome='REFUSED';error=type(exc).__name__+': '+str(exc)
 rows.append({'variant':mode,'outcome':outcome,'error':error,'out_of_active_story_records':outside,'stream':[{'sequence':e['sequence'],'kind':e['kind'],'test_or_story':e['data'].get('test_id',e['data'].get('story'))} for e in events],'summary':{k:report.get(k) for k in ('ordinary_tests_run','ordinary_was_successful','named_success_callbacks','tests_complete','evidence_complete')}})
(E/'original-five-variants-readback.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps([{'variant':r['variant'],'outcome':r['outcome'],'error':r['error'],'out_of_active_story_count':len(r['out_of_active_story_records'])} for r in rows],indent=2))
assert [r['outcome'] for r in rows]==['ACCEPTED']*4+['REFUSED']
print('Original source reproduces both semantic gaps; no product fixtures, real verifier or Docker executed.')
