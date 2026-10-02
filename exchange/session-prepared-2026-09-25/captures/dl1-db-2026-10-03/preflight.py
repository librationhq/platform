"""Only exact fixture4805 name, port10306 and cached-image metadata."""
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
CAPTURE_ROOT = Path(__file__).resolve().parent
CONFIG = Path('/private/tmp/libration-dl1-integration-20261003/docker-config-preflight-r1')
ENV = {'PATH': '/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin', 'LANG': 'C', 'LC_ALL': 'C',
       'DOCKER_HOST': 'unix:///var/run/docker.sock', 'DOCKER_CONFIG': str(CONFIG)}
COMMANDS = [
 ['/usr/local/bin/docker', 'ps', '-a', '--filter', 'name=^/spine-intake-test-pg-4805$',
  '--format', '{{.ID}}\t{{.Names}}\t{{.Status}}'],
 ['/usr/sbin/lsof', '-nP', '-iTCP:10306', '-sTCP:LISTEN'],
 ['/usr/local/bin/docker', 'image', 'inspect', 'pgvector/pgvector:pg18', '--format',
  '{{.Id}}\t{{json .RepoDigests}}\t{{.Os}}/{{.Architecture}}'],
]
EXPECTED = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def identity(path):
 b=path.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def main():
 if len(sys.argv)!=2 or sys.argv[1] not in ('preflight','after-matrix','after-tenancy'):
  raise SystemExit('exact observation selection required')
 if CONFIG.is_symlink() or list(CONFIG.iterdir()): raise SystemExit('owned Docker config not empty/plain')
 task=CAPTURE_ROOT/sys.argv[1];task.mkdir(exist_ok=False)
 result={'start_utc':utc(),'start_monotonic':time.monotonic(),'env':ENV,'source':identity(Path(__file__)),
         'observations':[],'supported':False,'setup_error_class':None}
 for i,argv in enumerate(COMMANDS if sys.argv[1]=='preflight' else COMMANDS[:1]):
  rec={'argv':argv,'start_utc':utc(),'start_monotonic':time.monotonic(),'native_exit':None,'error_class':None}
  outpath=task/f'{i+1:02d}-stdout.txt';errpath=task/f'{i+1:02d}-stderr.txt'
  with outpath.open('xb') as out,errpath.open('xb') as err:
   try:
    run=subprocess.run(argv,env=ENV,stdout=out,stderr=err,timeout=120)
    rec['native_exit']=run.returncode
   except BaseException as exc:rec['error_class']=type(exc).__name__
  rec.update(end_utc=utc(),end_monotonic=time.monotonic(),stdout=identity(outpath),stderr=identity(errpath))
  if rec['error_class'] is not None:valid=False
  elif i==0:valid=rec['native_exit']==0 and outpath.stat().st_size==0 and errpath.stat().st_size==0
  elif i==1:valid=rec['native_exit']==1 and outpath.stat().st_size==0 and errpath.stat().st_size==0
  else:
   fields=outpath.read_text().strip().split('\t')
   valid=rec['native_exit']==0 and errpath.stat().st_size==0 and len(fields)==3 and fields[0]==EXPECTED and fields[2]=='linux/arm64' and json.loads(fields[1])==['pgvector/pgvector@'+EXPECTED]
  rec['qualified']=valid;result['observations'].append(rec)
  if not valid:break
 result['supported']=len(result['observations'])==(3 if sys.argv[1]=='preflight' else 1) and all(x['qualified'] for x in result['observations'])
 result.update(end_utc=utc(),end_monotonic=time.monotonic())
 with (task/'RESULT.json').open('x') as h:h.write(json.dumps(result,indent=2)+'\n')
 print(json.dumps({'selection':sys.argv[1],'supported':result['supported'],'native_exits':[x['native_exit'] for x in result['observations']],'error_classes':[x['error_class'] for x in result['observations']]},sort_keys=True))
 return 0 if result['supported'] else 1
if __name__=='__main__':raise SystemExit(main())
