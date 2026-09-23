"""Independent finite posture composition, seven methods, owned worker4285."""
import ast,difflib,hashlib,importlib.util,json,os,socket,subprocess,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent;PACKET=HERE.parent;CORE=PACKET.parents[1];ROOT=CORE.parents[1]
sys.path.insert(0,str(ROOT));sys.dont_write_bytecode=True
os.environ['PYTHONDONTWRITEBYTECODE']='1';os.environ['SPINE_TEST_WORKER']='4285'
NAME='spine-intake-test-pg-4285';PORT=9786;LABEL='r6-posture-independent-two-20260914'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PACKET/'README.md')=='a5df88a291724c295e26865434ee64174d43c67f10a975b0811a73049e1e8182'
assert sha(PACKET/'source-manifest.json')=='d5a1bd3f782ca1111ad7dc038afa6a9e52dd8f906f340d3a8975f0d00339f1ae'
m=json.loads((PACKET/'source-manifest.json').read_text());cm=json.loads((CORE/'source-manifest.json').read_text())
assert sha(CORE/'source-manifest.json')==m['core_manifest_sha256']
assert sha(CORE/'candidate.patch')==m['core_patch_sha256']
for name,h in m['core_candidate_files'].items():assert sha(CORE/'files'/name)==h,name
for group in (m['frozen_approval_submitted_files'],cm['runtime_dependency_files'],json.loads((PACKET/'read-inputs.json').read_text())):
    for name,h in group.items():assert sha(ROOT/name)==h,name
def delta(name,before,after,exists):
    if before==after:return ''
    return f'diff --git a/{name} b/{name}\n'+('' if exists else 'new file mode 100644\n')+''.join(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile=f'a/{name}' if exists else '/dev/null',tofile=f'b/{name}'))
own=[];all_files={}
for name,e in cm['files'].items():all_files[name]=CORE/'files'/name
for name,e in sorted(m['files'].items()):
    p=ROOT/name;b=p.read_bytes() if p.exists() else b'';a=(PACKET/'files'/name).read_bytes()
    assert (sha(p) if p.exists() else None)==e['source_sha256'],name
    assert hashlib.sha256(a).hexdigest()==e['candidate_sha256'],name
    if name.endswith('.py'):ast.parse(a)
    own.append(delta(name,b,a,p.exists()));all_files[name]=PACKET/'files'/name
assert ''.join(own).encode()==(PACKET/'candidate.patch').read_bytes()
assert sha(PACKET/'candidate.patch')=='55bbf933fcb1e1a5723d82af24060e3f8caabe8684a023e645918b87a59de108'
whole=[]
assert not (set(cm['files']) & set(m['files']))
for name in [*sorted(cm['files']),*sorted(m['files'])]:
    p=all_files[name]
    original=ROOT/name
    if name in cm['files']:assert (sha(original) if original.exists() else None)==cm['files'][name]['source_sha256'],name
    whole.append(delta(name,original.read_bytes() if original.exists() else b'',p.read_bytes(),original.exists()))
assert ''.join(whole).encode()==(PACKET/'cumulative-core-v1.patch').read_bytes()
assert sha(PACKET/'cumulative-core-v1.patch')==m['cumulative_core_v1_patch_sha256']
print('Exact four-target and 25-target cumulative reconstruction, all candidate/dependency/original hashes verified.',flush=True)
def names():return subprocess.run(['docker','ps','-a','--format','{{.Names}}'],text=True,capture_output=True,check=True).stdout.splitlines()
assert NAME not in names(),'Assigned worker occupied; no mutation attempted'
with socket.socket() as probe:probe.bind(('127.0.0.1',PORT))
image=subprocess.run(['docker','image','inspect','pgvector/pgvector:pg18','--format','{{.Id}}'],text=True,capture_output=True,check=True).stdout.strip()
assert image=='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
print(f'Initial worker4285 absent; loopback port9786 free; existing image {image}',flush=True)
def remove():
    if NAME not in names():return
    label=subprocess.run(['docker','inspect','--format','{{index .Config.Labels "libration.candidate"}}',NAME],text=True,capture_output=True,check=True).stdout.strip()
    assert label==LABEL,'Refusing unowned container cleanup'
    subprocess.run(['docker','rm','-f','-v',NAME],capture_output=True,check=True)
def load(name,p):
    spec=importlib.util.spec_from_file_location(name,p);mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod;spec.loader.exec_module(mod);return mod
import packages.spine.notify as notify
for name in ('freeze','compose','restore_reach_review','restore_reach','notice_action_review'):
    setattr(notify,name,load('packages.spine.notify.'+name,CORE/'files/packages/spine/notify'/f'{name}.py'))
import packages.spine.console as console
for name in ('dispatch_review','freeze_review'):
    setattr(console,name,load('packages.spine.console.'+name,CORE/'files/packages/spine/console'/f'{name}.py'))
console.posture=load('packages.spine.console.posture',PACKET/'files/packages/spine/console/posture.py')
import packages.spine.api as api
api.console_api=load('packages.spine.api.console_api',CORE/'files/packages/spine/api/console_api.py')
from packages.spine.tests import db_util
old_run=db_util._run;db_util.IMAGE=image
def bounded(*cmd,**kw):
    if cmd[:4]==('docker','rm','-f','-v'):
        assert cmd[4:]==(NAME,);remove();return subprocess.CompletedProcess(cmd,0,b'',b'')
    if cmd[:3]==('docker','run','-d'):
        assert NAME in cmd and image in cmd
        cmd=list(cmd);cmd[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label',f'libration.candidate={LABEL}']
        cmd[cmd.index('-p')+1]=f'127.0.0.1:{PORT}:5432'
    return old_run(*cmd,**kw)
db_util._run=bounded
assert not any(p.name[:4]=='0125' for p in db_util.MIGRATIONS)
db_util.MIGRATIONS=[*db_util.MIGRATIONS,PACKET/'files/db/migrations/0125_the_switch_names_its_actual_episode.sql']
load('packages.spine.tests.test_console_freeze',CORE/'files/packages/spine/tests/test_console_freeze.py')
submitted=load('packages.spine.tests.test_posture_causality',PACKET/'files/packages/spine/tests/test_posture_causality.py')
probes=load('independent_posture_probes',HERE/'probes.py')
suite=unittest.defaultTestLoader.loadTestsFromTestCase(probes.IndependentPosture)
for name in ('test_older_transaction_last_freeze_has_its_actual_attribution','test_reader_returns_one_snapshot_of_state_heartbeat_and_attribution'):
    suite.addTest(submitted.PostureCausality(name))
suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(submitted.LegacyPosture))
assert suite.countTestCases()==7
try:
    print(f'Python {sys.version}; selected count={suite.countTestCases()}.',flush=True)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
finally:
    remove();assert NAME not in names()
    print('Worker4285 absent after label-checked cleanup; other workers untouched.',flush=True)
    for name,h in m['frozen_approval_submitted_files'].items():assert sha(ROOT/name)==h,name
    print('21 frozen originals remain unchanged.',flush=True)
raise SystemExit(0 if result.wasSuccessful() else 1)
