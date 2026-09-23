# Independent admission diagnostic outcome

2026-09-23. `/root/whole_regression_review`, independent of the product, fixture, test and instrument. T0/off-cliff saved-evidence audit only: standard-library file/hash/JSON checks and source comparison. No target execution, Docker operation, cure or rerun.

**Diagnosis established; product result remains FAILED.** The passive trace captured the original admission error before sanitization:

```text
class: psycopg.errors.ObjectNotInPrerequisiteState
SQLSTATE: 55000
primary: record "x" is not assigned yet
detail: The tuple structure of a not-yet-assigned record is indeterminate.
```

The saved context identifies the complete pre-loop `SELECT array_agg(DISTINCT stage ORDER BY stage)` in `check_fictional_pass_inputs`, including `JOIN spine.inference_stage_results x` and its `x.*` references; PostgreSQL identifies line 23 of that PL/pgSQL function. The selected schema declares `x record` before this query and first assigns it in the later `FOR x` loop. This actual error/context distinguishes the record/alias collision from a missing grant, typed fixture rejection or provider failure. The second observation is the original conversion to `DispatchStopped` with safe reason `database_uncertain`; the ordinary test still receives `DispatchUncertain`.

The unchanged method ran both protocol subtests. Anthropic failed during admission; the OpenAI-compatible subtest failed at the known subsequent peer bind with address already in use. There is one method, two error entries, zero assertion-failure entries and no skips/expected failures/unexpected successes. The transcript records 0.405 seconds; child elapsed is 1.6586290830746293 seconds and parent elapsed 24.074557083076797 seconds. The second subtest does not independently qualify or diagnose its transport.

| Saved output | Bytes | SHA-256 |
| --- | ---: | --- |
| `run01/parent-results.json` | 148800 | `b298cef173dc69725f075c951c1a185db861016ab70ecc8f8ed0007be560f093` |
| `run01/child-results.json` | 240259 | `ddaa38faafb03381e9d5d341d041f0c90007fbedab90834a752dbbb41f89ce97` |
| `run01/tests.txt` | 3680 | `156a76f0cb61985580b8ac4494bffbfb86feeb78d84b4a2ade7f787f745a2f6a` |
| `run01/child-terminal.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

Independent checks reproduce all parent-recorded child-output hashes, the exact 154 SQL applications in order and their zero `psql` exits, all 48 selected aliases and actual origin paths, and the singleton discovered test identity. All 388 observed runtime-file hashes match. The child retains 430 module-origin observations, no forbidden calls/audit refusals, no source/runtime/startup drift, no generated cache, no remaining added threads, intact call guard, restored profiles and revalidated host identity. The passive diagnostic did not displace the global call guard or change the reported failure to a pass.

The parent records child exit 1 and successful reap. Saved ownership inspections bind container `aa7ad4d5ad4302cafd30524568711ea5eb62d07fba3cc1d39003ee342639b6c7` to the exact run label. Its final owned removal returned zero; the following exact-name listing returned zero with empty output. Parent input drift and interruption history are empty. This verifies saved cleanup evidence, not a new live Docker query.

Preserve this failed run. The next justified action is an independently reviewed narrow SQL name correction, followed by the full retained37 qualification against the explicitly rebound schema. The diagnosis does not prove that correction works or exclude a later independent defect. No whole-worker, provider, production, platform-completion or landing approval is implied.

**DIAGNOSTIC CONFIRMED — PRODUCT QUALIFICATION FAILED**
