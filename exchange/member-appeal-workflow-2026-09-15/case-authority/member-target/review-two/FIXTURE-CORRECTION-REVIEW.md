# Independent fixture-failure correction review

**Approve the narrow correction and one new bounded run using the exact successor below.** T0/off-cliff, exchange-only source/evidence review; no runtime or imports performed by this reviewer. Candidate behavior remains unestablished by `dbtest01`.

The failed log contains21 error blocks, each from `setUp → new_report` with `NotNullViolation` for `reports.intake_priority`. No test body reached its assertions. The child records21 methods,0 failures,21 errors,0 skips and unsuccessful; the test log reports0.821 seconds. The parent records exit1,16.05374208302237 seconds, all128 SQL files applied in the exact reviewed order, no input changes, complete drift checking, child reaped, labelled worker absent and scratch removed. The10 loaded module hashes match the bound sources. Child terminal output is empty; the retained scratch directory is absent. Container/process cleanup here is the recorded instrument result, not a fresh Docker inspection.

The earlier readiness review missed this mandatory fixture field. Preserve that review, its schema-compatibility limitation, and the failed run; none is retroactively a passing candidate test. The failure is an instrument setup defect, not a resolver refusal.

Historical0013 constrains the three legal priority values;0014 makes the column NOT NULL without a default. The actual two-line test-source diff adds `intake_priority` to the report INSERT and explicit `'normal'` to its VALUES. It agrees with this fictional fixture's receipt/overflow priority and false emergency observations. It does not run, replace or qualify an intake classifier. All assertions, concurrency schedules and21 method definitions are unchanged; no candidate, schema, trigger or grant is weakened.

| Exact successor | SHA-256 |
| --- | --- |
| `tests03/test_member_target_independent.py` | `6834f178844a9b025d3ddb6be9e570c6ceca7dc97498a6e07fc4f0f1e9b3aaa2` |
| `tests03/FIXTURE-CORRECTION.patch` | `c4b627ceb2f8e5b7d8a5ff86b1c528af6c179a671ba6edcca6816055905d850d` |
| `tests03/fixture.sql` | `a7ae66997098e2f7cbfdff6b61d6573e4160f22245b4998c5dfb5abcb411a986` |
| `DB-BOUND-FILES-03.json` | `e79be41df6a58410f3d3069b4c4711deebeb12d9dfb0a84b57740840a4fce42b` |
| `run_db03.py` | `41ef8d75f77a3a11f8359dcc8865f91edc6fc4b5cbb6db2ae3e4b289bdda1147` |

All141 successor bindings match; all10 import and128 SQL paths are bound. The127 schemas retain their exact order and bytes; the fixture is byte-identical. The manifest changes only the test selection/hash and identical fixture path. The runner changes only the manifest name at two sites and its digest. Worker4338/127.0.0.1:9839, interpreter/image, bounds, label-checked disposal and fail-on-incomplete-evidence rules remain unchanged. Candidate01 remains `9a1128295874cd98a76499ba3d75849b349d5cb32bfc08062fa4241417010070`.

Preserved failed-evidence SHA-256:

| `dbtest01` file | SHA-256 |
| --- | --- |
| `results.json` | `83a0471b7a709b613b02a0ab56fa8229b13c0f82d30f2893198a8a8cad88889e` |
| `child-results.json` | `cb7ad70b6842fe6e20e08e9e56bb153b17fe3321fb843dbe7e496a9d024a0de4` |
| `tests.txt` | `11c04f80a9031501550f2db9ad86d721e6b771d2e30e4f28005d460592816c49` |
| `child-terminal.txt` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

This approves a corrected instrument attempt only. Actual relationship/concurrency outcomes, real producer behavior, protected-content access, complete appeal integration, production operation and landing acceptance remain separate evidence boundaries.
