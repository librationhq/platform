# Independent source review — cancelled-round recovery

2026-09-23. `/root/whole_pass_independent_review`, maker of none of this source. T0/off-cliff report-only static review for a prospective T2 integrity cure. No target import, tests, SQL, service, Git, canon or parked-package operation.

**APPROVED at source level for separately reviewed finite qualification of this exact successor.** The narrow cancellation-recovery defect identified in `tests/CLEANUP-REMAINING-DRAFT-REVIEW.md` is addressed without new dispatch authority, fabricated child completion, discarded ambiguous starts, or a changed wire deadline. This is not a runtime pass, landing approval, or approval of the unresolved whole-worker behavior. The failed source-v6 whole28 result remains failed.

## Exact selection verified

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| `BINDINGS-v7.json` | 41727 | `acab798a187e5e1d86341662b757748aa22435a1fe7727b4f392046f0a4e649d` |
| `candidate07/pipeline.py` | 111406 | `62ae3f8b406250dd2d2c4abae09c2265f6cf722e45b5df3277eb95b958922f90` |
| `pipeline.v7.patch` | 2162 | `0369a760b0a57b3f51ac535207ce52aa2e281454ef30218423b1c14b9398de7c` |
| `STATIC-v7.json` | 310 | `8ccd5ed18fcb19149f70176a25b3fe80282f94d1fe32e390f27247fdaa96fd2b` |

I independently rehashed all 172 reference occurrences across 149 paths in the binding, with no size/hash mismatch; parsed all 76 selected complete Python modules including 11 empty initializers; reproduced the exact unified patch; and compared the predecessor/successor ASTs. Both `sources` and `selected_product_modules` replace only `packages.spine.understand.pipeline`. Only `reconcile_fictional_runtime` changes. All other module AST content, imports, selected source files, schema and schema order are unchanged. The predecessor is candidate04 pipeline `27285a2096caf14f97ca4ee4a2778bc0a1d89ed8fed6603efc97db8a2f52c22c`, selected by source-v6 binding `89adc943c52af140583eb5720050e2b3cfb3eb8242aa8a828393068d5880fd5d`.

I read the changed function in full with `_DurableSlot`, `_DurableRound.cancel`, `_run_durable_stage`, `_launch_durable_slot`, `_run_captured_round`, the receipt retention/reconciliation helpers, `_finish_durable_thread`, status reporting and runtime claim ownership. Earlier source review and actual retained37 evidence apply only to their unchanged surfaces and stated limits.

## Why the cure closes the demonstrated source gap

The prior reconciliation skipped every non-ready slot. A real never-invoked slot cannot become ready; a real started child behind a cancelled but unopened gate cannot reach its target finally. Either could retain the round and block later work indefinitely after an ordinary gate-opening failure interrupted round cleanup.

The successor first requires a cancelled retained round under that round's lock (`pipeline.py:364–376`). A `not_invoked` slot is retired using the producer-owned launch state; no ready bit or receipt is invented. `_launch_durable_slot:484–493` changes that state to `start_unconfirmed` before native start, and only records acknowledgment/authorization after actual start returns. Thus native-start ambiguity is not treated as never-started. The thread object may already exist in `not_invoked`, but the product has not invoked its start in that state. This is the existing trusted producer boundary, not resistance to arbitrary external mutation or another owner starting private threads.

For every other uncollected slot, reconciliation opens the existing gate while cancellation remains set. It never sets `authorized`, invokes a model, or calls a dispatch/replay function. The actual child checks authorization and cancellation under the same round lock before transport (`179–205`); opening a cancelled gate therefore lets that child reach its own finally instead of granting work. All pending gates in the round receive an opening attempt before waiting on a child, avoiding the old self-created blockage. An uncancelled retained round is rejected visibly, not silently cancelled or discarded.

The subsequent ready wait uses the same one-cycle five-second deadline as the interpreter-exit observation (`358,379–386,398`). It is not renewed per slot. Ready must still be set by the actual target; successful cleanup still requires the retained exact CPython sentinel to be observed unlocked. A missing witness, never-entering ambiguous start, still-running target, gate failure or exhausted allowance retains the obligation. No `join`, `is_alive`, sentinel acquire/release, OS thread mechanism or new timer is introduced.

Ready child controls are selected before receipt/sentinel deferral. Gate/wait ordinary failures record a safe class and permit other slots their bounded opportunity; they do not drive an unbounded retry loop. The existing outer guard preserves the first selected process control through later cleanup errors, clears active ownership, marks the newly observed child controls, and propagates that original object once (`387–425`). Previously delivered round controls are not replayed. Receipt retention still occurs before confirmed thread retirement, and receipt persistence uses the original exact IDs and original content; the cure neither fabricates evidence nor broadens acceptance.

The shared five-second allowance bounds these target/exit observations, not all database reconciliation or the entire worker beat. Existing actual database reconciliation retains its own finite owners. Scheduling can still prevent confirmation within one cycle; keeping uncertainty in that case is correct. The controlled draft's expectation that an already-entered cancelled child with no pending database recovery exits in one cycle is an appropriate discriminating witness, not a universal operational latency guarantee.

## Qualification still required

Bind and independently review the exact successor tests and execution instrument before running. Exercise both cancelled-gate cases: provably uninvoked and genuinely started but ungranted; require zero extra POST/terminal/health activity, actual child-owned readiness where applicable, interpreter witness, original control identity, and no replay on the next cycle. Preserve active-owner exclusion, ambiguous native-start retention and late child-control handling. The existing eight-method remaining-cleanup draft is unexecuted; the additional worker-close method needs its exact shutdown-only guard selection rather than inheriting the first28's two-method exception.

The preserved whole-v4 failure still leaves happy-worker timing/tail behavior, recovery, other whole-journey branches and fixture expectation corrections unresolved. `CHANGED-SOURCE-EXPECTATION-REVIEW.md` separately distinguishes ordinary source edits from actual source revocation; candidate07 does not change that boundary. Complete Q5 delivery, production authority/identity, restart recovery and full platform completion are not established. No broader source or runtime claim follows from this approval.
