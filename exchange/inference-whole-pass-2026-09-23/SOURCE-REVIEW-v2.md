# Independent whole-pass source review v2 — 2026-09-23

Reviewer: `/root/whole_pass_independent_review`; maker of none of the candidate sources or tests. T0, off-cliff, report-only review of prospective T2 fictional execution. This report preserves and supplements `SOURCE-REVIEW.md`; it does not replace the earlier refusal. No target import, SQL, test, Git, provider, production, canon or parked-package action was taken.

**Verdict: further source correction is required.** Candidate02 substantially addresses receipt ownership and launch admission, but two P1 cleanup findings remain. This is source review, not runtime qualification or a landing approval.

## Exact subject and independent checks

Frozen `BINDINGS-v2.json`: SHA-256 `cb5fa5c25704cfda9615baa16005f84dc965adeb9ae10375f75c4ee18d3daff1`, 36,038 bytes. Selected `STATIC-v2.json`: `dc7092592277c1c6485805cb95bf5e63fe5b9a4f5d0494fc6930c9cfe8dd64dc`.

I read the three candidate02 successor modules and their changes against candidate01, the correction description, receipt persistence helpers, and the relevant bound CPython thread implementation. The unchanged connected stage/SQL findings and limits in my prior report remain applicable. I did not treat the 76-module inventory as proof of every unchanged product behavior.

Isolated standard-library inspection with `/private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python -I -S -B` independently produced:

```text
BINDINGS-v2 cb5fa5c25704cfda9615baa16005f84dc965adeb9ae10375f75c4ee18d3daff1 36038
structured references 152 unique paths 124 all hash/bytes MATCH
AST parsed 76 empty 11
exact patch composition.py
exact patch pipeline.py
exact patch worker.py
bound threading.py 846f450ae794e4aab823a163f8c71d27751148af33e91dd3de886686a4e8ebfb
```

The three patches exactly equal `difflib.unified_diff` of their named whole predecessor and successor files. AST parsing does not establish import initialization, SQL execution or runtime behavior. The bound stdlib file is `/opt/homebrew/Cellar/python@3.12/3.12.14/Frameworks/Python.framework/Versions/3.12/lib/python3.12/threading.py`.

## F1 disposition — substantive source cure; execution still owed

`DispatchReceiptHolder` now publishes the actual typed coordinator receipt before settlement and observation persistence, including control-interrupted paths. `_collect_durable_stage` transfers an unconfirmed receipt to the boot-once runtime owner before terminal projection can make the pass appear complete. `_reconcile_receipt` uses an exact-identity read, at most one same-identity write after a successful read, and a final confirmation read, each under an owned bounded database connection. Known refusal remains distinct from unknown persistence; neither is silently evicted. The original late-observation UUID and snapshot remain available in-process, and diagnostics expose only identifiers, bounded status and exception class.

That is an appropriate minimal extension of the existing persistence protocol. It creates no new transport, terminal selection, health sample, table or policy. The active-owner exclusion and refusal to begin new captured work while receipts or rounds remain also cure the draft race in which a concurrent reconciler could consume slots before the active pass recorded their claims. The final-card persistence checkpoint avoids the earlier persistent ordinary-error retry loop.

This closes the original F1 source path subject to the cleanup findings below and actual same-UUID/lost-acknowledgment qualification. Retention is expressly process-local: uncommitted facts can still be lost on process death. The separately owed Q5 event/queue/human consumer is not supplied by this interface and must not be inferred from it.

## F2a — P1: two unbounded joins contradict bounded cleanup

Evidence: `candidate02/pipeline.py:312` in `reconcile_fictional_runtime` and line 455 in `_run_captured_round` call `slot.thread.join()` with no timeout after observing `slot.ready`. Only the child publishes that event, which is an improvement, but it publishes it inside `_run_durable_stage`'s `finally`, before the target has returned.

The bound CPython `Thread.run` must still perform its final cleanup, and `_bootstrap_inner` must still execute `_delete`, which acquires `_active_limbo_lock`. Consequently, target-ready does not establish native-thread termination. A child that has published ready can still be delayed at bootstrap cleanup. Both joins can then wait without a bound, including in the function whose docstring promises one bounded beat/shutdown cycle. The current code does not reach its retained-cleanup status while blocked in that join.

Falsifiable consequence: allow a real child to publish target-ready while its actual bootstrap termination remains pending; the current reconciliation cycle can exceed its promised cleanup bound. This requires no further provider request and does not imply the provider's existing wire deadline failed.

Minimal cure: bound thread cleanup using the existing cleanup allowance or a shared finite cleanup deadline, inspect actual termination, and retain the exact thread/slot obligation if termination is alive or unconfirmed. Do not mark that slot collected or remove its round merely because join returned from a timeout. The actual receipt can be transferred once its target is ready while bootstrap cleanup remains outstanding. This needs no second wire timeout or executor framework.

Discriminating qualification: retain a real child's termination after its target-ready publication; prove the cycle returns bounded, reports/retains the exact cleanup obligation, and later clears it only after actual termination. Check zero additional POSTs or health samples and no premature round removal.

## F2b — P1: the original process control can still be replaced during unwind

Three concrete boundaries remain in the same promised control-preservation chain:

1. `_run_captured_round` catches the first control at `pipeline.py:419` and calls `owner.cancel(exc)` at line 420, outside its protected cleanup loop. `cancel` records the first object at lines 160–161 and then opens gates at line 164. If a second control occurs while opening a gate, Python enters the `finally` with that second exception pending. Even if cleanup then succeeds, it propagates the second exception and skips the `if owner.control ... raise` at line 491. Thus preserving the first object in a field does not preserve the exception the caller receives.
2. `worker.py:1787–1791` performs shutdown diagnostics and a second `fictional_recovery_status` read outside the reconciliation exception guard. A failure in that status read or logging handler can replace an already-active `SystemExit`/`KeyboardInterrupt` and bypass the connection-close block. The narrow connection-close protection below does not cover these operations.
3. `_card_lease` at `pipeline.py:1459–1468` releases the advisory lock in an unguarded `finally`. If the pass correctly re-raises its original control but the connection has failed, the unlock's ordinary database exception replaces that control. The caller can then receive a world/database failure rather than the control that ended the pass. Autocommit prevents a poisoned transaction from retaining the unlock statement; it does not make the connection immune to failure.

These are concrete failures of the correction's claim that the original control survives drain, final landing and worker shutdown. They do not demand immunity to arbitrary repeated interruption at every bytecode.

Minimal cure: keep original-control selection around the whole cancellation/unwind boundary, including best-effort status/diagnostics and the lease release, with a final propagation path that cannot be skipped by those cleanup exceptions. Continue independent cleanup such as connection closure when one diagnostic operation fails. Record an ordinary cleanup failure without replacing an existing process control or replaying the fallible operation indefinitely. Preserve truthful unknown lease/cleanup state; no generic cleanup framework or new policy is necessary.

Discriminating qualification: inject a second distinct control while the first cancellation opens a gate; separately fail the final status/diagnostic operation and advisory unlock while an original control is unwinding. Prove the caller receives the identical original control object, required child/receipt cleanup remains owned, later cleanup still gets its bounded opportunity, and no ordinary failure creates an infinite retry loop.

## Launch inference and connected assessment

Conservative native-start ambiguity is the right direction here. A terminal traceback frame in `Thread.start` is not, by itself, a proof that no native child exists. Some Python-level invalid-state errors are provably before native launch, but those invalid states are not normally reachable for the candidate's fresh exact `Thread` object and single launch. The candidate correctly avoids turning that generic traceback observation into an absence claim. Its closed admission gate and retained ambiguous slot are honest; a permanently ambiguous launch may need operator diagnosis, as disclosed.

The selected predecessor now names ordered schema candidate03 and the corrected component outcome, SHA-256 `2c48c6aa460517f0e566e6237b66942aac4917e74d0f061a4aa550abe9052f5d`. The original old-schema dependency in my prior report is resolved in this manifest. That component's qualification does not qualify the whole pass. The envelope selection now uses the already-fenced whole source rather than creating another envelope implementation.

I found no additional change in the successor that invalidates the prior source assessment of exact stage dependencies/current qualification, legitimate negative projection, graph/entity safeguards, lock order/freshness, one durable health owner, early-human exclusion, exact conclusion/machine effects, minimized non-reconstructible private output, integral-decimal historical retries, narrow diagnostics or actual-breaker no-call projection. Those observations remain conditional on execution of the connected whole-pass discriminators. There is still no full Q5 consumer, complete human recovery surface, real-provider guarantee or platform acceptance established by this source packet.

Next action: preserve candidate02 and both review reports; prepare a separately bound successor for these two cleanup findings, then independently review and qualify it. No founder policy decision is needed for these ordinary engineering corrections.

**SOURCE REVIEW REFUSED — NOT SAFE TO LAND**
