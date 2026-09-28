*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,time
s=Path(__file__).parent;w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');base='25b48aef2bdf9ff39e5f97ef9dab211c354ff136';out=s/'local-integration-r11-diagnostic';out.mkdir(exist_ok=False)
def git(*args):return subprocess.check_output(['git','-C',str(w),*args],text=True)
assert git('rev-parse','HEAD').strip()==base and not git('status','--porcelain')
assert (s/'doors/audience-diagnostic-cure-RECHECK-4645.md').read_text().startswith('# PR65 additive ordinary recheck')
branch='codex/reviewed-local-integration-r11';git('switch','-c',branch,base)
sources=['bb61cd084e0a8604e7d5d4635c2ea268266377ed','52e3e4b2e1e2c3e7d5cf1ffd87927e1b02299a1a','a7c9fb0459c94dd180d309213f3d2ad7daab0820','9c875128be99377346803c818cdd4c4a1a7d999d'];picks=[]
for source in sources:
 r=subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','cherry-pick','-x',source],capture_output=True,text=True)
 (out/(source+'.log')).write_text(r.stdout+r.stderr);assert r.returncode==0,(source,r.stdout,r.stderr)
 head=git('rev-parse','HEAD').strip();assert git('rev-parse',head+'^{tree}')==git('rev-parse',source+'^{tree}')
 picks.append({'source':source,'head':head,'numstat':git('show','--format=','--numstat',head),'at':datetime.now(timezone.utc).isoformat()});(out/'progress.json').write_text(json.dumps(picks,indent=2)+'\n')
head=git('rev-parse','HEAD').strip();checks=[]
for label,args in [('map',['python3','-B',str(w/'tools/archmap.py'),'--check']),('all-five',['python3','-B',str(w/'evals/check_landing.py'),'--base',base,'--head',head]),('diff',['git','-C',str(w),'diff','--check',base,head])]:
 tick=time.monotonic();r=subprocess.run(args,cwd=w,capture_output=True,text=True,timeout=60);(out/(label+'.log')).write_text(r.stdout+r.stderr);checks.append({'name':label,'exit':r.returncode,'wall_seconds':time.monotonic()-tick});assert r.returncode==0
assert not git('status','--porcelain')
r={'base':base,'head':head,'tree':git('rev-parse','HEAD^{tree}').strip(),'branch':branch,'picks':picks,'checks':checks,'numstat':git('diff','--numstat',base,head),'shortstat':git('diff','--shortstat',base,head).strip(),'clean':True,'completed':datetime.now(timezone.utc).isoformat(),'scope':'Local composition of independently approved unused diagnostic only. PR66 not included. No fulloracle, E*, admission or external act.'};(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
