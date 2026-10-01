import subprocess,time,datetime,os,re,json,sys,hashlib
from pathlib import Path
root=Path('/Users/deepankerseth/.codex/worktrees/qg1-session-guard/Libration AI Platform')
evidence=root/'exchange/qg1-witness-2026-10-01';evidence.mkdir(parents=True,exist_ok=True)
name=sys.argv[1];args=sys.argv[2:]
cmd=([str(root/'web/node_modules/.bin/vitest'),'run','src/console/ConsoleShell.test.tsx','--reporter=verbose'] if name.startswith('W5') else [sys.executable,'-m','unittest',*args])
sources={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [root/f for f in ['packages/spine/tests/test_console_route_guard.py','packages/spine/tests/test_session.py','packages/spine/tests/test_api.py','packages/spine/tests/test_console_notices.py','packages/spine/tests/test_console_ledger.py','packages/spine/tests/test_full_loop_rehearsal.py','packages/spine/tests/test_journey_1_member_reports.py','packages/spine/tests/test_journey_3_recipient_guided.py','web/src/console/ConsoleShell.test.tsx']]}
start=datetime.datetime.now(datetime.timezone.utc).isoformat();clock=time.monotonic()
env=dict(os.environ,SPINE_TEST_WORKER='219',PYTHONDONTWRITEBYTECODE='1')
try:
 p=subprocess.run(cmd,cwd=root/'web' if name.startswith('W5') else root,env=env,capture_output=True,text=True,timeout=240)
 code=p.returncode;out=p.stdout+'\n'+p.stderr
except subprocess.TimeoutExpired:
 code=124;out='FINITE 240-second bound exhausted: FAILURE'
finally:
 cleanup=subprocess.run(['docker','rm','-f','-v','spine-intake-test-pg-219'],capture_output=True,text=True,timeout=30)
# Never expose contact-bearing payloads; remove rather than print their literal.
lines=[]
for l in out.splitlines():
 if re.search(r'\+\d|\b555|[\w.+-]+@[\w.-]+|twilio|sendgrid|sk-',l,re.I):l='[contact/provider-bearing output line redacted]'
 lines.append(l)
out='\n'.join(lines)
record={'command':cmd,'source_sha256':sources,'start':start,'end':datetime.datetime.now(datetime.timezone.utc).isoformat(),'duration_seconds':round(time.monotonic()-clock,3),'exit':code,'cleanup_exit':cleanup.returncode,'output':out}
(evidence/(name+'.json')).write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:v for k,v in record.items() if k!='output'}))
print('\n'.join(l for l in out.splitlines() if any(w in l for w in ['FAIL:', 'ERROR:', 'AssertionError:', 'FAILED (', 'Ran ', 'Test Files', 'Tests ', 'Duration ', ' ✓ ', ' × ', 'expected ', 'Error:']))[-6000:])
