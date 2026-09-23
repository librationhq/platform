"""Finite default discovery/compatibility on owned PG4300 only."""
import argparse,json,socket,subprocess,sys,unittest
from overlay import HERE,install
p=argparse.ArgumentParser();p.add_argument('--baseline',action='store_true');p.add_argument('--compatibility',action='store_true');a=p.parse_args()
sources=install(a.baseline)
from packages.spine.tests import db_util
name=db_util.CONTAINER;label='actual-card-state-20260915-4300'
def names():return subprocess.run(['docker','ps','-a','--format','{{.Names}}'],check=True,capture_output=True,text=True).stdout.splitlines()
assert name not in names(),'Assigned worker is occupied'
with socket.socket() as sock:sock.bind(('127.0.0.1',db_util.PORT))
image=subprocess.run(['docker','image','inspect',db_util.IMAGE,'--format','{{.Id}}'],check=True,capture_output=True,text=True).stdout.strip()
def remove():
    r=subprocess.run(['docker','inspect','--format','{{index .Config.Labels "libration.candidate"}}',name],capture_output=True,text=True)
    if r.returncode:return
    assert r.stdout.strip()==label,'Cleanup refused: wrong ownership label'
    subprocess.run(['docker','rm','-f','-v',name],check=True,capture_output=True)
original=db_util._run
def bounded(*cmd,**kw):
    if cmd[:4]==('docker','rm','-f','-v'):
        assert cmd[4]==name;remove();return subprocess.CompletedProcess(cmd,0,b'',b'')
    if cmd[:3]==('docker','run','-d'):
        cmd=list(cmd);cmd[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label','libration.candidate='+label]
        cmd[cmd.index('-p')+1]=f'127.0.0.1:{db_util.PORT}:5432'
    return original(*cmd,**kw)
db_util._run=bounded
loader=unittest.TestLoader()
target=sources['packages/spine/tests/test_actual_card_state.py']
suite=loader.discover(str(target.parent),pattern='test_actual_card_state.py')
assert not loader.errors
discovered=suite.countTestCases()
if a.baseline:
    from packages.spine.tests import test_actual_card_state as fixture
    suite=unittest.TestSuite(fixture.ActualCardState(n) for n in [
        'test_base_only_actions_preserve_real_resolve_and_protect',
        'test_expected_resolve_is_only_an_assertion_not_an_effect_mode',
        'test_resolve_guard_reads_actual_axis_without_optional_expectation'])
if a.compatibility:
    from packages.spine.tests import test_route,test_triage_exits,test_assignment,test_workorder,test_verification
    suite.addTests(loader.loadTestsFromTestCase(test_route.RouteSealAndStateTest))
    for cls,methods in [
        (test_triage_exits.TriageExits,['test_an_ENGAGED_OVERLAY_refuses_not_campus_as_a_409_NOT_a_crash','test_a_wrong_state_ratify_is_a_409_not_a_500']),
        (test_assignment.AssignmentSchema,['test_the_ACK_ADVANCES_THE_CARDS_RESOLVE_AXIS_clocked_and_sealed']),
        (test_workorder.WorkOrderTest,['test_a_FOREIGN_in_progress_STARTS_the_resolve_track_in_EITHER_ORDER','test_a_FOREIGN_closed_at_acknowledged_WALKS_THROUGH_in_progress','test_THEIR_close_BEFORE_the_ack_is_WALKED_by_the_ack']),
        (test_verification.Attestation,['test_a_card_at_WORK_DONE_reaches_VERIFIED_RESOLVED_by_attestation'])]:
        suite.addTests(cls(n) for n in methods)
ids=[];events=[];active=[False];last=[None]
start_db,stop_db=db_util.start_db,db_util.stop_db
def stop():stop_db();active[0]=False;events.append('stop')
def start():
    if active[0]:
        for attr in ('conn','rival'):
            c=getattr(last[0],attr,None)
            if c is not None:assert c.closed,(last[0].__name__,attr)
        stop()
    start_db();active[0]=True;events.append('start')
db_util.start_db=start;db_util.stop_db=stop
class Result(unittest.TextTestResult):
    def startTest(self,test):
        assert active[0];last[0]=type(test);ids.append(test.id());super().startTest(test)
try:
    print(f'Python {sys.version}; worker4300; image={image}; baseline={a.baseline}; discovered={discovered}',flush=True)
    result=unittest.TextTestRunner(verbosity=2,resultclass=Result).run(suite)
finally:
    if active[0]:stop()
    remove();assert name not in names();print('Owned worker4300 absent after label-checked cleanup.',flush=True)
proof={'default_discovered':discovered,'executed':len(ids),'ids':ids,'unique':len(set(ids)),
       'fixture_events':events,'image':image,'ok':result.wasSuccessful()}
(HERE/('baseline-result.json' if a.baseline else 'result.json')).write_text(json.dumps(proof,indent=2)+'\n')
raise SystemExit(0 if result.wasSuccessful() else 1)
