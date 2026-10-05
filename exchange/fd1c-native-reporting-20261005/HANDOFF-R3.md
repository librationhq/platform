# FD1c owned drain barrier and JSON status successor

Status: local source correction, independently unaccepted. Evidence tier T2; no activation cliff crossed. Product code was parsed and compiled as source only. No subject imports, SQL, tests, browser, native fixture, frontend build, gates or CI ran.

## Exact source and authority

This additive successor retains commit 416106a2ade1a8987a5ca6474fb76cb1f44ffa02 and its predecessor 6afb6538be230431db50323901ffd265063133c3 unchanged. The original and R2 manifests, handbacks and static records remain byte-identical. The maker brief is exchange/session-prepared-2026-09-25/briefs/CODEX-FD1C-NATIVE-REPORTING-PRODUCT-MAKER-2026-10-05.md, 9461 bytes / dd0d8ec42deb1834074fce7e644b4e348af3be45b8d362298d29a65cfcefdfad.

The independently found pre-helper gap is recorded in exchange/session-prepared-2026-09-25/doors/CODEX-FD1C-R2-PRODUCT-REPAIR-INDEPENDENT-DOOR-2026-10-05.md, 12848 bytes / 8d8d5d9283506df50ef2616128bf81633ab7450e78a0fea11d09ea70d840047d. That door accepts F1/F3 as source repairs and the acquired lease lifetime, while rejecting the earlier complete F2 barrier claim. Root separately confirmed the gap and authorized this finite source successor under the existing plan98/162 and maker brief. Root also confirmed plan37's missing explicit successful JSON status and authorized that correction in this same successor.

## Owned entry and exit

Standalone drain and opportunistic intake enter ordinary_receipt_transaction with drain=True before their database transaction, lookup, claim or intake work. Authority.drain_operation registers under the same condition used by stop/rollback and captures the original generation/profile/serving state. The ExitStack retains participation through the actual owned outer transaction's commit or rollback, including exceptions.

Same-connection nested producers reuse the outer scope. They join once per Authority, so a nested drain or multiple batch rows cannot replace their original generation with a later one. Existing canonical web submit owns the outer scope; its producer joins it before ordinary intake database work. The mapped helper requires this retained participation and a known owned outer exit before checking CLOSED or linking. A stopped/rebound generation cannot be acquired at helper return. bind refuses active participants and pending entry cuts.

A genuinely unbound Authority still admits legacy drainage. NO_WEB_MAPPING returns explicitly without requiring a bound web profile. For an unknown enclosing caller transaction, mapped work refuses; the context does not promote a savepoint or helper return to an outer commit. Legacy no-mapping work in an unknown caller transaction preserves the prior interface and provides no outer-commit or restore-quiescence guarantee. Participation is synchronous and connection-scoped; this source does not qualify transferred tasks, threads, arbitrary callers or an external worker controller.

## Rollback versus restore stop

rollback_and_wait disables new web issuance/admission, temporarily closes drain entry and waits active owned work. It leaves lawful read service available. Concurrent rollback cuts share a counter. Legacy/recovery drain entry reopens only after all cuts finish, no active work remains and no stop has marked this owner closed. Web admission stays disabled. Entry during the temporary cut refuses before database work.

stop_and_wait disables service and web admission and permanently closes drain entry until a qualified bind. A concurrent or later rollback cannot reopen it. bind cannot replace the owner while any cut is pending. All entry, cut, rebind and participant-count decisions serialize under the existing condition. Owners invoke stop/rollback outside their own active operation; no self-quiescence or global worker proof is claimed.

Failures during cursor acquisition, lookup, intake, DELETE, transaction exit or rollback unwind the retained operation scope. Original pre-hook poison/WORLD behavior and the F1 lineage flag remain unchanged. The existing F3 authenticated committed-invalid 409 path remains unchanged.

## JSON disposition

The earned submission JSON response now explicitly returns201 for immutable initial_disposition admitted and202 for queued. Same-attempt retries use that retained initial outcome, including a formerly queued report later drained. The native form redirect remains303. Authentication, validation, admission, receipt recovery and other exception branches are unchanged.

## Actual static checks

Tools 3587cd and4762da authored the bounded changes; a7dea5/b25a97/1e55ef/f7bda4 read source and exact diff. Tool1cb92f confirmed four Python AST/compile checks without execution, unchanged F1 _drain_locked and F3 submit ASTs, unchanged other top-level boundaries, exact two-keyword damper inverse, exact single-expression frontend inverse, six unchanged payloads, byte-identical original/R2 records and empty git diff --check. The current three changed modules and all nine product payload pins are in STATIC-CHECKS-R3.json and MANIFEST-R3.json. The source maker is Codex; session01a0f9b4-cce9-7022-bf82-65f379d45d9d was directly verified from its single session variable.

No new refusal or subject runtime occurred in this correction. Prior actual diagnostics and the superseded F2 source claim remain preserved in R2 history.

## Remaining acceptance

A/root must independently review this frozen source, including pre-helper pause, stop/rebind, CLOSED, concurrent rollback/stop, nesting, failures and owned transaction exit. All13 behavioral families, API/native/browser/AT and SQL lifecycle checks remain UNRUN. Independent witness authoring is separate; no witness or test apparatus was edited.

The migration slot remains unallocated and root-owned. Policy, generation, key, source-clock, cleanup, worker-readiness and lawful-read adapters remain unbound/fail closed. Source lifecycle and metadata cleanup/read-clock compatibility remain unqualified; no physical erasure claim follows from these source changes. Effective permission/binding, required gates, publication and landing remain owed. This is a local source checkpoint, not product acceptance.
