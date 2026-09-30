*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 13 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# PR-36 direct preflight tenant guard — maker4650

2026-09-28. GPT-6 Astra high. No agents spawned. **Source complete; independent nonbuilder review and parent integration remain owed.** No combined SAFE, capability admission or runtime-disclosure claim.

## Exact result and authority

Final source commit: **67b51cf5596c5657f6e7477e726bc81b3ab319ab**.
Exact base: **ae19132e9342c684167a677b56b9b5387204d11e**.
Branch: `codex/preflight-tenant-guard`.
Sole checkout: `~/.codex/worktrees/percard-sort-door/Libration AI Platform` (W1).

Whole brief `scratchpad/briefs/preflight-tenant-guard-MAKER-4650.md` and whole root PR-36 were read before edits. PR-36 in the parent-supplied PRESUMED_RULINGS record explicitly authorizes the existing canonical guard at the disposition reader's first cursor, AFTER selecting transaction mode. It preserves the nested guard and all projection/query behavior; no instrument exemption or change. Declared T2 near tenant/privacy boundary before editing. Ordinary fictional source development only.

Card first and pins:
```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
```
Current START_HERE and Codex adapter reread; continuing-session doctrine/walls orientation retained. No vault, forbidden lane, held verifier, legacy helper, real sends, external Git/gh, ledger/register/admission, sealed file or oracle modification. The overflow report and unresolved founder fork are untouched.

Before branch selection W1 was clean at ac26388c on `codex/overflow-app-role-investigation`. Created the new branch from exact ae19132; never built on combined r4. All previous branches and web/node_modules were preserved.

## Complete narrow diff

```diff
diff --git a/packages/spine/console/disposition_read.py b/packages/spine/console/disposition_read.py
index 08869381..ec4846b3 100644
--- a/packages/spine/console/disposition_read.py
+++ b/packages/spine/console/disposition_read.py
@@ -14,6 +14,7 @@ from pydantic import BaseModel, ConfigDict
 
 from packages.spine.console.holds import CardHolds, read_holds
 from packages.spine.notify.correction import DISPATCHED
+from packages.spine.tenancy import assert_session_tenant
 
 
 class Fact(BaseModel):
@@ -95,6 +96,7 @@ def read_disposition_facts(conn, *, tenant_id: str,
     with conn.transaction():
         with conn.cursor() as cur:
             cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
+            assert_session_tenant(cur, tenant_id)
         holds = read_holds(conn, tenant_id=tenant_id, card_id=card_id)
         wanted = holds.card_id
         with conn.cursor() as cur:
```

Numstat: **2 additions, 0 deletions, one source file**. No generated map update required. No tests added or edited, no comment-based satisfaction, scanner exemption, new helper or duplicate law.

## Hypothesis and red before edit

Pre-witness commentary declared:

> This is T2 work near the tenant/privacy boundary under PR-36. The expected red is structural: the reader already checks tenant context through read_holds, but the unchanged rule requires a direct check. I’ll reproduce that failure before adding the canonical import and call.

Source read whole: disposition_read.py; relevant canonical tenancy.py and read_holds implementation; unchanged derived guard, its real DB lifecycle and ordinary test module; full test_disposition_preflight. read_holds already asserts the session before tenant-row queries. This was **not** a newly demonstrated tenant leak. The structural rule cannot follow this delegation.

Ran the exact existing `TenancyGuard.test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD` body through unittest, including its original class DB setup/teardown. No fabricated mutant or altered test. On base:
```
First extra element 0:
'packages/spine/console/disposition_read.py'

- []
+ ['packages/spine/console/disposition_read.py']
Ran 1 test in 17.368s
FAILED (failures=1)
```
The runner expected exactly this one failure, with no setup/errors; it then collected baseline behavior before any source edit. Thus its process exit0 means successful evidence collection of an expected red, not a green baseline.

## Commands and checks

The exact complete runner is `scratchpad/makers/preflight-tenant-guard-4650-checks.py`, appended below. It imports unchanged tests from W1, registers owned cleanup before acquisition, and only wraps db_util's resource lifecycle to record absent/start/volume/close. Production reader functions are not patched. The tracing cursor delegates every query to the actual psycopg cursor and only records SQL; it does not supply query answers.

Baseline:
```sh
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4650 python3 /private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/preflight-tenant-guard-4650-checks.py before > /private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/preflight-tenant-guard-4650-before.out 2>&1
```

After the two-line edit:
```sh
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4650 python3 /private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/preflight-tenant-guard-4650-checks.py after > /private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/preflight-tenant-guard-4650-after.out 2>&1
```

Final runner executes BOTH entire unchanged modules:
```
packages.spine.tests.test_tenancy_guard
packages.spine.tests.test_disposition_preflight

Ran 17 tests in 31.488s
OK
{"label": "full_unchanged_modules", "value": {"tests": 17, "failures": 0, "errors": 0}}
```
The split is11 tenancy tests and6 preflight tests. Existing preflight tests exercise meaningful domain histories, witnessed console reads, flat missing/auth refusals and a full before/after snapshot of relevant tenant rows. No mirror test was added.

Both scripts show HEAD ae19132 because final checks ran on the two-line uncommitted candidate before commit. No source change happened between those checks and commit67b51cf; the exact two-line diff and preservation proof establish tested-tree identity.

Other commands, all from W1:
```sh
PYTHONDONTWRITEBYTECODE=1 python3 tools/archmap.py --check
git -C '~/.codex/worktrees/percard-sort-door/Libration AI Platform' diff --check
PYTHONDONTWRITEBYTECODE=1 python3 evals/check_landing.py --message /private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/preflight-tenant-guard-4650-commit.txt
PYTHONDONTWRITEBYTECODE=1 python3 evals/check_landing.py --base ae19132e9342c684167a677b56b9b5387204d11e --head HEAD
git -C '~/.codex/worktrees/percard-sort-door/Libration AI Platform' diff --check ae19132e9342c684167a677b56b9b5387204d11e..HEAD
```

Output:
```
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
check_landing: base ae19132e9342  head HEAD  1 commit(s)  1 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by git interpret-trailers --parse
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 2 added line(s) in 1 file(s)
check_landing: ✓ all five checks clean
```
Diff checks exited0 with no output. No full repository oracle or web repeat was run for this two-line backend correction.

## Actual context behavior and error ordering

A separate fresh DB before and after the change creates the same fixed fictional active card. Twelve cases per tree: **two actual roles × three session contexts × two card inputs**. Role facts are measured: postgres is a bypassing superuser; SET ROLE spine_app is NOSUPERUSER/NOBYPASSRLS. Contexts are matching, missing(empty GUC), and a different campus UUID; card inputs are the valid existing card and malformed string `not-a-card`.

| Direct reader input | Before | After | Scope |
|---|---|---|---|
| Matching context, valid card | DispositionFacts | Exactly identical DispositionFacts | Both roles |
| Missing context, valid card | Canonical ValueError | Same type and complete message | Both roles |
| Mismatched context, valid card | Canonical ValueError | Same type and complete message | Both roles |
| Matching context, malformed card | LookupError("not-a-card") | Same type/message | Both roles |
| Missing context, malformed card | LookupError("not-a-card") | Canonical missing-context ValueError | Both roles |
| Mismatched context, malformed card | LookupError("not-a-card") | Canonical mismatched-context ValueError | Both roles |

**Do not claim every error ordering is unchanged.** Four of the twelve direct-reader cases change precedence: missing/mismatched context wins over malformed card. read_holds canonicalizes the card UUID before its own guard; the newly explicit public-reader guard runs before calling it. This was anticipated from source, measured on both trees and both roles, sent to parent, and disclosed in the commit.

The actual HTTP route at console_api.py:1324–1335 types card_id as uuid.UUID before passing str(card_id) to the reader, so these malformed-card combinations concern the direct Python reader boundary, not newly demonstrated HTTP behavior. Existing API refusal tests passed; no claim of an exhaustively unchanged HTTP error surface is made.

On matching-context valid reads, the trace shows canonical tenant SELECT count2→3 (existing delegated guards remain). With a valid context and malformed card, count0→1. Missing/mismatched context with valid card stays1→1; failure now occurs at the direct guard. Every final trace begins:
```sql
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY
SELECT spine.current_tenant()
```
All invalid-context final cases execute only those two SQL statements before refusal: no tenant data read. Every connection returns to IDLE after the transaction. The fictional card remains active, no staged event is added by these reads. The existing preflight snapshot test supplies the broader domain-row no-write check.

This is stricter boundary placement with the existing helper, not an expanded role or weakened RLS policy. It adds one canonical context read to a successful ordinary read; the transaction's repeatable/read-only mode is selected first and all old queries remain in the same transaction.

## Preservation proof

A byte comparison removed ONLY the added import line and direct call from the final reader and reproduced the entire base file exactly:
```
EXACT_OLD_BYTES_RETAINED_AFTER_REMOVING_TWO_ADDITIONS: true
ALL_SQL_AND_STRING_CONSTANTS_IDENTICAL: true
```
The AST string-constant list was also equal. The helper now executes its existing SELECT once more on successful reads; “SQL literals unchanged” does not mean query count unchanged.

These relevant files are byte-equal to base:
```
005fefe6b04d05d8cea69f28dc20860b6000abbec1e37277fd10f3169cc2b40b  packages/spine/tests/test_tenancy_guard.py
5de24c947c1dd998a559d712d09d41a517988861a28a1848875a692748945ad1  packages/spine/tests/test_disposition_preflight.py
8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24  packages/spine/tenancy.py
466025b006318a4bc9e85977e9008b5918a0cf7a63e4f33b96c4c7228a8698aa  packages/spine/console/holds.py
```
No test, scanner, canonical helper, projection/model, old assertion, migration or permission source changed. The map remained byte-equal and was not edited.

## Resource ownership, failures and clean release

Each acquisition checked exact container `spine-intake-test-pg-4650` absent; port10151 only. Cleanup was registered before acquisition. Two sequential DB lifetimes for baseline (unchanged structural test, ordinary behavior), three for final (two unchanged test classes, ordinary behavior). Both original classes' actual lifecycle was inspected: TenancyGuard closes its connection AND calls stop_db; DispositionPreflight registers stop_db/connection/client cleanup before startup. The wrapper records exact owned volumes and cleanup without editing either class.

Five anonymous volumes, each measured absent after its owning container was removed:
```
9da5322682a3d9878dc3867fa42f3c43b3e3fecc6420934f3aba34fa621888ae
633da781ecfec20b53abb4309d4a97515970498068c24d53edf401d747a8b6ad
8438f97ccfc7a2d0f7790e866acda76c9e521fa0126f9bf25f0373ad479a5ba6
d53c85a0cc049a23e8f00e9b7744002c36141743461069add8f4a70b266dcace
9e76c532708574ec5b0584d5be36a6e3b3e26a118c217a6268e5c243750b5377
```
For each, output records “No such container” and “no such volume” after cleanup. Both runner processes finished exit0. Workers1–6/7000 and shared resources were never inspected/touched. No scheduler or process remains armed.

The unchanged tenancy suite's existing isolated fixture creates and tears down its probe_engine_role/grants, as before; fresh migration setup likewise creates normal schema roles. “No new grant/config/schema” means no new product/source/deployment authority or changes outside those already-existing owned test setups. The maker added no grant operation or role to the fixture. Supplemental reader behavior uses the existing spine_app via SET ROLE.

No fixture/setup/check unexpectedly failed. Baseline's single expected structural assertion failed as required. Read-only navigation mistakes: an initial scoped rg named nonexistent tools/check_all.py; later a search for the route in api/app.py found none, and a bounded api search found its actual home console_api.py. Some large combined read output was truncated; the relevant guard, lifecycle, helper and reader regions were subsequently read directly. Starlette emitted its installed TestClient/httpx deprecation warning; no install or dependency edit was made. No automatic approval rejection occurred.

Commit explicitly sets BOTH author and committer:
```
Codex <[an address-shaped token the person-data guard refuses, redacted]>
```
Its contiguous trailers declare `Landing-Basis: unattended`, PR-36/ruling100, independent review pending; Codex session and attribution are present. Parent owns review/admission/landing. Source commit is not a SAFE verdict.

Final `git status --porcelain=v1` empty; HEAD67b51cf5596c5657f6e7477e726bc81b3ab319ab on codex/preflight-tenant-guard. **W1 released clean and source frozen for the independent door.** Full raw scripts/results follow, including baseline errors, final errors and all resource closures.

## Appendix A — exact executed checker/fixture runner


```python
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


```

## Appendix B — complete original baseline output

```text
{"label": "phase", "value": "before"}
{"label": "source", "value": "ae19132e9342c684167a677b56b9b5387204d11e"}
{"label": "absent_before_start", "value": {"name": "spine-intake-test-pg-4650", "exit": 1, "stderr": "Error response from daemon: No such container: spine-intake-test-pg-4650"}}
{"label": "owned_volumes", "value": ["9da5322682a3d9878dc3867fa42f3c43b3e3fecc6420934f3aba34fa621888ae"]}
test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD)
**DERIVED OVER THE PACKAGE, NOT OVER A LIST I MAINTAIN.** ... FAIL
{"label": "container_closed", "value": {"exit": 1, "stderr": "Error response from daemon: No such container: spine-intake-test-pg-4650"}}
{"label": "volume_closed", "value": {"name": "9da5322682a3d9878dc3867fa42f3c43b3e3fecc6420934f3aba34fa621888ae", "exit": 1, "stderr": "Error response from daemon: get 9da5322682a3d9878dc3867fa42f3c43b3e3fecc6420934f3aba34fa621888ae: no such volume"}}

======================================================================
FAIL: test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD)
**DERIVED OVER THE PACKAGE, NOT OVER A LIST I MAINTAIN.**
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/tests/test_tenancy_guard.py", line 592, in test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD
    self.assertEqual(
    ~~~~~~~~~~~~~~~~^
        [], offenders,
        ^^^^^^^^^^^^^^
    ...<6 lines>...
        "handed and looks full and valid, which is worse. Call the "
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        "guard, or add an EXEMPT entry with the reason it is safe")
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: [] != ['packages/spine/console/disposition_read.py']

Second list contains 1 additional elements.
First extra element 0:
'packages/spine/console/disposition_read.py'

- []
+ ['packages/spine/console/disposition_read.py'] : ['packages/spine/console/disposition_read.py'] compute a set from a tenant-scoped table without asserting the session can see that tenant. ~~'with the GUC unset RLS returns EMPTY and the caller reads it as nothing to do'~~ — RETIRED 2026-08-24 (this arc's re-door, F-2): that is the case only WHERE RLS BINDS. Where it does not, the read succeeds against whatever tenant it was handed and looks full and valid, which is worse. Call the guard, or add an EXEMPT entry with the reason it is safe

----------------------------------------------------------------------
Ran 1 test in 17.368s

FAILED (failures=1)
{"label": "expected_red", "value": "only disposition_read is named"}
{"label": "absent_before_start", "value": {"name": "spine-intake-test-pg-4650", "exit": 1, "stderr": "Error response from daemon: No such container: spine-intake-test-pg-4650"}}
{"label": "owned_volumes", "value": ["633da781ecfec20b53abb4309d4a97515970498068c24d53edf401d747a8b6ad"]}
{"label": "ordinary_context:postgres/valid/valid_card", "value": {"result": {"card_id": "00000000-0000-4000-8000-000000004650", "base": "active", "applicable": true, "holds": {"card_id": "00000000-0000-4000-8000-000000004650", "overlay": "none", "live_overlays": ["contact_attempted", "engaged"], "unserved": [], "in_flight": [], "open_tasks": [], "correction_holds": [], "rest_holds": []}, "audiences": [], "work_orders": [], "last_inch": [], "capabilities": {"finalizer": "unavailable", "reporter_return": "unavailable", "appeal": "unavailable", "acceptance_transfer": "unavailable", "late_proof": "not_evaluated", "same_human_evaluation": "not_evaluated"}}, "role": ["postgres", true, true], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()", "SELECT overlay, base FROM spine.cards WHERE tenant_id = %s AND card_id = %s", "SELECT audience_idx, status FROM spine.audiences WHERE tenant_id = %s AND card_id = %s AND status = 'unserved' ORDER BY audience_idx", "SELECT notice_id, audience_idx, state FROM spine.notices WHERE tenant_id = %s AND card_id = %s AND state = ANY(%s) ORDER BY created_at, notice_id", "SELECT task_id, kind, opened_at FROM spine.escalation_tasks WHERE tenant_id = %s AND card_id = %s AND resolved_at IS NULL ORDER BY opened_at", "SELECT spine.current_tenant()", "SELECT n.notice_id::text, n.state FROM spine.notices n WHERE n.tenant_id = %s AND n.card_id = %s AND n.state = ANY(%s) AND EXISTS (SELECT 1 FROM spine.cards c   WHERE c.tenant_id = %s AND c.card_id = n.card_id     AND c.base = 'active' AND c.resolve = 'verified_resolved'     AND c.protect = 'protect_complete') AND NOT EXISTS (SELECT 1 FROM spine.audiences a   WHERE a.tenant_id = %s AND a.card_id = n.card_id     AND a.status = 'served') AND EXISTS (SELECT 1 FROM spine.outbox o   WHERE o.tenant_id = %s AND o.side_effect_type = 'notice.dispatch'     AND o.payload_ref->>'notice_id' = n.notice_id::text     AND o.state IN ('pending', 'claimed')) ORDER BY n.created_at, n.notice_id", "SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s", "SELECT n.notice_id,n.audience_idx,n.state,n.harm_correction FROM spine.notices n WHERE n.tenant_id=%s AND n.card_id=%s ORDER BY n.created_at,n.notice_id", "SELECT d.notice_id,d.channel,d.state,count(*) FROM spine.delivery_projections d JOIN spine.notices n ON n.tenant_id=d.tenant_id AND n.notice_id=d.notice_id WHERE n.tenant_id=%s AND n.card_id=%s GROUP BY d.notice_id,d.channel,d.state ORDER BY d.notice_id,d.channel,d.state", "SELECT audience_idx,status,discharged_by,discharge_reason IS NOT NULL FROM spine.audiences WHERE tenant_id=%s AND card_id=%s ORDER BY audience_idx", "SELECT payload->>'wo_id',payload->>'cause' FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='workorder.closed' UNION SELECT payload->>'wo_id',payload->>'cause' FROM spine.events WHERE tenant_id=%s AND card_id=%s AND literal='workorder.closed'", "SELECT wo_id,state,created_at,abandoned FROM spine.work_orders WHERE tenant_id=%s AND card_id=%s ORDER BY created_at,wo_id", "SELECT r.task_id,r.notice_id,r.high_need,r.opened_at,r.resolved_at,r.resolved_by FROM spine.restore_reach_tasks r JOIN spine.notices n ON n.tenant_id=r.tenant_id AND n.notice_id=r.notice_id WHERE n.tenant_id=%s AND n.card_id=%s ORDER BY r.opened_at,r.task_id"]}}
{"label": "ordinary_context:postgres/valid/malformed_card", "value": {"type": "LookupError", "message": "not-a-card", "role": ["postgres", true, true], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"]}}
{"label": "ordinary_context:postgres/missing/valid_card", "value": {"type": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "role": ["postgres", true, true], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()"]}}
{"label": "ordinary_context:postgres/missing/malformed_card", "value": {"type": "LookupError", "message": "not-a-card", "role": ["postgres", true, true], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"]}}
{"label": "ordinary_context:postgres/mismatched/valid_card", "value": {"type": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "role": ["postgres", true, true], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()"]}}
{"label": "ordinary_context:postgres/mismatched/malformed_card", "value": {"type": "LookupError", "message": "not-a-card", "role": ["postgres", true, true], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"]}}
{"label": "ordinary_context:spine_app/valid/valid_card", "value": {"result": {"card_id": "00000000-0000-4000-8000-000000004650", "base": "active", "applicable": true, "holds": {"card_id": "00000000-0000-4000-8000-000000004650", "overlay": "none", "live_overlays": ["contact_attempted", "engaged"], "unserved": [], "in_flight": [], "open_tasks": [], "correction_holds": [], "rest_holds": []}, "audiences": [], "work_orders": [], "last_inch": [], "capabilities": {"finalizer": "unavailable", "reporter_return": "unavailable", "appeal": "unavailable", "acceptance_transfer": "unavailable", "late_proof": "not_evaluated", "same_human_evaluation": "not_evaluated"}}, "role": ["spine_app", false, false], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()", "SELECT overlay, base FROM spine.cards WHERE tenant_id = %s AND card_id = %s", "SELECT audience_idx, status FROM spine.audiences WHERE tenant_id = %s AND card_id = %s AND status = 'unserved' ORDER BY audience_idx", "SELECT notice_id, audience_idx, state FROM spine.notices WHERE tenant_id = %s AND card_id = %s AND state = ANY(%s) ORDER BY created_at, notice_id", "SELECT task_id, kind, opened_at FROM spine.escalation_tasks WHERE tenant_id = %s AND card_id = %s AND resolved_at IS NULL ORDER BY opened_at", "SELECT spine.current_tenant()", "SELECT n.notice_id::text, n.state FROM spine.notices n WHERE n.tenant_id = %s AND n.card_id = %s AND n.state = ANY(%s) AND EXISTS (SELECT 1 FROM spine.cards c   WHERE c.tenant_id = %s AND c.card_id = n.card_id     AND c.base = 'active' AND c.resolve = 'verified_resolved'     AND c.protect = 'protect_complete') AND NOT EXISTS (SELECT 1 FROM spine.audiences a   WHERE a.tenant_id = %s AND a.card_id = n.card_id     AND a.status = 'served') AND EXISTS (SELECT 1 FROM spine.outbox o   WHERE o.tenant_id = %s AND o.side_effect_type = 'notice.dispatch'     AND o.payload_ref->>'notice_id' = n.notice_id::text     AND o.state IN ('pending', 'claimed')) ORDER BY n.created_at, n.notice_id", "SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s", "SELECT n.notice_id,n.audience_idx,n.state,n.harm_correction FROM spine.notices n WHERE n.tenant_id=%s AND n.card_id=%s ORDER BY n.created_at,n.notice_id", "SELECT d.notice_id,d.channel,d.state,count(*) FROM spine.delivery_projections d JOIN spine.notices n ON n.tenant_id=d.tenant_id AND n.notice_id=d.notice_id WHERE n.tenant_id=%s AND n.card_id=%s GROUP BY d.notice_id,d.channel,d.state ORDER BY d.notice_id,d.channel,d.state", "SELECT audience_idx,status,discharged_by,discharge_reason IS NOT NULL FROM spine.audiences WHERE tenant_id=%s AND card_id=%s ORDER BY audience_idx", "SELECT payload->>'wo_id',payload->>'cause' FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='workorder.closed' UNION SELECT payload->>'wo_id',payload->>'cause' FROM spine.events WHERE tenant_id=%s AND card_id=%s AND literal='workorder.closed'", "SELECT wo_id,state,created_at,abandoned FROM spine.work_orders WHERE tenant_id=%s AND card_id=%s ORDER BY created_at,wo_id", "SELECT r.task_id,r.notice_id,r.high_need,r.opened_at,r.resolved_at,r.resolved_by FROM spine.restore_reach_tasks r JOIN spine.notices n ON n.tenant_id=r.tenant_id AND n.notice_id=r.notice_id WHERE n.tenant_id=%s AND n.card_id=%s ORDER BY r.opened_at,r.task_id"]}}
{"label": "ordinary_context:spine_app/valid/malformed_card", "value": {"type": "LookupError", "message": "not-a-card", "role": ["spine_app", false, false], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"]}}
{"label": "ordinary_context:spine_app/missing/valid_card", "value": {"type": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "role": ["spine_app", false, false], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()"]}}
{"label": "ordinary_context:spine_app/missing/malformed_card", "value": {"type": "LookupError", "message": "not-a-card", "role": ["spine_app", false, false], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"]}}
{"label": "ordinary_context:spine_app/mismatched/valid_card", "value": {"type": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "role": ["spine_app", false, false], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()"]}}
{"label": "ordinary_context:spine_app/mismatched/malformed_card", "value": {"type": "LookupError", "message": "not-a-card", "role": ["spine_app", false, false], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"]}}
{"label": "durable_card", "value": [["00000000-0000-4000-8000-000000004650", "active"]]}
{"label": "behavior_saved", "value": "/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/preflight-tenant-guard-4650-before-behavior.json"}
{"label": "container_closed", "value": {"exit": 1, "stderr": "Error response from daemon: No such container: spine-intake-test-pg-4650"}}
{"label": "volume_closed", "value": {"name": "633da781ecfec20b53abb4309d4a97515970498068c24d53edf401d747a8b6ad", "exit": 1, "stderr": "Error response from daemon: get 633da781ecfec20b53abb4309d4a97515970498068c24d53edf401d747a8b6ad: no such volume"}}
{"label": "completed", "value": "before"}

```

## Appendix C — complete original final output

```text
{"label": "phase", "value": "after"}
{"label": "source", "value": "ae19132e9342c684167a677b56b9b5387204d11e"}
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_a_param_form_tenant_filter_is_a_subject_the_prose_match_MISSED (packages.spine.tests.test_tenancy_guard.CensusDetectionTest.test_a_param_form_tenant_filter_is_a_subject_the_prose_match_MISSED)
A real reader whose query filters `tenant_id = %(t)s` never ... ok
test_the_literal_in_a_DOCSTRING_ALONE_is_NOT_a_subject (packages.spine.tests.test_tenancy_guard.CensusDetectionTest.test_the_literal_in_a_DOCSTRING_ALONE_is_NOT_a_subject)
A reword of prose must not change the verdict. When the only ... ok
{"label": "absent_before_start", "value": {"name": "spine-intake-test-pg-4650", "exit": 1, "stderr": "Error response from daemon: No such container: spine-intake-test-pg-4650"}}
{"label": "owned_volumes", "value": ["8438f97ccfc7a2d0f7790e866acda76c9e521fa0126f9bf25f0373ad479a5ba6"]}
test_AN_UNSET_CONTEXT_REFUSES_AND_A_MATCHING_ONE_PASSES (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_AN_UNSET_CONTEXT_REFUSES_AND_A_MATCHING_ONE_PASSES) ... ok
test_A_NON_CANONICAL_UUID_IS_THE_SAME_TENANT (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_A_NON_CANONICAL_UUID_IS_THE_SAME_TENANT)
A door passed an UPPER-CASE uuid and got a SPURIOUS refusal ... ok
test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD)
**DERIVED OVER THE PACKAGE, NOT OVER A LIST I MAINTAIN.** ... ok
test_NO_MODULE_KEEPS_A_PRIVATE_COPY_OF_THE_LAW (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_NO_MODULE_KEEPS_A_PRIVATE_COPY_OF_THE_LAW)
`triage/order.py` read the GUC itself and compared it by hand. ... ok
test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED)
**TOOTH TWO — the D-122 class, bounded at last.** The census ... ok
test_THE_HOLE_IS_REAL_FOR_A_ROLE_THAT_IS_NOT_A_SUPERUSER (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_THE_HOLE_IS_REAL_FOR_A_ROLE_THAT_IS_NOT_A_SUPERUSER)
**The measurement this suite structurally cannot make from ... ok
test_THE_REFUSAL_TELLS_A_BYPASSING_CONNECTION_THE_OPPOSITE (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_THE_REFUSAL_TELLS_A_BYPASSING_CONNECTION_THE_OPPOSITE)
**A file-header hedge does not travel. The log line does.** ... ok
test_THE_SEAL_REJECTS_THE_NEGATION_A_SUBSTRING_CHECK_ACCEPTS (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_THE_SEAL_REJECTS_THE_NEGATION_A_SUBSTRING_CHECK_ACCEPTS)
**A door's own breaking message, kept as the standard.** ... ok
test_TOOTH_TWO_actually_BITES (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_TOOTH_TWO_actually_BITES)
A detector trusted without a red witness is a rubber stamp ... ok
{"label": "container_closed", "value": {"exit": 1, "stderr": "Error response from daemon: No such container: spine-intake-test-pg-4650"}}
{"label": "volume_closed", "value": {"name": "8438f97ccfc7a2d0f7790e866acda76c9e521fa0126f9bf25f0373ad479a5ba6", "exit": 1, "stderr": "Error response from daemon: get 8438f97ccfc7a2d0f7790e866acda76c9e521fa0126f9bf25f0373ad479a5ba6: no such volume"}}
{"label": "absent_before_start", "value": {"name": "spine-intake-test-pg-4650", "exit": 1, "stderr": "Error response from daemon: No such container: spine-intake-test-pg-4650"}}
{"label": "owned_volumes", "value": ["d53c85a0cc049a23e8f00e9b7744002c36141743461069add8f4a70b266dcace"]}
test_disposed_drafts_leave_the_audience_owed (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_disposed_drafts_leave_the_audience_owed) ... SPINE_SESSION_SECRET is unset — signing operator sessions with an EPHEMERAL per-process key. Sessions will not survive a restart, and this is NOT for production; set SPINE_SESSION_SECRET at deploy.
ok
test_empty_and_nonactive_are_not_readiness_and_refusals_stay_flat (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_empty_and_nonactive_are_not_readiness_and_refusals_stay_flat) ... ok
test_last_inch_claim_is_not_a_receipt_and_read_writes_nothing (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_last_inch_claim_is_not_a_receipt_and_read_writes_nothing) ... ok
test_named_discharge_and_all_work_order_generations (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_named_discharge_and_all_work_order_generations) ... ok
test_reporter_read_keeps_its_existing_triage_only_scope (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_reporter_read_keeps_its_existing_triage_only_scope) ... ok
test_served_history_still_needs_a_final_update (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_served_history_still_needs_a_final_update) ... ok
{"label": "container_closed", "value": {"exit": 1, "stderr": "Error response from daemon: No such container: spine-intake-test-pg-4650"}}
{"label": "volume_closed", "value": {"name": "d53c85a0cc049a23e8f00e9b7744002c36141743461069add8f4a70b266dcace", "exit": 1, "stderr": "Error response from daemon: get d53c85a0cc049a23e8f00e9b7744002c36141743461069add8f4a70b266dcace: no such volume"}}

----------------------------------------------------------------------
Ran 17 tests in 31.488s

OK
{"label": "full_unchanged_modules", "value": {"tests": 17, "failures": 0, "errors": 0}}
{"label": "absent_before_start", "value": {"name": "spine-intake-test-pg-4650", "exit": 1, "stderr": "Error response from daemon: No such container: spine-intake-test-pg-4650"}}
{"label": "owned_volumes", "value": ["9e76c532708574ec5b0584d5be36a6e3b3e26a118c217a6268e5c243750b5377"]}
{"label": "ordinary_context:postgres/valid/valid_card", "value": {"result": {"card_id": "00000000-0000-4000-8000-000000004650", "base": "active", "applicable": true, "holds": {"card_id": "00000000-0000-4000-8000-000000004650", "overlay": "none", "live_overlays": ["contact_attempted", "engaged"], "unserved": [], "in_flight": [], "open_tasks": [], "correction_holds": [], "rest_holds": []}, "audiences": [], "work_orders": [], "last_inch": [], "capabilities": {"finalizer": "unavailable", "reporter_return": "unavailable", "appeal": "unavailable", "acceptance_transfer": "unavailable", "late_proof": "not_evaluated", "same_human_evaluation": "not_evaluated"}}, "role": ["postgres", true, true], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()", "SELECT spine.current_tenant()", "SELECT overlay, base FROM spine.cards WHERE tenant_id = %s AND card_id = %s", "SELECT audience_idx, status FROM spine.audiences WHERE tenant_id = %s AND card_id = %s AND status = 'unserved' ORDER BY audience_idx", "SELECT notice_id, audience_idx, state FROM spine.notices WHERE tenant_id = %s AND card_id = %s AND state = ANY(%s) ORDER BY created_at, notice_id", "SELECT task_id, kind, opened_at FROM spine.escalation_tasks WHERE tenant_id = %s AND card_id = %s AND resolved_at IS NULL ORDER BY opened_at", "SELECT spine.current_tenant()", "SELECT n.notice_id::text, n.state FROM spine.notices n WHERE n.tenant_id = %s AND n.card_id = %s AND n.state = ANY(%s) AND EXISTS (SELECT 1 FROM spine.cards c   WHERE c.tenant_id = %s AND c.card_id = n.card_id     AND c.base = 'active' AND c.resolve = 'verified_resolved'     AND c.protect = 'protect_complete') AND NOT EXISTS (SELECT 1 FROM spine.audiences a   WHERE a.tenant_id = %s AND a.card_id = n.card_id     AND a.status = 'served') AND EXISTS (SELECT 1 FROM spine.outbox o   WHERE o.tenant_id = %s AND o.side_effect_type = 'notice.dispatch'     AND o.payload_ref->>'notice_id' = n.notice_id::text     AND o.state IN ('pending', 'claimed')) ORDER BY n.created_at, n.notice_id", "SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s", "SELECT n.notice_id,n.audience_idx,n.state,n.harm_correction FROM spine.notices n WHERE n.tenant_id=%s AND n.card_id=%s ORDER BY n.created_at,n.notice_id", "SELECT d.notice_id,d.channel,d.state,count(*) FROM spine.delivery_projections d JOIN spine.notices n ON n.tenant_id=d.tenant_id AND n.notice_id=d.notice_id WHERE n.tenant_id=%s AND n.card_id=%s GROUP BY d.notice_id,d.channel,d.state ORDER BY d.notice_id,d.channel,d.state", "SELECT audience_idx,status,discharged_by,discharge_reason IS NOT NULL FROM spine.audiences WHERE tenant_id=%s AND card_id=%s ORDER BY audience_idx", "SELECT payload->>'wo_id',payload->>'cause' FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='workorder.closed' UNION SELECT payload->>'wo_id',payload->>'cause' FROM spine.events WHERE tenant_id=%s AND card_id=%s AND literal='workorder.closed'", "SELECT wo_id,state,created_at,abandoned FROM spine.work_orders WHERE tenant_id=%s AND card_id=%s ORDER BY created_at,wo_id", "SELECT r.task_id,r.notice_id,r.high_need,r.opened_at,r.resolved_at,r.resolved_by FROM spine.restore_reach_tasks r JOIN spine.notices n ON n.tenant_id=r.tenant_id AND n.notice_id=r.notice_id WHERE n.tenant_id=%s AND n.card_id=%s ORDER BY r.opened_at,r.task_id"]}}
{"label": "ordinary_context:postgres/valid/malformed_card", "value": {"type": "LookupError", "message": "not-a-card", "role": ["postgres", true, true], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()"]}}
{"label": "ordinary_context:postgres/missing/valid_card", "value": {"type": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "role": ["postgres", true, true], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()"]}}
{"label": "ordinary_context:postgres/missing/malformed_card", "value": {"type": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "role": ["postgres", true, true], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()"]}}
{"label": "ordinary_context:postgres/mismatched/valid_card", "value": {"type": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "role": ["postgres", true, true], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()"]}}
{"label": "ordinary_context:postgres/mismatched/malformed_card", "value": {"type": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "role": ["postgres", true, true], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()"]}}
{"label": "ordinary_context:spine_app/valid/valid_card", "value": {"result": {"card_id": "00000000-0000-4000-8000-000000004650", "base": "active", "applicable": true, "holds": {"card_id": "00000000-0000-4000-8000-000000004650", "overlay": "none", "live_overlays": ["contact_attempted", "engaged"], "unserved": [], "in_flight": [], "open_tasks": [], "correction_holds": [], "rest_holds": []}, "audiences": [], "work_orders": [], "last_inch": [], "capabilities": {"finalizer": "unavailable", "reporter_return": "unavailable", "appeal": "unavailable", "acceptance_transfer": "unavailable", "late_proof": "not_evaluated", "same_human_evaluation": "not_evaluated"}}, "role": ["spine_app", false, false], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()", "SELECT spine.current_tenant()", "SELECT overlay, base FROM spine.cards WHERE tenant_id = %s AND card_id = %s", "SELECT audience_idx, status FROM spine.audiences WHERE tenant_id = %s AND card_id = %s AND status = 'unserved' ORDER BY audience_idx", "SELECT notice_id, audience_idx, state FROM spine.notices WHERE tenant_id = %s AND card_id = %s AND state = ANY(%s) ORDER BY created_at, notice_id", "SELECT task_id, kind, opened_at FROM spine.escalation_tasks WHERE tenant_id = %s AND card_id = %s AND resolved_at IS NULL ORDER BY opened_at", "SELECT spine.current_tenant()", "SELECT n.notice_id::text, n.state FROM spine.notices n WHERE n.tenant_id = %s AND n.card_id = %s AND n.state = ANY(%s) AND EXISTS (SELECT 1 FROM spine.cards c   WHERE c.tenant_id = %s AND c.card_id = n.card_id     AND c.base = 'active' AND c.resolve = 'verified_resolved'     AND c.protect = 'protect_complete') AND NOT EXISTS (SELECT 1 FROM spine.audiences a   WHERE a.tenant_id = %s AND a.card_id = n.card_id     AND a.status = 'served') AND EXISTS (SELECT 1 FROM spine.outbox o   WHERE o.tenant_id = %s AND o.side_effect_type = 'notice.dispatch'     AND o.payload_ref->>'notice_id' = n.notice_id::text     AND o.state IN ('pending', 'claimed')) ORDER BY n.created_at, n.notice_id", "SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s", "SELECT n.notice_id,n.audience_idx,n.state,n.harm_correction FROM spine.notices n WHERE n.tenant_id=%s AND n.card_id=%s ORDER BY n.created_at,n.notice_id", "SELECT d.notice_id,d.channel,d.state,count(*) FROM spine.delivery_projections d JOIN spine.notices n ON n.tenant_id=d.tenant_id AND n.notice_id=d.notice_id WHERE n.tenant_id=%s AND n.card_id=%s GROUP BY d.notice_id,d.channel,d.state ORDER BY d.notice_id,d.channel,d.state", "SELECT audience_idx,status,discharged_by,discharge_reason IS NOT NULL FROM spine.audiences WHERE tenant_id=%s AND card_id=%s ORDER BY audience_idx", "SELECT payload->>'wo_id',payload->>'cause' FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='workorder.closed' UNION SELECT payload->>'wo_id',payload->>'cause' FROM spine.events WHERE tenant_id=%s AND card_id=%s AND literal='workorder.closed'", "SELECT wo_id,state,created_at,abandoned FROM spine.work_orders WHERE tenant_id=%s AND card_id=%s ORDER BY created_at,wo_id", "SELECT r.task_id,r.notice_id,r.high_need,r.opened_at,r.resolved_at,r.resolved_by FROM spine.restore_reach_tasks r JOIN spine.notices n ON n.tenant_id=r.tenant_id AND n.notice_id=r.notice_id WHERE n.tenant_id=%s AND n.card_id=%s ORDER BY r.opened_at,r.task_id"]}}
{"label": "ordinary_context:spine_app/valid/malformed_card", "value": {"type": "LookupError", "message": "not-a-card", "role": ["spine_app", false, false], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()"]}}
{"label": "ordinary_context:spine_app/missing/valid_card", "value": {"type": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "role": ["spine_app", false, false], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()"]}}
{"label": "ordinary_context:spine_app/missing/malformed_card", "value": {"type": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "role": ["spine_app", false, false], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()"]}}
{"label": "ordinary_context:spine_app/mismatched/valid_card", "value": {"type": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "role": ["spine_app", false, false], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()"]}}
{"label": "ordinary_context:spine_app/mismatched/malformed_card", "value": {"type": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "role": ["spine_app", false, false], "sql": ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY", "SELECT spine.current_tenant()"]}}
{"label": "durable_card", "value": [["00000000-0000-4000-8000-000000004650", "active"]]}
{"label": "behavior_saved", "value": "/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/preflight-tenant-guard-4650-after-behavior.json"}
{"label": "container_closed", "value": {"exit": 1, "stderr": "Error response from daemon: No such container: spine-intake-test-pg-4650"}}
{"label": "volume_closed", "value": {"name": "9e76c532708574ec5b0584d5be36a6e3b3e26a118c217a6268e5c243750b5377", "exit": 1, "stderr": "Error response from daemon: get 9e76c532708574ec5b0584d5be36a6e3b3e26a118c217a6268e5c243750b5377: no such volume"}}
{"label": "completed", "value": "after"}

```

## Appendix D — exact commit message

```text
console: assert tenant context directly in disposition reader

Add the canonical guard immediately after repeatable read-only transaction setup. The unchanged derived tenancy sweep fails only on this reader before the edit and passes afterward; its delegated read_holds guard remains intact. No SQL literals, models, projection logic, tests, instruments or permissions change.

Both unchanged relevant modules pass all 17 tests. Ordinary before/after checks under spine_app and the bypassing owner preserve valid projections and valid-card refusal messages. With both invalid context and malformed card, the tenant refusal now precedes card LookupError; the typed HTTP route validates card UUIDs before this reader. Architecture map and diff checks pass. Independent nonbuilder review and combined integration remain owed.

Landing-Basis: unattended · PR-36 and ruling 100 · bounded direct reader guard under the door; independent review pending
Codex-Session: maker4650 · preflight-tenant-guard · 2026-09-28
Co-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>


```
