*Landed copy: 38 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# Overflow under spine_app — investigator 4650

2026-09-28. GPT-6 Astra high; independent report-only investigation. No agents spawned. **RED: application-role overflow completion is broken at exact main ac26388c7d8173a6d0942dbbfb351a58ace913b3. No cure implemented or capability admitted.**

The measured failure is precise: already acknowledged queued reports remain intact; a later new submission fails with HTTP 500 before becoming durable, and the standing worker exits. Calling that later submission “wholly lost” is defensible only as “not stored by this failed request.” It must not imply that a successfully acknowledged report disappeared or that the API silently acknowledged the failed request. Neither occurred.

## Authority, exact checkout and pre-witness

Assignment: scratchpad/briefs/overflow-app-role-INVESTIGATE-4650.md, read whole. T2 near report preservation and database authority, report-only. Applicable door/adapter and walls were read in this continuing session; Card/pins rechecked before this investigation. No vault or forbidden lanes, held verifier, legacy helper, live deployment or real transport used.

Pin output carried from orientation:
```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  ~/.codex/worktrees/percard-sort-door/Libration AI Platform/1_Vision.md
```

Sole source checkout:
`~/.codex/worktrees/percard-sort-door/Libration AI Platform`.
Selected a new `codex/overflow-app-role-investigation` branch at verified local `origin/main` ac26388c7d8173a6d0942dbbfb351a58ace913b3. No fetch, remote action, source commit or source edit. Main and HEAD still agree. Prior watcher/cure/PR-34 refs were preserved:
```
codex/stopped-beat-watch                 e956e6bea110c7aca1cac93701923a1b8abb0d2f
codex/stopped-beat-watch-cure-4650        1296b7a713ce12330c27061ddc690c1bc7cdef22
codex/console-session-reads-door-4650    b2abf8b44cc3519be143d2609ed4fc9ba56fb5ca
```

Applied the investigation skill at `~/.codex/skills/gstack-investigate/SKILL.md`: trace source/history, state a hypothesis, reproduce, test the cause. The explicit report-only brief controls: no implementation, freeze/stamp, global skill helpers, telemetry writes, artifact sync or broad full suite.

Pre-fixture statement, issued before writing/running the witness:

> The ordinary witness will submit 20 distinct fictional reports and real overflow through the production path, then let the 60-second window expire naturally. I’ll exercise the unchanged API and worker as spine_app, compare fresh database reads before and after, and separately check existing poison-row and unchanneled-row handling. The fixture will own only worker 4650 and its database volume.

Hypothesis: the three existing DELETE operations conflict with the intended role; valid drain fails after tentative intake, then the broad poison handler tries a second forbidden DELETE. Transaction rollback should preserve the old row, while the opportunistic drain prevents the current request from reaching its own insert. The worker's WORLD filter should fail to catch this permanent permission error. This was a hypothesis before the fixture and is now measured.

## Acceptance and source diagnosis

Read the WHOLE current-main `exchange/CAPABILITY_LEDGER.md:335` row R-S1.overflow-delete. It records RED/refusal, static latent evidence at 96a6c051, application DELETE absent on spine but intentionally present on intake_meta, and the acceptance **“no report is lost when the damper runs as spine_app.”** This investigation supplies new local evidence; it does not edit that row, adopt all its historical wording, or turn it green.

Load-bearing source at ac26388c:

- `db/migrations/0116_the_role_that_rls_binds.sql:27–32,50–77`: NOSUPERUSER/NOBYPASSRLS, S/I/U on spine, intentionally no DELETE; intake_meta S/I/U/D is a person-blind expiring cache exception. Default privileges retain that distinction.
- `packages/spine/tests/test_access_matrix.py:393–432`: generated runtime-rule assertion requires DELETE false on every spine table and true on intake_meta. The fixture ran that existing assertion against its fully migrated DB and it PASSED. This is a real contract conflict, not a missing grant to add casually.
- `packages/spine/intake/damper.py:84–87`: 20 unverified admissions per 60-second window. `:126–140`: WORLD excludes ProgrammingError/InsufficientPrivilege. `:736–910`: submit validates, takes tenant/channel lock in an outer transaction, then drains BEFORE it records the new submission when there is headroom.
- `:925–1021`: each valid claim and intake run in a transaction/savepoint, followed by DELETE at 977. Non-WORLD errors after a claim enter a fresh poison transaction: quarantine INSERT then DELETE at 1012. SQLSTATE42501 is outside WORLD, so a permission failure is incorrectly treated as a claim about row quality. The second DELETE rolls back the tentative quarantine too.
- `:1042–1105`: sweep_unchanneled claims, copies to quarantine and deletes in ONE transaction. Its DELETE at 1100 also fails.
- `packages/spine/intake/intake.py:149 onward`: card, envelope, Report and report.received staging event are transactional together. On the failed valid drain all these tentative additions roll back. “Staged” is the accurate term: this witness does not fold/seal the staged events.
- `packages/spine/api/app.py:149–155,614–648`: actual API opens an autocommit connection, sets tenant context and calls submit_report. No database-error handler converts this failure to a successful ReportOut. Measured HTTP 500 confirms that control flow.
- `packages/spine/intake/worker.py:132–184,234–259`: drain_tick sweeps unchanneled first, then uses channel-specific locks/headroom and one-row drains. run_forever catches only WORLD. The real unchanged loop exited on 42501.
- `packages/spine/tests/test_damper.py:47–85,595–620,1025–1044`: ordinary tests use owner/superuser connections, including the privacy witness requiring raw queue words/contact to disappear after successful transfer and the malformed-provenance poison fixture. The owner-positive behavior cannot establish app-role readiness.

Schema/reader/history evidence read:

- 0004 creates person-bearing raw payload queue in spine with FORCE RLS and a drained_at field; its separate intake_meta schema is explicitly sequestered metadata for verification/dedup, never a general plaintext queue.
- 0008 defines claim/age/admission index rationale and loud-failure compatibility requirements. 0010 derives channel from payload; past copied-column skew dead-lettered valid reports during an ordinary rolling deploy. 0012 adds not_before; 0100 expands GENERATED channel vocabulary to SMS without moving table identity.
- 0020/0023 expose console.intake_backlog counts/age/deferred counts through column-level grants excluding payload; the view filters drained_at IS NULL.
- Current production claim, backlog, age, queued-channel and unchanneled reads generally **do not** filter drained_at. The column's existence therefore does not make a stamp-based cure safe.
- 0110 pins one OPEN quarantine per tenant + source overflow identity. Its preserved source marker and quarantine evidence must survive any cure; concurrent loser behavior is separately recorded, not changed here.
- D-080's integration docket (`DECISIONS.md:4498–4530`) addresses orchestrator queue placement/grants and explicitly says job payloads are refs, never person-content. It does not authorize moving this raw member-content queue into a permissive cache or an orchestration table.
- Live catalog: overflow owned by postgres, RLS enabled AND forced; tenant_isolation applies to ALL via tenant_id = spine.current_tenant(); no non-internal overflow triggers. The absence of a queue trigger is not permission to bypass record/retention law. This queue is operational mutable storage beside append-only records, and the distinction needs an explicit lifecycle contract.

## Exact execution and owned resources

Reproduction source:
`scratchpad/makers/overflow-app-role-4650-witness.py`.
Full original output:
`scratchpad/makers/overflow-app-role-4650-witness.out`.
Both are outside repository source. Their whole contents are appended below.

Executed from W1:
```sh
PYTHONDONTWRITEBYTECODE=1 python3 /private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/overflow-app-role-4650-witness.py > /private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/overflow-app-role-4650-witness.out 2>&1
```
The authorized isolated-fixture escalation was accepted. Process session55783 completed exit0: the witness assertions PASSED because the intended defect was reproduced. That is **not** a green capability verdict.

Worker4650 maps to container `spine-intake-test-pg-4650`, port10151. Before acquisition:
```
exit1: Error response from daemon: No such container: spine-intake-test-pg-4650
```
Cleanup was registered by atexit BEFORE start_db, with a finally cleanup as well. Existing db_util applied the repository's complete current migration series; no SQL grant or schema was modified beyond normal fresh-database fixture startup. Only this exact container and its owned anonymous volume were inspected/removed. No shared container, volume, process or other worker was inspected or touched.

Primary application calls use existing `SET ROLE spine_app`, as the 0116/apply-harness role probe does. For the real FastAPI TestClient and worker subprocess, process-local libpq options select that same existing role on each real connection; live current_user was asserted spine_app. No monkeypatch of production methods, no fake database, no new role or grant, and no persisted/deployment configuration change. Session_user remains postgres because this is the existing SET ROLE probe mechanism; current_user is spine_app with rolsuper=false and rolbypassrls=false.

The API test is in-process HTTP through FastAPI TestClient, not a deployed server/browser/TLS measurement. The worker is a real separate Python process running production run_forever against the owned DB; it exits before the 20-second subprocess deadline. No world/storage/security fault injection. Waiting was real wall-clock time. All authored data is fictional; references use member-4650@example.edu.

## Durable observations

All snapshots open a **fresh independent owner reader**, filter the specified fixture tenant, and query queue payload/identity/clocks, reports/cards/staging/envelopes/quarantine counts, plus exact text matches where relevant. This sees committed facts independently of the failed connection and its RLS context.

| Ordinary case | Target result | Fresh-reader durable result |
|---|---|---|
| App-role 20 distinct production submissions | 20 admitted | 20 Reports/cards/staged events/envelopes |
| Next real submit | overflowed | original payload and overflow_id stored |
| Real API submission at full window | HTTP200, queued | second payload stored; total queue2 |
| Natural61s wait | headroom20 | no stored timestamp changed by fixture |
| App-role valid drain, limit1 | 42501 at successful-row DELETE, then 42501 at poison DELETE | Entire before/after snapshot equal: queue2, Reports20, cards20, staging20, envelopes20, quarantine0 |
| Post-window new API submission | HTTP500 Internal Server Error | Old queue identical; new text Reports0/queue0; no extra card/stage/envelope/quarantine |
| Same-input immediate retry | HTTP500 again | No claim that this is transient or automatically retryable; unchanged role remains stuck |
| Ordinary separate campus_email submit | admitted | Other channel can accept in this small fixture |
| Separate fictional tenant member_web submit | admitted | Other tenant works; its app-role read of first tenant's queue returns0 |
| Real unchanged worker process | exit1, InsufficientPrivilege stack at both DELETEs | No progress of valid rows; subsequent owner baseline finds both original rows |
| Owner baseline on SAME two valid rows | two drained | Exactly one Report per queued text, queue0, no quarantine |
| Same rejected input after baseline queue progress | HTTP200 admitted | The input is valid; same app role works once that blocking queue is consumed |
| Historical malformed-provenance queued row, app drain | initial ValueError then42501 | Queue1 remains byte-for-byte, no new quarantine or typed facts |
| Same poison row, owner baseline | returns[] | Queue0 and exactly1 open quarantine retaining source/id/payload/reason |
| Historical unchanneled queued row, app sweep | 42501 | Queue1 unchanged, prior quarantine1 unchanged |
| Same unchanneled condition, app drain_tick | 42501 before per-channel work | First sweep can abort the tick |
| Same unchanneled row, owner baseline | swept1 | Queue0 and quarantine2 total |

First two real overflow identities:
`c3bafc2e-c830-48e7-8ff4-05fb981d4637` and
`45d60ffb-90b6-458b-bb7e-be0a1ed024a4`.
The current refused content is “Fixture 4650 current north hall door closer account.” Before owner progress it exists in neither queue nor Reports and produces no extra typed facts.

The real simple fixture phrases were classified `lep_low_confidence` by the unchanged heuristic, not forced to normal. Both queue entries had not_before NULL, so they were immediately eligible after admission headroom returned. This does not measure every priority class or deferred queue behavior.

Channel and tenant results are bounded: these cases prove the failing member_web cleanup did not mutate another tenant's rows and did not stop this other-channel arrival. They do not prove that every worker schedule or backlog pressure is channel-independent. In particular the worker's initial unchanneled sweep is tenant-wide, and a later channel loop can stop at the first propagated failure.

The poison/unchanneled rows are explicitly **legacy malformed starting states**, inserted directly like existing ordinary tests. Current submit validation rejects such malformed input before enqueue; these cases do not claim it currently manufactures them. They exercise distinct extant cleanup paths without artificial exceptions or monkeypatches.

## Root cause, corrected severity claim and scope

P1 at the intended app-role cut: the implementation's successful consume operation requires a capability the role law forbids. The system can acknowledge queueing, but cannot complete any of the three consume paths as spine_app. A subsequent submission in the same affected channel reaches the broken opportunistic drain before its own durable write. The API fails loudly and the request's new report is unrecorded. With unchanged grants, immediate retry is deterministic failure; the witness's owner baseline is diagnostic context, **not a proposal to deploy as owner**.

Second defect: permission/configuration failure is mislabeled internally as row poison. The failed quarantine transaction prevents a false durable quarantine in today's exact state. That rollback should not be mistaken for a sound classification. Adding permission only to one of the deletes or swallowing the last error could turn this into actual false dead-lettering or misleading success. A cure must preserve the valid row and distinguish service/configuration failure from malformed report data.

The current refusal's strongest interpretation should be corrected by append-only parent record, if parent chooses: **no observed deletion of an acknowledged queued report; measured unacknowledged rejection of a valid new request plus permanent drain failure and worker termination.** Report preservation acceptance remains RED. This is a real gap without exaggerating it into silent acknowledged loss.

This is a local exact-main reproduction, not a deployment/readiness/full-suite assertion. No outbound send, event fold, end-to-end erasure, crash/interleave/duplicate race, latency benchmark, rolling upgrade or live deployment was run. Targeted role-rule test plus ordinary valid/poison/unchanneled paths are the checks necessary for this diagnosis.

## Smallest viable alternatives and recommendation

**Do not cure this with a broad DELETE grant, move raw payload into intake_meta, stamp drained_at while leaving plaintext, or run the production worker as superuser.** Each contradicts an existing concrete boundary or leaves the measured failure's substance.

1. **Narrow transfer-completion capability on the existing queue identity — preferred candidate for a bounded design decision.** A purpose-specific privileged operation can keep the table, GENERATED channel, indexes, existing queue ids, RLS-facing readers and quarantine source identity stable. It must consume exactly one tenant-bound queue item only as part of a successful durable transfer to its proper Report/staging/envelope destination or quarantine destination, in the same transaction; no generic delete-by-id capability. Direct DELETE table privilege on spine_app can remain false. This is smaller in reader/upgrade impact than relocation or tombstones.

   But a SECURITY DEFINER wrapper that merely deletes a supplied UUID is **not** an adequate solution: it introduces record-destruction power through EXECUTE despite a green table-grant matrix. Its owner, fixed search_path, schema qualification, PUBLIC execute revocation, explicit tenant guard, forced-RLS/bypass behavior, row locking, target binding and rollback contract need design and independent adversarial review before any SQL exists. Current Python intake returns report/card ids but there is no proven durable queue-to-Report transfer key in this investigation; a valid matching destination/provenance binding must be designed, not assumed from “some report id exists.” The quarantine branch already preserves overflow_id and one-open uniqueness; retain both. A helper implemented under a superuser definer does not become tenant-safe merely because the table says FORCE RLS.

   **Governance fork for parent:** 0116's explanatory promise says the runtime cannot DELETE in spine at all. Whether a restrained consume capability is an authorized distinction from arbitrary record destruction needs an explicit decision. Table-grant equality alone cannot rule it. This report recommends evaluating this candidate first; it does not grant that authority or select an implementation by fiat.

2. **In-place queue lifecycle with redacted terminal records, no new DELETE authority.** Atomically transfer and mark terminal while removing raw payload/contact from the queue and retaining only a non-person-bearing receipt/link. This preserves object ids/schema and uses existing update capability. It is the candidate if the strict “no runtime deletion through any capability” interpretation is retained.

   It is not the one-line `drained_at = now()` fix: claim/backlog/age/channel/unchanneled readers must all agree on active rows, GENERATED channel becomes NULL when payload is emptied, and an old worker could then dead-letter the terminal row. Queue counts/indexes/console grants, retention/storage growth, state-transition integrity, receipt binding, historical source marker and concurrency all require explicit migration and compatibility handling. Every terminal branch must remove raw words/contact; successful transfer cannot leave a second unshreddable copy. Old/new-code overlap must be proven safe or prevented by an explicit loud version/activation contract. Append-only domain history and mutable queue bookkeeping must remain distinct.

3. **Dedicated queue-storage schema/lifecycle migration.** A separate RLS-bound operational namespace with narrowly justified grants could make queue cleanup explicit and leave spine's direct no-DELETE rule intact. This is architecturally plausible but wider: new ownership/default privileges, whole access-matrix rule, migration dependencies/views, stable quarantine source identity, indexes, current and old writers/readers, upgrade data movement, and raw-content retention all change. Historical identities must not be rewritten just because a physical schema moves. D-080's ref-only orchestrator queue is not a license to store member text there. No evidence here supports blindly selecting this as the smallest correction.

Error handling also needs a narrow companion change whichever lifecycle wins: a missing permission must never be filed as poison. Preserve the row and surface an honest service/configuration failure; do not turn every ProgrammingError into WORLD and conceal actual source/schema mistakes. A reconnect/retry loop does not cure a permanent missing privilege. Persisting new arrivals before optional drain, or independently isolating a failed opportunistic drain, could bound arrival failure, but without safe queue completion it merely accumulates acknowledged reports forever and cannot earn this acceptance on its own.

**Recommended next bounded work:** parent records the measured P1 and resolves the consume-authority interpretation; a maker then writes one reviewed lifecycle design, including an upgrade sequence and app-role tests, before source/migration changes. Prefer the specific transfer-completion candidate if that authority is explicitly acceptable; otherwise design the redacted-terminal alternative. Keep general record deletion unavailable and avoid a schema move without stronger need.

Minimum evidence owed by any future cure: real spine_app success for all three branches, a post-window current request that is durably admitted/queued, exact-once old transfer under retries/concurrency, no false poison on authority failure, wrong/missing tenant and mismatched destination refusal, untouched other queue ids, no surviving raw plaintext after successful transfer, original quarantine history/re-admission behavior, actual worker continuation, matrix plus executable-capability audit, and old/new schema/code compatibility. These are proposed future checks; none is claimed as already passed for a cure.

## Failed commands, warnings, closure and release

No fixture setup failed and no fixture rerun occurred. There was one complete fresh-DB witness run. Original output is preserved without rewriting.

Read-only navigation mistakes: first attempted `packages/spine/migrations/0116_the_role_that_rls_binds.sql`, which does not exist; corrected to `db/migrations/0116_the_role_that_rls_binds.sql`. Later guessed `db/migrations/0110_one_quarantine_per_queued_report.sql`, which does not exist; exact filename discovered by scoped rg and then read as `0110_one_dead_letter_per_destroyed_report.sql`. Some bounded rg searches returned no matches and therefore stopped dependent `&&` reads; those required reads were subsequently issued explicitly. None wrote source or influenced runtime evidence.

FastAPI/Starlette emitted its installed TestClient/httpx deprecation warning. No install or dependency change was attempted. Witness assertions and real responses still completed.

Cleanup in the accepted fixture process closed tracked connections and removed only owned container+volume:
```
container_closure: exit1 (inspect after owned removal)
owned_volume_closure:
  name: 6c3c1b4e84c53731d378887e3191be57127b7759bfa79527a432fd33c39dfd04
  exit1: Error response from daemon: get ...: no such volume
source_status_after: ""
```
The subprocess had already exited1 as measured; the witness process exited0. No owned process remains armed. The fixture runner is preserved as evidence, not scheduled.

Final read-only source check: `git status --porcelain=v1` empty; HEAD and origin/main both ac26388c7d8173a6d0942dbbfb351a58ace913b3; branch codex/overflow-app-role-investigation; unstaged and cached diffs exit0. A readlink check returned1 because web/node_modules is an existing directory, not a symlink; exact-path ls confirmed its presence. It was neither written nor cleaned.

One redundant post-run container inspect issued outside the accepted fixture escalation could not connect to the Docker socket (“permission denied while trying to connect to the docker API”). It was not an automatic approval-review rejection, and was not retried or worked around. The accepted fixture process's successful daemon responses above establish owned cleanup; the denied redundant read establishes nothing further. No approval question is required to complete this report.

**W1 released clean for parent.** All source branches preserved; no source/grant/migration/configuration/admission/ledger/register change. Only scratch report, witness source and original output were added. Parent owns any append-only record correction, next design, admission and landing.

## Appendix A — complete executed witness source


```python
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


```

## Appendix B — complete original witness output

```text
{"label": "source", "value": "ac26388c7d8173a6d0942dbbfb351a58ace913b3"}
{"label": "source_status_before", "value": ""}
{"label": "pre_acquisition", "value": {"container": "spine-intake-test-pg-4650", "exit": 1, "port": 10151, "stderr": "Error response from daemon: No such container: spine-intake-test-pg-4650"}}
{"label": "owned_mounts", "value": [{"Destination": "/var/lib/postgresql", "Driver": "local", "Mode": "", "Name": "6c3c1b4e84c53731d378887e3191be57127b7759bfa79527a432fd33c39dfd04", "Propagation": "", "RW": true, "Source": "/var/lib/docker/volumes/6c3c1b4e84c53731d378887e3191be57127b7759bfa79527a432fd33c39dfd04/_data", "Type": "volume"}]}
{"label": "role", "value": ["spine_app", "postgres", false, false]}
{"label": "privileges", "value": [false, true]}
{"label": "unchanged_runtime_role_rule", "value": "PASS"}
{"label": "production_fill", "value": ["admitted", "admitted", "admitted", "admitted", "admitted", "admitted", "admitted", "admitted", "admitted", "admitted", "admitted", "admitted", "admitted", "admitted", "admitted", "admitted", "admitted", "admitted", "admitted", "admitted"]}
{"label": "production_overflow", "value": {"disposition": "overflowed", "overflow_id": "c3bafc2e-c830-48e7-8ff4-05fb981d4637"}}
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
{"label": "full_window_api", "value": {"body": "{\"disposition\":\"queued\",\"card_id\":null,\"report_id\":null,\"emergency_redirect\":false,\"safety_line_elevated\":false}", "status": 200}}
{"label": "api_dsn_role", "value": ["spine_app"]}
{"label": "durable_before_window_expires", "value": {"counts": {"cards": 20, "dek_registry": 20, "event_staging": 20, "intake_overflow": 2, "reports": 20, "staging_quarantine": 0}, "quarantines": [], "queue": [["c3bafc2e-c830-48e7-8ff4-05fb981d4637", {"content_text": "Fixture 4650 queued west hall handrail account.", "occurred_at": null, "provenance": {"chain": "direct", "source": "member_web"}, "reporter_ref": "member-4650@example.edu", "source_channel": "member_web", "verification_tier": "unverified"}, "lep_low_confidence", "member_web", "2026-09-28 02:56:37.055699+00:00", null, null], ["45d60ffb-90b6-458b-bb7e-be0a1ed024a4", {"content_text": "Fixture 4650 queued south hall accessible entry account.", "occurred_at": null, "provenance": {"chain": "direct", "source": "member_web", "time": "2026-09-28T02:56:37.524985+00:00"}, "reporter_ref": "member-4650@example.edu", "source_channel": "member_web", "verification_tier": "unverified"}, "lep_low_confidence", "member_web", "2026-09-28 02:56:37.524548+00:00", null, null]], "texts": {"Fixture 4650 queued south hall accessible entry account.": {"queue": 1, "reports": 0}, "Fixture 4650 queued west hall handrail account.": {"queue": 1, "reports": 0}}}}
{"label": "natural_window_wait_remaining", "value": 40.99}
{"label": "natural_window_wait_remaining", "value": 20.99}
{"label": "natural_window_wait_remaining", "value": 0.98}
{"label": "natural_window_wait_remaining", "value": 0}
{"label": "post_window_headroom", "value": 20}
{"label": "valid_queue_app_drain", "value": {"errors": [{"message": "permission denied for table intake_overflow", "sqlstate": "42501", "type": "InsufficientPrivilege", "world": false}, {"message": "permission denied for table intake_overflow", "sqlstate": "42501", "type": "InsufficientPrivilege", "world": false}], "traceback": "Traceback (most recent call last):\n  File \"~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/intake/damper.py\", line 976, in _drain_locked\n    cur.execute(  # census W1\n    ~~~~~~~~~~~^^^^^^^^^^^^^^\n        \"DELETE FROM spine.intake_overflow WHERE \"\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n        \"tenant_id = %s AND overflow_id = %s\",\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n        (tenant_id, overflow_id))\n        ^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"~/Library/Python/3.14/lib/python/site-packages/psycopg/cursor.py\", line 117, in execute\n    raise ex.with_traceback(None)\npsycopg.errors.InsufficientPrivilege: permission denied for table intake_overflow\n\nDuring handling of the above exception, another exception occurred:\n\nTraceback (most recent call last):\n  File \"/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/overflow-app-role-4650-witness.py\", line 50, in attempt\n    value=fn()\n  File \"/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/overflow-app-role-4650-witness.py\", line 120, in <lambda>\n    fail=attempt(\"valid_queue_app_drain\",lambda:damper.drain_overflow(app,tenant_id=T,source_channel=\"member_web\",limit=1))\n                                                ~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/intake/damper.py\", line 922, in drain_overflow\n    return _drain_locked(conn, tenant_id=tenant_id,\n                         source_channel=source_channel, limit=limit)\n  File \"~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/intake/damper.py\", line 1011, in _drain_locked\n    cur.execute(  # census W2\n    ~~~~~~~~~~~^^^^^^^^^^^^^^\n        \"DELETE FROM spine.intake_overflow WHERE \"\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n        \"tenant_id = %s AND overflow_id = %s\",\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n        (tenant_id, claimed[\"id\"]))\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"~/Library/Python/3.14/lib/python/site-packages/psycopg/cursor.py\", line 117, in execute\n    raise ex.with_traceback(None)\npsycopg.errors.InsufficientPrivilege: permission denied for table intake_overflow\n"}}
{"label": "durable_after_failed_drain", "value": {"counts": {"cards": 20, "dek_registry": 20, "event_staging": 20, "intake_overflow": 2, "reports": 20, "staging_quarantine": 0}, "quarantines": [], "queue": [["c3bafc2e-c830-48e7-8ff4-05fb981d4637", {"content_text": "Fixture 4650 queued west hall handrail account.", "occurred_at": null, "provenance": {"chain": "direct", "source": "member_web"}, "reporter_ref": "member-4650@example.edu", "source_channel": "member_web", "verification_tier": "unverified"}, "lep_low_confidence", "member_web", "2026-09-28 02:56:37.055699+00:00", null, null], ["45d60ffb-90b6-458b-bb7e-be0a1ed024a4", {"content_text": "Fixture 4650 queued south hall accessible entry account.", "occurred_at": null, "provenance": {"chain": "direct", "source": "member_web", "time": "2026-09-28T02:56:37.524985+00:00"}, "reporter_ref": "member-4650@example.edu", "source_channel": "member_web", "verification_tier": "unverified"}, "lep_low_confidence", "member_web", "2026-09-28 02:56:37.524548+00:00", null, null]], "texts": {"Fixture 4650 queued south hall accessible entry account.": {"queue": 1, "reports": 0}, "Fixture 4650 queued west hall handrail account.": {"queue": 1, "reports": 0}}}}
{"label": "post_window_api", "value": {"body": "Internal Server Error", "status": 500}}
{"label": "durable_after_rejected_current", "value": {"counts": {"cards": 20, "dek_registry": 20, "event_staging": 20, "intake_overflow": 2, "reports": 20, "staging_quarantine": 0}, "quarantines": [], "queue": [["c3bafc2e-c830-48e7-8ff4-05fb981d4637", {"content_text": "Fixture 4650 queued west hall handrail account.", "occurred_at": null, "provenance": {"chain": "direct", "source": "member_web"}, "reporter_ref": "member-4650@example.edu", "source_channel": "member_web", "verification_tier": "unverified"}, "lep_low_confidence", "member_web", "2026-09-28 02:56:37.055699+00:00", null, null], ["45d60ffb-90b6-458b-bb7e-be0a1ed024a4", {"content_text": "Fixture 4650 queued south hall accessible entry account.", "occurred_at": null, "provenance": {"chain": "direct", "source": "member_web", "time": "2026-09-28T02:56:37.524985+00:00"}, "reporter_ref": "member-4650@example.edu", "source_channel": "member_web", "verification_tier": "unverified"}, "lep_low_confidence", "member_web", "2026-09-28 02:56:37.524548+00:00", null, null]], "texts": {"Fixture 4650 current north hall door closer account.": {"queue": 0, "reports": 0}, "Fixture 4650 queued south hall accessible entry account.": {"queue": 1, "reports": 0}, "Fixture 4650 queued west hall handrail account.": {"queue": 1, "reports": 0}}}}
{"label": "same_input_retry_unchanged_role", "value": {"body": "Internal Server Error", "status": 500}}
{"label": "other_channel_admission", "value": {"card_id": "d4da49ca-f364-4a92-a258-c11b6142e0a6", "disposition": "admitted", "report_id": "7f609fc3-03c5-4bef-a339-816b72998cf9"}}
{"label": "other_tenant_admission", "value": {"card_id": "e36038dd-a3ad-4754-84ef-9fd4c61ec39f", "disposition": "admitted", "report_id": "e506f243-ad65-490b-af8e-6c9737f95063"}}
{"label": "other_tenant_RLS_queue_visibility", "value": 0}
{"label": "real_worker_process", "value": {"exit": 1, "stderr": "Traceback (most recent call last):\n  File \"~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/intake/damper.py\", line 976, in _drain_locked\n    cur.execute(  # census W1\n    ~~~~~~~~~~~^^^^^^^^^^^^^^\n        \"DELETE FROM spine.intake_overflow WHERE \"\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n        \"tenant_id = %s AND overflow_id = %s\",\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n        (tenant_id, overflow_id))\n        ^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"~/Library/Python/3.14/lib/python/site-packages/psycopg/cursor.py\", line 117, in execute\n    raise ex.with_traceback(None)\npsycopg.errors.InsufficientPrivilege: permission denied for table intake_overflow\n\nDuring handling of the above exception, another exception occurred:\n\nTraceback (most recent call last):\n  File \"<string>\", line 1, in <module>\n    from packages.spine.intake.worker import run_forever; import os; run_forever(os.environ['SPINE_DATABASE_URL'],tenant_id=os.environ['SPINE_TENANT_ID'],interval=0.1)\n                                                                     ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/intake/worker.py\", line 237, in run_forever\n    out = drain_tick(conn, tenant_id=tenant_id)\n  File \"~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/intake/worker.py\", line 171, in drain_tick\n    got = damper.drain_overflow(\n        conn, tenant_id=tenant_id,\n        source_channel=channel, limit=1)\n  File \"~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/intake/damper.py\", line 922, in drain_overflow\n    return _drain_locked(conn, tenant_id=tenant_id,\n                         source_channel=source_channel, limit=limit)\n  File \"~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/intake/damper.py\", line 1011, in _drain_locked\n    cur.execute(  # census W2\n    ~~~~~~~~~~~^^^^^^^^^^^^^^\n        \"DELETE FROM spine.intake_overflow WHERE \"\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n        \"tenant_id = %s AND overflow_id = %s\",\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n        (tenant_id, claimed[\"id\"]))\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"~/Library/Python/3.14/lib/python/site-packages/psycopg/cursor.py\", line 117, in execute\n    raise ex.with_traceback(None)\npsycopg.errors.InsufficientPrivilege: permission denied for table intake_overflow\n", "stdout": ""}}
{"label": "owner_baseline_valid_drain", "value": [{"card_id": "90a97d06-40c8-443a-88da-828273acbfa3", "overflow_id": "c3bafc2e-c830-48e7-8ff4-05fb981d4637", "priority": "lep_low_confidence", "report_id": "1bdee835-3f94-468e-a1b6-a1ea81e8b43e"}, {"card_id": "02315545-cd85-4d2c-8749-ab073df931ca", "overflow_id": "45d60ffb-90b6-458b-bb7e-be0a1ed024a4", "priority": "lep_low_confidence", "report_id": "81c86c73-0ea2-4af7-98ac-ac2b9dfe9ae4"}]}
{"label": "durable_owner_valid_baseline", "value": {"counts": {"cards": 23, "dek_registry": 23, "event_staging": 23, "intake_overflow": 0, "reports": 23, "staging_quarantine": 0}, "quarantines": [], "queue": [], "texts": {"Fixture 4650 current north hall door closer account.": {"queue": 0, "reports": 0}, "Fixture 4650 queued south hall accessible entry account.": {"queue": 0, "reports": 1}, "Fixture 4650 queued west hall handrail account.": {"queue": 0, "reports": 1}}}}
{"label": "same_input_retry_after_queue_progress", "value": {"body": "{\"disposition\":\"admitted\",\"card_id\":\"92835dbd-0da5-4ddf-8ceb-910f50997a3d\",\"report_id\":\"7c11d7a0-f512-4a31-8b19-bc01f80ac042\",\"emergency_redirect\":false,\"safety_line_elevated\":false}", "status": 200}}
{"label": "poison_before", "value": {"counts": {"cards": 24, "dek_registry": 24, "event_staging": 24, "intake_overflow": 1, "reports": 24, "staging_quarantine": 0}, "quarantines": [], "queue": [["2c6e706c-5351-45c3-9712-ebceee59c10e", {"content_text": "Fixture 4650 historical malformed provenance account.", "provenance": {}, "source_channel": "member_web", "verification_tier": "unverified"}, "normal", "member_web", "2026-09-28 02:57:39.086070+00:00", null, null]], "texts": {}}}
{"label": "poison_app_drain", "value": {"errors": [{"message": "permission denied for table intake_overflow", "sqlstate": "42501", "type": "InsufficientPrivilege", "world": false}, {"message": "provenance must carry {source, chain, time} \u2014 missing 'source' (\u00a75.0)", "sqlstate": null, "type": "ValueError", "world": false}], "traceback": "Traceback (most recent call last):\n  File \"~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/intake/damper.py\", line 943, in _drain_locked\n    out = intake_report(\n        conn, tenant_id=tenant_id,\n    ...<28 lines>...\n        # while it sat in the queue.\n        intake_priority=priority)\n  File \"~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/intake/intake.py\", line 89, in intake_report\n    raise ValueError(\n        f\"provenance must carry {{source, chain, time}} \u2014 \"\n        f\"missing {leg!r} (\u00a75.0)\")\nValueError: provenance must carry {source, chain, time} \u2014 missing 'source' (\u00a75.0)\n\nDuring handling of the above exception, another exception occurred:\n\nTraceback (most recent call last):\n  File \"/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/overflow-app-role-4650-witness.py\", line 50, in attempt\n    value=fn()\n  File \"/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/overflow-app-role-4650-witness.py\", line 160, in <lambda>\n    pe=attempt(\"poison_app_drain\",lambda:damper.drain_overflow(app,tenant_id=T,source_channel=\"member_web\",limit=1))\n                                         ~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/intake/damper.py\", line 922, in drain_overflow\n    return _drain_locked(conn, tenant_id=tenant_id,\n                         source_channel=source_channel, limit=limit)\n  File \"~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/intake/damper.py\", line 1011, in _drain_locked\n    cur.execute(  # census W2\n    ~~~~~~~~~~~^^^^^^^^^^^^^^\n        \"DELETE FROM spine.intake_overflow WHERE \"\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n        \"tenant_id = %s AND overflow_id = %s\",\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n        (tenant_id, claimed[\"id\"]))\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"~/Library/Python/3.14/lib/python/site-packages/psycopg/cursor.py\", line 117, in execute\n    raise ex.with_traceback(None)\npsycopg.errors.InsufficientPrivilege: permission denied for table intake_overflow\n"}}
{"label": "poison_after_app", "value": {"counts": {"cards": 24, "dek_registry": 24, "event_staging": 24, "intake_overflow": 1, "reports": 24, "staging_quarantine": 0}, "quarantines": [], "queue": [["2c6e706c-5351-45c3-9712-ebceee59c10e", {"content_text": "Fixture 4650 historical malformed provenance account.", "provenance": {}, "source_channel": "member_web", "verification_tier": "unverified"}, "normal", "member_web", "2026-09-28 02:57:39.086070+00:00", null, null]], "texts": {}}}
{"label": "poison_owner_baseline", "value": []}
{"label": "poison_after_owner", "value": {"counts": {"cards": 24, "dek_registry": 24, "event_staging": 24, "intake_overflow": 0, "reports": 24, "staging_quarantine": 1}, "quarantines": [[{"overflow_id": "2c6e706c-5351-45c3-9712-ebceee59c10e", "payload": {"content_text": "Fixture 4650 historical malformed provenance account.", "provenance": {}, "source_channel": "member_web", "verification_tier": "unverified"}, "source": "spine.intake_overflow"}, "undrainable intake_overflow row: ValueError"]], "queue": [], "texts": {}}}
{"label": "unchanneled_before", "value": {"counts": {"cards": 24, "dek_registry": 24, "event_staging": 24, "intake_overflow": 1, "reports": 24, "staging_quarantine": 1}, "quarantines": [[{"overflow_id": "2c6e706c-5351-45c3-9712-ebceee59c10e", "payload": {"content_text": "Fixture 4650 historical malformed provenance account.", "provenance": {}, "source_channel": "member_web", "verification_tier": "unverified"}, "source": "spine.intake_overflow"}, "undrainable intake_overflow row: ValueError"]], "queue": [["07df85e4-783f-405d-995b-686ba3f6b5b9", {"content_text": "Fixture 4650 historical unchanneled account."}, "normal", null, "2026-09-28 02:57:39.146973+00:00", null, null]], "texts": {}}}
{"label": "unchanneled_app_sweep", "value": {"errors": [{"message": "permission denied for table intake_overflow", "sqlstate": "42501", "type": "InsufficientPrivilege", "world": false}], "traceback": "Traceback (most recent call last):\n  File \"/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/overflow-app-role-4650-witness.py\", line 50, in attempt\n    value=fn()\n  File \"/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/overflow-app-role-4650-witness.py\", line 170, in <lambda>\n    ue=attempt(\"unchanneled_app_sweep\",lambda:damper.sweep_unchanneled(app,tenant_id=T))\n                                              ~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^\n  File \"~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/intake/damper.py\", line 1099, in sweep_unchanneled\n    cur.execute(  # census W3\n    ~~~~~~~~~~~^^^^^^^^^^^^^^\n        \"DELETE FROM spine.intake_overflow WHERE \"\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n        \"tenant_id = %s AND overflow_id = %s\",\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n        (tenant_id, overflow_id))\n        ^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"~/Library/Python/3.14/lib/python/site-packages/psycopg/cursor.py\", line 117, in execute\n    raise ex.with_traceback(None)\npsycopg.errors.InsufficientPrivilege: permission denied for table intake_overflow\n"}}
{"label": "unchanneled_after_app", "value": {"counts": {"cards": 24, "dek_registry": 24, "event_staging": 24, "intake_overflow": 1, "reports": 24, "staging_quarantine": 1}, "quarantines": [[{"overflow_id": "2c6e706c-5351-45c3-9712-ebceee59c10e", "payload": {"content_text": "Fixture 4650 historical malformed provenance account.", "provenance": {}, "source_channel": "member_web", "verification_tier": "unverified"}, "source": "spine.intake_overflow"}, "undrainable intake_overflow row: ValueError"]], "queue": [["07df85e4-783f-405d-995b-686ba3f6b5b9", {"content_text": "Fixture 4650 historical unchanneled account."}, "normal", null, "2026-09-28 02:57:39.146973+00:00", null, null]], "texts": {}}}
{"label": "unchanneled_app_tick", "value": {"errors": [{"message": "permission denied for table intake_overflow", "sqlstate": "42501", "type": "InsufficientPrivilege", "world": false}], "traceback": "Traceback (most recent call last):\n  File \"/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/overflow-app-role-4650-witness.py\", line 50, in attempt\n    value=fn()\n  File \"/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/overflow-app-role-4650-witness.py\", line 174, in <lambda>\n    tick=attempt(\"unchanneled_app_tick\",lambda:drain_tick(app,tenant_id=T))\n                                               ~~~~~~~~~~^^^^^^^^^^^^^^^^^\n  File \"~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/intake/worker.py\", line 138, in drain_tick\n    swept = damper.sweep_unchanneled(conn, tenant_id=tenant_id)\n  File \"~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/intake/damper.py\", line 1099, in sweep_unchanneled\n    cur.execute(  # census W3\n    ~~~~~~~~~~~^^^^^^^^^^^^^^\n        \"DELETE FROM spine.intake_overflow WHERE \"\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n        \"tenant_id = %s AND overflow_id = %s\",\n        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n        (tenant_id, overflow_id))\n        ^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"~/Library/Python/3.14/lib/python/site-packages/psycopg/cursor.py\", line 117, in execute\n    raise ex.with_traceback(None)\npsycopg.errors.InsufficientPrivilege: permission denied for table intake_overflow\n"}}
{"label": "unchanneled_owner_baseline", "value": 1}
{"label": "unchanneled_after_owner", "value": {"counts": {"cards": 24, "dek_registry": 24, "event_staging": 24, "intake_overflow": 0, "reports": 24, "staging_quarantine": 2}, "quarantines": [[{"overflow_id": "2c6e706c-5351-45c3-9712-ebceee59c10e", "payload": {"content_text": "Fixture 4650 historical malformed provenance account.", "provenance": {}, "source_channel": "member_web", "verification_tier": "unverified"}, "source": "spine.intake_overflow"}, "undrainable intake_overflow row: ValueError"], [{"overflow_id": "07df85e4-783f-405d-995b-686ba3f6b5b9", "payload": {"content_text": "Fixture 4650 historical unchanneled account."}, "source": "spine.intake_overflow"}, "queue row names no usable source_channel"]], "queue": [], "texts": {}}}
{"label": "overflow_identity", "value": [[16851, "postgres", true, true]]}
{"label": "overflow_triggers", "value": []}
{"label": "overflow_policies", "value": [["tenant_isolation", ["public"], "ALL", "(tenant_id = spine.current_tenant())", null]]}
{"label": "SUCCESS", "value": "all ordinary readback assertions passed; source unchanged; defect remains"}
{"label": "container_closure", "value": 1}
{"label": "owned_volume_closure", "value": {"exit": 1, "name": "6c3c1b4e84c53731d378887e3191be57127b7759bfa79527a432fd33c39dfd04", "stderr": "Error response from daemon: get 6c3c1b4e84c53731d378887e3191be57127b7759bfa79527a432fd33c39dfd04: no such volume"}}
{"label": "source_status_after", "value": ""}

```

## Appendix C — parent challenge, additional source review, and revised recommendation

Append-only refinement after parent asked explicitly to test the alternatives against the **substance** of no-DELETE-on-spine and the immediate queue-removal/privacy contract. This supersedes the earlier ordering of preferred design candidates; all observations, original alternatives and runtime output above remain intact.

**Revised engineering candidate: investigate an in-place move of this one operational queue table into a narrowly named mutable queue schema, subject to the unresolved grant fork recorded in Appendix D.** This is an option for decision, not implementation authority or a decision that schema relocation settles the fork. This differs materially from copying rows into a new table or blindly moving them into intake_meta. Its intended mechanism is PostgreSQL's native table namespace move, preserving the existing table object and its rows, overflow ids, owner, row policies, GENERATED channel, indexes/constraints and dependent reader bindings. The measured table OID16851 is a fixture-specific identity, not a number to hardcode; an eventual upgrade witness must compare before/after OID and every relevant object/property on its own preexisting queue.

Those preservation properties are a design expectation for a native SET SCHEMA move, **not a live migration result from this report**. No move, grant, migration or compatibility shim was executed. The final design must prove them on queued valid/poison/unchanneled/deferred rows and on existing quarantine history. A copy/drop/recreate design would lose the main advantage and should not be assumed equivalent.

Why this candidate now ranks above the earlier alternatives:

- It retains the present “transfer then physically remove the queue row in the SAME transaction” behavior on all three paths. The successful-drain privacy witness at test_damper.py:595–620 requires no raw member text/contact left in the queue; many ordinary tests also require queue count0 after completion. No retained tombstone is necessary.
- It leaves the direct and substantive no-delete boundary around the spine record schema intact, rather than introducing a new executable delete path into it while merely keeping has_table_privilege false.
- A dedicated mutable queue namespace can explicitly be **person-bearing, RLS-bound, pre-record operational storage**, with a narrow lifetime and transfer semantics. intake_meta's documented non-person cache purpose is therefore not repurposed. D-080's orchestrator ref-only job storage is also kept distinct.
- It is still a new explicit runtime power: DELETE on this operational queue. “Outside spine” alone is not its justification. The design must document what is mutable, why removal is lawful only upon successful transfer, how failures roll back, and which roles can exercise it. Prefer a specific grant on this one queue object over a blanket future-object DELETE default. No authority to make that grant is supplied by this investigation.

**Preserve historical INTAKE_SOURCE as a logical source tag.** Exact source coupling now verified:
damper.py:1117 defines INTAKE_SOURCE = "spine.intake_overflow"; both quarantine writers store it; damper.py:1301 requires equality for readmission; quarantine_read.py:128 imports the same value and :298 derives readmittable from it. Changing it to the new physical table spelling would make old genuine report-shaped quarantine rows unreadmittable, while rewriting old staging_row evidence would violate recorded history. Physical relation naming and the historical source identity should become explicitly separate concepts; retain the existing tag for old and new records unless a separately versioned, backward-compatible logical format is actually required. The source marker is evidence, not an SQL identifier.

**Concrete coupling and upgrade work owed:**

1. Production damper SQL names the old relation at claim517, backlog542, insert892, successful consume977, poison consume1012, unchanneled claim1083/consume1100 and age1403. Worker queued-channel112/still-queued125 also name it. Readmission calls submit_report, so it shares this physical path while retaining its historical tag. These are actual code references, not an assumed exhaustive cross-repository census.
2. console.intake_backlog is a stored view with existing column grants excluding payload. A same-object move is preferable to reconstructing its logic, but the new schema's USAGE/grant/owner/RLS behavior and the original view's outputs must be checked under the actual reader roles. Its source SQL's historical spelling is not a reason to rewrite old migrations.
3. db/apply_harness.py:1891,1921,1925,1929 contains actual app-role inserts/reads of the old relation. Its index query at1899–1910 assumes all four damper indexes live in spine; a move would place three queue indexes elsewhere while reports_admission_window stays in spine. Those checks need an authorized future change proving the same intended objects, not a weakened count or ignored failure. This is an instrument dependency, so the investigation did not edit it.
4. The access matrix derives non-system schemas and is non-vacuous, but test_the_RUNTIME_role_holds_exactly_its_RULE treats every schema other than spine/intake_meta as SELECT-only. A dedicated mutable schema will deliberately fail that assertion until an explicit, justified access rule is added. Table surface totals should not rise if the same table moves; compatibility views can add a surface and must be disclosed. Existing column-level grants remain a separate obligation from table-level matrix coverage.
5. 0047's harden_graph_ri and its scope comment cover ALL non-system schemas by actual tenant_id shape, so a move should remain inside its RI protection. This is useful evidence in favor of a move, not proof that every schema-sensitive check is already generic. The live queue has FORCE RLS and no non-internal triggers; preserve its existing policy rather than recreating a weaker one.
6. Existing damper tests, GENERATED channel regclass queries, plan/index witnesses and cleanup SQL name the old physical relation; actual tests require updates to exercise the real new object. A mechanical global replacement is wrong because historical INTAKE_SOURCE strings and immutable migration history must stay.
7. **A namespace move is not automatically rolling-deploy compatible.** Old Python SQL names spine.intake_overflow; new SQL names the new namespace. New code on old schema and old code on moved schema must be addressed explicitly. A writable alias under spine needing a runtime DELETE grant would reopen the exact no-DELETE violation; a SECURITY DEFINER shim would merely hide it. Do not label either “compatibility” and pass it unexamined. A source version able to select the declared schema generation before activation, or an explicitly coordinated quiet cut with a bounded return/retry behavior, are design options; neither was built or proven here. The entire arrival/drain/re-admission transaction must use one schema generation, with no copy-created second queue or lost interval. Any requirement for a stopped/quiescent cut is a parent deployment decision, not permission granted by this report.

**Drained_at/payload clearing is weaker than it first appears.** The existing privacy demand is immediate removal of raw words/contact on successful transfer, and the current source expressly says DELETE rather than stamp. Clearing all sensitive payload fields atomically could satisfy the narrow “no plaintext copy” observation, but it would replace the existing queue-row deletion/lifecycle promise and require a new terminal-history design. It does not preserve current semantics merely because tests that search for text might pass. The generated channel would become NULL and old claim/sweep/backlog/age code would continue to encounter terminal rows, so the tombstone option has both an obligation change and a broader mixed-version hazard. It ranks behind a same-object operational-schema move unless a positive reason to retain queue receipts is established.

**Security-definer conclusion:** no recommendation to choose it merely because direct role grant assertions stay false. A privileged consume operation in spine remains a new way for the runtime to delete inside the schema; the matrix would not expose it, and its transfer-binding logic is materially new. It needs an explicit reinterpretation/exception to the existing boundary. With a credible same-object operational-schema alternative, that new spine capability is not the default recommendation.

Additional read-only commands were: whole 0047 migration; targeted rg of named damper/worker/quarantine/access-matrix/apply-harness files and migrations0101/0102; apply_harness1872–1944; damper1280–1313; quarantine_read280–305; exact console Python search for intake_backlog. The scoped rg also tried packages/spine/console/backlog.py, which does not exist; the next exact console search located the real consumer in console/queue.py:187. No source changed. Final git status remained empty.

The decision still belongs to parent: adopt a narrowly mutable operational queue classification with explicit privileges and an upgrade contract, or rule another lifecycle. **The measured bug and rejection-vs-acknowledged-loss distinction are unchanged.** This addendum compares engineering directions; Appendix D records the prior unresolved founder fork that constrains all of them. No implemented cure, grant approval, green oracle or admission is claimed.

## Appendix D — existing founder fork located after the initial alternatives

Parent supplied a material prior-fork pointer after Appendix C's engineering comparison was prepared. Read exact current-main `exchange/digests/2026-09-26-0900.md`, §6 item8, line47, whole paragraph. It explicitly says:

> The cure is either a grant of DELETE on spine.intake_overflow alone to spine_app (widening the role against the law the matrix pins for the spine schema — yours) or a damper that never deletes overflow rows (a product change the hand can brief; the content-keys reset stays). Recommendation: the second, if the overflow rows can be retained and swept by a role that may delete; say which.

This is an actual recorded unresolved founder fork, not merely a governance concern inferred by this investigation. **Schema relocation does not resolve it by changing the spelling of the object on which new DELETE power would be granted.** The fact that a new namespace could satisfy the literal spine-table matrix rule is insufficient authority, for the same reason a definer function's unchanged has_table_privilege result is insufficient authority. Earlier “preferred candidate” language is now restricted to engineering comparison only; no implementation direction is selected.

Resolution check, bounded and read-only:

- Whole current-main `exchange/RULINGS_2026-09-26.md`:119–121 concern the claims register, update-skill lane ownership and update-document structure. No overflow/grant fork resolution.
- Scoped keyword search in current-main PRESUMED_RULINGS and relevant ruling files, plus tail of current-main PRESUMED_RULINGS: no resolution found.
- The parent's previously supplied exact working-record path `~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/PRESUMED_RULINGS.md` was read only by targeted overflow/grant keyword search for the later-resolution question. It was **not** used as production source or edited. Its HELP entry at468 explicitly says “The separate restricted-writer overflow defect remains open.” No later grant ruling was found in that targeted read. This is bounded “not found,” not a claim about inaccessible or unrecorded founder conversations.
- No vault/held verifier/forbidden lane or additional source checkout was entered. Main runtime evidence and source identity remain exact ac26388c.

**The prior retain-and-authorized-sweep recommendation deserves its own viability question, not a silent rejection.** Leaving raw payload/contact behind after transfer until a later sweep conflicts with the existing immediate no-plaintext-copy requirement and can outlive a successful erasure. An atomic nondeleting completion that removes or renders inaccessible every person-bearing queue copy before reporting completion, preserves a sound transfer receipt, and lets an already authorized role later remove only completed remnants could address that privacy harm without giving the app DELETE. But it remains a new queue lifecycle: active-row readers, generated channel, terminal semantics, races, retries, counters and mixed-version deployment all need the work named above. This investigation did not show a suitable authorized sweep role/caller currently executing that contract, and must not invent a grant, deployment identity or permitted retention interval. Merely setting drained_at while keeping raw payload is inadequate.

A same-object schema move is therefore an alternative **to put before the unresolved authority decision**, with useful identity/privacy advantages and explicit upgrade/grant costs. A privileged spine consume helper is another alternative needing explicit authority. Nondeleting completion plus an authorized sweep follows the prior recommendation's engineering branch **only if** the immediate privacy and honest lifecycle contracts can be established without granting unapproved power. None was built or proven here.

**Final recommendation:** retain the measured P1 as RED; parent carries the corrected factual loss wording and this concrete tradeoff evidence back to the already-open fork. Prepare a bounded lifecycle design and its compatibility/role/privacy obligations; do not start a grant/schema/function implementation or presume a clock resolves the question. No need to rerun the measured defect before that decision. No source, grant, migration, ledger, admission or external action has been authorized or performed by this report.

W1 remains released clean; worker4650 and its owned anonymous volume remain closed. The report now ends with this governing qualification so the earlier design preference cannot be mistaken for a settled ruling.
