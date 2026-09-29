from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,signal,subprocess,sys,time
s=Path(__file__).parent
cmd=[sys.executable,'-I',str(s/'handoff-timing-control-model.py')]
start=datetime.now(timezone.utc).isoformat();clock=time.monotonic()
p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
timeout=False
try:out,err=p.communicate(timeout=30)
except subprocess.TimeoutExpired:
    timeout=True;os.killpg(p.pid,signal.SIGTERM)
    try:out,err=p.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=5)
(s/'handoff-timing-control-model.stdout').write_bytes(out)
(s/'handoff-timing-control-model.stderr').write_bytes(err)
try:os.killpg(p.pid,0);absent=False
except ProcessLookupError:absent=True
r={'started_at':start,'finished_at':datetime.now(timezone.utc).isoformat(),'seconds':time.monotonic()-clock,'argv':cmd,'pid':p.pid,'exit':p.returncode,'timeout':timeout,'process_reaped':p.poll() is not None,'process_group_absent':absent,'stdout_sha256':hashlib.sha256(out).hexdigest(),'stderr_sha256':hashlib.sha256(err).hexdigest(),'scope':'stdlib-only exact witness control flow; no project imports, DB/SQLite/network/fixtures'}
(s/'handoff-timing-control-model.run.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2));print(out.decode());print(err.decode())
assert not timeout and p.returncode==0 and absent
