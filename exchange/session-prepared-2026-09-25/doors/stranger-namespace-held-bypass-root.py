*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json, hashlib, copy, subprocess, importlib.util, sys, ast, time
sys.dont_write_bytecode=True
s=Path(__file__).parent.parent; w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
head='452bc9c79443b44a71e70373ec014683884e6b08'
assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()==head
assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain']).strip()
spec=importlib.util.spec_from_file_location('held_subject',w/'tools/stranger_namespace.py');ns=importlib.util.module_from_spec(spec);spec.loader.exec_module(ns)
out=s/'doors/stranger-namespace-held-bypass-root-artifacts';out.mkdir(exist_ok=False)
def enc(obj):return (json.dumps(obj,sort_keys=True)+'\n').encode()
def log(rows):return b''.join(enc(r) for r in rows)
sha=hashlib.sha256((w/'tools/stranger_namespace.py').read_bytes()).hexdigest()
common={'attempt':'root-fictional-held','source_sha256':sha}
context={**common,'nonce':'a'*32,'scenario':'held','namespace':'pid:[2026]','supervisor':{'pid':1,'start_ticks':10}}
leader={'pid':7,'start_ticks':11}
binding={**context,'container_id':'b'*64,'created':'2026-09-28T00:00:00+00:00','image_id':'sha256:'+'c'*64,'container_state':'exited','container_exit_code':0,'oom_killed':False}
prefix_rows=[{'seq':0,'kind':'start',**context},{'seq':1,'kind':'leader',**common,'identity':leader},{'seq':2,'kind':'launching_closed',**common}]
prefix=log(prefix_rows)
ready={'schema':1,**context,'phase':'child-acknowledged-unreleased','leader':leader,'prefix_bytes':len(prefix),'prefix_sha256':hashlib.sha256(prefix).hexdigest(),'prefix_records':3}
release={**ready,'phase':'release-held-child','ready_sha256':hashlib.sha256(enc(ready)).hexdigest()}
rows=prefix_rows+[{'seq':3,'kind':'ready',**common,'marker':ready},{'seq':4,'kind':'release',**common,'marker':release},{'seq':5,'kind':'reaped',**common,'identity':leader,'exit_code':0},{'seq':6,'kind':'empty',**common,'basis':'waitid-ECHILD','launching_closed':True},{'seq':7,'kind':'complete',**common}]
def receipt(raw):return {'schema':1,**common,'events_bytes':len(raw),'events_sha256':hashlib.sha256(raw).hexdigest(),'record_count':len(raw.splitlines()),'outcome':'complete'}
observed=[]
def observe(name,fn,expected,inputs):
 t=time.perf_counter()
 try:
  result=fn();accepted=True;error=None
  if isinstance(result,dict): assert result['runtime_qualified'] is False and result['ceremony_complete'] is False
 except (ValueError,KeyError,TypeError,OSError) as ex:accepted=False;result=None;error=f'{type(ex).__name__}: {ex}'
 observed.append({'case':name,'expected':expected,'accepted':accepted,'matches':None if expected is None else accepted==expected,'result':result,'error':error,'seconds':time.perf_counter()-t})
 (out/(name+'.json')).write_text(json.dumps(inputs,indent=2)+'\n')
cases=['lawful','no_ready','no_release','duplicate_ready','release_before_ready','release_after_reap','wrong_nonce','wrong_prefix_hash','wrong_prefix_size','wrong_prefix_count','float_ready_schema','bool_ready_count','float_leader_ticks','bool_supervisor_pid','wrong_ready_phase','extra_ready_field','wrong_release_hash','wrong_release_nonce','float_release_size','missing_release_field','duplicate_marker_key','missing_leader_reap']
for name in cases:
 rr=copy.deepcopy(rows)
 if name=='no_ready':rr.pop(3)
 elif name=='no_release':rr.pop(4)
 elif name=='duplicate_ready':rr.insert(4,copy.deepcopy(rr[3]))
 elif name=='release_before_ready':rr[3],rr[4]=rr[4],rr[3]
 elif name=='release_after_reap':rr[4],rr[5]=rr[5],rr[4]
 elif name=='wrong_nonce':rr[3]['marker']['nonce']='d'*32
 elif name=='wrong_prefix_hash':rr[3]['marker']['prefix_sha256']='d'*64
 elif name=='wrong_prefix_size':rr[3]['marker']['prefix_bytes']+=1
 elif name=='wrong_prefix_count':rr[3]['marker']['prefix_records']=2
 elif name=='float_ready_schema':rr[3]['marker']['schema']=1.0
 elif name=='bool_ready_count':rr[3]['marker']['prefix_records']=True
 elif name=='float_leader_ticks':rr[3]['marker']['leader']['start_ticks']=11.0
 elif name=='bool_supervisor_pid':rr[3]['marker']['supervisor']['pid']=True
 elif name=='wrong_ready_phase':rr[3]['marker']['phase']='release-held-child'
 elif name=='extra_ready_field':rr[3]['marker']['extra']=False
 elif name=='wrong_release_hash':rr[4]['marker']['ready_sha256']='d'*64
 elif name=='wrong_release_nonce':rr[4]['marker']['nonce']='d'*32
 elif name=='float_release_size':rr[4]['marker']['prefix_bytes']=float(rr[4]['marker']['prefix_bytes'])
 elif name=='missing_release_field':del rr[4]['marker']['ready_sha256']
 elif name=='missing_leader_reap':rr.pop(5)
 for i,r in enumerate(rr):r['seq']=i
 raw=log(rr)
 if name=='duplicate_marker_key':raw=raw.replace(b'"prefix_records": 3',b'"prefix_records": 2, "prefix_records": 3',1)
 rc=receipt(raw)
 observe('records-'+name,lambda:ns.validate_records(raw,rc,binding),name=='lawful',{'raw':raw.decode(),'receipt':rc,'binding':binding})
for key,value in [('attempt',7),('nonce','z'*32),('source_sha256','0'),('namespace','pid:[0]'),('scenario','direct'),('schema',True),('prefix_records',3.0),('prefix_bytes',False),('supervisor',{'pid':True,'start_ticks':10}),('leader',{'pid':7,'start_ticks':11.0})]:
 r=copy.deepcopy(ready);c=copy.deepcopy(context);l=copy.deepcopy(leader);r[key]=value
 if key in c:c[key]=value
 if key=='leader':l=value
 observe('helper-'+key,lambda:ns.validate_ready(r,c,l,prefix),False,{'ready':r,'context':c,'leader':l,'prefix':prefix.decode()})
for name,raw,live,expected in [('exact',b'READY\n',True,True),('partial',b'READY',True,False),('literal-slash',b'READY\\n',True,False),('extra',b'READY\nX',True,False),('dead',b'READY\n',False,False),('numeric-live',b'READY\n',1,False)]:
 observe('ack-'+name,lambda:ns.accept_ack(raw,live),expected,{'raw_hex':raw.hex(),'live':live})
# Characterize correlation-only helpers without declaring a broader standalone contract.
opaque=b'not a record\nstill opaque\nthird opaque line\n';r={**ready,'prefix_bytes':len(opaque),'prefix_sha256':hashlib.sha256(opaque).hexdigest()}
observe('exploratory-opaque-prefix',lambda:ns.validate_ready(r,context,leader,opaque),None,{'ready':r,'prefix':opaque.decode()})
constants=[n.value for n in ast.walk(ast.parse(ns.SCENARIOS['held'])) if isinstance(n,ast.Constant) and isinstance(n.value,bytes)]
result={'source':head,'tool_sha256':sha,'scope':'Independent literal held models and pure helpers only; no child execution/Docker/runtime. Rehash all altered complete logs. Exploratory opaque prefix is not a completed lifecycle claim.','child_bytes_constants_hex':[x.hex() for x in constants],'cases':observed,'mismatches':[x['case'] for x in observed if x['matches'] is False]}
(s/'doors/stranger-namespace-held-bypass-root-observations.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
