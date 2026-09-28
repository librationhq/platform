*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import copy,hashlib,json,sys,tempfile
sys.dont_write_bytecode=True
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');sys.path.insert(0,str(W))
from tools import stranger_ceremony as c
A=Path(__file__).parent
text='''A fictional qualification.\n\n| id | class | capability | mechanism | witness | floor | evidence | state |\n| --- | --- | --- | --- | --- | --- | --- | --- |\n| T1 | refusal | fictional | fixture | tests/test_console_holds.py::Holds::test_THE_LOOP_CLOSES | UNMEASURED | unavailable | RED |\n\nCLI qualification.\n'''
source={'commit':'1'*40,'tree':'2'*40,'bindings':{'fixture':'3'*64}}
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def sealed(v):return {'data':v,'sha256':digest(v)}
def fileitem(path,category,b):return {'path':path,'category':category,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def chain(m):
 previous=digest(source)
 for record in m['stages']:
  record['data']['input']=previous;record['sha256']=digest(record['data']);previous=record['sha256']
with tempfile.TemporaryDirectory(prefix='pr53-ordinary-model-') as temp:
 p=Path(temp);root=p/'fixture';(root/'raw').mkdir(parents=True);(root/'derivative').mkdir()
 raw=b'fictional path /fictional/operator\n';derivative=b'fictional path <operator>\n';(root/'raw/op.txt').write_bytes(raw);(root/'derivative/op.txt').write_bytes(derivative)
 snapshot=c.ledger_snapshot(text)
 run='fictional-run';stages=[]
 for i,plan in enumerate(c.command_plan()):stages.append(sealed({'index':i,'id':plan['id'],'run_id':run,'source':digest(source),'input':'placeholder','plan':plan,'exit':0,'kind':'simulated'}))
 original=fileitem('op.txt','operational',raw);payload=sealed({'run_id':run,'source':digest(source),'files':[original]})
 m={'schema':1,'mode':'simulated','run_id':run,'source':source,'finalized':True,'stages':stages,'ledger':sealed(snapshot),'claims':sealed([{'row':r,'witnesses':[{'selector':w,'disposition':'unavailable_in_this_replay'} for w in r['selectors']],'reproduced':False} for r in snapshot['rows']]),'resources':sealed({'kind':'simulated','run_id':run,'source':digest(source),'continuous':True,'endpoint':'fictional','objects':[{'id':'fictional-1','kind':'process','owned':True,'absent':True}],'errors':[]}),'copy':{'payload':payload,'receipt':sealed({'run_id':run,'source':digest(source),'payload':payload['sha256'],'acknowledged':True,'kind':'simulated'}),'derivatives':[{'path':'op.txt','original':original,'bytes':len(derivative),'sha256':hashlib.sha256(derivative).hexdigest(),'transform':'redact-paths-v1','omission_reason':None}],'original_stage1_revalidation_from_this_copy':False},'stage1':{'ceremony_complete':False,'resource_cleanup':'unmeasured'},'ceremony_complete':False,'readiness_claimed':False}
 chain(m);rows=[]
 def observe(name,model=m,anchor=root):
  result=c.verify_report(model,expected_source=source,ledger_text=text,payload_root=anchor);rows.append({'case':name,'result':result});print(name,json.dumps(result),flush=True)
 observe('lawful_baseline')
 symlink=p/'anchor-link';symlink.symlink_to(root,target_is_directory=True)
 observe('payload_root_symlink',anchor=symlink)
 altered=copy.deepcopy(m);altered['stages'][0]['data']['index']=False;chain(altered);observe('boolean_stage_index',altered)
 altered=copy.deepcopy(m);altered['stage1']['ceremony_complete']=0;observe('numeric_stage1_false',altered)
 changed=b'The original fictional operation is entirely replaced.\n';(root/'derivative/op.txt').write_bytes(changed);altered=copy.deepcopy(m);altered['copy']['derivatives'][0].update(bytes=len(changed),sha256=hashlib.sha256(changed).hexdigest());observe('arbitrary_replacement_labelled_redaction',altered)
 (root/'derivative/op.txt').write_bytes(derivative)
 (root/'raw/op.txt').unlink();(root/'raw/op.txt').symlink_to(root/'derivative/op.txt');observe('direct_symlink_control')
(A/'ordinary-model-observations.json').write_text(json.dumps({'source':'b0208d8bd7ca400d7a0b82512598effb931a0d4f','scope':'independent tiny fictional bookkeeping model; no maker test helper, DB, backend probe or original runtime evidence','observations':rows},indent=2)+'\n')
