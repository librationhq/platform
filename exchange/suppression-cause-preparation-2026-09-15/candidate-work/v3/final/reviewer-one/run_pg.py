"""Owned worker4304 only; actual local PG18, no pulls, no external services."""
import argparse,hashlib,importlib.util,json,os,socket,subprocess,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[5]
SUBJECT=HERE.parent
parser=argparse.ArgumentParser()
parser.add_argument('--baseline',action='store_true')
parser.add_argument('--compatibility',action='store_true')
parser.add_argument('--cancellations-only',action='store_true')
parser.add_argument('--capture',required=True,help='New evidence basename inside this packet')
a=parser.parse_args()
assert a.capture and all(c.isalnum() or c in '-_' for c in a.capture)
target=HERE/(a.capture+'-bindings.json')
if target.exists():raise SystemExit('Evidence capture already exists; choose a new name')
WORKER=4304;PORT=9805;CONTAINER='spine-intake-test-pg-4304';LABEL='suppression-cause-v3-reviewer-one-2026-09-15'
assert ROOT.name=='Libration AI Platform'
sys.path.insert(0,str(ROOT));sys.dont_write_bytecode=True
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.environ['SPINE_TEST_WORKER']=str(WORKER)
os.environ['SPINE_DATABASE_URL']=f'postgresql://postgres:test@127.0.0.1:{PORT}/postgres'
os.environ['SPINE_SESSION_SECRET']='fictional-suppression-review-secret'
os.environ['SPINE_PAGE_BASE_URL']='https://notice.example.edu'
for name,item in json.loads((SUBJECT/'base-manifest.json').read_text()).items():
 assert hashlib.sha256(Path(item['source']).read_bytes()).hexdigest()==item['sha256'],name
life=ROOT/'exchange/r6-holds-review-binding-2026-09-14/files/packages/spine/notify/lifecycle.py'
assert hashlib.sha256(life.read_bytes()).hexdigest()=='d40c8676ae042dd3f0e73e0b51c71e4d3dc6dad56c7784ceb80ea01bf2c5d950'
# Refuse ANY preexisting assigned worker, including one bearing our label.
names=subprocess.check_output(['docker','ps','-a','--format','{{.Names}}'],text=True).splitlines()
if CONTAINER in names:raise SystemExit('Assigned worker4304 is occupied; nothing removed')
with socket.socket() as sock:sock.bind(('127.0.0.1',PORT))
image=subprocess.check_output(['docker','image','inspect','pgvector/pgvector:pg18','--format','{{.Id}}'],text=True).strip()
assert image=='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
print('Image already local:',image,flush=True)
print('Python:',sys.version,'worker4304 localhost9805; 1GiB,2CPU,256pids; no pull',flush=True)

def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
 sys.modules[name]=module;spec.loader.exec_module(module);return module

import packages.spine.notify as notify
notify.lifecycle=load('packages.spine.notify.lifecycle',life)
import packages.spine.console as console
assert not a.baseline and not a.compatibility
reader=HERE/'subject/packages/spine/console/notice_read.py'
assert hashlib.sha256(reader.read_bytes()).hexdigest()=='df59639329b581c9cb673b53cbe444846b7154115d88602cdcacdff684a7666a'
console.notice_read=load('packages.spine.console.notice_read',reader)
print('Reader:',reader,'sha256',hashlib.sha256(reader.read_bytes()).hexdigest(),flush=True)
from packages.spine.tests import db_util
assert (db_util.CONTAINER,db_util.PORT)==(CONTAINER,PORT)
assert len(db_util.MIGRATIONS)==124
expected_inputs=json.loads((SUBJECT/'source-manifest.json').read_text())['actual_runtime_input_hashes']
for p in db_util.MIGRATIONS:
 assert hashlib.sha256(p.read_bytes()).hexdigest()==expected_inputs[str(p)],p
original_run=db_util._run

def remove_owned():
 p=subprocess.run(['docker','inspect','--format','{{index .Config.Labels "libration.candidate"}}',CONTAINER],text=True,capture_output=True)
 if p.returncode:return
 if p.stdout.strip()!=LABEL:raise RuntimeError('Refusing cleanup: worker label differs')
 subprocess.run(['docker','rm','-f','-v',CONTAINER],check=True,capture_output=True)

def bounded_run(*command,**kwargs):
 if command[:4]==('docker','rm','-f','-v'):
  assert command[4]==CONTAINER;remove_owned();return subprocess.CompletedProcess(command,0,b'',b'')
 if command[:3]==('docker','run','-d'):
  command=list(command);command[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label',f'libration.candidate={LABEL}']
  command[command.index('-p')+1]=f'127.0.0.1:{PORT}:5432'
 return original_run(*command,**kwargs)
db_util._run=bounded_run
module=load('packages.spine.tests.test_suppression_causes',HERE/'subject/packages/spine/tests/test_suppression_causes.py')
probes=load('reviewer_one_probes',HERE/'probes.py')
suite=unittest.TestSuite()
if a.cancellations_only:
 for name in ['test_actual_cancellation_rollback_does_not_leak_cause','test_actual_cancellation_visibility_has_no_half_transition']:
  suite.addTest(probes.IndependentSemantics(name))
else:
 suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(probes))
if a.cancellations_only:
 pass
elif a.baseline:
 for name in ['test_legacy_detail_and_preference_do_not_invent_a_cause','test_real_resolve_expire_and_sibling_cancel_are_not_stop']:
  suite.addTest(module.CauseProjection(name))
else:
 suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(module))
 if a.compatibility:
  from packages.spine.tests.test_console_notices import ConsoleNoticesTest
  suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ConsoleNoticesTest))
print('Selected methods:',suite.countTestCases(),'baseline:',a.baseline,'compatibility:',a.compatibility,flush=True)
try:
 result=unittest.TextTestRunner(verbosity=2).run(suite)
finally:
 remove_owned()
 names=subprocess.check_output(['docker','ps','-a','--format','{{.Names}}'],text=True).splitlines()
 assert CONTAINER not in names
 print('Assigned worker absent after label-checked container+volume cleanup.',flush=True)
 # Only actually imported public Python modules and the finite schema applied
 # by the maintained db_util are recorded; no corpus payloads are inventoried.
 bindings={}
 for item in list(sys.modules.values()):
  file=getattr(item,'__file__',None)
  if not file:continue
  p=Path(file).resolve()
  if p.is_relative_to(ROOT/'packages/spine') and p.suffix=='.py':
   bindings[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
 for p in db_util.MIGRATIONS:bindings[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
 for p in [life,reader,HERE/'subject/packages/spine/tests/test_suppression_causes.py',HERE/'probes.py',HERE/'run_pg.py']:
  bindings[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
 capture={'mode':'baseline' if a.baseline else 'candidate','python':sys.version,'image':image,'worker':WORKER,'port':PORT,'applied_migration_count':len(db_util.MIGRATIONS),'imports_and_inputs':bindings,'methods':result.testsRun if 'result' in locals() else None,'errors':len(result.errors) if 'result' in locals() else None,'failures':len(result.failures) if 'result' in locals() else None,'cleanup':'owned container absent'}
 if target.exists():raise RuntimeError('Evidence file already exists; choose a new run filename')
 target.write_text(json.dumps(capture,indent=2)+'\n')
raise SystemExit(0 if result.wasSuccessful() else 1)
