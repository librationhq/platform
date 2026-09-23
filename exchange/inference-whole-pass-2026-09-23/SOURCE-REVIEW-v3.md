# Independent whole-pass source review v3 — 2026-09-23

Reviewer: `/root/whole_pass_independent_review`; maker of none of the candidate sources or tests. T0, off-cliff, report-only review of prospective T2 fictional execution. Earlier frozen sources and both earlier review reports remain preserved. No target import, SQL, test, Git, provider, production, canon or parked-package action was taken.

**Verdict: one P1 control-handling correction and one P2 exit-reporting correction remain.** The specific unbounded-join and parent-control masking paths in the v2 review are substantively corrected at source level. This is not runtime qualification or landing approval.

## Exact subject and checks

Frozen `BINDINGS-v3.json`: SHA-256 `fb3cc2830eb6fdd57647dcdd4b51914ce7ce8218dacc313ae36bf103f1c5ada3`, 36,800 bytes. `STATIC-v3.json`: `811249f5fc4836adc3338a451e4592c73b236bb01181ea49ff9dad9d15e940e7`.

The subject is candidate03 `pipeline.py` and `worker.py`, both exact candidate02-to-candidate03 patches, the selected unchanged composition/receipt/SQL dependencies, `CORRECTION-v3.md`, and the bound CPython thread implementation. I reviewed the changed whole functions with their callers and unwind paths. The connected assessment and runtime limits of the previous reports remain applicable.

Independent isolated standard-library inspection produced:

```text
BINDINGS-v3 fb3cc2830eb6fdd57647dcdd4b51914ce7ce8218dacc313ae36bf103f1c5ada3 36800
structured references 152 unique paths 127 all hash/bytes MATCH
AST parsed 76 empty 11
exact patch pipeline.py
exact patch worker.py
```

The instrument was `/private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python -I -S -B`, using only standard-library file hashing, AST parsing and `difflib`. Exact patches equal the named whole-file unified diffs. This did not execute target code.

## Substantive closure of the prior findings

F1's protected same-UUID receipt ownership and reconciliation remain intact. Candidate03 transfers a ready receipt before it waits for interpreter cleanup, so a delayed thread-state exit no longer prevents the persistence owner from retaining actual evidence.

For F2a, the actual child captures its interpreter-owned `_tstate_lock` before launch permission. `_finish_durable_thread` (`pipeline.py:207–226`) accepts only the exact builtin lock type and observes `locked()` without acquiring or releasing it. Each round/reconciliation cycle has one shared five-second observation allowance. Missing, unsupported or still-locked evidence retains the exact slot rather than asserting termination. The cleanup path calls neither `join` nor `is_alive`.

This is a justified use of the explicitly bound CPython 3.12 implementation, not a portable-threading or OS-termination claim. In the bound `threading.py` (SHA-256 `846f450ae794e4aab823a163f8c71d27751148af33e91dd3de886686a4e8ebfb`), `_set_tstate_lock` creates and locks the sentinel before `Thread.run`, and interpreter thread-state deletion releases it. `_wait_for_tstate_lock` can release a locked sentinel after an interrupted join and mark the thread stopped; avoiding all other joins on these privately owned threads is therefore part of the stated basis. Even zero-timeout join can subsequently block in `_stop`'s shutdown-lock bookkeeping. Omitting that unnecessary bookkeeping is the leaner cure. The source correctly retains uncertainty and disclaims guaranteed process exit, arbitrary repeated-interruption survival and interpreter portability.

For the three parent-control masking paths in F2b, cancellation now records control without opening gates; gate operations occur inside protected round cleanup. Worker reconciliation, status/diagnostics and connection closure have separate guarded opportunities, with original-control selection in the final propagation path. Advisory-unlock failure preserves an original process control and records the actual connection's unresolved lease. That lease uncertainty blocks new captured work until its owning connection is confirmed closed. Ordinary cleanup failures do not drive an infinite retry loop. These are coherent corrections to the prior evidence.

## F3 — P1: a ready child's process control can be deferred and then discarded

Evidence: the normal wait at `pipeline.py:461` is skipped when all authorized children are already ready. It therefore need not inspect their `slot.error` at lines 466–468. In cleanup, lines 508–510 transfer the receipt and then continue when interpreter termination is still unconfirmed. The child's non-`Exception` error is only considered afterward, at lines 516–517. A still-locked or unavailable sentinel can thus prevent that control from reaching `owner.control`.

The round can return unresolved attempt IDs at line 550, and `_run_captured_pass` can seal a degraded conclusion and return normally. Later `reconcile_fictional_runtime` at lines 358–370 transfers the ready slot, observes eventual termination, marks it collected and removes the round without ever inspecting `slot.error`. The actual child control is then lost. This is timing-dependent: the same object would be raised if the main wait observed it earlier or native cleanup finished immediately.

A second concrete timing is a retained ambiguous/unacknowledged starter that enters after the initial round has returned. If that child receives a control before completing its cancelled gate path, its ready slot reaches the reconciler, which likewise discards the control. Ordinary cancelled children with no error should continue to reconcile normally.

Falsifiable consequence: have a real child finish its product target with a distinct `SystemExit` or `KeyboardInterrupt` before the main wait begins, while delaying its interpreter cleanup beyond the observation allowance. The current code can return a degraded pass and later remove the slot without propagating that control. This is not a demand to survive arbitrary interruption at every bytecode; the implementation deliberately propagates these child controls on other timings.

Minimal cure: observe a ready child's control before any receipt-transfer or thread-cleanup branch can defer that slot. Preserve the first selected parent/child control and give the other owned cleanup its bounded opportunity before propagation. The reconciler also needs finite handling for a genuinely new late child control. Remember that a control has been handled so a retained thread-cleanup obligation does not replay the same already-propagated control forever. This needs no new transport, queue, policy or thread framework.

Qualification must distinguish a control already propagated by the main owner from a newly observed late child control; exercise both while interpreter cleanup is pending, prove exact object identity and bounded cleanup, and show later reconciliation neither silently discards nor repeatedly replays that control.

## F4 — P2: the returned at-exit status can contradict confirmed lease release

Evidence: `worker.py:1804` computes `pending` before connection closure. Lines 1833–1837 can then confirm closure of the exact lease-owning connection and clear `runtime._owner.lease_connection`. Line 1846 nevertheless publishes the old tuple as `pending_inference_evidence_at_exit`, while line 1848 obtains fresh diagnostics that can say `confirmed_by_connection_close`.

On a normal/once return with an outstanding lease uncertainty that is resolved by closing the worker connection, the caller receives a false unresolved-at-exit entry alongside evidence that it was resolved. This is false pessimism rather than false completion, but it weakens the truthfulness of the recovery interface and can misdirect operator follow-up.

Minimal cure: obtain the final pending snapshot after connection cleanup inside the existing guarded final-output block. If that read fails, represent status as unavailable and retain its safe diagnostic rather than reuse a stale tuple as an at-exit fact. Test both successful close resolving the last lease obligation and a failed final status read. No new reporting mechanism is needed.

## Remaining proof and next action

The exact ordered schema dependency remains corrected, and there is no source change here to stage dependencies/current qualification, graph/entity guards, exact conclusion effects, sole durable health ownership, minimized private output, decimal-history retry, narrow runner diagnostics or actual-breaker no-call projection. I found no additional defect in those connected source paths beyond the findings recorded across these reviews.

Actual whole-pass execution remains owed: seven called stages plus structural U5; mixed legitimate negatives; qualification/source changes and expiry after waits; early-human state changes; receipt settlement/final-observation lost acknowledgment with the same identities; retained native cleanup; the control timings above; exact conclusion/machine effects; restart without duplicate POST or reconstructed private completion; decimal history and diagnostic/breaker roundtrips. Process-local uncommitted evidence, absent full Q5 consumption, the human recovery surface and production qualification remain explicit limits.

Preserve candidate03 and this report, prepare the narrow separately bound successor, then review and qualify it. These implementation corrections need no founder policy decision.

**SOURCE REVIEW REFUSED — NOT SAFE TO LAND**
