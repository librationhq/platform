from bootstrap import HERE,ROOT,sources,sha,db_util
import json,socket,subprocess,sys,unittest
IMAGE='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
NAME=db_util.CONTAINER;assert NAME=='spine-intake-test-pg-4313' and db_util.PORT==9814
LABEL='quarantine-v2-independent-server-two-20260915-4313'
assert not (HERE/'pg-result.json').exists()
def docker(*cmd):return subprocess.run(['docker',*cmd],check=True,capture_output=True,text=True)
def names():return docker('ps','-a','--format','{{.Names}}').stdout.splitlines()
assert NAME not in names(),'Assigned worker occupied'
with socket.socket() as sock:sock.bind(('127.0.0.1',9814))
assert docker('image','inspect',IMAGE,'--format','{{.Id}}').stdout.strip()==IMAGE
db_util.IMAGE=IMAGE
owned=False;events=[]
def remove():
 global owned
 if not owned:return
 assert docker('inspect','--format','{{index .Config.Labels "libration.candidate"}}',NAME).stdout.strip()==LABEL
 docker('rm','-f','-v',NAME);owned=False;events.append('label-checked removal with volumes')
raw=db_util._run
def bounded(*cmd,**kw):
 global owned
 if cmd[:4]==('docker','rm','-f','-v'):
  assert cmd[4:]==(NAME,);remove();return subprocess.CompletedProcess(cmd,0,b'',b'')
 if cmd[:3]==('docker','run','-d'):
  assert NAME not in names()
  cmd=list(cmd);cmd[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label','libration.candidate='+LABEL]
  cmd[cmd.index('-p')+1]='127.0.0.1:9814:5432'
  r=raw(*cmd,**kw)
  if r.returncode==0:owned=True;events.append('created '+NAME)
  return r
 return raw(*cmd,**kw)
db_util._run=bounded
import probes,importlib.util
spec=importlib.util.spec_from_file_location('red_replay',HERE/'red-replay.py')
replay=importlib.util.module_from_spec(spec);spec.loader.exec_module(replay)
assert sha(HERE/'red-replay.py')=='90bb954fd0a32c00ecb36ce88ae63d02eb319e4a0b585c5c19a0e0f99ee50c98'
suite=unittest.TestSuite([replay.IndependentQuarantine('test_non_string_private_claims_do_not_escape_validation_details')])
suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(probes))
assert suite.countTestCases()==4
bindings={str(p.relative_to(ROOT)):sha(p) for p in sources.values()}
bindings.update({str(p.relative_to(ROOT)):sha(p) for p in db_util.MIGRATIONS})
bindings.update({str(p.relative_to(ROOT)):sha(p) for p in (HERE/'bootstrap.py',HERE/'probes.py',HERE/'red-replay.py',HERE/'run.py')})
(HERE/'pg-inputs.json').write_text(json.dumps(bindings,indent=2)+'\n')
result=None
try:
 print('Independent four methods; Python',sys.version,'image',IMAGE,flush=True)
 result=unittest.TextTestRunner(verbosity=2).run(suite)
finally:
 remove();absent=NAME not in names();assert absent
 print('Owned worker4313 absent after label-checked cleanup.',flush=True)
 record=dict(methods=result.testsRun if result else 0,ok=result.wasSuccessful() if result else False,events=events,absent_after=absent,python=sys.version,image=IMAGE,
 errors=[(str(t),s) for t,s in result.errors] if result else [],failures=[(str(t),s) for t,s in result.failures] if result else [])
 (HERE/'pg-result.json').write_text(json.dumps(record,indent=2)+'\n')
raise SystemExit(0 if result and result.wasSuccessful() else 1)
