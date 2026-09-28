*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import hashlib,json,os,subprocess,sys,tempfile
sys.dont_write_bytecode=True
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');sys.path.insert(0,str(W))
from tools import stranger_ceremony as c
A=Path(__file__).parent
source=c.source_identity();text=(W/'exchange/CAPABILITY_LEDGER.md').read_text();snapshot=c.ledger_snapshot(text)
def seal(v):return {'data':v,'sha256':hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()}
D=lambda v:seal(v)['sha256'];run='fictional-cli-check';records=[];previous=D(source)
for i,plan in enumerate(c.command_plan()):
 record=seal({'index':i,'id':plan['id'],'run_id':run,'source':D(source),'input':previous,'plan':plan,'exit':0,'kind':'simulated'});records.append(record);previous=record['sha256']
with tempfile.TemporaryDirectory(prefix='pr53-cli-model-') as temp:
 root=Path(temp);(root/'raw').mkdir();(root/'derivative').mkdir();data=b'fictional public material\n'
 for d in ('raw','derivative'):(root/d/'fixture.txt').write_bytes(data)
 item={'path':'fixture.txt','category':'public_export','bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()};payload=seal({'run_id':run,'source':D(source),'files':[item]})
 report={'schema':1,'mode':'simulated','run_id':run,'source':source,'finalized':True,'stages':records,'ledger':seal(snapshot),'claims':seal([{'row':r,'witnesses':[{'selector':w,'disposition':'unavailable_in_this_replay'} for w in r['selectors']],'reproduced':False} for r in snapshot['rows']]),'resources':seal({'kind':'simulated','run_id':run,'source':D(source),'continuous':True,'endpoint':'fictional','objects':[{'id':'fictional-child','kind':'process','owned':True,'absent':True}],'errors':[]}),'copy':{'payload':payload,'receipt':seal({'run_id':run,'source':D(source),'payload':payload['sha256'],'acknowledged':True,'kind':'simulated'}),'derivatives':[{'path':item['path'],'original':item,'bytes':item['bytes'],'sha256':item['sha256'],'transform':'identity','omission_reason':None}],'original_stage1_revalidation_from_this_copy':False},'stage1':{'ceremony_complete':False,'resource_cleanup':'unmeasured'},'ceremony_complete':False,'readiness_claimed':False}
 path=root/'model.json';path.write_text(json.dumps(report));results=[]
 def call(name,args,expected):
  argv=[sys.executable,str(W/'tools/stranger_ceremony.py'),*args];p=subprocess.run(argv,text=True,capture_output=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),timeout=30);r={'name':name,'argv':argv,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr};results.append(r);assert p.returncode==expected,(name,r);return json.loads(p.stdout)
 result=call('valid_simulated_cli_verify',['verify','--report',str(path),'--payload-root',str(root)],2);assert result['model_valid'] and not result['ceremony_complete'];assert result['source_counts']=={'rows':212,'selectors':168,'story':5,'nonstory':163}
 path.write_text('{truncated');call('truncated_cli_report',['verify','--report',str(path),'--payload-root',str(root)],1)
 output=root/'run-refusal.json';call('unsupported_production_run',['run','--output',str(output)],2);before=output.read_bytes();call('existing_run_output',['run','--output',str(output)],1);assert output.read_bytes()==before
(A/'public-cli-results.json').write_text(json.dumps({'source':source,'scope':'fictional simulated files and no measured stages/backend; no raw archive','results':results},indent=2)+'\n');print(json.dumps({'cases':len(results),'exits':[r['exit'] for r in results],'counts':result['source_counts'],'real_completion':result['ceremony_complete']},indent=2))
