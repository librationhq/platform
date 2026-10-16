Private full-return preservation,2026-10-16. Source WORK/WORK5226/round3/FINAL-TEXT.md; SHA256 `cf50f61d776f85e21fc5be028551609ec4a851b3783cb513ee00661aef4fd7f0`. Report follows verbatim; no publication/acceptance claim.

---

# 5226 round 3 — closed repair contract for triage-command recovery

T2 off-cliff, STATIC design only, dated2026-10-16. No implementation, project import/helper/test/runtime, process probe, browser, Docker, network/install/provider/spend, live key, host change, publication or subagent. Only new WORK5226/round3 notes were written. Original round2 is immutable. The laws bind. This is a concrete ordinary engineering repair; it is NOT an independent clean sign, an implementation result, a runtime grant or closure of the unknown-POST/reload defect. Qualifier5215r9 alone holds the transferred runtime.

## Labeled input pins

Named-file SHA256 checks returned these values; no repository byte audit was performed.

| Input | SHA256 |
|---|---|
| Registered5226 round3 brief | `f710aea248d78bfc2144b123d222c1be8ff6fa05b56ac4266a19f6e5455ade40` |
| Reviewer5228 round2 full report | `a12c3e56c168349028aea97efd39d44cd8c5020b229e653febb29d9629675ff5` |
| Immutable5226 round2 protocol | `82c24e472074eb2a81ed07d8133a7832f2488e57d01bc7f07e89d7c204e67526` |
| Preserved founder intake5; first question alone governs this unit | `463db4f9cb1d5617cb83c60203c1347436af242148333292a49ab79b1d5bfeab` |
| Constitution Card source constant, re-read at3_Engineering.md:1174 | `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a` |
| MAIN complete1_Vision.md, directly rechecked | `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21` |

MAIN remains frozen baseline `f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4`; no current remote freshness claim. Card check was a source-constant read, not a fresh independent extraction/hash of the Card span.

## 1. Amendment map and settled terminal grant

This report incorporates round2 by its pin and supersedes precisely these passages. Unmentioned round2 requirements remain binding design constraints, especially SAME versus NEW, fixed closed APIs, body minimization, optional random proof token, all-elevated denial, existing supersession/fold residual, domain-refusal versus infrastructure-unknown and no automatic execution/legacy fallback.

| Round2 passage superseded | Round3 replacement |
|---|---|
| §1 pending terminal-discovery fork; §2 discover meaning; §6 requirement5 queue membership; §10 conditional implementation/test promises | Section2 below permits narrow own retained unacknowledged completed-card discovery under the actual intake5 answer |
| §5 mutation lock order and preperformer expiry point; §7 clock/control/hold/key order; §8 control epoch descriptions | Sections3–4 define the common control fence, stable key lease, ordered clocks, bound placeholder and post-card-lock expiry observation |
| §7 purge journal/replica/cleanup paragraphs and its TC-PURGE accounting; §8 restore parity paragraphs | Sections6–7 supply the nonrecursive consumer, durable-intention interface and bounded coverage/crash/restore contract |
| §9 private-audit target schema/lifetime and diagnostic coverage; §10 worker hook ownership | Sections5–6 define independent audit UUID values, bounded worker/restore sanitizers and actual beat/log tests |
| §7 thirteen proposed settings rows/registration obligation | Section8 preserves all13 aliases, with explicitly stated ordinary clarifications; none is claimed registered on MAIN |

Founder intake5's first answer is **“Authorize narrow own-action recovery (Recommended)”**. Its exact question covers a signed-in operator's own unacknowledged triage actions on cards they remain entitled to see, including completed cards after all browser state is lost. The question expressly excludes other actors, report text, claims, reasons, hidden-card counts and revoked associations, and requires bounded registered retention. Root identifies the private provisional ruling as312. It is NOT on MAIN. Any future landing must carry it through the ordinary ruling/records process before citing a public ruling; this private report does not perform that act. The grant supplies no real key, deploy, real-use or general history permission. The intake's second question is unrelated and not used here. There is no new founder fork in these three repairs.

## 2. Completed-card discovery and honest recovery view

Keep the six fixed POST routes and minimum response fields in round2. `discover` now selects only the signed-in stable owner's retained unacknowledged slots/commands that pass the FULL current card/captured-source/ancestor/DEK predicate. Remove ONLY `JOIN console.queue` membership/terminal exclusion. Do not substitute a historical all-card feed. Acknowledged, expired-private-map, foreign, elevated, unresolved-ancestor or shredded associations do not appear, and do not affect an exposed count/cursor/gap/banner. Operation remains ratify/not-campus; status remains prepared/committed/refused/cancelled/expired/indeterminate. Pagination remains20 disclosed commands per page, cursor from an actually disclosed random id, no global count.

Render an authorized command row's card link into the EXISTING console surface as `/console?card=<authorized UUID>#triage-recovery`. This is a permitted card link in the exact selected grant, not a report/history-read capability. Keep command_id only in React memory, never in URL/browser persistence; the recovery panel can call fixed-body `recover` with the linked card id to resolve that owner's outstanding slot. On reload, discover supplies retained rows again, including entitled terminals. A generic selected-card queue404 must not hide this receipt panel or paint the act as failed. The panel independently renders the command result using `recover`/discovery metadata; it need not fetch any terminal report text, notice or ledger. It shows no card state/history inferred from the queue404. The existing separate selected-report panel may truthfully be unavailable. `committed` says that command's action and staged proof recording committed, not current/latest/sealed/delivered.

A completed not-campus command after lost response → total browser-state loss → discover → recover → acknowledge is now an explicit required journey. It performs no second judgment. A card link is offered only for an actually disclosed row, with existing no-referrer/no-store response policy; the already-used console card query is not presented as a new secret or as a whole-console logging cure. Seven-day/private entitlement limits still apply; complete recovery through revoked privacy or after lawful purge is not promised.

## 3. One control fence and one lock order

Every command operation, including disclosure reads, expiry, per-group purge, audit cleanup and command-retention/restore adapters, first acquires a row lock on `triage_command_retention_control` for the authenticated tenant. Use `SELECT ... FOR SHARE` for ordinary command transactions. Missing row is unavailable, never implicit ready. The row's mode/restore_epoch/current key-inventory revision are read only UNDER that lock and carried through the transaction. No key choice, private map/clock lookup, operator lock, slot/command/card lock or lifecycle-dependent query occurs before this fence. The signed-cookie guard may authenticate through its existing independent connection first; it does not replace this fence/revalidation.

Mode/epoch changes, hold/pause transitions for these classes, exit/restore transitions, and routine key-current/retirement inventory changes acquire the SAME row `FOR UPDATE` first. They never begin shared then upgrade. Ordinary requests cannot pass the fence during those exclusive ceremonies; ceremonies wait for admitted transactions to finish. The fence guards COMMAND lifecycle, not report/DEK policy. Do not lock reports/DEKs or widen their authority.

After the fence, use this total order wherever those objects are needed:

`control → current operator FOR SHARE → ALL applicable existing retention clocks ordered by UUID → owner/card slot FOR UPDATE → command FOR UPDATE → card FOR UPDATE → performer`

System maintenance omits operator, not the fence. Candidate map/clock identities may be READ without row locks only after the fence and before suffix locks; they confer no authorization/disclosure. Lock all existing group clocks in sorted UUID order, then lock/reselect slot/command and recompute the exact constituent clock-id set. A changed/unavailable association aborts/skips that group and starts a fresh transaction; it never acquires an earlier missing clock after suffix locks. Newly inserted unpublished clock rows may be created while owning the slot, because no other transaction can hold their UUID; a pre-existing row cannot use that exception. No later fence acquisition/upgrade, no HTTP lifetime lock, no mutable key operation outside its exclusive fence.

Prepare creates the unique owner/card placeholder slot by INSERT ON CONFLICT then locks/reselects it. `command_id=NULL` is legal only temporarily within that transaction. A DEFERRABLE INITIALLY DEFERRED constraint trigger checks at OUTER commit that every surviving slot is bound to exactly one matching tenant/owner/card command and one unambiguous projection; a placeholder cannot commit. Acknowledgement and purge delete a no-longer-needed slot rather than leaving an unbound committed placeholder. Same-key committed result replay does not invoke the performer.

Migration prerequisites are explicit: reuse `(tenant_id,operator_id)` uniqueness introduced by0127, and ADD `UNIQUE(tenant_id,staging_id)` on existing event_staging before declaring the composite receipt FK unless composition proves an equivalent existing key. The0002 single staging_id PK is not that referenced composite key. New constraints do not rewrite protected staging or alter0131. Retained private insertion immutability and authorized deletion remain distinct. No grant to PUBLIC/queue reader/queue owner is needed.

### Prepare capture and privacy observation

Prepare uses ONE parameterized SQL authorization/capture statement after fence/operator/slot admission: tenant/active owner, card/current raw reports/default shield/no DEK shred, complete nonempty source set, and the source-bound cap all evaluated at one statement snapshot. Return that exact sorted source UUID array and card identity into binding construction/private source inserts. Fetch at most257 source UUIDs to distinguish complete≤256 from excess; never bind a separately collected list from another snapshot, truncate a list, or accept client ancestry. Recheck slot association before insertion and return only after outer commit/audit. Human fields are strictly validated first; no model-derived source list is introduced.

Other command disclosure/execute checks continue to use ONE full authorization SELECT at READ COMMITTED, following every captured report by UUID to its CURRENT card/DEK. Do not promise commit-time privacy serialization. Policy can change after this statement; subsequent reads observe committed changes. Operator active/handle is held through commit; report/DEK rows are not locked. All-elevated denial avoids inventing handle→duty-seat mapping.

### Eligibility600s, honestly observed

For an unfinalized execute, acquire the full card `FOR UPDATE` lock before checking the DB wall clock. This is the same or stronger mode than the performer's later lock, so there is no card-lock-strength upgrade after the check. Then run the authorization SELECT, verify command/control epoch, and query `clock_timestamp()` immediately before calling the existing performer. If observation≥execute_until, finalize expired without a card mutation. Otherwise the command is admitted to that performer, with the bounded transaction budget still running. Reentrant acquisition by ratify/engine on the same connection cannot wait behind a new holder of that card lock. Child writes/outer commit can still take time after admission: this is NOT a hard guarantee that no commit occurs after prepare_at+600s. Do not use transaction-start now() or a pre-card-wait check and call it the stronger guarantee. Retain the600s number; change its observation point/test meaning, not the floor.

## 4. Stable synthetic key lease and retirement

Add purpose/key-id/state metadata to the existing command-control/private key inventory; never store key bytes there. The injected TEST_ONLY ring exposes:

- `lease_current(tenant,purpose,inventory_revision) -> KeyLease`
- `lease_lookup(tenant,purpose,key_id,inventory_revision) -> KeyLease|Unavailable`
- `KeyLease.bytes` usable only inside the caller's transaction; `release()` after COMMIT/ROLLBACK; repr/error strings never contain material
- `rotate_or_retire(...)`, callable only while holding the exclusive control fence, validates installed ring inventory against the locked DB inventory and every retained binding before mutating either

Prepare selects/leases the key only after its shared fence, and retains the lease until its OUTER commit/rollback completes. Execute lookup likewise holds through its transaction. A routine retire transaction takes the exclusive fence, waits for preceding preparations/leases to drain, and checks ALL binding rows referencing that purpose/key, including expired-body bindings, hidden owners, paused/held classes and rows awaiting purge. Any retained legally required binding prevents key retirement. Do not check only committed visible/unexpired commands. No new prepare uses a lookup-only key. If a lease is still releasing immediately after commit, retirement waits within the ordinary bounded budget or refuses; it never deletes underneath it.

Implement fictional ring concurrency with one local process's condition/RW-lock discipline plus the DB fence; no in-process mutex is held while waiting to acquire the DB fence. Key selection/lease counters are protected internally; no operation bypasses the fenced ring adapter. Qualify exactly that defined single-process synthetic ring with concurrent threads/separate DB connections. It does NOT qualify independent production processes, secret-manager rotation, durable real custody or a restarted process's key installation. An injected ring with the same declared synthetic bytes can support the fictional restart fixture; missing/mismatched installation refuses. A real provider must implement the same fence/lease/inventory semantics across its actual processes before its separate activation. No new source grant or live key is requested by specifying that existing duty.

Rotation overlap remains at least until every retained binding is lawfully erased, ordinary24h plus explicit held retention. Lost key remains an extraordinary unavailable path; body-free result recovery/cancel/ack can proceed without the binding key. Routine rotation must not manufacture that path by overlooking an uncommitted preparation. No session/OIDC/checkpoint/report-envelope key reuse or ephemeral fallback.

## 5. Sanitized worker/restore boundary, including partial commits

Actual worker source establishes the sink: `beat::organ` catches ordinary Exception and puts `TypeName: str(exc)` into errors; `_log_beat` serializes it. `_Partial` preserves its report plus string. `run_forever` reconnects on WORLD and logs only its class. The new component MUST sanitize before entering those generic paths; router-only sanitization is insufficient.

Own a narrow `command_maintenance_for_worker` adapter and equivalent `command_restore_for_worker` adapter. Add one new organ after the existing page organ and before last-beat stamping, behind an explicit configured fictional command-maintenance seam. Default absent seam reports unconfigured and moves nothing. The underlying command maintenance functions own one transaction per subject group, not one transaction over the visit. They update a private typed progress object ONLY after each outer group commit; never include targets, owner/card/source ids, keys/digests, operation ids or exception objects in its worker report.

Allowed worker report shape is a closed integer/boolean structure: committed command groups, committed audit groups, committed accounting-cleanup groups, stayed groups, and visit_budget_exhausted. Counters are bounded by TC-PURGE. Validate any returned value before it crosses the adapter, so an injected helper cannot smuggle a dict/string into `_log_beat`. Diagnostic error text is one constant `command maintenance unavailable` or `command restore unavailable`; no raw str(exc), diag/detail/params/row values, chained exception rendering or caller-supplied class text. Fixed SQLSTATE classes may guide internal control flow but are not printed with values.

On ordinary failure: abort current group; rollback and prove the connection is autocommit/IDLE before allowing later organs. Retain only counts for earlier committed groups. Raise the EXISTING `_Partial` with that validated safe report and constant sentence `from None`. A first-group failure can still use zero-count safe partial, so the error is recorded without a driver message. Neither this adapter nor the new store logs a traceback/request body. Previous per-group durable accounting proves prior progress even when the current group aborts.

On conn.closed, rollback/cleanup failure, inability to establish IDLE, or unreadable connection state: stop using that connection. Attempt close without exposing its exception. Emit at most one fixed-message safe progress summary (counts only) if partial progress would otherwise be lost when beat aborts. Raise a constant-string `CommandMaintenanceWorld(psycopg.OperationalError)` or `CommandRestoreWorld`, `from None`. Add ONE narrow `except (CommandMaintenanceWorld,CommandRestoreWorld): raise` arm before organ's generic Exception catcher. This ensures cleanup failure cannot be swallowed merely because psycopg has not yet set conn.closed. The existing run_forever WORLD/reconnect logic then handles it; its once=True propagation is still a sanitized exception. Other worker organ logging is unchanged. A live connection's statement timeout/deadlock that rolls back to IDLE remains an organ error, not a fake closed-world failure.

Require autocommit/IDLE on adapter entry. A busy/unknown connection is a sanitized world failure, not a savepoint that lets caller context leak. The visit has the same5000ms application deadline proposed under TC-DB, including accounting fixture admission; each DB/fixture call receives remaining time and no new group starts after exhaustion. This is a supervised budget, not an OS hard timing proof. The maximum100 subject groups is a cap, not permission to perform100×5s work per beat. The worker report says budget exhausted/stayed honestly; no claimed Q improvement follows from the choice.

## 6. Closed local deletion classes and nonrecursive cleanup

Keep these data lifetimes distinct:

- Recovery owner/card/source/private lifecycle map:7d effective from prepare, earlier ack+24h where applicable.
- Binding digest/keyid record:24h effective retention, held as required; execute validation has its separate wall cutoff.
- Access audit requester UUID plus disclosed command UUID values:30d effective. This is an operator/command association for access review, even after the7d recovery map is erased. Do NOT claim every join disappears at7d.
- Purge/restore accounting:30d effective within the supported coverage window, with explicit hold/restore stays. It has no owner/card/raw/key/digest fields, but random subject UUIDs are not declared anonymous when joined to existing proof.

Audit child targets have an FK only to their30d audit parent, not to the shorter-lived command map. A command UUID is a purpose-bound retained value, not a cascading FK into7d maps. Parent audit references its own clock. Purging a command does not cascade the audit away; purging the audit deletes targets, audit parent, then its permitted pause rows/clock under its30d policy.

Define exactly THREE local cleanup group kinds, sharing the fence/ordered-clock protocol and one aggregate100-groups/visit cap, visited round-robin so one class cannot starve the others:

1. **Command group:** private map, sources, lifecycle records, slot, binding if still present, and ALL their class clocks/pause rows. Before deletion, every constituent existing clock must be due and unpaused, no tenant legal hold may remain active, no restore/exit stay may apply, and the retention control must be ready/current epoch. Recovery due NEVER authorizes deleting a paused/held/not-due binding. A due binding can be erased alone as its own command subgroup, leaving the map; this uses the same complete-clock eligibility rule. After child data deletion, delete only the corresponding resumed pause rows, then the now-unreferenced clock. FK RESTRICT catches a missed live dependent; do not cascade-delete around it.
2. **Access-audit group:** target values, audit parent and its clock/pause metadata, after its own eligibility and retained purge-intention admission. No recovery-map FK is needed.
3. **Accounting-floor cleanup:** locally expired purge journal rows plus their own resumed pause/clock metadata, after the independent store has durably advanced its supported coverage floor past these records and verified no held/unresolved operation still needs them. Delete them WITHOUT producing another per-deletion journal row or clock. This is the explicit terminal metadata cleanup rule, not an omission concealed as recursive journaling. Coverage-floor advancement is one bounded current manifest per tenant/store/epoch; replacing it does not create journal/clock generations forever.

The command-specific clock/pause rows are permitted private retention metadata, not immutable chain proof. They are physically removed with the subject after eligibility. The accounting-floor manifest has no subject/owner/card list and no unbounded history; its purpose is to declare which older restores are unsupported. A held subject pins the necessary accounting/coverage and stays cleanup, with the existing24h owned debt escalation, not an automatic hold lift. Keys referenced by held bindings stay lookup material until lawful binding erasure. Do not let cleanup alter any existing proof event or0131 staged content.

## 7. Exact independently retained fictional accounting interface

Choose **pre-purge durable intentions with conservative replay**, not an unclosed “local commit then maybe replicate” path. The tradeoff is explicit: restore may conservatively re-execute a lawfully eligible deletion that was intended but never completed. It must label that as reconstruction, never assert that the original deletion happened. Preservation under hold beats replaying an intention.

The builder owns `FictionalRetainedAccounting`, an independently retained fixture store outside the PostgreSQL snapshot/restore target. Use a standard-library SQLite fixture file with transaction/unique-operation constraints and synchronous durable commit, persisted across fixture process restarts; no network/service/real custody. Qualify only the tested filesystem/durability/process scope. Test reset of PostgreSQL may not reset this separate file. Local in-memory lists or a file restored with PostgreSQL do not meet this interface.

Closed records contain: store_id, tenant, restore_epoch, monotonically allocated store_sequence, operation UUID, kind, class, random subject UUID, clock UUID/policy ref (or the exact complete set for a command group), observed wall interval/checkpoint bounds, and fixed disposition. No owner/card/report text, claims/reasons, binding digest, key material or arbitrary diagnostics. An operation UUID reused with identical canonical content returns the same durable receipt; mismatched content refuses with a fixed error. Receipts include store identity, sequence and canonical record digest as internal integrity metadata; none enters ordinary logs or browser responses.

Required methods:

- `admit_baseline(store_id,tenant,epoch,checkpoint,active_safety_state) -> CoverageReceipt`: establish complete starting coverage and all active command-class holds/pauses/control state. The baseline checkpoint must be no later than any restore point this store will claim to support.
- `retain_intention(operation,remaining_budget) -> DurableReceipt`: durable pre-delete admission of exact class/subject/clocks/policies/epoch; idempotent and queryable by operation UUID after an uncertain reply.
- `record_completion(operation,disposition,remaining_budget)`: optional durable local-result acknowledgement after commit; dispositions completed/stayed/aborted are facts only if actually observed. Absence is conservatively pending, not evidence of non-deletion.
- `retain_safety_open(...)` and `retain_safety_close(...)`: preserve command-class hold/pause/mode transitions with ordering below; pending opens remain protective. These are the narrow ceremony adapter, not a general new legal-hold system.
- `freeze_coverage(tenant,epoch,restore_point,upper_checkpoint) -> CoverageManifest`: one complete, gap-free sequence interval plus baseline, pending intentions and retained safety state through the upper bound. A timeout/missing record/expired floor/wrong store/epoch cannot return complete=true.
- `advance_floor(tenant,epoch,new_floor,eligible_operations) -> FloorReceipt`: atomically declare old coverage unsupported and purge eligible old fixture records only if no held/unresolved operation or safety state is lost. One current floor manifest survives; no recursive clock/journal is generated.

### Prepare/admit/delete/crash ordering

For each group, begin local transaction and acquire shared control, all existing clocks sorted, then slot/command as required. Recompute every constituent clock/pause/hold/epoch and exact delete target. Create/reuse the local operation UUID/journal row within that transaction. While those locks/fence still protect eligibility, call retain_intention and obtain a durable receipt. Revalidate exact target association/eligibility without taking earlier locks; then delete subject children/map or audit, update local operation disposition completed, and COMMIT locally. Only after commit may progress counters increment and record_completion(completed) be sent. No “completed” replica record is written before local commit.

If retain_intention times out ambiguously, abort local group, keep outcome uncertain and stop this visit with sanitized error; the next visit queries the SAME operation identity if a durable local plan survived, or restore treats an orphan external intention conservatively. Do not create an unlimited retry stream or infer absence from a lost reply. A new locally generated operation for an identical class/subject deletion remains safe because the external store also deduplicates the subject/clock/policy/epoch operation target; it must never rewrite a prior operation with changed payload.

Crash windows have explicit outcomes:

- Before durable intention: local transaction cannot report/commit destruction.
- After intention, before local delete/commit: possible orphan intention; restore may re-execute only after CURRENT lawfulness/held-state checks. It never reports that original deletion completed.
- After local commit, before completion acknowledgement: the durable intention still covers the deletion. Recovery marks local result uncertain until checked; restore need not guess which side of commit won.
- After completed acknowledgement: the replica records the actual observed completion. Duplicate acknowledgements are idempotent.
- During accounting-floor cleanup: advance the independent floor FIRST, then local cleanup. Crash after floor advance may leave extra local metadata; it cannot leave the system falsely promising older complete coverage.

Never transmit/delete real data through this fixture. Raw PostgreSQL exceptions or fixture-record contents terminate at the section5 sanitizer. A failed completion acknowledgement cannot undo an already committed deletion; preserve the local completed journal and durable pre-intention, expose only fixed partial-progress/error, and retry acknowledgement separately without rerunning a human action.

### Held state and restore coverage

Command-class hold/pause/mode safety transitions use the exclusive tenant fence before ordered clocks. OPEN is durably retained before its local protective transaction can commit; a crash after the retained open but before local commit leaves an extra protective stay, resolved by named reconciliation. CLOSE is retained only AFTER local lift/resume commit; a failed close leaves protection conservative. Root's existing legal-hold/correction/exit/restore ceremonies must call this narrow adapter. An arbitrary SQL write bypassing it has no claimed coverage. No new actual hold placement/lift authority is granted here.

Restore entry takes exclusive control, sets reconciling/new epoch, prevents command traffic, and obtains complete independent coverage including baseline and every safety-open/close through the declared freeze upper checkpoint. Use all covered intentions from the admitted lower checkpoint, not a fragile timestamp-only filter that could omit an intention prepared before the database backup but deleted after it. Holds/pauses reconstitute FIRST; pending opens stay active. Only then can a covered intention be replayed through the same current all-constituent-clock lawfulness predicate. Replay outcomes are reconstructed_deleted/stayed_for_safety/unresolved; none is relabelled original_completed without evidence. Old-epoch prepared commands remain non-executable/indeterminate, even if their key bytes survive.

The coverage guarantee is bounded: only a backup/checkpoint at or after the retained coverage floor, with matching store identity/baseline and complete sequence/safety coverage through freeze, is eligible.30d accounting retention does not qualify arbitrary older backups. A missing interval, advanced floor, wrong store, unresolved held state or incomplete replica admission keeps control reconciling, preserves data and records owned debt. No restoring source may manufacture complete=true merely because some operation UUIDs are present. The existing restore runner was not established by the admitted source; the builder owns this local ceremony adapter plus the independent fake and tests, not a false integration claim.

## 8. Provisional settings and exact ownership

All13 round2 aliases remain PROPOSED fictional rows under R209/R259, dated2026-10-16, unmeasured/strikeable. Actual PS numbers and registration belong to root before consumers use them. Preserve TC-EXEC600s; TC-BIND24h; TC-RECOVER7d/ack24h; TC-AUDIT30d; TC-KEY24h/current plus retained-binding overlap; TC-BODY16384bytes; TC-SOURCES256; TC-PAGE20; TC-RETRY three read-only delays2/5/15s; TC-PAUSE24h owned-debt escalation; TC-PURGE-ACCOUNT30d. Clarify TC-DB as lock1000ms/statement4000ms/transaction5000ms and maintenance-VISIT5000ms total budget; clarify TC-PURGE as one aggregate100 subject groups across the three cleanup kinds per inherited beat. The last two clarifications tighten bounded cost; they are ordinary provisional changes, not new measured floors. Fixed API kinds/group kinds are schema structure, not additional unexplained timer knobs.

One backend maker owns the narrow coherent component already assigned in round2: command module/router/migration, optional staging RETURNING collector/random command field, binding ring adapter, private access audit, worker/restore sanitizer, command-specific cleanup and retained fake. Small justified supporting file: `packages/spine/triage/command_retained_fixture.py` for the synthetic independently durable accounting implementation. Worker changes are the explicit seam/organ, safe adapter, narrow World rethrow arm and corresponding tests; no rewrite of all existing worker diagnostics. The command module owns shared-fence and ordered-clock helpers so its routes/maintenance/ceremony adapters cannot evolve divergent lock orders. No generalized command bus, auth expansion or crypto service is introduced.

Frontend maker depends on that backend: permitted terminal-compatible recovery panel/link, restart discover, correct queue404 separation, exact prepare/execute/recover/cancel/ack, current-context retirement, explicit NEW judgment, and zero automatic legacy execution fallback. Full report/raw history retrieval is outside this unit. The records owner separately carries intake5's first grant into ordinary public ruling records; it does not block private static engineering design.

## 9. Causal acceptance tests to write before implementation

Retain every round2 causal test and add these exact integration cases:

1. Actual worker.beat plus actual _log_beat with a synthetic PostgreSQL exception carrying distinct fictional owner/card/source/digest sentinels: none reaches out/errors/logs. Repeat after one group committed and the next failed; only validated counts and constant error survive, first commit is real, current group rolled back. Test raw rollback/close failure too, not only store failure.
2. Live statement timeout/deadlock rolls back to IDLE and later worker organs still run. Closed/unreadable/busy-or-unclean connection yields sanitized CommandMaintenanceWorld, exits beat, reaches actual run_forever reconnect behavior without raw exception chaining. once=True propagation remains sanitized. Restore adapter receives the same sentinel tests. No monkeypatch of _log_beat into a harmless fake.
3. Shared request/purge takes fence, then waits on suffix; exclusive restore/hold/key change cannot overtake. Exclusive transition wins first: waiting request sees new mode/epoch and refuses. Missing control refuses. No shared→exclusive upgrade or clock acquired backwards appears in statement-order witnesses.
4. Prepare leases K0 while uncommitted; rotation/retire waits, sees committed retained binding, and cannot remove K0. Reverse ordering selects K1. A held/hidden/body-expired binding still pins retirement. Concurrent injected local ring tests prove its stated process scope; do not claim production multi-process rotation from them.
5. Authorization/capture source set changes between possible statements: the single actual capture query supplies BOTH allowed policy and exactly bound source UUIDs. No separate stale array. Cross-card ancestor/shred/elevation still follows current refs. No handle→duty-seat/DEK-lock regression.
6. Hold all clocks for a group in varied UUID order; concurrent ack/purge/hold uses one sorted order. Recovery due plus paused binding stays wholly safe. Placeholder slot cannot commit unbound; tenant/staging FK rejects cross-tenant linkage and succeeds only with the actual INSERT RETURNING id.
7. Card lock blocks execute until after600s: expires without action. Acquire before expiry and observe clock immediately before performer; bounded later completion is not tested/advertised as a hard600s commit deadline. Transaction-start now() sabotage must fail this witness.
8. Lost not-campus response plus total browser-state loss discovers the entitled retained terminal command, opens recovery independently of selected queue404, recovers/acks without second judgment. Foreign/acknowledged/purged/elevated/ancestor-shredded associations leak no row/count/cursor/link. No new terminal report/history read is needed.
9.7d recovery purge succeeds while30d audit retains its requester/command UUID value without FK blockage/cascade. Audit later removes target/parent/pause/clock. Held constituent blocks group deletion. Repeated accounting-floor cleanup produces no successor clock/journal generations; batch100 and visit budget are actual boundaries, not silently multiplied per class.
10. Independent fake persists across PostgreSQL restore AND fixture process restart. Exercise every intention/local-delete/completion crash window and duplicate/mismatched operation. Missing sequence, expired floor, wrong store/epoch, lost baseline or incomplete safety-open coverage refuses restore-ready. Pending hold-open protects even if its local transaction never committed; close-ack loss stays protective.
11. A pre-backup intention whose delete occurs after backup is not lost by timestamp filtering. Replay of an orphan intention is labelled reconstruction and rechecks all current pauses/holds before deletion. Accounting-floor advance-before-local-cleanup crash leaves safe over-retention, never false old-backup coverage. No actual external service/key/custody used.

Independent recheck of this repaired contract is next. Only after that should a maker implement tests/source and a separately authorized executor qualify them. No source-ready clean sign, runtime green, Q/AC5 pass, ledger closure or Phase1 completion is inferred here.

## Read limits and explicit stop

Read registered round3 brief whole and5228 round2 report whole; retained full round2 protocol in session and directly reverified its pin. Read intake5 first question/answer as authority. Read-scope error disclosed to root immediately: the chosen intake lines1–115 also returned its unrelated second question/answer. That content was not used or reproduced in this report. The intake hash labels the named whole-file input, not approval of other content.

New selected public source reads: worker beat/organ/_Partial/_handoff/_log_beat/run_forever exact integration boundaries and organ ordering; named worker test filename inventory and selected _log_beat/error/connection test indexes;0002 staging key schema;0127 tenant/operator uniqueness; Card constant/Vision checksum. Earlier round2 source/constitutional/privacy readings remain the basis for untouched constraints; no full reread of constitution/rulings/migration/test corpus or runtime/state instrument is claimed. Some combined output was truncated only where noted in earlier rounds; the actual worker/error/key passages cited here were returned. No protected lane/vault/sheet/hidden resource, whole-tree body search/export/hash audit, runtime, import/helper or source edit occurred.

Explicit stop: durable round3 repair contract complete within this assigned round. Root owns independent recheck, ordinary registration/records, source assignment and integration qualification. The existing originals remain untouched, and unknown-POST reload protection remains OPEN until proved in the implemented path.
