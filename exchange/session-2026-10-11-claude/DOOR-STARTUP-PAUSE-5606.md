# Review 5606 — PARTIAL, founder-directed pause

Independent ordinary STATIC review of frozen 5600 startup/ownership composition. T2 off-cliff. Reviewer made none of the candidate. This is a partial handback, not a complete acceptance or refusal verdict. The founder requested a clean pause for approaching usage limits, conveyed by root at 22:41 UTC. No further review, execution or automatic resumption is armed.

Fresh allocation began 2026-10-18 22:34:53 UTC; original deadline 23:14:53 UTC and handback limit 23:09:53 UTC. This report is handed back early under the pause instruction. All execution holds and 5214r4 NOT_READY remain. No subject source was edited or executed; no target import, compile, tests, SQL, DB, process inspection, provider, network, host change, public act or receipt was performed. Writes are confined to 5606. No child or concurrent sibling review was consulted.

## Supported finding preserved for continuation

**F1 — P1: global app lifespan ownership is not admitted atomically, and an active unconfigured lifespan has no ownership reservation.**

Evidence: candidate/packages/api/src/triage/command_runtime.py, lines 235–266. `api_lifespan` checks `app.state.triage_command_runtime`, resets shared state, opens configured stores, then publishes its owner/service. There is no app-wide lock or distinct opening/active-lifespan ownership token. Every finalizer clears the shared service unconditionally.

Falsifiable interleaving: two lifespan threads both observe no previous owner before either publishes one. Each enters synchronous store opening, whose filesystem/SQLite calls can release the GIL. Both may therefore create owners and publish into the same global app state. When the earlier lifespan exits, its finalizer clears the later lifespan's service and writes its own stopped/closing state while the later owner remains active. Absence of `await` during startup excludes same-loop task interleaving, not multiple lifespan threads. A separate deterministic case also exists: an active unconfigured lifespan publishes runtime None, so a later configured lifespan is not rejected; the earlier unconfigured finalizer can clear the new service. This contradicts the required concurrent-lifespan ownership boundary and makes an active service disappear without its owner shutting down.

The prospective `test_second_global_lifespan_refuses_without_replacing_the_first_owner` begins the second lifespan only after the first has published an owner. It does not exercise simultaneous opening or an active unconfigured lifespan. No runtime reproduction was attempted or claimed.

Concrete cure direction for the maker: claim an app-scoped lifecycle slot atomically before any opening, representing opening and active-unconfigured states as well as an owner. Tie shared-state publication and finalization to the same unique claim. A finalizer must not clear another claim's service. Preserve closing/failure state and the established drain contract. Add deterministic overlap tests with controlled startup barriers, including the unconfigured case. Root owns any source cure and fresh independent review; this report does not authorize edits or execution.

## Unresolved questions; not additional established findings

1. Queued maintenance versus closing: `_OwnedMaintenance.visit` acquires runtime operation ownership before waiting on its serial lock. A waiting visit may acquire that lock after closing begins and then enter the underlying visit without checking state again. The brief says closing rejects queued work, while an already counted operation may be considered admitted work by the implementation. The precise contractual classification and remedy still need a complete analysis. The existing timeout test expires the waiting visit before closing and does not settle that ordering.
2. Partial constructor interruption: `open_configured` catches BaseException but only has an owner to close after `open_existing` returns. Unchanged provider/retained constructors inspected so far catch Exception around partial SQLite construction. A BaseException before owner return may bypass explicit cleanup. The relevance of specific interruption paths and the exact ownership/observability consequence still need completion; no executed failure evidence exists. The prospective composition-failure test injects RuntimeError after an owner has already returned and does not address every partial-construction path.

These are retained investigation leads, not a complete verdict or a request to execute anything while paused.

## Completed inspection

Whole reads: 5606 BRIEF; goal objective; START_HERE and Codex adapter; 5600 REPORT, SETTINGS-PROPOSAL, SOURCE-MANIFEST, complete 910-line SOURCE.patch, complete new runtime, all 442 lines of new tests, complete installation documentation, router, OUTPUT-HASHES, INPUT-PINS and READ-PROVENANCE; complete 5595 provider; complete unchanged 5590 HTTP tests; complete 5587 CALLER-CONTRACT. Maker reports are evidence to examine, not adopted conclusions. Card context was retained from completed 5602 and its exact hash freshly checked; Vision was hash-checked, not newly read in full. Supplied AGENTS instructions remain binding.

Relevant actual joins freshly read: app lines 1–205 (global creation, lifespan/OpenAPI closure, router mounts, middleware, session mount and connection entry); worker connection lines 389–418, complete beat/maintenance boundary lines 1792–1961, and run_forever/signals/main region 2388–end. Other app/worker functions were byte/AST compared to the frozen bases, not given a new exhaustive semantic audit.

5595 commands: lines 1–55; 371–490; 548–1030 (complete relevant service, worker boundary and maintenance); 1569–1665 command lifecycle maintenance. Retained fixture: lines 96–255 constructors/create/open/close/transaction and 519–560 traffic guard. Full retained scan/readiness matching internals and all unrelated commands/restore internals have not received complete fresh semantic review.

Read-only explicit public Git object 7d9185acef112b0da5b3123350f9de6e9428066c supplied actual session authentication/connection/T0 login sections, console connection wrapper, and R259/R265/R276/R312 text. No current remote claim. Targeted actual provisional setting rows PS106/111/114/116/118 were read; remaining unchanged setting rows were not all freshly reread. No provisional setting was registered, allocated or activated.

The preserved STATIC-VERIFICATION.json records 32 passing static checks, input identities, four explicit public-object identities and AST test-method inventories. Checks include 18 producer output identities, six candidates, three bases, four unchanged dependencies, full reconstructed patch identity, nonexecuting Python AST parsing, exact app/router inverse comparison, exact worker main inverse comparison, unchanged worker remainder, and Card/Vision pins. Static identity does not establish semantics, import/driver compatibility, execution, test discovery or acceptance. The 16 new tests, 10 HTTP tests and 119 foundation tests remain UNRUN.

Good mechanisms inspected but not yet granted a complete verdict: synchronous service ownership begins inside the actual executing worker thread; active operation counting prevents early handle close when only the ASGI awaiter is cancelled; drain timeout preserves live handles; the last real operation claims deferred close; explicit close failure has a distinct state. Configuration has explicit fictional paths/material and no discovery/default/genesis/reconcile/restore. Worker composition preserves signer admission, debt-before-optional-maintenance ordering and existing worker organs. These observations do not waive F1 or the remaining review.

## Exact next action after founder CONTINUE

Wait for root's explicit resumed instruction; do not self-resume. Root should preserve this partial packet and the frozen 5600 candidate. Resume the remaining static review under a fresh bounded allocation, complete retained readiness/scan joins and the remaining provisional settings context, resolve the two investigation leads, finish the test-to-contract coverage table and evidence/authority assessment, recheck the frozen identities, then issue a complete independent judgment. Any source cure needs a separately identified candidate and review; do not silently substitute a newer runtime or concurrent 5605 source.

Deliberate missing restore coordinator is an explicit boundary of this increment, not itself a blocker against this bounded startup change. Runtime, separate OS-process owners, true transport/process failures, physical/UI/accessibility and whole-platform acceptance remain unproven. Source syntax and handback hashes cannot move NOT_READY.

## Input identity anchors

BRIEF SHA256: 3a72bafb22d7f8c523ca73bbf48add0f763364021a6821f9a5debc460d50b0ad
5600 REPORT==FINAL SHA256: 5b876bb9416506f7efdbf14a34a3237f1df981d5ae8d648bc96b66bf34b0ab02
SOURCE-MANIFEST SHA256: 634d79a48dd0081de1ea4f9c1176fadcb4bb8bd92844c58962c5bb05b0209ea7
SOURCE.patch SHA256: dd19c2568a32941a38b02c9607230bee36a1a1c1ad651cd390b80f7d53f0f15f
command_runtime.py SHA256: 9d54dba5cc5ae8519701acf1014b336c36421f58d3c91d2d1b774dd4b35d5c41
test_command_runtime.py SHA256: feb8804c7774d64bdbb5773d475874d56ed7e2970d3c01df31ced78b17996d72

Additional exact identities and method inventories are preserved in STATIC-VERIFICATION.json. These were verified before the pause; this report does not assert a new post-pause rehash of the candidate.

STOP — founder pause. No next firing armed.

Handback written UTC: 2026-10-18T22:42:14.496632+00:00
