*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,os,signal,time,json,hashlib
A=Path(__file__).resolve().parent;W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');rows=[]
paths=['packages/spine/triage/handoff_fake.py','packages/spine/tests/test_governed_handoff_races.py','ARCHITECTURE_MAP.md']
def hashes():return {p:hashlib.sha256((W/p).read_bytes()).hexdigest() for p in paths}
before=hashes()
for mode in ('baseline','mutant'):
 argv=['/opt/homebrew/opt/python@3.14/bin/python3.14','-B',str(A/'probe.py'),mode];start=time.monotonic();p=subprocess.Popen(argv,cwd=W,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);timed=False
 try:out,err=p.communicate(timeout=20)
 except subprocess.TimeoutExpired:
  timed=True;os.killpg(p.pid,signal.SIGTERM)
  try:out,err=p.communicate(timeout=3)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=3)
 try:os.killpg(p.pid,0);gone=False
 except ProcessLookupError:gone=True
 (A/(mode+'.stdout.txt')).write_text(out);(A/(mode+'.stderr.txt')).write_text(err)
 row={'mode':mode,'argv':argv,'pid':p.pid,'exit_code':p.returncode,'elapsed_seconds':time.monotonic()-start,'timeout':timed,'reaped':p.poll() is not None,'group_absent':gone};rows.append(row)
 (A/'runtime.json').write_text(json.dumps({'runs':rows,'source_before':before,'source_after':hashes()},indent=2)+'\n')
 print(json.dumps(row));print(out);print(err);assert p.returncode==0 and gone and not timed
assert hashes()==before
