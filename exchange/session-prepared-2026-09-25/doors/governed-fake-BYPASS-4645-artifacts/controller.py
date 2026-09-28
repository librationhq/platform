*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,os,json,time,signal,hashlib
A=Path(__file__).resolve().parent;W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
paths=['packages/spine/triage/handoff_fake.py','packages/spine/tests/test_governed_handoff_races.py']
def hashes():return {p:hashlib.sha256((W/p).read_bytes()).hexdigest() for p in paths}
before=hashes();assert list(before.values())==['3d1ecd30d9db5bcce0f88137600c72be63e628888187a6557c360ed47e5e4ee7','538c955ec2285c5ebbd968853c0ce9a46f2e1ef15d392c55c559c2c65784ac3e']
argv=['/opt/homebrew/opt/python@3.14/bin/python3.14','-B',str(A/'probe.py')];start=time.monotonic();p=subprocess.Popen(argv,cwd=W,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);timed=False
try:out,err=p.communicate(timeout=120)
except subprocess.TimeoutExpired:
 timed=True;os.killpg(p.pid,signal.SIGTERM)
 try:out,err=p.communicate(timeout=5)
 except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=5)
try:os.killpg(p.pid,0);gone=False
except ProcessLookupError:gone=True
(A/'stdout.txt').write_text(out);(A/'stderr.txt').write_text(err)
r={'argv':argv,'pid':p.pid,'returncode':p.returncode,'timeout':timed,'elapsed_seconds':time.monotonic()-start,'reaped':p.poll() is not None,'process_group_absent':gone,'source_before':before,'source_after':hashes(),'fixture_entries_after':[str(x) for x in (A/'fixtures').iterdir()] if (A/'fixtures').exists() else None}
(A/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));print(out);print(err);assert gone and not timed and p.returncode==0 and before==hashes() and r['fixture_entries_after']==[]
