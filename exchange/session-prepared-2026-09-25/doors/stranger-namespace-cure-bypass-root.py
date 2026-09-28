*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib,copy,sys,subprocess,importlib.util
sys.dont_write_bytecode=True
s=Path(__file__).parent.parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');head='452bc9c79443b44a71e70373ec014683884e6b08'
assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()==head
assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain']).strip()
spec=importlib.util.spec_from_file_location('namespace_subject',w/'tools/stranger_namespace.py');ns=importlib.util.module_from_spec(spec);spec.loader.exec_module(ns)
source=hashlib.sha256((w/'tools/stranger_namespace.py').read_bytes()).hexdigest();attempt='independent-fictional-namespace'
base={'attempt':attempt,'source_sha256':source}
binding={**base,'scenario':'direct','namespace':'pid:[2026]','supervisor':{'pid':1,'start_ticks':10},'container_id':'e'*64,'created':'2026-09-28T00:00:00Z','image_id':'sha256:'+'f'*64,'container_state':'exited','container_exit_code':0,'oom_killed':False}
rows=[{'kind':'start','scenario':'direct','namespace':'pid:[2026]','supervisor':{'pid':1,'start_ticks':10}},{'kind':'leader','identity':{'pid':4,'start_ticks':12}},{'kind':'launching_closed'},{'kind':'reaped','identity':{'pid':4,'start_ticks':12},'exit_code':0},{'kind':'empty','basis':'waitid-ECHILD','launching_closed':True},{'kind':'complete'}]
rows=[{**base,'seq':i,**r} for i,r in enumerate(rows)]
def encode(rows):return b''.join((json.dumps(r,sort_keys=True)+'\n').encode() for r in rows)
def receipt(raw):return {'schema':1,**base,'events_bytes':len(raw),'events_sha256':hashlib.sha256(raw).hexdigest(),'record_count':len(raw.splitlines()),'outcome':'complete'}
cases=['lawful','missing_start','missing_reap','duplicate_reap','reap_after_complete','close_after_reap','unknown_event','bad_exit','signal_exit','wrong_source','foreign_namespace','stale_identity','changed_leader','false_seq','float_seq','false_exit','float_exit','false_receipt_schema','numeric_oom','container_running','container_signal','truncated','duplicate_key','bool_start_pid','float_start_ticks','float_start_pid','extra_start_identity']
out=s/'doors/stranger-namespace-cure-bypass-root-artifacts';out.mkdir(exist_ok=False);observations=[]
for case in cases:
 e=copy.deepcopy(rows);b=copy.deepcopy(binding);expected=case=='lawful'
 if case=='missing_start':e=e[1:]
 elif case=='missing_reap':e.pop(3)
 elif case=='duplicate_reap':e.insert(4,copy.deepcopy(e[3]))
 elif case=='reap_after_complete':e.append(copy.deepcopy(e[3]))
 elif case=='close_after_reap':e[2],e[3]=e[3],e[2]
 elif case=='unknown_event':e[4]['kind']='untrusted_empty'
 elif case=='bad_exit':e[3]['exit_code']=1
 elif case=='signal_exit':e[3]['exit_code']=-9
 elif case=='wrong_source':e[3]['source_sha256']='0'*64
 elif case=='foreign_namespace':e[0]['namespace']='pid:[9999]'
 elif case=='stale_identity':e[1]['identity']['start_ticks']=9
 elif case=='changed_leader':e[3]['identity']['start_ticks']=30
 elif case=='false_exit':e[3]['exit_code']=False
 elif case=='float_exit':e[3]['exit_code']=0.0
 elif case=='numeric_oom':b['oom_killed']=0
 elif case=='container_running':b['container_state']='running'
 elif case=='container_signal':b['container_exit_code']=137
 elif case=='bool_start_pid':e[0]['supervisor']['pid']=True
 elif case=='float_start_ticks':e[0]['supervisor']['start_ticks']=10.0
 elif case=='float_start_pid':e[0]['supervisor']['pid']=1.0
 elif case=='extra_start_identity':e[0]['supervisor']['extra']='fictional'
 for i,row in enumerate(e):row['seq']=i
 if case=='false_seq':e[0]['seq']=False
 elif case=='float_seq':e[0]['seq']=0.0
 raw=encode(e)
 if case=='truncated':raw=raw[:-1]
 elif case=='duplicate_key':raw=raw.replace(b'"seq": 0',b'"seq": 9, "seq": 0',1)
 r=receipt(raw)
 if case=='false_receipt_schema':r['schema']=True
 try:
  value=ns.validate_records(raw,r,b);accepted=True;error=None;assert value['runtime_qualified'] is False and value['ceremony_complete'] is False
 except (ValueError,KeyError,TypeError,OSError) as ex:accepted=False;value=None;error=f'{type(ex).__name__}: {ex}'
 d=out/case;d.mkdir();(d/'events.jsonl').write_bytes(raw);(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');(d/'binding.json').write_text(json.dumps(b,indent=2)+'\n')
 observations.append({'case':case,'accepted':accepted,'expected':expected,'matches':accepted==expected,'result':value,'error':error})
result={'source':head,'tool_sha256':source,'scope':'Independent literal public-record model; no maker factory, process, child tree, Docker or runtime qualification. Every semantic corruption rehashed.','cases':observations,'mismatches':[r['case'] for r in observations if not r['matches']]}
(s/'doors/stranger-namespace-cure-bypass-root-observations.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
