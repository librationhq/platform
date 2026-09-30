*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 6 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# DOOR4651 — PR-36 direct tenant guard

**SAFE, bounded to `ae19132e9342c684167a677b56b9b5387204d11e` → `67b51cf5596c5657f6e7477e726bc81b3ab319ab`.** Independent nonbuilder review of one product file, two added lines, zero removed lines. The unchanged derived sweep independently fails on the base and passes on the final source. Both unchanged full modules pass17 tests. Ordinary before/after context measurements preserve32 complete results and deliberately change8 double-invalid error-priority results in the40-case matrix described below. No new test, exemption, grant or product authority was added. This is not a combined oracle, landing, word ratification or capability admission verdict.

Reviewer: GPT-6 Astra high, worker4651, no agents spawned. T2 near tenant/privacy boundary. I made neither the reader nor this correction. W2 was selected only after release; a new `codex/preflight-tenant-guard-door-4651` branch began at exact baselineae19132e. After independent baseline observations, that new branch fast-forwarded to the maker's released exact67b51cf. No old branch/history was rewritten and no product source was edited. Final tracked/untracked status is empty. W2 was explicitly released to the parent before this report was written. Own runtime processes completed; exact owned container and all four captured database volumes were measured absent. No further checkout action followed release.

## Record and source inspected

Read complete door brief, maker brief, root PR-36's five fields, root r4 oracle aggregate log, and the whole final maker report including its complete runner, original baseline/final output and exact commit message. Maker report:56,015bytes, SHA256 `58ff100ee352ed772c94e6c2ee1b83d3bb47eeee59720ba69fa5387d23351457`,444 lines. Read Card, START_HERE, Codex adapter, THE_HANDOFF §8 and task-relevant existing source/lifecycle. Existing task restrictions continued: no session status, vault, .env, sheets, forbidden dossier/answer, held verifier, rejected helper, sealed edits, external Git/gh, real transport, source sabotage, ledger/E*/register or admission changes. Authorized all-five itself reads its own exemptions; I did not directly open its prohibited-data source.

Pins independently pasted:
```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
```

The complete correction is:
```diff
+from packages.spine.tenancy import assert_session_tenant
```
and, inside the first cursor immediately after `SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY`:
```diff
+            assert_session_tenant(cur, tenant_id)
```
Only `packages/spine/console/disposition_read.py` differs across the exact range. Removing precisely these two unique added byte strings restores the whole base file. Baseline reader SHA256 `dd17d4d0fca88e14008e666c2d7df6cd53caa246c488c781cf19ef68d4ec77af`; final `820e0008b0b4c46d830f31a763ea21818929369d2c11083f138eb6fb4e13b956`. Thus every other product/test/guard/map/web/schema/permission byte is unchanged, and all old reader SQL, models, projection branches and exception behavior remain except the deliberately earlier guard. This is not a claim that the executed SQL count is unchanged: an ordinary successful read gains one canonical context query.

Commit author and committer both explicitly Codex<[an address-shaped token the person-data guard refuses, redacted]>. Landing-Basis declares unattended PR-36/ruling100 and independent review pending. The commit openly describes the changed double-invalid priority. Full map regeneration remains byte-equal; no map source change was needed.

## Why this is a real guard, and what it cures

The root r4 oracle was RED on the existing structural rule: this new set-computing reader lacked the canonical local assertion. It already delegated through read_holds, which asserts tenant context before tenant-row reads. **Neither that oracle failure nor this correction is evidence of a newly observed tenant leak.** The structural scanner cannot follow delegation; the proposed product correction makes the reader's own boundary explicit without weakening the scanner or adding an exemption.

I read the unchanged canonical `assert_session_tenant` implementation, read_holds canonical UUID/context flow, full preflight tests and relevant complete tenancy sweep/lifecycle. The added import resolves to the existing canonical helper, and the added call is executable in the first real cursor, not a comment/docstring or a disconnected helper. The call occurs only after transaction mode selection, so its SELECT does not make the subsequent SET TRANSACTION invalid. The enclosing transaction remains repeatable-read/read-only. It adds no lock or write and preserves the nested assertions.

Route authorization and tenant predicates remain byte-identical: the GET still requires the witnessed operator, accepts UUID-typed card input, gets its configured tenant/connection and maps the existing card LookupError to flat404. This function still canonicalizes its successful card identity through read_holds, includes explicit tenant/card query predicates and exposes unavailable/not-evaluated capabilities. It does not become a terminal readiness verdict, operator grant or transport receipt. The existing full preflight suite independently exercises actual route login/read/refusal, historical notice/discharge/work-order/last-inch facts and before/after complete relevant tenant-row snapshots.

The canonical helper refuses missing/unreadable/mismatched context, including for a bypassing owner. Actual ordinary runtime below demonstrates that the new direct call runs early: with malformed card plus invalid context, the canonical context ValueError now wins before read_holds can raise its malformed-card LookupError. This is a deliberate boundary ordering change, not identical behavior under every input. An HTTP malformed path is validated before this Python reader by the unchanged typed route; these direct-call measurements do not establish an exhaustive HTTP error-order equivalence.

The first guard remains within the one repeatable snapshot and the same read-only scope. Query failures do not turn into empty facts; the unreadable-context cases return ValueError and unwind to IDLE. The new direct assertion is one extra SELECT on successful valid-context reads, not a performance benchmark or a new consistency lock. Maker's own traces show2→3 canonical SELECTs for its valid fixture; those are maker evidence, while my independent evidence is source binding, structural red/green and real before/after outcomes. No optional concurrency/commit/read control was added because the existing transaction logic is unchanged and no actual timing concern emerged from this two-line correction.

## Independent red, unchanged suites and ordinary cases

On exact baselineae19132e, ran the original `TenancyGuard.test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD` body using its actual TestCase.run and TestResult. The body is source-only and uses no class DB fixture, so its unused setUpClass DB acquisition was not run for this focused baseline. No assertion/body/source was altered. Result: one test, one expected failure, zero errors; only disposition_read is named; runner exit1. Full raw traceback below. This is a red result, not a baseline green gate.

Before selecting final source, a separate own fictional DB ran40 ordinary reader invocations. On final exact67b51cf, the complete unchanged test_tenancy_guard and test_disposition_preflight suites run with their real setup/teardown: **17 tests in32.355s, OK**, comprising11 tenancy and6 preflight tests. No tests selected out, altered, skipped or duplicated to claim coverage. Their own existing in-memory structural teeth remain as written; I added no source mutation/fault harness. A separate fresh final DB then ran the same40 ordinary invocations.

The matrix is **two actual roles × five contexts × four card forms =40 per source,80 total**. Actual role facts were queried for each connection: postgres superuser/bypassing and existing SET ROLE spine_app NOSUPERUSER/NOBYPASSRLS. Contexts: matching, entirely unset on a fresh connection, empty string, different valid tenant UUID, and malformed tenant string. Card forms: fixed existing UUID, its uppercase spelling with alphabetic digits, a different valid-but-missing UUID, and malformed text. No new grant, role or configuration is added by these supplemental cases.

| Measurement | Independent result |
|---|---|
| Matching context + existing/case-variant card | Four successes per tree (two roles × two spellings), complete model output equal baseline/final and canonical lowercase card identity |
| Matching context + missing UUID | LookupError in both trees/roles, identical full result/message |
| Matching context + malformed card | LookupError in both trees/roles, identical full result/message |
| Invalid context + syntactically valid/case-variant/missing card | Canonical ValueError in both trees/roles, identical complete messages |
| Invalid context + malformed card | Eight cases (two roles × four invalid-context forms) change LookupError→canonical ValueError |
| All remaining outcomes |32 complete JSON result records byte-equivalent by parsed equality, including all four successful projections and refusal messages |
| Transaction aftermath | All80 connections report IDLE after each read/refusal |

This extends the maker's12-case ordinary matrix with independently unset and malformed GUCs, uppercase UUID and valid absent UUID. It establishes these cases, not every possible role/schema/query failure. Existing full preflight assertions remain the broader domain-history and no-write evidence; my extra empty-card fixture is not presented as a replacement for them. There is no new promise to a member or newly measured RLS leak.

Map/check_landing/diff-check all exit0 at67b51cf. All-five names one commit/one path/two added lines, sealed/never-open clear, fix_plan/HANDOFF_LOG untouched. Full web and full repository oracle were not repeated in this lane. The root still owns the combined integration and its unchanged whole oracle; this bounded SAFE cannot turn prior r4 RED into green by assertion.

## Resource closure and every error

Only SPINE_TEST_WORKER4651 was used: container `spine-intake-test-pg-4651`, port10152. Exact absence was checked before acquiring ownership. The runner registers its try/finally cleanup before start and marks ownership before acquisition so partial start also cleans up. A transparent db_util.start_db wrapper invokes the real function and records the actual container's mounts; it does not stub DB behavior, product calls or test assertions. Existing fixture lifetimes remain unchanged. Baseline has one DB lifetime; final has three sequential lifetimes (each full module's DB class and the separate ordinary contexts). No other container or worker was inspected/removed. No daemon-wide/prune operation occurred.

The old tenancy module creates/revokes a probe_engine_role and grants within its own isolated DB as part of unchanged tests; migration startup creates its declared schema/roles. Those existing test operations are not new product/schema/grant changes. Supplemental checks only select the existing spine_app role.

Four exact owned volumes, all measured absent after cleanup:
```text
29e517a54dff647ebba914bdcaf0e0b2a46c3b6ab5bc44a4b42094f7baf715a5
c02e3b78a9d626828ff0533c9d7bff89f3d2ab1bea05a19990cb346cf82d315f
7d7183ba37785f4ca188877e1468c742e9dcfd1827f689ff030d21021d74363b
f219d51d7fea9f48c415e2a4742d07a54ec348ace677125e3f62225e681b79f2
```

**Reviewer-harness error, preserved:** all40 baseline assertions completed and baseline-contexts.json was saved, then my absence recognizer expected capitalized “No such volume.” Docker returned lowercase “no such volume” after successful removal. This made the baseline collection process exit1 in cleanup. It is not a reader/test failure and must not be hidden as a clean runner exit. Its full original traceback is retained below. The subsequent exact-name inspect independently confirmed that container and captured volume absent. I saved the original harness and changed only that case-sensitive recognizer to lowercase comparison in the scratch harness, then ran final checks. No baseline runtime retry or source repair was used to erase the error. Because this assertion interrupted the baseline script before saving its resource-events JSON, the baseline complete Docker inspection history is not available; the captured volume's identity survives in the original failure and final exact absence confirmations are saved. Final collection exits0 and saves its full resource events.

Unchanged test output includes the installed TestClient/httpx deprecation warning and the fictional process's ephemeral signing-key notice. No install or dependency change was made. Earlier broad read outputs were recovered via smaller reads; the whole final maker report was read directly in four sequential complete spans. No automatic approval rejection occurred. The expected baseline structural failure and my cleanup-recognizer failure are the only nonzero execution results besides successful absence checks (Docker inspect exit1 means absent). Final tests/checks and ordinary cases all pass. Both runtime processes finished; no reviewer resource is still running.

## Evidence and limits

Whole original stdout/stderr logs are appended below. Artifact directory: `scratchpad/doors/preflight-tenant-guard-DOOR-4651-artifacts`. Scratch runners `/private/tmp/preflight_tenant4651-original.py` and `/private/tmp/preflight_tenant4651.py` are preserved and copied into the artifact directory. It also contains exact source preservation, result comparison, final resource logs and baseline closure confirmation. No claim is made about Linux, a production provider, production deployment, general adversarial security, readiness, word ratification or all source paths. Original watcher/PR-30/r4 histories remain unchanged.

## Complete independent outputs

### baseline unchanged structural red

```text
Independent unchanged derived sweep; TestCase.run only, no class DB setup
tests 1 failures 1 errors 0
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_tenancy_guard.py", line 592, in test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD
    self.assertEqual(
    ~~~~~~~~~~~~~~~~^
        [], offenders,
        ^^^^^^^^^^^^^^
    ...<6 lines>...
        "handed and looks full and valid, which is worse. Call the "
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        "guard, or add an EXEMPT entry with the reason it is safe")
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: [] != ['packages/spine/console/disposition_read.py']

Second list contains 1 additional elements.
First extra element 0:
'packages/spine/console/disposition_read.py'

- []
+ ['packages/spine/console/disposition_read.py'] : ['packages/spine/console/disposition_read.py'] compute a set from a tenant-scoped table without asserting the session can see that tenant. ~~'with the GUC unset RLS returns EMPTY and the caller reads it as nothing to do'~~ — RETIRED 2026-08-24 (this arc's re-door, F-2): that is the case only WHERE RLS BINDS. Where it does not, the read succeeds against whatever tenant it was handed and looks full and valid, which is worse. Call the guard, or add an EXEMPT entry with the reason it is safe


```

### baseline contexts and cleanup-recognizer failure

```text
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "valid", "card_shape": "valid", "outcome": "OK", "data": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "base": "active", "applicable": true, "holds": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "overlay": "none", "live_overlays": ["contact_attempted", "engaged"], "unserved": [], "in_flight": [], "open_tasks": [], "correction_holds": [], "rest_holds": []}, "audiences": [], "work_orders": [], "last_inch": [], "capabilities": {"finalizer": "unavailable", "reporter_return": "unavailable", "appeal": "unavailable", "acceptance_transfer": "unavailable", "late_proof": "not_evaluated", "same_human_evaluation": "not_evaluated"}}, "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "valid", "card_shape": "upper", "outcome": "OK", "data": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "base": "active", "applicable": true, "holds": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "overlay": "none", "live_overlays": ["contact_attempted", "engaged"], "unserved": [], "in_flight": [], "open_tasks": [], "correction_holds": [], "rest_holds": []}, "audiences": [], "work_orders": [], "last_inch": [], "capabilities": {"finalizer": "unavailable", "reporter_return": "unavailable", "appeal": "unavailable", "acceptance_transfer": "unavailable", "late_proof": "not_evaluated", "same_human_evaluation": "not_evaluated"}}, "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "valid", "card_shape": "missing", "outcome": "LookupError", "message": "abcdef02-1234-4567-8901-abcdef012345", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "valid", "card_shape": "malformed", "outcome": "LookupError", "message": "fictional-not-uuid", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "unset", "card_shape": "valid", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "unset", "card_shape": "upper", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "unset", "card_shape": "missing", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "unset", "card_shape": "malformed", "outcome": "LookupError", "message": "fictional-not-uuid", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "empty", "card_shape": "valid", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "empty", "card_shape": "upper", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "empty", "card_shape": "missing", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "empty", "card_shape": "malformed", "outcome": "LookupError", "message": "fictional-not-uuid", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "mismatch", "card_shape": "valid", "outcome": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "mismatch", "card_shape": "upper", "outcome": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "mismatch", "card_shape": "missing", "outcome": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "mismatch", "card_shape": "malformed", "outcome": "LookupError", "message": "fictional-not-uuid", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "malformed", "card_shape": "valid", "outcome": "ValueError", "message": "this session's `app.tenant_id` is not a readable tenant id (InvalidTextRepresentation): where row-level security binds, every tenant-scoped read fails or returns EMPTY and a set-computing caller reads empty as 'nothing to do'. Where it does not bind there is no zero: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking. The `console.*` definer views read this same GUC in their own body, so under this same unreadable value they fail outright, from any role", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "malformed", "card_shape": "upper", "outcome": "ValueError", "message": "this session's `app.tenant_id` is not a readable tenant id (InvalidTextRepresentation): where row-level security binds, every tenant-scoped read fails or returns EMPTY and a set-computing caller reads empty as 'nothing to do'. Where it does not bind there is no zero: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking. The `console.*` definer views read this same GUC in their own body, so under this same unreadable value they fail outright, from any role", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "malformed", "card_shape": "missing", "outcome": "ValueError", "message": "this session's `app.tenant_id` is not a readable tenant id (InvalidTextRepresentation): where row-level security binds, every tenant-scoped read fails or returns EMPTY and a set-computing caller reads empty as 'nothing to do'. Where it does not bind there is no zero: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking. The `console.*` definer views read this same GUC in their own body, so under this same unreadable value they fail outright, from any role", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "malformed", "card_shape": "malformed", "outcome": "LookupError", "message": "fictional-not-uuid", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "valid", "card_shape": "valid", "outcome": "OK", "data": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "base": "active", "applicable": true, "holds": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "overlay": "none", "live_overlays": ["contact_attempted", "engaged"], "unserved": [], "in_flight": [], "open_tasks": [], "correction_holds": [], "rest_holds": []}, "audiences": [], "work_orders": [], "last_inch": [], "capabilities": {"finalizer": "unavailable", "reporter_return": "unavailable", "appeal": "unavailable", "acceptance_transfer": "unavailable", "late_proof": "not_evaluated", "same_human_evaluation": "not_evaluated"}}, "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "valid", "card_shape": "upper", "outcome": "OK", "data": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "base": "active", "applicable": true, "holds": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "overlay": "none", "live_overlays": ["contact_attempted", "engaged"], "unserved": [], "in_flight": [], "open_tasks": [], "correction_holds": [], "rest_holds": []}, "audiences": [], "work_orders": [], "last_inch": [], "capabilities": {"finalizer": "unavailable", "reporter_return": "unavailable", "appeal": "unavailable", "acceptance_transfer": "unavailable", "late_proof": "not_evaluated", "same_human_evaluation": "not_evaluated"}}, "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "valid", "card_shape": "missing", "outcome": "LookupError", "message": "abcdef02-1234-4567-8901-abcdef012345", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "valid", "card_shape": "malformed", "outcome": "LookupError", "message": "fictional-not-uuid", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "unset", "card_shape": "valid", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "unset", "card_shape": "upper", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "unset", "card_shape": "missing", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "unset", "card_shape": "malformed", "outcome": "LookupError", "message": "fictional-not-uuid", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "empty", "card_shape": "valid", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "empty", "card_shape": "upper", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "empty", "card_shape": "missing", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "empty", "card_shape": "malformed", "outcome": "LookupError", "message": "fictional-not-uuid", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "mismatch", "card_shape": "valid", "outcome": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "mismatch", "card_shape": "upper", "outcome": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "mismatch", "card_shape": "missing", "outcome": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "mismatch", "card_shape": "malformed", "outcome": "LookupError", "message": "fictional-not-uuid", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "malformed", "card_shape": "valid", "outcome": "ValueError", "message": "this session's `app.tenant_id` is not a readable tenant id (InvalidTextRepresentation): where row-level security binds, every tenant-scoped read fails or returns EMPTY and a set-computing caller reads empty as 'nothing to do'. Where it does not bind there is no zero: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking. The `console.*` definer views read this same GUC in their own body, so under this same unreadable value they fail outright, from any role", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "malformed", "card_shape": "upper", "outcome": "ValueError", "message": "this session's `app.tenant_id` is not a readable tenant id (InvalidTextRepresentation): where row-level security binds, every tenant-scoped read fails or returns EMPTY and a set-computing caller reads empty as 'nothing to do'. Where it does not bind there is no zero: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking. The `console.*` definer views read this same GUC in their own body, so under this same unreadable value they fail outright, from any role", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "malformed", "card_shape": "missing", "outcome": "ValueError", "message": "this session's `app.tenant_id` is not a readable tenant id (InvalidTextRepresentation): where row-level security binds, every tenant-scoped read fails or returns EMPTY and a set-computing caller reads empty as 'nothing to do'. Where it does not bind there is no zero: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking. The `console.*` definer views read this same GUC in their own body, so under this same unreadable value they fail outright, from any role", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "malformed", "card_shape": "malformed", "outcome": "LookupError", "message": "fictional-not-uuid", "transaction_status": "IDLE"}
CONTEXTS 40 PASS
Traceback (most recent call last):
  File "/private/tmp/preflight_tenant4651.py", line 75, in <module>
    assert absent.returncode!=0 and 'No such volume' in absent.stderr,absent.stdout+absent.stderr
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: []
Error response from daemon: get 29e517a54dff647ebba914bdcaf0e0b2a46c3b6ab5bc44a4b42094f7baf715a5: no such volume


```

### final unchanged suites and contexts

```text
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_a_param_form_tenant_filter_is_a_subject_the_prose_match_MISSED (packages.spine.tests.test_tenancy_guard.CensusDetectionTest.test_a_param_form_tenant_filter_is_a_subject_the_prose_match_MISSED)
A real reader whose query filters `tenant_id = %(t)s` never ... ok
test_the_literal_in_a_DOCSTRING_ALONE_is_NOT_a_subject (packages.spine.tests.test_tenancy_guard.CensusDetectionTest.test_the_literal_in_a_DOCSTRING_ALONE_is_NOT_a_subject)
A reword of prose must not change the verdict. When the only ... ok
test_AN_UNSET_CONTEXT_REFUSES_AND_A_MATCHING_ONE_PASSES (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_AN_UNSET_CONTEXT_REFUSES_AND_A_MATCHING_ONE_PASSES) ... ok
test_A_NON_CANONICAL_UUID_IS_THE_SAME_TENANT (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_A_NON_CANONICAL_UUID_IS_THE_SAME_TENANT)
A door passed an UPPER-CASE uuid and got a SPURIOUS refusal ... ok
test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD)
**DERIVED OVER THE PACKAGE, NOT OVER A LIST I MAINTAIN.** ... ok
test_NO_MODULE_KEEPS_A_PRIVATE_COPY_OF_THE_LAW (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_NO_MODULE_KEEPS_A_PRIVATE_COPY_OF_THE_LAW)
`triage/order.py` read the GUC itself and compared it by hand. ... ok
test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED)
**TOOTH TWO — the D-122 class, bounded at last.** The census ... ok
test_THE_HOLE_IS_REAL_FOR_A_ROLE_THAT_IS_NOT_A_SUPERUSER (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_THE_HOLE_IS_REAL_FOR_A_ROLE_THAT_IS_NOT_A_SUPERUSER)
**The measurement this suite structurally cannot make from ... ok
test_THE_REFUSAL_TELLS_A_BYPASSING_CONNECTION_THE_OPPOSITE (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_THE_REFUSAL_TELLS_A_BYPASSING_CONNECTION_THE_OPPOSITE)
**A file-header hedge does not travel. The log line does.** ... ok
test_THE_SEAL_REJECTS_THE_NEGATION_A_SUBSTRING_CHECK_ACCEPTS (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_THE_SEAL_REJECTS_THE_NEGATION_A_SUBSTRING_CHECK_ACCEPTS)
**A door's own breaking message, kept as the standard.** ... ok
test_TOOTH_TWO_actually_BITES (packages.spine.tests.test_tenancy_guard.TenancyGuard.test_TOOTH_TWO_actually_BITES)
A detector trusted without a red witness is a rubber stamp ... ok
test_disposed_drafts_leave_the_audience_owed (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_disposed_drafts_leave_the_audience_owed) ... SPINE_SESSION_SECRET is unset — signing operator sessions with an EPHEMERAL per-process key. Sessions will not survive a restart, and this is NOT for production; set SPINE_SESSION_SECRET at deploy.
ok
test_empty_and_nonactive_are_not_readiness_and_refusals_stay_flat (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_empty_and_nonactive_are_not_readiness_and_refusals_stay_flat) ... ok
test_last_inch_claim_is_not_a_receipt_and_read_writes_nothing (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_last_inch_claim_is_not_a_receipt_and_read_writes_nothing) ... ok
test_named_discharge_and_all_work_order_generations (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_named_discharge_and_all_work_order_generations) ... ok
test_reporter_read_keeps_its_existing_triage_only_scope (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_reporter_read_keeps_its_existing_triage_only_scope) ... ok
test_served_history_still_needs_a_final_update (packages.spine.tests.test_disposition_preflight.DispositionPreflight.test_served_history_still_needs_a_final_update) ... ok

----------------------------------------------------------------------
Ran 17 tests in 32.355s

OK
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "valid", "card_shape": "valid", "outcome": "OK", "data": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "base": "active", "applicable": true, "holds": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "overlay": "none", "live_overlays": ["contact_attempted", "engaged"], "unserved": [], "in_flight": [], "open_tasks": [], "correction_holds": [], "rest_holds": []}, "audiences": [], "work_orders": [], "last_inch": [], "capabilities": {"finalizer": "unavailable", "reporter_return": "unavailable", "appeal": "unavailable", "acceptance_transfer": "unavailable", "late_proof": "not_evaluated", "same_human_evaluation": "not_evaluated"}}, "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "valid", "card_shape": "upper", "outcome": "OK", "data": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "base": "active", "applicable": true, "holds": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "overlay": "none", "live_overlays": ["contact_attempted", "engaged"], "unserved": [], "in_flight": [], "open_tasks": [], "correction_holds": [], "rest_holds": []}, "audiences": [], "work_orders": [], "last_inch": [], "capabilities": {"finalizer": "unavailable", "reporter_return": "unavailable", "appeal": "unavailable", "acceptance_transfer": "unavailable", "late_proof": "not_evaluated", "same_human_evaluation": "not_evaluated"}}, "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "valid", "card_shape": "missing", "outcome": "LookupError", "message": "abcdef02-1234-4567-8901-abcdef012345", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "valid", "card_shape": "malformed", "outcome": "LookupError", "message": "fictional-not-uuid", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "unset", "card_shape": "valid", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "unset", "card_shape": "upper", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "unset", "card_shape": "missing", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "unset", "card_shape": "malformed", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "empty", "card_shape": "valid", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "empty", "card_shape": "upper", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "empty", "card_shape": "missing", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "empty", "card_shape": "malformed", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "mismatch", "card_shape": "valid", "outcome": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "mismatch", "card_shape": "upper", "outcome": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "mismatch", "card_shape": "missing", "outcome": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "mismatch", "card_shape": "malformed", "outcome": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "malformed", "card_shape": "valid", "outcome": "ValueError", "message": "this session's `app.tenant_id` is not a readable tenant id (InvalidTextRepresentation): where row-level security binds, every tenant-scoped read fails or returns EMPTY and a set-computing caller reads empty as 'nothing to do'. Where it does not bind there is no zero: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking. The `console.*` definer views read this same GUC in their own body, so under this same unreadable value they fail outright, from any role", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "malformed", "card_shape": "upper", "outcome": "ValueError", "message": "this session's `app.tenant_id` is not a readable tenant id (InvalidTextRepresentation): where row-level security binds, every tenant-scoped read fails or returns EMPTY and a set-computing caller reads empty as 'nothing to do'. Where it does not bind there is no zero: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking. The `console.*` definer views read this same GUC in their own body, so under this same unreadable value they fail outright, from any role", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "malformed", "card_shape": "missing", "outcome": "ValueError", "message": "this session's `app.tenant_id` is not a readable tenant id (InvalidTextRepresentation): where row-level security binds, every tenant-scoped read fails or returns EMPTY and a set-computing caller reads empty as 'nothing to do'. Where it does not bind there is no zero: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking. The `console.*` definer views read this same GUC in their own body, so under this same unreadable value they fail outright, from any role", "transaction_status": "IDLE"}
{"role": "postgres", "role_actual": ["postgres", true, true], "context": "malformed", "card_shape": "malformed", "outcome": "ValueError", "message": "this session's `app.tenant_id` is not a readable tenant id (InvalidTextRepresentation): where row-level security binds, every tenant-scoped read fails or returns EMPTY and a set-computing caller reads empty as 'nothing to do'. Where it does not bind there is no zero: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking. The `console.*` definer views read this same GUC in their own body, so under this same unreadable value they fail outright, from any role", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "valid", "card_shape": "valid", "outcome": "OK", "data": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "base": "active", "applicable": true, "holds": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "overlay": "none", "live_overlays": ["contact_attempted", "engaged"], "unserved": [], "in_flight": [], "open_tasks": [], "correction_holds": [], "rest_holds": []}, "audiences": [], "work_orders": [], "last_inch": [], "capabilities": {"finalizer": "unavailable", "reporter_return": "unavailable", "appeal": "unavailable", "acceptance_transfer": "unavailable", "late_proof": "not_evaluated", "same_human_evaluation": "not_evaluated"}}, "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "valid", "card_shape": "upper", "outcome": "OK", "data": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "base": "active", "applicable": true, "holds": {"card_id": "abcdef01-1234-4567-8901-abcdef012345", "overlay": "none", "live_overlays": ["contact_attempted", "engaged"], "unserved": [], "in_flight": [], "open_tasks": [], "correction_holds": [], "rest_holds": []}, "audiences": [], "work_orders": [], "last_inch": [], "capabilities": {"finalizer": "unavailable", "reporter_return": "unavailable", "appeal": "unavailable", "acceptance_transfer": "unavailable", "late_proof": "not_evaluated", "same_human_evaluation": "not_evaluated"}}, "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "valid", "card_shape": "missing", "outcome": "LookupError", "message": "abcdef02-1234-4567-8901-abcdef012345", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "valid", "card_shape": "malformed", "outcome": "LookupError", "message": "fictional-not-uuid", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "unset", "card_shape": "valid", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "unset", "card_shape": "upper", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "unset", "card_shape": "missing", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "unset", "card_shape": "malformed", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "empty", "card_shape": "valid", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "empty", "card_shape": "upper", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "empty", "card_shape": "missing", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "empty", "card_shape": "malformed", "outcome": "ValueError", "message": "this session has no tenant context (`app.tenant_id` unset). WHERE ROW-LEVEL SECURITY BINDS, row-level security matches nothing and every tenant-scoped read returns EMPTY \u2014 which a set-computing caller reads as 'nobody is affected' or 'nothing is stale'. WHERE IT DOES NOT BIND there is no zero at all: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking, so this guard is the only belt. The `console.*` definer views bind either way \u2014 their own body filters on this same GUC", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "mismatch", "card_shape": "valid", "outcome": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "mismatch", "card_shape": "upper", "outcome": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "mismatch", "card_shape": "missing", "outcome": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "mismatch", "card_shape": "malformed", "outcome": "ValueError", "message": "the session's tenant is UUID('00000000-0000-4000-8000-000000000002') and this work is for '00000000-0000-4000-8000-000000000001': where row-level security binds it applies the SESSION's, so the answer would be about a different campus. Where it does not bind, a read carrying its own tenant predicate succeeds against whatever tenant it was handed \u2014 the campus this work names, read by a session with no authority over it. The `console.*` definer views bind either way and would answer about the SESSION's campus", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "malformed", "card_shape": "valid", "outcome": "ValueError", "message": "this session's `app.tenant_id` is not a readable tenant id (InvalidTextRepresentation): where row-level security binds, every tenant-scoped read fails or returns EMPTY and a set-computing caller reads empty as 'nothing to do'. Where it does not bind there is no zero: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking. The `console.*` definer views read this same GUC in their own body, so under this same unreadable value they fail outright, from any role", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "malformed", "card_shape": "upper", "outcome": "ValueError", "message": "this session's `app.tenant_id` is not a readable tenant id (InvalidTextRepresentation): where row-level security binds, every tenant-scoped read fails or returns EMPTY and a set-computing caller reads empty as 'nothing to do'. Where it does not bind there is no zero: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking. The `console.*` definer views read this same GUC in their own body, so under this same unreadable value they fail outright, from any role", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "malformed", "card_shape": "missing", "outcome": "ValueError", "message": "this session's `app.tenant_id` is not a readable tenant id (InvalidTextRepresentation): where row-level security binds, every tenant-scoped read fails or returns EMPTY and a set-computing caller reads empty as 'nothing to do'. Where it does not bind there is no zero: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking. The `console.*` definer views read this same GUC in their own body, so under this same unreadable value they fail outright, from any role", "transaction_status": "IDLE"}
{"role": "spine_app", "role_actual": ["spine_app", false, false], "context": "malformed", "card_shape": "malformed", "outcome": "ValueError", "message": "this session's `app.tenant_id` is not a readable tenant id (InvalidTextRepresentation): where row-level security binds, every tenant-scoped read fails or returns EMPTY and a set-computing caller reads empty as 'nothing to do'. Where it does not bind there is no zero: a read carrying its own tenant predicate succeeds against whatever tenant it was handed, full and valid-looking. The `console.*` definer views read this same GUC in their own body, so under this same unreadable value they fail outright, from any role", "transaction_status": "IDLE"}
CONTEXTS 40 PASS
RESOURCE_CLOSURE spine-intake-test-pg-4651 absent; 3 captured owned volumes absent

```

### preservation.json

```text
{
  "source": "67b51cf5596c5657f6e7477e726bc81b3ab319ab",
  "base": "ae19132e9342c684167a677b56b9b5387204d11e",
  "numstat": "2\t0\tpackages/spine/console/disposition_read.py\n",
  "whole_old_bytes_restored_removing_exact_two_additions": true,
  "baseline_sha256": "dd17d4d0fca88e14008e666c2d7df6cd53caa246c488c781cf19ef68d4ec77af",
  "final_sha256": "820e0008b0b4c46d830f31a763ea21818929369d2c11083f138eb6fb4e13b956"
}
```

### comparison.json

```text
{
  "cases_per_tree": 40,
  "unchanged_complete_results": 32,
  "changed_precedence": [
    {
      "role": "postgres",
      "context": "unset",
      "card_shape": "malformed",
      "before": "LookupError",
      "after": "ValueError"
    },
    {
      "role": "postgres",
      "context": "empty",
      "card_shape": "malformed",
      "before": "LookupError",
      "after": "ValueError"
    },
    {
      "role": "postgres",
      "context": "mismatch",
      "card_shape": "malformed",
      "before": "LookupError",
      "after": "ValueError"
    },
    {
      "role": "postgres",
      "context": "malformed",
      "card_shape": "malformed",
      "before": "LookupError",
      "after": "ValueError"
    },
    {
      "role": "spine_app",
      "context": "unset",
      "card_shape": "malformed",
      "before": "LookupError",
      "after": "ValueError"
    },
    {
      "role": "spine_app",
      "context": "empty",
      "card_shape": "malformed",
      "before": "LookupError",
      "after": "ValueError"
    },
    {
      "role": "spine_app",
      "context": "mismatch",
      "card_shape": "malformed",
      "before": "LookupError",
      "after": "ValueError"
    },
    {
      "role": "spine_app",
      "context": "malformed",
      "card_shape": "malformed",
      "before": "LookupError",
      "after": "ValueError"
    }
  ],
  "successful_results": 4,
  "all_idle": true
}
```

### baseline-closure-confirmed.json

```text
[
  {
    "argv": [
      "docker",
      "container",
      "inspect",
      "spine-intake-test-pg-4651"
    ],
    "exit": 1,
    "stdout": "[]\n",
    "stderr": "Error response from daemon: No such container: spine-intake-test-pg-4651\n"
  },
  {
    "argv": [
      "docker",
      "volume",
      "inspect",
      "29e517a54dff647ebba914bdcaf0e0b2a46c3b6ab5bc44a4b42094f7baf715a5"
    ],
    "exit": 1,
    "stdout": "[]\n",
    "stderr": "Error response from daemon: get 29e517a54dff647ebba914bdcaf0e0b2a46c3b6ab5bc44a4b42094f7baf715a5: no such volume\n"
  }
]
```

### map.txt

```text
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration

```

### all-five.txt

```text
check_landing: base ae19132e9342  head 67b51cf5596c  1 commit(s)  1 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 67b51cf declares: unattended · PR-36 and ruling 100 · bounded direct reader guard under 
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 2 added line(s) in 1 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean

```

### diff-check.txt

```text

```

### final-source.txt

```text
67b51cf5596c5657f6e7477e726bc81b3ab319ab

```

### final-branch.txt

```text
codex/preflight-tenant-guard-door-4651

```

### final-status.txt

```text

```

### Complete final exact-name absence outputs

```json
[
  {
    "argv": [
      "docker",
      "container",
      "inspect",
      "spine-intake-test-pg-4651"
    ],
    "exit": 1,
    "stdout": "[]\n",
    "stderr": "Error response from daemon: No such container: spine-intake-test-pg-4651\n"
  },
  {
    "argv": [
      "docker",
      "container",
      "inspect",
      "spine-intake-test-pg-4651"
    ],
    "exit": 1,
    "stdout": "[]\n",
    "stderr": "Error response from daemon: No such container: spine-intake-test-pg-4651\n"
  },
  {
    "argv": [
      "docker",
      "volume",
      "inspect",
      "c02e3b78a9d626828ff0533c9d7bff89f3d2ab1bea05a19990cb346cf82d315f"
    ],
    "exit": 1,
    "stdout": "[]\n",
    "stderr": "Error response from daemon: get c02e3b78a9d626828ff0533c9d7bff89f3d2ab1bea05a19990cb346cf82d315f: no such volume\n"
  },
  {
    "argv": [
      "docker",
      "volume",
      "inspect",
      "7d7183ba37785f4ca188877e1468c742e9dcfd1827f689ff030d21021d74363b"
    ],
    "exit": 1,
    "stdout": "[]\n",
    "stderr": "Error response from daemon: get 7d7183ba37785f4ca188877e1468c742e9dcfd1827f689ff030d21021d74363b: no such volume\n"
  },
  {
    "argv": [
      "docker",
      "volume",
      "inspect",
      "f219d51d7fea9f48c415e2a4742d07a54ec348ace677125e3f62225e681b79f2"
    ],
    "exit": 1,
    "stdout": "[]\n",
    "stderr": "Error response from daemon: get f219d51d7fea9f48c415e2a4742d07a54ec348ace677125e3f62225e681b79f2: no such volume\n"
  }
]
```

### preflight_tenant4651-original.py

```python
import os,sys,json,pathlib,subprocess,unittest,traceback,hashlib
W=pathlib.Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
S=pathlib.Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
E=S/'doors/preflight-tenant-guard-DOOR-4651-artifacts';E.mkdir(exist_ok=True)
sys.path.insert(0,str(W));os.environ['SPINE_TEST_WORKER']='4651';os.environ['PYTHONDONTWRITEBYTECODE']='1'
phase=sys.argv[1]
if phase=='red':
 from packages.spine.tests.test_tenancy_guard import TenancyGuard
 test=TenancyGuard('test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD')
 result=unittest.TestResult();test.run(result)
 print('Independent unchanged derived sweep; TestCase.run only, no class DB setup')
 print('tests',result.testsRun,'failures',len(result.failures),'errors',len(result.errors))
 for _,trace in result.failures+result.errors:print(trace)
 sys.exit(0 if result.wasSuccessful() else 1)
from packages.spine.tests import db_util
import psycopg
from packages.spine.console.disposition_read import read_disposition_facts
owned=False;volumes=[];events=[]
def dock(*args):
 p=subprocess.run(['docker',*args],capture_output=True,text=True)
 events.append({'argv':['docker',*args],'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
 return p
assert db_util.WORKER==4651 and db_util.CONTAINER=='spine-intake-test-pg-4651'
prior=dock('container','inspect',db_util.CONTAINER)
assert prior.returncode!=0 and 'No such container' in prior.stderr,prior.stdout+prior.stderr
real_start=db_util.start_db
# Observe actual acquisition; no skipped/replaced setup or SQL.
def start():
 global owned
 owned=True
 try:real_start()
 finally:
  p=dock('container','inspect',db_util.CONTAINER)
  if p.returncode==0:
   record=json.loads(p.stdout)[0]
   for mount in record.get('Mounts',[]):
    if mount['Type']=='volume' and mount['Name'] not in volumes:volumes.append(mount['Name'])
db_util.start_db=start
cases=[]
try:
 if phase=='final-tests':
  suite=unittest.defaultTestLoader.loadTestsFromNames(['packages.spine.tests.test_tenancy_guard','packages.spine.tests.test_disposition_preflight'])
  result=unittest.TextTestRunner(verbosity=2).run(suite)
  if not result.wasSuccessful():raise RuntimeError('unchanged final suites failed')
 # The suites clean their DB; ordinary contexts have their own fresh DB.
 start()
 T=db_util.TENANT; card='abcdef01-1234-4567-8901-abcdef012345';missing='abcdef02-1234-4567-8901-abcdef012345';other='00000000-0000-4000-8000-000000000002'
 with psycopg.connect(db_util.DSN,autocommit=True) as seed:
  seed.execute('INSERT INTO spine.cards (tenant_id,card_id,base) VALUES (%s,%s,\'active\')',(T,card))
 for role in ('postgres','spine_app'):
  for state,value in [('valid',T),('unset',None),('empty',''),('mismatch',other),('malformed','fictional-not-uuid')]:
   for shape,cid in [('valid',card),('upper',card.upper()),('missing',missing),('malformed','fictional-not-uuid')]:
    with psycopg.connect(db_util.DSN,autocommit=True) as conn:
     if role=='spine_app':conn.execute('SET ROLE spine_app')
     actual=conn.execute('SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user').fetchone()
     if value is not None:conn.execute("SELECT set_config('app.tenant_id',%s,false)",(value,))
     row={'role':role,'role_actual':actual,'context':state,'card_shape':shape}
     try:
      data=read_disposition_facts(conn,tenant_id=T,card_id=cid)
      row.update(outcome='OK',data=data.model_dump(mode='json'))
     except Exception as exc:row.update(outcome=type(exc).__name__,message=str(exc))
     row['transaction_status']=conn.info.transaction_status.name
     assert row['transaction_status']=='IDLE',row
     expected=('OK' if state=='valid' and shape in ('valid','upper') else 'LookupError' if shape=='malformed' and phase=='baseline' else 'ValueError' if state!='valid' else 'LookupError')
     assert row['outcome']==expected,(expected,row)
     cases.append(row);print(json.dumps(row),flush=True)
 (E/(phase+'-contexts.json')).write_text(json.dumps(cases,indent=2))
 print('CONTEXTS',len(cases),'PASS',flush=True)
finally:
 if owned:db_util.stop_db()
 absent=dock('container','inspect',db_util.CONTAINER)
 assert absent.returncode!=0 and 'No such container' in absent.stderr,absent.stdout+absent.stderr
 for v in volumes:
  absent=dock('volume','inspect',v)
  assert absent.returncode!=0 and 'No such volume' in absent.stderr,absent.stdout+absent.stderr
 (E/(phase+'-resources.json')).write_text(json.dumps({'owned_container':db_util.CONTAINER,'volumes':volumes,'events':events},indent=2))
 print('RESOURCE_CLOSURE',db_util.CONTAINER,'absent;',len(volumes),'captured owned volumes absent',flush=True)

```

### preflight_tenant4651.py

```python
import os,sys,json,pathlib,subprocess,unittest,traceback,hashlib
W=pathlib.Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
S=pathlib.Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
E=S/'doors/preflight-tenant-guard-DOOR-4651-artifacts';E.mkdir(exist_ok=True)
sys.path.insert(0,str(W));os.environ['SPINE_TEST_WORKER']='4651';os.environ['PYTHONDONTWRITEBYTECODE']='1'
phase=sys.argv[1]
if phase=='red':
 from packages.spine.tests.test_tenancy_guard import TenancyGuard
 test=TenancyGuard('test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD')
 result=unittest.TestResult();test.run(result)
 print('Independent unchanged derived sweep; TestCase.run only, no class DB setup')
 print('tests',result.testsRun,'failures',len(result.failures),'errors',len(result.errors))
 for _,trace in result.failures+result.errors:print(trace)
 sys.exit(0 if result.wasSuccessful() else 1)
from packages.spine.tests import db_util
import psycopg
from packages.spine.console.disposition_read import read_disposition_facts
owned=False;volumes=[];events=[]
def dock(*args):
 p=subprocess.run(['docker',*args],capture_output=True,text=True)
 events.append({'argv':['docker',*args],'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
 return p
assert db_util.WORKER==4651 and db_util.CONTAINER=='spine-intake-test-pg-4651'
prior=dock('container','inspect',db_util.CONTAINER)
assert prior.returncode!=0 and 'No such container' in prior.stderr,prior.stdout+prior.stderr
real_start=db_util.start_db
# Observe actual acquisition; no skipped/replaced setup or SQL.
def start():
 global owned
 owned=True
 try:real_start()
 finally:
  p=dock('container','inspect',db_util.CONTAINER)
  if p.returncode==0:
   record=json.loads(p.stdout)[0]
   for mount in record.get('Mounts',[]):
    if mount['Type']=='volume' and mount['Name'] not in volumes:volumes.append(mount['Name'])
db_util.start_db=start
cases=[]
try:
 if phase=='final-tests':
  suite=unittest.defaultTestLoader.loadTestsFromNames(['packages.spine.tests.test_tenancy_guard','packages.spine.tests.test_disposition_preflight'])
  result=unittest.TextTestRunner(verbosity=2).run(suite)
  if not result.wasSuccessful():raise RuntimeError('unchanged final suites failed')
 # The suites clean their DB; ordinary contexts have their own fresh DB.
 start()
 T=db_util.TENANT; card='abcdef01-1234-4567-8901-abcdef012345';missing='abcdef02-1234-4567-8901-abcdef012345';other='00000000-0000-4000-8000-000000000002'
 with psycopg.connect(db_util.DSN,autocommit=True) as seed:
  seed.execute('INSERT INTO spine.cards (tenant_id,card_id,base) VALUES (%s,%s,\'active\')',(T,card))
 for role in ('postgres','spine_app'):
  for state,value in [('valid',T),('unset',None),('empty',''),('mismatch',other),('malformed','fictional-not-uuid')]:
   for shape,cid in [('valid',card),('upper',card.upper()),('missing',missing),('malformed','fictional-not-uuid')]:
    with psycopg.connect(db_util.DSN,autocommit=True) as conn:
     if role=='spine_app':conn.execute('SET ROLE spine_app')
     actual=conn.execute('SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user').fetchone()
     if value is not None:conn.execute("SELECT set_config('app.tenant_id',%s,false)",(value,))
     row={'role':role,'role_actual':actual,'context':state,'card_shape':shape}
     try:
      data=read_disposition_facts(conn,tenant_id=T,card_id=cid)
      row.update(outcome='OK',data=data.model_dump(mode='json'))
     except Exception as exc:row.update(outcome=type(exc).__name__,message=str(exc))
     row['transaction_status']=conn.info.transaction_status.name
     assert row['transaction_status']=='IDLE',row
     expected=('OK' if state=='valid' and shape in ('valid','upper') else 'LookupError' if shape=='malformed' and phase=='baseline' else 'ValueError' if state!='valid' else 'LookupError')
     assert row['outcome']==expected,(expected,row)
     cases.append(row);print(json.dumps(row),flush=True)
 (E/(phase+'-contexts.json')).write_text(json.dumps(cases,indent=2))
 print('CONTEXTS',len(cases),'PASS',flush=True)
finally:
 if owned:db_util.stop_db()
 absent=dock('container','inspect',db_util.CONTAINER)
 assert absent.returncode!=0 and 'No such container' in absent.stderr,absent.stdout+absent.stderr
 for v in volumes:
  absent=dock('volume','inspect',v)
  assert absent.returncode!=0 and 'no such volume' in absent.stderr.lower(),absent.stdout+absent.stderr
 (E/(phase+'-resources.json')).write_text(json.dumps({'owned_container':db_util.CONTAINER,'volumes':volumes,'events':events},indent=2))
 print('RESOURCE_CLOSURE',db_util.CONTAINER,'absent;',len(volumes),'captured owned volumes absent',flush=True)

```

## Output-equality precision

After the parsed comparison, the40 original context stdout lines in each log were also compared as raw bytes in order:32 lines are exactly byte-equal and8 differ. This supplies a separate byte comparison; parsed equality alone is not treated as a general proof of serialized-byte equality.
