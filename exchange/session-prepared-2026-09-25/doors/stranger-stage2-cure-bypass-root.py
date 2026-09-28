*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Independent tiny synthetic model of the declared finite PR53 contract."""
from pathlib import Path
import sys,types,subprocess,hashlib,json,copy,uuid
sys.dont_write_bytecode=True
s=Path(__file__).parent.parent;w=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform');head='b9a4a9ef339b8dca8b0e3811060ab90e276b5d8d';out=s/'doors/stranger-stage2-cure-bypass-root-artifacts';out.mkdir(exist_ok=False)
assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()==head
assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain'],text=True).strip()
sys.path.insert(0,str(w));from tools import stranger_ceremony as m
story='tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG';other='tests/test_console_holds.py::Holds::test_THE_LOOP_CLOSES'
text='# Fictional limits remain\n\n| id | class | capability | mechanism | witness | floor | evidence | state |\n| --- | --- | --- | --- | --- | --- | --- | --- |\n'+f'| A | journey | retained scope | fictional mechanism | {story}; {other} | UNMEASURED | partial | AMBER |\n\nNo full reproduction.\n'
# Direct canonical parser is the admitted source of rows, not a maker/model factory.
from packages.spine.tests import test_capability_ledger as canonical
rows,errors=canonical.parse(text);assert not errors and len(rows)==1
rows[0]['selectors']=[story,other]
def sha(b):return hashlib.sha256(b).hexdigest()
def seal(v):return {'data':v,'sha256':sha(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())}
source=m.source_identity();assert source['commit']==head
source_hash=seal(source)['sha256'];run='independent-fictional-stage2';snap={'source_text':text,'source_sha256':sha(text.encode()),'rows':rows}
plans=[{'id':'acquire','operation':'private local-object transfer','original_metadata':True,'alternates':False,'filters':False,'gitlinks':False,'destination':'new private repository'}, {'id':'dependencies','operation':'private source-declared install','python':'packages/spine/pyproject.toml dependencies and test extra','node':['npm','--prefix','web','ci'],'lock':'web/package-lock.json','shared_dependencies':False}, {'id':'web-test','argv':['npm','--prefix','web','test']}, {'id':'web-build','argv':['npm','--prefix','web','run','build']}, {'id':'console-guards','argv':['python3','-m','unittest','packages.spine.tests.test_console_lexicon','packages.spine.tests.test_console_design']}, {'id':'oracle','argv':['python3','evals/run_evals.py'],'capture':'disabled','shards':6,'shard_index':None,'retention':'complete outer output only'}, {'id':'oracle-closure','operation':'qualified continuous observation reconciliation'}, {'id':'replay','argv':['python3','tools/stranger.py','replay','--output','<new-output>','--reserved-worker','<distinct-reserved-worker>']}, {'id':'revalidate','operation':'unchanged Stage1 raw child validation'}, {'id':'ledger-snapshot','operation':'canonical parser with full source residues'}, {'id':'finalize','operation':'claims, resources, frozen payload and separate acknowledgement'}]
# No call to production command_plan or maker test helpers supplies these expected inputs.
def build(root):
 (root/'raw').mkdir(parents=True);(root/'derivative').mkdir();raw=b'fictional /private/run/alpha record\n';der=b'fictional <run>/alpha record\n';(root/'raw/trace.txt').write_bytes(raw);(root/'derivative/trace.txt').write_bytes(der)
 stages=[];previous=source_hash
 for i,p in enumerate(plans):
  item=seal({'index':i,'id':p['id'],'run_id':run,'source':source_hash,'input':previous,'plan':copy.deepcopy(p),'exit':0,'kind':'simulated'});stages.append(item);previous=item['sha256']
 original={'path':'trace.txt','category':'operational','bytes':len(raw),'sha256':sha(raw)};payload=seal({'run_id':run,'source':source_hash,'files':[original]})
 return {'schema':1,'mode':'simulated','run_id':run,'source':copy.deepcopy(source),'finalized':True,'stages':stages,'ledger':seal(copy.deepcopy(snap)),'claims':seal([{'row':copy.deepcopy(rows[0]),'witnesses':[{'selector':story,'disposition':'simulated_story_observation'},{'selector':other,'disposition':'unavailable_in_this_replay'}],'reproduced':False}]),'resources':seal({'kind':'simulated','run_id':run,'source':source_hash,'continuous':True,'endpoint':'fictional-local-endpoint','objects':[{'id':'fictional-namespace-one','kind':'process','owned':True,'absent':True}],'errors':[]}), 'copy':{'payload':payload,'receipt':seal({'run_id':run,'source':source_hash,'payload':payload['sha256'],'acknowledged':True,'kind':'simulated'}),'derivatives':[{'path':'trace.txt','original':original,'bytes':len(der),'sha256':sha(der),'transform':'redact-paths-v1','omission_reason':None}],'original_stage1_revalidation_from_this_copy':False},'stage1':{'ceremony_complete':False,'resource_cleanup':'unmeasured'},'ceremony_complete':False,'readiness_claimed':False}
def reseal(r):
 previous=seal(r['source'])['sha256']
 for item in r['stages']:
  item['data']['input']=previous;item['sha256']=seal(item['data'])['sha256'];previous=item['sha256']
 for key in ['ledger','claims','resources']:r[key]=seal(r[key]['data'])
 r['copy']['payload']=seal(r['copy']['payload']['data']);r['copy']['receipt']['data']['payload']=r['copy']['payload']['sha256'];r['copy']['receipt']=seal(r['copy']['receipt']['data'])
cases=['lawful','stage_missing','stage_duplicate','stage_failed','source_drift','nonstory_promoted','row_state_promoted','resource_unknown','resource_cleanup_failure','wrong_run_receipt','receipt_numeric_ack','summary_promotion','stage1_promotion','public_ca_changed','raw_truncation','bool_index','numeric_stage1_false','arbitrary_redaction_label','symlink_anchor']
observations=[]
for name in cases:
 root=out/name;report=build(root);payload_root=root;expected=False
 if name=='lawful':expected=True
 elif name=='stage_missing':report['stages'].pop(2)
 elif name=='stage_duplicate':report['stages'].insert(6,copy.deepcopy(report['stages'][5]))
 elif name=='stage_failed':report['stages'][2]['data']['exit']=23
 elif name=='source_drift':report['source']['tree']='0'*40
 elif name=='nonstory_promoted':report['claims']['data'][0]['witnesses'][1]['disposition']='aggregate_oracle_green'
 elif name=='row_state_promoted':report['claims']['data'][0]['row']['state']='GREEN'
 elif name=='resource_unknown':report['resources']['data']['objects'][0]['absent']=None
 elif name=='resource_cleanup_failure':report['resources']['data']['errors']=['fictional failed close']
 elif name=='wrong_run_receipt':report['copy']['receipt']['data']['run_id']='foreign-attempt'
 elif name=='receipt_numeric_ack':report['copy']['receipt']['data']['acknowledged']=1
 elif name=='summary_promotion':report['ceremony_complete']=True
 elif name=='stage1_promotion':report['stage1']['ceremony_complete']=True
 elif name=='public_ca_changed':report['copy']['payload']['data']['files'][0]['category']='public_ca';report['copy']['derivatives'][0]['original']=copy.deepcopy(report['copy']['payload']['data']['files'][0])
 elif name=='raw_truncation':(root/'raw/trace.txt').write_bytes(b'truncated')
 elif name=='bool_index':report['stages'][0]['data']['index']=False
 elif name=='numeric_stage1_false':report['stage1']['ceremony_complete']=0
 elif name=='arbitrary_redaction_label':
  b=b'unrelated replacement meaning\n';(root/'derivative/trace.txt').write_bytes(b);report['copy']['derivatives'][0].update(bytes=len(b),sha256=sha(b));expected=None
 elif name=='symlink_anchor':
  alias=out/'payload-anchor-link';alias.symlink_to(root,target_is_directory=True);payload_root=alias;expected=None
 reseal(report);result=m.verify_report(report,expected_source=source,ledger_text=text,payload_root=payload_root)
 assert all(result[k] is False for k in ['required_measurements_complete','observed_resource_absence','normal_run_closure','ceremony_complete','readiness_claimed']),name
 (root/'input-report.json').write_text(json.dumps(report,indent=2)+'\n');(root/'result.json').write_text(json.dumps(result,indent=2)+'\n')
 observations.append({'case':name,'model_valid':result['model_valid'],'expected_model_valid':expected,'matches_expected':None if expected is None else result['model_valid']==expected,'all_real_claims_false':True,'refusals':result['refusals']})
assert observations[0]['model_valid'],observations[0]
result={'source':head,'scope':'Independent fictional public-function model and record corruptions; no maker fixture or command-plan factory, no DB/Docker/backend acquisition. Canonical parser reused directly. Two exploratory boundaries record acceptance without deciding contract from an invented expectation.','cases':observations,'unambiguous_mismatches':[r['case'] for r in observations if r['matches_expected'] is False],'all_real_claims_false':True}
(s/'doors/stranger-stage2-cure-bypass-root-observations.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
