*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import json
import pathlib
import subprocess
import sys
import time
from datetime import datetime, timezone

HERE=pathlib.Path(__file__).resolve().parent
ROOT=pathlib.Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
results=[]
for name, argv in [('new-module',[sys.executable,'-B','-m','unittest','-v','packages.spine.tests.test_audience_delta']),('literal-probes',[sys.executable,'-B',str(HERE/'probes.py')])]:
    start=time.monotonic()
    p=subprocess.Popen(argv,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    timeout=False
    try: out,err=p.communicate(timeout=60)
    except subprocess.TimeoutExpired:
        timeout=True
        p.kill()
        out,err=p.communicate(timeout=5)
    (HERE/(name+'.stdout')).write_bytes(out)
    (HERE/(name+'.stderr')).write_bytes(err)
    results.append(dict(name=name,argv=argv,cwd=str(ROOT),pid=p.pid,returncode=p.returncode,timed_out=timeout,wall_seconds=time.monotonic()-start,direct_child_reaped=p.poll() is not None,finished_utc=datetime.now(timezone.utc).isoformat()))
(HERE/'runtime-results.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2))
