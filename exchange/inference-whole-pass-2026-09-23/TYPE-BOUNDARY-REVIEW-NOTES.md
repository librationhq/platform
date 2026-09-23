# Independent typed-refusal design notes — 2026-09-23

Reviewer: `/root/whole_pass_independent_review`; T0, off-cliff, report-only. Static source and retained-evidence inspection only. No product/test edits, target imports, SQL, runtime probes, Git or parked-package work. These notes recommend a bounded cure; they do not approve an unseen candidate06 or supply execution evidence.

## Recommendation

Use the complete immutable dependency discovery already performed by `require_current_fictional_results` to acquire the **entire sorted current-head set before any canonical per-stage check or card/pass lock**. Include every prior row whose result kind is `usable`, plus the next called stage; exclude the synthetic `effect` label. Then read canonical current qualifications and compare each usable attempt's exact retained binding before invoking the existing full SQL guard. Keep that SQL guard independently authoritative and retain its checks after card/pass waits.

Give only explicit domain refusals owned by `check_fictional_pass_inputs` a dedicated code such as `PPI01`. Translate that exact code to `CompletionUnavailable` only around the immediate helper call. Translate the existing `PQL01` there, and around the final immediate attempt-time check, to `registry.QualificationUnavailable`. Preserve every other database exception. Add the existing `CompletionUnavailable` type to the dispatch owner's typed-refusal handling; public dispatch should reject wrong prior-round keys and duplicate run IDs before admission as `dependency_unavailable`.

The root independently proposed this same shape during the investigation. It restores the typed boundary without changing a source-protection predicate, weakening qualification, bypassing the SQL guard or reverting to the predecessor's partial-head locking.

## Why this order and mapping matter

| Condition | Boundary to preserve | Evidence and implication |
| --- | --- | --- |
| Withdrawn, missing, invalid or expired current qualification | `QualificationUnavailable` | The canonical registry read validates current state and bytes. The retained acceptance tests require this after withdrawal. |
| Active republished candidate with a changed authorization epoch, or replacement binding | `AttemptUnavailable` | Canonical qualification can be valid while the old attempt's binding differs. `_same_current` distinguishes this real authorization ABA; mapping every `PQL01` directly before that comparison would lose it. |
| Missing/foreign run map, wrong prior-round shape, superseded pass or invalid structural dependency | `CompletionUnavailable`; dispatch uses a bounded dependency/current-binding refusal | The v5 run surfaced concrete map and pass refusals as raw SQL errors, which `_owned` then presented as `database_uncertain`. They do not establish an unknown COMMIT. |
| Qualification expires while a card/pass lock is awaited | `QualificationUnavailable` at the immediate current-use boundary | The existing SQL guard and final attempt-time check sample real wall time after waits. An earlier successful canonical read is insufficient. |
| Source protection failure, arbitrary SQL fault, timeout, unavailable lock, lost transport or unknown COMMIT | Preserve existing source/error/uncertainty path | A generic `P0001`, `psycopg.Error` or transaction-wide conversion would hide defects and destroy the distinction this cure is meant to restore. |

The discovered Python rows and SQL pre-loop discovery join on the same tenant, run identity and acceptance identity and select the same usable result kind. Python uses the run's stage, as SQL does. For the admitted exact map, their set union with the next stage therefore agrees. Deduplicate and sort the whole set, call the existing lock function once, and only then allow narrower registry reads to reacquire owned locks. Preserve the empty set for an effect containing only nonpositive/structural results; do not call the registry's nonempty-stage API on that set or silently require fresh qualification for immutable negative evidence.

The SQL guard remains necessary: it checks scope, full stage shape, current card/head, exact conclusion authority, source ancestry, structural U5 fields/event, accepted association, actual dependency DAG, usable qualification/source/time and nonpositive terminal identity. Python's preliminary canonical checks are for typed refusal and exact authority comparison, not a replacement implementation of those predicates. Retain the source inspection and current-time checks after the SQL guard, and retain caller-owned transaction unwinding.

## Narrow implementation risks to check in candidate06

- Preserve a complete lock set before the first partial registry read. Reusing the old U1-only helper or reading one qualified stage before discovering the others would restore the lock-order weakness.
- Scope `PPI01` to this helper's own explicit raises. Do not wrap the helper body in a blanket `WHEN OTHERS` conversion; nested source checks and implementation errors must retain their original identity.
- Do not erase the authorization-epoch distinction by letting the SQL qualification check run before canonical registry and `_same_current` checks. With current heads held, its later `PQL01` principally addresses validity that expires during subsequent work/waits.
- Keep late source/time checks and the `conclusion_id`-specific effect guard. A typed refusal is still a refusal, never permission to project or dispatch.
- Import `CompletionUnavailable` from the already-used `inference_stage_completion` module in composition. Importing acceptance from composition's module top level would create a new cycle because acceptance already imports composition.
- Catch at the immediate function boundary, not around the caller's entire transaction. Deferred triggers and an unacknowledged COMMIT remain outside the helper's knowledge. Do not retry the failed owner in place.
- A failed connection close can still supersede a local typed refusal with uncertainty in the existing owner cleanup path. This cure must not claim closure or acknowledged transaction outcome merely because the operation first found a domain refusal.

## Specific evidence that must remain meaningful

`test_acceptance_regression.py` lines 438–455 require `QualificationUnavailable` after withdrawal and `AttemptUnavailable` after same-candidate reauthorization and replacement configuration. Lines 262–268 require the raw SQL source-protection error `Result protection unavailable` when same-owner shredding is caught at outer COMMIT. Lines 270–282 require the original injected `PX974` for the deferred COMMIT fault. A catch confined to the new helper's immediate `PPI01`/`PQL01` calls preserves those latter two obligations.

The whole-journey draft's effect-withdrawal case at `tests/test_whole_pass.py` lines 980–983 currently expects raw `PQL01`. Its expectation should follow the restored public API and require `registry.QualificationUnavailable`, while preserving its no-tail, unchanged card and exact completed-conclusion assertions. That is a declared typed-boundary correction, not grounds to remove the negative test. The draft's other direct SQL tests remain raw SQL witnesses unless their exact owned helper code is deliberately changed.

The failed v5 regression and all earlier failures remain evidence. Reaching 37 methods did not qualify the five affected methods or the whole-worker journey. The successor needs source review and a fresh exact retained regression; these notes infer no passing outcome.

## Inspected source bindings

| Source | SHA-256 |
| --- | --- |
| `candidate01/acceptance.py` | `2dff9589c9f329775220d8f169869e68e24d042a7add5f5753c6649f80e78d61` |
| `candidate02/composition.py` | `5773c63376852a165c8bd5ecae74dc2b016426c0f15d4382e67251df898d184c` |
| `candidate05/schema.sql` | `a0e5ab0e2e9c90816fbae890a6267a7908c2f494bbcffc8d5268410f5f5b8e25` |
| `candidate01/attempts.py` | `47230cfc43185bcbf12b5e556d918609893b3d9f64973166d825bd063794581c` |
| `../inference-qualification-store-2026-09-19/helper.py` | `2895b70b7e2f780917d3f2fe066252e54e5578af79e215aeaf3871e575f81703` |
| `../inference-terminal-metering-2026-09-20/candidate01/schema.sql` | `c0aa768d99901e0a5dbaea40c32cb33e57251077b276329dcdb3c6f4c1f44d84` |
| `../inference-terminal-metering-2026-09-20/tests/test_acceptance_regression.py` | `fee52edf4687df9e5f817ad447b8874f735040de159b83c9e9a26bcfd1d4b347` |

**The narrow design is recommended. Candidate source and runtime qualification remain to be reviewed.**
