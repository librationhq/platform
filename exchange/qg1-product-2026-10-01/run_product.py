import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

root = Path('/Users/deepankerseth/.codex/worktrees/qg1-session-guard/Libration AI Platform')
evidence = root / 'exchange/qg1-product-2026-10-01'
evidence.mkdir(parents=True, exist_ok=True)
label, kind, *targets = sys.argv[1:]
if kind == 'python':
    cmd = ['/opt/homebrew/opt/python@3.14/bin/python3.14', '-m', 'unittest', *targets]
    cwd = root
elif kind == 'web':
    cmd = [str(root/'web/node_modules/.bin/vitest'), 'run', 'src/console/ConsoleShell.test.tsx', '--reporter=verbose']
    cwd = root/'web'
elif kind == 'typecheck':
    cmd = [str(root/'web/node_modules/.bin/tsc'), '-b', '--noEmit']
    cwd = root/'web'
else:
    raise SystemExit('unknown bounded runner mode')
manifest=json.loads((root/'exchange/qg1-witness-2026-10-01/source-manifest.json').read_text())
paths=list(manifest['source'])+list(manifest['product_and_session'])
hashes={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths}
start=datetime.datetime.now(datetime.timezone.utc).isoformat()
clock=time.monotonic()
cleanup=None
try:
    proc=subprocess.run(cmd,cwd=cwd,env=dict(os.environ,SPINE_TEST_WORKER='220',PYTHONDONTWRITEBYTECODE='1'),capture_output=True,text=True,timeout=240)
    code=proc.returncode
    output=proc.stdout+'\n'+proc.stderr
except subprocess.TimeoutExpired:
    code=124
    output='FINITE 240-second bound exhausted: FAILURE'
finally:
    if kind=='python' and any('test_console_route_guard' not in t and 'test_capability_ledger' not in t and 'test_archmap' not in t for t in targets):
        cleanup=subprocess.run(['docker','rm','-f','-v','spine-intake-test-pg-220'],capture_output=True,text=True,timeout=30)
# Drop whole contact/provider-bearing lines before output or evidence persistence.
safe=[]
for line in output.splitlines():
    if re.search(r'\+\d|\b555|[\w.+-]+@[\w.-]+|(?:twilio|sendgrid)|sk-|\b\d{3}[- .]\d{3}[- .]\d{4}\b',line,re.I):
        safe.append('[contact/provider-bearing output line omitted]')
    else:
        safe.append(line)
record={'command':cmd,'cwd':str(cwd),'worker':220,'bound_seconds':240,'source_sha256':hashes,'start':start,'end':datetime.datetime.now(datetime.timezone.utc).isoformat(),'duration_seconds':round(time.monotonic()-clock,3),'exit':code,'cleanup_exit':None if cleanup is None else cleanup.returncode,'output':'\n'.join(safe)}
(evidence/(label+'.json')).write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:v for k,v in record.items() if k not in ('output','source_sha256')}))
print('\n'.join(l for l in safe if any(w in l for w in ['FAIL:', 'ERROR:', 'AssertionError:', 'FAILED (', 'Ran ', 'Test Files', 'Tests ', 'Duration ', 'Error:', 'Refused:']))[-5000:])
