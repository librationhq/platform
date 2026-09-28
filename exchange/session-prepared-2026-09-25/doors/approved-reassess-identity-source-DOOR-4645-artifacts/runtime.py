*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from datetime import datetime,timezone
HERE=Path(__file__).resolve().parent
ROOT=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
NAME='spine-intake-test-pg-82'; PORT=5583
commands=[]
def run(argv):
    r=subprocess.run(argv,capture_output=True,text=True,timeout=30)
    commands.append(dict(argv=argv,exit=r.returncode,stdout=r.stdout,stderr=r.stderr))
    (HERE/'resource-commands.json').write_text(json.dumps(commands,indent=2)+'\n')
    return r
def absent(r,word):return r.returncode!=0 and word in r.stderr.lower()
pre=run(['docker','inspect',NAME]);assert absent(pre,'no such object'),pre.stderr
image=run(['docker','image','inspect','pgvector/pgvector:pg18']);assert image.returncode==0,image.stderr
with socket.socket() as sock:sock.bind(('127.0.0.1',PORT))
(HERE/'preflight.json').write_text(json.dumps(dict(name=NAME,name_absent=True,port=PORT,port_free=True,image_id=json.loads(image.stdout)[0]['Id'],time=datetime.now(timezone.utc).isoformat()),indent=2)+'\n')
argv=[sys.executable,'-B',str(HERE/'runtime-child.py')]
env=dict(os.environ,SPINE_TEST_WORKER='82',PYTHONDONTWRITEBYTECODE='1')
t=time.monotonic();p=subprocess.Popen(argv,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);timed=False
try:out,err=p.communicate(timeout=600)
except subprocess.TimeoutExpired:
    timed=True;p.kill();out,err=p.communicate(timeout=10)
(HERE/'runtime.stdout').write_bytes(out);(HERE/'runtime.stderr').write_bytes(err)
runtime=dict(argv=argv,pid=p.pid,exit=p.returncode,wall_seconds=time.monotonic()-t,timed_out=timed,direct_child_reaped=p.poll() is not None)
(HERE/'pre-cleanup.json').write_text(json.dumps(runtime,indent=2)+'\n')
acquired=json.loads((HERE/'acquired.json').read_text()) if (HERE/'acquired.json').exists() else []
closure=[]
for item in acquired:
    r=run(['docker','inspect',item['id']])
    if r.returncode==0:
        obj=json.loads(r.stdout)[0]
        assert obj['Created']==item['created'] and obj['Name']=='/'+NAME
        rm=run(['docker','rm','-f','-v',item['id']]);assert rm.returncode==0,rm.stderr
        r=run(['docker','inspect',item['id']])
    assert absent(r,'no such object'),r.stderr
    closure.append(dict(kind='container',id=item['id'],absent=True))
    for v in item['volumes']:
        r=run(['docker','volume','inspect',v]);assert absent(r,'no such volume'),r.stderr
        closure.append(dict(kind='volume',id=v,absent=True))
r=run(['docker','inspect',NAME]);assert absent(r,'no such object'),r.stderr
with socket.socket() as sock:sock.bind(('127.0.0.1',PORT))
runtime.update(acquired=acquired,closure=closure,name_absent=True,port_free=True,completed_utc=datetime.now(timezone.utc).isoformat())
(HERE/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
print(json.dumps(runtime,indent=2));print(err.decode())
