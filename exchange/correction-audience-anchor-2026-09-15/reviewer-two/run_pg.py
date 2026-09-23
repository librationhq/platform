import sys
sys.dont_write_bytecode=True
import hashlib,json,socket,subprocess,time,unittest
from candidate_overlay import HERE,ROOT,install
assert not (HERE/'pg-result.json').exists()
sources=install()
from packages.spine.tests import db_util,test_correction_origin as maker,test_confession as existing,test_c1c_uuid_identity as identity
from probes import IndependentOrigin
name=db_util.CONTAINER;label='correction-review-two-20260915-4315'
def names():return subprocess.check_output(['docker','ps','-a','--format','{{.Names}}'],text=True).splitlines()
assert name not in names(),'Assigned worker occupied; no cleanup permitted'
with socket.socket() as sock:sock.bind(('127.0.0.1',9816))
image=subprocess.check_output(['docker','image','inspect',db_util.IMAGE,'--format','{{.Id}}'],text=True).strip()
assert image=='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
def remove():
 r=subprocess.run(['docker','inspect','--format','{{index .Config.Labels "libration.candidate"}}',name],capture_output=True,text=True)
 if r.returncode:return
 assert r.stdout.strip()==label,'Wrong owner: no removal'
 subprocess.run(['docker','rm','-f','-v',name],check=True,capture_output=True)
original=db_util._run
def bounded(*cmd,**kwargs):
 if cmd[:4]==('docker','rm','-f','-v'):
  assert cmd[4]==name;remove();return subprocess.CompletedProcess(cmd,0,b'',b'')
 if cmd[:3]==('docker','run','-d'):
  cmd=list(cmd);cmd[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label','libration.candidate='+label]
  cmd[cmd.index('-p')+1]='127.0.0.1:9816:5432'
 return original(*cmd,**kwargs)
db_util._run=bounded
suite=unittest.defaultTestLoader.loadTestsFromTestCase(IndependentOrigin)
assert suite.countTestCases()==4
suite.addTests(maker.CorrectionOrigin(n) for n in ['test_legacy_hash_is_exact_predecessor_encoding','test_send_refuses_an_actual_anchor_change_before_adapter_work','test_prior_not_campus_c1b_waits_for_governed_g4_selection'])
suite.addTests(existing.Confession(n) for n in ['test_a_HARM_CORRECTION_does_NOT_transmit_through_a_STOP','test_the_SUPPRESSED_confession_OPENS_the_restore_reach_task'])
suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(identity.C1cUuidIdentity));assert suite.countTestCases()==11
started=time.monotonic()
try:
 print('Independent correction reviewer2:',sys.version,'PG image',image,'owned4315/9816',flush=True)
 result=unittest.TextTestRunner(verbosity=2).run(suite)
finally:
 remove();assert name not in names();print('Owned worker4315 absent; label-checked container and anonymous-volume cleanup.',flush=True)
m=json.loads((HERE.parent/'source-manifest.json').read_text())
for n,p in sources.items():assert hashlib.sha256(p.read_bytes()).hexdigest()==m['files'][n]['candidate_sha256'],n
report={'methods':result.testsRun,'own_methods':4,'selected_controls':7,'failures':len(result.failures),'errors':len(result.errors),'elapsed_seconds':round(time.monotonic()-started,3),'python':sys.version,'image':image,'worker':4315,'loopback_port':9816,'cleanup':'owned worker4315 absent','runtime_hashes':{n:hashlib.sha256(p.read_bytes()).hexdigest() for n,p in sources.items()}}
(HERE/'pg-result.json').write_text(json.dumps(report,indent=2)+'\n')
raise SystemExit(0 if result.wasSuccessful() else 1)
