*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,sys
sys.dont_write_bytecode=True
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');sys.path.insert(0,str(W))
from tools import stranger_ceremony as c
A=Path(__file__).parent
cases=[('null',None,None,True),('bool',False,False,True),('int',0,0,True),('float',0.0,0.0,True),('string','0','0',True),('dict-order',{'a':1,'b':[False,None]},{'b':[False,None],'a':1},True),('empty-list',[],[],True),('bool-int',False,0,False),('int-float',0,0.0,False),('bool-float',False,0.0,False),('list-order',[1,2],[2,1],False),('nested-bool',{'x':[0]},{'x':[False]},False),('extra-key',{'x':1,'y':2},{'x':1},False),('list-length',[1,2],[1],False),('different-value',1,2,False),('string-number','1',1,False)]
out=[]
for name,a,b,expected in cases:
 actual=c._same_json(a,b); assert actual is expected,(name,actual);out.append({'case':name,'actual':a,'expected_value':b,'equal_expected':expected,'equal_actual':actual})
obs=json.loads((A/'ordinary-model-observations.json').read_text())['observations']
expected=[True,False,False,False,True,False]
flags=['required_measurements_complete','observed_resource_absence','normal_run_closure','ceremony_complete','readiness_claimed']
for row,want in zip(obs,expected):
 r=row['result']; assert r['model_valid'] is want and all(r[k] is False for k in flags)
 assert r['operational_redactions_verified'] is False
 if row['case'] in ('payload_root_symlink','direct_symlink_control'):assert r['unverified_operational_transforms']==[] and any(s.startswith('copy:') for s in r['refusals'])
 else:assert r['unverified_operational_transforms']==[{'path':'op.txt','transform':'redact-paths-v1'}]
cli=json.loads((A/'public-cli-results.json').read_text());v=json.loads(cli['results'][0]['stdout']);assert v['operational_redactions_verified'] is False and v['unverified_operational_transforms']==[]
(A/'adjacent-results.json').write_text(json.dumps({'comparator_cases':out,'six_original_probe_expectations_pass':True,'five_real_flags_false_in_all_six':True,'disclosure_success_and_copy_failure_boundaries_pass':True,'lawful_public_identity_cli_empty_list_not_redaction_proof':True},indent=2)+'\n')
print('16 comparator cases; all6 original-probe expected results, real flags and disclosure boundaries checked; public-identity CLI retained.')
