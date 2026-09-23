# Independent dispatch recovery review two

15 September 2026. **REFUSED for the submitted recovery composition.** The known strict authorization/event-timing failure remains controlling. An independently reproduced failure also prevents unrelated completed work from reaching the new recovery consumers. The maker's improvements are useful preparation, not completed dispatch, AC-2/AC-10 qualification, a formal door or landing permission. I authored none of the subject and read no other current review.

## Findings

**F1 — P0, preserved known refusal: authorization can lose before the wire while the adapter and dispatch record still proceed.** The actual `post-entry-gap01/results.json` contains three assertion failures and no fixture errors: STOP, supported freeze and token revocation each commit after delivery entry and before adapter invocation; each leaves one call and one `notice.dispatched` staging row. I read the instrument and capture and independently verified that the final `run_send`, `_drive_queued`, `_begin_delivery` and `_move` ASTs, and all dispatch.py bytes, still match that measured source. I did not rerun those three schedules. ARCHITECTURE §5.7 requires zero calls **and** zero dispatch records when invalidation wins. The staging write precedes the provider loop; relabeling it preparation in prose does not cure either obligation. The next version must coordinate the supported invalidation writers with actual provider entry and reconcile the event's timing/meaning without silently changing the contract.

**F2 — P2, new actual integration witness: one refused legacy due record starves independent acknowledgment and debt reporting.** `send.py:1132` catches only `EpochStale` around each notice release; the actual missing-signed-body refusal is a `ValueError` at `send.py:859`. `worker.py:791–793` puts both new consumers after `release_deferred`. In the owned PostgreSQL fixture:

- The healthy control consumed an exact sealed/complete receipt, returned recovery debt and made no new adapter call.
- A separately inserted legacy approval without signed body and one due queued row made **two consecutive `_dispatch` invocations raise**. The unrelated healthy outbox remained `executed` after each; the debt reader was called zero times; the legacy row remained queued; no new adapter call occurred.
- The exact same healthy outbox immediately became acknowledged when its actual receipt resolver was called directly. Its proof and completion state were sufficient; ordering behind the failed release prevented progress.

The legacy fixture uses the existing compatibility helper and ordinary INSERTs, with no disabled trigger, immutable rewrite, replacement performer or mocked refusal. Only the debt reader is wrapped to count calls, retaining its implementation. The refusal itself is correct. The failure is letting one such refusal suppress independent recovery. Isolate record-local refusal from other notices and independent consumers, preserve the offending duty and evidence, and retain infrastructure-failure visibility. Do not broadly swallow database failures or falsely acknowledge the poisoned item. This concretizes the declared poison gap; it does not invent its retry ceiling or paging policy. The outer `beat()` catches dispatch-organ errors and continues other organs, including the chain: **this is not a finding that all folding stops**.

## Exact source and verification

| Subject | SHA-256 |
|---|---|
| Manifest, 61 targets | `7b42a43a07849c2b615136a21bf7278c9830259f9ca036c6aa31339f056d1291` |
| Own four-target delta | `3d06df1aff13bc391a53779a32ad85a266e124cc84372ced6356bf79a6ce3836` |
| Cumulative patch | `52f781afecb02f6c169b9715efac6e590ba72cf98752afaa30cc95db0aa86e98` |
| dispatch.py | `e5a3f61d7ce0159a352c805cf11941c29ca69174693a2910e86380e07287daea` |
| send.py | `50cbaf4b73c191bb7c5fe87fd2b4a786bfc4cfc7d67fce7411d90155d4892430` |
| worker.py | `41a3cc02f0c111732c3a9ac983ca14a212ce0556cafd0299115f810de34e88fa` |
| test_dispatch_recovery.py | `1479119f7d5d654c3a7d3a5f1b301bd51c0cd1240cef37acac5373d9f26b0600` |

All 61 submitted sources remain hash-exact; 57 inherited targets match the shared receipt parent. Both patches reverse to the recorded historical originals and forward to exact candidates with no fuzz/offset. All 57 Python source bodies compile. This is **historical reconstruction**, not a claim that today's live originals are unchanged: the recorded approval-review test original differs after the migration renumbering.

After root coordinated the historical runtime, I used the exact two aliases in manifest `3d62e914820005156ac4139f4bd39b0e67e31367e2348a8a41e3488c3e2dc72f`. The actual source paths, not a fictitious live pathname, are recorded in the 278-input capture. **Two independent PG methods: one pass, one assertion failure, zero errors; 16.847 seconds in unittest (16.934 seconds around execution).** All 278 inputs and 61 candidates remain unchanged. The Python3.12.14 fixture used the pinned local PG18 image, worker4319/localhost9820, no pulls, 1GiB/2CPU/256PID limits and label `dispatch-recovery-reviewer-two-20260915-4319`; label-checked container/volume removal and final absence passed. No new-numbering/P0 integration is qualified.

Two reviewer-instrument mistakes are preserved separately: the first static checker rejected `reject` in a legitimate test filename, and the first runner preparation assumed a listed external wording file was inside the repository. Neither ran a candidate test or established a candidate defect. Versioned successors corrected only those bookkeeping predicates. The actual failing PG test was not rewritten to pass.

## Recovery and trust assessment

The preparation context now owns authorization consumption, initial fanout and its actual INSERT RETURNING staging identity in one transaction; its failure releases only the current per-attempt claimant after rollback. The reaper excludes executed work and uses expiry plus SKIP LOCKED. Notice/lineage → outbox → parent → shared freeze ordering is coherent with the named helpers inspected; the receipt path holds an outbox lock and then performs reads, without acquiring child/parent write locks in reverse. This is a source assessment, not an exhaustive deadlock or multiworker qualification.

The receipt consumer checks exact staging association plus event outbox/notice/approval identity, rather than taking the latest matching event. Pending, quarantine, missing and malformed bindings do not remint work. Its acknowledgment excludes queued/sending/ambiguous rows and requires the recorded terminal/active lifecycle; it must remain an initial-work fact, never delivered/read/protected completion. Later provider callbacks and last-inch duties remain independent. The shared receipt is internal scoped database provenance, not a browser capability or portable proof.

The keyset sweep removes the demonstrated blocked-first-page starvation, but its limit bounds acknowledgments rather than scanned work or time. Repeated whole-history scans, provider duration, mixed READ COMMITTED snapshots, retry/failover, sending uncertainty, legacy reconciliation and actual operator paging remain operational debts. I did not turn source coherence, maker role evidence or a small fixture into load, provider, access-matrix or all-race acceptance. Private underscore helpers must retain their caller's idle-autocommit READ COMMITTED and tenant contract; no new human authorization is inferred.

## Nine proposed diagnostics — independent D10 classification

All nine are **routine factual internal diagnostics**, as used by these exact predicates, under the selected bounded D10 direction. They carry no new notice instruction, recipient disclosure, safety assurance or human decision. “Changed” compares the operation's expected readable row to the current one; it is not a separately proven audit history. These classifications do not enact the initial guard or attribute the words to the founder.

| Exact new text | Actual predicate |
|---|---|
| No dispatch claim is readable in this tenant. | Scoped outbox read returned no row. |
| The dispatch claim changed before preparation. | Locked claim/state/claimant/notice no longer matches the expected operation. |
| Dispatch authority changed during preparation. | Fresh epoch differs from the consumed epoch. |
| The dispatch lease expired during preparation. | The owned executed claim no longer satisfies its final live-lease check. |
| Recovery batch size must be a positive integer. | Bool, non-integer or value below one refused. |
| The dispatch preparation reference could not be recorded. | Exact claimed executed-row reference CAS did not update one row. |
| The notice is unavailable at delivery entry. | Scoped locked notice read returned no row. |
| The delivery changed before this attempt entered. | Locked queued row or its notice/recipient/channel/endpoint differs. |
| The delivery changed before its withholding was recorded. | Withholding CAS did not update the expected queued row. |

The nine texts do not cure F1/F2. Existing warnings and the newly returned acknowledgment/debt fields must also retain their explicitly limited meanings.

## Evidence and stop

`final-verification.json` (SHA `1bff1d057eeffd7a6d15375ef5d24e4fae8c3755d77874dffbde90e47c8e1a33`) binds the actual source/capture preservation and all reviewer evidence. Key artifacts:

- Independent probes: `probes.py`, SHA `148286bc7eb23ffbb024f0b34509199b47865d5a0d9df919c13ba8ff2d612a73`.
- Actual PG observations: `pg-02/results.json`, SHA `e757e79ad2f66fe473681935e555ad30d8a61238377051dc2310aea69c1ef0fe`.
- PG test log: `pg-02/pg.txt`, SHA `efb3afeb5b978c5802604848ce2953fb36cd1bc0bf3eb7aad2339f059475a8b7`.
- Static reconstruction: `verification.json`, SHA `99fa424e3cbc739be35bcee518b27499834bd6bb24ecd39d45105e4877a07aa6`.

T0/off-cliff report and fictional copies only. No product/canon/Git/remote mutation, full oracle, protected scanner, parked-package access, provider, credential, purchase or activation. Q11/Q12 remain deferred, Q13 unanswered and reserved amendments unenacted. The full goal was read; this refusal is ordinary build verification, not the later comprehensive examination. Stop at this frozen review; the maker owns a separately versioned cure.
