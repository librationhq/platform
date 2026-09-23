# Next whole-worker integration — source map

2026-09-23. Read-only investigation by `/root/ordered_observer_maker`; no
implementation, target imports, SQL or test execution. This report is outside the
frozen ordered-observer source manifest. The separate precision rehearsal's
outcome is not presumed.

**Connect the durable owner through the existing whole pass, rather than replacing
only `worker.call`.** The present dispatch, owned-completion, acceptance and SQL
result contracts are explicitly U1-only. A callable swap would leave duplicate
health sampling, unqualified dependencies and legacy run recording in control.

## Actual integration basis

The latest exercised whole chain is bound by
`exchange/inference-completion-integration-2026-09-19/PREPARATION-v2.json`
(`015cb243f027bd177fae532e11388edfc7727be8886228c2e62b819330501efc`).
Its saved independent `rehearsal/OUTCOME-run01.md` describes twelve passing
scripted-call integration methods, not a durable real-wire whole pass. I rehashed
these selected files against that preparation:

| Selected entry | Exact source and SHA-256 |
| --- | --- |
| Worker | `exchange/understanding-pass-orchestration-2026-09-19/candidate02/worker.py` — `2921bc16927dd5be425d4b9118dcf6d15787d157e6d08cdfc2cd72e59982bba7` |
| Walk | same directory, `walk.py` — `800fb6ed708e9c92e8ef010f4d12ce6ab4da5601243ea6aa8d9662182276c0f5` |
| Pipeline | `exchange/inference-attempt-completion-2026-09-19/candidate01/pipeline.py` — `ffca55065be38efaa98ea386b7d7606a0695a096037c68398df4420a4a04bbe2` |
| Captured inputs | `exchange/understanding-pass-inputs-2026-09-19/candidate02/prompts.py` — `3c8968ea135b9be349e831131a18af7048ce01ae1f20236f933347abd67f771a` |
| Retained pass | `exchange/understanding-pass-basis-2026-09-19/candidate01/pass_basis.py` — `7a4bd305e5a0be5505a9b7cd5f8da24b7eb03e9dba0ac0c077e0d9d554148914` |

The older integration selected retained-pass `runs.py` (`8e0e0806…`). The next
selection must instead compose the current terminal-metering runs/contracts,
qualification/attempt/acceptance, effective-spend and ordered-observer successors;
the twelve-method pass is not evidence for that new composition.

## Entrypoints and concrete replacements

1. **Worker:** `beat → _understand → understand_route_and_draft → run_pipeline`.
   `_pending_cards(capture_inputs=True)` enumerates only card IDs; preserve it.
   `_recover_sealed_strand_owned` and the whole walk share `_card_lease`, excluding
   a simultaneous machine-tail/recovery race. `Understanding` and
   `assemble_understanding` currently hold a boot-built legacy `call`, wildcard
   model pair and `DbProviderHealth`. The durable lane needs explicit fictional
   scope/transport configuration and current per-stage registry selection; a
   boot-time model tuple cannot authorize later dispatch. Keep production
   unavailable until its verifier/purpose/activation obligations are fulfilled.
2. **Pass start:** `_start_pass` already captures source material, starts the
   retained head and moves received→understanding inside one short admission
   owner. Keep that basis and the prohibition on network inside owners.
   `_PassState` currently keeps run IDs and conclusion intention only in memory.
   Add exact durable attempt/result discovery to this existing state flow, not a
   second pass ledger or latest-run stitching.
3. **Round execution:** `_run_pass` currently performs `health.admit`, `_spawn`,
   `_await_round`, `_settled_metering`, then `_seal`. `_await_round` selects another
   per-step timeout and calls `health.record`; `_seal` calls legacy `record_step`.
   On the durable lane, the existing bounded round workers should each call the
   concrete dispatch owner; the collector should collect its receipts, not choose
   a second terminal or sample health. Project/accept each reserved run through
   `record_fictional_stage_result` or `project_fictional_nonpositive`, and use those
   exact run IDs. `BREAKER`/`ROUNDS`/U5 constants and output ownership must import
   the newly shared homes; remove duplicate active definitions on this lane.
   The attempt schema guards the SAME `spine.provider_health` table and revokes
   old direct writes; keeping `DbProviderHealth.admit/record/release_probe` in
   this execution path would be invalid even before duplicate sampling. Preserve
   its legitimate read-side status consumers while retiring those old writers.
4. **Early visibility:** preserve `_land_the_card` and the existing card-deadline
   event/CAS while round calls are still running. That separate card visibility
   timer must not abandon calls, invent terminal usage or resample health. The
   synchronous dispatch cleanup and DB acknowledgment can outlast the selected
   wire deadline; waiting for all receipts before exposing the card would break
   the existing ≤5-second promise. A timely owned answer stays timely despite DB
   delay; a card already delivered to human review stays there.
5. **DAG and U5:** existing rounds are U1; U2/U3/U4/U5; U6/U7/U8. U5 is the existing
   structural no-input record, never a model call or health sample. Attempt
   admission already excludes U5 and expects exact prior-round run IDs. Existing
   SQL checks currently prove only same-pass step membership of dependencies;
   they do not prove all those runs remain accepted and qualified. Generalize
   source checks, prepared prompts, completion and acceptance to the seven called
   stages; retain U5 through an explicit check of its actual structural record.
   Do not invent a fictional provider qualification for U5. The result table's
   `CHECK(step='u1')`, usable-result SQL guards, terminal checks and Python's
   `require_current_fictional_results({'u1':…})` must change coherently.
6. **Final effects:** `_seal_pipeline` already freezes one conclusion identity/map
   and retries only a known rolled-back contention. `walk._finish_machine_tail_owned`
   checks exact current retained basis/map/receipt before routing and drafting.
   Extend this short owner to revalidate every used accepted inference and its
   qualification before effects; retained-source currentness alone is insufficient.
   Preserve the existing human-state, source-fence and per-card lease checks.

## Required refresh and recovery behavior

Before building a dependent prompt, validate its exact accepted dependency IDs and
current qualifications inside the short owner that renders the captured prompt.
Repeat current qualification/source/dependency checks at actual pre-connect,
pre-request and accepted use, using the established global→card/pass lock order
and fresh post-wait time. Do not silently re-render from changed live reports.

Before starting a fresh pass on an unfinished current head, discover its durable
attempts, dispatch phases, terminal IDs and result projections. A phase or absent
terminal is not proof that no request occurred. Reconcile exact identities after
unknown COMMIT; never let `_pending_cards` replay the pass merely because its card
still says understanding. A committed terminal with missing projection can use
its existing nonpositive projection path when supported. A lost transient positive
output cannot be reconstructed from its meter, and cannot justify another POST.
Accounting unavailable/unallocated/unsettled work needs explicit responsible-human
recovery state, not zero spend, a fabricated model refusal or only a swallowed log.
The current `_land_for_a_human` is best effort and not durable crash recovery.

Preserve `_recover_sealed_strand`'s current completed-conclusion/receipt check and
advance-only behavior. It must not rerun inference or reconstruct routing from
old claims. Further discharge/recovery authority remains founder-reserved.

## Smallest coherent next implementation

One bounded **whole captured pass using durable stage owners**, across all seven
called stages plus structural U5: typed stage context/dependency acceptance,
current registry/source checks, the existing three-round scheduler collecting
owned receipts, early card visibility, exact run/conclusion recording, and
restart reconciliation before any new wire action. Modify the existing worker,
walk and pipeline successors together; do not introduce a new orchestration
framework. Reuse the current fictional runtime and actual loopback transport to
exercise the complete worker path, retaining the twelve original integration
contracts and adding real concurrency, withdrawal between rounds, early-card,
COMMIT-loss, crash/recovery, single-health-sample and exact accounting witnesses.

The Q5 late-event emitter, shared queue guard and accountable-human safety consumer
remain an adjoining required implementation. Stored observations are not delivery;
the existing generic stale-task helper cannot serve all terminal/human-owned cards.
Keep its sealed enactment and human delivery evidence explicit. This suggested
next scope is progress toward the full platform, not a completion boundary.
