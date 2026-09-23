# Independent cleanup draft inspection — 2026-09-23

Reviewer: `/root/whole_pass_independent_review`. T0, off-cliff, report-only. I authored none of the tests or product sources. I inspected source only; I executed no target code, tests, SQL or runtime probes and changed no product/test source. This report is not a qualification outcome or approval of the complete F2 suite.

Subject at this reading:

- `test_whole_cleanup.py`: SHA-256 `63b351bf2246e40e96831623e5b803d01eb2ab56d8da74d01a3b76e226945dd9`.
- `test_whole_pass.py`, including `observed_pass`, `invoke`, `worker_once`, terminal reads and fixture cleanup: `66aa61a24b688f093860d0bb03f52c0601f16d35e097f04ea6cb8e3893ef26e6`.
- `wire_fixture.py`: `565bcbf73a5d55277451c3134e26f261c76d339d622f525ce9a18e6872db021c`.
- Selected candidate04 pipeline/worker under `BINDINGS-v4.json`, `a96933fa732ed3164abcfa2ef92b6ca7a4573959c58bada949aa82676a25ce89`.

The draft has three methods, empty `METHODS`, and a refusing `load_tests`. It remains outside an executable selection. These are draft snapshots, not a new frozen preparation manifest.

**Assessment: no remaining blocking source defect found in these three narrow discriminators.** Earlier instrumentation gaps identified during this inspection were corrected or their unsupported claim removed before the subject hash above. One timing-assertion improvement remains advisable; broader cleanup proof remains owed.

## Injection placement and interpreter ordering

The installed CPython 3.12.14 header assigns tracing tool 7 and profiling tool 6. Upstream version-matched instrumentation dispatches the highest tool bit first. Trace therefore precedes profile for a shared event. The instrumentation also suspends recursive instrumentation while a callback runs. [CPython 3.12.14 instrumentation](https://github.com/python/cpython/blob/v3.12.14/Python/instrumentation.c#L789-L811), [tool dispatch](https://github.com/python/cpython/blob/v3.12.14/Python/instrumentation.c#L917-L942).

An exception from the Python trace callback disables that thread's trace function; it does not disable the separate profile function. This supports keeping the `_delete` profile hold after deliberately raising a control from a trace callback. A trace-return interruption must not be presumed to have produced the same successful-return profile observation; these tests use their own captured holder/control evidence. [CPython trace/profile trampolines](https://github.com/python/cpython/blob/v3.12.14/Python/sysmodule.c#L1003-L1045).

In the ready-child test, the control is raised at `dispatch_fictional_attempt` return, while its caller `_run_durable_stage` is within its existing protected `try`. The child records the exact error and publishes its real ready event. Holding the actual thread at `_delete` call delays interpreter cleanup after that publication. The parent's launch-return observer waits for both facts, so the test does not accidentally exercise only the earlier polling-loop control path.

In the late-child test, the profile call observer holds actual target entry before its body runs. The parent's `Thread.start` return trace injects the original control after startup acknowledgment but before `_launch_durable_slot` can record successful launch. On release, the child's line trace waits until the target has assigned its actual termination sentinel; its next-line injection is inside the target's protected `try`. It does not throw at function entry before the handler exists. Parent and child tracing are independent thread state. These are appropriate source-level placements for the two distinct timing cases.

## Guard, hold and evidence corrections now present

The first draft left next-worker and final reconciliation calls outside `observed_pass`. The current draft wraps them in guard-only `scheduled()` scopes. All three tests compare actual POST records, terminal rows and provider-health rows after the held work is released and both final reconciliations complete. Same-stage duplicate POST rejection is additionally enforced by the wire peer, with peer errors checked during fixture cleanup; the test's set of stage names is not its only duplicate detector.

Child-profile waits now record their bounded wait outcomes instead of raising an assertion that could escape only on the child thread. Parent assertions inspect those outcomes after observing the real sentinel unlocked. The instrument does not join or acquire a privately owned product sentinel. Test cleanup releases holds in `finally`, so an earlier main-thread assertion does not intentionally strand the child.

The third draft initially called reconciliation inside a profile callback. Nested product calls from that callback bypass the profile guard while instrumentation is suspended. Catching exceptions there would not restore guard coverage. That call and the active-owner claim have now been removed. The current method honestly covers only missing witness metadata: it saves the actual sentinel, explicitly injects `None`, proves retained work/backpressure, restores the same object and waits for its real release. It does not claim an unsupported Python runtime or concurrent owner exclusion.

The control tests assert object identity, the per-slot observation flag, actual retained cleanup, and non-replay on later reconciliation. The ready-child test preserves the exact receipt holder object, and the late-child test requires zero requests, zero terminal rows and unchanged health. The first test's delayed interpreter-exit witness and subsequent worker backpressure are distinct observations. None of these assertions alone qualifies the full worker shutdown path.

## P2 test-quality improvement: measure the supplied deadline

The ready-child test measures only time spent inside `_finish_durable_thread` and requires at least 4.9 seconds. The product starts its shared five-second deadline before that function is entered. A scheduler pause between deadline creation and the observed call can therefore produce a correct shorter call and a false test failure. This is not a product defect or evidence that the cleanup deadline is wrong.

Prefer recording the actual `deadline` argument at the observed function entry, then asserting that the held sentinel stays unresolved until that deadline and return occurs within the declared overrun allowance. Report the measured call duration separately. This tests the shared allowance the product actually implements and avoids treating it as a fresh per-call five-second timer. The existing upper-bound observation remains useful.

## What these three cases still do not establish

Remaining F2/related qualification includes true concurrent active-owner exclusion with the product call outside instrumentation callbacks; controls between multiple stage submissions and between collection checkpoints; ordinary start failure versus ambiguous start; an outstanding real wire request during interruption; second-control precedence during gate opening, final landing and shutdown diagnostics; finite persistent ordinary-error progress; advisory-unlock failure and exact-connection closure; and fresh post-close status success/unavailability. Multiple simultaneous cleanup owners also require the shared-deadline/no-starvation assertions appropriate to their actual states.

F1's actual terminal/final-observation lost-acknowledgment and persistent-refusal recovery, seven-stage whole-pass journeys, current qualification/source withdrawal, exact conclusion effects and broader regressions remain separate evidence obligations. No execution result is inferred from this inspection. Review and bind the complete finite instrument before running any selected tests.

**Three draft discriminators inspected; execution and complete cleanup qualification remain unestablished.**
