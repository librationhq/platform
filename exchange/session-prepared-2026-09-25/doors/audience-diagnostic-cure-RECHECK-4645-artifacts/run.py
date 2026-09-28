*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import json
from pathlib import Path
import subprocess
import sys
import time
from datetime import datetime,timezone
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'audience-diagnostic-source-DOOR-4645-artifacts'
ROOT=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
jobs=[('module',[sys.executable,'-B','-m','unittest','-v','packages.spine.tests.test_audience_delta']),('original-18',[sys.executable,'-B',str(OLD/'probes.py')]),('original-deletion',[sys.executable,'-B',str(OLD/'deletion-probes.py')]),('bindings',[sys.executable,'-B',str(HERE/'binding-probes.py')])]
results=[]
for name,argv in jobs:
    t=time.monotonic();p=subprocess.Popen(argv,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE);timeout=False
    try:out,err=p.communicate(timeout=60)
    except subprocess.TimeoutExpired:
        timeout=True;p.kill();out,err=p.communicate(timeout=5)
    (HERE/(name+'.stdout')).write_bytes(out);(HERE/(name+'.stderr')).write_bytes(err)
    results.append(dict(name=name,argv=argv,pid=p.pid,exit=p.returncode,wall_seconds=time.monotonic()-t,timed_out=timeout,direct_child_reaped=p.poll() is not None,finished_utc=datetime.now(timezone.utc).isoformat()))
(HERE/'runtime.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2))
