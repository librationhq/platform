# Source10 worker critical-path investigation

2026-09-23. Independent T0/off-cliff analysis of the preserved `monitoring-wait-source10-v1/run01` and exact selected source only. No target imports, execution, SQL, new instrument, Git, canon or parked-package work. This is a causal analysis and engineering recommendation, not the separate saved-outcome audit or a claim that a cure has passed.

**The useful pre-failure evidence points to excessive sequential database exchanges inside each phase, followed by real tenant-admission contention that amplifies their cost.** Connection establishment and Python work account for small measured parts. The physical cause of each exchange's latency is not isolated by these samples. A single source10 run cannot establish a regression against another source's run.

First make the narrow, defensible reduction: remove the redundant `assert_tenant_transaction` immediately before `enter_security_admission` in the attempt and qualification-store wrappers. Retain their input validation, every actual fence call, both checks inside the fence, all scope predicates and all later qualification/time checks. Next reduce independent read exchanges within a phase, preserving its transaction and the separate admission, before-connect, before-request and settlement boundaries. Do not begin by changing the tenant lock, extending a deadline or sharing permission across phases.

## Evidence and usable causal window

Saved child SHA-256 is `9c2b431e77e09c93779f8515516fc09d1ac33e2187cc6c7a31f56d3b555731fa`; parent is `8831508709bd3eebcc577c681187416ebed25c658885247f1da5cec83faa90a0`; tests text is `5b2f77255e0d1dd672b11be336660ac3840b324f0c1834284637a4dd35ad6b72`. The source binding is `BINDINGS-v10.json`, `2ac8f7bd6899b27d04ad69dbfe84514b2d509ce58a4d181b7de768e016dd3b2a`.

The 1,080 diagnostic rows form 540 balanced same-thread/function call pairs. Diagnostic and monitoring errors/overflow are empty. The original test fails its ten-second completed-pipeline wait, then fixture cleanup also fails to finish its worker in time. The pipeline ultimately returns after 20.828350 seconds, with 0.330866 seconds on that thread's CPU, `landed=True`, current sources, and transport errors for U4/U6/U7/U8. These late errors and the full elapsed duration cross fixture teardown. They cannot identify an independent product transport defect or clean seven-stage performance. The sampler ends before the final pipeline return; later spans have no sampled wait coverage.

U1 and the early landing precede the failed wait/cleanup and provide the useful discriminator. Times below are relative to the actual `run_pipeline` call; its recorded internal start differs by about 92 microseconds. No timestamp here is an exact COMMIT acknowledgment unless explicitly stated.

## U1 is slow before sibling-stage contention

U1's round runs from +0.395367 to +3.944553 seconds: **3.549187 seconds**. Its actual dispatch consumes 2.528012 seconds and collection consumes 0.871943 seconds. The stage's preliminary current-manifest owner occurs before dispatch. Inside dispatch:

| Actual owner | Backend PID | Wall seconds | Thread CPU seconds | Fence entries | Connection-open seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Admission/preparation | 1227 | 0.678298 | 0.028757 | 7 | 0.025214 |
| Before connect | 1228 | 0.908696 | 0.031788 | 8 | 0.041028 |
| Before request | 1229 | 0.506957 | 0.023820 | 6 | 0.030641 |
| Terminal settlement | 1231 | 0.273131 | 0.012261 | 3 | 0.022902 |

These four non-overlapping owners total **2.367082 seconds**, approximately 93.6% of dispatch. Everything else inside dispatch, including the real wire/fixture response path, totals about 0.160930 seconds. Opening the four connections totals 0.119784 seconds, approximately 5.1% of owner time. Connection pooling alone therefore misses most of the measured work.

There are 33 complete sampler windows for those four concrete owners: 29 show `idle in transaction` / `ClientRead`, one shows idle-in-transaction without a named wait, and three show active without a named wait. None shows a blocking PID. This does **not** prove zero short unsampled lock waits. It does establish that repeated sibling-stage contention cannot explain this first-stage delay, and that these owners frequently hold their transaction while PostgreSQL waits for another client command.

From pipeline entry through U1 collection there are 41 fence calls totaling 1.279381 seconds, median 0.028060 seconds. One belongs to the fixture's real request-time proof reader; the four product dispatch owners account for 24. The read-only sampler itself takes a median 0.006944 seconds per catalogue query during U1, with a 0.002049–0.029447-second range. That is context for actual exchange/scheduling latency, not a measurement of each product query.

The U1 owner thread CPU totals approximately 0.096626 seconds. Low thread CPU plus frequent `ClientRead` is consistent with synchronous protocol/scheduling overhead. It does not distinguish host scheduling, Docker/VM/network delay, driver waiting, server work between samples or observer-induced contention. The observer's own U1 query CPU is about 0.013273 seconds; neither this nor the clean observer verdict proves zero perturbation.

## The command multiplier is present in the source

`security_fence._enter` performs an outer ownership/context SELECT, enters a real SAVEPOINT, performs the inner ownership/context SELECT, calls the actual SQL lock function, then RELEASEs the savepoint. The selected synchronous psycopg transaction implementation sends and waits for its SAVEPOINT/RELEASE commands; these connections are not in pipeline mode. A successful re-entry therefore entails **five sequential SQL commands**, even when this owner already holds the tenant lock. The marker is deliberately not accepted as a lock witness.

`tenant_transaction` adds six explicit setup/check/reset statements plus BEGIN and COMMIT for a normal successful owner. Consequently, the 24 fence calls and four owners in U1 dispatch alone impose a source-derived lower bound of **152 sequential SQL commands**: `24 × 5 + 4 × 8`. This excludes domain reads/writes, extra wrapper assertions, protocol checks, the seven registry reads, internal SQL work, preliminary manifest selection and stage collection. It is not an observed complete statement count or a TCP-packet count.

The concrete repeated graph is:

- Admission calls `Flight._current` (fence, prior-result guard, current registry), attempt admission (another entry, protocol, pass guard and current registry), capture comparison, protected-source inspection and phase recording.
- Before-connect calls `Flight._current`, `revalidate_fictional_attempt` (entry, protocol, `_current`, actual health revalidation), protected-source inspection, then `admit_fictional_health` (another entry, protocol and `_current`) before recording the phase. This is three current-registry reads within one owner, not three separate just-in-time boundaries.
- Before-request repeats the current, exact-attempt, source and health-ownership revalidation in its own fresh owner, then records that distinct phase. Its two registry reads are within that owner.
- Settlement is already server-centered for its write, but the composed entry, terminal-store helper and historical reread each enter admission. The original IDs, one health sample, ordered terminal facts and exact historical retry still must be checked.

Source10 batches prior-result protected-source inspection. U1 has an empty prior-result cohort, so that batch does not remove these U1 exchanges. This is an architectural limit of that optimization, not evidence that its batch implementation caused the slower run.

## Real landing contention compounds the exchange cost

The early landing enters at +4.511797 and returns at +5.442275 seconds. Its first actual fence on PID1240 lasts 0.764372 seconds. Eleven complete sample windows identify PID1239 as its blocker: ten transaction-ID waits and one tuple wait. The blocking PID belongs to U3 admission, whose owner lasts 0.898845 seconds and makes nine fence entries. One sample catches that U3 owner itself blocked; ten later samples show it idle-in-transaction/ClientRead while landing waits.

U3's first fence has returned at +4.691276. Its last protected-source observation returns at +5.285002, still inside the same owner with no intervening commit or rollback. Thus at least 0.593726 seconds of already-held ownership is established between those points. This is a conservative held interval; the actual lock acquisition and release instants are not captured. U3's enclosing owner return is +5.330593. The landing's own return time cannot establish its precise commit time or the exact first independently visible state.

The admission lock excludes participating source writers and other admissions across multiple source reads. Replacing UPDATE with a mode compatible with the existing KEY SHARE writers would invalidate that coherence. The evidence instead shows why reducing sequential commands **while holding the existing lock** matters for both stage throughput and visibility.

## Smallest justified changes and their boundaries

**1. Remove only duplicate wrapper assertions.** In `attempts._enter`, the explicit ownership assertion is immediately followed by the fence's identical pre-savepoint assertion. Registry `_enter` has the same duplication. No domain operation lies between them. The remaining fence check still compares actual connection owner, thread, transaction state, tenant, nonce and isolation before its savepoint, and repeats that check inside. A failing context check remains outside the savepoint and does not acquire a lock or roll back unrelated caller work. Retain UUID validation and the registry's later synthetic-scope query. I found no semantic error, savepoint or process-control path requiring the extra preceding assertion. Fewer opportunities for deadline/control interruption are an expected consequence of eliminating a redundant query, not authority reuse. Actual wrong-owner/GUC/tenant, rollback/re-entry, timeout and process-control regression evidence remains required.

**2. Batch only independent reads within each unchanged owner.** This can reduce physical exchanges without changing which checks run. After current protected-source admission and capture validation, the pass head, exact dependency rows, report rows, ancestry and receipt rows can be fetched in a bounded group where their query parameters are already known. Card/DEK/version queries dependent on those returned inventories form later groups. Apply the same membership, count, ordering and privacy checks before consuming results. Do not enqueue an unvalidated effect or privileged follow-on operation merely because a prior Python comparison has not yet executed.

An explicit psycopg pipeline can preserve server command order, but wrapping the existing helper in `conn.pipeline()` is not a demonstrated cure: immediate `fetchone/fetchall`, savepoint boundaries and Python predicates force synchronization. A useful adaptation needs deliberately queued independent cursors and bounded result draining. Proof is owed for SQL failure/aborted-pipeline resynchronization, nested savepoint rollback, typed refusal preservation, DeadlineConnection's generator handling, timeout/unknown COMMIT, first-control propagation, no external effect before acknowledged commit and every existing global-head-before-card lock order. No such adaptation is approved here.

**3. If larger reduction is needed, compose one bounded database read/validation projection per phase.** A narrow server routine or bounded query can retrieve the exact immutable attempt/capture/current-head/source facts together under the existing locks, rather than layering public helpers that independently rediscover them. Keep canonical manifest/envelope validation in the trusted client and retain a fresh final SQL validity check after waits and before the phase effect. This implies real synchronization points; it is not a promise that every phase can become one request. A private composed operation may also eliminate the before-connect duplicate attempt/health `_current` traversal while preserving health/probe ownership and expiry checks after the provider-health lock wait. Public standalone APIs must retain their own guards.

Server-side composition is easier to reason about for dependent lock/order work than speculative pipelining, but costs more schema/role/error-classification review and can hold locks longer if made too broad. Read-group pipelining is the smaller option for truly independent reads; a bounded server routine is the stronger option for a dependent phase. Neither may return a permission reusable after commit, savepoint rollback, another thread, connection, phase or process. Preserve separate preconnect and prerequest transactions around the actual irreversible actions, settlement's historical authority and exact no-duplicate-request rules.

## What additional measurement would settle

The existing source/call census is sufficient to justify removing the duplicate assertions; no new instrument is necessary to prove their redundancy. It is not sufficient to predict the latency reduction or choose a broad driver/protocol rewrite.

If the next decision depends on physical exchange cost, measure a bounded **per-owner** count and wall/thread-CPU aggregate of the selected `_DeadlineConnection.wait` calls, distinguishing actual transaction-enter/exit and cursor-execute generators by retained code identity. Restrict this to the original U1 owners or another explicitly finite cohort; retain no SQL text, parameters or protected values. Pair it with the existing actual backend waits. This would distinguish many small exchanges from a few long waits without another global per-call profile. It would still not isolate VM/network scheduling from server execution without server-side duration evidence, and its own overhead must be reported. Do not introduce an instrument merely to obtain another passing sample.

The next whole-worker evidence must retain the original test assertions and all 4.5/6/30-second clocks, preserve every failed run, and separately establish landing COMMIT acknowledgment and independently visible state before claiming the visibility requirement. Late teardown-induced transport outcomes must stay separated from the clean prefix. No batching, wrapper reduction, single passing run or raw `received` row by itself establishes the complete arrival-to-visible service level.

**Investigation complete with precise limits: synchronous command multiplication and real pre-failure admission contention are established; their exact host/protocol latency contribution and any proposed cure's sufficiency remain unqualified.**
