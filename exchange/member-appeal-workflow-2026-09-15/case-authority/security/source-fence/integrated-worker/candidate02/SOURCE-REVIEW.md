# Independent source review — integrated worker candidate 02

2026-09-19 · `/root/retention_schedule_review`. T0/off-cliff review of prospective T2 composition. I authored neither this source nor its predecessors. Only this report was written; no target import/execution, SQL, Docker, Git, canonical, private or parked action occurred. The separate runtime-selection maker owns the complete module inventory; this report does not replace it.

**Bounded source approval for finite qualification preparation.** The declared composition is exact, the examined dependency interfaces match, and no new material composition defect was established. This is not full-module execution readiness, passing integrated tests, full-heartbeat qualification, external-backend integration or landing approval. Raw-return and inherited operational limits below remain open.

## Exact composition

| File | Verified SHA-256 |
|---|---|
| `worker.py` | `d52f05d248b04b107b4d611a6916e04828b2168c73ed57823554a17912d79377` |
| `worker.py.patch` | `f96f8f3ac8254413933e7c66d73a242f087043c0cd423b5d01c8005a5162e23d` |
| `SOURCE-BINDINGS.json` | `4f6f417c35176fae580f2527521e88c2b0da8e38bce58b80fe720751bc3a2cce` |
| `README.md` | `d4292d15e4146b2bd983a4362c95e0c8697368233e4995ab043a3c98fb61f019` |
| Dispatch-owner base worker | `add28b920ad9623bdbd39d794a177371a54424cf32bd4d0fedd93b77cf982c65` |
| Integrated candidate01 donor | `2ec86f44b786051e591ab21f4e1181d86357d0805eefabfeeef70655554993af` |

I read the complete patch, README/bindings, carried functions and retained ownership/call interfaces, relevant actual dependency bodies and bounded outcome reviews. Stdlib AST/source/hash/diff instruments independently confirmed all nine input and two output hashes and byte lengths. The base has 30 top-level functions and this candidate 31, with no duplicate names. Exactly `_understand`, `_ratified_claims` and `_route_ratified` are replaced; `_declares_named_human` is added. Those four complete source spans equal candidate01. The other **27 complete function source spans are byte-identical to the dispatch base**.

Every remaining module-level node, including imports, constants, initialization and the main guard, matches the base in AST and source text except the declared SQL constant replacement. `_RATIFICATION_LATEST_SQL` equals the donor exactly; no name reference to its retired predecessor remains. The complete regenerated unified diff equals the saved patch. The existing machine recovery/entry helpers and human owned caller also equal the candidate01 versions; the obsolete second machine draft owner is absent. This verifies preservation of the selected predecessors' behavior in source, not every behavior's correctness.

## Interfaces and retained behavior

| Worker path | Actual selected dependency and source assessment |
|---|---|
| Machine understanding | Donor `_understand` retains the actual walk's successful claims/draft handoff, terminal-human exits, post-completion counters and phase/type-only failure diagnostics. The journey walk and owned pipeline must be selected unchanged; a canonical fallback would not establish this contract. |
| Human ratification | Donor reader/queue still select the latest event before actor classification, defer before payload projection for unknown/unresolved/invalid state, and bind accepted payload access to exact identity under the unchanged X-owning caller. Invalid newest declarations cannot fall back to older human claims. The existing full-stream/close-before-routing and separate queue/owned counts remain. Captured-source, publication and immutability premises still require actual schema qualification; declared human attribution is not authenticated authority. |
| Expiration | `_expire` receives `draft_dsn` from `beat`, checks the legacy entry and opens a fresh connection. `expiration-owner/candidate01/lifecycle.py` (`6d809ff7ae55704abdd3246155a247839b51e54780b02137e60b9ddcb7aa4326`) exposes the exact `due_notice_ids(conn, *, tenant_id, now)` and `expire_due_notice(conn, *, tenant_id, notice_id, now)` signatures. Enumeration has a short typed owner; each ending gets another owner, source entry and current-row recheck with one preserved wall-clock cutoff. Counts follow per-notice commit and final close. A later failure cannot undo earlier commits or turn them into an asserted zero. |
| Stale opening | `beat` passes `write_dsn=draft_dsn` to the exact `sweep_stale` signature in `stale-owner/candidate02/escalation.py` (`04f0096949ea10488fd3c6a75ae8002d87aaa90687a3fe35a8389e35df1cc2ba`). The legacy connection enumerates; a fresh writer owns each opening under source S. Task, event and axis remain atomic per opening; earlier commits survive later failure. This deliberately does not cure candidate-freshness or human-resolution debt. |
| Initial dispatch preparation | `beat` passes `preparation_dsn=draft_dsn`. `_dispatch` invokes actual `_require_preparation_entry` before reclaim/arming and forwards that keyword to `run_send`. `dispatch-owner/candidate01/dispatch.py` (`1c4f4d2031d2aa96b697ba338353be24493013053c47699d7ea2ebc2c8b24d5b`) and `send.py` (`b57a70f6372d69bec63c0bc1ce753cf084ed553494cfdfad488e8057f05c190e`) have those exact interfaces. `dispatch_preparation` yields the fresh typed/X-owning connection; initial recipient work uses it, followed by the final epoch/lease checks, owner commit and close before inherited delivery work. Exact-attempt cleanup is retained. |
| Dispatch continuation/reconciliation | The actual selected modules expose `recover_expired_claims`, `continue_dispatching`, `release_deferred`, `reconcile_dispatch_receipts` and `dispatch_recovery_debt` with all keywords the worker supplies. `release_deferred` does not call the newly DSN-requiring `run_send`; its own retained delivery path is separate. No extra missing-DSN seam was found here. Signature compatibility does not qualify those complete delivery paths. |

The supported `run_forever` passes the same configured DSN used for `_connect` to `beat`'s writer seam. That preserves the intended configuration contract; a nonblank string plus matching tenant is not physical database-identity proof for arbitrary direct callers. Existing direct callers/tests still need deliberate adaptation. No ambient configuration lookup was silently introduced by this composition.

The original beat order is retained: lifecycle before dispatch, chain after dispatch and before ratified routing/stale/page, final liveness last. `_mark_beat` remains a completion timestamp, not a health verdict. The unchanged `_sweep` retains its count-only return and per-task opener contract; the existing restore-reach entry finding does not prescribe wrapping its whole sweep in a new owner. Its ordinary-role runtime coverage is still owed. The chain still calls the selected `fold_staging`; selecting the old canonical publisher would not satisfy the new exact-ratification-origin contract. No fold/proof execution is authorized here.

## Logging disposition and bounded evidence

All three logger functions and five constants match the exact source hashes of the independently audited eight-test logger run. This carries the existing `beat-log/v1` projection: fixed statuses and approved counters, no copied private identifiers, exception prose, nested result values or fallback stringification. `returned` means a function returned, not that delivery succeeded. No logger mechanism was reauthored in this composition.

This corrects candidate01's specific raw-result-to-routine-log sink at source. It deliberately does **not** sanitize raw returned errors. Human/dispatch/organ/last-beat exceptions can still retain details internally. No universal prohibition on such internal returns is inferred from C3-4's logging rule; the selected phase/type owner cure is a separate defense in depth. Actual beat-to-logger tests remain required as designed in `../DIAGNOSTIC-QUALIFICATION.md`. Other modules' logs, uncaught startup/process tracebacks and calendar configuration output remain outside the projector's guarantee. No comprehensive privacy claim follows.

The bound independent outcome reports support eight expiration methods, six stale-opening methods and six dispatch-ownership methods on their named finite sources/fixtures. Their stated limits matter: expiration included extracted `_expire`; dispatch used an extracted send path and structural fixtures; neither is a complete-worker run. The six prior machine journeys used an earlier complete module selection, while the eight logger tests extracted only the actual logger boundary. These are distinct component observations. This candidate has not thereby run, and no aggregation of their counts creates an integrated-platform result.

## Required next qualification and retained limits

The separate runtime selection must bind coherent actual lifecycle, escalation, dispatch/send, compose/artifact, approval-lock, tenancy, source-fence, walk/pipeline, corrected card-proof anchor, retention producer/schema and other imported prerequisites. The old lifecycle lacks the new names; the old dispatch/send modules lack the required recovery/owner interfaces. This review checked the named interfaces without claiming or duplicating the full import inventory. No stubs or canonical fallbacks may silently satisfy them.

After independent selection/instrument review, qualify the selected finite paths with the integrated source: machine regression under the additional schemas; human producer/consumer admission, exact payload binding and queue/stream schedules; the selected owner diagnostic cure; actual handler-to-logger output; and relevant ownership/composition regressions. A full heartbeat needs separate coherent publisher/proof, restore-reach, paging, send/continuation and ordinary-role coverage. The current preparatory source approval does not reopen stopped workflows merely because their functions are present.

Backlog enumeration/fan-out, stream interruption and connection health, fairness/timeouts, all-writer ordering, stale-candidate revalidation, direct-caller adaptation, ambiguous commits, real provider acceptance, rendering/signing and wire-time revocation remain bounded by the predecessor reports. No actual external backend, authenticated operator workflow, qualified model, retention operation, coverage enablement, purge, discharge, recovery-policy ruling, full oracle or landing is established. Founder-reserved decisions remain reserved.

SOURCE REVIEW PASS — EXACT COMPOSITION AND NAMED INTERFACES ONLY; FINITE QUALIFICATION STILL REQUIRED
