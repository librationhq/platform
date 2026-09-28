"""Independent PR42 store probes, including three isolated guard counterfactuals.
Only fictional rows in one freshly owned database. No repository mutation.
"""
from pathlib import Path
import argparse,atexit,json,os,socket,subprocess,sys,unittest,uuid
sys.dont_write_bytecode=True
p=argparse.ArgumentParser();p.add_argument('--repo',required=True);p.add_argument('--head',required=True);p.add_argument('--output',required=True);args=p.parse_args()
w=Path(args.repo);out=Path(args.output);out.mkdir(exist_ok=False)
os.environ['SPINE_TEST_WORKER']='7010';os.environ['PYTHONDONTWRITEBYTECODE']='1'
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
assert git('rev-parse','HEAD')==args.head and not git('status','--porcelain')
sys.path.insert(0,str(w))
from packages.spine.tests import db_util
import psycopg
name=db_util.CONTAINER;assert name=='spine-intake-test-pg-7010' and db_util.PORT==12511
owned=None;volumes=[];rows=[]
def docker(*a):return subprocess.run(['docker',*a],capture_output=True,text=True,timeout=60)
def inspect(kind,value):
 r=docker(*(('volume','inspect',value) if kind=='volume' else ('inspect',value)))
 if r.returncode:
  assert 'no such' in r.stderr.lower(),r.stderr
  return None,r.stderr
 return json.loads(r.stdout)[0],r.stderr
assert inspect('container',name)[0] is None
assert docker('image','inspect',db_util.IMAGE).returncode==0,'existing cached test image required'
with socket.socket() as sock:sock.bind(('127.0.0.1',db_util.PORT))
print('ROOT_LEASE',name,db_util.PORT,flush=True)
def cleanup():
 obj,_=inspect('container',name)
 if obj:
  assert owned is not None and obj['Id']==owned,'refuse unknown owner'
  r=docker('rm','-f','-v',owned);assert r.returncode==0,r.stderr
 checks=[]
 for kind,value in [('container',owned),('container',name)]+[('volume',v) for v in volumes]:
  if value is None:continue
  obj,error=inspect(kind,value);assert obj is None
  checks.append({'kind':kind,'id':value,'absent':True,'stderr':error})
 with socket.socket() as sock:sock.bind(('127.0.0.1',db_util.PORT))
 (out/'closure.json').write_text(json.dumps({'owned_id':owned,'volumes':volumes,'checks':checks,'port_free':True},indent=2)+'\n')
 print('ROOT_CLOSURE',json.dumps({'owned_id':owned,'volumes':volumes,'all_absent':True}),flush=True)
atexit.register(cleanup)
try:db_util.start_db()
finally:
 obj,_=inspect('container',name)
 if obj:
  owned=obj['Id'];volumes=[m['Name'] for m in obj['Mounts'] if m['Type']=='volume']
  (out/'acquired.json').write_text(json.dumps({'id':owned,'name':name,'volumes':volumes},indent=2)+'\n')
T=db_util.TENANT
class IndependentStore(unittest.TestCase):
 def conn(self,app=False):
  c=psycopg.connect(db_util.DSN,autocommit=True);self.addCleanup(c.close)
  c.execute("SELECT set_config('app.tenant_id',%s,false)",(T,));c.execute("SET statement_timeout='8s'")
  if app:c.execute('SET ROLE spine_app')
  return c
 def card(self,c,terminal=False):
  card=str(uuid.uuid4());c.execute('INSERT INTO spine.cards (tenant_id,card_id,base,resolve,protect) VALUES (%s,%s,%s,%s,%s)',(T,card,'closed_not_campus' if terminal else 'active','owner_assigned','guiding'));return card
 def aud(self,c,card,status='unserved'):
  c.execute('INSERT INTO spine.audiences (tenant_id,card_id,audience_idx,status) VALUES (%s,%s,0,%s)',(T,card,status))
 def snapshot(self,c,card):
  return {'card':c.execute('SELECT base,protect FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(T,card)).fetchone(),'audiences':c.execute('SELECT status FROM spine.audiences WHERE tenant_id=%s AND card_id=%s ORDER BY audience_idx',(T,card)).fetchall()}
 def record(self,label,error,state,**extra):
  r={'case':label,'sqlstate':getattr(error,'sqlstate',None),'constraint':getattr(getattr(error,'diag',None),'constraint_name',None),'durable':state,**extra};rows.append(r);print('ROOT_STORE',json.dumps(r),flush=True)
 def test_copy_and_upsert_cannot_add_an_obligation_to_terminal(self):
  for kind in ['copy','upsert']:
   with self.subTest(kind=kind):
    # COPY uses owner: PostgreSQL itself disallows COPY FROM under active RLS.
    # UPSERT uses the unchanged application role. Neither changes grants.
    c=self.conn(kind=='upsert');card=self.card(c,True)
    if kind=='upsert':self.aud(c,card,'served')
    error=None
    try:
     with c.transaction():
      if kind=='copy':
       with c.cursor().copy('COPY spine.audiences (tenant_id,card_id,audience_idx,status) FROM STDIN') as cp:cp.write_row((T,card,0,'unserved'))
      else:c.execute("INSERT INTO spine.audiences (tenant_id,card_id,audience_idx,status) VALUES (%s,%s,0,'unserved') ON CONFLICT (tenant_id,card_id,audience_idx) DO UPDATE SET status='unserved'",(T,card))
    except psycopg.Error as exc:error=exc
    state=self.snapshot(c,card);self.record(kind,error,state)
    self.assertIsInstance(error,psycopg.errors.CheckViolation);self.assertEqual(error.diag.constraint_name,'card_hold_consistency');self.assertNotIn(('unserved',),state['audiences'])
 def test_rolled_back_savepoint_does_not_poison_later_commit(self):
  c=self.conn(True);card=self.card(c,True)
  with c.transaction():
   with c.transaction(force_rollback=True):self.aud(c,card)
  state=self.snapshot(c,card);self.record('rolled_back_child_event',None,state);self.assertEqual(state['audiences'],[])
 def test_deferred_events_read_final_current_child_state(self):
  c=self.conn(True);card=self.card(c,True)
  with c.transaction():
   self.aud(c,card);c.execute("UPDATE spine.audiences SET status='served' WHERE tenant_id=%s AND card_id=%s",(T,card))
  state=self.snapshot(c,card);self.record('final_child_served',None,state);self.assertEqual(state['audiences'],[('served',)])
 def test_immediate_child_after_guard_is_independently_necessary(self):
  admin=self.conn();c=self.conn(True);card=self.card(c,True)
  admin.execute('ALTER TABLE spine.audiences DISABLE TRIGGER card_hold_consistency')
  try:
   with c.transaction():c.execute('SET CONSTRAINTS ALL IMMEDIATE');self.aud(c,card)
   state=self.snapshot(c,card);self.record('COUNTERFACTUAL_no_child_after',None,state,expected_unsafe_commit=True)
   self.assertEqual(state['card'][0],'closed_not_campus');self.assertEqual(state['audiences'],[('unserved',)])
  finally:
   admin.execute("UPDATE spine.cards SET base='active' WHERE tenant_id=%s AND card_id=%s",(T,card));admin.execute('ALTER TABLE spine.audiences ENABLE ALWAYS TRIGGER card_hold_consistency')
 def test_parent_after_guard_is_independently_necessary(self):
  admin=self.conn();c=self.conn(True);card=self.card(c);self.aud(c,card)
  admin.execute('ALTER TABLE spine.cards DISABLE TRIGGER card_hold_consistency')
  try:
   c.execute("UPDATE spine.cards SET base='closed_not_campus' WHERE tenant_id=%s AND card_id=%s",(T,card));state=self.snapshot(c,card)
   self.record('COUNTERFACTUAL_no_parent_after',None,state,expected_unsafe_commit=True);self.assertEqual(state['card'][0],'closed_not_campus');self.assertEqual(state['audiences'],[('unserved',)])
  finally:
   admin.execute("UPDATE spine.cards SET base='active' WHERE tenant_id=%s AND card_id=%s",(T,card));admin.execute('ALTER TABLE spine.cards ENABLE ALWAYS TRIGGER card_hold_consistency')
 def rr(self,touch_disabled):
  admin=self.conn();old=self.conn(True);fresh=self.conn(True);card=self.card(fresh)
  if touch_disabled:admin.execute('ALTER TABLE spine.audiences DISABLE TRIGGER zz_card_hold_serialize')
  error=None
  try:
   try:
    with old.transaction():
     old.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ');old.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(T,card)).fetchone()
     self.aud(fresh,card)
     old.execute("UPDATE spine.cards SET base='closed_not_campus' WHERE tenant_id=%s AND card_id=%s",(T,card))
   except psycopg.Error as exc:error=exc
   state=self.snapshot(fresh,card);self.record('COUNTERFACTUAL_no_parent_touch' if touch_disabled else 'ordinary_old_RR',error,state,expected_unsafe_commit=touch_disabled)
   if touch_disabled:self.assertIsNone(error);self.assertEqual(state['card'][0],'closed_not_campus');self.assertEqual(state['audiences'],[('unserved',)])
   else:self.assertIsInstance(error,psycopg.errors.SerializationFailure);self.assertEqual(state['card'][0],'active')
  finally:
   if touch_disabled:
    admin.execute("UPDATE spine.cards SET base='active' WHERE tenant_id=%s AND card_id=%s",(T,card));admin.execute('ALTER TABLE spine.audiences ENABLE ALWAYS TRIGGER zz_card_hold_serialize')
 def test_normal_parent_touch_blocks_old_repeatable_read(self):self.rr(False)
 def test_parent_tuple_touch_is_independently_necessary(self):self.rr(True)
result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(IndependentStore))
(out/'observations.json').write_text(json.dumps({'source':args.head,'tests_run':result.testsRun,'successful':result.wasSuccessful(),'observations':rows,'scope':'independent direct SQL and three deliberately disabled guard counterfactuals in one owned fictional test database only'},indent=2)+'\n')
assert git('rev-parse','HEAD')==args.head and not git('status','--porcelain')
cleanup();atexit.unregister(cleanup)
sys.exit(0 if result.wasSuccessful() else 1)
