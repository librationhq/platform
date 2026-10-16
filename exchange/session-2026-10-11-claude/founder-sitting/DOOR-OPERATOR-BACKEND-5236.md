Saved verbatim by Codex root at 2026-10-17T01:54:28.960733+05:30; source W/5236/FINAL-TEXT.md; body SHA256 cb6c7d99d04e23c44ce6f6167d4bb702c795204f3f1d9c389da45b2a125647bc.

# 5236 — fresh independent repaired-backend review

**SOURCE-READY REFUSED.** One P1 source defect remains: the new recovery-clock predicate corrupts the generated maintenance candidate SQL through an existing unrestricted alias replacement. This is a concrete source defect with a predicted PostgreSQL parser consequence, not an observed execution failure or a qualification debt.

T2, off-cliff; STATIC ONLY. I am a fresh reviewer, not prior reviewer5232, maker5223 or a protocol author. I made none of the reviewed source or protocol. Only this new review directory was written. No project import, test, SQL parser/application/execution, SQLite operation, runtime/helper, process probe, Docker, network, provider, account/key, host/resource action, publication, source edit or delegation occurred. Root retains sole runtime. The laws bind.

W and H below are the aliases established by the registered brief. C means W/WORK5223/candidate. Source-ready, executed acceptance and real activation remain separate. No frontend sign, acceptance, Q/AC5, Phase1 or unknown-POST closure is given.

## Frozen identity and static verification

Direct Git metadata identifies C HEAD as `bf6ada545a43bf3bb91285647c285563a18af8b9`; its porcelain status was empty. Review delta base is `1959fb54ffc22966baa55c8e7d7f682eef39d17a`. The positive MAIN basis remains `f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4`; no remote freshness or later composition is claimed.

All thirteen registered source/test files matched both the round4 manifest SHA256 values and the frozen HEAD blobs. Exactly four differ from round3: commands.py, command_retained_fixture.py and their two test files. The other nine are byte-identical, including migration0133, router/app, performers, worker and queue files. Static AST parsing succeeded for the twelve Python files; this is syntax-as-data evidence only. Git diff --check against the stated base returned no output.

AST comparison of test methods, with class-qualified test_ function names as the counting definition, found 55 command plus21 retention methods:76 direct methods. The prior15 queue methods and54 methods in test_console remain unchanged. No old test method was removed. Exactly three old bodies changed, matching the disclosed authorized corrections below; five methods were added, four expiry methods and one comprehensive compaction method. All these methods remain **UNRUN**.

Orientation pin output was:

```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
```

This reads the Card constant and hashes the whole Vision; it is not a fresh extracted-Card-span audit. The project session instrument was not invoked under the static-only/sole-executor restriction.

## R5236-1 — P1: global outer-alias replacement corrupts the new clock alias

**Claim and exact source.** At C/packages/spine/triage/commands.py:842, CommandMaintenance._candidates constructs its prioritization predicate with:

```python
policy = _DISCLOSURE.replace('c.','q.').replace('%s','q.tenant_id',1).replace('%s','q.owner_operator_id',1)
```

Round4 appends _RECOVERY_ELIGIBILITY to _DISCLOSURE at453. The new predicate declares `JOIN spine.retention_clocks rc` at389 and uses `rc.tenant_id`, `rc.clock_id`, `rc.subject_ref`, `rc.data_class`, `rc.policy_ref`, `rc.state` and `rc.expires_at` at389–431. The unrestricted replacement matches the suffix `c.` inside `rc.`.

An independent AST-as-data string derivation, without importing the module or parsing/executing SQL, yields this actual generated fragment:

```sql
JOIN spine.retention_clocks rc ON rq.tenant_id=b.tenant_id AND rq.clock_id=b.clock_id
AND b.subject_id=q.command_id AND rq.subject_ref=q.command_id::text
AND b.data_class='triage_command_recovery_private' AND rq.data_class=b.data_class
AND b.policy_ref='TC-2026-10-16-v1' AND rq.policy_ref=b.policy_ref
```

The declaration remains rc; the generated references become rq. No rq alias is declared in that query. The expected PostgreSQL consequence is an undefined-table/alias parser error. No such error was actually executed here.

**Falsifiable consequence.** A configured ready synthetic maintenance visit reaches _candidates at859 after lifecycle work. Its first class query at843 contains the corrupted predicate regardless of whether any due row exists. It is therefore expected to fail before constructing its candidate queues, preventing normal command/binding/audit/accounting cleanup through the visit. Lifecycle work can already have committed before that failure; the finding does not claim the entire visit necessarily rolls back or that ordinary request disclosure is broken. Sanitizing the error preserves diagnostic privacy but does not restore maintenance progress. Bounded-retention cleanup and the original repair's integration cannot receive a clean source sign.

**Required bounded repair and causal witness.** Change the outer command-alias adaptation so it replaces only the actual c qualifier and preserves every nested alias. A token-bounded substitution or explicit narrow outer-alias renderer is sufficient; no general query framework or authority change is needed. Preserve the common disclosure predicate, all expiry conditions, privacy prioritization and registered settings.

The existing test_actual_binding_purge_has_durable_pre_intention_and_keeps_recovery_map calls actual maintenance.visit at test_triage_commands.py:361. With its coherent25-hour fixture, this defect is expected to fail before the corrected expired-outcome assertion. Root should qualify that exact visit and accounting visits on the real supported PostgreSQL composition, showing actual candidate selection, due binding deletion, intact recovery map, durable intention/completion and no human action. Causally reintroducing the alias corruption should fail at this query; restoring the narrow adaptation should pass. Missing imports, a generic injected exception, placeholder counts or AST balance are not that causal witness. Source repair and fresh independent recheck precede any clean sign.

Root independently confirmed the same textual corruption during this review; neither hand executed SQL. No new founder fork is needed for this routine engineering defect.

## Adjudication of the three prior5232 findings

**R5232-1: request-side logical-expiry repair is coherent at source level; overall integration remains blocked by R5236-1.** The common disclosure SELECT now checks recovery-clock/basis identity against the command, original prepare anchor, exact registered class/policy/lifetime, positive safety revision and coherent policy revision. A shortened basis needs the matching committed acknowledgement event. It validates allowed pause causes/order and paused/running state; running cached expiry must match reconstruction.

The SQL uses one statement observation, clips pause pieces to each original/ack origin and observation instant, unions overlaps through preceding maximum/islands, and requires both effective ages to be strictly below their bounds. Equality denies. An open hold starting after the effective bound leaves already-consumed age at or above that bound, so physical retention cannot revive access. The original7-day bound and committed-ack1-day bound remain distinct from600-second execution and24-hour body validation. Missing/mismatched basis/class/policy refuses.

Point, discovery and supplied discovery cursor use this common predicate; unavailable attempts produce no attempted-target audit association. The new overdue test leaves committed and unexecuted maps physically intact without maintenance, checks point/cursor refusal, empty discovery/no next cursor and no new attempted-target audit or staging. The other new methods cover clipped overlapping pauses, eligible before-expiry open hold, late hold/equality, committed-ack shortening and missing/corrupt basis/class/policy/cached expiry.

The deterministic adapter replaces only statement_timestamp() with a driver-quoted UTC timestamp in that same SQL text. Historical _now fixtures create coherent original rows; they are disclosed observation adapters, not elapsed-time, real lock-wait or privacy-serialization evidence. PostgreSQL window/interval/correlated-query behavior remains UNRUN. R5236-1 shows why lexical/placeholder checks did not qualify all consumers of that predicate.

**R5232-2: compaction and retained-home source repair is coherent.** At an eligible complete supported floor, advance_floor deletes covered intention and sequence records, erases ready session/barrier payloads, removes covered old target versions, and compacts the surviving supported anchor in both retained_baselines and retained_target_baselines. Ready receipts follow surviving support identities. The retained_floor/checkpoints/counter/identity homes contain frontier or installation identity, not subject snapshots. The local adapter requires actual ready/completed state, all relevant accounting facts due, no protective safety/hold, whole-prefix eligibility and reserved aggregate budget. Independent floor advance occurs before local deletion and now runs on same-floor retries too.

The compact payload is exactly11 fields: format, store_id, tenant, session_id, target_epoch, baseline_id, version, record_sha256, ready_at, safety_revision, floor. Its format is triage-command-source/v1. It contains no subject, operation, clock, pause, barrier, owner or card list. The exact six-field compact ready receipt is session_id/version/baseline_id/record_sha256/ready_at/safety_revision. Compact validation binds both baseline homes, established state, original digest identity, store/tenant/epoch and the full receipt. The original digest is honestly retained as the old baseline commitment; the code does not falsely claim replacement compact JSON hashes to it.

The pre-existing fixture-only full-baseline API still permits its older four-field receipt under the documented current-safety compatibility branch. The actual PostgreSQL adapters supply six fields; compact-source reuse specifically requires exact six-field equality. That distinction is not a grant to fabricate local readiness or production attestations.

The all-home witness was traced through its complete intended sequence: nonempty intention; original barrier plus independent extension; two pending target versions; exact ready establishment; partial operation floor; full cleanup; serialized inventory of all eleven retained tables; replay of captured full payloads to model prior same-floor state; same-floor cleanup again; missing old version; exact compact shape and receipt negatives; supported successor admission/completion; stale predecessor ordinary-traffic refusal; supported old-backup explicit reconciliation; then successor floor and predecessor identity/receipt retirement. All seven snapshot/receipt homes are populated before cleanup. Its late assertions are meaningful but cannot be called qualified if an earlier stage fails.

Supplied eligible-prefix/session lists represent the trusted fenced local age/hold adapter. Narrow reinsertion of captured valid payloads models a prior retained-state shape. Neither substitutes for elapsed30-day behavior, the actual PostgreSQL cleanup visitor, full backup/PITR, crash/fsync or real custody. Logical payload erasure is not a forensic disk-page-erasure claim.

**R5232-3: exactly the three authorized fixture corrections are present.** The25-hour unexecuted intent now expects expired, preserving binding deletion/map survival and adding unchanged triage_review/no committed-action checks. The restored indeterminate execute now expects CommandUnavailable, preserving no reexecution and adding performer-not-called plus unchanged card/staging assertions. The unshortened premature clock fact now coherently has policy_revision1; conflicting-policy and forged-deadline negatives remain. No other old test body changed. These corrections are independently acceptable source changes, not executed passes; the alias failure currently masks the first corrected assertion.

## Two additional lineage repairs and adopted closure refinement

The established-predecessor defect is repaired at command_retained_fixture.py:466. The different-epoch local-ready exception now requires an externally unestablished target, not an already-established old source. Exact actual local ready can repair lost retained completion acknowledgement; an established predecessor receipt cannot authorize stale ordinary traffic after a successor establishes. Explicit supported old-backup reconciliation remains separate. The comprehensive witness carries both directions.

The partial-floor defect is repaired at691–707. Cleanup keeps the maximal established support anchor at/below the new floor, plus successors above it whose accounting is not yet eligible. An initial empty anchor has no per-subject snapshot. A covered full target anchor compacts immediately. When the successor earns its floor, earlier anchors and receipts retire. This preserves a later supported backup without creating an accumulating compact history or an old-epoch ordinary-traffic grant. Pending/unresolved/held state cannot be erased merely by choosing a smaller prefix.

Root's pinned round4 brief separately adopts closure-only same-session renewal; I do not infer adoption from prior5232's recommendation. Its implementation remains unchanged this round and has the correct source distinction: finalize first reads actual durable local session state at1454–1456. Ready reuses its exact persisted receipt and skips new baseline creation/closure. Only confirmed still-reconciling state reaches explicit next-version admission at1492–1502, preserving session/source/target/checkpoints/original entry and revalidating parity/safety/lineage.

The deferred-abort witness and actual-COMMIT-then-lost-reply proxy target different causal cases. The latter really calls transaction __exit__ before throwing, then checks ready/version1 and unchanged clocks after retry. These witnesses remain UNRUN and are not real process-crash/PITR evidence. Reconstruction uses original anchors and interval unions, not an added extension on an already shifted deadline; no automatic retry loop, changed target, double extension, deadline shortcut or human reexecution is granted.

## Unchanged boundaries and qualification still owed

The unchanged nine files and limited four-file delta preserve the prior review's positive scope: six closed fixed-body POST routes; strict duplicate-aware parsing and minimal metadata; current own-actor/card/all-captured-source/shred checks with all elevated associations denied; no officer or duty-seat invention; one control fence and sorted constituent clocks; actual INSERT RETURNING staging linkage; one outer action/staging/result/audit commitment; narrow domain refusal versus infrastructure unknown; exact SAME replay and explicit NEW human decision. Committed means action plus staging, not sealed/latest/routed/sent. Default installation remains unavailable without explicit synthetic key/store/control dependencies. There is no new role, read/history/body/reason/hidden-count power, production key, provider, default owner, send/page grant or activation.

All thirteen PS106–118 bindings and their UNMEASURED status remain unchanged. Static inspection is not timing/resource evidence. The existing four queue debts remain: reduced-reader role/transaction witness, unshielded selected-shred causality, rank movement and explicit adapter disclosure.

After source repair and recheck, root's serial qualification must still:

- Run all76 direct command/retention methods, the15 prior queue methods and the required existing suite on the actual migration composition. Qualify FK/constraint/deferred-trigger/RLS/reduced-reader behavior and every generated SQL consumer, including actual maintenance visits.
- Execute all four logical-expiry methods and the full compaction method; then causally sabotage later compaction/receipt/lineage guarantees one at a time so earlier assertions cannot mask them. Preserve reviewed assertion history and distinguish intended baseline outcomes from observed RED/GREEN.
- Exercise actual actor-disable/handle-update, execute/cancel/ack/purge and post-card-lock-expiry races; shared/exclusive fence order, sorted clocks and uncommitted-prepare key leases against rotation/retirement. Include hidden, held and body-expired bindings. Qualify only the stated single-process synthetic ring.
- Exercise complete PostgreSQL backup/restore plus independent retained-store reopen/crash windows across intention, admission, baseline, local commit, completion, floor and local cleanup. Include committed versus uncommitted acknowledgement shortening, pending and committed safety, owned/unowned/overlapping pauses, same-floor retries, partial floors, supported successors, stale traffic and below-floor/gap refusal.
- Exercise actual worker beat/log/reconnect and restore boundaries with prior committed progress, real timeout/deadlock, rollback/close/unreadable-state failures and late commit. Measure the shared100-group/5000ms budget, scans, memory, fairness and backlog progress; constants and AST checks do not measure them.

Activation separately requires general backup/restore/hold/exit ceremony integration, actual backup-coordinate binding, independently retained durable custody, trusted local-ready attestations, configured retention owner/consumer, real key purpose/custody and proxy/APM/access/body-log verification. Frontend integration and its restart/cleared-storage/two-tab/terminal-queue404/SAME-versus-NEW/context-retirement/accessibility/resource witnesses remain blocked until repaired source and complete focused backend qualification. No unavailable/indeterminate outcome establishes that an act failed or is safe to repeat.

## Labeled SHA256 pins

Each input/artifact below was directly hashed and matched the registered value.

| Input/artifact relative to W | SHA256 |
|---|---|
|5236/BRIEF.md|e085d0a16d9d8a5a391c8c20ba65d79367b983ee12d7a866d0c894d0389f492d|
|5232/BRIEF.md|86a34102ae4665dba4a9d437b5d0cad2ee81191b9236a410d0522c6c11ef1419|
|5232/FINAL-TEXT.md|d780dbe2554dcbd43b5a4058c5bad18be568d4653f6be8ab8476fa122a879391|
|5223/BRIEF-round4.md|7e377262f3f0643147ecc14e931b319f559c98afc58849efa5038ebeeb9512cb|
|WORK5223/round4/FINAL-TEXT.md|1d5dcbb1d6844b5fd0e99c1a837ff1e861ff93d5c6eac0a6a9b7ed7d5a1f59a6|
|WORK5223/round4/INTERFACE.md|745725420657c000f44019e68ba8a8dbe9872ed76b7dc595cf3a4f1431a90db1|
|WORK5223/round4/MANIFEST.json|84a23cb91e814062f34d6f2fbc290cf3d845676d51731c0d2bb96c1f0eef2f1b|
|WORK5223/round4/SOURCE-MANIFEST.json|01072fa5cc7bbd4efd6c8d837d466fbb795ad68206d32bb38a9e3824d37ee551|
|WORK5223/round4/RETAINED-HOMES.md|556d5ff3d21d0d77694f160afcfadb53923be601fb94fd0e0f41971ac06b9ddb|
|WORK5223/round4/BASELINE-PREDICTIONS.md|f642bf747cd9d7d8f76f63088c1c8a51b4a0fbbdf8f9152e082ee8802870081c|
|WORK5223/round4/REMAINING.md|b749d1aceb169e4df5ed5d99475568f63cf528f958539b8ab13aef056264d197|
|WORK5223/round4/round4.patch|5ef5b35a5235361aebfb786a68aba6b04cb2637d2b4a199405d9a4effb602e46|
|WORK5226/round2/FINAL-TEXT.md|82c24e472074eb2a81ed07d8133a7832f2488e57d01bc7f07e89d7c204e67526|
|WORK5226/round3/FINAL-TEXT.md|cf50f61d776f85e21fc5be028551609ec4a851b3783cb513ee00661aef4fd7f0|
|WORK5226/ROOT-RESTORE-AMENDMENT-r4.md|bdf842df3e24d275ad8cdcf04e854cb4a6fc1634c4219afe530d16f05ee911fe|
|5228/round4/FINAL-TEXT.md|80314ef65fa45176b8f42a4466bf2378bfeac90ea6be351ddf784ec8eea995f5|
|WORK5226/PROVISIONAL-SETTINGS-root-2026-10-17.md|94e05926cfffa74a93ec131d0d2b30b079ae65f3930d1e9b722a2c206287d85f|

| Candidate-relative source/test | SHA256 |
|---|---|
|packages/spine/api/app.py|1fb0a4fe8ad46b98fa41870bd7180c60866fbea10533b7bbd7d9cbaa0e874bb4|
|packages/spine/console/queue.py|772a10e26339eacc460198f9e3267c72397be2cb739663afaabece4b2cae3bb2|
|packages/spine/tests/test_console.py|b97b83fe4529cf3be3c269b02a5171ed8a7ab41cadf14270f37684922cf49425|
|packages/spine/tests/test_console_queue_pages.py|abac2885212c4f5e69e33a2efb4ab40d91d9222bd5f89b636317633ce2299f52|
|packages/spine/route/apply.py|c2bf2fe87997a157ec45feae3a61cc3f9317691fe34342ceaaf327ae988e9a55|
|packages/spine/triage/ratify.py|25f2fb1cf540566b574d120ea134a5f48daaf01b00d85b19fbc4b197823b4e97|
|packages/spine/worker.py|dd2fe1852af5e93f046628386b5013de37949d09da6eae739e5cc7774ffcdf82|
|packages/spine/triage/commands.py|259cf8f2792fc127887311cf0a9ac1ce5495726cf8e536e47295864cce95939d|
|packages/spine/triage/command_retained_fixture.py|9b1009e16996d230fac97cfa8e230531cc9801b19bf5cd3235f48d619e02e52f|
|packages/spine/api/console_commands.py|43d7b9eac338de125ef3d3d37f23daa278f93b1a89a5fba4544e3ce87c259db6|
|db/migrations/0133_operator_command_recovery.sql|1e9d1d25eed978b3d9ef16a244ed0ffc7aca61eca830d129e96a9cf873d04f82|
|packages/spine/tests/test_triage_commands.py|71cad5e7e5234d23f371645364294041268dd965d6581cea92b2f93cd1e70a80|
|packages/spine/tests/test_command_retention.py|c3d4cde6688d5a64f9f16eb7a8cf8cda78999dac04a44f949872586de06e7fbf|

## Read limits and explicit stop

Read the registered5236 brief, prior5232 brief/full verdict, round4 maker report/interface/retained-home inventory/predictions/remaining/manifests and full narrow delta, with focused actual-source reads replacing truncated combined outputs. Directly reviewed the command and retained-store mechanisms, all new witness bodies and exactly changed old bodies, router/migration and relevant maintenance/restore/worker/app seams. The unchanged broad console/source test corpus was not independently reread end to end; its pinned prior-review positive scope is carried explicitly, supported by byte equality rather than invented actor continuity. Governing r2/r3/r4 and independent5228r4/settings were read, with focused rereads after truncation. No vault/protected lane/private intake/hidden case or broad private corpus was opened.

Explicit stop: bounded static review complete, frozen source remains REFUSED for R5236-1. Root owns bounded repair assignment, fresh independent recheck and sole serial qualification. This report arms no automatic next phase and claims no executed acceptance.

