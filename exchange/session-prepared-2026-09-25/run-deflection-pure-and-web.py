*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,os,json,signal,time
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');base='173274fc65f5319a55b01d853965445498bf4ca2';head='76ba356a48290a665aaa9a988f574b219e00e9ba';folder=s/'deflection-channel-pure-web-r1';folder.mkdir(exist_ok=False)
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
assert git('rev-parse','HEAD')==head and not git('status','--porcelain')
target=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules');link=w/'web/node_modules';assert not link.exists() and not link.is_symlink() and target.is_dir() and not target.is_symlink()
for name in ['package.json','package-lock.json']:assert (w/'web'/name).read_bytes()==(target.parent/name).read_bytes()
for d in [w,w/'web']:
 for name in ['.env','.env.local','.env.test','.env.test.local']:assert not (d/name).exists(),'environment file present; do not run automatic env loader'
commands=[('pure-guards',['python3','-B','-m','unittest','-v',*[f'packages.spine.tests.{n}' for n in ['test_archmap','test_fictional_register','test_console_lexicon','test_console_design','test_tenancy_guard.CensusDetectionTest']]],w),('all-five',['python3','-B','evals/check_landing.py','--base',base,'--head',head],w),('diff',['git','-C',str(w),'diff','--check',base,head],w),('vitest',[str(link/'.bin/vitest'),'run'],w/'web')]
rows=[];link.symlink_to(target,target_is_directory=True)
try:
 for label,argv,cwd in commands:
  d=folder/label;d.mkdir();started=datetime.now(timezone.utc).isoformat();tick=time.monotonic();p=subprocess.Popen(argv,cwd=cwd,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',SPINE_TEST_WORKER='82'),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);timed_out=False
  try:out,err=p.communicate(timeout=300)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(p.pid,signal.SIGTERM)
   try:out,err=p.communicate(timeout=10)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=10)
  try:os.killpg(p.pid,0);gone=False
  except ProcessLookupError:gone=True
  (d/'stdout.txt').write_text(out);(d/'stderr.txt').write_text(err);row={'label':label,'argv':argv,'started':started,'finished':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-tick,'pid':p.pid,'exit':p.returncode,'reaped':p.poll() is not None,'group_gone':gone,'timeout':timed_out};(d/'result.json').write_text(json.dumps(row,indent=2)+'\n');rows.append(row);assert gone and not timed_out
finally:
 assert link.is_symlink() and link.resolve()==target;link.unlink()
r={'source':head,'commands':rows,'owned_link_removed':not link.exists() and not link.is_symlink(),'real_target_retained':target.is_dir() and not target.is_symlink(),'source_unchanged':git('rev-parse','HEAD')==head and not git('status','--porcelain'),'no_database_scope':'only CensusDetectionTest of tenancy module, no DB class or resource command'};(folder/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));raise SystemExit(0 if all(x['exit']==0 for x in rows) else 1)
