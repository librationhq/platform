*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,sys,os,json,hashlib,time,signal,shutil
A=Path(__file__).parent;R=A/'runtime-r1';R.mkdir();F=R/'fixtures';F.mkdir();W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');H='5812028b06d3aaf058dcfaba2546aff80d535894'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args]).decode().strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert git('rev-parse','HEAD')==H and not git('status','--porcelain')
paths=['packages/spine/triage/handoff_fake.py','packages/spine/tests/test_governed_handoff_races.py','packages/spine/tests/test_governed_handoff.py','ARCHITECTURE_MAP.md']
hashes={p:sha(W/p) for p in paths};assert hashes[paths[0]]=='3d1ecd30d9db5bcce0f88137600c72be63e628888187a6557c360ed47e5e4ee7'
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(W),TMPDIR=str(F),TMP=str(F),TEMP=str(F))
argv=[sys.executable,'-B',str(A/'probe.py'),str(R)]
record={'source':H,'tree':git('rev-parse','HEAD^{tree}'),'source_hashes':hashes,'argv':argv,'cwd':str(W),'fixture_parent':str(F),'outer_deadline_seconds':180,'nested_deadline_seconds':15,'probe_sha256':sha(A/'probe.py'),'controller_sha256':sha(Path(__file__)),'runtime_scope':'pure SQLite only; no PostgreSQL/Docker/network'}
(R/'preflight.json').write_text(json.dumps(record,indent=2)+'\n')
started=time.monotonic();timedout=False
with (R/'stdout.txt').open('wb') as out,(R/'stderr.txt').open('wb') as err:
 p=subprocess.Popen(argv,cwd=W,env=env,stdout=out,stderr=err,start_new_session=True)
 try:p.wait(timeout=180)
 except subprocess.TimeoutExpired:timedout=True;os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
def gone():
 try:os.killpg(p.pid,0);return False
 except ProcessLookupError:return True
initial_gone=gone()
if not initial_gone:
 os.killpg(p.pid,signal.SIGKILL)
 for _ in range(100):
  if gone():break
  time.sleep(.02)
remaining=[str(x.relative_to(F)) for x in F.rglob('*')];cleanup=[]
for x in list(F.iterdir()):
 if x.is_dir() and not x.is_symlink():shutil.rmtree(x)
 else:x.unlink()
 cleanup.append(str(x))
record.update(pid=p.pid,returncode=p.returncode,reaped=p.poll() is not None,timeout=timedout,elapsed_seconds=time.monotonic()-started,group_gone_after_child=initial_gone,group_gone_final=gone(),fixture_entries_after_tests=remaining,owned_cleanup_paths=cleanup,fixture_parent_exists=F.is_dir(),fixture_parent_empty=not any(F.iterdir()),source_unchanged=all(sha(W/n)==v for n,v in hashes.items()),head_unchanged=git('rev-parse','HEAD')==H,source_status_after=git('status','--porcelain'))
(R/'result.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
assert record['reaped'] and record['group_gone_final'] and record['fixture_parent_empty'] and record['source_unchanged'] and not record['source_status_after']
