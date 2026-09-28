*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Worker4645-only accounting around real db_util and ordinary unittest."""
import atexit,importlib.util,json,os,socket,subprocess,sys,time,unittest
from pathlib import Path
os.environ['SPINE_TEST_WORKER']='4645';os.environ['PYTHONDONTWRITEBYTECODE']='1';sys.dont_write_bytecode=True
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');O=Path(__file__).parent
sys.path.insert(0,str(W))
assert Path.cwd()==W
assert subprocess.check_output(["git","-C",str(W),"rev-parse","HEAD"],text=True).strip()=="0ae8471493caf1601b450aa4cb9a6fc67549a374"
assert not subprocess.check_output(["git","-C",str(W),"status","--porcelain=v1"],text=True).strip()
from packages.spine.tests import db_util
assert db_util.CONTAINER=='spine-intake-test-pg-4645' and db_util.PORT==10146
phase=sys.argv[1];records=[];owned={};volume_ids=set();start=time.monotonic()
def journal():
 (O/(phase+'-resources.json')).write_text(json.dumps(dict(phase=phase,owned=owned,volumes=sorted(volume_ids),records=records),indent=2)+'\n')
def docker(*args):
 r=subprocess.run(['docker',*args],capture_output=True,text=True,timeout=60);records.append(dict(argv=['docker',*args],exit=r.returncode,stdout=r.stdout,stderr=r.stderr));journal();return r
def inspect_name():
 r=docker('inspect',db_util.CONTAINER)
 if r.returncode:
  assert 'no such object' in r.stderr.lower() or 'no such container' in r.stderr.lower(),r.stderr
  return None
 return json.loads(r.stdout)[0]
def port_free():
 with socket.socket() as sock:sock.bind(('127.0.0.1',10146))
 records.append(dict(port=10146,bind_free=True));journal()
assert inspect_name() is None,'leased name occupied; no removal';port_free()
original=db_util._run

def remember(obj):
 owned[obj['Id']]=dict(name=obj['Name'],volumes=[m['Name'] for m in obj['Mounts'] if m['Type']=='volume']);volume_ids.update(owned[obj['Id']]['volumes']);journal()
def cleanup():
 obj=inspect_name()
 if obj:
  assert obj['Id'] in owned,'refuse unknown resource removal'
  r=docker('rm','-f','-v',obj['Id']);assert r.returncode==0,r.stderr
 for ident in owned:
  r=docker('inspect',ident);assert r.returncode and ('no such object' in r.stderr.lower() or 'no such container' in r.stderr.lower()),r.stdout+r.stderr
 for ident in sorted(volume_ids):
  r=docker('volume','inspect',ident);assert r.returncode and 'no such volume' in r.stderr.lower(),r.stdout+r.stderr
 assert inspect_name() is None;port_free();records.append(dict(closure=True));journal()
atexit.register(cleanup)
def observed_run(*args,**kwargs):
 # Real command/result preserved. Observe only own acquisition/removal; never
 # substitute a database exception, lock, writer or migration.
 if args[:2]==('docker','rm'):
  assert args[-1]==db_util.CONTAINER
  obj=inspect_name()
  if obj:assert obj['Id'] in owned,'refuse db_util removal of unknown resource'
 if args[:2]==('docker','run'):
  assert args[args.index('--name')+1]==db_util.CONTAINER
  assert inspect_name() is None;port_free()
 r=original(*args,**kwargs)
 with (O/'db-util-commands.jsonl').open('a') as f:
  f.write(json.dumps(dict(argv=list(args),exit=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode()))+'\n')
 if args[:2]==('docker','run'):
  records.append(dict(acquisition_argv=list(args),exit=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode()));journal()
  obj=inspect_name()
  if obj:remember(obj)
 return r
db_util._run=observed_run
# Read-only independent census once, after real first fixture migration apply.
original_start=db_util.start_db
catalogued=False
def observed_start():
 global catalogued
 original_start()
 if not catalogued:
  import psycopg
  queries={
   'spine_noninternal_always': "SELECT n.nspname,c.relname,t.tgname,t.tgenabled FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE NOT t.tgisinternal AND n.nspname='spine' ORDER BY 1,2,3",
   'spine_tables_rls': "SELECT c.relname,c.relrowsecurity,c.relforcerowsecurity FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='spine' AND c.relkind IN ('r','p') ORDER BY 1",
   'tenant_internal_ri': "SELECT n.nspname,c.relname,t.tgname,t.tgenabled FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname NOT LIKE 'pg\\_%' AND n.nspname<>'information_schema' AND t.tgisinternal AND EXISTS (SELECT 1 FROM pg_attribute a WHERE a.attrelid=c.oid AND a.attname='tenant_id' AND NOT a.attisdropped) ORDER BY 1,2,3",
   'fence_and_relationships': "SELECT n.nspname,c.relname,t.tgname,t.tgenabled,t.tgisinternal,t.tgdeferrable,t.tginitdeferred,con.conname,con.condeferrable,con.convalidated FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace LEFT JOIN pg_constraint con ON con.oid=t.tgconstraint WHERE n.nspname='spine' AND c.relname IN ('cards','audiences','notices') ORDER BY 1,2,3"
  }
  with psycopg.connect(db_util.DSN,autocommit=True) as c:
   rows={name:c.execute(sql).fetchall() for name,sql in queries.items()}
  (O/'live-catalogue.json').write_text(json.dumps(dict(queries=queries,rows=rows),indent=2)+'\n')
  assert len(rows['spine_noninternal_always'])==62 and all(r[3]=='A' for r in rows['spine_noninternal_always'])
  assert len(rows['spine_tables_rls'])==66 and sum(r[1] for r in rows['spine_tables_rls'])==52 and sum(r[2] for r in rows['spine_tables_rls'])==52
  assert len(rows['tenant_internal_ri'])==348 and all(r[3]=='A' for r in rows['tenant_internal_ri'])
  catalogued=True
  print('INDEPENDENT_CATALOGUE 62 noninternal ALWAYS; 66 spine tables,52 RLS,52 FORCE;348 tenant RI ALWAYS',flush=True)
db_util.start_db=observed_start
selectors=sys.argv[2:];suite=unittest.defaultTestLoader.loadTestsFromNames(selectors)
result=unittest.TextTestRunner(verbosity=2).run(suite)
cleanup();atexit.unregister(cleanup)
summary=dict(phase=phase,selectors=selectors,tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),skips=len(result.skipped),seconds=time.monotonic()-start,success=result.wasSuccessful(),source=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],text=True).strip())
(O/(phase+'-summary.json')).write_text(json.dumps(summary,indent=2)+'\n');print('REVIEW_SUMMARY',json.dumps(summary),flush=True)
sys.exit(0 if result.wasSuccessful() else 1)
