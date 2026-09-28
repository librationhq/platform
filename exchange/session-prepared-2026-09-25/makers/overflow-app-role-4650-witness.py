*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Report-only ordinary fixture; unchanged production imports from exact main."""
import atexit, contextlib, hashlib, json, os, pathlib, subprocess, sys, time, traceback
ROOT = pathlib.Path("~/.codex/worktrees/percard-sort-door/Libration AI Platform")
sys.path.insert(0, str(ROOT))
os.environ["SPINE_TEST_WORKER"] = "4650"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import psycopg
from packages.spine.tests import db_util
from packages.spine.intake import damper
from packages.spine.intake.worker import drain_tick
T = db_util.TENANT
U = "00000000-0000-4000-8000-000000004650"
owned = False
volumes = []
connections = []
def emit(label, value):
    print(json.dumps({"label": label, "value": value}, default=str, sort_keys=True), flush=True)
def docker(*args):
    return subprocess.run(["docker", *args], capture_output=True, text=True, timeout=30)
def cleanup():
    global owned
    if not owned: return
    for c in connections:
        if not c.closed: c.close()
    db_util.stop_db()
    emit("container_closure", docker("container", "inspect", db_util.CONTAINER).returncode)
    for v in volumes:
        r = docker("volume", "inspect", v)
        emit("owned_volume_closure", {"name": v, "exit": r.returncode, "stderr": r.stderr.strip()})
    owned = False
def conn(role=False, tenant=T):
    c = psycopg.connect(db_util.DSN, autocommit=True)
    connections.append(c)
    if role: c.execute("SET ROLE spine_app")
    c.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
    return c
def snapshot(label, tenant=T, texts=()):
    with conn(tenant=tenant) as c:
        counts = {tab:c.execute(f"SELECT count(*) FROM spine.{tab} WHERE tenant_id=%s",(tenant,)).fetchone()[0]
                  for tab in ["intake_overflow","reports","cards","event_staging","dek_registry","staging_quarantine"]}
        queue = c.execute("SELECT overflow_id,payload,priority,source_channel,enqueued_at,not_before,drained_at FROM spine.intake_overflow WHERE tenant_id=%s ORDER BY enqueued_at,overflow_id",(tenant,)).fetchall()
        found = {txt:{"reports":c.execute("SELECT count(*) FROM spine.reports WHERE tenant_id=%s AND content_text=%s",(tenant,txt)).fetchone()[0],
                     "queue":c.execute("SELECT count(*) FROM spine.intake_overflow WHERE tenant_id=%s AND payload->>'content_text'=%s",(tenant,txt)).fetchone()[0]} for txt in texts}
        quarantines = c.execute("SELECT staging_row,reason FROM spine.staging_quarantine WHERE tenant_id=%s",(tenant,)).fetchall()
        result={"counts":counts,"queue":queue,"texts":found,"quarantines":quarantines}
    emit(label,result)
    return result
def attempt(label, fn):
    try:
        value=fn()
        emit(label,{"returned":value})
        return value
    except Exception as e:
        chain=[]
        x=e
        while x is not None:
            chain.append({"type":type(x).__name__,"sqlstate":getattr(x,"sqlstate",None),"world":isinstance(x,damper.WORLD),"message":str(x)})
            x=x.__context__
        emit(label,{"errors":chain,"traceback":traceback.format_exc()})
        return e
def submit(c,text,channel="member_web",tenant=T):
    return damper.submit_report(c,tenant_id=tenant,source_channel=channel,
        reporter_ref="member-4650@example.edu", verification_tier="unverified",
        content_text=text,provenance={"source":channel,"chain":"direct"})
def assert_same(a,b):
    assert a==b, (a,b)
emit("source", subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip())
emit("source_status_before",subprocess.check_output(["git","-C",str(ROOT),"status","--short"],text=True))
pre=docker("container","inspect",db_util.CONTAINER)
emit("pre_acquisition",{"container":db_util.CONTAINER,"port":db_util.PORT,"exit":pre.returncode,"stderr":pre.stderr.strip()})
assert pre.returncode != 0 and "No such container" in pre.stderr, "assigned container must be absent; do not acquire otherwise"
atexit.register(cleanup)  # Registered before any owned acquisition.
try:
    owned=True
    db_util.start_db()
    mounts=json.loads(docker("container","inspect","--format","{{json .Mounts}}",db_util.CONTAINER).stdout)
    volumes=[m["Name"] for m in mounts if m["Type"]=="volume"]
    emit("owned_mounts",mounts)
    owner=conn()
    app=conn(True)
    emit("role",app.execute("SELECT current_user,session_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user").fetchone())
    emit("privileges",owner.execute("SELECT has_table_privilege('spine_app','spine.intake_overflow','DELETE'), has_table_privilege('spine_app','intake_meta.content_keys','DELETE')").fetchone())
    from packages.spine.tests.test_access_matrix import AccessMatrixTest
    AccessMatrixTest.conn=owner
    AccessMatrixTest.roles=AccessMatrixTest._roles()
    AccessMatrixTest.surfaces=AccessMatrixTest._surfaces()
    AccessMatrixTest.matrix=AccessMatrixTest._matrix()
    AccessMatrixTest("test_the_RUNTIME_role_holds_exactly_its_RULE").test_the_RUNTIME_role_holds_exactly_its_RULE()
    emit("unchanged_runtime_role_rule","PASS")
    owner.execute("INSERT INTO spine.tenants (tenant_id,slug,display_name,synthetic) VALUES (%s,'overflow-4650-neighbour','Overflow Neighbour College (synthetic)',true)",(U,))
    outcomes=[submit(app,f"Fixture 4650 ordinary east hall lamp account number {n}.")["disposition"] for n in range(20)]
    assert outcomes==["admitted"]*20
    emit("production_fill",outcomes)
    qtext="Fixture 4650 queued west hall handrail account."
    q=submit(app,qtext)
    emit("production_overflow",q)
    assert q["disposition"]=="overflowed"
    # Local test-process environment only, no persisted/deployment configuration.
    # libpq startup role GUC supplies the same existing role on every real API connection.
    os.environ["SPINE_DATABASE_URL"]=db_util.DSN+"?options=-c%20role%3Dspine_app"
    os.environ["SPINE_TENANT_ID"]=T
    from fastapi.testclient import TestClient
    from packages.spine.api.app import app as api
    client=TestClient(api,raise_server_exceptions=False)
    qapi="Fixture 4650 queued south hall accessible entry account."
    r=client.post("/api/reports",json={"reporter_ref":"member-4650@example.edu","content_text":qapi})
    emit("full_window_api",{"status":r.status_code,"body":r.text})
    assert r.status_code==200 and r.json()["disposition"]=="queued"
    with psycopg.connect(os.environ["SPINE_DATABASE_URL"],autocommit=True) as rc:
        emit("api_dsn_role",rc.execute("SELECT current_user").fetchone())
        assert rc.execute("SELECT current_user").fetchone()[0]=="spine_app"
    before=snapshot("durable_before_window_expires",texts=(qtext,qapi))
    assert before["counts"]["reports"]==20 and before["counts"]["intake_overflow"]==2
    until=time.monotonic()+61
    while time.monotonic()<until:
        time.sleep(min(20,max(0,until-time.monotonic())))
        emit("natural_window_wait_remaining",max(0,round(until-time.monotonic(),2)))
    emit("post_window_headroom",damper.headroom(app,tenant_id=T,source_channel="member_web"))
    assert damper.headroom(app,tenant_id=T,source_channel="member_web")==20
    fail=attempt("valid_queue_app_drain",lambda:damper.drain_overflow(app,tenant_id=T,source_channel="member_web",limit=1))
    assert isinstance(fail,psycopg.errors.InsufficientPrivilege) and not isinstance(fail,damper.WORLD)
    after=snapshot("durable_after_failed_drain",texts=(qtext,qapi))
    assert_same(before,after)
    newtext="Fixture 4650 current north hall door closer account."
    r=client.post("/api/reports",json={"reporter_ref":"member-4650@example.edu","content_text":newtext})
    emit("post_window_api",{"status":r.status_code,"body":r.text})
    assert r.status_code==500
    current=snapshot("durable_after_rejected_current",texts=(qtext,qapi,newtext))
    assert current["texts"][newtext]=={"reports":0,"queue":0}
    assert current["counts"]==before["counts"] and current["queue"]==before["queue"]
    retry=client.post("/api/reports",json={"reporter_ref":"member-4650@example.edu","content_text":newtext})
    emit("same_input_retry_unchanged_role",{"status":retry.status_code,"body":retry.text})
    assert retry.status_code==500
    # New ordinary channel and tenant remain usable despite member_web backlog.
    emit("other_channel_admission",submit(app,"Fixture 4650 separate channel courtyard ramp account.","campus_email"))
    other=conn(True,U)
    emit("other_tenant_admission",submit(other,"Fixture 4650 neighbour library lighting account.",tenant=U))
    visible=other.execute("SELECT count(*) FROM spine.intake_overflow WHERE tenant_id=%s",(T,)).fetchone()[0]
    emit("other_tenant_RLS_queue_visibility",visible)
    assert visible==0
    # Unchanged standing worker as a bounded subprocess, only owned DB DSN.
    p=subprocess.run([sys.executable,"-c","from packages.spine.intake.worker import run_forever; import os; run_forever(os.environ['SPINE_DATABASE_URL'],tenant_id=os.environ['SPINE_TENANT_ID'],interval=0.1)"],
        cwd=ROOT,env=os.environ.copy(),text=True,capture_output=True,timeout=20)
    emit("real_worker_process",{"exit":p.returncode,"stdout":p.stdout,"stderr":p.stderr})
    assert p.returncode!=0 and "InsufficientPrivilege" in p.stderr
    # Baseline drains SAME queued rows, same source, owner role only.
    baseline=damper.drain_overflow(owner,tenant_id=T,source_channel="member_web",limit=2)
    emit("owner_baseline_valid_drain",baseline)
    assert len(baseline)==2
    landed=snapshot("durable_owner_valid_baseline",texts=(qtext,qapi,newtext))
    assert all(landed["texts"][txt]=={"reports":1,"queue":0} for txt in (qtext,qapi))
    assert landed["texts"][newtext]=={"reports":0,"queue":0}
    retry2=client.post("/api/reports",json={"reporter_ref":"member-4650@example.edu","content_text":newtext})
    emit("same_input_retry_after_queue_progress",{"status":retry2.status_code,"body":retry2.text})
    assert retry2.status_code==200 and retry2.json()["disposition"]=="admitted"
    # Ordinary preexisting malformed queued row: same shape as test_data_failures_are_still_poison.
    poison={"source_channel":"member_web","verification_tier":"unverified","content_text":"Fixture 4650 historical malformed provenance account.","provenance":{}}
    owner.execute("INSERT INTO spine.intake_overflow (tenant_id,payload,priority) VALUES (%s,%s,'normal')",(T,json.dumps(poison)))
    pb=snapshot("poison_before")
    pe=attempt("poison_app_drain",lambda:damper.drain_overflow(app,tenant_id=T,source_channel="member_web",limit=1))
    assert isinstance(pe,psycopg.errors.InsufficientPrivilege)
    pa=snapshot("poison_after_app")
    assert_same(pb,pa)
    emit("poison_owner_baseline",damper.drain_overflow(owner,tenant_id=T,source_channel="member_web",limit=1))
    pp=snapshot("poison_after_owner")
    assert pp["counts"]["intake_overflow"]==0 and pp["counts"]["staging_quarantine"]==1
    # Separate initial legacy unchanneled row; not a current valid submission.
    owner.execute("INSERT INTO spine.intake_overflow (tenant_id,payload) VALUES (%s,%s)",(T,json.dumps({"content_text":"Fixture 4650 historical unchanneled account."})))
    ub=snapshot("unchanneled_before")
    ue=attempt("unchanneled_app_sweep",lambda:damper.sweep_unchanneled(app,tenant_id=T))
    assert isinstance(ue,psycopg.errors.InsufficientPrivilege)
    ua=snapshot("unchanneled_after_app")
    assert_same(ub,ua)
    tick=attempt("unchanneled_app_tick",lambda:drain_tick(app,tenant_id=T))
    assert isinstance(tick,psycopg.errors.InsufficientPrivilege)
    emit("unchanneled_owner_baseline",damper.sweep_unchanneled(owner,tenant_id=T))
    up=snapshot("unchanneled_after_owner")
    assert up["counts"]["intake_overflow"]==0 and up["counts"]["staging_quarantine"]==2
    # Read-only catalog scope for architecture alternatives, never grant/migration changes.
    emit("overflow_identity",owner.execute("SELECT c.oid,c.relowner::regrole,c.relrowsecurity,c.relforcerowsecurity FROM pg_class c WHERE c.oid='spine.intake_overflow'::regclass").fetchall())
    emit("overflow_triggers",owner.execute("SELECT tgname,pg_get_triggerdef(oid) FROM pg_trigger WHERE tgrelid='spine.intake_overflow'::regclass AND NOT tgisinternal").fetchall())
    emit("overflow_policies",owner.execute("SELECT policyname,roles,cmd,qual,with_check FROM pg_policies WHERE schemaname='spine' AND tablename='intake_overflow'").fetchall())
    emit("SUCCESS","all ordinary readback assertions passed; source unchanged; defect remains")
finally:
    cleanup()
    emit("source_status_after",subprocess.check_output(["git","-C",str(ROOT),"status","--short"],text=True))

