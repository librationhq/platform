import sys
sys.dont_write_bytecode=True
import hashlib,json,socket,subprocess,unittest
from candidate_overlay import HERE,ROOT,install
assert not (HERE/'pg-result.json').exists()
sources=install()
from packages.spine.tests import db_util
name='spine-intake-test-pg-4314';port=9815;label='correction-origin-review-one-20260915-4314'
assert (db_util.CONTAINER,db_util.PORT)==(name,port)
def names():return subprocess.check_output(['docker','ps','-a','--format','{{.Names}}'],text=True).splitlines()
assert name not in names(),'Assigned worker occupied; nothing removed'
with socket.socket() as sock:sock.bind(('127.0.0.1',port))
image=subprocess.check_output(['docker','image','inspect',db_util.IMAGE,'--format','{{.Id}}'],text=True).strip()
assert image=='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
def remove():
    check=subprocess.run(['docker','inspect','--format','{{index .Config.Labels "libration.candidate"}}',name],capture_output=True,text=True)
    if check.returncode:return
    assert check.stdout.strip()==label,'Wrong owner; cleanup refused'
    subprocess.run(['docker','rm','-f','-v',name],capture_output=True,check=True)
original=db_util._run
def bounded(*cmd,**kwargs):
    if cmd[:4]==('docker','rm','-f','-v'):
        assert cmd[4]==name;remove();return subprocess.CompletedProcess(cmd,0,b'',b'')
    if cmd[:3]==('docker','run','-d'):
        cmd=list(cmd);cmd[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label','libration.candidate='+label]
        cmd[cmd.index('-p')+1]=f'127.0.0.1:{port}:5432'
    return original(*cmd,**kwargs)
db_util._run=bounded
import independent_probes
from packages.spine.tests import test_correction_origin as origin_tests
from packages.spine.tests import test_confession as compatibility
from packages.spine.tests import test_c1c_uuid_identity as uuid_tests
suite=unittest.defaultTestLoader.loadTestsFromModule(independent_probes)
assert suite.countTestCases()==4
selected_origin=['test_direct_app_insert_enforces_relationship_without_new_privileges','test_replica_origin_relation_and_immutability_guards_and_fk_catalog','test_existing_fk_key_share_holders_do_not_deadlock_parent_protocol','test_parent_terminal_change_after_wait_refuses_c1a_without_a_seal']
suite.addTests(origin_tests.CorrectionOrigin(n) for n in selected_origin)
selected_compat=['test_a_HARM_CORRECTION_does_NOT_transmit_through_a_STOP','test_the_FREEZE_rides_the_APPROVAL_of_a_DIRECTLY_composed_confession']
suite.addTests(compatibility.Confession(n) for n in selected_compat)
suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(uuid_tests))
assert suite.countTestCases()==12
result=None
try:
    print('Independent actual PG slice:',sys.version,'image',image,'worker',name,'port',port,flush=True)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
finally:
    remove();assert name not in names()
    print('Owned worker4314 absent after label-checked container/volume cleanup.',flush=True)
    output={'methods':result.testsRun if result else None,'failures':len(result.failures) if result else None,'errors':len(result.errors) if result else None,'image':image,'python':sys.version,'cleanup':'owned worker4314 absent','selected_origin':selected_origin,'selected_compat':selected_compat,'candidate_sources':{n:hashlib.sha256(p.read_bytes()).hexdigest() for n,p in sources.items()}}
    (HERE/'pg-result.json').write_text(json.dumps(output,indent=2)+'\n')
raise SystemExit(0 if result.wasSuccessful() else 1)
