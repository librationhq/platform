*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,os,time,signal
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');head='5812028b06d3aaf058dcfaba2546aff80d535894'
def g(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
assert g('rev-parse','HEAD')==head and not g('status','--porcelain')
outdir=s/'governed-fake-pure-r1';outdir.mkdir(exist_ok=False);fixtures=outdir/'fixtures';fixtures.mkdir()
argv=['python3','-B','-m','unittest','-v','packages.spine.tests.test_governed_handoff_races.GovernedFakeReceiptTest']
start=datetime.now(timezone.utc).isoformat();tick=time.monotonic();env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(fixtures))
p=subprocess.Popen(argv,cwd=w,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);timed=False
try:out,err=p.communicate(timeout=60)
except subprocess.TimeoutExpired:
 timed=True;os.killpg(p.pid,signal.SIGTERM)
 try:out,err=p.communicate(timeout=5)
 except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=5)
try:os.killpg(p.pid,0);gone=False
except ProcessLookupError:gone=True
(outdir/'stdout.txt').write_text(out);(outdir/'stderr.txt').write_text(err)
r={'source':head,'started':start,'finished':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-tick,'argv':argv,'exit':p.returncode,'timeout':timed,'reaped':p.poll() is not None,'group_gone':gone,'fixture_root_empty':not any(fixtures.iterdir()),'source_clean':not g('status','--porcelain'),'source_unchanged':g('rev-parse','HEAD')==head,'limits':'Pure SQLite fixture controls and one intentional childexit; no PostgreSQL/worker/human/proof-authority or universal hostloss claim'}
(outdir/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(err);print(json.dumps(r,indent=2))
assert not timed and gone and r['fixture_root_empty'] and r['source_clean'] and r['source_unchanged']
raise SystemExit(p.returncode)
