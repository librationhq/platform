# Independent candidate02 source and fixture review

**Verdict: APPROVE this exact standalone source and disabled two-test preparation for separately reviewed finite qualification.** No remaining concrete source or fixture defect was identified in this delta. This is not execution permission, a runtime pass, a landing approval, or approval of worker integration. The candidate01 scheduling and shutdown refusals remain in force.

T0, off-cliff, report-only. I authored none of the reviewed source or tests. Inspection used file reads, SHA-256 checks and stdlib AST parsing only; no target import, SQL, test, provider, instrument or container execution, Git action, canon change or parked-package access occurred.

## Exact reviewed inputs

| Artifact | SHA-256 |
| --- | --- |
| `BINDINGS.json` | `abee893e405d306ab808f1b16825b0b48e1c0f4ca732dae67a70ab5023987aa1` |
| `evidence.py` | `87e446f384c23f99d06e88e3fb052ec3b3299ac1914ac9a231414a95ddfd3281` |
| `publication_recovery.py` | `766ec7317c318fb9c9f84288ec2366bb3534a311beae94f1fe022dc4046d3bfe` |
| `source.patch` | `ff1fd485e4d380452ea929a006ea49bcfab449a2e526ddac9d01b0cab75077d5` |
| `../tests-v2/test_fairness_draft_v2.py` | `aa8929d22f3299835cda3d00045fd560323f17338cd1025779028b279190df62` |
| `../tests-v2/test_fairness_draft_v2.patch` | `573c3b5fabfb11101403c3e2eaf8c8546135bd869f83b2289956e9153188a38c` |

I rehashed all 266 reference occurrences covering 261 paths and checked declared byte lengths; all matched. All 85 proposed Python modules parse, including 11 empty packages. The proposed SQL count is 164. The source patch reproduces the successor changes. Existing source08 worker04 and pipeline07 are selected unchanged; candidate01's refused integration files occur only as refused ancestry. The baseline unit-module aliases are unchanged except the evidence successor, with recovery and the disabled fairness fixture added. `METHODS` is empty, the two proposed IDs are explicit, and `load_tests` refuses. This packet contains no selected or enabled test run.

## Fairness cure

The new scoped upper query uses the existing actual tenant admission and fictional-scope assertion, the same observation/attempt join and publication anti-join as page discovery, and descending order on the complete `(recorded_at, observation_id)` key with `LIMIT 1`. The page query applies strict `after < key` and inclusive `key <= upper`, retains the ascending complete-key order and bounded limit, and validates both cursor types. No record, permission cache, authority, source lock mode or publication identity is added.

The recovery state retains that upper key until its finite cycle ends. A higher arrival cannot extend the cycle. A fully visited short page or final upper key resets both scheduling keys; an empty bounded continuation can start one fresh cycle within the same budget. A control after the last visited key is covered by the next call's `after >= upper` reset, after exact retained-connection cleanup. Refusals and uncertain writes advance only an actually attempted first owner, remain durable debt, and are revisited after wrapping. Unvisited tails do not advance the cursor. The existing five-second deadline, 32-visit limit, at-most-two page scans, exact-ID retry, owned connection custody and first-control behavior remain. `_owned`, `_visit`, `_close_owned`, `_kind` and `_refused` are AST-identical to candidate01.

This resolves candidate01 F1 for continuing higher-key arrivals. It is not a universal fairness guarantee under arbitrarily many backdated/in-range insertions or unbounded clock regression. A new state may start over safely because the cursor is scheduling state and publication is idempotent durable evidence. No empty/short scan claims permanent absence of debt.

## Two meaningful, disabled witnesses

The continuous-tail fixture produces four genuine observations through the original six-second prefix/final path. It explicitly resets mutable fictional health only between population calls. Its selected-ID SQL fault must yield the actual `PIQ01` refusal and exact primary message. A real wait after each first `_visit` consumes the existing sweep budget; it does not replace a clock or return value. After the first refusal, the second bounded cycle continuation must stop at its original upper despite a newly produced higher observation. After another higher arrival, the next cycle must revisit the old refusal first. Candidate01's unbounded continuation would retain the intervening tail and visit it before the old refusal. This is a finite, falsifiable replenishment discriminator, not an infinite-stream or performance result. Full terminal, meter, health, card and run images must remain unchanged by each sweep.

The original-owner fixture raises a named trace exception at entry to the actual `record_fictional_observation`, before its body. It retains the actual observation object and UUID. The unchanged coordinator must return `DispatchUncertain` with a committed terminal and unconfirmed late evidence; SQL must establish no observation row, one terminal settlement and one meter. The original real peer is still closed by its context manager. This is an expressly induced persistence failure, not a fabricated receipt or SQL response.

A later ordinary fixture transaction stores that same object and remains uncommitted. The real sweep runs on its own thread and connection. Its callback reads only native connection metadata; the ordinary parent queries `pg_blocking_pids` and must identify the held original owner and a Lock wait, with no upper/cursor advancement. Only after the actual owner commits may the sweep capture and publish that original row. Thread cleanup is registered before start, and failing assertions unwind the held transaction before cleanup joins. The historical dispatch receipt correctly remains unconfirmed afterward; the test separately reads durable publication and pending fold receipt.

The selected `record_fictional_observation` and upper/page readers all call the same actual admission entry. The selected fixture's `held` context uses the real tenant transaction. Accordingly, the discarded **held lower-writer schedule** cannot be passed by a higher same-tenant insert/scan under these locks. The replacement correctly tests that serialization rather than weakening it. This does not purport to execute every possible below-cursor arrival schedule.

The inherited profile guard remains installed. The new fault and diagnostic traces are narrowly framed and restored; scheduling callbacks record in-memory evidence, inspect native metadata or wait against the existing deadline. They do not call product functions or SQL from suppressed callbacks. A future instrument must still check guard/trace identity, actual thread and connection ownership, origin/hash drift, peer cleanup and exact two-method collection through cleanup; this source review does not supply that instrument evidence.

## Limits and required next evidence

The two fixtures remain unexecuted. Their proposed 480/600-second outer bounds include roughly 45 seconds of deliberate observation/hold time, plus setup, SQL and cleanup; expiry is failure or incomplete evidence. Candidate01's eight broader recovery fixtures remain separate, unexecuted obligations rather than being replaced by these two fairness cases. Actual role/scope refusal, unknown-commit reconciliation, retained-close/control behavior and broader recovery qualification cannot be inferred solely from this review.

The original F2/F3 integration refusals are unchanged: an upfront five-second publication sweep can delay intake visibility outside the pipeline clock, and the candidate01 worker shutdown does not own and report publication-state connection cleanup. Source08 worker/pipeline selection deliberately excludes that integration. Neither this finite-cycle cure nor a standalone test pass would establish arrival-to-visible performance, restart scheduling, shutdown custody, a responsible-human consumer, delivery or platform completion.

**Standalone source/test preparation approved; worker integration remains REFUSED.**
