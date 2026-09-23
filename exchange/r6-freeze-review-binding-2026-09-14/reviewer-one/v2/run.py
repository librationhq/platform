"""Independent bounded Python3.12 composition and real-PG runner, worker4285."""
import ast,difflib,hashlib,importlib.util,json,os,socket,subprocess,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent; ORIGINAL=HERE.parents[1]; PACKET=ORIGINAL/'v2'; ROOT=ORIGINAL.parents[1]
sys.path.insert(0,str(ROOT));sys.dont_write_bytecode=True
os.environ['PYTHONDONTWRITEBYTECODE']='1';os.environ['SPINE_TEST_WORKER']='4285'
NAME='spine-intake-test-pg-4285';PORT=9786;LABEL='r6-freeze-reviewer-one-v2-20260914'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(ORIGINAL/'source-manifest.json')=='44db8c73aba9b10ec071d116ce11479cbf16be0b3d4c9a3438be791a9d392649'
assert sha(PACKET/'source-manifest.json')=='f6bee08db51647e8c7009f497fb77af9ed4f1f29a9b5dee4d756184a190216e4'
m=json.loads((PACKET/'source-manifest.json').read_text());BASE=ROOT/'exchange/r6-notice-review-binding-2026-09-14'
assert sha(BASE/'source-manifest.json')=='465e0e06b41bf19e9f663952c13b2d0025dd9766285aa56eb561805bcc974350'
assert sha(BASE/'candidate.patch')==m['dependency_patch_sha256']['r6-notice-review-binding-2026-09-14']
for name,h in m['runtime_dependency_files'].items():assert sha(ROOT/name)==h,name
for name,h in m['frozen_approval_submitted_files'].items():assert sha(ROOT/name)==h,name
def delta(name,before,after,exists):
    if before==after:return ''
    return f'diff --git a/{name} b/{name}\n'+('' if exists else 'new file mode 100644\n')+''.join(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile=f'a/{name}' if exists else '/dev/null',tofile=f'b/{name}'))
whole=[];own=[];cure=[];changed=[]
for name,e in sorted(m['files'].items()):
    p=ROOT/name;b=p.read_bytes() if p.exists() else b'';a=(PACKET/'files'/name).read_bytes()
    assert (sha(p) if p.exists() else None)==e['source_sha256'],name
    assert hashlib.sha256(a).hexdigest()==e['candidate_sha256'],name
    ast.parse(a)
    if e['dependency_sha256'] is not None:
        assert sha(BASE/'files'/name)==e['dependency_sha256'];before=(BASE/'files'/name).read_bytes()
    else:before=b
    whole.append(delta(name,b,a,p.exists()));own.append(delta(name,before,a,e['dependency_sha256'] is not None or p.exists()))
    prior=(ORIGINAL/'files'/name).read_bytes()
    assert hashlib.sha256(prior).hexdigest()==e['previous_core_sha256'],name
    cure.append(delta(name,prior,a,True))
    if prior!=a:changed.append(name)
assert ''.join(whole).encode()==(PACKET/'candidate.patch').read_bytes()
assert ''.join(own).encode()==(PACKET/'freeze-only.patch').read_bytes()
assert sha(PACKET/'candidate.patch')==m['patch_sha256'];assert sha(PACKET/'freeze-only.patch')==m['freeze_only_patch_sha256']
assert ''.join(cure).encode()==(PACKET/'core-v2-only.patch').read_bytes()
assert sha(PACKET/'core-v2-only.patch')=='f2cd4137fdb06a77c2f5fb06ef266c04ebde72b74720ebafa202c7c4a9f2fc05'
assert sha(PACKET/'candidate.patch')=='2da52926728fad3a1dcb3a4af71406d1c1cf77728c19a242ee2a84881ae7480e'
assert changed==['packages/spine/console/freeze_review.py','packages/spine/tests/test_freeze_review.py'],changed
print('Exact cumulative/base delta/v2 delta reconstruction, two changed targets, all 21 candidates, 23 runtime dependencies and 21 originals verified.',flush=True)

def names():return subprocess.run(['docker','ps','-a','--format','{{.Names}}'],text=True,capture_output=True,check=True).stdout.splitlines()
assert NAME not in names(),'Assigned worker occupied; no mutation attempted'
with socket.socket() as probe:probe.bind(('127.0.0.1',PORT))
image=subprocess.run(['docker','image','inspect','pgvector/pgvector:pg18','--format','{{.Id}}'],text=True,capture_output=True,check=True).stdout.strip()
assert image.startswith('sha256:')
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
    setattr(notify,name,load('packages.spine.notify.'+name,PACKET/'files/packages/spine/notify'/f'{name}.py'))
import packages.spine.console as console
for name in ('dispatch_review','freeze_review'):
    setattr(console,name,load('packages.spine.console.'+name,PACKET/'files/packages/spine/console'/f'{name}.py'))
import packages.spine.api as api
api.console_api=load('packages.spine.api.console_api',PACKET/'files/packages/spine/api/console_api.py')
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
suite=unittest.TestSuite()
freeze_route=load('packages.spine.tests.test_console_freeze',PACKET/'files/packages/spine/tests/test_console_freeze.py')
new=load('packages.spine.tests.test_freeze_review',PACKET/'files/packages/spine/tests/test_freeze_review.py')
suite.addTest(new.FreezeReview('test_equivalent_uuid_configuration_preserves_review_and_both_actual_acts'))
probes=load('independent_freeze_probes',HERE/'probes.py')
suite.addTest(probes.IndependentFreeze('test_uppercase_uuid_config_has_same_lawful_final_as_canonical_control'))
assert suite.countTestCases()==2
try:
    print(f'Python {sys.version}; selected count={suite.countTestCases()}.',flush=True)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
finally:
    remove();assert NAME not in names()
    print('Worker4285 absent after label-checked cleanup; other workers untouched.',flush=True)
    for name,h in m['frozen_approval_submitted_files'].items():assert sha(ROOT/name)==h,name
    print('21 frozen originals remain unchanged.',flush=True)
raise SystemExit(0 if result.wasSuccessful() else 1)
