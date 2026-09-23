# Independent cleanup draft addendum v3 — 2026-09-23

Reviewer: `/root/whole_pass_independent_review`; maker of none of the tests or product sources. T0, off-cliff, report-only. This is source inspection of the sixth method and its shared helper's `interrupt=True` branch. No target imports, SQL, tests, runtime probes or product/test edits were performed. The v2 report remains unchanged.

The inspected `test_whole_cleanup.py` has SHA-256 `4062b510d33010aa23eea6ce33f4cdeb10da68b4c515ecb27015a17d3528b62c`. Supporting reads were `test_whole_pass.py` (`4b27f8fd12ca314c06483aa609467fc50f905eb43558e71f519de96a60711f63`), `candidate04/worker.py` (`7c8d9185a2870c173dede6cb675ffdbfa64cb1de395f55ce9fe6731cce255cf7`) and the bound CPython 3.12.14 `logging/__init__.py` (`43f86bbc08fdd5c7b6e697abffe1381f534a92bb32e1f1aee8360d6a142592a1`).

**Assessment: the new first-control/real-handler discriminator is sound at source level. One P2 observation gap limits its separate claim of no post-close status read.** This is not a runtime pass or approval of the complete F2 suite.

## Actual control and handler path

`test_worker_preserves_first_control_when_shutdown_logging_raises_second` invokes the actual `run_forever` helper. Its first `SystemExit` is injected at `worker.beat` entry, inside the caller's protected call region, after the actual connection handoff and retained lease fault. That branch never executes the beat body or its last-beat update; the earlier normal stopped-worker subcases remain the witnesses for that behavior.

The second control comes from an actual temporary `logging.Handler.emit`, reached by the product's real pending-evidence shutdown warning. It is not raised from a profile callback. CPython `Logger.callHandlers` calls the handler without swallowing this exception; `Handler.handle` releases its own lock in `finally` around `emit`. The emitted-object assertion requires this exact path to run, so suppressed logging would fail the discriminator rather than silently qualify it.

The product retains its first control while attempting independent connection closure. The test requires the identical original `SystemExit`, one injection, one actual secondary `KeyboardInterrupt`, the safe `shutdown_log` diagnostic, no local output, closure of the exact product-owned connection, cleared lease ownership and no fixture-assisted closure. The existing semantic ACL restoration and independent card-lock reacquisition checks remain applicable. Its profile observer still guards all eight work organs and the inherited forbidden paths.

The exact temporary handler is removed and closed in the outer `finally`; `_STOPPING` is restored there. On the qualifying path, the exact test-owned caller has completed and been joined before that restoration. No existing handlers are replaced. The shared connection handoff timeout correction from v2 remains present.

## P2 — the negative fresh-read assertion loses its trace witness

At draft lines 374–377 the trace callback raises the original control. CPython disables that caller's tracing when a trace callback raises. Therefore the same callback's later `fictional_recovery_status` observation at lines 378–384 is no longer active during shutdown. `final_reads == []` at line 483 cannot distinguish the present implementation from one that unexpectedly performs a fresh status read after closing the connection in this interrupted branch.

This does not invalidate the exact-control, handler, connection or local-output assertions, and the current product source explicitly skips final output publication when `out is None`. It is a limitation of the negative test claim, not a newly found product defect. The falsifiable consequence is that adding an unwanted post-close recovery-status call to this branch would leave this particular empty-list assertion green.

The minimal cure is a passive profile-side observation of post-close `fictional_recovery_status` entry for `interrupt=True`, with an explicit empty-count assertion. Profiling remains active after this trace exception. The observer should only record entry and connection state, never call product recovery itself inside the callback. Alternatively, narrow the stated claim to no output publication and do not present the trace list as evidence of no call.

## Remaining boundary

This sixth case supplies a concrete proposed discriminator for first-control precedence through a real shutdown logging failure. It does not cover a second control during gate opening or final landing, original-control unwinding through lease-unlock failure, failed connection closure, all ambiguous native starts, or the wider receipt/transport and ordinary-failure cleanup matrix. Execution remains disabled by the draft's empty selection and rejecting `load_tests`; bind and independently review the finite execution selection before running it.

**Sixth-method source review complete; the negative-read observation needs its narrow cure or a narrower claim. Runtime qualification remains unestablished.**

## Follow-up during the same review — P2 cured

After the finding above was sent, the root supplied successor draft SHA-256 `c663524728bada4d3666b4fd46cd6a30bd791dbf88c679bc87b1de11856c0364`. I read its exact changed helper sections. The interrupt branch now has a separate `post_control_status_calls` list populated by the passive profile hook on entry to the exact recovery-status function while the actual captured connection is closed. It requires that list empty. The non-interrupt subcases retain the original trace-side requirement of exactly one fresh read, including the faulting trace event that precedes profiling.

This is the narrow cure requested above. It makes no product call from the callback and preserves the inherited profile guards, control identities and handler lifecycle. The P2 observation gap is closed at source level; the initial snapshot and finding remain recorded rather than rewritten.

**Current sixth-method delta: no remaining concrete source defect found. No execution or complete F2 qualification is asserted.**
