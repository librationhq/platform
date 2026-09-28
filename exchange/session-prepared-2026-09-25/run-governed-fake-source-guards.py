*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import os,subprocess,signal,time,json
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');head='5812028b06d3aaf058dcfaba2546aff80d535894';root=s/'governed-fake-source-guards-r1';root.mkdir(exist_ok=False)
g=lambda *a:subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
assert g('rev-parse','HEAD')==head and not g('status','--porcelain')
commands=[('guards',['python3','-B','-m','unittest','-v','packages.spine.tests.test_suite_integrity','packages.spine.tests.test_archmap','packages.spine.tests.test_fictional_register','packages.spine.tests.test_tenancy_guard.CensusDetectionTest']),('all-five',['python3','-B','evals/check_landing.py','--base','76ba356a48290a665aaa9a988f574b219e00e9ba','--head',head]),('diff',['git','-C',str(w),'diff','--check','76ba356a',head])]
rows=[]
for label,argv in commands:
 d=root/label;d.mkdir();start=datetime.now(timezone.utc).isoformat();tick=time.monotonic();p=subprocess.Popen(argv,cwd=w,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);timed=False
 try:out,err=p.communicate(timeout=180)
 except subprocess.TimeoutExpired:
  timed=True;os.killpg(p.pid,signal.SIGTERM)
  try:out,err=p.communicate(timeout=5)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=5)
 try:os.killpg(p.pid,0);gone=False
 except ProcessLookupError:gone=True
 (d/'stdout.txt').write_text(out);(d/'stderr.txt').write_text(err);r={'label':label,'argv':argv,'started':start,'finished':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-tick,'exit':p.returncode,'reaped':p.poll() is not None,'group_gone':gone,'timeout':timed};(d/'result.json').write_text(json.dumps(r,indent=2)+'\n');rows.append(r);assert gone and not timed
r={'source':head,'commands':rows,'source_unchanged':g('rev-parse','HEAD')==head and not g('status','--porcelain'),'scope':'Static source/collection/tenancy-census tests only; no DB classes, SQLite runtime, web/build or external action'};(root/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));raise SystemExit(0 if all(x['exit']==0 for x in rows) else 1)
