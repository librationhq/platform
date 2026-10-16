Saved verbatim by root at 2026-10-17T01:20:45+05:30; independent STATIC source refusal and separate refinement sign, no runtime. Body SHA256 d780dbe2554dcbd43b5a4058c5bad18be568d4653f6be8ab8476fa122a879391.

# 5232 — independent backend and privacy source review

T2, off-cliff. STATIC ONLY. Maker/checker separation held: I made none of the candidate or governing protocol. This report is the only authored artifact. No project imports, SQL execution/application, tests, helpers, probes, network, providers, host/resource actions, source changes or delegation occurred. Root retains sole runtime. The laws bind. Candidate and all behavioral witnesses remain UNRUN.

## Verdict

**SOURCE-READY REFUSED.** Three actionable findings: two P1 source defects and one P2 qualification-fixture defect grouping three exact contradictions. No P0 is asserted. The candidate is not ready for a clean source sign, dependent frontend integration or activation. A bounded repair and independent recheck are ordinary engineering; no new founder fork is created.

**Closure-only same-session baseline refinement: SAFE as a bounded engineering refinement, independently of the refused implementation verdict.** This is a recommendation to adopt the disclosed refinement, not an adoption on the founder's behalf, not a runtime result and not acceptance of the candidate.

## Identity and labeled SHA256 pins

Frozen candidate HEAD read directly:

```
1959fb54ffc22966baa55c8e7d7f682eef39d17a Preserve pending restore identity across safety transitions and advance materialized revisions
```

`git status --short` in the candidate returned no lines. Positive MAIN basis remains the manifest's `f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4`; I did not claim remote freshness or independently re-export MAIN blobs.

Each SHA256 below was directly checked and matched its declared pin:

| Input | SHA256 |
|---|---|
| 5232/BRIEF.md | `86a34102ae4665dba4a9d437b5d0cad2ee81191b9236a410d0522c6c11ef1419` |
| WORK5223/round3/FINAL-TEXT.md | `b3d8e126bfc690a13737dbeffa4630254889fdcc6ba79580a0f89bd811064ec3` |
| WORK5223/round3/INTERFACE.md | `d48708d38acba88a7414dfd8a553be8b3f8f9b1814adda264e9436e662e70a76` |
| WORK5223/round3/REMAINING.md | `9cf00221bc50a65d99a57ea7a9791f558e4983f6b73ac65453b1ef22eeca1b95` |
| WORK5223/round3/MANIFEST.json | `f4360ad5cdc8349ad6266625ab4e1b1fbd16b7ba5679ce4d50f8d4b3911e585d` |
| WORK5223/round3/SOURCE-MANIFEST.json | `777f2f9101ffb5c6563ed5a93ec49a4bf8ef14f7d323a6f5120aeb2aae8efd65` |
| WORK5226/round2/FINAL-TEXT.md | `82c24e472074eb2a81ed07d8133a7832f2488e57d01bc7f07e89d7c204e67526` |
| WORK5226/round3/FINAL-TEXT.md | `cf50f61d776f85e21fc5be028551609ec4a851b3783cb513ee00661aef4fd7f0` |
| WORK5226/ROOT-RESTORE-AMENDMENT-r4.md | `bdf842df3e24d275ad8cdcf04e854cb4a6fc1634c4219afe530d16f05ee911fe` |
| 5228/round4/FINAL-TEXT.md | `80314ef65fa45176b8f42a4466bf2378bfeac90ea6be351ddf784ec8eea995f5` |
| WORK5226/PROVISIONAL-SETTINGS-root-2026-10-17.md | `94e05926cfffa74a93ec131d0d2b30b079ae65f3930d1e9b722a2c206287d85f` |

All thirteen owned candidate source/test files were directly SHA256-checked:

| Candidate-relative file | SHA256 |
|---|---|
| packages/spine/api/app.py | `1fb0a4fe8ad46b98fa41870bd7180c60866fbea10533b7bbd7d9cbaa0e874bb4` |
| packages/spine/console/queue.py | `772a10e26339eacc460198f9e3267c72397be2cb739663afaabece4b2cae3bb2` |
| packages/spine/tests/test_console.py | `b97b83fe4529cf3be3c269b02a5171ed8a7ab41cadf14270f37684922cf49425` |
| packages/spine/tests/test_console_queue_pages.py | `abac2885212c4f5e69e33a2efb4ab40d91d9222bd5f89b636317633ce2299f52` |
| packages/spine/route/apply.py | `c2bf2fe87997a157ec45feae3a61cc3f9317691fe34342ceaaf327ae988e9a55` |
| packages/spine/triage/ratify.py | `25f2fb1cf540566b574d120ea134a5f48daaf01b00d85b19fbc4b197823b4e97` |
| packages/spine/worker.py | `dd2fe1852af5e93f046628386b5013de37949d09da6eae739e5cc7774ffcdf82` |
| packages/spine/triage/commands.py | `2b9626442476d0d1c95de436dc4f7eca77cd2fd21228cbe9e39e660f53998045` |
| packages/spine/triage/command_retained_fixture.py | `21266bd555cc65af2bd2f3b3ed6bf2fc83aa25d95935fe15d0bd6a8b13a990ab` |
| packages/spine/api/console_commands.py | `43d7b9eac338de125ef3d3d37f23daa278f93b1a89a5fba4544e3ce87c259db6` |
| db/migrations/0133_operator_command_recovery.sql | `1e9d1d25eed978b3d9ef16a244ed0ffc7aca61eca830d129e96a9cf873d04f82` |
| packages/spine/tests/test_triage_commands.py | `4417f6c991e6a43ca6e03e5d24bf27445a8dce57dbfeca4ba0264984267d0b3f` |
| packages/spine/tests/test_command_retention.py | `dabce2f78f290f810a8ea6d3a637b85f1dbb71ca70bff04d0a3308490f9e9e30` |

Orientation pin output, pasted rather than asserted (Card source constant only, not fresh extracted-span hashing):

```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
```

## R5232-1 — P1: logical recovery expiry is absent from disclosure authorization

**Claim.** A retained physical map remains recoverable/discoverable after its effective recovery deadline when cleanup has not run. Retention lag becomes an access extension.

**Exact source.** `packages/spine/triage/commands.py:385–399` defines `_DISCLOSURE` using current tenant/actor/card/report/source/shred predicates, but never joins or checks `recover_clock_id`, its class/policy/basis, effective deadline or pause state. `_discover` at529–538 uses that predicate and the outstanding slot only. `_point` at580–607 checks the same disclosure predicate and600-second execution expiry, then returns the result or acknowledges it. `_match` at635–645 has a separate24-hour body deadline, which does not protect body-free recovery/discovery. Physical removal occurs only in maintenance at855–929.

**Authority.** Registered PS-108 bounds this recovery class to7 effective days, shortened by a committed acknowledgement. Incorporated round3 §2 excludes expired-private-map associations from discovery. Root additionally relayed the direct founder question/selected answer in this session: retention must be bounded and registered, and expired or revoked access remains unavailable. I did not independently read the private intake or claim its provisional public ruling has landed. The looser round2 sentence that a map can disappear does not enlarge that direct grant.

**Falsifiable trace.** Prepare an unacknowledged command on an otherwise lawful default card; let its running recovery clock pass its registered effective deadline; retain the row by withholding maintenance. With ready/current control and valid retained coverage, `discover` still emits its ids/operation/outcome and `recover` emits the same metadata. A terminal committed command makes the trace independent of execution expiry. Acknowledged point recovery likewise remains readable after its shortened clock has expired if physical cleanup lags. No hold, corrupt schema or race is needed.

**Required repair/witness.** Make current recovery eligibility part of the common disclosure decision, preserving flat unavailable responses, no hidden cursor/count disclosure and the current one-statement authorization semantics. Validate effective-clock identity/policy and pause accounting; do not equate physical existence with lawful access. Evidence retention under a hold is not by itself an access grant. The decisive minimum test leaves a valid overdue map physically present and proves point/discovery/cursor withholding before any purge. Add the committed-ack shortened deadline and an eligible-before-expiry pause-union boundary. Keep expired/unavailable distinct from a claim that the human action failed.

## R5232-2 — P1: latest full retained baseline/session survives its accounting cleanup

**Claim.** The30-day accounting cleanup removes local accounting and the sequence journal but preserves an indefinite full snapshot of old per-subject accounting in the independent store.

**Exact source.** `commands.py:1421–1445` places per-clock subject ids, anchors, pause histories, exact barrier ids and operation ids/outcomes in the target baseline. `command_retained_fixture.py:468–469` stores that full payload in `retained_target_baselines`;524–555 also places the payload into `retained_baselines`. During `advance_floor`,628–641 deletes `retained_records` but deliberately keeps the latest full target baseline row and current established baseline. It also keeps that latest session's full `retained_restore_sessions.payload` and ready receipt. There is no subsequent age-based compaction of those payloads. Local cleanup at `commands.py:1652–1658` cannot erase the independent copies.

**Authority.** PS-118 expressly applies the30-day accounting class to restore-session/baseline records. Incorporated round3 §6 requires finite accounting and a floor manifest without a subject/owner/card list. Root r4 §4 places bounded baseline revisions in that accounting class. Keeping a minimal current source/floor/receipt identity is necessary; retaining its entire historical subject snapshot indefinitely is a different claim.

**Falsifiable trace.** Establish E1 with at least one per-subject clock and one covered deletion; close all protective stays and let the accounting become eligible; advance the independent floor and perform local session/accounting cleanup. `retained_records` can correctly be empty while the latest `retained_target_baselines.payload`, `retained_baselines.payload` and current retained session payload still contain those old subject/barrier/operation references. With no later restore, no code ever replaces or erases them. The identifiers remain joinable metadata; I do not call them anonymous or claim they contain raw bodies or owner UUIDs.

**Required repair/witness.** At the supported floor, compact the current source/receipt state to the minimum bounded identity/frontier needed for future verification, or explicitly retire unsupported source coverage, while erasing expired full subject/operation/barrier snapshots from every store home. Preserve exact ready-receipt verification, pending safety, unresolved operations and floor-before-local-cleanup ordering. Do not simply delete lineage or declare coverage complete without it. Extend `test_triage_commands.py:626–637`, which currently checks PostgreSQL rows and `retained_records` only: inspect every retained baseline/session/receipt home after a nonempty restore, prove old subject payloads are gone, then prove a supported later backup still verifies and an old below-floor backup refuses.

## R5232-3 — P2: authored qualification fixtures contain three deterministic contradictions

These are source inspection findings, not observed failed executions. They must not be hidden by reporting all71 methods as qualified, weakening safety behavior, or silently rewriting prior assertions.

1. `test_triage_commands.py:348–352` prepares25 hours in the past. At367 it expects recovery outcome `prepared`. `commands.py:593–595` necessarily records `expired` for that still-unfinalized intent once600 seconds have passed. Binding purge and map survival are valid goals; expecting stale execution eligibility is not. A disclosed reviewed fixture/expectation correction must preserve those goals and assert no action occurred.
2. `test_triage_commands.py:443` expects `ServiceUnavailable` from execution after the restore has finalized. Its preceding source path leaves the old prepared command indeterminate. `commands.py:543`/588–589 returns `CommandUnavailable`, which484–527 deliberately propagates as the fixed unavailable result. Preserve the no-reexecution assertion and review the exact expected refusal class; do not change the implementation to fabricate a different recovery meaning merely to satisfy this test.
3. `test_command_retention.py:264–270` constructs a revision2 acknowledged fact, then clears `shortened_at` to build the premature revision1 case while retaining `policy_revision=2`. `command_retained_fixture.py:60` rejects that inconsistent basis before the `assertGreater` at271. Repair that fixture coherently and keep the separate conflicting-policy/forged-deadline rejection assertions.

The smallest qualification preparation is a disclosed maker correction plus independent review of these exact fixture deltas, followed by actual execution. No assertion was changed during this review.

## Separate baseline-refinement adjudication — SAFE

A later explicit invocation may renew one pending version's closure instant after the earlier local-ready transaction is confirmed absent. The code establishes the relevant distinction under the exclusive fence: `finalize_command_restore:1400–1402` first queries actual durable local session state; an already-ready row yields its persisted exact receipt. That branch skips baseline creation and pause closure, then completes retained acknowledgement at1474. A real COMMIT with lost reply therefore cannot legitimately become a new version merely because the previous call threw.

Only a still-reconciling session reaches1438–1446: query latest retained version, increment once, admit/query exactly one new baseline. The session/source/target/checkpoints/original entry remain fixed by1263–1270 and fixture453–459; coverage, parity/actual absence, clock state and current safety are recomputed. Clock shifts are recomputed from original anchors at1432/1455 and committed with the one local ready transaction, not added to an already extended deadline. No automatic retry loop exists here. Old versions remain available during the supported pending accounting interval; finding R5232-2 separately requires correct eventual compaction.

The actual-deferred-abort witness at `test_triage_commands.py:526–546` and actual-COMMIT/lost-reply proxy at783–805 target the right causal distinction. Both are UNRUN. The latter calls the real transaction `__exit__` before throwing, checks local `ready/version1`, then requires retry to keep version1 and unchanged clocks. This is source for the intended witness, not real process crash/PITR evidence. SAFE does not authorize changed targets, changed entry, double extension, deadline shortening, ignored safety/lineage or unlimited automatic version generation.

## Other traced boundaries and remaining qualification

The reviewed source preserves useful contract distinctions. Closed duplicate-aware streaming parsing and strict fields precede persistence. The common control fence precedes actor/clocks/slot/command/card locking. Prepare captures all bounded source ids and policy in one statement; captured sources follow their current report/card/shred association. There is no officer bypass or operator-handle-to-duty-seat invention. Exact SAME final replay avoids the performer; explicit NEW gets a new id after slot release. The performer savepoint catches only named domain refusals; infrastructure failures abort the outer transaction. `apply.py:344–351` supplies actual INSERT RETURNING linkage; `commands.py:626–631` and669–674 validate its exact staging/card/literal/token association before a committed private receipt. This is action-plus-staging commitment, not sealed/latest/routed/sent acceptance.

Normal purge and restore reconciliation have separate admission paths. Complete constituent clocks are ordered, body/key expiry remains independent, and all retained bindings pin synthetic lookup-key retirement. Restore uses exact owned barrier metadata, original anchors, committed shortening and union intervals; it does not re-drive a human act or globally resume other pauses. Durable intentions precede deletion and completion follows local commit. Worker adapters validate only bounded counts/booleans, sanitize ordinary errors, check IDLE and rethrow narrow World failures before the generic worker exception sink. Source observations do not establish runtime scheduling, SQL compatibility, resource bounds or actual custody.

After source repair, the smallest necessary qualification set is:

- Execute all71 direct command/retention methods plus the15 prior queue methods and the required existing suite, preserving reviewed assertion history. Add the expiry and complete retained-home compaction witnesses above. Migration0133 needs real composition, FK/constraint/RLS/reduced-reader validation; static text is not SQL application evidence.
- Causally sabotage duplicate/body validation, actor/tenant/current-source/shred/elevation checks, slot/final uniqueness, outer deferred commit and actual INSERT RETURNING linkage. Add missing actual actor-disable/handle-update races, execute/cancel/ack/purge races and expiry after a real card-lock wait. Missing imports or injected exception classes do not count as those causal witnesses.
- Exercise both sides of the shared/exclusive fence, sorted-clock concurrency and uncommitted-prepare key leases against rotation/retirement. Include hidden, held and body-expired bindings. Qualify only the declared single-process synthetic ring; real multiprocess custody remains a later duty.
- Exercise complete PostgreSQL backup/restore plus independently retained store reopen through intention/admission/baseline/local-commit/completion and floor/local-cleanup crash windows; pending and committed safety, pre-ack backup shortening, overlapping/unowned/owned pauses, successor/floor/gap refusal and later supported backups. Row resurrection and reply-loss proxies do not alone prove full PITR.
- Exercise actual beat/log/reconnect and restore sanitizer paths with prior committed progress, actual timeout/deadlock, rollback/close/unreadable-state failures and late commit. Measure the shared100-group/5000ms budget, scan cost, memory and progress/fairness under backlog; constants and current AST checks do not measure them. Existing four queue debts remain: reduced-reader role/transaction witness, unshielded selected-shred causality, rank movement and explicit adapter disclosure.

Real activation additionally requires the existing general backup/restore and hold/exit ceremonies, actual backup-coordinate binding, independently retained durable custody, trusted local-ready attestations, configured retention owner/consumer and real key purpose/custody. Verify proxy/APM/access/body logging. No startup readiness/default owner, notification/send/page grant, real keys, provider, publication or new read role is implied. Frontend integration remains blocked until repaired source and complete focused backend qualification; browser restart/cleared storage, two tabs, exact SAME/NEW, terminal recovery independent of queue404, context retirement and accessibility/resource qualification still follow. No Q/AC5, Phase1 or unknown-POST defect closure is claimed.

## Read limits and explicit stop

Read the whole registered brief, maker report/interface/remaining/manifest/source-manifest, the governing r2/r3/r4 protocol and independent5228r4 review, and registered settings. Read the complete new commands, router, retained fixture, migration and both command/retention test files; inspect relevant performer/staging, worker/sanitizer/reconnect, app/header/validation and queue snapshot/selected-read seams. Existing large console files were not audited in full. Combined output truncation was followed by focused reads for the protocol/source passages used in this verdict. No broad repository/private-corpus search or unadmitted dependency source was needed. Root's supplemental founder wording is explicitly relayed session authority, not an independently hashed intake read.

Explicit stop: bounded static review complete. Root owns repair assignment, independent recheck/refinement adoption and sole serial runtime. This report contains no acceptance claim and arms no automatic next phase.
