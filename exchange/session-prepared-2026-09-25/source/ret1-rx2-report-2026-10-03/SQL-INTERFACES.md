# SQL interfaces — source-authoring binding

T3/person-word retention and queued-word-loss boundary. UNRUN prospective SQL. D owns UNALLOCATED.sql; F owns Python. B/root independently review actual product.

All UUID arguments identify rows; SESSION_USER and retained actual acts authenticate authority. No caller clock, eligibility, completed flag or tenant GUC grants a permission. Source_version and revision are bigint everywhere. No function commits.

## Retention rows

- capture_report_receipt(uuid) -> receipt_id uuid, first_received_at timestamptz.
- register_report_source(uuid,uuid,uuid,uuid) and register_completed_overflow_source(uuid,uuid,uuid,uuid) -> status text REGISTERED|UNOBSERVABLE, receipt_id uuid, report_id uuid, source_version bigint, resolution_id uuid. All identities non-null; version positive. UNOBSERVABLE records accountable missing-fact responsibility, never positive eligibility.
- correct_report_source(uuid,uuid,bigint,uuid), control_report_source(uuid,uuid,bigint,uuid,text,uuid), hold_report_source(uuid,uuid,bigint,uuid,uuid,uuid), erase_report_slice(uuid,uuid,bigint,bigint,uuid) -> status text, attempt_id uuid, resolution_id uuid, source_version bigint, revision bigint, staging_id uuid. APPLIED/PREPARED require all three identities and positive version/revision. UNCHANGED returns the exact prior retained IDs/version/revision. CONFLICT/UNOBSERVABLE/REFUSED require null identities and actual observed nonnegative version/revision; zero only for absent source head.
- report_retention_work(uuid) -> report_id uuid, source_version bigint, revision bigint. Complete source-head enumeration in UUID order, no false quiet aggregate success.
- prepare_due_report_act(uuid,uuid,bigint,bigint) -> status text READY|WAITING|UNOBSERVABLE|CONFLICT, erasure_act_id uuid, attempt_id uuid. READY requires both exact identities; every other status requires both null. Real bound clock/keep/source decision supplies authority.
- report_retained_attempt(uuid,uuid) -> same six columns as erase. A retained exact PREPARED row establishes that previously prepared result exists in the new read snapshot; Python reports KNOWN_COMMIT only after fresh owned read completion. UNKNOWN_COMMIT requires all five remaining SQL columns null; absence never authorizes replay.

Python owns one actual transaction per enumerated source and records per-source failure category. Owner COMMIT failure is never a prepared count or quiet unobservable; lost acknowledgement retains exact attempt identity, closes the uncertain connection and uses only fresh retained-result reconciliation when a lawful factory exists.

## Protected composition

Complete A19/P3/E5/R11/S1 positional signatures and tag/cardinality patterns remain the accepted 38,275-byte PHYSICAL-TRANSPORT-ADDENDUM. U3 is record_overflow_prose(uuid,uuid,jsonb,text) -> status text STORED|WITHHELD, run_id uuid non-null, prose_dek_id uuid non-null exactly for STORED. No interface widens a public claim beyond its single claim_id key.

Queue source_receipt_id is the immutable native receipt linkage, set at new queue birth before waiting. Completed registration follows actual FINISHED_REPORT on the same connection; no positive bridge precedes the producer. New positive response storage is restricted to actually established immutable first source versions; an unversioned same-ID corrected/residual response remains unobservable.

This interface record is maker coordination, not acceptance. Installation/backend/roles/driver/query/runtime/clone and held consumer duties remain separately unproved. No subject import, execution, DB or installation occurred.

## Final implemented source composition — ordinary entry and native authority

This appendix supersedes no original record; it binds the completed unallocated source. It is not installation or runtime evidence.

### Shared U3 storage

`spine.record_report_prose(uuid tenant_id, uuid run_card_id, jsonb p_run, text canonical_prose)` returns the same U3 `(status text, run_id uuid, prose_dek_id uuid)` as `record_overflow_prose`. `STORED` requires all three values, `WITHHELD` requires a real run ID and SQL NULL prose DEK. The entries select a single private core with fixed ordinary/protected origin; no runtime core access or mode argument is granted. The ordinary entry rejects a protected source ancestor. The protected entry proves the actual finished transfer/report ancestry. The argument card is the actual run card; the key/prose home follows the resolved source report card, which may differ. Both parent transfers/cards are locked in UUID order before the head/key.

The core keeps the accepted sixteen keys unchanged. It stores the exact validated house lexical JSON in the sole `ai_prose.prose` column, creates the actual salt/key/commitment/run/stage atomically, and validates those associations at deferred birth. Missing authority, expired/erased/unknown source, and source versions greater than one retain structured run/event only. A current-head read is not an immutable response-version snapshot. No corrected-response freshness claim is made.

### Policy and correction

`install_report_policy(uuid, text exact_artifact, text selection_context)` keeps its positional signature. The selector is `FICTIONAL_CAMPUS` or `FICTIONAL_EXERCISE`; both store the actual governing `scope=FICTIONAL_ONLY`. Context is a distinct column, and exercise duration is derived from the exact frozen schedule's exercise object. The only accepted artifact digest is `a358116ce60703b29f80e5e4b914daf5b303edd4ba449179b44b454ea58b61d8`. No real tenant/policy or implicit install-time seating is selected.

`correct_report_source` retains `(tenant,report,expected_source_version,verified_scope_act_id)`. First genuine scope qualification leaves source version one. A new scope act on an already scoped source is a genuine SOURCE_CORRECTION, advancing version/revision and appending the immutable version/resolution. Explicit SOURCE_CORRECTION and two-person POLICY_CORRECTION native acts use the same transition. Receipt/origin and original clock remain. This does not accept replacement prose or manufacture a new origin.

### Native act producers and installer seating

The additional concrete internal interfaces are:

- `provision_retention_principal(uuid tenant, name actual_login, text actor_ref, text purpose) -> uuid provision_id`. Only a genuinely superuser SESSION_USER installer may seat a real non-superuser/non-bypass LOGIN with purpose INGRESS, WORKER or OPERATOR. Neither private owner membership nor a fictional/caller flag authorizes a runtime operator. Table is empty on install.
- `install_report_policy(uuid,text,text) -> uuid policy_id`: genuinely qualified installer, actual synthetic tenant, exact artifact. Runtime EXECUTE is revoked.
- `propose_report_act(uuid tenant,uuid report,bigint expected_version,text operation,text scope_kind,text scope_person,text cause) -> uuid act_id`: actual seated OPERATOR LOGIN; closed operation/scope/cause vocabulary. Act contains native identity, time and transaction custody.
- `approve_report_act(uuid tenant,uuid act) -> uuid act_id`: a genuinely different seated OPERATOR LOGIN and different actor ref; no caller approval boolean. HOLD_PLACE, HOLD_LIFT, ERASE and POLICY_CORRECTION require the retained second approval where specified.
- `apply_report_content_eligibility(uuid,uuid,uuid) -> void`: private-owner producer only, runtime EXECUTE revoked. It checks actual head/resolution and derives the bridge from actual receipt/clock/interval/hold facts.

Seating a LOGIN must later be independently tied to the lawful fixture/operator deployment. The source does not prove authenticated HTTP session, QG caller integration, deployed role ownership or actual runtime privileges.

### Whole-slice and recovery boundary

`shred_bound_slice(uuid tenant,uuid selected_dek) -> (status text)` returns SHREDDED only after the actual same-transaction retained READY attempt or genuinely two-person native ERASE act reaches the shared erase producer. It is a prepared statement result, never proof of transaction commit. All registered ordinary and protected physical slices use this route. Python branch discovery receives only `SELECT(tenant_id,report_id,source_dek_id)` on the wordless bridge; no clocks, actors, payload or salt reader is added.

The complete slice locks actual keys, rejects unknown classes/zero class members, and clears report/prose/key bodies atomically while retaining identities/history. Every registered sibling must be observable/eligible for the corresponding operation; an unregistered sibling refuses the claimed complete operation. A READY act left without complete erasure fails deferred commit. Retained-attempt reads require the initiating actual seated LOGIN and do not turn absent state into EMPTY or permit replay.

The seven predeclared physical A19/P3/E5/R11/S1 positional interfaces remain unchanged. SQL NULL CLAIMED payload refuses; actual JSON null remains valid transport and reaches the unchanneled OV_UNCHANNELED journey. Initial finish checks actual live envelope/report/stage/source mappings; protected outcome identity survives subsequent properly supplied lifecycle phases. Current OV-3 queue maintenance and fold/prune producer qualification remain UNBOUND. No maintenance age/role, queue DELETE grant or absent-row positive is fabricated. QR1, held readers, same-ID response snapshot and broader RET-1/RX-2 data-class performers retain their distinct duties.

### Errors, ACLs and installation

Every PL/pgSQL operation has a fixed diagnostic projection preserving actual SQLSTATE, neutral closed primary, empty detail/hint, including explicit cancellation/assertion. Native resource/programming faults remain failures; they are not WITHHELD or poison positives. The Python wrapper must still project outside the driver handler without cause/context.

The installer creates two distinct NOLOGIN/non-superuser/non-bypass private owners, assigns every new function explicitly, revokes PUBLIC/default runtime execution and direct private table reach, and grants only the named public entries. Trigger checks do not rely on a user-set GUC for authorization. Existing view projection/RLS/owner/settings and actual prior read ACL are preserved across the JSON type change. Backend/source/stdlib, all installer prerequisites, actual grants, consumer compatibility and real driver behavior remain UNRUN and require independent qualification.

## R2 implementation corrections and native historical lineage

This append preserves all 10,478 prior bytes. SQL-CURES-R2.md binds the successor migration. All public positional signatures, the sixteen-key p_run input and U3 result remain unchanged. This is maker coordination, not source acceptance or executed evidence.

### Actual ancestry and ordinary birth

The shared private ancestry reader uses the actual Python uuid.UUID implementation for report references, ignores non-report/malformed references, and resolves distinct actual tenant-visible card/person slices. One slice can contain several reports; without a unique report and authoritative source clock, the operation retains structured run/event and returns WITHHELD. It creates no prose, key or commitment. The protected/ordinary entry still validates the resolved source-card origin. Both the store and deferred checker use the same private reader.

Fresh ordinary registration now requires a native ordinary_births row written by the real report AFTER INSERT trigger, paired once by the actual report.received AFTER INSERT trigger. The captured receipt, report, exact stage, native xid/backend/SESSION_USER login, ordinary origin, channel/tier/provenance/actor and content commitment must correspond. The registration and deferred birth boundary both check this fact. A new receipt or arbitrary later stage cannot attach a historical unregistered report. Protected registration continues to use the original queued receipt. No backfill API or new public birth argument exists.

### Immutable per-run query contract

retention_private.report_prose_lineage is keyed by (tenant_id,run_id), with globally unique run_id. Every STORED run creates its own native row in the existing shared U4 owner transaction. The exact row is:

- tenant_id, run_id, report_id: uuid;
- source_version, source_revision: positive bigint;
- receipt_id, source_dek_id, prose_dek_id, policy_id, clock_id, source_resolution_id: uuid;
- source_projection_at, source_deadline: timestamptz, copied from the locked retained source projection actually used;
- evaluated_at, deadline_at_evaluation: timestamptz, and clock_state_at_evaluation: RUNNING or PAUSED_LAWFULLY, captured from the same native eligibility evaluation.

The row contains no narrative, salt or content digest. WITHHELD creates no row. Deferred validation cross-checks actual run/prose/salted commitment, source/version/revision/resolution, original receipt, immutable policy and clock, retained source P/deadline, and the exact native evaluation outcome. A second native evaluation at the deferred boundary also rejects expired/unobservable storage. The same constraint checks both prose birth and lineage birth. UPDATE/DELETE/TRUNCATE of lineage refuses; erasure preserves this wordless history while clearing governed content/keys.

An authorized future fixture reader must enumerate every actual lineage row for the selected source, joining receipt by its retained receipt_id and policy by its retained policy_id; it must not substitute the mutable source head's latest version, policy or projection. The historical source_version/source_revision, clock_id, source_projection_at/source_deadline, source_resolution_id and original receipt remain the row's facts after correction. source_deadline is the retained source projection deadline, not a new descendant lifetime; the separate evaluated deadline records interval accrual through native T. No historical prose lacking this row is silently relabeled or backfilled. An old-history comparison which assumes all historical policies equal the current policy still needs independent fixture adjudication.

### Expanded private closure and retained boundaries

Six additional private functions: ordinary_birth_binding(uuid,uuid,uuid,uuid), ordinary_report_birth(), ordinary_received_birth(), ordinary_birth_guard(), report_ancestry_ids(jsonb), prose_ancestry(uuid,jsonb). The first four belong to spine_retention_owner and have all execution revoked from PUBLIC, spine_app and spine_ov1b_owner; their native trigger/registration use is owner-only. The two ancestry helpers belong to spine_retention_owner, have PUBLIC/spine_app execution revoked, and are callable only by the two named private owners. Every declaration fixes search_path=pg_catalog. ordinary_birth_binding is VOLATILE so the native stage trigger validates its actual new-row/update visibility.

Two new private tables: ordinary_births and report_prose_lineage. Both have forced RLS and private ownership. Ordinary births grant no runtime or other private-owner direct access. Lineage grants only SELECT/INSERT to the existing private prose producer spine_ov1b_owner under its tenant policy; no runtime table grant or public lineage writer/reader is added. Seven new ENABLE ALWAYS triggers bind/guard ordinary birth and deferred/immutable lineage.

The migration now declares 68 functions (28 public, 40 private), 14 tables (12 private), 39 triggers and five PLPython bodies. Each function has explicit owner assignment and PUBLIC/runtime execution revocation. The fifth PLPython body imports actual stdlib uuid in addition to json: selected embedded Python, uuid and its directly reached import/optional native extension closure must be independently qualified. Source AST parsing does not establish that backend capability. No new installer or runtime permission is implied.

Dead-letter staging retains the existing spine.intake_overflow source marker; reconciliation admits only the actual reconciled_reason field with the other retained narrow reconciliation fields. Manual retention.shredded actor type is human; READY automation remains system_job. Existing owner/ACL, neutral diagnostics, wordless metadata schedule/retirement duties, held consumer and broader data-class obligations remain. No new duration, prune supplier or history recovery is selected. SQL-CURES-R2.md supplies the frozen source identity and future discriminating controls.
