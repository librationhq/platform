*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# PR59 ordinary independent review — delivery receipt recovery

2026-09-28. Checker: door4645, nonbuilder, GPT-6 Astra high. T2 fictional database delivery/proof correctness; report-only. No agents spawned. Source-first review, independent isolated historical red, final affected checks, and one separately authored boundary test with two schedules.

## Verdict and exact boundary

**SAFE for the bounded PR59 local candidate at `2e140b58cd1e5432bf1260c780740799262f2356`; no blocking source finding in the reviewed scope.** Same SMS delivered/failed receipts are primary identities after completion. A delivered identity can now finish the existing queued-sibling cancellation transaction after the primary delivery fact was already committed. It does not repeat the primary move or primary event. Current queued siblings are eligible; an at-wire sibling remains untouched. The witness-first tests reproduce the old non-recovery defect against the exact historical two-key-only production source, then pass against this candidate.

This signature is neither a landing nor a capability/ledger/register admission. It is not full AC3, a full oracle, Stage1 replay, real delivery, provider authentication, external anchoring, whole-request atomicity, or automatic recovery without another receipt invocation. The original refused PR58 candidate and its evidence remain refused historical evidence. No source correction was made by this checker.

Base: `66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1` (R9). Final tree: `e2dcebb6c6c61ee819e8a638e0d8f62f0fd97bb1`. W3 `~/.codex/worktrees/records-part14/Libration AI Platform` is clean on `codex/delivery-receipt-recovery-door-4645`. Previous namespace, R9, stage2 and refusal refs were preserved. Runtime worker4645/port10146 is released; seven acquired container IDs and their seven actual volumes were positively absent at their respective closures. Last name-absence/port-free result: `2026-09-28T10:24:56.460318+00:00`.

## Inputs and independence

The entire assigned brief, exact final diff/new model/new test module, relevant production control flow, database fixture helper, and relevant retained SendWorker/CascadeCancel/NoticePage controls were read before the new maker account. The complete final maker account was then read, including its appended distinction between staged events and external proof. Mechanically verified all 27 entries in its authoritative final manifest. I do not claim that every line of every old test file was manually read; the complete old test files and migrations were compared by immutable source bytes.

Exact input receipts:

- Brief `scratchpad/briefs/delivery-receipt-recovery-DOOR-4645.md`: 5,406 bytes; SHA-256 `0ac648b88d68de230c95833497ecbe077dce29936dbfad055f6a453370792527`.
- Maker `scratchpad/makers/delivery-receipt-recovery-MAKER-4650.md`: 19,715 bytes; SHA-256 `19d5468540225faea537a5792f61bb769643b2c4c157bd38ee137dbe726a4088`.
- Authoritative maker `delivery-receipt-recovery-MAKER-4650-artifacts/manifest-final.json`: 8,392 bytes; SHA-256 `32ae29de85319d5632d2e8ee85672f81179138dca8580c01adc2b3587f78ed47`.

The initial maker report/manifest remain historical: its 18,246-byte report prefix, SHA-256 `ed4a8df4c6b6f0902b041fe0eaee2c54d1e7138d3246538dbe17ccb08abb2ffa`, is retained under `report-before-staged-proof-qualification.md`. The later qualification was appended, not silently substituted into the old digest.

Maker measurements (three reds / 15.885s; final 84 / 111.625s; its lease closure) are maker evidence. My distinct measurements below supply this ordinary signature. No root bypass outcome is represented as my own runtime result.

## Source, derivation and conservation

Exactly three commits, four changed/new paths, 573 additions and 3 deletions relative to R9:

| Path | Added/deleted | Final SHA-256 |
| --- | ---: | --- |
| ARCHITECTURE_MAP.md | 3/1 | `6070d81b26e92f2b1f2cd539e424d91c33147ad7cb5dd1bb469ca3b8be68c073` |
| packages/spine/notify/send.py | 19/2 | `02b3b637afced7202cd0695abfa5a2b95429893c85129cdb56e9324e658a73ec` |
| packages/spine/tests/delivery_receipt_model.py | 53/0 | `5dc37bce25f19c40447d8321bf578c06b866c5881a870b8787cf21c668cd9725` |
| packages/spine/tests/test_delivery_receipt_matrix.py | 498/0 | `c464b9f85688558b8ea3b81043d57286d46fdbc62f7c2a6fa3217c2e38439afc` |

`91b29587481936fd17f5983b4c686d94d83c89c1` introduced the positive witnesses while production remained R9. `fab50cd56a2703dc4ed8c9f3385b619ea7f86d73` then installed send.py byte-identical to refused `e676fb82bc8238feb1aa0bac975b8d278de42829`. Final `2e140b58` adds the recovery control flow. Witness/model bytes are unchanged between the new witness-first, isolated-red and final commits. All three new commits have Codex Author and Committer, with recorded basis/session trailers; that metadata is not by itself an admission.

Relative to R9, production adds the two SMS identity keys `(sms, delivered, carrier_delivered)` and `(sms, failed, failed)`. Relative to e676, the only executable AST addition is the carrier-delivered identity `break` before the existing identity `return`. Removing just that `if` restores the old function AST. Other production definitions are unchanged. Existing sibling cancellation SQL and its transaction/event block are byte-identical; there is no duplicate SQL, new state, migration, permission, transport, timeout, authentication mechanism, historical cutoff, or changed late-contradiction policy.

The audit enumerated 1,467 R9 paths and 1,469 final paths, with 1,465 old paths unchanged. All 164 existing spine test paths, all 126 migrations, and all 14 Stage1 source bindings remain byte-identical. Each of those binding hashes also matches its declared value. The audit includes complete paths/hashes and preserved refs, not only these totals.

The independent model's executable AST is preserved from PR58. All ten useful positive PR58 test method bodies are retained exactly. The sole removed PR58 method is `test_interrupted_cancellation_is_explicitly_not_repaired_by_identity`: that was the unadmitted passing requirement for the known defect. Three positive recovery methods replace that requirement in the new candidate. It is not removal of an incumbent R9 check. Original PR58 four-commit history, refusal, earlier fixture/selector failures and account are retained; no history was rewritten.

Prior PR58 evidence remains qualified: its first mixed attempt included fixture mistakes; its corrected original red established missing identities; its later command had 80 passing tests plus one wrong selector and therefore exited nonzero (81 reported), followed by a separately correct census selection. Those are historical maker results, not retested here and not relabeled as clean runs. PR59's isolation below is a new, correctly selected witness of a different missing recovery behavior.

## Why the control flow is sound in this scope

`record_dlr` resolves exactly one provider reference in tenant context, then uses the existing bounded re-read/CAS loop. A completed carrier-delivered identity exits that loop without `_move`, entering the same conditional cancellation transaction that follows a newly successful delivered move. A failed SMS identity and email identities still return. Email complaints retain suppression before state validation; missing, malformed or wrong tenant context and missing/ambiguous receipt selection remain refused. A late failed receipt contradicting carrier delivery remains a loud refusal.

The cancellation update selects the same tenant, notice and recipient, a different channel, and only the currently queued state. Its `RETURNING` rows are the source for cancellation events in that same transaction. Concurrent retries can therefore find zero changed rows after another retry wins, rather than stage a duplicate event. Primary accepted_at/updated_at/detail and state-event history are not rewritten by the identity. The unchanged schema and at-wire guard remain responsible for legal state edges.

The unit deliberately queries current queued rows. A matching queued sibling created after the original delivery fact is cancelled on a later retry; no invented creation-time cutoff appears. Conversely, the independent boundary below advances a queued sibling to sending between failure and retry and confirms it is left unchanged. A narrow recovery transaction is atomic with its own staged cancellation events; the earlier primary transaction and later cancellation transaction still are separate.

## Independent finite model and final observations

I compared all 64 cells against a separately written literal channel/origin/event expectation, not values scraped from `_DLR_MOVE` or migration edge tables. The axes are two channels, eight admitted store origins, and four receipt words. The actual retained final observations agree with the separate expectation: 12 admitted cells, comprising seven state moves and five primary identities; 52 refusals. All eight email complaint origins acquire endpoint suppression, including five whose primary state change refuses. SMS complaint cells suppress nothing.

These are 64 admissible store-fixture origins, not 64 organically reached provider histories. The separate fake send tests actually invoke the existing send path with fictional adapters: accepted SMS reaches gateway_accepted, accepted email reaches dispatched, explicit refusal reaches failed, and ambiguous transport reaches outcome_ambiguous. Those six observations distinguish fake organic outcomes from direct state seeding. Two completed SMS organic-replay observations show one first primary event and zero replay events. Four-call same-word delivered and failed races each return all four answers with one primary event. Four-call recovery returns all four answers with one cancellation event and no second primary move.

The full final log contains 95 structured observations: 64 matrix; 3 completed sibling origins; 2 organic replay; 2 durable interruption; 1 concurrent recovery; 6 fake sends; 1 legacy null-anchor; 3 tenant refusals; 1 sequential positive recovery; 1 later current-queued sibling; 2 same-word concurrent cases; 6 store refusals; and missing, ambiguous and foreign receipt controls. Whole raw observations and a compact semantic summary are retained separately. Successful assertions include whole-row/event comparisons where the tests promise identity, acceptance-clock preservation, cancellation isolation across recipient/notice/tenant, and repeat no-ops.

`event_staging` is the measured event store here. Primary state events, cancellation events and channel_suppressions rows are different records. The tests' historical use of “seal” does not prove folding into a sealed export, receipt inclusion, external anchoring, TSA validation or full M5 completion. The maker's final appendix correctly retains this boundary.

## Independent execution and exact results

The scratch runner executes unchanged test source against exact candidate production, except for explicitly bound historical send.py in the red phase and the separately described boundary fault. Environment: Python3 local runtime, `SPINE_TEST_WORKER=4645`, `PYTHONDONTWRITEBYTECODE=1`; no dependency changes. Exact wrapper arguments are `python3 .../owned_runner.py red`, `final`, and `boundary`, with complete stdout/stderr in the corresponding `*-full.log`. Each `*-result.json` binds selectors, source, environment, count and measured duration; each `*-ownership.json` retains every actual Docker argument, result, migration-stdin hash, ID, Created and volume record.

| Run | Count and outcome | Measured duration |
| --- | --- | ---: |
| Exact fab50 send.py isolation, three positive recovery methods | 3 tests, 3 expected assertion failures, 0 errors; exit 1 | 15.635s |
| Exact final affected modules/classes | 84 tests, 0 failures/errors; exit 0 | 112.199s |
| Own cancellation-transaction-refusal boundary, two fresh schedules | 1 test, 0 failures/errors; exit 0 | 15.452s |

Red uses a separately retained immutable source copy SHA-256 `d52ff2bae197bb8c13bcb176f696cbb3d9b85282a83f860e495f5d0537fe6e1c`, imported under an alternate module name and assigned only to the matrix's `send` binding. It does not switch or modify checkout bytes. Current positive test bytes equal the witness-first bytes. Its three methods are `test_retry_recovers_only_same_notice_recipient_queued_sibling`, `test_concurrent_recovery_cancels_once_without_second_primary_seal`, and `test_retry_uses_current_queued_sibling_without_inventing_a_time_cutoff`. All fail on queued versus endpoint_suppressed at the expected recovery assertion, not fixture setup or missing SMS identity. The concurrent historical observation has all four calls returned, no cancellation event, and the sibling still queued. Primary durability is observed after the actual move. Assertions after the first failing assertion were not executed and are not claimed as red measurements.

Final selection is the complete `test_delivery_receipt_matrix`, `test_send_worker`, `test_cascade_cancel`, `test_notice_page`, `test_suite_integrity`, plus the correct `test_tenancy_guard.CensusDetectionTest`. The 84 tests include 13 new matrix methods and 71 existing tests. Runtime logs retain the deliberately injected NoticePage ReadOnlySqlTransaction traceback: the corresponding test passes because the page remains served when recording fails. Expected webhook refusal messages, an ephemeral local session-key warning and a library deprecation warning are also retained, not hidden as unexpected test failures.

Own boundary `Boundary.test_cancellation_transaction_refusal_then_current_state_retry` reuses only the candidate's fixture seating/read helpers and writes its own scenario/assertions. In two fresh notice/recipient cases it patches `_seal` to raise only at literal `delivery.endpoint_suppressed`; the real primary `_move` and its event complete first. A separate database reader confirms durable carrier-delivered primary plus exactly one primary state event, while sibling cancellation rolls back and leaves queued with no cancellation event. This is an injected Python exception at the existing transaction seam, not an actual killed process or a new database rule.

In the first schedule a lawful retry cancels the still-queued sibling with exactly one cancellation event, leaving the whole primary row unchanged. In the second, the sibling is lawfully moved to sending before retry; retry preserves its entire row and adds no cancellation event. Both schedules record both subsequent caller answers as returned and a further repeat as unchanged. The injected-fault payload, separate-reader rows, primary/cancellation events, all answers and comparisons are in `boundary-full.log`. This independently checks a later failure point than the maker's interruption immediately after the primary move.

## Resource ownership and closure

The lease was preflighted with exact name absence, successful local bind of 127.0.0.1:10146, and an already local image. Actual image ID: `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a` (Linux arm64 PostgreSQL18 image). No pull/install occurred.

My runner is independently authored synchronous operational bookkeeping. It substitutes explicit desktop-linux context, `--pull=never` and the already inspected immutable image ID; fixture exec targets use the captured full container ID rather than its mutable name. On fixture cleanup it verifies exact ID+Created, name and mounted volume identity before removing only that acquired ID with volumes. An initial cleanup with no owned resource is a verified absent-name no-op. Migration input, test bodies, database settings, ports and ordinary readiness loops are otherwise unchanged. Maker's sampling observer was read as operational context and is not my semantic oracle.

Each created ID was captured synchronously immediately after Docker returned it and before the fixture continued. One red fixture, five final fixtures and one boundary fixture were closed. Full ID, actual Created and actual volume names plus positive absence responses are recorded in `resource-release.json` and raw ownership logs. Closure verification distinguishes “no such object/volume” from daemon errors. Final exact name absent and port bind succeeded. This establishes ordinary completion and closure of these assigned resource lifetimes; it does not qualify namespace supervision, total host descendant absence, arbitrary CLI hang recovery or global timeout containment. All three runner processes exited. No new runtime probe was made after release.

## Static checks, checker errors and evidence treatment

All five `evals/check_landing.py` checks pass for exact R9→2e140: sealed paths, append-only, trailers, declared digest checks and person-data scan. `tools/archmap.py --check` reports byte-equal regeneration. `git diff --check` passes. Complete outputs and commands are retained. This is not an unchanged full oracle, fixed-apply harness or stranger replay.

Two checker-only evidence-processing mistakes are preserved. Original `audit.py` failed by iterating the final manifest envelope instead of its `entries` array. `audit-v2.py` changes only that envelope selection; all source/conservation/model/manifest/static checks then completed. Original `summarize.py` mistakenly expected a channel_suppressions insertion to add an event_staging row in email/queued/complaint. The observed primary event delta is correctly zero while suppression delta is one; source and original tests separately express those records. `summarize-v2.py` changes only that extra expectation term and verifies all 64 actual rows against the independent literal model. Neither error caused a product edit, test weakening, runtime rerun or erased failed evidence. Original scripts and explanatory failure companions remain. Initial broad display truncations were addressed through bounded source reads and parsed companions; no claim rests on treating truncated output as complete.

## Limits that remain attached to SAFE

No full AC3 claim: exhaustive ordered pairs, every guard, 1,000 valid sequences per channel, exact twelve mandatory conditions and upward-coercion coverage remain owed. Twelve admitted matrix cells are not those twelve conditions. This review does not invent a missing authoritative enumeration or promote partial coverage. The matrix, finite races and selected old tests are useful measured subsets.

Recovery requires a subsequent invocation and the existing database permissions/context. Completed primary state is not proof that sibling work already completed; that is the defect corrected. No whole-request transaction, outbox retry scheduler, receipt authentication, provider adapter, real campus send, hard/soft bounce policy, new timeout, historical cancellation cutoff or late contradictory receipt policy is added. Store-origin fixtures and owner-connected PostgreSQL tests are not a new app-role/RLS or hostile-server qualification. The tenant guard observations are the library's missing/malformed/mismatch refusals. Local fake endpoints are fictional. No external provider, anchoring service, held-lane exercise, namespace runtime, full oracle or replay was invoked in this lane.

The signature covers this exact three-commit unit on R9 only. Later composition and the parent's full oracle remain separate decisions. Old source refs/refusals and maker qualifications remain intact. No canon/register/ledger/status or remote action occurred.

## Artifact index and stop

All companions are under the absolute directory `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/delivery-receipt-recovery-DOOR-4645-artifacts`.

`manifest-final.json` binds this complete report and every companion (excluding itself). Key groups: `source-audit.json`, exact source/PR58 diffs, maker verification/input receipts; original/corrected audit scripts and failure; own runner and boundary source; all red/final/boundary full logs, results, image and ownership records; isolated old production copy; final observations and semantic summary, original/corrected summary scripts and failure; static check logs; resource-release and final-source-release records. Raw outputs remain raw; extracted summaries are separately named derivatives.

Clean source was independently checked again after evidence summarization. Lease released, no background run pending, no further runtime planned. **Explicit stop: return this bounded ordinary account to the parent and await a new brief.**
