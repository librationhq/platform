# Actual-state engine candidate

15 September 2026. **T0/off-cliff, exchange-only implementation preparation.** The engine now evaluates the stored CardState after its parent lock, preserves unaffected axes, and refuses effects it does not implement. This packet makes no maker acceptance, full-floor, full-R6, deployment or `libration-door` claim. Two independent reviews remain owed.

## Scope and exact base

The frozen guard v2 base is manifest `d18664ea7d0f388fcf9160d8bf95cb6da8ec2f8e6f4ee95a479fc86e17475c87`, cumulative patch `a376e07e8c4c6a19d0fe872e1260b7016f53c8e697f93aeafe61354b1a09c306`. All its34 targets and21 recorded actual originals are preserved. This adds four targets, yielding38 cumulative sources:

- `packages/spine/route/apply.py`: actual-state load and bounded scalar implementation.
- `packages/spine/triage/ratify.py`: adjacent obsolete engine descriptions corrected; AST comparison excluding docstrings confirms unchanged behavior.
- `packages/spine/tests/test_route.py`: two private-helper calls now supply explicit CardState inputs; existing assertions stay.
- `packages/spine/tests/test_actual_card_state.py`:20 default-discoverable maintained tests.

The reused parent helper is unchanged at `f2f9c8b2afce08f984c1525cf26a880169f85fdbfaa9b0d35f3582601d7945df`. No model, migration, grant, prompt, threshold, gate, UI or API source is changed by this delta. Earlier source prose and the three actual original files remain in `originals/` or the frozen predecessor.

`caller-inventory.json` records the first finite actual-source inspection. `caller-inventory-runtime.json` additionally resolves overlaps through the exact guard base and includes the reviewed Dispatch helper and Console API. Both find the same nine direct action names: **operator_ratify, routing_success, routing_exception, manual_route, early_not_campus, resolve_ack, resolve_start, resolve_work_done, resolve_verified**. The runtime inventory covers13 explicit files; this is not a whole-repository/dynamic-import census. No additional direct caller was found in that set.

## Actual-state and effect contract

`commit_action` retains its signature and return behavior. It opens `conn.transaction()` even on an autocommit connection; when nested, its savepoint remains part of the caller's outer transaction. `lock_hold_cards` asserts tenant context and READ COMMITTED, acquires the existing parent NO KEY UPDATE gate and then reads the scalar tuple in a fresh statement. Actual base, resolve, protect, overlay, prior_terminal and stale_pending are converted to the existing model axes.

Audiences are read by explicit tenant/card predicates in signed-index order. A dictionary maps each stored index to a dense position, so `-2147483648`, `-1` and `2147483647` require three entries, not an allocation to the greatest index. Notices are read in UUID order; every actual notice state and audience reference is represented. A notice with no visible matching audience is a `ValueError` refusal, never an ignored child or an empty clean card. Missing cards are also translated to `ValueError`, preserving the existing engine callers' refusal handling. Uppercase tenant UUID spellings compare through the existing tenant helper; no actor/cookie spelling is rewritten.

Expected base and optional expected resolve are compared to the post-wait actual values. Expected resolve no longer supplies state or changes which effects are written. The existing model's guard and effect run on this complete CardState. Only the nine implemented action names are admitted. Any effect that changes a field outside base/resolve/protect is refused whole, including future CardState fields; overlay, stale, child and correction-origin effects are not silently discarded. The SQL reasserts the loaded base/resolve, writes the model's resulting scalar values and keeps the existing `implicated_refs=None` preservation convention.

INTERNAL actions stage no event and reject literal overrides. Other actions stage a member of the existing REFINEMENT tuple. A multi-literal action still requires the caller to choose: first versus subsequent ratification remains in `triage.ratify` under its existing outer card lock. This engine's membership check does not decide or prove that distinction. Its events are staged; folding, sealing and proof finalization are separate.

## Lock boundary

The engine takes **no child row locks after its parent lock**. Its plain child reads work with the unchanged committed-hold guard: a child writer cannot commit an incompatible state past the retained parent gate. Tests establish both relevant commit orders. A parent evaluator also completes while another transaction holds an existing audience row FOR UPDATE, demonstrating that this path does not reverse the child lock order.

Assignment acknowledgment, work-order polling, verification and ratification already hold the card FOR UPDATE in the enclosing transaction. The engine's compatible parent request is reentrant there. The exact reviewed Dispatch helper locks that same card before its last reauthorization (`dispatch_review.py`, card lock before `reauthorize()`); this engine adds no later supported row-lock wait to that reviewed acknowledgment. Its new child reads do not acquire row locks. Arbitrary concurrent schema/privilege changes and privileged writes that bypass the committed-hold protocol are not qualified here. Other legacy API authorization ceremonies are not newly reviewed by this engine cure.

## PostgreSQL evidence

All runs used existing Python3.12.14 and existing PostgreSQL18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. Worker4300 was absent before each run, bound only to `127.0.0.1:9801`, limited to1GiB/2CPU/256PIDs, started with `--pull=never`, and removed only after checking its ownership label. Its owned volume was removed with it. Every completed run records that worker4300 was absent afterward. No installation, provider request, service deployment or full oracle ran.

1. **Red baseline:** the unchanged predecessor engine ran three named methods. Three subtest assertions showed operator_ratify, routing_exception and early_not_campus overwriting real `work_done/guiding` with `none/none`; two methods errored on the old expected-resolve effect mode / defaulted resolve guard. `baseline-pg-owned.txt` records `Ran3`, `failures=3, errors=2`,17.167seconds. The subtest failures are not counted as three additional methods. The first sandbox attempt could not access Docker and is retained in `baseline-pg.txt`; the authorized owned-fixture run is the actual baseline evidence.
2. **First candidate run:**39 methods,38 passed and one new test assertion failed,108.615seconds. All20 selected compatibility methods passed: routing13, triage HTTP2, assignment1, work-order3, verification1. The only failure assumed the nullable `implicated_refs` default was `[]`; actual0038 schema declares no default, so it is NULL. The failed source, result and output are preserved in `history/test_actual_card_state-first.py`, `history/result-first.json` and `candidate-pg.txt`.
3. **Final own suite:** default unittest discovery found and executed exactly20 unique methods:18 ActualCardState and2 ActualCallers. **20/20 passed in31.030seconds** (`candidate-own-final-pg.txt`, `result.json`). The rollback test now seeds a nonempty prior implicated scope and proves it survives the failed action. The final suite also adds a real temporary restrictive-RLS policy witness: a visible notice with its audience hidden refuses, rolls back the policy, and leaves state/events untouched; normal `spine_app` visibility succeeds. An explicit reopened-origin load checks the actual prior axis before the unsupported workflow refusal.

Runtime sources did not change between the first and final candidate runs. Thus the final qualification comprises20 passing own methods plus20 passing selected compatibility methods against identical runtime, **not a claimed single40-method run**. The tests cover actual scalar/child projection, sparse references, real holds, parent waits and post-wait assertions, effect refusal, literal membership, internal and event-failure rollback, tenant/isolation refusal, actual assignment/poll orderings, verification and real first/reratification calls. Fixture modules are imported as modules and only finite helpers reused; no imported TestCase or inherited full suite multiplies ordinary discovery.

Run `python -B run.py` for the default20; add `--compatibility` for the40-method combined selection. `--baseline` intentionally exercises the predecessor failures. The existing Starlette/httpx deprecation warning is preserved; no dependency was changed to silence it.

## Frozen artifacts and remaining dependencies

- `own-delta.patch` (4targets): `8c22fc3be403db07394469a4c5dd85daf6c3d4e7fcf12ddc42b9aa3a80dfba77`.
- `candidate.patch` (38targets): `c4462c1c07093cafbb37168a7429b30b2032e0804751b1aa72b5e1c05b609adb`.
- `source-manifest.json`: `c7cfbd5115b9b2b1df9042c5fda0e3bdf32c8698800ce8b8645b243df53a79a8`.
- Engine source: `e6f1e2d9ad3b8c63d9bf1e5401399b1dfa5283e74cd01e66da8d6b2272d92ac5`.

`freeze.py` checks the exact sources, originals and dependencies and reconstructs both patches with zero fuzz/no offsets under this packet. The model is an unchanged hashed dependency. `verification.json` binds the measured runs and evidence, including failed attempts.

The early_not_campus entry retains its existing narrow function, now with real hold checks. It is **not** credited with its complete reporter/transfer/proof finalization duties. Correction origin and ended-audience anchor refinement, merged survivor mapping, actual stale-task/flag reconciliation, untouched legacy violations and their authorized reconciliation, and all other terminal performers remain coupled dependencies. The earlier guard cannot deploy as a complete terminal workflow on this slice alone. No fabricated served status, grandfathered violation, automatic repair, broad reopened exemption or new terminal action was introduced. Refusal diagnostics are factual candidate strings under ordinary review, not founder-attributed or ratified by the maker. Work stops at this frozen preparation for independent review.
