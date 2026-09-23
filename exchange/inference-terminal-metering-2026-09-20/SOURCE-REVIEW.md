# Independent terminal-metering source review

T0, off-cliff, report-only review of prospective T2 fictional mechanics. I authored none of the selected implementation. I have not imported or executed these modules, applied SQL, opened a database/socket, run Docker, or exercised a provider. This is a source judgment, not a runtime pass, model qualification, approval to land, or production activation.

**Verdict: no material source defect found in the frozen selection below. Suitable for independent test preparation and finite-instrument review, with actual transaction evidence still required.** Priced spend, late adjustments, recovery scheduling, and queue/safety consumers remain unfinished as the packet says. Their absence does not make this bounded source slice complete platform accounting.

## Exact subject

All paths below are relative to this packet unless stated otherwise. SHA-256 binds the entire file.

| File | SHA-256 |
| --- | --- |
| BINDINGS.json | `214b207a46c8d45dfd884df8b3e584061e38d2b94d6009118a317aa091bc1939` |
| README.md | `58fbd52c6564c79efa7a1366851a5a232a1b83d0b37b884a8ec89bae9f81072f` |
| INTERFACE.md | `318bf24911f34701d90d332e1a55a4200eeecd33a8f0f6cd15a3e34a42d76b37` |
| candidate01/schema.sql | `c0aa768d99901e0a5dbaea40c32cb33e57251077b276329dcdb3c6f4c1f44d84` |
| candidate01/counts.py | `edc8c3249ae1c7835cc3712fb14ed7a7d7b4aa5e38ef13edbe1ac127b3f85fb6` |
| candidate01/metadata.py | `b30d47f596995b3e4d256bb5aea5640d64e225250950c8ad87a52b4458712ea3` |
| candidate01/metering.py | `840f0200fd259b56dfecac2e1500c9082b8c2c0065997b18fce289aa950d4842` |
| candidate01/helper.py | `8665279f21736693931ed9c38f51c3bdf43f4c93081b659bbcf5213a519937a5` |
| candidate01/completion.py | `66ecf27c152d1873763747870f806b3e984def66ce095eb915c0598be1d59902` |
| candidate01/acceptance.py | `4d66ebace452807964063ce4378546851c41c52e2ed9fe1b05b61af801ceaf2e` |
| candidate01/composition.py | `f94c6257c3b87528130b30c8f2f8ceb7554e9afc6517c1a2006b1b41a8513aeb` |
| candidate01/runs.py | `eccf416c5c53c1bd93b8ffc454bb228f6ad14492cbbda5bbe726e7fb3240fe4d` |
| candidate01/contracts.py | `713eeb9398a0d49fd45a19ab37a9786367dc9fcc5a731a18a22e3d3fe3bde456` |

The selected predecessor acceptance schema is `exchange/inference-stage-acceptance-2026-09-20/candidate02/schema.sql`, SHA-256 `2e79ea40d8c10c0e9e7693323a576c7d743b9d92330c57fc5d6fb752674b41bc`, under its `BINDINGS-v2.json` `b64b08dd397f006e62020850d2a931395314fdf4e167b7035f5caf793e87ee4b`. Its source-only correction review is `SOURCE-REVIEW-v2.md` `f7c8bda359167f7fa6492f86b8bd9064288b9e3b16cb17343f31d68a63113c11`. The earlier failed acceptance run remains failed evidence; this review does not replace its outcome or establish a corrected runtime pass.

I read the complete new value/store modules, complete additive 547-line schema, completion and acceptance modules, complete coordinator, and the exact run/contract successors against their already reviewed predecessors. I checked the actual retained-pass guard, attempt lock/scope/settlement/history functions, reciprocal acceptance triggers, source-fence entry, per-field H5 migration, adopted Q5 amendment, and current spend consumer to distinguish reuse from remaining work.

Static instrumentation used the already identified Python executable under `-I -S -B`, SHA-256 `30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e`, with stdlib file reading, hashing, AST parsing and comparison only. It verified all **48 bound references / 46 distinct paths**, parsed all nine source modules without importing them, reproduced all five whole-file patch artifacts exactly from their bound predecessors, and established that the complete original positive SQL guard body is byte-exact under its new `check_inference_usable_result_members_v1` name. No runtime semantics are inferred from successful AST parsing.

## Consequential source findings

### Atomic terminal evidence and one health sample

`schema.sql:84–156` couples each new terminal meter to its exact settlement, original dispatch/request, retained attempt and captured report references. Reciprocal deferred INSERT constraints apply to both tables. The public-facing fixed operation inserts the meter, calls the unchanged `settle_fictional_inference_attempt` once, and checks the pair before returning. A failure still requires the caller to unwind the whole owner; neither this helper nor a returned Python object constitutes an acknowledged COMMIT.

The existing settlement function remains the sole health sampler. Its same-ID path returns before sampling; the new meter's retry path also compares every retained identity, metering/identity snapshot, and full settlement facts before returning. A different snapshot or identity refuses. New direct calls to the old settlement function cannot commit alone after this schema is installed. Existing settlement-only history is not scanned, backfilled or converted into an estimate; attempting to append a guessed meter to it refuses explicitly.

The terminal table has forced tenant RLS, an always-enabled owner-only immutable-history trigger, and a no-truncate trigger. Fixed definer operations call the actual fictional tenant/scope/runner/source-admission checks. Ordinary roles receive no ambient table or function authority in this packet. Future fixtures must grant their named ordinary runner the exact scoped functions and SELECT rights, including the new **invoker** `check_fictional_attempt_qualification` required by the actual attempt INSERT-trigger path. Testing as schema owner would not establish that path.

### Restart basis, identities and original time

`metering.py` freezes the existing prompt commitment, actual character counts when observed, closed identity metadata, fixed attempt/settlement/dispatch/request/result/run/event IDs, closed transport facts, and usage anomaly flags. No prompt text, output text or raw identity string is added to immutable storage. The existing prompt digest is still an unsalted commitment; this packet does not claim anonymity or introduce a second content hash.

`set_terminal_meter_birth` assigns `transaction_timestamp()` server-side. A delayed run must use the retained `logical_run_at`, exact prompt commitment, source references, fixed run/event/result IDs, and projected meter. The event insertion timestamp remains its actual insertion time. This is explicitly the first successful terminal transaction's logical recording time, not provider billing time, monotonic completion time or a claim that the delayed event existed earlier. A known rollback has no stored first terminal; uncertain COMMIT must reconcile the original row.

`discover_fictional_terminal` and exact-ID `read_fictional_terminal` provide historical discovery, including after withdrawal. Absence does not prove no request, charge or settlement and grants no retry. Missing metadata or unresolved usage blocks nonpositive run projection while permitting truthful terminal history. Recovery therefore does not depend on rereading changed report text or retaining a transient completion object.

### Counts are independently sourced; unknown is not zero

`counts.py` uses H5's existing input `max(1, chars // 4)` and output `chars // 4` only for missing reported fields with an actual retained basis. Each reported counterpart, including zero, survives. Int64 bounds, source values and counterpart presence are checked independently. Missing basis yields `unresolved`, not numeric zero. The terminal SQL validator independently checks the exact keys, per-field values, provenance, formula, status, latency and estimated flag against settlement facts.

No transport entry with no contradictory observation gives `not_called`/NULL. The code does not claim that a prior authorization row proves a send or that this classification is a universal billing guarantee. An absent wire snapshot after transport leaves output basis unresolved. A real snapshot with zero received characters may produce an estimated zero. Invalid and overflow usage flags remain separately recorded; unseen reasoning is not invented. `resolved` describes token counts, not priced money.

The positive completion estimator shares the same arithmetic helper. Positive acceptance still requires a real usable wire observation, so its existing zero fallback for an absent observation cannot by itself create usable acceptance. Other consumers must not generalize that positive-only helper into complete terminal accounting; the new terminal producer carries the missing-observation distinction.

### Truthful disposition and preserved positive authority

The earlier draft defects are cured in these frozen bytes:

- `store_fictional_stage_result` explicitly assigns `x.result_kind := 'usable'` before calling the replacement guard. A SQL column default is no longer assumed to initialize a local composite record.
- Qualification observation is factored into `check_fictional_attempt_qualification`; its current head/configuration/route/time refusals use the dedicated `PQL01` state. `fictional_terminal_disposition` catches only that state around that observation and the time check. Pass supersession, source loss, permission failure, NOWAIT, driver errors and generic SQL exceptions are not converted into a qualification fact.
- The factored binding helper uses the `qualification_times` alias and has no unused local `q` that could collide with it. The retained card/pass/dependency checks and clock sampled after card waits remain present.

The nonpositive projector reconstructs only the governed run metadata and calls the real shared `record_owned_step` parser/minimizer/INSERT path. It derives refusal, transport failure, timeout, invalid output, or unavailable qualification from actual retained facts. Truncation keeps its machine-readable failure kind. Refusal evidence remains in the original settlement even when it coexists with another failure. Local/control/cleanup faults without an established stage cause refuse projection; they are not turned into model refusal, provider failure, spend ceiling or unavailable qualification.

Historical nonpositive evidence may be written against its actual retained pass without restoring current head or base state. The existing `guard_understanding_run` verifies that pass and its exact captured references; it does not require historical evidence to masquerade as current work. Neither the projector nor its historical retry mutates card ownership, queue rank or notices.

The new usable branch invokes the **exact unchanged predecessor positive guard**. The Python positive path retains current manifest, attempt/pass, fresh source-protection, owned completion, factual settlement and identity checks; new-protocol results additionally consume the meter's reserved IDs and logical time. `require_current_fictional_results` explicitly selects `result_kind='usable'`, then rechecks actual current qualification/pass/source under its owner. Nonpositive rows and historical exact-ID success confer no current dependency permission. Structural SQL checks do not authenticate raw wire content against a hostile producer; the documented trusted producer boundary remains.

### Producer exits and cleanup

The actual coordinator reserves the result/run/event IDs once with its dispatch/request/settlement identities. It captures the terminal snapshot after owning completion facts and before settlement, then routes the shared terminal operation through its existing short cleanup owner. Valid output, valid decline, observed refusal, wire/parser/HTTP failures, deadline, and established local/control outcomes reach that path. Prompt rendering failure can retain terminal truth with missing prompt metadata; inconsistent observations remain `facts_unavailable` rather than fabricating a no-call settlement.

Claim-COMMIT uncertainty preserves all generated IDs without a send retry. Terminal-COMMIT uncertainty retains the original snapshot for exact reconciliation. Process-control exceptions remain the original control exception after bounded cleanup; cleanup does not introduce a second provider call. The existing physical loopback transport and deadline connection remain selected unchanged except for the reviewed terminal composition delta. No runtime timing, socket cleanup or unknown-COMMIT behavior is established by this source reading.

## Evidence still needed before a bounded mechanical pass

The new tests should discriminate actual failures rather than only malformed constructors:

1. Real terminal transaction faults on both sides of settlement: meter, settlement and health/probe state must roll back together; exact same-snapshot retry and concurrent terminal owners must not sample twice. A real lost COMMIT acknowledgment must reconcile committed original IDs/time without another request.
2. Restart projection using only a fresh historical meter read after changed report text, pass supersession, source withdrawal and human ownership. It must preserve original references/commitment/time, exclude nonpositive rows from current-use results, and avoid restoring the old card state. Missing terminal or missing prompt basis must remain explicitly unavailable.
3. Per-field reported zero, asymmetric missing counts, observed zero-character output, absent post-transport observation, no-transport deadline, invalid/overflow flags and int64 limits. Direct ordinary SQL negatives must reach the intended meter/association checks, with positive controls and exact failure attribution.
4. Separate real qualification withdrawal/expiry from current pass-only failure, source-only failure, permissions, NOWAIT and other local SQL failures. Only genuine qualification/identity unavailability may mint that nonpositive cause. Positive acceptance must retain the prior source-loss and post-wait clock discriminators.
5. New-protocol fixed-ID/time consumption, delayed event insertion time, malformed member rollback, historical retry after lawful raw-event cleanup, and refusal/failure coexistence. Existing composition regressions remain relevant; acceptance callers must use the new receipt's reserved projection IDs rather than inventing a second trio.

The schema does not yet implement late usage adjustments, effective priced spend, original-month spend queries, accounting-availability dispatch handling, worker restart ownership, or queue/late-safety actions. Those are explicit next consumers, not established by storing a meter. The current `spend.py` still reads legacy `ai_runs`; it must not be described as complete or deduplicated for this new protocol. The adopted latest-ratified-price lookup, no-ceiling behavior, and existing cap remain unchanged. No new financial threshold, grace period, retry authority, real-data purpose, or production verifier is created here.

STOP — bounded source review complete. No execution or landing approval granted.
