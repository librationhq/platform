*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import sys, os, json, sqlite3, hashlib, tempfile, importlib.util, unittest, io, difflib
from pathlib import Path
from contextlib import closing
from uuid import uuid4
A=Path(__file__).resolve().parent
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
sys.path.insert(0,str(W)); os.environ['PYTHONDONTWRITEBYTECODE']='1'
fixtures=A/'fixtures'; fixtures.mkdir(exist_ok=False); tempfile.tempdir=str(fixtures)
source=(A/'handoff_fake.source.py').read_text()
name='packages.spine.triage.handoff_fake'
def load(text):
 import types
 m=types.ModuleType(name); m.__file__=str(A/'handoff_fake.source.py');sys.modules[name]=m
 exec(compile(text,m.__file__,'exec'),m.__dict__);return m
m=load(source)
def enc(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
observations=[]
def observe(case,**kw):observations.append({'case':case,**kw})
def outcome(fn):
 try:r=fn();return {'status':r.status,'replay':r.replay}
 except BaseException as e:return {'raised':type(e).__name__,'message':str(e)}
class Fixture:
 def __init__(self,module):
  self.temp=tempfile.TemporaryDirectory(dir=fixtures);self.dir=Path(self.temp.name);self.sid=str(uuid4());self.m=module
  self.path=module.initialize_fake_store(self.dir,store_uuid=self.sid,refused_contact_refs=('fictional-refuse',));self.f=module.GovernedHandoffFake(self.path,store_uuid=self.sid)
  text=f'Fictional emergency handoff for card {uuid4()}; report {uuid4()}. Use the campus manual safety protocol.'
  self.r={'schema':'emergency-handoff/v1','tenant_id':str(uuid4()),'episode_id':str(uuid4()),'attempt_id':str(uuid4()),'contact_index':0,'artifact_id':str(uuid4()),'artifact_sha256':'b'*64,'contact_ref':'fictional-desk','endpoint':'555-0191','rendered_text':text,'rendered_sha256':sha(text.encode())}
  self.e={'entry_at_db':'2026-01-01T00:00:00Z','first_due_at_db':'2026-01-01T00:01:00Z','permit_id':str(uuid4()),'lease_generation':1,'entry_epoch':{'declaration':'not-authority'}}
 def accept(self):return self.f.accept(enc(self.r),entry=enc(self.e))
 def lookup(self):return self.f.lookup(tenant_id=self.r['tenant_id'],attempt_id=self.r['attempt_id'],request_sha256=sha(enc(self.r)))
 def rows(self):
  with closing(sqlite3.Connection(self.path)) as c:return [c.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in ('receipts','calls')]
 def alter(self,table,col,value):
  with closing(sqlite3.Connection(self.path)) as c:
   trigger=table+'_update_refused';ddl=c.execute('SELECT sql FROM sqlite_master WHERE name=?',(trigger,)).fetchone()[0]
   c.execute('DROP TRIGGER '+trigger);c.execute('UPDATE '+table+' SET '+col+'=?',(value,));c.execute(ddl);c.commit()
 def close(self):self.temp.cleanup();assert not self.dir.exists()
# Different depth than ordinary1200; no lowering recursion limit.
for depth in (1200,5000,20000):
 f=Fixture(m)
 try:
  raw=b'['*depth+b'0'+b']'*depth; f.alter('store','refused_refs',raw)
  observe('corrupt_refusal_config_depth',depth=depth,bytes=len(raw),recursion_limit=sys.getrecursionlimit(),lookup=outcome(f.lookup),accept=outcome(f.accept),rows=f.rows())
  # Independent subsequent SQLite connection can begin writer txn after exceptional exits.
  with closing(sqlite3.Connection(f.path,timeout=.1)) as c:c.execute('BEGIN IMMEDIATE');c.rollback()
 finally:f.close()
# Receipt parser own bounded defense at same depth; preserve different classification.
f=Fixture(m)
try:
 f.accept();f.alter('receipts','receipt',b'{"x":'+b'['*20000+b'0'+b']'*20000+b'}')
 observe('deep_receipt_corruption',lookup=outcome(f.lookup),accept=outcome(f.accept),rows=f.rows())
finally:f.close()
# Malformed input routes are bounded before store I/O, including deep entry epoch.
f=Fixture(m)
try:
 raw=enc(f.e).replace(b'{"declaration":"not-authority"}',b'{"x":'+b'['*20000+b'0'+b']'*20000+b'}')
 observe('deep_external_entry',result=outcome(lambda:f.f.accept(enc(f.r),entry=raw)),rows=f.rows())
finally:f.close()
# Narrow one-expression mutation: defeat ONLY receipt digest comparison.
old='hashlib.sha256(_canonical(bare)).hexdigest() != digest';assert source.count(old)==1
mutant=source.replace(old,'False  # bypass probe: omitted receipt digest comparison')
(A/'mutant.py').write_text(mutant);(A/'mutant.diff').write_text(''.join(difflib.unified_diff(source.splitlines(True),mutant.splitlines(True),fromfile='pinned',tofile='owned-mutant')))
# Independent coherent-shaped but wrong-digest receipt must conflict; mutant admits changed original entry.
for label,module in [('baseline',m),('mutant',load(mutant))]:
 f=Fixture(module)
 try:
  original=f.accept().receipt;changed=json.loads(enc(original));changed['entry']['entry_at_db']='2026-01-01T00:00:30Z'
  f.alter('receipts','receipt',enc(changed));r=f.lookup();observe('receipt_digest_counterfactual',source=label,result=r.status,changed_entry_returned=(r.receipt or {}).get('entry',{}).get('entry_at_db'),rows=f.rows())
 finally:f.close()
# Run frozen stock tests only on the isolated one-expression mutant; imports resolve to that module.
spec=importlib.util.spec_from_file_location('owned_frozen_stock',A/'test.source.py');stock=importlib.util.module_from_spec(spec);spec.loader.exec_module(stock)
stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(stock));(A/'stock-mutant.txt').write_text(stream.getvalue())
observe('stock_suite_on_digest_mutant',tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),skips=len(result.skipped),successful=result.wasSuccessful(),qualification='stock child subprocess imports exact checkout original; digest counterfactual concerns in-process lookup/accept tests; child does not test corruption')
m=load(source)
# Simulate lost COMMIT acknowledgement using a wrapper; real commit occurs once.
f=Fixture(m);real_connect=sqlite3.connect
class CommitAck:
 def __init__(self,c):self.c=c
 def execute(self,sql,*a,**kw):
  result=self.c.execute(sql,*a,**kw)
  if sql=='COMMIT':raise sqlite3.OperationalError('owned probe lost commit acknowledgement')
  return result
 def __getattr__(self,k):return getattr(self.c,k)
try:
 sqlite3.connect=lambda *a,**kw:CommitAck(real_connect(*a,**kw))
 lost=f.accept();sqlite3.connect=real_connect
 recovered=f.lookup();later=dict(f.e,permit_id=str(uuid4()),lease_generation=2,entry_at_db='2026-01-01T00:00:20Z')
 replay=f.f.accept(enc(f.r),entry=enc(later))
 observe('lost_commit_ack_then_recover',first=lost.status,lookup=recovered.status,replay=replay.replay,original_entry_preserved=replay.receipt['entry']['entry_at_db']==f.e['entry_at_db'],rows=f.rows())
finally:sqlite3.connect=real_connect;f.close()
# Honest owner-limit control: fully coherent unkeyed rehash can forge entry metadata.
f=Fixture(m)
try:
 original=f.accept().receipt;changed=json.loads(enc(original));changed['entry']['entry_epoch']={'owner_forgery':True};bare=dict(changed);bare.pop('receipt_sha256');changed['receipt_sha256']=sha(enc(bare));f.alter('receipts','receipt',enc(changed))
 r=f.lookup();observe('coherent_owner_forgery_limit',status=r.status,qualification='outside authenticated-host model; fake proves no DB authority',rows=f.rows())
finally:f.close()
# SMS refusal with a missing/malformed configured store never initializes or touches it.
f=Fixture(m)
try:
 missing=f.dir/'missing.sqlite3';obj=m.GovernedHandoffFake(missing,store_uuid='invalid')
 try:obj.send(endpoint='555-0191',body='fictional',client_ref='fictional')
 except BaseException as e:observe('sms_refuses_before_store',raised=type(e).__name__,missing_absent=not missing.exists(),rows=f.rows())
finally:f.close()
assert not any(fixtures.iterdir())
summary={'python':sys.version,'recursion_limit':sys.getrecursionlimit(),'observations':observations,'fixtures_parent':str(fixtures),'fixtures_empty':not any(fixtures.iterdir()),'scope':'private SQLite only; no PG/Docker/network/ports; one isolated source-expression mutation'}
(A/'observations.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
