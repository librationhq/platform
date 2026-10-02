# OV1b complete binding plan — 2026-10-03

## Decision and scope

Recommend the protected transaction-scoped claim mechanism below, integrated with OV1 before any safe-overflow claim. This is an authored implementation plan, not accepted source, a witness, a migration allocation or behavioral evidence. F is the investigator and prospective separate product maker; B owns independent witnesses; D/root judge the plan and later actual artifacts. Requested GPT-6.1 Sol High; no serving telemetry is available. Design tier T2: losing a queued person's words is the cliff. This save is ordinary report preparation.

PR225 C16:2061 requires every finish to bind its actual claim/input to a durable report or dead letter, including wrong-report, every writer, failures, crashes, retry and concurrency. Its :2084 interim manual route retains words and responsibility; it cannot authorize scrubbing with only a warning. PR294:2949–2960 correctly commissions this plan and the separate finite witness correction; it grants no product/runtime acceptance. Settlement III:64 and V:122–124,156,169–172 preserve the complete road and the unit/migration ceremony. I find no new founder policy choice necessary for this binding.

R160:282–296 controls: mark and scrub in the transfer transaction; runtime gets no record DELETE; missing permission is never poison. R172:372–374 retains a separate, narrowly authorized maintenance removal of aged, wordless finished rows. R173:376–378 retains OV2's actual render-time/source-check ceremony. R174:380–382 explicitly assigns QR1 the quarantine scrub in the transaction that makes the report. The grouped roadmap row is not authority to replace that named duty with an age alarm.

All pending Q33/Q35/Q36/Q37/Q38 and exact source/runtime/private/DB/paid holds survive. No question, run, source change or held report was reconstructed. Main integration remains first on its actual releases.

## 1. Controlling source findings

Historical builder 985fec6261d7caeb23a35f2f5d65fd6588fa0039 is candidate evidence, not current main. Cached main is f05c1bc6be77437b03643cf3e9b7aac83a8eb36b. Historical damper/worker differ from main/r17; intake.py is identical across those admitted versions.

1. Historical damper _FINISH_SQL:958–961 only selects the active queue id and accepts a supplied report id. 0129:20–50 adds same-campus FK/check and terminal protection; :78–115 requires an open quarantine key for a reportless finish. Neither compares actual source words or binds creation to that claim. An unrelated existing same-campus report can therefore authorize destruction. A matching open dead-letter key is also insufficient without its source/payload lineage.
2. _drain_locked:964–1085 releases its claim on the failed attempt. Its fresh transaction:1067 finishes by saved id:1070, then files saved payload:1079. The saved payload came from the rolled-back attempt. An intervening change to the active same-id input is an explicit race; id existence does not prove old words are still that row's current input.
3. sweep_unchanneled:1119–1175 copies under a real row lock, but its final predicate still lacks the new protected relation. readmit_quarantined:1191–1462 is a named-human CAS and re-enters submit_report; it must not become an automatic reopening of the original finished queue.
4. intake_report:36–177 makes a fresh card, envelope where needed, report and report.received staging row in one outer transaction. Legal normalization is material: reporter_ref strip/visible-character handling:78–80; provenance.time setdefault from arrived_at:109–110; upward tripwire floor:112–132; actual desk received_at remains current, :145–176. Equality of raw JSON with normalized report fields would be wrong.
5. 0116:50–72 grants broad runtime INSERT/UPDATE and future function execution. New protected tables/functions/columns cannot inherit those privileges unnoticed. Reports are intentionally mutable for shield_level under 0006:181–189; immutable lineage must preserve that lawful shield transition.
6. The existing open-dead-letter uniqueness in 0110:72–74 is useful but not a creation/lineage proof. Reconciliation changes its membership. A completed transfer must not become invalid merely because its original dead letter was later lawfully re-admitted.
7. worker drain_tick:137–193 commits per row, not one whole tick. Earlier completed rows remain completed after a later failure. Admission/drain advisory ordering, cap semantics and all active-reader predicates remain necessary.

Historical ordinary door4806's B1 and report-id-only guard gap remain real source/witness obligations. The fresh finite 22-method source cure is separate from this new binding suite; its source readiness does not prove OV1b. Root reports that historical W1's queue read lacks an operator session; at QG1/R213 composition it must use a lawful operator-session fixture, never bypass that guard. Root also reports the owner CTE in old W2(e):804–815 constructs born-finished history. Replace that fixture later with independently reviewed lawful completed transfers while preserving backlog/nonrepeat assertions. I have not followed either observation into held app.py.

## 2. Two complete mechanisms and person consequences

**First, selected:** explicit database-issued transaction-scoped claim plus guarded creation of the result and completion. Keep the current Python intake owner, real tripwire/EM2 semantics, envelope algorithm and existing receipt vocabulary. The database owns claim identity, new card/report association, authoritative field comparisons, dead-letter copying and the only legal finish. It creates no durable second input copy. A crash rolls back unfinished work; a committed outcome is readable by the original queue id. Ordinary direct SQL cannot attach an arbitrary result.

**Second, complete alternative:** origin columns and ALWAYS insert/update/deferred constraint triggers build a protected transaction receipt implicitly when a new card/report or queue-shaped quarantine result is created. Each trigger locks and validates the original active queue; new-card ownership and all canonical field checks are identical to the first road. Commit-time checks require exactly one matching newly created outcome before scrubbing, and prevent origin reassignment, arbitrary existing reports, incomplete transactions, forged dead letters and every direct SQL route. It retains the same runtime no-DELETE, terminal guard, poison reacquisition, reconciliation and legacy rules. It is not the old FK/open-key design.

The second road saves explicit claim calls but spreads acquisition/state changes through insert triggers, and needs the same protected state and fresh-card guard anyway. Its hidden trigger ordering makes rollback, direct-SQL refusal and mixed-version failures harder to attribute. Both roads protect the same people and incur schema/witness work. The first costs a small explicit SQL API and call-site adaptation; that cost buys clear ownership and failure boundaries without translating the entire intake producer into a second pipeline. Select first. xmin freshness alone, result uniqueness alone, a caller-supplied hash/token, or residual disclosure are incomplete alternatives and are not offered as equal roads.

## 3. Exact protected state, privileges and invariants

Proposed names are new engineering names, not existing objects or sealed vocabulary.

Add spine.overflow_transfers with:
- tenant_id UUID and overflow_id UUID, unique together; claim_id UUID unique, database-generated.
- owner_xid (full transaction id), owner_backend_pid, created_at.
- state in CLAIMED, REPORT_READY, FINISHED_REPORT, FINISHED_DEAD_LETTER.
- nullable card_id, report_id, received_staging_id, quarantine_id; binding_version fixed to this reviewed v2 contract.
- FINISHED_REPORT requires card/report/staging identities and no quarantine identity. FINISHED_DEAD_LETTER requires quarantine identity and no card/report/staging identities. Incomplete states may exist only inside their owning transaction.
- Tenant-coherent composite keys/FKs for actual report/card/quarantine relations; add needed target UNIQUE(tenant_id,id) explicitly. The staging id is a logical observation pointer, not an FK that silently forbids lawful folding/pruning.
- NO payload, reporter_ref, contact, narrative, input digest, canonical-field shadow or salt is stored in this table. Pending input remains in the locked original queue and process memory only.

Queue gains nullable completed_claim_id and a binding version discriminator. A v2 active row has no completed claim/report/drained_at. A v2 finished row has payload {}, drained_at, completed_claim_id, exactly the transfer's actual report_id or NULL for its dead letter. Composite queue→transfer identity prevents another queue's receipt being reused. Finished rows remain FINAL under every UPDATE, including no-op; direct runtime DELETE/TRUNCATE remains unavailable. Runtime input mutation is prohibited for an active row: tenant/id/payload/priority/enqueued_at/not_before are stable. Future legitimate rendered_at/render_token handling is a separately permitted column interface; it does not authorize input replacement.

Only guarded functions may write transfer state, queue completion fields, result-origin fields, or create v2 finished rows. Reject born-finished INSERTs and attempts to set protected columns directly. Revoke table-level INSERT/UPDATE grants where they would override column restrictions; regrant only incumbent ordinary report fields and legitimate queue admission/ack fields. Explicitly revoke inherited grants and PUBLIC EXECUTE for every new private function/table; default privileges are not a permission proof.

Use one nonlogin, non-superuser, NOBYPASSRLS, no-runtime-membership function-owner role with only the required table operations. Runtime gets EXECUTE only on the public bounded functions below; no SET ROLE to that owner. Fully qualify SQL relations/functions, fix search_path with no writable namespace resolution, and disallow dynamic identifiers/SQL. Every entry checks tenant argument equals spine.current_tenant(); FORCE RLS and composite keys remain. This preserves the existing tenant-context trust boundary; it does not authenticate a hostile owner or solve SEC7b by assertion.

Bound reports cannot later change tenant/card/origin, source words/contact/provenance/channel/tier/occurred_at/intake priority through ordinary runtime UPDATE. Shield_level remains mutable as its existing law requires. Later lawful shredding is a separately authorized retention/shield operation, not a runtime lineage-rewrite escape. Protect a bound dead letter's source/id/payload/reason against ordinary replacement; permit only the existing named reconciliation fields and the specifically governed QR1 scrub. Bound staged receipt identity/payload cannot be rewritten; normal folded bookkeeping remains possible. No permanently unprunable staging FK is introduced.

An ALWAYS deferred validation checks final current rows, rather than relying on the original trigger event's NEW snapshot/WHEN. It covers creation and every relevant transition. A claim cannot commit in CLAIMED/REPORT_READY; a completed queue, transfer and actual outcome must agree at commit. All row-local checks/FKs and explicit function checks are necessary too. The terminal guard remains immediate. Constraint deferral, replica session mode where lawfully testable, broad ordinary grants and direct SQL do not waive these protections.

## 4. SQL/Python interface and authoritative field mapping

Public SQL entry shapes:
- claim_overflow(tenant_id, source_channel): returns zero or one row of claim_id, overflow_id, payload, priority, enqueued_at. Same active/channel/not_before/law-order SKIP LOCKED selection as _CLAIM_SQL; database records xid/backend. No caller-chosen claim id or input.
- reclaim_overflow_for_dead_letter(tenant_id, overflow_id, expected_payload, expected_priority, expected_enqueued_at, expected_not_before): exact-id fresh row lock after rollback. Returns a new claim, BUSY, ALREADY_FINISHED or INPUT_CHANGED. Expected values are comparison-only; never persist or log them. A changed input is not filed using stale bytes.
- overflow_create_card(claim_id, overlay_state): verifies owning transaction/backend, active queue and state; creates the fresh card itself and records its id. It accepts no existing card id.
- overflow_record_report(claim_id, normalized_reporter_ref, normalized_provenance, occurred_at, intake_priority): derives tenant, card, narrative and channel/tier from the locked source, creates a fresh report id itself, validates the normalization below, and records the actual report. It accepts no report id, queue payload override or arbitrary source card. Repeated creation on a used claim refuses.
- overflow_record_received(claim_id, receipt_payload): stages the existing report.received for that claim's actual card/report with its normal actor; checks the canonical channel/tier/provenance and normal salted content commitment against the actual report and its card-scoped envelope; records the actual staging id. The envelope and commitment algorithm remain existing ones, not caller authority to substitute words. This step must not introduce an unsalted input fingerprint.
- finish_overflow_report(claim_id): accepts no report id; checks all registered source/outcome/staging identities and fields, updates queue and transfer atomically.
- finish_overflow_dead_letter(claim_id, reason_code): reads and copies the full current locked input into the existing quarantine shape itself, records the actual quarantine id, then marks/scrubs the queue in the SAME transaction. Accepts no payload or quarantine id supplied by the caller.
- overflow_outcome(tenant_id, overflow_id): read-only fixed status and stored actual identities for commit-uncertainty recovery; EMPTY/ACTIVE versus completed report/dead-letter, or LEGACY_UNVERIFIED. It never creates/reopens a claim.

Each write checks real current xid/backend and tenant, locks the actual queue then transfer, and checks legal step/state. SQL-generated ids and ownership are authority; a guessed UUID, caller xid, GUC flag, boolean or supplied report id is not. Return only fixed machine statuses/ids; refusal messages do not echo source words/contact/SQL payloads. Binding, privilege, FK, programming/schema and connection errors remain loud; no poison conversion. Python optional overflow_claim input to intake_report contains the opaque claim id only, and uses these guarded card/report/receipt steps on the SAME connection/outer transaction. Absence preserves the ordinary intake interface and behavior.

Canonical comparison contract:
- content_text is the exact original JSON string, never trimmed, summarized or substituted.
- source_channel and verification_tier equal the original valid typed values; channel/tier enums remain actual schema/intake enums.
- reporter_ref follows exactly existing (raw or "").strip(), then NULL if has_visible_character is false. Do not replace Python Unicode strip/printability/whitespace with PostgreSQL's default btrim or an ASCII-only regex.
- provenance preserves every original key/value. Only a missing time key gains queue enqueued_at via the same arrived_at→UTC ISO representation used by intake; an existing time value stays untouched. JSON object key order is not meaningful. No new desk-load time is substituted for a missing original arrival time.
- occurred_at preserves NULL or the exact instant parsed from the original accepted ISO value; compare typed instants, not merely equal spelling.
- report.received_at uses the incumbent desk-load clock/default, not queue enqueued_at. The queue timestamp supplies arrived_at/provenance timing only.
- intake priority cannot go below the original queue lane; the normal producer applies the exact existing upward tripwire floor and shared EM2 decision. Overlay/hit/version and the receipt payload remain the real normal producer's outputs. Database lineage is not a new independent lexical classifier or authority to accept forged emergency policy.
- receipt channel/tier/provenance/actor and salted narrative commitment must match the actual newly created report/card; the existing literal payload/normal envelope procedure remains intact. No content/contact is added to proof payloads.

The migration's small canonical-reference predicate must encode the exact strip/visible behavior with frozen literal Unicode whitespace/printability ranges compatible with the composed Python runtime. It is a deterministic SQL check, not a caller-supplied normalization assertion, a database extension running arbitrary Python, or a generic sanitization framework. Its reviewed source artifact includes the runtime Unicode identifier and derivation equality; unsupported runtime changes refuse queued-transfer compatibility until rechecked. Independent cases include whitespace-only and invisible-only refs, Unicode edge whitespace, leading/trailing whitespace around a visible fictional ref, absent/existing provenance.time, equivalent ISO offsets, NULL occurred_at and all three lanes. This is an ordinary builder artifact and witness obligation, not a new policy decision. The exact emitted predicate and existing database digest primitive/extension binding for salted commitment checking are checked at source composition before source acceptance; the plan does not assert uninspected installed extensions or settings.

## 5. Transactions, locks, failures and every call site

Global order is the existing tenant/channel advisory admission/drain lock (where applicable), queue row, transfer row, fresh card, its envelope, report, staged receipt; quarantine on the dead-letter arm. Never acquire a channel advisory lock after holding a queue row on a new path. Only the exact single row per worker transaction is completed. Claim acquisition on the no-channel sweep requires no new advisory lock.

| Existing path | Required v2 change and result |
|---|---|
| submit_report:756–920 queued INSERT | Admit only active rows, preserve validated payload/lane/time/not_before and no runtime DELETE. Opportunistic drain uses the same v2 interface; immediate nonqueued intake remains ordinary. Content-key dedup and admission cap semantics remain unchanged. |
| drain_overflow:923–951; _drain_locked:964–1085; worker:137–193 | Replace raw claim and _FINISH_SQL with guarded claim/normal intake/card/report/receipt/finish in one outer transaction. Failed completion rolls back card/envelope/report/stage/claim and keeps queue input. Respect same priority/oldest eligibility and headroom; backlog pressure never gates drain. |
| poison fresh transaction | Only a typed deterministic input-validation failure may enter the poison arm. Roll back the attempt; reacquire exact id and compare all original authoritative input fields. On INPUT_CHANGED/BUSY, preserve current input and report a fixed retry state. On ALREADY_FINISHED, read the protected outcome. Otherwise the new dead-letter function copies current input and finishes atomically. Never file saved rolled-back bytes by id alone. |
| sweep_unchanneled:1119–1175 | Select active unchanneled rows under existing order/lock; obtain a protected claim and use the same dead-letter function. A missing/invalid channel is preserved as the actual raw payload; cannot be normalized into a fictional valid report. Failed quarantine INSERT rolls back all finish changes. |
| window_counts/headroom/backlog; worker channel/still-queued; _AGE_SQL | Keep drained_at IS NULL in every work/backlog/age predicate and actual live partial indexes. Completed rows, even with lane retained, never reenter work. No count is substituted for size after saturation. |
| sweep_expired_keys:1088–1106 | Its intake_meta deletion/clock is unchanged and is not a queue/transfer maintenance permission. |
| readmit_quarantined:1191–1462 | Keep actual operator identity/reason, CAS, validation, cap and normal reentry. Original queue/transfer stays final. Record the new admitted report or new active queue identity as the reentry result in the same transaction; do not guess it from counts or reuse the original claim. |
| Direct runtime SQL/future writers | Active INSERT only; protected lineage/completion/origin fields unavailable. Secure functions and ALWAYS/deferred guards reject fake claims, output rewrites, foreign/sibling results and born-finished rows independently of Python call-site discipline. |
| Owner/maintenance | Outside a hostile-owner security claim. No ordinary owner backfill, arbitrary active mutation, trigger disable or blanket delete is authorized here. Existing OV3 must use its reviewed age/wordless/finished-only grant and leave transfer outcome metadata coherent. |

Input validation gets an explicit internal IntakeInputInvalid wrapper from the existing pure field-validation step, before DB effects. Do not designate every exception from intake_report as poisoned words. InsufficientPrivilege, WORLD/connection errors, binding refusals, schema errors and unexplained producer errors rethrow/rollback and retain the input with existing retry/unobservable duties. A fixed poison reason identifies only a class; raw exception messages are not person-data logging authority.

Crash schedules:
- before claim or after a pending claim/card/envelope/report/stage but before finish: rollback leaves active input; no committed incomplete claim.
- after finish but before commit: same rollback; neither scrub nor outcome can commit alone.
- commit succeeds then process dies: one finished queue and protected actual result; next worker excludes it.
- commit result uncertain: close the uncertain connection, query by tenant/overflow on a fresh lawful connection. Completed means return its actual result without replay; active means a new claim can be attempted. Unknown/unavailable is loud, never treated as committed or failed.
- concurrent workers: same row lock plus protected unique queue identity gives one committed outcome. Losers cannot file second dead letters or reuse winner receipts; earlier unrelated committed worker rows stand.
- failed dead-letter filing, constraint failure or missing privileges: no scrub. Partial successes are not reported as drain counts; no catch-and-continue hides a failed required outcome.
- same-id maintenance change between rollback and poison retry: input comparison refuses stale transfer, even though ordinary runtime is already barred from that mutation.

No lease duration, retry cap, enlarged wait, service spend ceiling or new threshold is invented. Existing actual lock/wait/retry duties remain; any new physical bound enters its proper settings ceremony before execution. Client resubmission/idempotency across distinct queue ids remains FD2's duty; this plan proves exactly one outcome per actual queue transfer, not globally deduplicated human submissions.

## 6. Reconciliation, privacy, retention and legacy

A completed dead-letter relation points to its actual quarantine identity and original protected creation, not to a forever-open predicate. Reconciliation may lawfully change reconciled_at/by/reason without invalidating the transfer. Exactly one original outcome remains; the old queue is never reactivated. Fold-shaped quarantine entries remain separate and cannot be used as report-shaped witnesses.

QR1/R174 must scrub the quarantine's words/contact in the transaction that makes the report. If reentry hits the cap and only creates a new queue, do not falsely call a report present or scrub merely from a queued response. Retain a typed recovery edge to the new queue/report; QR1 must own the eventual actual-report/scrub handoff and reader/export semantics. This relation requires only ids/state, no extra contact/narrative copy. OV1b supplies actual protected completion/outcome lookup so that handoff can be written without guessing. No old completed claim is reused.

R172's age-qualified maintenance may remove the original wordless finished queue without deleting/reopening its transfer/outcome identity. Accordingly the transfer does not depend on a reverse FK that permanently forbids that removal; the queue→transfer FK goes away naturally with the queue. Transfer metadata lifetime follows the actual record/retention schedule; no new forever-retained private payload or unsalted fingerprint. Physical residue/WAL/backups and downstream report shredding remain their actual privacy/retention owners' obligations, not claimed cured by JSON {}.

Upgrade has three explicit classes:
1. Active legacy queue with intact input: claimable under v2 after reviewed migration/validation; input is not rewritten to fabricate history.
2. A finished legacy queue without a trustworthy protected origin/input correspondence: LEGACY_UNVERIFIED; never assign v2 from a matching same-campus report, open DL id, equal count or timestamp. The original scrubbed input cannot be recreated.
3. A freshly verified outcome through v2: eligible for the prospective v2 contract only.

Preferred first integration composes OV1 and OV1b before any finishes are produced, from the admitted main base, with a migration preflight refusing unproved preexisting finished rows. Source behavior suggests no main producer marks them, but source is not a DB census and does not prove zero. The historical builder/schema/owner-born fixtures supply no backfill authority. If later integrating an already-used OV1 store, preserve unknown historical rows and their claim limitation; universal every-finish acceptance remains unavailable while their origin is unproved. Root must dispose of that exact historical acceptance through admitted evidence or explicitly withdraw reliance; do not create a guessed binding or erase its unknown. A positive legacy path requires actual independently authenticated original input plus exact outcome/transaction linkage; no such source is established by this review.

Stop old API/workers, drain/rollback open transactions, apply the reviewed migration/grants and matching new producer/worker together, then restart only after version/compatibility checks. Old code must fail closed against protected writes; no permissive mixed-version path. Old API's finished-backlog interpretation and old unchanneled worker's treatment of scrubbed generated channel make rolling mixed deployment unsafe. Rollback means matched source/schema with preserved new evidence/rows; dropping lineage guards after v2 outcomes is not a rollback permission.

## 7. Independent witnesses and concrete sabotage

B (or another nonproduct witness maker) freezes actual controls after D/root accept this plan; F writes no witness. Each expected red must run on its named exact incompatible baseline later, then the fixed candidate under separately granted runtime. All entries currently UNRUN.

1. Ordinary successful real transfer: exact source words, lawful metadata mapping, fresh card/report/envelope/receipt, one v2 link and terminal scrub; sibling/neighbor tenant unchanged. Mismatch each field independently, including normalized refs/time/priority.
2. Existing same-campus report, another queue's new report, foreign-campus report/card, guessed or replayed claim, another backend/xid and a committed old claim: real direct-runtime attempts refuse; original words remain. Positive lawful transfer follows each appropriate negative.
3. Poison and unchanneled raw inputs: complete actual DL copy plus terminal {}, no report. Both report and NULL-report FINAL guards, runtime DELETE/TRUNCATE and active-row controls remain. The finite reportless guard cure is reused without weakening it.
4. Deterministic two-worker interleave after failed attempt rollback: change the same-id active input through a separately named privileged test fixture, then poison retry. Require INPUT_CHANGED and preservation of current words; no stale DL. Also race two genuine poison claims and report-versus-poison retry; one actual outcome only.
5. Force actual quarantine filing failure after acquisition. Force report, envelope, stage, final-guard, deferred-check and outer commit failure at separate real seams. Verify active original input and absence of partial committed outcome; permission failures never poison.
6. Kill/rollback before each durable boundary and lose commit acknowledgement after a real commit. Fresh outcome lookup discriminates completed, active and unavailable; no blind replay or duplicate card/report/DL.
7. Direct runtime SQL: mutate active input; forge transfer; born-finished INSERT; assign a preexisting open quarantine key with different source/words; change outcome/origin; mark a claim complete without its staged receipt; defer constraints and then commit incomplete state. Require named refusals and exact preserved inputs.
8. Named-human reentry of real DL, concurrent CAS losers, cap-induced new queue, eventual actual report and QR1 handoff; original finish never reopens. Reconciled/scrubbed DL remains a valid historical transfer identity, with truthful current reader response.
9. Full headroom W1 keeps actual CAP and unchanged 75-second/1-second real waiting; exact two drains/next admission, operator-authenticated queue surface and neighbor isolation. All incumbent fixtures/readers/partial-index plans remain meaningful. Finished-history backlog fixture is made through the lawful v2 path, not an owner CTE exemption.
10. Upgrade/preflight with intact active input versus ambiguous erased legacy finish; old producer/worker refusal, matching-version positive, maintenance finished-only removal and no active removal. No unknown→v2 backfill from plausible counts.

Sabotages must exercise actual protections, not grep source: bypass only the protected output check and attach an unrelated report; accept a caller report/quarantine id; weaken claim transaction/backend check; allow active input replacement; reuse rolled-back payload; remove new-card ownership; skip stage/envelope/commitment relation; commit pending claim; disable one ALWAYS/deferred guard; lose dead-letter atomicity; restore table/default-function grant; remove active predicates or a named partial index; improperly let a reconciled DL reopen work. Existing s01–s04/s12 and old broader ordinary/bypass controls remain with exact composition/admission, but no historical green result proves this new suite.

Observe exact rows/outcomes and person consequences. Source/instrument presence and bound counts need independent bypass tests too; 4807 established that count-only accounting can remove the wrong object unnoticed. Recompute actual object identities, map counts and allowances on the composed candidate; do not inherit historical 108/54/460 arithmetic as acceptance.

## 8. Composition, evidence and remaining obligations

EM2 touches the same drain producer path despite historical clean textual merging. Preserve its actual shared tripwire/signature/priority semantics and all source checks; no held app/router read follows here. The optional intake path must share the real producer, not copy its behavior into a fake alternate pipeline. At composition root/doors check exact EM2+OV1+OV1b hunks and normal/queued/poison behavior together.

Architecture: append exact state/authority/transaction and privacy contract in the unit's own canon change. Ledger: original OV1 and C16 remain unproved until current actual unit evidence; old GREEN/SAFE claims are not silently inherited. No new person-facing sentence or event literal is needed for claim metadata; any changed refusal/display words use WS1/word ceremony and DRAFT rules. Settings/instruments: exact bound/object/grant changes and ordinary+bypass doors, no guessed migration label; migration allocation only in lane S at integration. GateA real login/least privilege remains a later lawful act; owner SET ROLE fictional controls do not prove deployment.

Held dependencies are app/router/proof verifier/published verifier/archmap in their entirety. I did not consume them. Missing facts are current held route/caller composition, external proof/stranger binding and actual map regeneration behavior; they remain owned at their exact later release, not papered over with an alternate path. Static proposal acceptance cannot stand in for those releases or runtime evidence.

OV2 owns browser-posted actual guidance rendering, render time and source-check amendment; completion must leave its lawful ack columns/interface and transfer-to-report behavior possible. OV3 owns narrow age-qualified maintenance removal. QR1 retains R174's precise reentry scrub/read/export handoff. The grouped OV4/queue-age/quarantine duties and retention schedule remain with their actual recorded performers; this plan neither assigns a guessed alarm threshold nor relabels QR1's explicit law. Older-quarantine visibility, paging/age responsibility, downstream shredding and other unit claims remain unaccepted.

Next finite action: D independently judge this complete plan and canonical/interface boundaries; root accept or charge exact corrections. Only then freeze the independent OV1b controls and actual protected producer/store source on the released integration base. No new audit, prerequisite campaign, runtime or founder question is proposed.

## Source receipt index

The six complete historical plan/maker/ordinary/bypass records named in the authenticated 11624-byte brief were read and authenticated against its six byte counts/digests; they remain historical claims. Their raw execution claims were not repeated as current proof.

Fresh inert historical source:
- packages/spine/intake/damper.py:82622 / 1d932d7914268b1ca9543e63082c52e33be49deb28270239eaa850f2934e04ea; relevant complete functions/spans cited above.
- packages/spine/intake/worker.py:13484 / 4088d6f27159c48538ccd020e3bd36f6827795564ed9731b6a72c92bdeb0bdd3; whole.
- packages/spine/intake/intake.py:9666 / a824b638ede717a63996de2ae8636d4e2e7bf4467bdc7edb4ad92898928b2844; whole.
- db/migrations/0129_the_flood_queue_is_never_deleted_from.sql:8161 / 5a07b8ebae0a027d7ecb8f6f5b9dbc4453668d68bfbc6ffc10c36c6104189766; whole, historical only.
- packages/spine/reasons.py:5974 / 0ff984fe38264793bc4f9cba3f7ed12436f51ab33514a0abfda49aa7f90e411f; only has_visible_character:94–102.
- packages/spine/store/envelope.py:10417 / ff55ac9dd6558a7230a49b770bcba06852ba469488015bc803adb26aae2e3382; only ensure_envelope:18–41 and content_commitment:44–46. No actual key/config data.

Fresh cached-main DDL (paths under db/migrations):
- 0004_intake_and_cures.sql:11447 / ec8c1c7458462fab436eb3a1b73d036b95aa91ee40b8ed84de14257f9f573d04; whole.
- 0006_approvals_and_projections.sql:10667 / cd65ffbe716555752233d11970f69cfe13b6693a7e26cb0db136cea2f3ab32bd; whole.
- 0110_one_dead_letter_per_destroyed_report.sql:5676 / 74a5c599931fd9c0526759e337134b589e265a8977b4808c3dc3c7b5da9c6728; whole.
- 0116_the_role_that_rls_binds.sql:4177 / fb19c3d250818312d4330a78f65c504916b5513a204bd88b5cf92d701e9aebf4; whole.
- 0101_the_quarantine_learns_who_put_a_report_back.sql:8435 / e0abea1ed745d4f62acf865638225db7758beef0102e8dae3f4cc2dce0364107; whole.
- 0001_tenants_and_rls.sql:3540 / f98064ad0abb25928bc2f1005c67626bc7cae642564ba82d15f3b4da4c1471df; only1–45.

Cached-main damper78102 / 27ccc8febd7da386d3a5915c40009f9c81243988927bc394c6cd2f7de51f9a7a and worker13178 / d9e504c85decadd2af58825673c0deea66c1a9a0bb5f03bd3fda9571cab9be4c compare equal to admitted r17; intake equals historical source. Local object evidence is not remote freshness.

The brief was authenticated as11624 bytes / db48d6eb129f25a7ccad15e1ce32ced0f8f6e691c1212b50d9aa983cb2c9ae9d. Current authority receipts are heading-bounded PR225, PR294 and Settlement V, plus the exact R160/R172–174 and Settlement III:64 spans above; source-reference/session metadata lines were withheld. A final filename lookup mistakenly displayed the public historical migration directory's names without filtering to the requested prefix; no unrelated file contents or private source were read. It supplies no extra admission. Git confstr temporary-directory warnings were tooling limitations, not behavioral reds. No guard refusal, product import/test/DB/provider execution or held-source consumption occurred.
