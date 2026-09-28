*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import os,sys,json,pathlib,subprocess,unittest,traceback,hashlib
W=pathlib.Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
S=pathlib.Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
E=S/'doors/preflight-tenant-guard-DOOR-4651-artifacts';E.mkdir(exist_ok=True)
sys.path.insert(0,str(W));os.environ['SPINE_TEST_WORKER']='4651';os.environ['PYTHONDONTWRITEBYTECODE']='1'
phase=sys.argv[1]
if phase=='red':
 from packages.spine.tests.test_tenancy_guard import TenancyGuard
 test=TenancyGuard('test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD')
 result=unittest.TestResult();test.run(result)
 print('Independent unchanged derived sweep; TestCase.run only, no class DB setup')
 print('tests',result.testsRun,'failures',len(result.failures),'errors',len(result.errors))
 for _,trace in result.failures+result.errors:print(trace)
 sys.exit(0 if result.wasSuccessful() else 1)
from packages.spine.tests import db_util
import psycopg
from packages.spine.console.disposition_read import read_disposition_facts
owned=False;volumes=[];events=[]
def dock(*args):
 p=subprocess.run(['docker',*args],capture_output=True,text=True)
 events.append({'argv':['docker',*args],'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
 return p
assert db_util.WORKER==4651 and db_util.CONTAINER=='spine-intake-test-pg-4651'
prior=dock('container','inspect',db_util.CONTAINER)
assert prior.returncode!=0 and 'No such container' in prior.stderr,prior.stdout+prior.stderr
real_start=db_util.start_db
# Observe actual acquisition; no skipped/replaced setup or SQL.
def start():
 global owned
 owned=True
 try:real_start()
 finally:
  p=dock('container','inspect',db_util.CONTAINER)
  if p.returncode==0:
   record=json.loads(p.stdout)[0]
   for mount in record.get('Mounts',[]):
    if mount['Type']=='volume' and mount['Name'] not in volumes:volumes.append(mount['Name'])
db_util.start_db=start
cases=[]
try:
 if phase=='final-tests':
  suite=unittest.defaultTestLoader.loadTestsFromNames(['packages.spine.tests.test_tenancy_guard','packages.spine.tests.test_disposition_preflight'])
  result=unittest.TextTestRunner(verbosity=2).run(suite)
  if not result.wasSuccessful():raise RuntimeError('unchanged final suites failed')
 # The suites clean their DB; ordinary contexts have their own fresh DB.
 start()
 T=db_util.TENANT; card='abcdef01-1234-4567-8901-abcdef012345';missing='abcdef02-1234-4567-8901-abcdef012345';other='00000000-0000-4000-8000-000000000002'
 with psycopg.connect(db_util.DSN,autocommit=True) as seed:
  seed.execute('INSERT INTO spine.cards (tenant_id,card_id,base) VALUES (%s,%s,\'active\')',(T,card))
 for role in ('postgres','spine_app'):
  for state,value in [('valid',T),('unset',None),('empty',''),('mismatch',other),('malformed','fictional-not-uuid')]:
   for shape,cid in [('valid',card),('upper',card.upper()),('missing',missing),('malformed','fictional-not-uuid')]:
    with psycopg.connect(db_util.DSN,autocommit=True) as conn:
     if role=='spine_app':conn.execute('SET ROLE spine_app')
     actual=conn.execute('SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user').fetchone()
     if value is not None:conn.execute("SELECT set_config('app.tenant_id',%s,false)",(value,))
     row={'role':role,'role_actual':actual,'context':state,'card_shape':shape}
     try:
      data=read_disposition_facts(conn,tenant_id=T,card_id=cid)
      row.update(outcome='OK',data=data.model_dump(mode='json'))
     except Exception as exc:row.update(outcome=type(exc).__name__,message=str(exc))
     row['transaction_status']=conn.info.transaction_status.name
     assert row['transaction_status']=='IDLE',row
     expected=('OK' if state=='valid' and shape in ('valid','upper') else 'LookupError' if shape=='malformed' and phase=='baseline' else 'ValueError' if state!='valid' else 'LookupError')
     assert row['outcome']==expected,(expected,row)
     cases.append(row);print(json.dumps(row),flush=True)
 (E/(phase+'-contexts.json')).write_text(json.dumps(cases,indent=2))
 print('CONTEXTS',len(cases),'PASS',flush=True)
finally:
 if owned:db_util.stop_db()
 absent=dock('container','inspect',db_util.CONTAINER)
 assert absent.returncode!=0 and 'No such container' in absent.stderr,absent.stdout+absent.stderr
 for v in volumes:
  absent=dock('volume','inspect',v)
  assert absent.returncode!=0 and 'no such volume' in absent.stderr.lower(),absent.stdout+absent.stderr
 (E/(phase+'-resources.json')).write_text(json.dumps({'owned_container':db_util.CONTAINER,'volumes':volumes,'events':events},indent=2))
 print('RESOURCE_CLOSURE',db_util.CONTAINER,'absent;',len(volumes),'captured owned volumes absent',flush=True)
