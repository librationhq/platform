# Independent saved outcome — monitoring v2, run01

**FAILED.** One selected method ran, with **two failure entries and zero errors**; these are not two executed methods. The unchanged happy-worker test failed its 10-second wait for the pipeline-return barrier. Its inherited fixture cleanup then failed because the owned database worker thread was still alive. Test time was 17.704 seconds; child time 25.099492 seconds; parent time 62.975189 seconds. The later launcher cleanup drained the remaining threads and removed monitoring correctly; that does not erase either test failure.

T0/off-cliff independent saved-output audit: full test output and result inspection, hash/JSON checks and primitive timing analysis only. No rerun, target import, SQL, product/source edits, Git or parked-package action. I made none of this selected product, test or monitoring instrument.

## Exact run and saved artifacts

The parent records enabled runner `8fe05cb18275f0bd97b69c6763b7fe4e09c33e7fdc9c4b1ba2e70bda2f105011`, selector `0351cf3af7de52cf1d4224fe4371a9ef4be233d1f0427de3d093a7389c7164ea`, runtime `9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946` and passed preflight result `e308fe85acd58feb3c922abec4a09bde4a1ddf23a10ad5254664397479217132`. This is the corrected enabling-v2 successor, not the preserved four-review refusal. The parent and child return failure; child exit code is 1, with no parent interrupt.

| Saved output | Bytes | SHA-256 |
| --- | ---: | --- |
| `run01/parent-results.json` | 162377 | `c4ebe3dd9069cec861d7f1066dc4febc8b3c535c4c30ae2b2220cf1e1c20eb0a` |
| `run01/child-results.json` | 506637 | `9a3095efa84c629b0245e4f8813cd4ad403f65963c78bfb2deb623b507270d46` |
| `run01/tests.txt` | 2112 | `527024c8ecaf1d84b923cf3db4b193514e30087a3adca175231c5e177f314a10` |
| `run01/child-terminal.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

The parent-bound output hashes match. All 160 applied SQL entries and all 81 selected module paths/hashes match the reviewed selector in exact order/mapping; all 81 recorded module origins match those paths/hashes. All 427 observed runtime file hashes still match. Source08 and the original selected test body/clocks remain unchanged. Of 176 recorded Docker commands, all 160 SQL applications return zero; the only six nonzero results are initial `pg_isready` probes returning 2 before readiness.

## Reached behavior and timing

The saved diagnostic population is 1,026 rows across 17 named functions: 513 call/return pairs, paired by actual thread and function with nesting. There are no unmatched entries, orphan returns, negative intervals, overflow or diagnostic errors. The monitor separately records 521 starts, 513 normal returns and eight unwinds; these counters include fixture-only observed entries as well as diagnostics and must not be mistaken for the diagnostic row count.

The actual pipeline ultimately returns `route='triage_review'`, `landed=True`, `current=True`, `source_status='current'`, six degraded steps (U2/U3/U4/U6/U7/U8), causes `first_progress` and `transport_error`, and no reported recovery-attempt IDs. Seven dispatch and seven collection entry/exit pairs and all three rounds are observed. These observations do not substitute for the unexecuted terminal-row, exact-request, drafting or repeat assertions. The test body stopped at the first barrier assertion; the competing worker, successful final state, dependency checks and second observation/repeat scope were never reached. Accordingly only one fixture scope opens/closes, rather than the two required for overall success. No `WHOLE_JOURNEY` success marker exists.

| Observed interval | This run wall / caller-thread CPU, seconds | CPU4 wall / caller-thread CPU, seconds |
| --- | ---: | ---: |
| `run_pipeline` | 20.083928 / 0.279857 | 8.608632 / 1.635055 |
| U1 round | 3.281065 / 0.046791 | 0.809402 / 0.116312 |
| U2–U5 round | 8.669051 / 0.091037 | 2.908575 / 0.463774 |
| U6–U8 round | 7.109596 / 0.086063 | 4.362322 / 0.726962 |

The selective observer run uses less measured CPU in these calling threads but takes longer elapsed time and follows a different failure path. CPU4's pipeline returned `continue` with empty degradation/cause lists and had 752 diagnostic pairs, versus 513 here. Source inspections are 95 in CPU4 and 31 here. This is not a matched throughput sample and does not establish a causal speedup, a product regression, a latency cure or the source of unmeasured wait time. Caller-thread CPU excludes work in the other Python threads and PostgreSQL; inclusive nested intervals must not be summed as distinct cost. Database waits, scheduling, transport and environment contributions are not separately measured here.

Relative to actual recorded pass start, `_land_the_card` enters at +4.514244 seconds and returns true at +6.850381 seconds. The commit instant and an external visibility observation are absent. Therefore five-second committed visibility remains unestablished. The actual pipeline returns at +20.083902 seconds, after the test's 10-second return-barrier wait has failed. Its fixture hook has then left scope; the still-installed diagnostic adapter records the later return without manufacturing test success.

## Guard and owned cleanup evidence

Exact adapter `911220bcb86ed73b1d5c20dc5da61332a87c6c13da80d290f1ddd76978c9910f` is recorded. The 24 outer identities equal the prepared inventory; local forbidden/observed/diagnostic counts are 14/7/17, guard/observation unions 26/19. Forbidden calls, audit refusals, monitor errors and diagnostic errors are empty; overflow is false. The nested-callback exclusion remains explicitly false for monitoring coverage, as reviewed. Legacy profile/trace are absent.

At final launcher cleanup, three durable-stage threads and the owned integration worker all record `alive=false`; unexpected live threads are empty. Monitoring remained intact through cleanup, owned tool IDs are free, global and local masks are zero, fixture hooks inactive, and removal succeeded. Host identity and public CA inputs are revalidated; startup-module drift, runtime drift and input drift are empty; no bytecode cache is created. None of these observations retroactively cures the earlier fixture cleanup failure.

The parent records `child_reaped=true`. Its inspected container has the exact name/owner label and pinned image, loopback database binding, bounded resources and no host bind mount. Removal targets the inspected full container ID `f52b5db05efc2f6b0915c215b1bc21ea7b08a3d666b567e2f534ef85d3150562`; the subsequent exact-name listing is empty and `owned_container_absent=true`. No active run or owned container remains in this evidence.

This is a preserved failed fictional one-method observation, not whole28/F2/Q5 qualification, a performance acceptance result, a landing verdict or platform completion. A subsequent change needs its own review and exact evidence; this failure must not be reclassified through narrative or discarded.
