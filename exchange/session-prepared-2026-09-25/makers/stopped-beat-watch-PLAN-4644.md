*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# PLAN 4644 — G-J4-c, the independent stopped-beat watcher

## 1. Recommendation and exact scope

Recommend a **separate, single-tenant observer process** that reads completed-beat evidence, evaluates an explicitly configured operational alert policy, persists observation/alert attempts independently of the monitored PostgreSQL and worker, and submits incidents to a configured alert adapter. The first bounded implementation can be an **actual connected local runtime path**: ordinary finite worker process → persisted beat mark → separately running observer → independently running fictional alert receiver → durable receiver receipt → observer's stored-record reader. It must not be merely a function with a fake return or stdout called a page.

That first unit is still **partial production capability**: the deployed scheduler/supervisor, independent durable storage and real operator-alert subscriber are not present at this base. An unconfigured production entry must say so and must not claim that it monitors or pages. G-J4-c remains RED now; after such a unit, AMBER with the local receiver and deployment limits disclosed is the defensible proposed disposition. GREEN requires the ledger's separate mechanism/witness/door/admission criteria and the capability's claimed scope; this plan admits nothing.

The existing console is unchanged. A new observer's operations artifact says what it measured and where an alert was accepted. It never adds a health threshold, colour or `worker_healthy` field to the fact-only last-beat row, never changes public `/healthz`, never says every organ worked, never promises an after-hours human response, and never claims physical delivery from a seam, print statement or unsubscribed topic.

**T0 off-cliff, read-only planning.** No implementation/runtime/database/provider/network operation, deployment, dependency install, source/canon edit, branch switch, fault/kill mechanism, security/proof probe, or agent delegation. A future source unit is T1/T2; real devices, operational contacts, credentials, infra/spend and sends remain their own on-cliff acts. No legacy helper is proposed.

## 2. Source identity, orientation and limits

Every source/canon read was through `git show origin/main:<path>` (or an equivalent read-only `git grep origin/main` / `git ls-tree`) in:
`~/.codex/worktrees/percard-sort-door/Libration AI Platform`.

For citations, **R/** expands to this exact absolute directory **at origin/main**, not its working tree. `origin/main` resolved locally to `ac26388c7d8173a6d0942dbbfb351a58ace913b3`. The unpublished checkout itself was observed clean at `dce1a1b6dfd3afc595ff0d15d291c0de71269980`, `codex/land-walked-reach-source-only-2026-09-28`; it was not used as the source basis and was never switched or edited.

Card first; pins observed:
```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  -
```
The second line is the SHA-256 of `git show origin/main:1_Vision.md` bytes on stdin. START_HERE, Codex adapter, THE LAWS and relevant handoff walls were read on that ref. The brief expressly disallows session.py status and all remote activity, so neither was run. Doctrine already read in this continuing campaign was checked at the named acceptance passages. No vault, environment-secret file, sheets, restricted founder/sealed lanes, dossier or answers corpus was opened. Forbidden runbook references were read only as the sanctioned quotations already in `infra/README.md`, never by following them.

Two guessed paths (`pyproject.toml` at root and `console/health.py`) do not exist at this ref; the actual package manifest and console_api health implementation were subsequently read. Relevant truncated search output was replaced by exact-range reads. No conclusion relies on those failed path guesses.

## 3. The current facts, with load-bearing source

### 3.1 Capability and acceptance

R/exchange/CAPABILITY_LEDGER.md:210 is the full row:
`G-J4-c | journey | A watcher on last_beat_at that pages on a stopped beat | — | [no witness] | n/a | [no evidence] | RED`.

R/exchange/TESTING_DOCTRINE.md:16–18 allows public entry to a verifiable, repeatable artifact, including “a stored record read back through its own reader” or boundary refusal, beside a sealed proof/export. Ruling110 confirms that reading at :94–98. E* membership still requires a dated admission; a locally qualifying new witness is only a candidate. R/exchange/CAPABILITY_LEDGER.md:60–84 requires actual mechanism, named witness, tracked independent door record, no outstanding hedge and E*/carve-out basis for GREEN; a stand-in, isolated witness or partial mechanism is AMBER. No AC numerical floor is attached to this journey row. The existing J-4/G-J4-d records distinguish observed process exits/marks/logs from an admitted §2 artifact; do not assume any process test qualifies merely by existing.

### 3.2 Completion mark, not success or identity

R/packages/spine/worker.py:214–225 says C3-4's “honest middle” is the last-beat timestamp and “nothing anywhere WATCHES this column.” R/db/migrations/0098_the_heartbeat_leaves_one_honest_mark.sql:3–9 records the same ruling; :42–55 and :69–84 define a nullable, no-default completion timestamp with no health verdict.

R/packages/spine/worker.py:1599–1622 `_mark_beat` writes `now()` using the database's own clock, tenant scoped, as its own autocommit statement. Its exact boundary :1613–1617 is “IT RECORDS COMPLETION, NEVER HEALTH. An organ that raised is already in errors and the beat still finished; a seam that is unconfigured already reports itself.” :1756–1769 calls it last and logs a stamping failure without stopping the beat. Therefore:

- advancement is evidence that some process completed this tenant's beat and recorded it;
- non-advancement is evidence of **no newly recorded completion**, not proof of process death;
- a stuck long-running beat, failed stamp, lost DB connection or stopped worker can look alike;
- a current mark cannot prove working delivery, model, approval, anchoring or every organ;
- it cannot identify which of two workers wrote it or prove deployment/version identity.

The observer alert wording must say “no completed beat recorded within the configured interval,” with its source timestamps and uncertainty, rather than “the worker is dead” or “the campus is unsafe.”

R/worker.py:228–234 gives one tenant per process, explicit tenant context and autocommit. :339–346 names `BEAT_SECONDS=30` as **unratified, deliberately a knob** and reconnect backoff30 as engineering. :2213–2265 reconnects on a world failure; `--once` runs one beat and naturally exits. :2277–2378 assembles its actual environment and explicitly announces unconfigured wires/mind/authority; no new watcher is started there.

### 3.3 Preserve the exact existing surface

R/packages/spine/console/posture.py:184–204: “IT IS A FACT AND NEVER A VERDICT”; “No threshold, no healthy boolean, no colour”; `None` renders “no heartbeat recorded,” ordinary and never an alarm. :220–235 reads only the tenant's last_beat_at; this display intentionally collapses absent tenant row and null beat into the same absence sentence. Do not copy that collapse into a new monitor: an expected monitored tenant not readable is a distinct configuration/observation failure.

R/web/src/console/ConsoleShell.tsx:634–660 renders the unconditionally present Last beat row as elapsed age, ordinary text when absent or unparsable. It must stay that way. A frozen campus remains capable of beating; the fence and beat are separate facts.

R/packages/spine/api/console_api.py:424–446 distinguishes `last_beat_at=null` with reachable DB (never recorded) from null with unreachable DB (not read). :521–594 is operator-gated, computes age using the API server clock and calls the posture reader. **The full route cannot reliably deliver a db_reachable=false body during total DB failure**: its operator-session gate itself needs the DB. R/tests/test_health_seam.py:436–480 deliberately calls the handler directly for that branch, and its separate HTTP witness names a loud500. A watcher scraping this endpoint must not decode a failed authenticated HTTP request as “never beaten.” Direct narrow database observation avoids depending on the API/session service as a second failing component.

R/packages/spine/api/app.py:1431–1465: public `/healthz` answers only whether **this API process** can answer. “A green /healthz is fully compatible with a campus whose database is gone and whose worker has been dead for days.” No database/worker probe or worker threshold belongs there. Existing health tests assert its whole minimal body and console fields; do not weaken those assertions to fit the watcher.

### 3.4 Reliability promise and clocks

R/ARCHITECTURE.md:1931–1945 (§8.1) labels its listed SLO values proposals for founder ratification, except separately cited commitments such as D-014 anchor freshness. “Page on harm-risk, never on CPU” is the boundary; none of those values names a stopped-beat deadline. :1947–1955 (§8.2) distinguishes internal idempotency and provider-hop ambiguity. :1957–1960 (§8.3) describes observability, not an implemented OTel runtime. :1962–1966 (§8.4) promises business-hours human response, automated degradation/status visibility and the campus manual path — “never a pretended NOC.” An alert receipt is no promise that a human acts at2:14am.

R/infra/README.md:81–83's “within ~2 beats” is a deployment smoke observation, not a stopped-worker SLO. :96–102 quotes one external check, one last_beat_at staleness alarm when “many multiples of30s stale,” CloudWatch5xx alarm, ntfy P0 and status page. It contains **no numeric staleness threshold/cadence/startup grace**. Do not choose2beats/60seconds,5minutes or a page-ack duration by conflating these statements.

R/infra/cloudwatch.tf, read in full:
- :12–14 defines only the SNS topic;
- :16–31 explicitly says the ntfy bridge is a stub, endpoint is his, and “the topic has no subscriber”;
- :33–57 builds an API5xx alarm, whose5 errors/300seconds/1 period are expressly “BUILD GUESSES, not ruled numbers” at :40–46;
- :59–64 names the last_beat_at alarm as **open deploy-hour work**, requiring emitted metric or scheduled probe, and warns against a “dead needle dressed as monitoring.”

No concrete stopped-beat threshold, cadence, startup grace, retry interval or recovery quiet period was found in these named authorities or the focused DECISIONS/ARCHITECTURE/infra/worker/0098 search. That is a bounded source conclusion, not a claim to have searched forbidden material.

### 3.5 Existing pager is not the missing independent observer

R/packages/spine/paging.py:1–61 says “no page reaches anyone yet”; subject classes are open escalation_task, fold_quarantine and restore_reach_high_need. It runs from the beat, needs the DB and campus window/contact, writes rows/staging, and has no provider. `channel='seam'` is the only admitted contact channel. :258–294 stages page.sent after local insertion; it is evidence that the rule ran, never external delivery. The page dedup is one page per subject ever, appropriate for a task_id but not for repeated distinct worker-outage episodes.

R/db/migrations/0120_the_page_lane.sql:20–36 gives the seam and borrowed page-ack clock; :59–80 already admits **card-free system-scoped page events**, originally for quarantine. Thus “all pages are card-scoped” would be false. The actual missing pieces are the **stopped-beat subject type**, tenant-level incident semantics and the functioning independent transport/liveness path. 0121 adds high-need; it does not add stopped-worker. Do not fabricate a card, quarantine row or escalation task to fit a page schema. Do not borrow `oncall_page_ack`30minutes as either stale threshold or human-response guarantee.

R/console_api.py:2742–2800 and R/paging.py:302 onward read/ack real page rows under witnessed operator sessions. An ack means a named human saw the page; it does not resolve its underlying condition. This surface has no observer incident today. Wiring an observer into its DB rows would still leave alerts dependent on the unavailable DB/worker fold and would require explicit new subject/reader/actor work. It is not the smallest independent path.

### 3.6 Deployment/package boundary

R/infra/fargate.tf:30–97 is one heartbeat task/service (`desired_count=1`) using the same image and worker argv; there is no observer task, scheduler or independently supervised check. R/infra/README.md:1–6 and R/infra/gate.tf keep the whole runway structurally unappliable until the founder's deploy act. This task changes no gate and performs no account action.

R/packages/spine/pyproject.toml declares Python>=3.12 and exactly psycopg3.3.4, FastAPI0.141.1, uvicorn0.52.0, procrastinate3.9.0. httpx0.28.1 is test-only. R/Dockerfile copies packages whole, runs Python3.14-slim/non-root, installs those four pins and has no AWS SDK/CLI/OTel exporter installed. It ships no writable application directory; only argv changes among current process roles. R/exchange/THE_HANDOFF.md:413–431,454–466 lists **Dockerfile and the package manifest as sealed** even where content hash enforcement is not the instrument. No boto3/httpx runtime install, image tweak, cron package or sealed-comment edit is hidden in this plan.

A new `packages.spine.operations.beat_watch` module can run with the existing interpreter and psycopg plus standard-library JSON/time/socket/HTTP/SQLite facilities, without changing either sealed file. Actual interpreter/import support must be checked in the later declared runtime; it was not run here. A writable **explicit observer state directory** and persistent mount/service ownership are deployment configuration, not a reason to write into `/app`. A process on ephemeral Fargate storage cannot claim cross-task dedup durability; this is a concrete deployment prerequisite.

## 4. Options and selection

| Option | What connects | What still fails | Disposition |
|---|---|---|---|
| Worker organ checks its own mark | Existing beat/DB/page rows | Cannot run after its own death; no external transport | Reject as G-J4-c implementation |
| CloudWatch alarm text alone, or worker-emitted age metric only | Existing infra vocabulary | No emitter/subscriber now; if worker dies it stops reporting; missing-data policy can hide it | Reject as standalone cure |
| Independently scheduled CloudWatch/managed probe plus real subscriber | Independent schedule queries source, emits evidence, sends configured alert | Needs deploy-owned runtime/credentials/schedule/subscriber and monitor-missing-data check; AWS SDK not currently declared | Valid deploy-hour alternative; leave reviewed contract until those prerequisites are seated |
| Separate Python observer, durable state independent of DB, explicit alert port | Actual executable observer and local fake receiver can be witnessed without a new library or sealed edit | Production supervisor, durable state and real adapter/recipient still unconfigured | **Recommend first bounded source unit**, with partial scope stated |

No new monitoring platform, dashboards, service discovery, multitenant enumerator, automatic restart, freeze, remediation or provider integration is required. The observer reports; it never restarts the worker or makes a card/state/send-authority judgment.

## 5. Concrete observer contract

### 5.1 Configuration and schedule are explicit

One tenant per observer, no tenant enumeration. Inputs are an explicitly configured observer identity, tenant id, read-only DB connection configuration, monitored-worker expectation (enabled/disabled and deployment generation/expected-since), policy id/version, polling cadence, stale duration, startup grace, clock-discontinuity tolerance, bounded I/O timeouts, retry schedule/cap, durable state location, and alert-adapter configuration. These are proposed names/shapes, not already-existing environment variables. Record a nonsecret effective configuration digest and adapter kind at boot; never print DSN, endpoint secret or contact credentials.

**No production default stale clock or implied response SLA.** Without complete alert policy, run only an explicitly selected observation-only mode, record `alerting_unconfigured`, and refuse to advertise readiness. Invalid config fails at startup with named nonsecret cause. Missing sink is distinguishable from intentionally disabled alerting. Deployment expectation is separate from tenant activation: a fictional tenant existing in the database does not mean somebody promised a worker was deployed.

Under ruling100 (R/exchange/RULINGS_2026-09-25.md:5–9), sampling cadence, observation timeout and operational incident policy are reversible engineering inside the already-named watcher, **provided they are described as operator-alert settings, not a new promise to a reporter/recipient or an around-the-clock response commitment**. Parent should record the selected engineering configuration separately. This report deliberately selects no production numerical values. Fictional tests name their accelerated parameters as fixture policy, never as ratified campus clocks. A contractual “detected withinN / human responds withinM” is a new promise and cannot be presumed.

The process may have `--once` and a standing-loop mode, plus a read-only `status`/`export` command. A deployment supervisor owns scheduling/restart, independently of worker.beat. It must not share the worker's in-process loop or postponed queue. A separate task on the same infrastructure is process-independent, not proof against a regional/network/control-plane outage. State that failure-domain limit.

### 5.2 Observation is a bounded fact

Open a fresh/renewable bounded connection, set/verify the explicit tenant context, and read **tenant row identity, last_beat_at and database clock in one statement**. Use an explicit tenant predicate and existing tenant guard. Do not import API session auth, freeze/read model or worker.main merely to observe; no worker code/organ runs in the watcher. Narrow read permissions are an eventual deployment input; no permission is granted now.

Record: observation id/sequence, observer run id, policy version, configured tenant/generation, DB-observed time, mark/null, observer wall and monotonic elapsed samples, read outcome, source identity and last successful observation age. Error categories are nonsecret reason classes. Do not turn missing row, unreadable DB, malformed config and no prior beat into the same null.

A standing process uses monotonic elapsed time for waiting/retry and continuity, with DB clock comparisons for the source evidence. A first sight of a very old mark is `stale_candidate_by_db_clock`; corroborate unchanged source over the configured observation interval before asserting no progress. This avoids declaring death from one wall-clock subtraction. The exact corroboration rule is in the versioned policy and tests, not an unstated extra grace.

Clock discontinuities are first-class evidence. If DB time jumps forward/back beyond the configured tolerance relative to monotonic elapsed, or mark is future-dated/regresses, record `clock_evidence_inconsistent` and do not publish healthy recovery or silently clamp age to zero. Retain the raw readings and incident. Continue observing so a real stopped worker can still be reported as unchanged over monotonic time even while absolute age is uncertain; alert wording must preserve that uncertainty. A backward mark may reflect restore/new lineage, not a successful beat; require explicit source generation/rebaseline and fresh increasing observations. An observer restart cannot reuse another process's raw monotonic origin; start a new timing epoch, retain pending/accepted incidents and disclose reacquiring timing. Never reset pending retry history or grant a whole new deployment startup grace on every restart.

### 5.3 Observation state and incident state are separate

| Observation | Meaning | Allowed alert/recovery conclusion |
|---|---|---|
| `progress_observed` | Readable expected tenant, credible increasing completion mark | Completion resumed; not every organ healthy |
| `no_progress_observed` / stale | Same credible recorded completion beyond configured policy | Configured stale-evidence incident, not proof of death |
| `never_observed` | Tenant read succeeded, mark is NULL | Ordinary absence unless deployment is explicitly expected and configured startup policy is breached; preserve old console's null semantics |
| `tenant_not_readable` | No matching visible tenant row | Configuration/visibility failure; never “never beat” or zero workload |
| `source_unreadable` | Connection/read could not complete | Observation unavailable; last good sample stays historical; cannot infer no completion or recovery |
| `disabled` / `alerting_unconfigured` | No monitoring/alert policy or sink active | Honest not-monitoring state, not a quiet healthy verdict |
| `clock_evidence_inconsistent` | Time/mark sequence cannot support normal age arithmetic | Clock/source-epoch uncertainty; no fabricated recovery |
| `observer_failed` | Observer cannot execute/read/write its own durable state or terminates | Supervisor failure signal; no claim this process alerted anyone |

A single incident can persist across stale→unreadable→stale without being cleared merely because the evidence disappeared. Keep class changes and last-good mark in the same episode or explicit linked incidents. Configuration disable is a recorded administrative change, not recovery. A later larger credible mark establishes **completion resumed**, with a recovery transition linked to the original incident. Worker organ failures may persist after that recovery; wording names the narrow recovery only.

### 5.4 Durable state, retries and truthful acceptance

Use a small **observer-owned SQLite journal/state file on explicitly provided persistent storage outside the monitored DB** for the first unit, using the existing Python standard library, no package install. Short transactions assign incident/message/attempt ids and atomically persist observation + pending submission. A singleton lease/file lock for one observer identity prevents two schedulers racing its state; do not solve multi-host coordination by pretending a shared SQLite path is safe. A production multi-host alternative belongs to the external monitor service design, not this unit.

Alert submission occurs outside the state transaction with a stable incident id and transition/message id. Record separately:
`pending` → `attempted` → `accepted_at_boundary(receipt_id)` / `refused` / `outcome_unknown`.

- A locally saved intent is not a page. A socket write/request made is not acceptance. A generic HTTP200 is not acceptance unless the configured adapter's contract says what that response proves and validates the returned message/receipt identity.
- The fictional receiver accepts only after durably storing the exact message, then returns its receipt. The test reads that receiver record independently. It has no real operator/device behind it.
- The local adapter is explicitly a **fictional local alert boundary**, usable through the process entry for the fixture; no real SMS/email/ntfy provider is smuggled into this implementation. Production adapter absence remains named. A later actual adapter must document provider acceptance versus device delivery versus human acknowledgment. SNS publish acceptance with no subscriber is only topic acceptance and never meets “operator alerted.”
- Refused/unaccepted attempts retry using the bounded configured engineering schedule; writing an incident row must not permanently dedup away an alert nobody accepted. Repeated polls do not create new incident ids or new alert messages. A later distinct outage gets a new incident episode.
- Retry after ambiguous response uses the same stable message id. Where the receiver honors idempotency, return the existing receipt. Where it does not, duplicates remain possible and must be disclosed; do not claim exactly-once external delivery. No infinite tight loop or silent exhausted retry: persist `alert_unaccepted`/next attempt and expose it to the independent supervisor/read artifact.
- Recovery is a separate transition/message with original incident id and actual resumed completion evidence. If opening was accepted, submit recovery and persist its own acceptance. If opening was never accepted, do not send a bare “all clear”; submit an ordered/combined historical incident-and-recovery accounting so the operator does not receive contextless good news. Pending/ambiguous opening must not be overwritten as never happened.
- A human ack, if an eventual adapter supports it, is its own attributable receipt; it does not move the observed source to recovered. The first unit promises no human-ack clock/cascade.

No writes to spine.cards, event_staging, page rows, last_beat_at, send freeze or chain state. No fake card-scoped event. This is an operational record, not a sealed spine proof. Existing proof readers/verifier are unchanged and do not verify SQLite/alert receipts; say that expressly.

### 5.5 Who watches this observer

A watcher cannot report its own death after it dies. Its independent supervisor must at least observe bounded process completion/exit and last successful observation/check-in using a boundary that does not need the monitored DB. Missing observer check-ins must not use a “notBreaching” policy that silently says healthy. These are deployment-owned checks with their own explicit engineering settings and configured alert acceptance path. ECS desired_count can restart an exited task but alone neither proves successful probes nor pages an operator; a hung observer also needs an external execution/check-in deadline.

The first local witness runs supervisor/test parent, worker and observer separately and verifies a finite observer exits/refuses truthfully; it does not claim a production monitor-of-monitor is deployed. If observer storage fails, emit a nonzero failure/diagnostic and let that supervisor signal; do not claim an undurable print rescued paging. No recursive general monitoring service is built here. Production G-J4-c remains qualified until the independent schedule/check-in/receiver path is actually configured and witnessed.

## 6. Source boundaries and sequence for a later assignment

1. New small `packages/spine/operations/beat_watch.py` (or equivalently scoped module): immutable config, typed observation/incident/outcome, DB probe, evaluator, durable journal, process entry and stored-record status/export reader. Standard library plus already-declared psycopg only. No changes to worker's mark semantics, console health/posture, public healthz or sealed Dockerfile/manifest.
2. New bounded local alert contract/adapter module and a separate-process fictional receiver under test fixtures; any production command exposing the fixture transport must label it explicitly and cannot default to it. It must exercise the real observer process path, not replace its main/evaluator in a test. Real transport remains absent until its own approved unit; don't add a generic silent real webhook sender and call it a seam.
3. New normal functional test module under `packages/spine/tests/test*.py`, with existing db_util and subprocess fixtures. Existing shard discovery already covers that directory; do not edit sealed eval runner/CI to add one test. A runtime entry under packages is copied by the current image without a new install. Validate eventual stdlib SQLite support and writable-state configuration under the actual declared interpreter before claiming deployability.
4. Small nonsealed operations usage/contract document declaring configuration, exit/refusal meanings, artifact schema and deployment prerequisites. No changes to forbidden runbook sheets; no CloudWatch resource without a real producer, no subscriber invented and no gate opened. If a later deployment unit wants a new task/mount/schedule/check-in alarm, review it at that boundary.
5. Normal independent maker/checker review, architecture-map regeneration/check as required for a new entry, instrument-door review of the new observer as a measuring system. The door must independently compare raw database marks, observer artifact and receiver durable records; a verdict generated by the observer's own evaluator alone cannot certify the evaluator.

Ruling100 permits ordinary internal data/config choices. Selecting production SLO wording, real endpoint/device/contact, new response commitment, grants or sealed edits does not follow from that delegation. No implementation begins from this report.

## 7. Meaningful red-first witnesses, without a new kill/fault harness

No witness is run now. Later fictional unit uses explicitly allocated worker identity/resource names, fresh fictional tenant, temporary observer state and loopback receiver. Set `PYTHONDONTWRITEBYTECODE=1`; register cleanup before every child, socket, directory and owned test DB acquisition. Never use worker0/unset identity, broad process kills, shared containers or other agents' resources. The test owns only its children; the preferred workload exits naturally.

**Primary red-first chain:** start a separate fictional receiver and observer, configured with a clearly named accelerated fixture policy. Run the existing `python -m packages.spine.worker --once` on the isolated seeded tenant, allow it to exit normally, and independently read its actual nonnull completed-beat mark. Keep the observer alive after the worker has gone. Before implementation, the public observer entry/accepted incident artifact is absent; after adding it, the test must fail if the observer never polls/evaluates/submits, even though the worker emitted logs. Wait only a bounded test budget and require one incident for that exact tenant/mark/policy, a durable receiver receipt read through the receiver's own reader, and a matching **accepted-at-fictional-boundary** result read through the observer's status/export command in a fresh process. A print or local pending row does not satisfy the assertion.

**Positive continued-beat control:** while the observer runs, execute a finite series of existing ordinary `--once` worker processes within the fixture cadence. Each exits naturally. Read fresh DB marks independently and require progress observations/no stale incident during those intervals. The observer cannot pass by alarming every enabled tenant or every NULL. Use the real mark, not UPDATE last_beat_at in this connected case. Reuse the existing living-loop source's fact that organ-unconfigured/error beats can still mark; do not add a new fault mechanism to make that case.

**Natural recovery:** after the detected interval, run another ordinary finite worker process. Its larger credible mark must produce “completion resumed,” same incident id, separate recovery message and acceptance receipt; it must not say every organ recovered. Restart the observer normally against the same journal and verify no second opening alert for the accepted same incident, but a later distinct stopped interval is a new episode.

**No accepted alert suppression:** configure the ordinary fictional receiver contract to return an explicit temporary refusal, then accept the same message on the next allowed attempt. This is a normal adapter outcome fixture, not a new failure/kill harness. Assert incident persists pending/refused and no accepted claim exists before the receiver's durable record; retry keeps stable message id, one logical opening receipt. Test the port's declared unknown outcome with a typed local fixture return at the contract level; no dropped-packet/kill/socket sabotage is needed. A later acceptance must reconcile the same message, not mint a fresh incident to hide ambiguity.

**Never observed and disabled:** a freshly seeded tenant has NULL naturally. Observation-only/disabled state records ordinary absence and makes no page. An explicitly expected-running fixture with a declared startup grace can produce `no_first_completion_observed` only after that fixture policy expires. Missing tenant/context and absent policy/sink are named refusal/configuration states, never stale/healthy or sent.

**Unreadable source:** use the existing health test's ordinary local unreachable-DSN fixture approach, or the typed probe's normal unavailable outcome in unit tests. Do not stop/restart/kill a database, terminate backend, alter networks or add a fault harness. Assert not-read rather than NULL-never-observed, last-good sample retained, and no recovery inferred. If alerting is configured to report observer-source unavailability, its accepted message says that fact, not worker death. DB-independent local receiver/state demonstrate this branch can report while source is unreadable.

**Clock evidence:** pure evaluator fixtures carry forward/backward DB readings, future/regressed marks and monotonic intervals. No system/DB clock is changed. Require uncertainty and no false recovery. Test actual increasing-mark local path separately so an evaluator refusing everything cannot pass. Test rebaseline after observer restart as a new timing epoch without clearing pending/accepted incident history.

**Observer failure/configuration controls:** finite process invocations with missing required policy, an ordinary non-writable/nonexistent required state location or absent sink must produce the documented refusal and no receipt. No new killing mechanism. Supervisor/test parent reads exit and status, and no test calls a missing observer “healthy” merely because last output existed. First unit explicitly does not prove whole-host/region failure coverage.

**Boundary preservation:** existing full-body tests prove public healthz remains only `status:up`; console health still has its seven known fields; posture NULL and elapsed-age rendering stay unchanged; no alarm colour or healthy boolean; sends fence unchanged. Inspect fixture receiver message payload: operational tenant/incident ids and timestamps only, no reporter/member/DSN/token/contact secret.

**Artifacts:** save observer versioned JSON export from its public CLI, receiver's durable accepted-message/receipt readback, independent DB mark samples, child invocation/exit records and nonsecret fixture policy. A fresh reader process reconstructs the incident/attempt/recovery chronology. These are application-recorded operational evidence, **not** proof-log exports, provider/device delivery, human ack or invoices. No unchanged spine CLI GREEN is asserted over an unrelated operational journal. A checker can propose this stored-record witness for E* under doctrine§2; maker does not self-admit it.

### Existing tests read and retained

- R/tests/test_living_loop.py:1685–1768 actually verifies nullable initial mark, two real beats advancing, and a failed organ still allowing a completion mark; its process-entry named test invokes main in-process, so its name is not independent-process proof.
- R/tests/test_journey_4_maintainer_recovers.py:455–479 starts the standing process, observes marks, requests its existing SIGTERM exit, then observes unchanged mark/increasing age. It proves no watcher/alert today. This plan uses natural `--once` exit instead of introducing a new stopping mechanism.
- R/tests/test_worker_seams.py:515–573 documents/readbacks real worker process behavior. Existing killed-connection/server-restart tests are not new work requested here. :764–776 is a seam witness that a live-connection organ error still reaches `_mark_beat`; retain its distinction without extending its failure apparatus.
- R/tests/test_health_seam.py:215–259 preserves healthz; :288–310 whole-sets console fields; :356–391 covers absence/age/same source; :436–480 exposes authenticated-route outage limitations; :800–918 pins installed deps/non-root/default command and explains the three documented overrides. New watcher must not weaken these instruments or silently edit sealed image text.
- R/tests/test_console_posture.py:369–416 covers absent/present/per-tenant mark and its separation from freeze. R/web/src/console/ConsoleShell.test.tsx:461 onward covers the fact-only rail. Existing paging tests and schema remain unaffected if the recommended outside-DB boundary is kept.

Run only appropriate affected tests/instruments after code exists, then ordinary required gate under the accountable hand. Tests that judge the measuring artifact/evaluator need independent instrument review; do not write a second function that mirrors the evaluator and call agreement proof. Required claims get negative/control cases, not a new adversarial exercise.

## 8. Real forks versus absent engineering

**No founder re-promise is needed merely to write the independent observer or choose its internal data shape.** The row explicitly asks for the watcher; infra's monitoring floor already names it. Ruling100 covers source/config policy inside that promise. Missing producer, process, durable journal and transport are implementation/deployment gaps.

**Actual promise forks, only if someone wants them:**
1. Turn the fact-only console into a healthy/unhealthy/colour verdict. First recommendation: preserve it; keep operational policy/result separate. Alternative: seek the founder's explicit change to C3-4's exact fact-only boundary. This plan takes the first and requires no fork now.
2. Promise alert detection within a specific maximum or a human response at all hours. First recommendation: state configured detection mechanics and accepted-alert ceiling with §8.4's business-hours response intact. Alternative: propose the exact new service promise, staffing/cascade and approval for his ruling. No existing30s/5min/30min number answers this for him.
3. Treat absent/unreadable/expired evidence, unknown transport outcome or subscriber-less topic as success so a monitor can be called complete. First recommendation: retain uncertainty/unaccepted state and incomplete deployment claim. Alternative would change the truth/visibility promise, not an engineering shortcut; it is not proposed.

Real operator endpoint/device/subscriber configuration and deployment spend are his existing operational gates, not an invented software-approval ceremony. The exact numerical watcher settings can be recorded as delegated engineering without calling them ratified clocks; a new member-facing service guarantee cannot. No fixed production threshold, no new founder words and no permission to page are chosen here.

## 9. Handback and explicit stop

The smallest recommended source unit is more than a deployable contract: it would be a connected **local observer runtime + independently accepted fictional alert record**, with a real command and fresh-process reader. It is less than production paging: it cannot claim deployed supervision, host independence, real subscriber/device/human reach, or an operational response guarantee. A contract-only alternative would leave the mechanism unperformed and G-J4-c RED; it should not be labeled connected just because Terraform/Protocol text exists.

This read-only task stops with this report. Parent reviews the implementation option, actor/alert policy boundary and explicit missing deployment inputs before issuing a maker brief. No source starts now. G-J4-c remains RED; J-4 and unrelated health/page/AC rows remain unchanged. No E*, floor, SAFE or deployment admission.

Source identity/status last checked during preparation: origin/main ac26388c; shared checkout clean at dce1a1b6, unchanged. Report preparation clock: 2026-09-28 00:51:32 UTC / 06:21:32 IST. No runtime/tests or cost measurement were performed; no resources were acquired, so none await cleanup.

### Citation-path normalization

Where the prose abbreviates `R/worker.py`, `R/paging.py`, or `R/tests/...`, read the exact source paths as `R/packages/spine/worker.py`, `R/packages/spine/paging.py`, and `R/packages/spine/tests/...`. `R/console_api.py` means `R/packages/spine/api/console_api.py`. These are citation shorthands only; the actual reads all used the full `origin/main:packages/spine/...` paths. No root-level worker/test/console implementation is claimed.
