*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,os,sys
w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform')
t=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules')
def git(*args):return subprocess.check_output(['git','-C',str(w),*args],text=True).strip()
expected=(Path(__file__).parent/'local-integration-r5-head.txt').read_text().strip()
assert git('rev-parse','HEAD')==expected
assert not git('status','--porcelain')
for name in ['package.json','package-lock.json']:
 assert (w/'web'/name).read_bytes()==(t.parent/name).read_bytes(),name
for worker in [1,2,3,4,5,6,7000]:
 name=f'spine-intake-test-pg-{worker}'
 result=subprocess.run(['docker','container','inspect',name],capture_output=True,text=True)
 assert result.returncode and 'No such container' in result.stderr,(name,result.stderr)
link=w/'web/node_modules';assert not link.exists() and not link.is_symlink();assert t.is_dir()
link.symlink_to(t,target_is_directory=True)
print(f'Exact source {expected}; package and lock bytes match; workers1-6/7000 absent; owned temporary dependency link prepared.',flush=True)
try:
 result=subprocess.run([sys.executable,'evals/run_evals.py'],cwd=w,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
finally:
 assert link.is_symlink() and link.resolve()==t
 link.unlink()
 print('Removed only owned temporary dependency link; target retained.',flush=True)
 print('Final tracked source status',repr(git('status','--porcelain')),flush=True)
sys.exit(result.returncode)
