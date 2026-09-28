from pathlib import Path
import subprocess,json,datetime
s=Path(__file__).parent
r=subprocess.run(['ps','-Ao','pid=,ppid=,pgid=,etime=,args='],capture_output=True,text=True,check=True)
rows={}
for line in r.stdout.splitlines():
 p=line.strip().split(None,4)
 if len(p)==5:rows[int(p[0])]={'pid':int(p[0]),'ppid':int(p[1]),'pgid':int(p[2]),'elapsed':p[3],'command':p[4]}
roots={k for k,v in rows.items() if v['command'].endswith(str(s/'run-reviewed-integration-r15.py'))};chosen=set(roots)
while True:
 nxt=chosen|{k for k,v in rows.items() if v['ppid'] in chosen}
 if nxt==chosen:break
 chosen=nxt
x={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'processes':[rows[k] for k in sorted(chosen)],'earlier_sandbox_probe':'ps denied with PermissionError before any process data; no runtime was terminated or started'}
(s/'r15-progress-process-read.json').write_text(json.dumps(x,indent=2)+'\n');print(json.dumps(x,indent=2))
