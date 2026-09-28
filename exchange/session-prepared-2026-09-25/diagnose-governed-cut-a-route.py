*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,sys,subprocess,hashlib
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');sys.dont_write_bytecode=True;sys.path.insert(0,str(w))
assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()=='c13bb387248c1186b22d59678912c06074270138'
assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain']).strip()
from packages.spine.api.app import app
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.routing import Match
path='/api/console/emergency-handoff/artifacts'
scope={'type':'http','method':'POST','path':path,'root_path':'','headers':[],'query_string':b''}
matched=[]
for route in app.router.routes:
 match,_=route.matches(scope)
 if match is not Match.NONE:matched.append({'path':getattr(route,'path',None),'match':match.name,'type':type(route).__name__,'methods':sorted(getattr(route,'methods',[]) or [])})
assert matched==[{'path':'/{spa_path:path}','match':'PARTIAL','type':'APIRoute','methods':['GET']}],matched
client=TestClient(app);real=client.post(path,json={});client.close()
private=FastAPI();private.router.routes=[r for r in app.router.routes if getattr(r,'path',None)!='/{spa_path:path}']
client=TestClient(private);control=client.post(path,json={});client.close()
assert real.status_code==405 and control.status_code==404
r={'hypothesis':'GET-only SPA fallback is the sole partial match for missing POST producer; its machine-prefix404 is unreachable for POST.','actual_matches':matched,'real_app_status':real.status_code,'real_app_body':real.json(),'private_omit_only_catchall_status':control.status_code,'private_omit_only_catchall_body':control.json(),'source':'c13bb387248c1186b22d59678912c06074270138','limits':'No auth/DB call, middleware change or product mutation; private route-list control only. Real authenticated request is independently recorded in Cut-A run. No missing-producer implementation or post201 assertion coverage claimed.'}
assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain']).strip()
(s/'governed-cut-a-route-diagnosis.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
