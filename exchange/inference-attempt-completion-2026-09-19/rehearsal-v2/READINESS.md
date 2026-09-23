# Independent successor readiness — completion test expectation

Reviewer `/root/retention_schedule_review`, 2026-09-19. T0/off-cliff. I made none
of the completion implementation, companion, tests or launcher. No target import,
execution, SQL, database or network action occurred. This is a finite delta review,
using the prior complete instrument review and actual failed-run evidence.

**READY for an enabling-only successor and one root-owned finite run.** The
currently reviewed selection remains disabled. This is not a passed test result,
production qualification, complete Q5 implementation or landing verdict.

| Exact successor input | SHA-256 |
| --- | --- |
| `rehearsal-v2/run.py` | `c2c193357a6a15119b2023b42bc6f607757ce165858cdeab95cb458c793cb4cc` |
| `rehearsal-v2/SELECTION.json` | `59b1a9f9801858a2e9b3d9d7dee3429883efd685a0cb37185a00a021df320b19` |
| `PREPARATION-v3.json` | `5145c0c3e905bdf7cc11bbb10efb161a4aeed9641607b342f16d1e1eac3a549e` |
| `test_completion_v2.py` | `ccb45a893347e6b493d8547326378ba5265ef4f555d5e1934a53dc5360fa6766` |
| Exact test patch | `aa2846fd9ac8f863b3ca26dd217f267a4965acb67628993e72331199edbbc733` |
| Prior instrument review | `56e3c8764cb2a08281eccee4cbfb3cc242338b2215bfd609a6a9b273337c2ea2` |
| Independent first-run audit | `269ea35aafb3b9698ef33f05f1bd3d3ee2a1347033ce066ce75ad74dc88fd83e` |

I read the complete successor launcher and test module, the exact test patch,
selection/preparation differences, prior instrument report, saved first-run
transcript/results, selected `_wait_alive`/`_await_round` and actual BUDGETS.
The patch changes exactly one assertion string plus its explanatory comment.
Normalizing only that `first_progress` string back to `hard_timeout` makes the
complete test-module AST identical. All late snapshot/identity/usage assertions,
barrier releases, thread joins, health checks and budget-invariance checks remain.

This is justified by actual control flow, not merely by the observed failure:
first-progress is 6.0 seconds and hard timeout 30.0. The pending, no-progress
barrier case expires at the earlier liveness deadline. The ready-completion
sibling follows the separate hard-cap branch, whose assertion is unchanged.
The original failed run did not reach the late-metering assertions. The new run
must reach and pass them; the failed run remains preserved.

The new launcher is byte-identical to the prior reviewed original draft. Its
sibling-directory `HERE` keeps its new `run01` separate from the failed run;
ROOT resolves to the same repository. The new output directory is absent at
review. Against the executed selection, the sole module change is the test
successor. All sixteen other whole modules, runtime/helper/parent inputs and
thirteen IDs remain the same: seventeen modules, four empty packages, zero SQL.
PREPARATION-v3 only changes that test binding and adds its patch/failure evidence.
All 55 direct reference occurrences (38 distinct files) in preparation plus
selection match measured lengths and hashes. The module maps and exact sorted
thirteen-method lists agree.

The original independently reviewed parent remains the sole extracted function:
exact span `bd0b9a1d3ee78a759d8005b244d7232d632ea66e13042c412672cf4796af5fd6`,
selected-Python-3.12 adapted AST
`8477975205111e476a9963443e0c42a463c5fa49c90668ede62e0357de1af50a`.
The actual successful parent lifecycle in the failed test run is reusable evidence
for source/selection bootstrap, 30-second child bound and reap, isolated flags,
absent caches, output hashes and repeated drift checks. No new process model,
thread policy, import substitution, networking or SQL capability is introduced.

The whole qualified runtime helper still supplies the import/native/host checks.
The launcher still denies all socket creation and network/process audit events,
profiles actual Psycopg connect entry points before target import and in new
threads, verifies hook presence, and refuses new live threads or origin/native/
input drift. These are the inspected trusted-code rehearsal boundary, not a
universal native-code or filesystem sandbox. The tests use in-memory fictional
call closures; no actual provider is contacted and no database is provisioned.

Permitted enabling changes are: set `execution_enabled=true`; bind exactly the
completion source review
`8a319bd0d632cbfe99174cdc15c65e7b1b0d6c8e9d141832aed10ce96dabdb1f`,
final candidate03 companion review
`0a130f9f348da79af4c7a06e3476934942a8a03de32789520f6ce180d31906d8`,
and this report; clear the now-satisfied unmet-prerequisite descriptions; update
only the selection filename and corresponding core/source bindings needed for
a preserved enabled wrapper. No function body, subject, test, inventory, budget
or guard change is covered. External runner/selection hashes and the exact
`rehearsal-v2/parent-pycache-absent` invocation prefix remain required. The carried
selection limit mentioning candidate02 is historical prose; the exact module
map and final companion verdict unambiguously select candidate03.

Retain all prior limits: whole `_run_pass`, accepted-run persistence, queue/cause
union, durable attempt/health authority, qualification, late safety consumer and
activation remain outside this thirteen-method run. Root must inspect the actual
successor output before crediting previously unreached assertions. Stop here;
no execution was performed by this reviewer.
