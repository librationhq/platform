# 5630 — independent review of atomic startup ownership and its configuration register

**Bounded F1 source correction: ACCEPT. Complete frozen startup composition: NOT ACCEPTED, because the supported P1 constructor-cleanup defect 5609 F2 remains. Configuration records 5623: ACCEPT as a private provisional registration candidate, with one nonblocking P3 wording clarification below.** These are separate judgments. None is an execution result, source adoption, landing authorization, runtime permission, cleanup certificate or platform acceptance.

This completes the assigned ordinary static review of frozen 5617 together with the unchanged 5600 API/router/worker joins and the exact dependencies in 5600's manifest. It also completes the separate records/consumer review of root 5623. All runtime holds and 5214 round 4 NOT_READY persist.

I verified maker independence before subject examination. My maker subjects were 5611 and 5622; neither was inspected or judged here. I made none of 5600, 5617 or 5623. The prior 5628 actor's correctly reported ineligibility supplied no judgment and was not used as one. I consumed no current sibling judgment, no later cleanup/restore candidate, and no source substitution. The complete earlier 5609 report is explicitly assigned historical evidence; its findings were independently traced against the frozen source.

Fresh start was **2026-10-20 18:33:36 UTC**, with a 40-minute allocation ending **19:13:36 UTC** and mandatory handback by **19:08:36 UTC**. TIMING.json records actual completion. T2, off-cliff, STATIC; only 5630 report artifacts were authored. No child, receipt, target edit, adoption, public act or execution occurred.

For references, W is `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16`. A slot names that exact frozen candidate under W, not a live worktree. H is `/Users/deepankerseth/.codex/worktrees/libration-hand-2026-10-16/Libration AI Platform`. Public authority was inspected only at explicit local object `7d9185acef112b0da5b3123350f9de6e9428066c`; this is no statement about current remote main.

## Exact reviewed subjects

| Subject | Bytes | SHA256 |
|---|---:|---|
| 5617 runtime, `candidate/packages/spine/triage/command_runtime.py` | 13327 | e2c5aefef6a65f07624c5b1aa237bba1ad892855910c35384c9310192621894a |
| 5617 runtime tests, `candidate/packages/spine/tests/test_command_runtime.py` | 40782 | 607df1c2d92de2fd45b8c6642f47f67177a8ca9ea49d65d184985a10c91403f5 |
| 5617 guide, `candidate/docs/fictional-command-installation.md` | 13884 | 41ac2c4d39f0e840823df87a434f86a6776a75ef9e66389ece73f56b95505fe0 |
| 5617 complete maker report | 15720 | 2702217ea8f0fae2c41764a043f948cf16ed50e388c664606d573d1c7aae68ab |
| 5623 complete settings candidate | 64392 | ecc942698568269f39395a975254aae15d6c4884c82db70df2666a1be274006b |
| 5623 initial report, preserved unchanged | 2440 | 7ffff2c61977045a62e87d33b2c6807d690289d49b5a6d1b033652a73e455583 |

INPUT-IDENTITIES.json also pins all six 5600 candidates, the four named dependencies, the three relevant predecessor join files, evidence indexes and authority/orientation inputs. INDEX-VERIFICATION.json independently matches all 14 members of 5617's output index and all 10 members of 5623's final index. Identity is not semantic acceptance.

## Why the bounded F1 correction is acceptable

The old failure was a check/open/publish gap and an unconditional finalizer: two lifespans could both open before either published; an unconfigured lifespan reserved nothing; an old finalizer could erase a newer owner's service or status. The new source gives those transitions a concrete owner.

At runtime lines 296–315, `_claim_api_lifespan` holds a short module mutex while examining and installing a unique `_ApiLifespanClaim`. The claim is installed before any store opening and before initial state publication. Value equality is disabled for the dataclass; later mutation authority checks object identity. The mutex serializes transitions even when separate threads/event loops enter the same actual app. It is process-local and does not claim to coordinate separate processes.

At lines 236–281, opening occurs outside that mutex. A successful opener publishes its role-specific runtime/service only while its own claim remains current. An unconfigured startup publishes runtime None but retains a real claim in phase `unconfigured`; a second startup cannot mistake that value for an empty slot.

Finalization first clears admission while retaining the claim, then calls the runtime's ordinary close outside the mutex. It publishes final state and either releases or retains the claim under the same mutex. Crucially, a runtime already reporting `closed` is insufficient while its old finalizer has not finished. There is no shared-state write by that finalizer after its protected release. Every finalizer state write also verifies the exact claim identity, so it cannot erase a different claim's service.

Pending closure is equally explicit. If close times out while an admitted operation still owns the handles, the finalizer records completion but leaves a closing claim. A later caller may replace it only when all of these hold: the previous object is a real claim, its phase is closing, its finalizer is done, it has a runtime, and that runtime reports closed. A timeout alone passes none of that closure proof. Failed closure retains a failed/unavailable claim. An unreturned-opener exception retains `startup_failed`, even when a particular failure happened to be harmless or successfully cleaned up.

The retained failed-start claim is a disclosed availability cost, not a cleanup proof. The guide does not offer a production reset method or suggest constructing another app object as recovery. Its process-ending/fresh-start discussion is an unexecuted recovery boundary requiring its existing authorization and durable recovery protocol. This review grants no process action.

I found no supported new unsafe-close, overlapping-opener or stale-finalizer defect in this bounded correction. The source meets the three original F1 schedules and the additional pending/failed ownership boundaries at the static level.

## Existing ownership and actual composition

`CommandRuntime`, `_OwnedService`, `_OwnedMaintenance`, `open_configured`, `configured_runtime` and `load_profile` are byte-identical to 5600. Every runtime module AST node outside `api_lifespan`, the new claim type/helper and its mutex also remains identical. This is an independent comparison, not acceptance borrowed from the maker's checks.

Operation admission and active counting occur under the runtime condition. A service call acquires ownership inside the executing synchronous worker, so cancellation of its ASGI awaiter cannot itself decrement the still-running callable's ownership. A framework-queued callable that reaches the operation scope after closing has begun refuses. Closing stops later admission; it does not close beneath an admitted operation. The last operation claims actual closure once, and a close error records `close_failed` before propagating its failure.

A maintenance call enters the operation scope before waiting on its serialization mutex. Therefore a still-budgeted waiter already in that scope is admitted work that shutdown drains. Its wait uses the same incoming Budget, and the budget is checked again after acquisition. It is not an unowned late starter. The revised guide correctly makes this distinction instead of promising to discard every mutex waiter. The five app-mutex sections contain no opening, store close, drain wait, await or lifespan yield; the runtime state property only takes its own short condition section. No reverse app-lock acquisition exists in the inherited runtime close/operation path.

The actual API changes are a single runtime import and lifespan argument on the existing global FastAPI object. The OpenAPI closure, routers, command privacy middleware and route bodies are preserved; no app/route clone is introduced. The console command router's executable AST is unchanged, and its complete request/stream/body/session/connection/threadpool path was read. It obtains the app service and then invokes the owned synchronous service within the existing connection context. A stale captured service still must pass runtime operation admission.

The frozen CommandService holds its shared PostgreSQL control fence through the outer transaction/commit and calls the provider's exact committed-inventory `admit_command` with the same Budget. The provider rechecks the actual control, synthetic tenant, epoch, settings, schema and owner, rejects pending or contradictory inventory, and changes only its handle's admission digest. The retained traffic guard separately checks baseline/epoch/pending restore/receipt relationships. Opening alone does not reconcile inventory, create readiness or authorize a request.

The actual worker's only changed existing top-level definition is main. Signer admission precedes command ownership; the command context surrounds ordinary boot assembly and the run loop. The owned maintenance object reaches the actual `run_forever` → `beat` → `command_maintenance_for_worker` chain. Existing stop, reconnect, sanitized world failure and partial-progress behavior are preserved. The actual lifecycle visitor commits honest debt before optional key reconciliation; disabled-owner and restore conditions are not hidden by opening stores. API and worker use independent handles, not a shared runtime object.

JOIN-DELTA.txt contains my complete comparison of the API/router/worker joins against their pinned 5565/5580 predecessors. Unchanged unrelated routes and worker organs were not re-audited as a separate whole-platform project. The scope is the complete changed startup code and its actual relevant dependencies and callers.

## Preserved blocker: 5609 F2 remains P1 in this exact composition

**Evidence:** 5617 `command_runtime.py:204–223`; 5595 `command_installation_fixture.py:122–163` and `174–197`; 5587 `command_retained_fixture.py:185–209` and `213–249`.

`open_configured` catches BaseException but cannot close an installation it has not received. Its owner remains None until `FictionalCommandInstallation.open_existing` returns. The underlying provider and retained constructors still catch Exception only. Their transaction wrappers likewise perform rollback only through Exception branches.

A concrete supported schedule remains: key `_connect` acquires SQLite at lines 133–134, begins its transaction at 183, then a BaseException arises during identity inspection before `_connect` returns. The transaction finally clears its progress handler and releases its Python lock, but the Exception-only rollback/constructor close branches are bypassed. Neither caller has received that owner. Retaining the traceback can retain the acquired connection/transaction. Interruption in retained opening after key ownership was acquired similarly escapes the provider's Exception-only cleanup.

The app claim now prevents another startup on that same app from guessing cleanup succeeded, but it does not close the unreturned handle or repair transaction unwind. The worker has no app claim at all, and still depends on that acquisition contract. Eventual garbage collection or process exit does not establish the promised explicit cleanup.

**Falsifiable consequence:** a controlled BaseException after real handle acquisition/BEGIN, retaining the exception and partial owner until inspection, can demonstrate that the current explicit rollback/close paths did not run. No such injection or DB action ran here. This is not an assertion that a normal worker stop flag or ordinary async cancellation reproduces the schedule.

The supported original F2 refusal therefore stands. Full startup composition cannot be signed or described as completely safe. An independently reviewed acquisition/cleanup cure and a newly identified integrated composition remain required. I did not inspect a later cure, including any source I previously made, and this conditional F1 judgment cannot transfer to that future composition automatically.

## Prospective tests and evidence limits

There are **22 directly defined runtime tests: 16 preserved plus six added**, comprising five profile tests and 17 PostgreSQL composition tests. The unchanged HTTP dependency defines ten tests. All are UNRUN here. This is a static definition census, not collection or passes.

The six added schedules are causally useful:

| Added schedule | What distinguishes the intended behavior |
|---|---|
| Concurrent opener, lines 456–494 | First opener is held before actual store opening; an improperly admitted second call would reach the real opener. The test requires one opener invocation, the same opening claim, actual publication and eventual real closure. |
| Active unconfigured overlap, lines 123–150 | Configuration is supplied while an unconfigured lifespan owns the app; opener call count proves refusal before opening. After ordinary exit, a distinct claim is permitted. |
| Closed runtime with unfinished old finalizer, lines 496–538 | Real close finishes before its return is held. A second opener must still be refused while finalizer_done is false; only after release does a later real owner publish. |
| Pending close and deferred completion, lines 540–578 | A real runtime operation retains the handles through a deliberate short wait timeout. Re-entry refuses before another opener; only actual last-operation closure plus the finished finalizer allows replacement. This operation-scope witness is not a separate SQL-handler witness. |
| Returned-store composition failure, lines 580–604 | Real installation ownership is returned before an injected composition error; real cleanup is observed, but the conservative startup_failed claim still blocks re-entry. It deliberately does not cover F2's unreturned constructor. |
| Failed app close, lines 606–631 | A real owner receives an injected close failure; failed state and retained claim block the next opener. The known fixture owner is explicitly closed afterward without representing that as production recovery. |

The thread schedules release their barriers and join participants in finally paths and assert thread/error outcomes. Failure fixtures isolate only their private app state and clean up known returned owners. The existing real-handler drain, cancellation, independent-handle rotation/admission, worker-main and post-commit result-loss tests remain. These are source designs, not proof that native calls obey their fixture waits.

All 20 original directly defined test methods/helpers remain; 19 are AST-identical. Only the existing absent/broken configuration test changes to isolate its deliberate failed-start claim. Original assertion/failure-call ASTs and their multiplicities are retained. That preservation is structural evidence, not a guarantee that an assertion is reached at runtime.

The still-budgeted maintenance waiter during shutdown and deferred close failure were identified in 5609 as missing distinct witnesses. They are still not separately demonstrated by these six F1 additions: the old serialization test expires its waiter before close, and the new pending test demonstrates successful deferred closure. Those gaps are not claimed as passing evidence or silently transformed into extra findings against the accepted bounded F1 correction. F2's actual partial-acquisition interruption witnesses remain necessary.

TEST-COVERAGE.md and TEST-CENSUS.json account for the exact source definitions. Physical crashes, independent operating-system processes, actual driver behavior, migrations, resource/timing limits, browser rendering/accessibility and whole-platform acceptance remain outside this static review.

## Separate judgment on 5623's configuration records

**ACCEPT as a private provisional registration candidate.** The five settings choices and their numeric applications are attributable, narrow and supported by the frozen consumers. The record does not claim measured adequacy, activation, landed status or completion of F2. The following P3 precision note is nonblocking for the registration values and authority.

The candidate equals the complete 58,316-byte 5572 base followed by exactly the 6,076-byte REGISTRATION-APPEND.md. Every earlier byte is preserved. The first 44,443 bytes exactly match the explicit public 7d object. The 7,332-byte operator block at byte interval [44445,51777) retains SHA256 `94e05926cfffa74a93ec131d0d2b30b079ae65f3930d1e9b722a2c206287d85f`, which is the source's existing SETTINGS_RECORD_SHA256. PS-125 through PS-129 are unique and contiguous after the preserved candidate's PS-124; the inspected public object ends at PS-105. No ruled numeric value or bound operator setting is changed.

| Registration | Actual consumer support and practical limit |
|---|---|
| PS-125 | Runtime PROFILE_ENV, format and exact twelve all-string fields; load_profile's explicit absolute regular-file check, duplicate/unknown/nonfinite/type validation and exact tenant/declaration/path checks. API lifespan and worker main read the locator explicitly. No default search, reload, implicit genesis/restore, DSN field or session-key reuse is added. |
| PS-126 | load_profile reads TC-BODY+1, then rejects input over TC-BODY; the unchanged 5595 TC-BODY is 16,384. Applying it to profile bytes is registered separately from the unchanged HTTP input bound. It bounds requested bytes, not all filesystem/native allocation or elapsed time. |
| PS-127 | open_configured starts one Budget and passes it through profile parsing and existing-store opening; Budget.start uses unchanged TC-DB[2], 5,000 ms. The record accurately excludes unrelated worker boot stages and a hard OS deadline. |
| PS-128 | CommandRuntime.close defaults to that same 5,000 ms Budget for condition waiting. Pending operation ownership survives timeout; native store close itself has no proved wall-clock bound. Pending, closed and close_failed are distinct. |
| PS-129 | The predecessor test source already contains two-second waits/joins and 0.02-second deliberate wait budgets. The row registers these as fictional scheduling controls, not product acceptance thresholds, user deadlines or measured performance. |

No new timeout is invented for the maintenance mutex: it consumes the existing incoming visit Budget. Atomic app ownership is recorded as source behavior, not a tunable parameter. The existing 16,384/5,000/2/20 values do not become newly measured simply because they now have registration rows.

I read exact R259 class 7, R209, R265 and R276 in the stated public object. R259 class 7 delegates provisional settings with a dated reason and contiguity while keeping ruled numbers reserved. R209 permits fictional-campus numbers with reasons in one register, strikeable by the founder, and leaves real-campus values/ratification to seating. R265/R276 cover ordinary engineering within prior authority; they do not create new visibility, custody, deployment, spending or activation permission. The record exercises those existing powers and records no new founder ruling.

Chronology is truthful: 5600 source existed before this later private registration. The record does not rewrite that history as prior registration. 5623's READBACK-PROVENANCE.json, timestamped **2026-10-20 18:13:40.807940 UTC**, explicitly says the whole 5617 guide was read after the first report/index draft. The earlier report/index are preserved. That later readback adds provenance; it does not retroactively establish a pre-draft whole-guide read. I independently read the whole frozen guide for this review.

The readback also mentions a later 5610 source inspection by root. I did not read that source or rely on it: the assigned 5595 constants and Budget directly establish the same values reviewed here. The guide's older-database-restore-unavailable statements are accurate for this exact provider basis, whose admit_restore refuses. A later composition with restore support must reconcile those guide statements against its own independently reviewed source. This review cannot bless such a composition in advance.

**P3 precision note — claim-release actor wording.** Settings candidate lines 308–309 says claims are released only by their owner after finalizer/closure. For normal completion the old finalizer does clear its own claim. For a pending-close case, however, the old finalizer has already ended; after the old runtime eventually closes, a *later lifespan's* `_claim_api_lifespan` checks eligibility and atomically replaces the retained claim (runtime lines 299–315). The pending test explicitly observes the old claim still present after closure and then enters the new lifespan. The ownership conditions are correctly described, but the sentence's literal actor is too narrow for that path. An appended clarification should say that normal finalization releases its claim, while a later lifespan may replace a retained closing claim only after the old finalizer and actual runtime closure are both complete. This does not alter any numeric setting, safety condition, scope or authority, and does not block this bounded registration judgment. It must not be used to claim that a deferred operation automatically clears app state.

Registration sufficiency is limited to preparation before dependent landing. The candidate remains unlanded; the earlier nineteen private rows in its base remain a separate prerequisite. A later lander must revalidate actual-main numbering, preserve newer records, bind the exact prospective consumer/registration and complete the ceremony. This reviewer did not check current main, authorize a records landing, alter configuration, or certify all other landing conditions.

## Verification, provenance and handback

Thirty-five independent inert checks passed: exact pins and indexed-member identities; full register/operator/public-prefix preservation and numbering; source AST parsing and narrowly bounded changes; unchanged inherited runtime mechanisms and join definitions; preserved test assertion multiplicities and definition census; unchanged fictional JSON example; and Card/Vision/handoff pins. No target code was imported, evaluated, compiled or executed.

The exact marker-exclusive Card span is 3,212 bytes with SHA256 `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`. Opaque Vision SHA256 remains `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`. The founder handoff SHA256 remains `7a44a2fe1ff223a069ff71f40a067742cd9a39f5c7b8b32a9d013355699a0d15`. Whole goal/door/orientation reads from my immediately prior 5625 review were reused with current identity verification; they are not presented as fresh whole readings in 5630.

READ-PROVENANCE.json separates complete source/record reads, relevant dependency passages, hash-only evidence members and reused orientation. Hashing a full file does not mean its entire unrelated behavior was semantically reviewed. Display truncations affecting required text were repaired through bounded reads. A mistaken attempted `.md` read for the `.json` readback file returned file-not-found; the correct file was read. My first inert index script assumed a `files` key for 5617's `outputs` array and stopped before writing artifacts; correcting that parser was a reviewer preparation correction, not a target execution or a model/service retry. No unavailable source was replaced.

No target tests, helper/scanner, SQL/database, Docker/native activity, process inspection/probe/signal, browser/provider/network, installation, host/account/billing/reset/credit or public act occurred. No protected, hidden, sealed, founder-lane, DOSSIER, ANSWERS, sheet, environment-file, vault or prompt contents were inspected. No source edit, receipt, adoption, commit, push, merge or new firing occurred.

Root should preserve these originals, retain the F2 blocker, and use the bounded F1 and registration judgments only for their exact frozen subjects. Any later integrated source needs its own eligible independent review and authorized qualification. REPORT.md equals FINAL-TEXT.md; OUTPUT-HASHES.json pins the report artifacts. **STOP at this handback. All execution holds and NOT_READY remain.**
