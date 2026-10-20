# 5626 — independent ordinary review of frozen 5620 store cleanup

**Judgment: APPROVE FOR THE BOUNDED ORDINARY SOURCE SCOPE.** The frozen four-file change addresses the source control-flow defect identified in 5609 F2. I found no supported blocking defect in the assigned SQLite/descriptor acquisition, ownership, transaction-unwind and private-error contract or its 27 prospective witnesses. This is a completed ordinary source review, not an execution result, acceptance receipt, source adoption, runtime integration approval or authorization to run anything. Independent bypass review remains owed.

I made none of 5620. I previously made 5617 runtime source; it was read only to identify the caller boundary and is expressly **not signed by this review**. No 5622 successor, concurrent sibling judgment or child agent was consulted. All writes belong to 5626. All originals and all execution/product/real-use holds, including 5214r4 NOT_READY, remain.

T2 off-cliff STATIC. Start: 2026-10-20 18:21:17 UTC. Forty-five-minute deadline: 19:06:17 UTC; mandatory early handback: 19:01:17 UTC. The final observation is recorded in HANDOFF-TIMING.json. No extension or successor is armed.

For references, W is `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16`; candidate-relative paths below mean W/5620/candidate. H is `/Users/deepankerseth/.codex/worktrees/libration-hand-2026-10-16/Libration AI Platform`.

## Why the source cure addresses F2

The old provider/retained constructors could acquire a real SQLite handle and then let a non-Exception interruption escape before returning its owner. Their outer caller could not close an owner it never received. Their transaction handlers also used a post-BEGIN flag and Exception-only rollback, and one failed close could skip the other store.

The changed acquisition layers initialize their handle fields before acquisition, catch BaseException through their owned work, and keep explicit cleanup responsibility until successful return. The relevant paths are provider `_connect`/`open_existing` at lines 124–167 and retained `__init__`/`create_new`/`open_existing` at lines 229–331. An outer acquisition distinguishes an inner call that has not returned from one whose owner it has received. Closing the outer key owner does not, by itself, certify an unreturned retained child: that requires the child's valid acquisition evidence. A failed child close leaves the partial child reachable through nested private evidence, rather than relying on garbage collection.

Provider close at lines 169–181 independently attempts retained and key close. Retained close at lines 332–337 retains its connection field when close raises. Each field is cleared only after that close returns. A close that took effect and then raised is conservatively unresolved. The cure adds no automatic close retry or reconstruction of a failed installation.

Exclusive creation and directory synchronization at retained lines 95–116 preserve created files, distinguish fsync failure from descriptor-close failure, and do not repeat an ambiguous descriptor close. Nested descriptor debt prevents an acquisition-complete certificate. Existing open-only paths still use mode=rw and refuse missing files; explicit genesis/create remain explicit.

Genesis at provider lines 853–932 also cleans up any store owner it acquired. Its immediate acquisition body captures its primary failure before cursor finalization, records a secondary cursor-close error, and preserves an additional PostgreSQL transaction-unwind error. The final private evidence keeps these failures rather than replacing the original store interruption with the last unwind error. The limits on wider PostgreSQL helpers below remain essential.

## Transaction outcomes and independent unwind

Both store transaction contexts now track before-BEGIN, attempted-BEGIN, body, attempted-COMMIT and observed-COMMIT states and delegate independent cleanup to `_finish_store_transaction` at retained lines 116–142. I traced both callers, not just that helper.

The helper attempts progress-handler removal, actual transaction-state inspection, appropriate rollback, read-only-mode removal where applicable, and lock release. Earlier action failure does not skip later independent actions. Observed active state covers a BEGIN that took effect before raising. A failed inspection does not become a false inactive observation.

The outcome claims are bounded correctly:

- COMMIT returning establishes `commit_observed`, even when a later budget check fails. Cleanup cannot relabel that as rollback.
- COMMIT raising after its effect, with the connection inactive, remains `unknown`; no fictitious rollback is issued.
- A still-active transaction after a pre-effect COMMIT failure receives rollback. `rollback_observed` requires both a returned ROLLBACK and an inactive-state observation.
- ROLLBACK raising after its possible effect remains unknown and records its failure, even if a test can separately observe that the transaction is already inactive.
- No-BEGIN plus an inactive observation can establish `no_transaction`. An inconsistent active transaction after observed COMMIT records failure without additional mutation.

Transaction cleanup completion is separate from work outcome and from owner closure. An inactive connection with successful handler/lock cleanup can have an unknown commit result. Transaction-scope evidence never certifies acquisition cleanup. Any observed cleanup failure makes the evidence incomplete; even a later owner close does not silently erase nested debt.

The contexts still use the incoming budget/deadline, existing busy timeout, same lock and existing write/checkpoint order. Cleanup is not a new operation budget, retry policy, or hard wall-clock guarantee.

## Judged private caller contract

`acquisition_cleanup_complete(error)` is acceptable for the narrow internal purpose documented in this cut: call it on the exception caught directly from the exact trusted fixture acquisition just invoked. It checks the exact internal evidence class, module issuer identity, binding to that exception object, acquisition scope and a true completion value.

An arbitrary cleanup flag, copied evidence bound to a different exception, transaction/close-scope evidence, missing evidence or an unrelated external error does not establish cleanup. The predicate is not a security boundary against arbitrary code executing in the same process.

Before replacing evidence on a reused non-Exception interruption, the prior exception binding is revoked. If the exception refuses or silently suppresses the new attachment, that stale binding cannot remain a valid certificate. Missing evidence remains unresolved. Cleanup happens before attempted attachment; an attachment failure remains in the raising frame's private traceback locals while the original interruption propagates.

Ordinary failures leave this store boundary as the existing fixed ServiceUnavailable message. The actual message definition in the pinned commands dependency was read. The original ordinary failure and secondary failures remain private evidence, with a redacted evidence representation. The exact non-Exception primary object is preserved within the changed store helper and immediate genesis-body paths. This does not certify every unchanged PostgreSQL caller's exception behavior.

The evidence contains owner references, errors, descriptors and potentially sensitive traceback locals. No new public serialization or logging path is introduced. An integrator must keep these objects private and expose only the existing sanitized outward state.

**A true store predicate is not whole-startup cleanup.** It authorizes no retry, rollback claim, new genesis, reset, PostgreSQL-pool release, global app-claim release or startup-success announcement. False/missing evidence requires retained ownership/debt handling, not presumed cleanup.

## Preserved composition and exact integration limits

I read both complete candidate providers and the relevant pinned originals, not only the patch. Existing declaration validation, synthetic-tenant and active-owner checks, schema checks, purpose/settings identity, path/inode binding, key inventory, retained coverage, readiness receipt, journal and restore methods remain in the composition.

The unchanged restore flow still binds an explicit source under the PostgreSQL control fence, preserves immutable key/retained intentions across rollback, refuses ordinary traffic while reconciliation is pending, verifies the actual committed ready state, and completes the original record in the established order. The cleanup change does not choose a newer source, manufacture ready state, change pending/applied/restored meanings, relax authorization or change a journal/table format. All original CREATE string literals are identical. The restoration document and relevant actual fixture/tests were read as dependency context; they are not replaced by this report.

Independent AST comparison confirms six changed existing provider functions with 53 unchanged. The retained file has five changed existing functions, 34 unchanged module/class-level functions, and eight new cleanup/representation functions. My recursive census additionally counts the unchanged nested `require_current_coverage.left`, giving 35 unchanged definitions under that explicitly different definition. This is a counting-boundary difference, not an unreported source change.

The current 5617 `open_configured` wrapper still replaces ordinary provider errors with ConfigurationUnavailable and its lifespan conservatively retains startup-failed ownership. The new store predicate is not yet carried through that boundary. A separately assigned integrator must deliberately distinguish pre-acquisition failure, failed store acquisition, and failure after a returned owner; preserve the direct trusted evidence and all cleanup debt; account separately for every other resource; and obtain independent review of claim release and recovery. This review neither implements that join nor signs my own 5617 source.

Shared PostgreSQL `_entry`, `_confirm`, restore and rotation bodies remain unchanged. Their broader cursor/transaction cleanup and preservation of primary failures are **not certified** by this SQLite contract. In particular, the immediate genesis-body preservation must not be advertised as a complete PostgreSQL unwind guarantee. These existing limits do not negate the demonstrated source control-flow cure for the unreturned SQLite owner, but must remain visible in later integration and qualification.

The retained restoration document describes its original packet's cleanup dependency and does not itself become an assertion that this successor has run. A future integrated document should identify the selected cleanup successor and the remaining qualification without rewriting the historical packet.

## Prospective test review

All 27 test methods were read. They remain **UNRUN**. TEST-COVERAGE.json lists each method, its line, the intended causal observation and the reviewed limitation. The count denotes source method definitions, not runner collection, passing tests or acceptance cases.

The new class borrows the actual installation setup/install/reopen methods. Those in turn use explicit fictional genesis and the existing PostgreSQL test setup. I inspected the original CommandPostgresTest class setup and the actual db_util implementation: running this suite would start a database and apply migrations, so it is firmly outside this STATIC assignment. No such import or execution occurred.

The SQLite fault proxies delegate to actual connections and place errors before or after real operations; they do not supply database answers. `capture` retains both the caught exception and traceback while assertions inspect the real underlying connection. Closed-handle checks execute a valid statement against that retained raw connection. Transaction tests inspect actual `in_transaction` and row state. A separate thread attempts the RLock, avoiding a same-thread reentrant acquisition that would conceal a leak.

The meaningful cases include:

- Key and retained acquisition after actual connection/BEGIN, with ordinary-exception and clean-reopen controls.
- An unreturned retained child whose close fails while the key owner still closes; one or both owned closes failing; after-effect close uncertainty and preserved owner fields.
- Body interruption and ordinary failure; progress, rollback, query-only, state-inspection and lock-release failures; later cleanup still attempted.
- COMMIT before/after effect, ROLLBACK after effect, and observed COMMIT followed by deadline failure in both store callers.
- Explicit retained creation, fsync plus descriptor-close failures, and an after-effect descriptor close that is not retried.
- Genesis store failure plus separate cursor and PostgreSQL unwind failures, and ordinary/forged/copied/reused/refused-attachment certificate controls.

The tests' explicit later cleanup/reopen actions do not create production retry authority. Shared-database fixture setup, driver/catalog compatibility, actual discovery, timings, operating-system behavior and physical durability remain unestablished. The source supports the proposed causal tests; it is not their result.

The maker discloses 18 methods before production edits, 22 before the genesis correction, 23 before stale-certificate revocation and four later additions. I verified the saved snapshot identities, not historical authoring timestamps. I do not claim all 27 were initially tests-first.

## Identity and verification record

STATIC-CHECKS.json records 34 matching identity rows: 22 rows in the maker output index, eight pinned manifest inputs, and four candidate rows. Repeated paths are deliberate cross-checks, not 34 distinct artifacts. PIN-READBACK.json independently verifies this brief, the maker output-index identity, the original takeover handoff, the full goal and the Card/Vision pins.

PATCH-CHECK.json independently reconstructs each complete final file from the final SOURCE.patch and the two exact original bases or empty new-file basis. All four reconstructions are exact. The preserved per-file early diffs are historical snapshots, as the maker report states; they are not the final patch. Three Python candidates parse without execution. Identity, reconstruction and AST syntax do not establish runtime behavior.

Exact candidate identities:

| Path beneath W/5620/candidate | Bytes | SHA256 |
| --- | ---: | --- |
| packages/spine/triage/command_installation_fixture.py | 61904 | 7ccabdbeea169d29b02283d5b18567d7687482b196d542826e7296cd48ba43ef |
| packages/spine/triage/command_retained_fixture.py | 71298 | 2525bd7339d4f6c2a2a5a789d3064c8c15249cda3e8a2971c868e923380cbed9 |
| packages/spine/tests/test_command_store_cleanup.py | 26703 | ad547db6985d764d04a589acde10598ff7535161995f7157f524a9ac1964f4c9 |
| docs/fictional-command-store-cleanup.md | 7601 | b381ae67e3932ebc3c859706d13c0e3777aa2818ca5a0b1360bd72682bc2f039 |

Fresh Card marker-exclusive span: 3,212 bytes, SHA256 e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a. Vision opaque bytes: SHA256 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21. The takeover handoff remains SHA256 7a44a2fe1ff223a069ff71f40a067742cd9a39f5c7b8b32a9d013355699a0d15.

READ-PROVENANCE.json distinguishes whole reads, relevant excerpts, inherited orientation and identity-only material. The initial checkout lookup for test_triage_commands.py was absent; the admitted 5610 manifest supplied its actual frozen 5587 source. Truncated parallel display of the early diffs/restoration document was repaired by direct complete rereads. Neither issue was a source or service refusal.

No target import/evaluation/compile/test/helper/scanner, SQL/database, native execution, process inspection/probe/signal, provider/network/browser/build/install/host/account/spend/public act occurred. No protected/hidden/sealed/founder/DOSSIER/ANSWERS/sheets/.env/vault/prompt-content access occurred. No receipt, source adoption, canon edit, commit, push or merge occurred.

## Handback

Preserve this original and the frozen maker packet. Root may use this bounded ordinary judgment as one review input, obtain the separately independent bypass judgment, and assign the exact caller integration under existing scope. Later execution requires its separate prerequisites and authorization, with these actual-store tests and relevant unchanged installation/restore suites followed by integrated runtime qualification. No passing test, complete startup acceptance or whole-platform completion is claimed.

**STOP at handback.** No automatic next task or firing is authorized by this report.
