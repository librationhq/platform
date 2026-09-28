*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,os,sys,json,time,signal,shutil
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');target=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules');head='f50ff788f53d5e7f6a6b4d3822edc3cf342ac4f1'
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
assert git('rev-parse','HEAD')==head and not git('status','--porcelain')
out=s/'ledger-cutoff-predecessor-red-r1';assert not out.exists();out.mkdir()
for name in ('package.json','package-lock.json'):assert (w/'web'/name).read_bytes()==(target.parent/name).read_bytes()
link=w/'web/node_modules';assert not link.exists() and not link.is_symlink() and target.is_dir() and not target.is_symlink()
node=shutil.which('node');assert node and (target/'vitest/vitest.mjs').is_file()
argv=[node,str(w/'web/node_modules/vitest/vitest.mjs'),'run','src/console/Ledger.test.tsx','-t','PR77.*(keeps the exact|shows a cutoff-empty|returns to current mode)','--reporter=verbose']
record={'source':head,'argv':argv,'node_version':subprocess.check_output([node,'--version'],text=True).strip(),'started':datetime.now(timezone.utc).isoformat(),'scope':'Three new UI boundary witnesses on unchanged component; no DB/network/install. Entire old test prefix unchanged.'}
(out/'invocation.json').write_text(json.dumps(record,indent=2)+'\n');tick=time.monotonic();link.symlink_to(target,target_is_directory=True)
child=None;timed_out=False
try:
 with (out/'stdout.txt').open('w') as stdout,(out/'stderr.txt').open('w') as stderr:
  child=subprocess.Popen(argv,cwd=w/'web',env=dict(os.environ,CI='1',NO_COLOR='1'),stdout=stdout,stderr=stderr,start_new_session=True)
  (out/'child.json').write_text(json.dumps({'pid':child.pid,'pgid':child.pid,'started':record['started']},indent=2)+'\n')
  try:code=child.wait(timeout=180)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(child.pid,signal.SIGTERM)
   try:code=child.wait(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait(timeout=5)
 try:os.killpg(child.pid,0);group_gone=False
 except ProcessLookupError:group_gone=True
finally:
 assert child is not None and child.poll() is not None,'do not unlink dependencies while owned child still runs'
 assert link.is_symlink() and link.resolve()==target;link.unlink()
result={'source':head,'started':record['started'],'finished':datetime.now(timezone.utc).isoformat(),'child_returncode':code,'reaped':child.poll() is not None,'timed_out':timed_out,'owned_process_group_gone':group_gone,'wall_seconds':time.monotonic()-tick,'owned_link_removed':not link.exists() and not link.is_symlink(),'real_dependency_target_retained':target.is_dir() and not target.is_symlink(),'source_clean':not git('status','--porcelain'),'limits':'One owned process group; no arbitrary escaped descendant or host-loss guarantee.'}
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
raise SystemExit(code if not timed_out and group_gone else 2)
