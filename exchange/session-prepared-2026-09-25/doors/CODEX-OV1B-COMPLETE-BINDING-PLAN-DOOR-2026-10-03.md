# OV1b independent complete-binding plan door

## Verdict and scope

**NOT READY FOR WITNESS SOURCE AUTHORING.** Six finite contract issues below need a literal successor/addendum and a different review. They do not require a new founder fork or a new architecture. The selected protected-claim road is credible; this verdict concerns the incomplete contract that its implementation and independent witnesses would otherwise have to invent.

T0/off-cliff, independent report-only review. Requested worker: GPT-6.1 Sol High; no serving telemetry is available. F authored the plan and remains separate from this checker; B owns future independent witnesses. No product, witness, migration, runtime, import, database, container, network, provider or paid action occurred in this review.

Subject: investigations/CODEX-OV1B-COMPLETE-BINDING-PLAN-2026-10-03.md, **36,314 bytes**, SHA256 **ceb3be0371216fa6ec447a7c498b721e62f27a0e5c46474e70f6204ba75a5aee**. The full 183-line subject was read, recovering the initially truncated middle and tail in bounded spans. The completed finite OV1 witness source door remains separate and unchanged.

PR294 supports preparation and independent challenge, not acceptance of OV1b. PR225 C16 requires actual claim/input/outcome correspondence on every finish, including all writers, retries, failures and concurrency. A protected claim token alone cannot discharge that duty. The plan correctly preserves it and correctly rejects an id-only report FK, caller hash, stale rolled-back payload or guessed legacy correspondence as proof.

## Finite findings and required cures

### OB-F1 — P1: exact poison retry lacks an authoritative not_before input

Plan line 61 returns claim_id, overflow_id, payload, priority and enqueued_at. Line 62 requires expected_not_before as well. No authoritative producer of that value is defined. Historical damper.py:533–541 also omits it from the selected row. It cannot safely be invented from NULL, a later unlocked reread, or process defaults.

**Consequence:** the independent poison interleaving cannot know which exact admission deferral it must compare, and a builder can silently weaken the promised full-input comparison.

**Finite cure:** include not_before, including an explicit SQL NULL, in the locked claim result and in every returned fresh claim shape. Freeze the Python forwarding tuple and exact comparison semantics for all six source identity/input fields. A later unlocked observation is not the original claimed value. Freeze BUSY, INPUT_CHANGED and ALREADY_FINISHED result shapes without payload echo. Exercise non-NULL/NULL deferral and a same-id deferral change after rollback alongside the existing payload/priority/time changes.

### OB-F2 — P1: the unchanneled sweep has no literal protected acquisition API

Line 93 requires a protected claim for the existing sweep, but line 61 supplies only a channel-selection entry with ordinary lane/not_before eligibility.

Actual historical _UNCHANNELED_CLAIM_SQL, damper.py:1112–1116, selects active source_channel IS NULL rows by enqueued_at, with FOR UPDATE SKIP LOCKED. It has **no not_before filter and no lane sort**. worker.py:139–143 invokes this sweep before/outside channel headroom; the actual sweep:1119–1175 owns the raw dead-letter transaction.

**Consequence:** overloading the ordinary channel query with NULL equality can select nothing; inheriting its not_before/lane rules can strand or reorder the exact poison cohort. Either fails the incumbent behavior while a report-path witness can still pass.

**Finite cure:** name the exact separate entry or explicit acquisition mode. Freeze NULL-channel eligibility, enqueued-only ordering, no not_before/headroom/advisory prerequisite, SKIP LOCKED behavior, complete authoritative result tuple, and the same protected claim/dead-letter finish rules. The witness must discriminate deferred unchanneled input and competing lanes, and preserve the raw input rather than manufacturing a valid channel. This adds an interface for an existing writer, not a new sweep.

### OB-F3 — P1: the quarantine guard would exclude incumbent paging

Line 54 permits only named reconciliation fields and governed QR1 scrub on a bound dead letter; the writer table:88–98 omits the existing pager.

Current main paging.py:232–234 selects unpaged, unreconciled quarantine. Its actual _page:288–293 sets paged_at from NULL in the page/stage transaction. The historical migration 0101's prose that paged_at remains permanently NULL is superseded by this actual current producer.

**Consequence:** a literal implementation of the exclusive allowed-column rule refuses a legitimate page/idempotence write for a newly bound overflow dead letter. Broadening the entire row to avoid that refusal would instead reopen source/payload/reason rewriting.

**Finite cure:** name paged_at as a permitted incumbent transition and preserve the exact pager transaction and idempotence predicate. Specify its allowed direction without giving paging authority over original source, overflow identity, payload, creation or machine reason. Add the pager to the writer map and require actual page/stage plus paged_at success; attempts to mutate protected source fields in that transaction must still fail. Reconciliation fields and shield_level mutability remain as already specified.

### OB-F4 — P1: pending card/receipt cardinality is not a complete state contract

Lines 42–44 define CLAIMED and REPORT_READY, but line 63 creates and records a card without a distinct state or an explicit card_id-is-NULL, once-only condition. Line 64 explicitly rejects repeated report creation; corresponding card and receipt repetition/overwrite rules are not literal. “Legal step/state” at line 70 does not supply those missing predicates.

**Consequence:** two card creations while the claim remains CLAIMED can mint an orphan and overwrite the registered card, leaving a final row that satisfies the stated final cardinality. A repeated receipt creation can similarly leave an unregistered duplicate. Final-state non-NULL counts do not prove once-only production.

**Finite cure:** freeze the exact transition/cardinality table, either adding CARD_READY or using explicit nullable-field predicates. State the allowed IDs in every pending state, once-only card/report/stage creation, rejection of replacement and repeated creation, and prohibition of a dead-letter finish after any report-arm artifacts have been registered. Freeze the successful return IDs/statuses used by Python. A refusal must leave the transaction's prior state intact or roll back the attempt as specified; it must never leak an orphan committed artifact. Independent controls must repeat each guarded creation and attempt both arm switches.

### OB-F5 — P1: EMPTY is undefined in uncertain-commit recovery

Line 68 groups EMPTY/ACTIVE against completed outcomes and LEGACY_UNVERIFIED. Line 106 specifies completed, active and unknown/unavailable, but never maps EMPTY. Line 119 permits maintenance to remove the old finished queue while retaining its transfer/outcome.

**Consequence:** a caller can treat a missing queue row as “not committed” and replay an uncertain transfer even though a retained protected outcome exists; another caller can treat absence as success. Both readings fit the unfinished interface.

**Finite cure:** freeze the lookup precedence and exact status/result matrix. Read the retained tenant/overflow transfer identity even when the queue is absent. A committed v2 outcome returns its actual stored IDs without replay. ACTIVE requires positive evidence of the exact current active row and permits only a fresh guarded claim. Known attempted identity with unavailable/inconsistent linkage is explicit unknown/refusal; missing/foreign identity must not leak another tenant's existence. Define EMPTY's distinct non-replay meaning or remove it. Cover queue-removed/transfer-retained recovery, truly absent identity, unavailable lookup, legacy outcome and inconsistent metadata. No recovery may reconstruct words or create an outcome.

### OB-F6 — P1: envelope birth and later binding protection need a literal contract

Lines 65/80 require the receipt's salted commitment to match the actual report/card-scoped envelope. Line 54 protects bound reports, staged receipts and dead letters, but does not name the envelope's person/class/card/salt linkage or its permitted later mutation. Line 86's ordering names an envelope but no protected creation/registration entry. Reusing the existing normal producer is not by itself a direct-SQL protection.

The admitted historical ensure_envelope:18–41 can return an existing unshredded envelope for tenant/person/class/card, or create one. content_commitment:44–46 is SHA256(raw salt bytes concatenated with UTF-8 narrative), with alg sha256-salted-v1 and hexadecimal digest. Current 0007:151–173 declares the envelope linkage/key columns, uniqueness and tenant RLS; those constraints do not make the fields immutable. Current 0116's ordinary runtime UPDATE grant covers spine tables. 0021:57–58 is a narrow console read grant, not a write guard. No current broad writer/trigger absence claim is inferred beyond these admitted definitions.

**Consequence:** without a specified birth/linkage rule and later guard, matching a caller-created or later rewritten envelope does not establish the claimed actual protected source/receipt correspondence. A post-finish salt or card/person/class reassignment is not addressed by the report/stage guards.

**Finite cure:** freeze who creates/selects the envelope for the fresh guarded card, which exact envelope identity/fields are validated, and the once-only relation to the actual receipt. Name immutability for the bound linkage and salt/commitment metadata, or cite the exact existing guards the implementation relies on; preserve only explicitly named lawful shredding/rekey/retention transitions. Freeze the existing salted algorithm/encoding/result shape, including actual dek_ref and salt_commitment linkage. Do not invent a new payload fingerprint. Require forged/reassigned/mutated envelope and legitimate retention controls. The gap is in this plan's explicit binding contract; this review does not claim an exhaustive absence of existing code writers/guards.

**Reachability correction:** current _validate:441–475 and historical _validate:451–485 have identical complete source text. They reject empty/invisible-only content before normal admission. Therefore intake_report's falsy-content no-envelope arm is not a demonstrated valid queued-report defect. Preserve that arm for ordinary non-queued intake; a malformed empty queue input must follow the specified typed validation/poison contract, not be silently admitted as a report. No new empty-content case family is requested.

## What is supported, and what remains a later source obligation

The plan correctly selects database-issued transaction/backend-bound claims, derives report identity and source fields from locked input, forbids caller report/card/payload substitution, and retains raw input until atomic finish. Tenant-coherent keys, protected result origin, fresh result production, FINAL guards, and deferred validation of current rows are necessary together. Per-row commit boundaries preserve earlier unrelated successful rows; no failed quarantine, report, receipt or finish is a successful drain.

Its strict typed poison boundary is the right constraint. Binding/privilege/schema/connection errors cannot become dead letters. Actual _drain_locked nests transaction contexts under arrival/worker outer transactions, so product source must show the intended rollback/savepoint and fresh claim boundary; “fresh transaction” must not be inferred solely from entering another conn.transaction() block. The independent witness must capture actual row/input/transaction outcomes, not equate a callback or caught exception with them.

The Unicode contract is sufficiently specified at the semantic plan level: exact Python strip plus visible's isprintable/non-whitespace predicate, existing provenance keys, missing-time-only fill, parsed occurred_at instant, actual desk received_at and upward lane floor. The emitted Unicode ranges, runtime compatibility check and database digest primitive remain unbuilt artifacts expressly required before actual source acceptance. Their lack of installed evidence is not a separate plan defect. Compatibility must fail closed and exact independent boundary cases must discriminate the implementation.

Privileges are an implementation acceptance boundary: show effective role/function ownership, removal of overriding table and inherited grants, PUBLIC/default EXECUTE treatment for every private and public entry, fixed search_path and no runtime SET ROLE. Current 0116's broad grants/defaults are not proof of safety. Runtime direct SQL and function calls must be tested under the actual non-owner role; owner fixture success cannot substitute. Existing tenant-GUC trust is explicitly retained and does not authenticate a hostile owner.

Later staging folding/pruning is permitted by lines 45/54/119. Freeze initial finish/commit validation against the actual staged receipt, then show that lawful folding/bookkeeping/pruning does not cause outcome lookup to forget the committed protected relation or demand a permanently live staging row. The actual product/source door must prove the chosen phase-aware checks and maintenance interfaces. This report neither invents an events/proof recovery engine nor claims correctness of unread fold/verifier code. Known outcome identity is not renewed proof of retained narrative or a universal history certificate.

QG integration must use actual witnessed operator identity for quarantine reads/reentry; the historical unauthenticated W1 route fixture cannot supply that evidence. EM2 must retain the normal producer's upward floor and real overlay/hit/version path, with internally coherent receipt/report/card outputs; this lineage design is not an independently proven lexical policy engine. QR1's actual report-making/scrub transaction and the capped new-queue eventual handoff remain owed. Reconciliation must not require a forever-open dead letter, overwrite the original machine reason, reactivate the old claim or clear content merely because the new response is queued.

Legacy handling is truthful: intact active input can enter prospective v2; scrubbed, unproved historical finishes remain LEGACY_UNVERIFIED. Matching IDs, counts, timestamps, old owner fixtures or a same-campus report cannot backfill correspondence. First-main preflight and stop-old-writer deployment are real later obligations, not a source-derived database census. OV2 render, OV3 age-qualified maintenance, OV4 age and physical retention obligations are not promoted by this plan.

## Independent authority-record check

Read the complete C/exchange/FOUNDER-RELEASES-Q33-Q35-Q38-2026-10-03.md: **19,599 bytes**, SHA256 **6ca67f92ee3532b89c527cb74c055088a0062a2d5e48a411e77eca0bfe76314c**.

It faithfully records the live instruction selecting the FIRST recommendations for all five questions and resuming at the paused point. The scopes remain distinct:

- Q36 permits bounded fresh metadata/fetch and clean fast-forward synchronization, with no direct main push, force, deletion or gate bypass.
- Q37 permits the five named public reads solely for DL1 qualification. Consumption/runtime follows independent fictional-fixture/environment/import qualification; the one new isolated PostgreSQL resource and exact checks/normal landing retain their stated boundaries. It is not blanket held-source or OV1b runtime authority.
- Q35 permits only the original F maker's exact GS retry and prescribed verification/local commit; a new refusal stops again.
- Q33 permits only original B's exact retained LED save at the specified path/identity, without transcript access, reconstruction or substitution.
- Q38 permits original B's exact direct historical RA1 report save and ordinary backup; corrections remain separate and saving does not accept its superseded legacy assumptions.

Historical question text is explicitly distinguished from current source readiness. These selections end the work pause; they neither prove attempted actions successful nor accept a package. The record accurately retains cost parked, privacy/private/transcript, provider/paid/real activation, sealed, deployment and unrelated holds. No new automatic-review refusal occurred in this review. DL1 qualification is a separate next assignment requiring root's exact brief.

## Evidence identities and stop

The fixed historical builder used for the admitted historical reads is 985fec6261d7caeb23a35f2f5d65fd6588fa0039. Actual whole-blob identities used for the load-bearing source checks are:

| Repository-relative source | Basis | Bytes | SHA256 |
|---|---|---:|---|
| packages/spine/intake/damper.py | historical builder | 82,622 | 1d932d7914268b1ca9543e63082c52e33be49deb28270239eaa850f2934e04ea |
| packages/spine/intake/worker.py | historical builder | 13,484 | 4088d6f27159c48538ccd020e3bd36f6827795564ed9731b6a72c92bdeb0bdd3 |
| packages/spine/intake/intake.py | historical builder | 9,666 | a824b638ede717a63996de2ae8636d4e2e7bf4467bdc7edb4ad92898928b2844 |
| packages/spine/store/envelope.py | historical builder; admitted 18–46 | 10,417 | ff55ac9dd6558a7230a49b770bcba06852ba469488015bc803adb26aae2e3382 |
| packages/spine/reasons.py | historical builder; admitted 94–102 | 5,974 | 0ff984fe38264793bc4f9cba3f7ed12436f51ab33514a0abfda49aa7f90e411f |
| packages/spine/paging.py | origin/main; admitted spans | 16,774 | 48f60d0db8489b607fa2e5a8b6ab0ab7754257ca79530c3425e0679917fe8a95 |
| packages/spine/intake/damper.py | origin/main; complete _validate 441–475 | 78,102 | 27ccc8febd7da386d3a5915c40009f9c81243988927bc394c6cd2f7de51f9a7a |
| db/migrations/0007_retention_and_residue.sql | origin/main; 151–173 | 11,927 | 3cf852bc440ea536972ea7842d81624c50473fa2755d742f747d579b10bfbf92 |
| db/migrations/0021_shred_from_the_record.sql | origin/main; 1–58 | 5,810 | d09946a123862d782f3092e3c7461298a28f48eec4f7f91c44034c1f68b239e7 |
| db/migrations/0116_the_role_that_rls_binds.sql | origin/main | 4,177 | fb19c3d250818312d4330a78f65c504916b5513a204bd88b5cf92d701e9aebf4 |
| db/migrations/0006_approvals_and_projections.sql | origin/main; 181–189 | 10,667 | cd65ffbe716555752233d11970f69cfe13b6693a7e26cb0db136cea2f3ab32bd |
| db/migrations/0101_the_quarantine_learns_who_put_a_report_back.sql | origin/main | 8,435 | e0abea1ed745d4f62acf865638225db7758beef0102e8dae3f4cc2dce0364107 |
| db/migrations/0110_one_dead_letter_per_destroyed_report.sql | origin/main | 5,676 | 74a5c599931fd9c0526759e337134b589e265a8977b4808c3dc3c7b5da9c6728 |

Read scopes are the exact admitted definitions/spans; whole-blob hashes do not imply an expanded source audit. Previously completed historical/finite-door reads are retained, not rerun. Git object reads disabled lazy fetch and protocol access; no synchronization or network action was taken by D.

**STOP.** Freeze this independent report for root review. Resolve the numbered contract gaps in a separate literal addendum; preserve the original plan. No product or witness authoring, runtime, status promotion, migration, integration or landing follows this verdict.
