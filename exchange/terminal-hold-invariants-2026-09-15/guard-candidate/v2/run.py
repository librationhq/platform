"""Execute actual default discovery and finite compatibility on owned PG4294."""
import argparse,collections,json,socket,subprocess,sys,unittest
from overlay import HERE,TARGET,install
p=argparse.ArgumentParser();p.add_argument('--compatibility',action='store_true');a=p.parse_args()
sources=install()
from packages.spine.tests import db_util
name=db_util.CONTAINER;label='terminal-hold-discovery-20260915-4294'
def names():return subprocess.run(['docker','ps','-a','--format','{{.Names}}'],check=True,capture_output=True,text=True).stdout.splitlines()
if name in names():raise RuntimeError('Assigned worker occupied; no action taken')
with socket.socket() as sock:sock.bind(('127.0.0.1',db_util.PORT))
def remove():
    result=subprocess.run(['docker','inspect','--format','{{index .Config.Labels "libration.candidate"}}',name],capture_output=True,text=True)
    if result.returncode:return
    if result.stdout.strip()!=label:raise RuntimeError('Cleanup refused: ownership label mismatch')
    subprocess.run(['docker','rm','-f','-v',name],check=True,capture_output=True)
original=db_util._run
def bounded(*cmd,**kw):
    if cmd[:4]==('docker','rm','-f','-v'):
        assert cmd[4]==name;remove();return subprocess.CompletedProcess(cmd,0,b'',b'')
    if cmd[:3]==('docker','run','-d'):
        cmd=list(cmd);cmd[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label',f'libration.candidate={label}']
        cmd[cmd.index('-p')+1]=f'127.0.0.1:{db_util.PORT}:5432'
    return original(*cmd,**kw)
db_util._run=bounded
db_util.MIGRATIONS.extend(src for key,src in sources.items() if key.endswith('.sql') and src not in db_util.MIGRATIONS)
db_util.MIGRATIONS.sort(key=lambda path:path.name)
events=[];active=[False];last_class=[None];closed_fixture_restarts=[]
start_db,stop_db=db_util.start_db,db_util.stop_db
def close_completed_fixture():
    cls=last_class[0]
    assert cls is not None
    for attr in ('conn','rival'):
        connection=getattr(cls,attr,None)
        if connection is not None:assert connection.closed,(cls.__name__,attr)
    stop();closed_fixture_restarts.append(cls.__name__)
def start():
    # Holds' existing teardown closes its two connections. Its next start_db
    # removes the old container; make that owned cleanup explicit here.
    if active[0]:close_completed_fixture()
    start_db();active[0]=True;events.append('start')
def stop():
    assert active[0],'Stopping an absent class fixture'
    stop_db();active[0]=False;events.append('stop')
db_util.start_db=start;db_util.stop_db=stop
loader=unittest.TestLoader()
suite=loader.discover(str(sources[TARGET].parent),pattern='test_terminal_holds.py')
assert not loader.errors and suite.countTestCases()==33
if a.compatibility:
    from packages.spine.tests import test_holds_review,test_notice_action_review
    suite.addTests(loader.loadTestsFromTestCase(test_holds_review.HoldsReview))
    suite.addTests(loader.loadTestsFromTestCase(test_notice_action_review.NoticeActionReview))
ids=[]
class Result(unittest.TextTestResult):
    def startTest(self,test):
        assert active[0],'Test began without its database fixture'
        assert not test.conn.closed,'Test began with a closed fixture connection'
        last_class[0]=type(test)
        ids.append(test.id());super().startTest(test)
try:
    print(f'Python {sys.version}; worker=4294; discovery=default; compatibility={a.compatibility}',flush=True)
    result=unittest.TextTestRunner(verbosity=2,resultclass=Result).run(suite)
    if active[0]:close_completed_fixture()
finally:
    remove();assert name not in names();print('Owned worker absent after label-checked cleanup.',flush=True)
counts=dict(sorted(collections.Counter(name.rsplit('.',2)[-2] for name in ids).items()))
proof=dict(executed=len(ids),unique_ids=len(set(ids)),counts_by_class=counts,
    fixture_events=events,fixture_left_active=active[0],result='OK' if result.wasSuccessful() else 'FAILED')
proof['closed_connection_fixtures_cleaned_before_restart']=closed_fixture_restarts
(HERE/'fixture-lifetimes.json').write_text(json.dumps(proof,indent=2)+'\n')
assert not active[0] and events==['start','stop']*(6 if a.compatibility else 4),events
assert len(ids)==len(set(ids))==(80 if a.compatibility else 33),counts
raise SystemExit(0 if result.wasSuccessful() else 1)
