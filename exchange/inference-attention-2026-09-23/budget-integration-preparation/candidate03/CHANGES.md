# candidate03 — candidate02 plus the F2 cure

Maker: Claude Code (Opus 5.5), acting as the accountable hand under the founder's live command of 2026-09-24. This is T0/off-cliff, disabled source preparation. **This note is a maker's claim, not a review.** I authored none of candidate02; my authorship is only the delta described here.

## The one change

`pipeline.py::reconcile_fictional_runtime`, the claimant-exit `finally`:

- **Restored:** the predecessor's nesting. It reads `try: with owner.lock: owner.active=False` / `finally: if control is not None: … raise control`.
- **Why:** candidate02 had put the lock release and `raise control` in one block. A control raised while that contended lock was being acquired therefore propagated instead of the first selected control. And the observed slots went unmarked, so they could replay next beat. This is `SOURCE-REVIEW.md` F2, candidate02's independent door, which rated it P2, and it is the cure that door prescribed.
- **Where to see it:** `pipeline.py.patch` is the whole delta, candidate02 → candidate03.

**Nothing else changed.** Every other product file is candidate02's, bound by path in `BINDINGS.json`. That includes `captured_finalization.py` and `worker.py`. The bindings file itself differs from candidate02's in only four places:
- `scope`;
- the `packages.spine.understand.pipeline` entry;
- `candidate_files`;
- two new provenance entries, `predecessor_binding` and `predecessor_approval`.

## Limits carried forward

Named here because candidate02's door asked that they be named before qualification.

**F3 (P2): the visibility cure reaches only cards owned by a retained finalization.** In the door's words:
- **The residual:** during persistent debt on card A, an open-head card B without an owner is not landed by the worker, and new `received` cards are not started, until A's debt resolves.
- **Why it stays:** this sits inside the accepted design's scope (`RAW-VISIBILITY-DESIGN.md`: "do not add an unbounded scan of all tenant cards").
- **Discriminator owed:** an open head without a retained owner while another card's debt is retained.

**F8 (P3): the writer clamp near the landing deadline.**
- **The effect:** an ordinary end-of-pass finalization that begins within about its own execution time of `started_at + 4.5 s` receives that remainder as its database timeouts and is cut with an unknown outcome. The recovery claimant concludes it a beat later.
- **The cost:** the worker records that pass as a failure, and that beat's routing step is skipped.
- **What holds:** no durable outcome is lost, and the `finally` checkpoint lands the card in the remaining window.
- **Discriminator owed:** a live conclusion beginning about 100 ms before the deadline.

## Known and deliberately not changed here

Candidate02's door found eight P3 items. F8 is named as a limit above; the other seven are left as they are:
- F1: an empty `worker.py.patch` that names no base;
- F4: `error_kind`/`visibility_error` record the last exception's class while the first propagates;
- F5: redundant visibility observations per beat;
- F6: `_land_the_card`'s changed legacy behaviour is described as new;
- F7: exception chaining dropped when the typed accounting observation replaces an ordinary primary;
- F9: `retire` can raise after a successful `execute`;
- F10: undefined import-graph counts in `STATIC.json`.

None conditioned that door's approval. Folding them in would widen a one-finding delta.

## The witness this cure still owes

A cure is witnessed by a test that fails without it. The witness for F2 is behavioural, not structural:
- **The test:** drive `reconcile_fictional_runtime` to its claimant exit with a first control already selected. Then raise a second, asynchronous control at the `with owner.lock:` acquisition, using the trace-based injector that `TEST-DRAFT-PLAN.md` item 8 plans.
- **The assertion:** the first control is the one that propagates, and every observed slot is marked.
- **The requirement:** candidate02's `pipeline.py` must fail it and candidate03's must pass.

It belongs to this lane's qualification test preparation, which does not exist yet. So it is owed, and not claimed here. Until it exists and runs, this cure is a reviewed source change, not a qualified behaviour.

## Status

Candidate03 is disabled and unqualified. It needs an independent review of this delta. It builds on source11's bindings, as candidate02 does; source12 is not adopted. There is no runtime, integration or landing claim.
