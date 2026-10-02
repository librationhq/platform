# Rehearsal literal interface contract — 2026-10-02

Prepared 2026-10-02 08:11:09 UTC. T0/off cliff, source-maker interface preparation only; requested GPT-6.1 Sol High, serving telemetry unavailable. Every interface below is proposed/unimplemented, runtime NOTRUN. PR263 qualifies the accepted42477-byte plan at specification scope, not source/runtime/fire acceptance. No architecture, persistence engine, factory, endpoint policy or witness control is replaced.

## 1. Import homes and common rules

Production homes are packages.spine.understand.rehearsal (R) and packages.spine.understand.rehearsal_accounting (A). No additional common package is needed. A owns accounting/common value types; R imports them and owns fixture/spec/session/prepared/run types. A accepts ExecutionRequest, not R's RehearsalSpec, avoiding circular imports.

All shown arguments are keyword-only; omitted optional arguments use the literal defaults below. Value records are frozen and keyword-constructed; sequences are tuples, not mutable dictionaries/lists. Handle identity is immutable; internal gate/database state is not caller writable. A caller-constructed record or copied handle is untrusted and cannot authorize REAL: operations validate protected binding, actual session/store and original durable identities.

DBConnection means the incumbent production PostgreSQL connection, with cursor/transaction, autocommit and actual transaction-status support. A substitute Python object is insufficient for a positive physical-store witness. Actual driver/version/host commands remain separately qualified, not inferred from this protocol.

A exports RehearsalRefused and RehearsalFailure. Both expose code, execution_id, attempt_id, marker and receipt (each identity/marker/receipt may be None). They contain enum reasons, not source text, headers or credentials. Refusal is an expected named precondition/state boundary; dependency/setup/transport/infrastructure failure is ERROR, not successful discriminating red. Committed/ambiguous effects remain in attached receipts; neither exception releases liability.

Refusal codes are SCHEMA, SESSION, CUSTODY, GENERATION, FIXTURE, ADMISSION, SETTINGS, MODE, REAL_NOT_READY, DUPLICATE, HEADROOM, LIABILITY_UNKNOWN, BLOCKED, COMMIT_UNCERTAIN, REQUEST_MISMATCH, USAGE_CONFLICT, RECOVERY and PROBE_FORBIDDEN. Infrastructure Failure codes are DEPENDENCY, STORE_IO, PROBE_FAILURE and TRANSPORT; underlying prose is not persisted.

## 2. Exact value shapes

UUID is uuid.UUID; SHA is lowercase hexadecimal SHA256 string. EvidenceRef has kind, artifact_ref and sha256; references carry no private/account identifier. Known[T](value:T) and Unknown(reason:UnknownReason) are disjoint A records: Unknown has no value. UnknownReason is ABSENT,NULL,TYPE,NEGATIVE,REGRESSION,CONFLICT,UNMAPPED,UNBOUNDED,UNVERIFIED or EVIDENCE_LOST. Count=Known[int]|Unknown; known counts are nonnegative integers excluding bool. BlockReason is UNBOUNDED_LIABILITY,OUTPUT_CAP_EXCEEDED,SLOT_MONEY_OVERRUN,TRANCHE_MONEY_OVERRUN,USAGE_CONFLICT,STORE_FAILURE,PROBE_FAILURE or SHUTDOWN. Amount=Known[fractions.Fraction]|Unknown; no floats, coalesced zero or implicit missing amount. Currency is explicit.

| Home/type | Required fields and assertions |
|---|---|
| A Mode | NO_PROVIDER, LOCAL_FAKE, REAL. No bool approval or hidden mode upgrade. |
| A SettingsBinding | artifact_ref,sha256,count_entry_id,completion_entry_id; exact loaded entries must equal PS69/N7 and PS70/M2048 for this cut. |
| A Route | host:str,port:int,path:str,tls:bool,model:str,model_version:str or Unknown,reasoning_effort:str or None. Compared to frozen approved profile and actual client request; no factory/callable field. |
| A SlotTerms | step:str,input_ceiling:Count,completion_ceiling:Count,input_rate:Amount,output_rate:Amount,cached_input_rate:Amount,extra_ceiling:Amount,usage_mapping_ref:EvidenceRef. Unknown terms cannot produce a REAL bound. |
| A AccountTerms | currency:str,slots:tuple[SlotTerms,...],shared_ceiling:Amount,prior_incurred:Amount,prior_pending:Amount,allocation:Amount,scope_ref:EvidenceRef,period_start/end:aware datetime. Cache/reasoning subsets must have source-bound inclusion rules. |
| A StoreIdentity | tenant_id,pool_id,generation_id:UUID;schema_ref,custody_ref:EvidenceRef. Generation comes from legitimate custody, never caller naming alone. |
| A ValidatedCustodyGrant | immutable grant_id:UUID,mode,store_identity,fund_scope_ref,period_start/end,currency,allocation,prior_incurred,prior_pending,issuer_ref,operative_ref,review_ref,predecessor_ref:EvidenceRef or None. Validation seal is private to loader; all public fields are evidence to revalidate, not authority. |
| A ExecutionRequest | execution_id,card_id:UUID;authority_ref,fixture_ref,spec_ref,runtime_ref,source_ref:EvidenceRef;store_identity;allowed_steps:tuple[str,...];count_ceiling:int;completion_ceiling:int;route;terms;settings_binding. Allowed steps are exactly U1,U2,U3,U4,U6,U7,U8; limits7/2048 bind registered scope, not universal quality. |
| R FixtureAdmission | mode;taxonomy_ref,graph_ref:EvidenceRef or Unknown;expected_taxonomy_release,expected_graph_release:str. LOCAL_FAKE proposed admission is explicitly labelled; REAL requires actual operative admission evidence. |
| R FixtureReceipt | fixture_ref,observed_schema_ref;tenant_id,card_id,report_id:UUID;taxonomy_release,graph_release:str;report_ref,taxonomy_rows_ref,graph_rows_ref,nameable_ref:EvidenceRef;admission:FixtureAdmission;setup_role_ref,interval_ref:EvidenceRef;interval_state=SEALED. |
| R FixtureSession | fixture_receipt_ref,tenant_id,role_ref,capability_ref,connection_identity;private dedicated pipeline connection. current_tenant equality, authenticated non-owner/non-bypass capabilities, AUTOCOMMIT/IDLE are checked, not declared flags. |
| A LedgerSessions | control_connection:DBConnection;attempt_connections:tuple[(step,DBConnection),...]. One dedicated connection per allowed step; all connections share qualified store/generation and are not concurrently reused. |
| R RehearsalSpec | mode defaults NO_PROVIDER;request:ExecutionRequest. Structured fields must match protected source/settings/custody/fixture evidence; caller's spec_ref is rechecked. |
| R PreparedRehearsal | spec,fixture,store,grant immutable references;private checked fixture/ledger sessions;phase=UNARMED. No request, authority consumption or budget reset from preparation. |
| A OriginReceipt / StoreHandle | origin:store_identity,grant_id,origin_event_ref;store:store_identity,origin_ref,schema_ref,liability_snapshot_ref. Handle acceptance performs actual store/role validation. |
| A ExecutionHandle / AttemptHandle | execution identity:execution_id,store_identity,authority_ref,spec_ref,fixture_ref;attempt identity:attempt_id:UUID,execution_id,step. attempt IDs are created once by reserve_execution, never caller replaced. |
| A NumericField | path:tuple[str,...],presence=PRESENT or ABSENT,raw_type=NULL/BOOL/INTEGER/DECIMAL/EXPONENT/OTHER or None,raw_numeric_lexeme:str or None,count:Count. ABSENT requires raw_type/lexeme None and Unknown(ABSENT). Lexeme is retained only for numeric grammar; arbitrary string/prose is excluded. |
| A NumericObservation | execution_id,attempt_id:UUID;event_seq:int;kind=USAGE/REQUEST_OUTCOME/TERMINAL/LOCAL_CLOSE/BLOCK;fields:tuple[NumericField,...];source_ref;terminal_seen:bool;write_certainty=NO_ENTRY/POSSIBLE_ENTRY/ENTRY_EVIDENCED/UNKNOWN;reason:BlockReason or None. Actual client/parser constructs its numeric projection. |
| A RequestIdentity | original execution_id,attempt_id,step,route,body_bytes:bytes,body_sha256:SHA. Bytes come from the actual client serialization. Persist digest/length, not body. |
| A BoundaryMarker | execution_id,attempt_id or None,kind=L or B,order:int,reason:BlockReason or None. Created immutably under S; order strictly increases within that owner/execution. Not a money counter or restart permission. |
| A AttemptReceipt | identity;permit_state=UNCONSUMED/POSSIBLE_ENTRY/ADMITTED/CLOSED;observation_refs:tuple[EvidenceRef,...];input/output/cache/reasoning:Count;incurred,remaining:Amount;cap_exceeded:Known[bool] or Unknown;slot_money_bound_exceeded:Known[bool] or Unknown;terminal_seen,local_closed:bool. |
| A ExecutionReceipt | identity;phase=UNARMED/ARMED/BLOCKED/CLOSED;reserved,incurred,remaining:Amount;tranche_money_bound_exceeded:Known[bool] or Unknown;attempts:tuple[AttemptReceipt,...];markers:tuple[BoundaryMarker,...];durable_state_ref. Memory markers and persisted refs are distinguished. |
| A StoreSnapshot | store_identity;phase=UNINITIALIZED/READY/BLOCKED/RECOVERY;allocation,prior_incurred,prior_pending,reserved:Amount;active_execution_id:UUID or None;liability_snapshot_ref:EvidenceRef. |
| A ObservationReceipt / PostAdmission | observation:execution_id,attempt_id,event_ref,attempt_receipt,execution_receipt,publication_marker or None;admission:marker,attempt_id,body_sha256. |
| R RunReceipt | outcome=NO_PROVIDER or LANDED;execution:ExecutionReceipt or None;card_state:str or None;runtime_ref,source_ref. Local landing is not billing settlement or promised answer completion. Failures raise with available receipt. |

For spec identity, canonical projection excludes request.spec_ref itself, handles, validation seals, credentials and probes: fields sorted; tuple→array; UUID→canonical string; Fraction→normalized numerator/positive-denominator decimal-string pair; aware times→UTC ISO form with explicit +00:00 and microseconds; no floats. JSON uses sorted keys, ASCII escaping, comma/colon separators, UTF-8 and no final LF. Build the projection first, hash it, then attach/recheck request.spec_ref; no self-reference is hashed. Other EvidenceRefs identify detached artifact bytes, not an object including its own digest. This does not replace actual client body serialization. Protected approval references and actual store facts authenticate scope; matching a digest alone does not.

## 3. Callable contracts

These signatures are inert specifications, not source scaffolds. Ledger function parameters must receive connections qualified for the stated operation; runtime may execute fixed ledger functions only, with no direct origin/table mutation. Origin import/bootstrap require separately authenticated custody capability. FORCE-RLS catalog presence or invalid-GUC refusal alone does not prove these privilege boundaries.

| Home and exact signature | Success, consumer and named refusal |
|---|---|
| R prepare_fixture(*, setup_connection:DBConnection, fixture_bytes:bytes, admission_evidence:FixtureAdmission, custody_grant:ValidatedCustodyGrant) -> FixtureReceipt | Seals complete approved fixture, existing seed tenant/NULL activation, fresh card/report and truthful release status; setup/custody consumer. FIXTURE/ADMISSION/SESSION/CUSTODY refuse before claiming REAL readiness. |
| R open_fixture_session(*, receipt:FixtureReceipt, authenticated_connection:DBConnection) -> FixtureSession | Dedicated actual runtime session validates scope/capabilities and sealed interval. SESSION/FIXTURE refuse owner/bypass/wrong/busy/shared scope or changed interval. |
| R validate_custody_binding(*, mode:Mode, custody_binding_path:pathlib.Path, approval_binding_path:pathlib.Path) -> ValidatedCustodyGrant | Reads installed protected custody and independent approval bindings against the fixed trusted profile. Caller-editable/unauthenticated paths, self-declared approval, missing predecessor or fake REAL evidence refuse CUSTODY/RECOVERY/REAL_NOT_READY. No caller verifier callback. |
| A import_validated_custody_grant(*, custodian_connection:DBConnection, grant:ValidatedCustodyGrant) -> OriginReceipt | Custody consumer imports immutable origin once, in UNINITIALIZED pool state; no reservable headroom yet. CUSTODY/GENERATION/DUPLICATE refuse wrong role/replay. |
| A bootstrap_store(*, custodian_connection:DBConnection, grant:ValidatedCustodyGrant, origin:OriginReceipt) -> StoreHandle | Verifies actual migration/schema/privileges and transitions that exact origin once to READY. SCHEMA/SESSION/GENERATION/DUPLICATE refuse; no reset or duplicate initializer budget. |
| A validate_store(*, connection:DBConnection, grant:ValidatedCustodyGrant, expected_store:StoreIdentity) -> StoreHandle | Actual origin/generation/liability/role check; read through qualified fixed ledger consumer. SESSION/SCHEMA/GENERATION/CUSTODY refuse mismatch or unproved store. |
| R prepare_rehearsal(*, spec:RehearsalSpec, fixture:FixtureReceipt, session:FixtureSession, grant:ValidatedCustodyGrant, ledger_sessions:LedgerSessions) -> PreparedRehearsal | Cross-validates protected spec/settings/source/runtime/fixture/store; no reservation or request. MODE/SETTINGS/REAL_NOT_READY/FIXTURE/SESSION refuse. Mode never comes from an approved bool. |
| A reserve_execution(*, store:StoreHandle, ledger_connection:DBConnection, grant:ValidatedCustodyGrant, request:ExecutionRequest, probe:BoundaryProbe or None=None) -> ExecutionHandle | Commits exclusive owner, whole tranche and seven original attempts. DUPLICATE/HEADROOM/LIABILITY_UNKNOWN/COMMIT_UNCERTAIN refuse; ambiguity remains encumbered. |
| A post_start(*, execution:ExecutionHandle, attempt:AttemptHandle, request:RequestIdentity, ledger_connection:DBConnection, probe:BoundaryProbe or None=None) -> PostStartScope | Context manager owns G, durable one-use permit and final L. __enter__() returns immutable PostAdmission(marker,attempt_id,body_sha256); __exit__(exc_type,exc,traceback) returns False and releases G without settlement; fixed client invokes its actual request within scope; exit releases G. BLOCKED/REQUEST_MISMATCH/DUPLICATE/COMMIT_UNCERTAIN refuse. Direct scope use is not proof a POST occurred. |
| A append_observation(*, execution:ExecutionHandle, attempt:AttemptHandle, observation:NumericObservation, ledger_connection:DBConnection, probe:BoundaryProbe or None=None) -> ObservationReceipt | Returns original IDs,event_ref,attempt_receipt,execution_receipt,publication_marker or None. Observer publishes relevant block before persistence. USAGE_CONFLICT rejects conflicting replay/misbinding; original numeric/effect evidence and uncertainty survive. |
| A reconcile_execution(*, store:StoreHandle, execution_id:UUID, ledger_connection:DBConnection, evidence:ReconciliationEvidence, custody_grant:ValidatedCustodyGrant) -> ReconciliationReceipt | Bookkeeping-only conservative original-attempt reconciliation. RECOVERY/CUSTODY/GENERATION refuse unverified no-entry/settlement/predecessor evidence. Return snapshot/evidence refs; never rearm old execution. |
| R run_rehearsal(*, prepared:PreparedRehearsal, provider_credential:str or None=None, probe:BoundaryProbe or None=None) -> RunReceipt | NO_PROVIDER returns with no factory/POST/reservation. LOCAL_FAKE/qualified REAL reserve and arm once, construct reviewed factory internally and run natural pass. Repeated run refuses DUPLICATE; absent REAL facts/authority refuses REAL_NOT_READY. Credential exists only in authorized future process, never receipts/probes. |

ReconciliationEvidence contains original execution_id, predecessor_ref, tuple of per-attempt no-entry/settlement EvidenceRefs and exact interpreted Amounts, plus independent custody/review refs. Caller claims/booleans are insufficient; REAL proofs must resolve through protected approved custody. ReconciliationReceipt contains execution_receipt,support_refs,released:Amount,next_generation_ref or Unknown; no permission-bearing return.

ExecutionHandle.attempt(*, step:str) returns the original AttemptHandle or refuses REQUEST_MISMATCH for unknown/U5. A foreign attempt ID also refuses REQUEST_MISMATCH before any effect. ExecutionHandle.snapshot() and StoreHandle.snapshot() return immutable ExecutionReceipt and store/liability snapshot respectively through qualified consumers. ExecutionHandle.publish_block(*, reason:BlockReason, attempt_id:UUID or None=None) -> BoundaryMarker is the accepted monotonic publisher; it cannot clear/rearm or release money.

Output-cap excess and monetary overrun are independent: compute cap_exceeded from completion count versus requested cap; compute slot_money_bound_exceeded and tranche_money_bound_exceeded only from known applicable exact charge versus the respective ceiling. Unknown evidence produces Unknown, never Known(False). The proposed (12,2049) example alone proves output-cap excess, not monetary excess. No replacement test number is selected here.

## 4. Minimum LOCAL_FAKE probe seam

A exports BoundaryProbe protocol with checkpoint(*, event:ProbeEvent) -> None. It has no authority-bearing return. Supplying any probe outside LOCAL_FAKE refuses PROBE_FORBIDDEN before effects. Callback raises publish a conservative block and fail ERROR; probes cannot replace factory, serializer, parser, prompts, ledger, session or custody validation.

ProbeEvent is immutable: checkpoint,execution_id,attempt_id or None,step or None,marker or None,event_ref or None,body_sha256 or None. No handles, connections, credential/header/prose, or writable state is passed. Blocking checkpoint calls occur outside S and database transactions; before_L/after_L may occur while G is held. Publication never waits for G. PostStartScope attaches the exact internally created marker; a callback report is not itself L/B.

| Checkpoint | Literal semantics |
|---|---|
| reserved / permit_commit_ack | After acknowledged durable commit; receipt reference supplied. They are not admission L. |
| before_L / after_L | Immediately outside the S-protected final transition, before any actual request; after_L carries immutable marker L created under S. |
| block_published | Immediately after S release; carries immutable marker B, before block persistence. It can pause persistence without delaying latch publication. |
| before_block_persist | Outside S/G before the ordinary persistence attempt; no permission reset. |
| request_entered | Fixed client reached its actual request call with original admission/body identity; not proof first byte or remote acceptance. |
| terminal / local_close | Actual parser terminal/local closure observations; neither settles charges. |
| first_byte | Endpoint-owned local witness evidence, not a fabricated production checkpoint from conn.request entry. D binds received-byte evidence to original request/attempt; source does not claim a physical byte marker it cannot observe. |

L/B marker order is an atomic internal immutable record made under S, delivered afterward. Markers lost on process death cannot be inferred from callbacks or rebuilt as proof; durable POSSIBLE_ENTRY remains conservative. D owns all synchronization, endpoint evidence, resources and controls. Its owned adapter needs separate physical command/dependency/ownership review; db_util fixed-resource/superuser setup remains excluded.

## 5. Handback and limits

The interface record is the literal compatibility handoff, not witness authorship or acceptance. D remains the26-case maker; F/root check compatibility and privileges. Runtime proof must include authenticated non-owner denial of direct ledger/origin/observation writes and effective tenant isolation, plus protected custody outside runtime write authority. Installation, actual grants, immutable interval, normal gate collection and real billing/custody/fire facts remain unproved. PS69/70 only cover fictional N7/M2048. Root subsequently reports PS71–84 registered; the two additional monetary vectors await separate registration. This record selects no witness value and does not authorize an auxiliary tenant or its physical setup. R138/R143/Q22/Q33 and every hold survive.

Read complete5819-byte brief SHA25676d1bfa4da5a5ce1555e951fa69c3d4efb0b37c085b98b264483b90654673b1d and D's whole11343-byte first return SHA256a74972b04bcac69029625b40508981cb91321a1f616cedf471d905f5d3463631. Reused accepted42477-byte plan SHA2565d45fcd164ac364821b0e1aee02d158eca1b59e6a91bd117499c4156efbc6de0 and qualified PR263 scope. No further source admission, execution or contact-bearing display occurred; no guard refusal. Only this named record is to be saved. Stop for preservation and different compatibility check.

# Controlling append — three literal API corrections, 2026-10-02

Prepared 2026-10-02 08:38:23 UTC; T0/off cliff, requested GPT-6.1 Sol High; serving telemetry unavailable. Preserve the original20163-byte prefix SHA256e55e95c034e436da8e37429c7587a5ccbfa091f91a398e280b1f6ed88ae415bc. This supplements §§2–4 only; architecture, real factory, custody, witness authorship and every hold remain unchanged. Proposed/unimplemented; runtime NOTRUN.

## C1. Fixed step bridge

At the fixed rehearsal observer entry of the reviewed factory's generated call(step,prompt,on_progress), before AttemptHandle lookup/RequestIdentity construction, use exactly this closed map:

| Pipeline/factory input | Ledger/request/probe identity |
|---|---|
| u1 | U1 |
| u2 | U2 |
| u3 | U3 |
| u4 | U4 |
| u6 | U6 |
| u7 | U7 |
| u8 | U8 |

Keep pipeline/parser calls lowercase. Ledger/request/probe interfaces accept only those uppercase identities. No arbitrary case normalization: uppercase input at the lowercase factory bridge, u5/U5, aliases and unknowns refuse REQUEST_MISMATCH before permit/request effects. A second mapped invocation of an already consumed slot refuses DUPLICATE; neither aliasing nor lookup creates another attempt, owner or budget. ExecutionHandle.attempt continues to require uppercase. Observations use the original mapped attempt ID.

## C2. Nonnegative exact money domain

Every Known monetary rate, allocation, incurred/pending/reserved/remaining amount, extra/shared ceiling is an exact Fraction greater than or equal to zero. Explicit Known(Fraction(0,1)) remains distinct from Unknown. The positive-denominator/integral-component invariant additionally requires a nonnegative raw numerator; validate raw serialized components before constructing/normalizing Fraction. Negative denominators cannot be normalized into an accepted input.

| Validation consumer | Named refusal before effect |
|---|---|
| validate_custody_binding, import_validated_custody_grant, bootstrap_store, validate_store | CUSTODY for negative/malformed origin/allocation/prior-liability money; no origin installation or READY transition. |
| prepare_rehearsal, reserve_execution | SETTINGS for invalid terms/rates/ceilings; CUSTODY for invalid grant liabilities. No reservation; Unknown cannot authorize REAL or become headroom. |
| reconcile_execution | RECOVERY for negative amounts, unsupported refund credit or unverified reduction; preserve prior liabilities. |
| append_observation | Preserve malformed/negative raw numeric evidence on the original attempt with Unknown interpretation; USAGE_CONFLICT when interpretation/replay is refused. No zero substitution. |

A genuine positive charge above its ceiling stays exact and uncapped; publish the appropriate block. An intermediate negative difference is not pending-credit or a refund: retain actual incurred exposure and classify remaining liability from evidence. Unknown and output-cap/slot-money/tranche-money outcomes retain their separate representations. No billing exception or new test vector is chosen.

## C3. Actual-run handle access and durable evidence

| Home and exact signature/type delta | Closed behavior |
|---|---|
| R PreparedRehearsal.live_execution(*, execution_id:UUID or None=None) -> ExecutionHandle or None | LOCAL_FAKE-only checked accessor. PROBE_FORBIDDEN otherwise; SESSION for a different process; REQUEST_MISMATCH for a supplied identity different from prepared.request.execution_id. |
| A read_execution_receipt(*, connection:DBConnection, store:StoreHandle, execution_id:UUID) -> DurableReceiptLookup | Read-only qualified lookup of that exact execution and original attempts. Dedicated authenticated non-owner AUTOCOMMIT/IDLE connection; reject busy/shared/wrong-role SESSION, wrong store/generation GENERATION. No S-held query. STORE_IO raises RehearsalFailure; unavailable evidence never becomes empty/zero. |
| A DurableReceiptLookup | state=FOUND or NOT_FOUND; execution_id:UUID; execution_receipt:ExecutionReceipt or None; marker_history:MarkerHistory; read_snapshot_ref:EvidenceRef. NOT_FOUND describes this qualified read snapshot only, not proof no possible liability existed or that an uncertain transaction cannot commit. |
| A MarkerHistory | state=VERIFIED_PREFIX,PARTIAL or UNAVAILABLE; markers:tuple[BoundaryMarker,...]; horizon:Known[int] or Unknown; proof_ref:EvidenceRef or None; reason:UnknownReason or None. |

Before internal reservation commit/acknowledgement, live_execution returns None. None is not no-liability proof, including ambiguous commit. Only run_rehearsal publishes its actual original handle after acknowledged reservation and before the reserved probe. Independently calling reserve_execution cannot attach a substitute to PreparedRehearsal.

Publication/access uses a short private access lock outside S, G and database transactions; no callbacks occur under it. Concurrent same-process access returns either None before publication or the identical original handle afterward. After completion the same handle remains available for original attempts/snapshots; inherited handles in another process refuse. The accessor performs no reservation, arming, phase change, reset, release or request. Returned handles retain their existing checked methods and cannot add authority or bypass the run.

Durable lookup returns receipts only, never reconstructed ExecutionHandle/AttemptHandle or permission. VERIFIED_PREFIX requires a qualified durable sealing/capture proof covering all L/B markers through the stated horizon; markers have contiguous order1 through that horizon. Proved empty prefix requires Known(0), empty tuple and its proof. Later events are not excluded by a prefix. Persisted subsets without completeness proof are PARTIAL, even when empty; missing/unavailable marker evidence is UNAVAILABLE with Unknown horizon. Death after in-memory L/B but before persistence cannot fabricate complete/empty history. Neither lookup nor receipt releases liabilities, rearms or mints an owner.

## Closure

D's complete4048-byte compatibility review SHA2563b0ee45e8677e9bc62279a210e1fad596787f5c9b00377bc63e029a5e3fd9aa9 and complete4357-byte brief SHA256329cf40433ab0cbbf051441e0389292304622738009817c4116f04d714d4b79e were read with explicit display redaction. No new product source was read. PS71–87 are now reported recorded/checked; PR265/PS87 cover auxiliary descriptor preparation only, preserving positive seed/NULL activation and zero auxiliary provider requests. No auxiliary seating/support is granted here.

No new code, witness control, runtime, DB/provider/Git/private/held access, contact-bearing display or guard refusal. The single append is handed to root for preservation and D's different compatibility recheck; stop.
