*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import atexit, json, os, pathlib, subprocess, sys, unittest
ROOT=pathlib.Path("~/.codex/worktrees/percard-sort-door/Libration AI Platform")
sys.path.insert(0,str(ROOT))
os.environ["SPINE_TEST_WORKER"]="4650"
os.environ["PYTHONDONTWRITEBYTECODE"]="1"
import psycopg
from packages.spine.tests import db_util
from packages.spine.tests import test_tenancy_guard as tg
phase=sys.argv[1]
def emit(k,v): print(json.dumps({"label":k,"value":v},default=str),flush=True)
def dock(*args): return subprocess.run(["docker",*args],text=True,capture_output=True,timeout=30)
owned=False
volumes=[]
start=db_util.start_db
stop=db_util.stop_db
def cleanup():
 global owned
 if not owned:return
 stop()
 r=dock("container","inspect",db_util.CONTAINER)
 emit("container_closed",{"exit":r.returncode,"stderr":r.stderr.strip()})
 for v in volumes:
  r=dock("volume","inspect",v)
  emit("volume_closed",{"name":v,"exit":r.returncode,"stderr":r.stderr.strip()})
 owned=False
def acquire():
 global owned,volumes
 assert not owned
 r=dock("container","inspect",db_util.CONTAINER)
 emit("absent_before_start",{"name":db_util.CONTAINER,"exit":r.returncode,"stderr":r.stderr.strip()})
 assert r.returncode==1 and "No such container" in r.stderr
 owned=True
 volumes=[]
 start()
 mounts=json.loads(dock("container","inspect","--format","{{json .Mounts}}",db_util.CONTAINER).stdout)
 volumes=[x["Name"] for x in mounts if x["Type"]=="volume"]
 emit("owned_volumes",volumes)
atexit.register(cleanup)
db_util.start_db=acquire
db_util.stop_db=cleanup
emit("phase",phase)
emit("source",subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip())
if phase=="before":
 case=tg.TenancyGuard("test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD")
 result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([case]))
 # unittest suite normally starts class DB although structural body needs none.
 assert len(result.failures)==1 and not result.errors
 assert "packages/spine/console/disposition_read.py" in result.failures[0][1]
 emit("expected_red","only disposition_read is named")
else:
 suite=unittest.defaultTestLoader.loadTestsFromNames(["packages.spine.tests.test_tenancy_guard","packages.spine.tests.test_disposition_preflight"])
 result=unittest.TextTestRunner(verbosity=2).run(suite)
 assert result.wasSuccessful()
 emit("full_unchanged_modules",{"tests":result.testsRun,"failures":len(result.failures),"errors":len(result.errors)})
cleanup()
# Separate ordinary DB to compare same fixed fixture on baseline and final source.
acquire()
try:
 T=db_util.TENANT
 OTHER="00000000-0000-4000-8000-000000000002"
 CARD="00000000-0000-4000-8000-000000004650"
 with psycopg.connect(db_util.DSN,autocommit=True) as c:
  c.execute("SELECT set_config('app.tenant_id',%s,false)",(T,))
  c.execute("INSERT INTO spine.cards (tenant_id,card_id,base) VALUES (%s,%s,'active')",(T,CARD))
 from packages.spine.console.disposition_read import read_disposition_facts
 TRACE=[]
 class TraceCursor(psycopg.Cursor):
  def execute(self,query,params=None,**kwargs):
   TRACE.append(str(query))
   return super().execute(query,params,**kwargs)
 results={}
 for role in ("postgres","spine_app"):
  for context,value in (("valid",T),("missing",""),("mismatched",OTHER)):
   for card_label,card in (("valid_card",CARD),("malformed_card","not-a-card")):
    with psycopg.connect(db_util.DSN,autocommit=True,cursor_factory=TraceCursor) as c:
     if role=="spine_app":c.execute("SET ROLE spine_app")
     c.execute("SELECT set_config('app.tenant_id',%s,false)",(value,))
     identity=c.execute("SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user").fetchone()
     TRACE.clear()
     key=f"{role}/{context}/{card_label}"
     try:
      out=read_disposition_facts(c,tenant_id=T,card_id=card).model_dump(mode="json")
      results[key]={"result":out,"role":identity,"sql":list(TRACE)}
      assert context=="valid" and card_label=="valid_card"
     except (ValueError,LookupError) as e:
      results[key]={"type":type(e).__name__,"message":str(e),"role":identity,"sql":list(TRACE)}
      assert not (context=="valid" and card_label=="valid_card")
     assert c.info.transaction_status==psycopg.pq.TransactionStatus.IDLE
     emit("ordinary_context:"+key,results[key])
 with psycopg.connect(db_util.DSN,autocommit=True) as c:
  emit("durable_card",c.execute("SELECT card_id,base FROM spine.cards WHERE tenant_id=%s AND card_id=%s",(T,CARD)).fetchall())
  assert c.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s",(T,CARD)).fetchone()[0]==0
 output=pathlib.Path(__file__).with_name(f"preflight-tenant-guard-4650-{phase}-behavior.json")
 output.write_text(json.dumps(results,indent=2))
 emit("behavior_saved",str(output))
finally:cleanup()
emit("completed",phase)

