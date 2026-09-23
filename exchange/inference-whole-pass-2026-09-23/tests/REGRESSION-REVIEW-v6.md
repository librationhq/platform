# Independent retained37 test and disabled-instrument review v6

2026-09-23. Reviewer `/root/whole_pass_independent_review`, maker of none of the product, tests or launcher. T0, off-cliff, static report-only inspection. No target imports, SQL, tests, Docker or runtime execution. This one report records both the test refusal and the disabled launcher's readiness status; it creates no execution authority.

**REFUSED for execution: one concrete fixture defect prevents the new typed-boundary subcase from reaching dispatch.** Preserve v6 unchanged. Candidate06 product source is unaffected; its separate source review remains applicable. A narrowly corrected successor requires exact binding and review.

## Exact inputs

All paths below are relative to `exchange/inference-whole-pass-2026-09-23/`.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `tests/PREPARATION-REGRESSION-v6.json` | 107812 | `1a88be07f6ad02196b199100b44e971cb0dd793d3711f3822193e6d8502cb4b7` |
| `tests/BINDINGS-REGRESSION-v6.json` | 4158 | `bd60b52bf1c9b24b75958c46dc51a88865c163df811c80cf6e388ef925cb4f13` |
| `tests/test_composition_regression_v6.py` | 31303 | `c74b93adc63d04f634d7cfb2a2b13c841cd21e74cdcc8389ca0ab50cb6cbbda2` |
| `tests/composition-regression-v6.patch` | 3967 | `c58bb07a107c5d6017d8d00e7570cabfe5ecf44b6bc0b17a2f49ed3e3fe33e6a` |
| `regression-rehearsal-v6/run_db.py` | 24183 | `20ed1869ea5a812973c69393c79c7dc204083d26ef74419912a45fe61b67806e` |
| `regression-rehearsal-v6/SELECTION.json` | 55314 | `4fe75055f6d55681908b55b4aa5306e3e116767fbde9580cda49043348fbfa7c` |
| `regression-rehearsal-v6/launcher.patch` | 2097 | `2f002e91d69119be6cd20522c98410a8e5608799521f40ef206650211b197e42` |

## P1 — incomplete U1 fixture fails before the intended boundary

The new `unknown_dependency` branch in `test_local_binding_protection_stage_and_production_refusals` constructs `U1Relevance` with only `campus_relevant`, `confidence` and `rationale`. The selected `packages/spine/understand/contracts.py` defines `emergency_like` and `person_implicating` as required booleans without defaults (lines 203 and 207). `model_validate` therefore rejects this fixture before the test enters its `assertRaises(DispatchStopped)` dispatch call.

The claimed discriminator—correct dependency keys and a valid claim shape with an unknown run UUID reaching current-use lookup—is not exercised. This would produce a validation error instead of evidence for `CompletionUnavailable` crossing the real owner boundary. The smallest cure is to use the existing complete fictional `self.answer()` shape, or supply the two explicit fictional booleans. No product, policy or expectation change is needed. The maker and root acknowledged the defect before execution and are preserving v6.

## Remaining test delta is coherent

The exact stored test patch reproduces the independent diff from the selected predecessor. AST comparison finds only the two declared test methods changed; every helper and the other seven composition methods remain identical. All bytes from the four-phase lost-COMMIT-acknowledgment loop onward are unchanged.

The breaker assertion follows the existing product branch: a real breaker denial before a call is `not_dispatched`, with `breaker_open`, no call/transport/request/terminal signal and a NULL health sample. The strengthened assertions require only `prepared`, a persisted breaker-open admission with no probe nonce/time, exactly one settlement with the actual receipt's identity, no denied-attempt probe release, and unchanged full winning-probe health snapshot—including ownership, nonce, acquisition/update times and history. The actual winning request remains held; its POST list cannot grow during the denial. Releasing that peer must still allow the winner to settle successfully. This does not invent a successful denied call or weaken probe ownership.

The added database reads use real fixture connections and actual retained rows. The complete health snapshot helper includes all eight selected health fields. The existing peer and call cleanup remains in place. No function, clock, receipt, health outcome or database result is replaced by this delta.

## Selection and disabled instrument

Independent static inspection verified 515 structured reference occurrences across 261 unique paths in preparation and selection, with no hash/byte mismatch. All 48 selected modules parse; four actual package initializers are empty. The 37 test IDs, configuration and runtime references equal v5. Relative to v5 only composition, acceptance and the composition-test alias change; SQL input 153 alone changes to candidate06. The first 152 SQL inputs and final grants are identical. Selector module, SQL and test inventories equal the preparation exactly.

The exact launcher patch reproduces the independent predecessor/successor diff. Only the `bindings` operational function changes: it admits the declared composition-test successor and requires the candidate06 schema path. The child, all other operational functions, passive exception observer, global forbidden-code guard, profile-restoration requirement and result accounting are AST-identical to v5. The selector remains `execution_enabled=false` with an empty review list, so this packet is disabled.

I also inspected the retained parent lifecycle source and its exact selected span. The 300-second child and 420-second parent main-work bounds, original product 6/30 clocks, numeric loopback ports, ordinary fixture identities, pinned cached image, resource limits, stop-on-error SQL, child process-group termination/reap and exact owned-container cleanup remain unchanged. Source/runtime/native/host/CA observations and no-cache checks remain part of the instrument. Skips, expected failures and unexpected successes cannot count as a pass.

The passive owner-exception diagnostic still observes at most twelve unique bounded entries; capacity exhaustion is not evidence that later errors did not occur. The unchanged full-suite and final guard checks do not make this an uninstrumented performance measurement. No whole-worker/walk tests are selected.

## Required successor

Preserve these v6 artifacts and this refusal. Bind the complete corrected claim fixture in a successor test file, preparation and disabled selector; keep source candidate06, the exact cohort, SQL order, bounds and guard behavior unchanged. Recheck the narrow delta and then independently inspect an enabling-only successor. The v5 actual failure remains failed evidence, and no v6 execution occurred in this review.

**REFUSED for execution until the narrow fixture correction is independently reviewed.**
