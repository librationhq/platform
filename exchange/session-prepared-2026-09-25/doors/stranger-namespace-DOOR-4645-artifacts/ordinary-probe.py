*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import sys,json,hashlib,copy,importlib.util
from pathlib import Path
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
spec=importlib.util.spec_from_file_location('reviewed_namespace',W/'tools/stranger_namespace.py'); ns=importlib.util.module_from_spec(spec); spec.loader.exec_module(ns)
common={'attempt':'fictional-door-4645','source_sha256':'a'*64}
start={'pid':1,'start_ticks':50}; leader={'pid':2,'start_ticks':70}
binding={**common,'scenario':'fast-orphan','namespace':'pid:[3210]','supervisor':start,'container_id':'b'*64,'created':'2026-09-28T00:00:00Z','image_id':'sha256:'+'c'*64,'container_state':'exited','container_exit_code':0,'oom_killed':False}
steps=[{'kind':'start','scenario':'fast-orphan','namespace':'pid:[3210]','supervisor':start},{'kind':'leader','identity':leader},{'kind':'launching_closed'},{'kind':'reaped','identity':leader,'exit_code':0},{'kind':'reaped','identity':{'pid':3,'start_ticks':90},'exit_code':0},{'kind':'empty','basis':'waitid-ECHILD','launching_closed':True},{'kind':'complete'}]
base=[dict(common,seq=i,**r) for i,r in enumerate(steps)]
changes=[('lawful',None,None),('start_pid_bool','pid',True),('start_pid_float','pid',1.0),('start_ticks_float','start_ticks',50.0),('start_extra_field','extra',1),('start_changed_ticks','start_ticks',51)]
obs=[]
for name,field,value in changes:
 rows=copy.deepcopy(base); bind=copy.deepcopy(binding)
 if field: rows[0]['supervisor'][field]=value
 raw=b''.join((json.dumps(r,sort_keys=True)+'\n').encode() for r in rows)
 receipt={'schema':1,**common,'events_bytes':len(raw),'events_sha256':hashlib.sha256(raw).hexdigest(),'record_count':len(rows),'outcome':'complete'}
 try: result=ns.validate_records(raw,receipt,bind); accepted=True; error=None
 except Exception as e: result=None; accepted=False; error=type(e).__name__+': '+str(e)
 obs.append({'case':name,'accepted':accepted,'result':result,'error':error,'events':rows,'receipt':receipt,'binding':bind})
Path(__file__).with_name('ordinary-observations.json').write_text(json.dumps({'scope':'independent literal fictional history; no maker model or runtime supervisor invocation','source':'24438a0fbbb0a73fbee6b84e607e085f858b1b65','observations':obs},indent=2)+'\n')
print(json.dumps([{'case':r['case'],'accepted':r['accepted'],'result':r['result'],'error':r['error']} for r in obs],indent=2))
