# ACT1 first store and reader contract

2026-10-04 · T2, static-only, report-only. **Proposed; different checker/root acceptance required before product dispatch.** This closes D3's engineering choices for one fictional software slice. It does not close the remaining ACT1 domain, source, native or real-use obligations. Parent plan: 59,279 bytes / `7b00486e06b0d6b8d2eeea3916b36e530a0df078d637f8aa3809b48397214b89`. Door: 14,352 bytes / `c80a16b4510215e62bff7a133833adad3934dd65c350a8013451b57656ed0408`.

## 1. One slice, one owner

Freeze internal capability **`notification.delivery`**, purpose **`wire_entry`**, scope **`notice`**, with exact `(tenant_id, notice_id, approval_id)`. Owner is the existing notification delivery service: `notify/send.py::run_send`, `_drive_queued`, `resume_send` and the deferred re-entry owner. This identifier describes an engineering contract; it grants no real-campus authority and does not enlarge ACT0's `ride_back.terminal` purposes.

First implement **a durable store and currentness reader**, independently reviewable before wiring it into those consumers. The store accepts only a literal provenance class `fixture_declared`; this is an explicit limit on evidence, not a permissive runtime mode. A real tenant always refuses `MISSING_BINDING` for actual gate evidence. A caller cannot switch modes, substitute a boolean `activated_at`, or promote a fixture record into founder/campus ratification. Later real evidence needs a separately checked exact contract and migration; no dormant permissive real-mode branch is installed now.

The fictional positive exercises the same SQL transitions, composite keys, required sources, canonical commitments, currentness, revoke and reader that this slice implements. **It does not acquire runtime permission to reach a provider.** Reader output states its fixture provenance. The eventual native fake-positive assignment must establish fictional data, test-only custody, an independently verified in-process fake callback and absence of provider/socket reachability through its actual fixture/import/runtime boundary. A caller-controlled `wire='fake'` string proves none of that. This slice adds no alternate send engine, fake bypass, test flag in production flows or provider endpoint. Real provider consumers cannot accept `fixture_declared` as real-use evidence.

**Candidate persistence: none.** `build_bundle_request` is an ephemeral typed proposal; only the narrow registrar can insert a durable bundle after its SQL checks. Ordinary logged-in application callers have read-only access to safe decisions. No candidate table or candidate-write HTTP route is part of this first slice. Correction is a fresh bundle, never a mutated candidate promoted in place.

## 2. Exact source bindings and required members

Required members are six fixed source commitments plus the explicit fictional provenance class. They are engineering members, **not assertions that PR195's real gates are complete**:

| Member | Existing source / typed key | Version and committed fields |
|---|---|---|
| `tenant_clock` | `spine.tenants`, UUID `tenant_id` | Source encoding v1; UUID, `synthetic`, `timezone`. Require stored `synthetic IS TRUE`, a non-NULL timezone recognized by the current owner. This proves fixture mechanics only; actual staff-chosen IANA seating remains owed |
| `actor_seat` | `spine.operators`, UUID `operator_id` with same `tenant_id` | UUIDs, `active`, `display_name`; require active and nonempty name. This does not certify approving role, R215 consent/public name or founder custody |
| `notice_words` | `spine.notices`, UUID `notice_id` with same `tenant_id` | UUIDs, `card_id`, exact approval pointer, `template_release`, `template_id`, `template_slots`, `instruction`, `urgency`, `safety_adjacent`, `harm_correction`, `expiry`. The content fields remain in their current home; only digest/reference is stored |
| `signed_approval` | `spine.approvals`, UUID `approval_id`, same tenant/card as notice | Exact `rendering_hash`, snapshot reference and complete artifact commitment. Require approval pointer/card coherence and signed-content keys. This binding does not replace the existing `compose.artifact_hash`/send comparison or case approval |
| `send_policy` | Fixed keys `global_send_freeze`, `blast_radius_cap` in `spine.send_policy`, plus own row in `spine.tenant_send_freeze` or a typed absent row | Commit each value and its existing version if present, and explicit presence. Global freeze must have boolean `frozen`; cap must have non-bool integer `cap`; missing/malformed global rows refuse. Missing tenant freeze keeps the incumbent false semantics. No arbitrary policy key, new cap, quiet-hours default or campus number is minted |
| `case_token_set` | Own `spine.approval_tokens`, `approval_id`, exact kind `case` | Ordered token UUID/digest/revoked-state set; empty set is representable and is not mislabeled revoked. Preserve incumbent case-token live/revoked semantics; addition-policy tokens cannot satisfy this binding |

The fixed member bitset is `0b111111` (SQL integer 63). Each digest is required; no nullable slot or free-form membership list exists. There is no generic `source_key`, arbitrary path, URL resolver, callback or owner-selected JSON schema. Source versions are **encoding version 1 plus exact current source commitment**, not invented row counters. Immutable approvals/releases retain their existing identities; mutable sources additionally participate in the source epochs below.

PR195 gate owners PG1, VC1, PO1, KY1, LG1, AV1, EX2, SEC7, ACT0, ACT1, PRES1 and JC1 remain separately owed. No actual approving scope/consent, campus number, reviewed/seated word variant, provider/key custody, emergency standing artifact, retention act, external witness or person-judgment authority is admitted by these six members. `inspect_real_readiness` returns the exact missing gate identifiers; it never reports complete campus activation from this slice. No secrets, endpoints, contact values or raw identity assertions enter the new store.

## 3. Literal relational shape

Use dedicated schema **`activation`**, with no application CREATE right. Lane S migration is `01NN_notification_activation_store.sql`, number allocated only at integration. Four tables; no new sequence and no modification of `tenants.activated_at` in this first slice:

### `activation.global_source_epoch`

`singleton smallint PRIMARY KEY CHECK (=1)`; `epoch bigint NOT NULL CHECK (>=0)`. Exactly one row seeded to zero by the migration owner. No DELETE/TRUNCATE or caller INSERT. It is an invalidation fence, not policy/configuration. Its mutation cannot grant authority.

### `activation.campus_control`

`tenant_id uuid PRIMARY KEY REFERENCES spine.tenants`; `source_epoch bigint NOT NULL CHECK (>=0)`; `authority_revision bigint NOT NULL CHECK (>=0)`; `last_act_id uuid NULL`; `last_act_digest bytea NULL`, exactly 32 bytes when present. Pair-null rule: both last-act fields NULL iff authority revision is zero. Controls are explicitly provisioned by migration/fixture owner, once per tenant; no application auto-provision. Missing control refuses `MISSING_BINDING`. The control does not assert activation. Same-tenant deferred FK from `last_act_id` to acts; no mutable authority flag.

### `activation.notice_bundles`

All columns required unless marked NULL:

- `tenant_id uuid`, `bundle_id uuid`; primary key `(tenant_id,bundle_id)`.
- `encoding_version smallint CHECK (=1)`; `capability text CHECK (='notification.delivery')`; `purpose text CHECK (='wire_entry')`; `scope_kind text CHECK (='notice')`; `provenance_class text CHECK (='fixture_declared')`; `required_members smallint CHECK (=63)`.
- `notice_id uuid`, `approval_id uuid`, `actor_operator_id uuid`; exact same-tenant FKs to existing notice/approval/operator (add UNIQUE `(tenant_id,operator_id)` to operators; existing notice/approval composite uniques already exist). Trigger also checks matching notice/card/approval.
- `source_epoch bigint CHECK (>=0)`, `global_source_epoch bigint CHECK (>=0)`.
- `tenant_digest bytea`, `actor_digest bytea`, `notice_digest bytea`, `approval_digest bytea`, `policy_digest bytea`, `case_tokens_digest bytea`, `bundle_digest bytea`: each exactly 32 bytes, no NULL.
- `supersedes_bundle_id uuid NULL`: same-tenant FK, not self. Replacement is a new row; no inherited acts.
- `recorded_at timestamptz NOT NULL`: assigned by SQL trigger using database time, caller value rejected.

Bundle insertion is permitted only to registrar. The BEFORE INSERT trigger reasserts tenant, locks the control, checks stored fiction, re-reads all six members, derives epochs/digests and verifies any caller-supplied commitment against those derived bytes. Server fields are not advisory. Any missing/malformed/currentness/coherence failure rejects the entire INSERT. Bundle rows are INSERT-only; ENABLE ALWAYS no-UPDATE/no-DELETE/no-TRUNCATE triggers and ACLs both protect history.

### `activation.notice_acts`

- `tenant_id uuid`, `act_id uuid`; primary key `(tenant_id,act_id)`; `request_id uuid`; UNIQUE `(tenant_id,request_id)`.
- `bundle_id uuid`; composite bundle FK. `act_kind text CHECK IN ('ratify','authorize','revoke')`.
- `actor_operator_id uuid`, same-tenant operator FK. `provenance_class text CHECK (='fixture_declared')`.
- `prior_act_id uuid NULL`, same-tenant act FK; `expected_revision bigint CHECK (>=0)`; `revision bigint CHECK (>0)`; UNIQUE `(tenant_id,revision)`.
- `request_digest bytea`, `previous_digest bytea`, `act_digest bytea`: exactly 32 bytes. The all-zero previous digest is allowed only for revision 1.
- `recorded_at timestamptz NOT NULL`, assigned by SQL, caller value rejected.

Capability/purpose/scope are inherited by FK from the immutable bundle, not duplicated as independently mutable fields. `ratify` has `prior_act_id NULL`; `authorize` points to one matching unrevoked ratify; `revoke` points to the exact matching authorize. An authorization may have at most one revoke (partial unique index on `(tenant_id,prior_act_id)` for revoke). One ratification has at most one authorize (same shape for authorize). All acts are INSERT-only with ENABLE ALWAYS guards. A revoked authorization never becomes live again; replacement requires a fresh bundle and fresh ratify/authorize. Neither resetting source values nor reactivating a seat revives an old pin.

There is no `reviewed=true`, permanent new person ID, free-form signature, secret, contact, copied word body or real-human authority enum. The fixture actor names which existing fictional seat the mechanics concern, not which real human wielded a credential.

## 4. Canonical bytes and SQL-enforced transitions

### Canonical encoding

Freeze two distinct encodings; do not reuse either as the incumbent artifact hash:

1. **Source commitment v1:** `SHA256(UTF8('ACT1/source/v1/' || member || '\n') || UTF8(source_jsonb::text))`. `source_jsonb` is a fixed positional array produced in SQL from exactly the fields in §2, with nested artifact/slots kept as JSONB and case-token arrays sorted by UUID. UUIDs are canonical lower-case text; timestamps are rendered as signed decimal UTC microseconds from Unix epoch; bytes as lower-case hex; no locale/session timezone dependency. Absent tenant-freeze is the explicit array `['absent']`. PostgreSQL JSONB text is the declared source serialization; Python consumes these SQL-derived digests and never reconstructs a competing JSON serializer. A PostgreSQL encoding change must fail old comparisons; migration/review is required before changing encoding version.
2. **Bundle/request/act commitment v1:** fixed field order, domain header UTF8 followed by `LP(field)` where LP is unsigned 32-bit big-endian byte length then bytes. UUIDs are raw 16 bytes; nonnegative integers are 8-byte unsigned big-endian; finite identifiers are exact UTF8 literals; digest fields raw 32 bytes; optional predecessor is `0x00` for NULL, otherwise `0x01` + 16 UUID bytes. No floats. SQL and Python independently share published vectors; SQL is authoritative at insertion. Bundle order is the schema columns through the six digests and predecessor, excluding `bundle_digest`/database timestamp. Request order is tenant/request/act/bundle/kind/actor/prior/expected revision, including NULL marker. Act order is request digest + assigned revision + previous digest + database recorded-at microseconds. SQL uses `pg_catalog.sha256(bytea)`.

The timestamp excluded from a bundle/request commitment is not supplied human evidence. The act includes database time for its local history commitment. Existing signed notice validity still uses `notify/compose.py::artifact_hash` and `_drive_queued`'s exact comparison. An ACT1 source digest does not certify that signature or rendered text.

### Universal SQL rules

Registrar direct INSERT is deliberately allowed but **does not bypass** these rules:

- `bundle_before_insert` computes/validates all six current commitments and exact closed scope. An altered key, digest, member bitset, source epoch, actor or foreign-campus link is rejected even if service validation is skipped.
- `act_before_insert` takes the fixed locks below, asserts context and `fixture_declared`/stored fiction, re-reads the bundle sources and current epochs, checks actor active and identical to the bundle's actor, and computes request digest. It requires `expected_revision = control.authority_revision`, assigns revision `+1`, previous digest from control, and database time/act digest. Supplied inconsistent server fields reject.
- For `ratify`, no prior act; for `authorize`, prior must be this exact bundle's ratify, with same actor and no existing authorize; for `revoke`, prior must be this exact bundle's authorize and not already revoked. Revoke can always stop its existing authorization even if its source bundle is now stale or its actor disabled: it still requires the narrow registrar/context and exact target, but must not require readiness that would prevent a stop. The recorded actor remains the bound existing seat; this does not invent real-role termination policy.
- `act_after_insert` advances control to the derived revision/last-act/digest. `control_before_update` refuses any authority transition without the corresponding already inserted exact next act. A caller cannot skip a revision, reset the pointer, overwrite the chain or manufacture a control update. Source-only invalidation updates may change only source epoch, by exactly one, under the audited invalidator role. No other control fields move.
- A deferred constraint trigger checks at commit that all inserted acts form a contiguous chain ending at the control's exact revision/pointer/digest. Multiple lawful acts in one transaction can form that chain; a partial transition cannot commit. Act/bundle FK and immediate guards cannot be deferred into a foreign-scope success.
- Local `act_digest` is a SQL-derived append-history commitment; every committed revision has exactly one act and its digest. UPDATE/DELETE/TRUNCATE are denied even to registrar. This is **not yet the sealed proof/export chain**. The ACT1 `access.campus_authority_changed` event, stage-to-proof coupling, fold/export and held verifier binding remain required domain completion. Do not describe local row commitment as externally witnessed proof.

Idempotent replay is service-defined but SQL-safe: exact `(tenant_id,request_id,request_digest)` returns the existing act without mutation. A direct duplicate INSERT raises unique violation; it does not consume another revision. Same request ID/different bytes is `REPLAY_MISMATCH`. A new request against an old revision is `STALE_REVISION`. There is no replay grace or timer that can create effect.

Residual trust is explicit: the registrar credential controls **fixture declarations only**, not real founder/campus truth. A privileged migration owner/superuser can alter schema/triggers and remains outside runtime guarantees. Genuine human consent, provenance and credential custody cannot be established by these SQL predicates. This contract creates no real issuance permit and no standing delegation. A later real authority importer must supply its accepted actual custody/issuance/replay contract before any real act class is representable.

## 5. Exact ACLs, hooks and lock protocol

### Roles and grants

Proposed roles `spine_activation_registrar` and `spine_activation_invalidator` are NOLOGIN, NOSUPERUSER, NOBYPASSRLS, NOCREATEDB, NOCREATEROLE, NOREPLICATION; no application membership in either. No password, LOGIN or real credential is seated. Fixture harness may assume registrar only under its later bounded runtime assignment. Invalidator is not granted to any runtime caller.

All four tables are owned by the actual migration creator, which is identified and frozen by the migration apply witness. Revoke all PUBLIC and inherited application grants on new objects. FORCE RLS on the three tenant tables, both USING and WITH CHECK `tenant_id = spine.current_tenant()`. Global epoch has only singleton mechanics and no person data.

| Principal | Exact grants |
|---|---|
| `spine_app` | USAGE on activation schema; SELECT on safe reader projection only, and EXECUTE on read-only source/decision functions if required. No base-table DML, no control DML, no registrar/invalidator membership, no schema CREATE |
| registrar | USAGE schema; SELECT on the four tables; INSERT on bundle and act input columns; UPDATE only `authority_revision,last_act_id,last_act_digest` on control for invoker trigger's derived transition. SELECT only on the exact source columns used by §2. No source DML, no source_epoch/global_epoch UPDATE, no control INSERT/DELETE, no table/trigger/function ownership |
| invalidator | USAGE schema; SELECT tenant key/control epoch as needed; UPDATE only `campus_control.source_epoch` and `global_source_epoch.epoch`. No bundle/act INSERT/UPDATE/DELETE, authority_revision/pointer writes, source writes, grant creation, role membership or schema CREATE |
| migration/fixture owner | Initial singleton/control provisioning and DDL under the existing gate; not a runtime authority principal |

No sequences are created or granted. Functions are plain CREATE with fixed signatures, not caller-replaceable bodies. Default function EXECUTE to PUBLIC is explicitly revoked. For **the actual creating role**, `ALTER DEFAULT PRIVILEGES ... IN SCHEMA activation` revokes table/sequence/function grants from PUBLIC and spine_app and does not install wildcard grants. Existing `0116` spine defaults remain observed; dedicated activation schema has no inheritance from them, and exact new-object ACLs are tested. A future object made by the real creator must remain inaccessible until explicitly granted. Any future creation inside `spine` still requires an explicit post-0116 REVOKE; this slice is not evidence that arbitrary future authority objects there are protected.

The safe projection exposes tenant, notice, bundle/act IDs, epochs/revision, fixture provenance and finite reason identifiers only. Do not use an owner-bypassing ordinary view: use an invoker read function or security-invoker view on the actual supported PostgreSQL version, and prove RLS on the application role. Caller tenant/context is asserted; body tenant/actor is not accepted by an HTTP route. This slice creates no HTTP route.

### Finite source-change audit entry

**One narrowly audited SECURITY DEFINER trigger function**, `activation.invalidate_owned_source()`, is owned by the isolated invalidator role. It can only increment an epoch; it cannot insert authority, change a grant, modify a source, issue credentials or call a provider. This is the exceptional definer entry, not an unaudited authority shortcut. Its code and attachment list are part of the exact migration checker review.

- `SET search_path = pg_catalog, pg_temp`; every non-catalog table/function reference is schema-qualified; no dynamic SQL, user identifiers, arbitrary callback or imported source resolver.
- Revoke EXECUTE from PUBLIC, spine_app and registrar. Trigger invocation is the attached database path; direct call of a trigger-returning function is invalid and must be covered by a direct-invocation control. Callers cannot create/replace functions/triggers or change the attachments. No parameterized ordinary-call wrapper exists.
- Validate TG_OP/TG_RELID against only the attached literal table identities below, and validate the changed columns/row keys. Reject unknown relation/operation, invalid context and mismatched row tenant. For tenant sources, parse `spine.current_tenant()`, assert it equals the source row's tenant, and execute UPDATE with an explicit own-tenant predicate plus FORCE RLS. It preserves the caller context; it never sets a caller-selected tenant or disables row security.
- Global policy change increments only the singleton global epoch. It still requires valid trusted caller tenant context and an allowed actual source-writing principal. It neither scans every campus nor bypasses tenant RLS.
- The effective caller is the actual authenticated/SET ROLE principal, not a body field: admit `spine_app` for its existing source writes and the exact applying/maintenance principal frozen by the apply witness. Derive the effective role from authenticated session/SET ROLE state; SET ROLE ability depends on actual membership. An arbitrary GUC named actor/role is not accepted. No new maintenance principal or standing role grant is created.
- Hook ownership has only the epoch column grants listed above. `control_before_update` separately admits only this actual invalidator current_user for a source-epoch increment. The function's SQL and trigger metadata must be checked for direct grant/pointer writes, identity/context bypass and search-path hijacking. Fixture role custody proves those ACL mechanics, not production human custody.

Exact attachment list, **not a promise about unseen Python writers**:

| Table / changes | Source fence |
|---|---|
| tenants UPDATE `synthetic,timezone` | Own control source epoch; any relevant change stales old bundles |
| operators INSERT/DELETE, UPDATE `tenant_id,operator_id,active,display_name` | Affected own tenant source epoch; changed tenant/ID is rejected for referenced rows by FK/context. Credentials and OIDC not admitted source fields; session authentication remains separately checked |
| notices UPDATE `approval_id,card_id,template_release,template_id,template_slots,instruction,urgency,safety_adjacent,harm_correction,expiry`, or ending/invalidation state transition | Own epoch. Normal `approved→dispatching→notice_active` and same-state bookkeeping do not invalidate unchanged authority. Any other state transition affecting a bound notice invalidates, preventing a terminal→live source rollback from reviving an old bundle |
| approval_tokens INSERT/DELETE/UPDATE affecting kind `case` identity/digest/revoked state | Own epoch; addition-policy-only changes do not impersonate case revocation |
| tenant_send_freeze INSERT/DELETE/UPDATE `frozen` or version | Own epoch |
| send_policy INSERT/DELETE/UPDATE the two fixed key rows or their value/version | Singleton global epoch |

Immutable approvals/artifacts/template rows are re-read by exact commitment and do not require mutable-writer hooks. New immutable objects cannot repoint a signed notice without its pointer hook. Snapshot/audience/member consent/content authenticity and other notice obligations remain the notification owner's existing checks; this reader does not replace them or claim all their writer closures. Every mutation of the admitted mutable fields, including direct SQL, passes these triggers at ordinary privileges. Missing hook, disabled hook by owner, or an unqualified creator/caller is a failed source binding, not cached readiness.

### Locks

Use READ COMMITTED only. Store mutation owns: global epoch FOR SHARE → tenant FOR UPDATE → own control FOR UPDATE → immutable source/act reads (no source-row locking). Current reader takes global epoch FOR SHARE → tenant FOR SHARE → control FOR SHARE, then re-reads sources. Future card entry adds card FOR NO KEY UPDATE after those guards, before domain rows. Do not acquire source-row FOR UPDATE/SHARE after control: source-writing statements acquire their source row first, then their hook's epoch lock. Plain MVCC source reads avoid that inverse-lock deadlock. Hook global writes take only global epoch; tenant hooks take only own control epoch. Global first avoids mixed counter/tenant inversion. The precise order is witnessed with separate connections; SQL source prediction is not a race result.

Once a reader holds both epochs, a source writer may have uncommitted row changes but cannot commit their invalidation before the reader releases its guard. Reader sees the prior committed source; that admission orders before the source change. A source change committed first bumps an epoch and stales the bundle. A failed source write rolls back its epoch bump. This local serialization is not remote provider recall. Future adapters must retain guards across their defined local entry interval; its handshake remains unqualified below.

## 6. Reader and domain binding

Python exact types: UUID for all IDs; non-bool `int` for versions/epochs/revisions; `bytes` length 32 for commitments; closed `Literal` identifiers; timezone-aware datetime only for database observation time. No arbitrary dict in public input. `BundleRequestV1` contains tenant/notice/approval/actor/bundle IDs and optional predecessor; server derives commitments. `ActRequestV1` contains request/act/bundle IDs, closed kind, actor, prior ID if required and expected revision. Claimed tenant is checked against trusted caller context; caller does not supply a provenance class or server timestamps. Direct SQL input grants exclude generated server fields; triggers reject any bypassed/mismatched field.

Symbols in `packages/spine/activation/authority.py`:

- `build_bundle_request(...)`: ephemeral typed proposal.
- `record_fixture_bundle(conn, registrar_context, request)`: owned transaction, direct-table checks also enforced by SQL.
- `apply_fixture_act(conn, registrar_context, request)`: owned transaction; exact idempotent return/refusal.
- `require_notice_authority(cur, witnessed_tenant, notice_id, approval_id)`: closed reader, no automatic mutation. Returns `FixtureDecisionV1(tenant_id,notice_id,approval_id,bundle_id,authorize_act_id,authority_revision,source_epoch,global_source_epoch,bundle_digest,provenance_class,observed_at)` or typed refusal. It never returns a real permission decision.

Reader requires current exact scope, source epochs/digests, actor active, a current accepted notice state (`approved`, `dispatching`, `notice_active`), matching ratify→authorize with no revoke, and stored fiction. It preserves existing freeze refusal. Return `MISSING_BINDING` for real gate evidence or absent control; `UNAUTHORIZED` for no matching fixture authorize; `STALE_SOURCE`, `SCOPE_MISMATCH`, `REVOKED`, `FROZEN`, `CONTEXT_INVALID`, `MALFORMED_SOURCE`, `REPLAY_MISMATCH`, `STALE_REVISION` are closed refusal codes. DB/infrastructure failure stays a loud error, never an empty success. No boolean cache is accepted.

**Owed actual integration**, not part of store/reader acceptance: initial `run_send` preflight before `claim_for_send`/executed/mint; mandatory each-delivery check before queued→sending and adapter entry; resume/deferred head plus every-row checks; exact typed bundle/act/revision/epochs pinned in the existing delivery/outbox provenance. No new receipt/delivery engine. Initial absence preserves pending outbox, approved notice and no minted rows. Later revoke preserves lawful prior claim/mint/entered outcomes and stops the next queued row. Never auto-repin old approval or requeue uncertainty.

The incumbent dispatcher still requires autocommit/IDLE/READ COMMITTED for durable releases/executed state. No caller transaction wraps `proceed_to_wire`. SEC-7b owned-transaction reconciliation and source-currentness/guard-to-adapter handshake need their exact independent native witnesses before domain acceptance. `sending`/ambiguous, stable delivery reference and no resend after worker loss remain mandatory; local entry is no receipt and no physical recall. Fake isolation, actual proof-event continuity, held routes/verifiers/worker/deferred coverage and all real acts remain owed completion.

## 7. Small implementation and independent pairs

Maker-owned files: `db/migrations/01NN_notification_activation_store.sql` (queue number unset); `packages/spine/activation/__init__.py`, `authority.py`; no HTTP route, parent-plan edit, provider adapter or notification cure in this first store/reader slice. SQL symbols: source canonical functions, bundle/act canonical functions, `bundle_before_insert`, `act_before_insert`, `act_after_insert`, `control_before_update`, deferred chain check, immutable guards and the one audited invalidator. All operative parsed inputs/declarations remain product/instrument-owned.

A different witness maker owns `test_notification_activation_store.py` and the later native setup closure. F2's incumbent B2 files/fixture/oracle are independently owned and untouched. Necessary native bootstrap/import/actual role/creator evidence is still unearned. Direct `unittest.TestCase` owns a fresh DB and independent connections; no inherited TestCase or setup failure called behavioral red. All effect paths disabled until specifically authorized; no runtime here.

| Pair | Refusal/assertion | Positive control / mutant |
|---|---|---|
| Direct DML | Application INSERT bundle/act, control update and invalidator call deny; registrar malformed direct INSERT cannot bypass checks | Registrar exact fictional rows commit / remove trigger or regrant app DML |
| Closed source/scope | Wrong notice/approval/card/actor, altered digest, missing member, real tenant, caller provenance and timestamp reject | Exact six-member fictional scope commits / trust supplied digest or class |
| Ratify/authorize | Direct authorize without matching live ratify, wrong scope/prior/actor, revision skip and pointer-only update reject | Exact ratify then authorize advances contiguous local chain / service-only validation or remove deferred check |
| Change/currentness | Each whitelisted direct source mutation bumps correct epoch and old decision refuses; failed mutation leaves epoch unchanged | Normal approved→dispatching bookkeeping preserves exact bundle / omit hook or accept epoch drift |
| Global/context | Global policy mutation bumps singleton; foreign tenant context cannot invoke own-source invalidation or read A as B | Own context succeeds / unqualified TG_RELID, arbitrary GUC role, definer search-path attack |
| Replay/revoke | Duplicate request does not add revision; changed bytes reject; revoke blocks old authorize after source rollback/reactivation | Fresh replacement ratify/authorize can admit mechanics / live-wins or auto-repin |
| Coherence/atomicity | Foreign-campus FK/member reuse and transaction containing only partial chain reject; rollback leaves no act/revision | Exact same-campus chain and rollback control / single-column FK or separate commit |
| Present/future ACL | Actual creator's future table/function remains denied; registrar cannot grant/alter/disable guards; invalidator cannot mint act | Explicit safe read works / wrong default-privilege creator or PUBLIC EXECUTE |
| Encoding | Golden source/bundle/act bytes and NULL/empty/UUID/int boundaries agree independently | Exact published vectors / alternate serializer or missing length prefix |

These are new-contract acceptance pairs, not claimed incumbent reds. B2 remains the separately owned incumbent fake-callback baseline with reachable-source control; after cure its no-authority fixture must refuse. Its post-cure positive uses actual enforced authority mechanics with explicitly fictional/runtime-isolated evidence, never a fake wire label as authority.

Before unit completion: bound-file/per-hunk sabotage and bypass requirements, DRAFT design if a screen is later added, two nonbuilder landing checkers, full gate/CI/real clock/real clone remain. First store/reader acceptance earns no final-domain or real-campus verdict. No new reserved policy fork was found; residual actual acts remain with existing owners.

## 8. Source receipt, static boundary and manifest

Confirmed main: `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`. Previously qualified source identities/spans in the corrected parent plan remain inputs; no repeated broad investigation. Newly necessary reads:

- `db/migrations/0004_intake_and_cures.sql`, complete: 11,447 bytes / `ec8c1c7458462fab436eb3a1b73d036b95aa91ee40b8ed84de14257f9f573d04`; composite tenant keys/approval-before-flight, not runtime proof.
- `db/migrations/0070_one_delivery_truth_with_its_guards.sql`, complete: 6,655 bytes / `7565760c2f81cb15f76c4edaa58623531ccaaa80c4e06ceece51b67138029ace`; single delivery truth and commit-before-wire semantics.
- `packages/spine/notify/compose.py`, complete blob identity 53,354 bytes / `ddec23b8b4692840b36ee30fa03a5110fed5a8d409702ea34176da5e47dc9452`; semantic read complete `artifact_hash` 323–365 and preceding artifact fields. No full-module/import closure claim.

Focused re-reads: complete 0006 DDL and 0116 grants, operator DDL 0092 40–120, send `run_send` 522–580 and `_drive_queued` 803–903. 0106 relevant guard was re-read; long seed middle truncated, already qualified content rule remains the parent input. No new full deferred/worker/current writer implementation reading claimed. Names-only migration listing identified exact admitted locators; no held contents traversed.

Assignment brief read whole and verified: 6,036 bytes / `3695a7e9a08e6945a8edc84d221aacd5019814c0554d920b5392522b959af21c`. No held44/five consumers/worker-verifier sequences, private/vault/secret/client/transcript/raw37/raw47/Reading52/RET-R5/rejected checkpoint or stopped metadata accessed. Q39–Q45 and paid/provider/person/sealed/main/CI/landing/deployment holds persist. No native import/runtime, SQL, database, container, network, package/provider/paid action, Git mutation or test execution occurred.

**Manifest:** one new ordinary contract supplement only. The parent plan, F2 witness and all product/instrument/canon files are unchanged by this task. Sole write uses normal require_escalated; refusal would stop that exact step without a workaround. Return length/hash externally. Different checker/root owns review; no self-acceptance.

## 9. Final contract clarifications before freeze

These exact rules take precedence over any broader wording above:

- The source `send_policy` rows have required integer `version`; `tenant_send_freeze` also has required integer `version`. Commit those fields, not an optional version. No guessed row-version column is queried. Focused 0067 DDL re-read confirmed those actual fields; its already pinned identity remains the parent input.
- Use a **SECURITY INVOKER read function**, not a view whose PostgreSQL-version semantics are unresolved. An invoker reader needs underlying read privileges. Therefore `spine_app` receives SELECT on the four new metadata tables under the tenant-table FORCE RLS rules (global epoch is non-person singleton metadata), and EXECUTE only on finite read/canonical functions required by that reader. This corrects the narrower projection-only SQL grant in §5. New rows contain IDs/commitments/finite class, not raw names, words or contacts; transport output remains the safe projection. No application DML or authority-role membership follows from SELECT. Existing source SELECT privileges remain the current source-owned homes. Direct cross-campus table reads and function reads both require independent controls.
- An `authorize` INSERT must find **no other unrevoked authorization at the same `(tenant_id,notice_id,approval_id,capability,purpose)` scope**, even if that old authorization is stale. Under the control exclusive lock, SQL trigger checks that predicate across all bundles. Replace by exact old revoke, new bundle, new ratify, new authorize. Staleness is refusal, not implicit revocation or a silent grant replacement. Independent DML control removes this scope check and must catch two unrevoked competing authorizations.
- Add `global_epoch_before_update`: only the actual invalidator current_user may update the singleton epoch, by exactly `OLD.epoch+1`, keeping singleton key unchanged; no INSERT/DELETE/TRUNCATE after owner provisioning. Add immutable/identity guards on control to deny tenant-ID changes, DELETE/TRUNCATE and reprovisioning. Registrar control authority updates still require the exact derived act; invoker reader cannot mutate either counter.
- SQL derived source arrays have exactly the field order of each §2 row. Send-policy commitment order is global-freeze `[key,value,version]`, cap `[key,value,version]`, then tenant-freeze `[tenant_id,frozen,version]` or `['absent']`. Approval commitment is `[tenant_id,approval_id,card_id,rendering_hash_hex,artifact]`; snapshot reference is already inside the complete artifact and must be present/typed. Case-token elements are `[token_id,digest_hex,revoked_at_is_not_null]`, sorted by token UUID. Do not invent a mutable approval row version.
- Source-currentness is part of the existing fixture declaration machinery only. The store's local digests and read decisions do not assert `compose.artifact_hash` equivalence, actual signing, runtime isolation, sealed proof continuity or real gate completion. Those obligations remain with their named consumer/source owners before complete ACT1 acceptance.

This clarification adds no file, source-access expansion, runtime operation or real authority. The complete supplement is frozen externally after this append; different checker/root acceptance remains pending.

## 10. Finite correction after first-slice independent door

2026-10-04. Whole independent door read: 14,832 bytes / SHA-256 `433e006ae6b177644b51362b29619e49a1e66ed6030744b6f228e7e41101f842`. Root concurs with S1–S5 and authorizes this ordinary append. The original 37,955-byte prefix remains unchanged. **The following replacements take precedence over §§3–7 and §9 wherever their earlier wording differs.** The scope remains fixture-only store/reader; this corrects no B2 send path and supplies no real authority. Different checker/root byte review remains required before product dispatch.

### S1 replacement: executable locking ACLs and complete helper grants

PostgreSQL row-locking SELECT requires UPDATE privilege on at least one column of the locked relation. Supply a deliberately inert **`activation_lock_guard boolean NOT NULL DEFAULT true CHECK (activation_lock_guard)`** column on `activation.global_source_epoch`, `activation.campus_control` and `spine.tenants`. This tenant-column addition is part of the finite migration; it does not change synthetic/activated_at semantics or protect the historical activation timestamp. It provides a lock privilege without an unchecked source-write path.

For each of those three relations, add a **BEFORE UPDATE OF activation_lock_guard FOR EACH STATEMENT** trigger that unconditionally raises. It fires even for `SET activation_lock_guard=activation_lock_guard` and zero-row UPDATE statements. ENABLE ALWAYS. No runtime role may INSERT an explicit nontrue guard, DELETE/TRUNCATE the new epoch/control tables, remove the guard or ALTER/DISABLE its trigger. SELECT FOR SHARE/UPDATE does not execute an UPDATE statement and must succeed under the exact role. The guard column is excluded from source commitments and source invalidation attachment tests; it has no business value and can never mint a grant.

The ACL replacement is:

| Principal | Lock privileges, in addition to the earlier checked data grants |
|---|---|
| `spine_app` | UPDATE only `activation_lock_guard` on global epoch and campus control. Its existing tenant UPDATE privilege already permits tenant row locks, but the new tenant guard always refuses actual writes to this column. No new source/counter/authority DML is granted |
| registrar | UPDATE only `activation_lock_guard` on global epoch and tenants; UPDATE only `activation_lock_guard,authority_revision,last_act_id,last_act_digest` on control. Counter/pointer writes still require the exact checked inserted act and deferred chain; guard writes always refuse |
| invalidator | Earlier exact source_epoch/epoch UPDATE grants remain; these already permit its epoch-row locks. No guard-write grant is required; authority pointers and act/bundle DML remain denied |

The guard is an ACL mechanism, not an authorization claim. A later blanket grant/trigger disable is outside this contract and fails its direct-DML controls. Application's pre-existing general tenant source writes still pass the finite invalidation hooks. Existing tenant UPDATE does not permit application authority-counter writes on the separate activation tables.

**Schema/helper closure:** all three runtime principals get USAGE on `activation` and `spine`. Registrar gets the exact source-column SELECT rights already specified; invalidator gets only control/global epoch access and does not gain source DML. All three get EXECUTE on the existing zero-argument `spine.current_tenant()`. `pg_catalog` builtins used for UUID/byte/clock/encoding/hash and role resolution remain available through their existing catalog privileges; no grant on all user functions is added.

Freeze these finite helper families in the migration under explicit signatures: `activation.source_commitments_v1(uuid,uuid,uuid,uuid)` returns the six digests and epochs; `activation.bundle_bytes_v1(activation.notice_bundles)`, `activation.request_bytes_v1(activation.notice_acts)`, `activation.act_bytes_v1(activation.notice_acts)` return bytea; `activation.read_notice_authority_v1(uuid,uuid,uuid)` is the invoker read decision. All are SECURITY INVOKER, fully qualified and fixed-body. Application gets EXECUTE on source commitments and read decision only. Registrar gets EXECUTE on source commitments and the three byte encoders, plus read decision. Source commitment SQL does not call the bundle/request/act encoders; the read decision does not rehash acts through an ungranted helper. These dependencies are an exact closure, not wildcard EXECUTE.

Registrar also gets EXECUTE on the fixed trigger functions used by its bundle/act/control INSERT/UPDATE path and deferred chain check. Invalidator gets EXECUTE on the invoker control/global-update guards it triggers, plus `spine.current_tenant()`; no source/decision/canonical authority helper is needed by its epoch-only SQL. Immutable/lock-guard trigger functions are fixed trigger-returning functions, granted where their attached paths require them and revoked from PUBLIC. Direct ordinary invocation of a trigger-returning function must fail; attaching an extra trigger requires unavailable table ownership/DDL rights. Any actual nested helper added by implementation must be named in the checked signature/grant closure before source acceptance, not discovered by granting all functions.

The one SECURITY DEFINER invalidator remains the separately owned, explicitly audited epoch-only trigger from §5; callers do not get direct EXECUTE, runtime role membership or a callable wrapper. Its finite TG_RELID/operation/changed-field/effective-caller/tenant checks, fixed search_path, qualified SQL and direct-invocation refusal remain mandatory. The invoker control/global guards compare its actual current_user before accepting exactly-one source/epoch increments. No definer grant creation or source rewrite is introduced.

Independent actual-role controls: (a) application can lock global epoch and own tenant/control FOR SHARE, then read a valid fixture decision; (b) registrar can take its required global SHARE and tenant/control UPDATE locks and insert a lawful chain; (c) an admitted ordinary source writer can invoke the attached epoch hook; (d) explicit UPDATE of any guard, counter/pointer without a matching act, source rewrite by registrar, helper outside the finite grant closure or direct definer call refuses. Each missing UPDATE/USAGE/required EXECUTE grant is a separate permission-failure mutant; a privileged owner success does not satisfy these controls. Test lock success separately from actual UPDATE refusal.

### S2 replacement: actual-creator global future-function defaults

Keep explicit REVOKEs for every **existing new function** from PUBLIC/application/registrar/invalidator before the finite per-function grants above. Schema-specific defaults do not subtract global PUBLIC EXECUTE. For the exact actual creating role frozen by the apply witness, execute **global, without IN SCHEMA**, `ALTER DEFAULT PRIVILEGES FOR ROLE <frozen_creator> REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC`; also revoke any global default function EXECUTE for the three runtime roles if present. This is about future objects made by that actual creator; it does not retroactively revoke unrelated existing functions.

Then keep activation-schema table/sequence defaults restrictive and add no activation wildcard function grant. Existing `0116` schema-specific spine application grants are recorded as existing behavior, not copied into activation. Any explicitly intended schema-specific grant is separately identified; no broad replacement grant is invented to compensate for the global PUBLIC removal. A different future creator is outside the proved default recipe and needs its own actual-creator check.

Native pair: make a genuinely later-created harmless activation function under the frozen creator, without an explicit REVOKE; PUBLIC/application/registrar/invalidator must have no EXECUTE. Explicitly grant a separate harmless finite reader and prove it callable by its intended actual role. A mutant that performs only `IN SCHEMA activation REVOKE ... FROM PUBLIC` must fail the future-function assertion. Capture creator, global defaults, schema-specific defaults and effective current ACLs; this plan supplies no observed ACL state. Table/sequence future controls remain separate. No sequence is created for the authority store.

### S3 replacement: revoke branches before every readiness condition

`act_before_insert` first authenticates the narrow registrar SQL principal, asserts matching trusted tenant context, parses the closed kind and locks the relevant control. **For revoke, branch immediately**, before stored synthetic, current source/epoch, active-seat, freeze, expiry, notice state or current bundle-readiness checks.

Revoke acquires tenant FOR UPDATE then control FOR UPDATE; it need not lock/read the global epoch or current policy, because it creates no permission. It requires: exact same-tenant immutable target authorize and bundle; target bundle/act provenance literally fixture_declared; actor ID identical to that immutable bound target; exact prior-authorize reference; expected current authority revision; no earlier revoke of that target; and the checked next revision/request identity/local digest/deferred chain. The existing operator FK must remain coherent, but its current active value is not a readiness condition for this stop. Changed tenant.synthetic, stale sources, ended/expired notice, frozen/malformed policy and disabled actor do not block this branch. It never refreshes old source commitments or reauthorizes the target.

Only **fresh ratify and authorize** use the earlier global SHARE → tenant UPDATE → control UPDATE order and every current readiness check, including stored synthetic TRUE, exact sources/epochs, active actor and expiry prerequisite below. Target fixture provenance is immutable historical metadata; it is distinct from current tenant synthetic value. Direct SQL and service use the same trigger branches.

Controls: authorize an exact fixture, then separately flip synthetic TRUE→FALSE, disable actor, change words/clock/policy and end/expire the notice. In each case current reader refuses, direct scoped revoke still commits its stop, old authorize remains revoked after source rollback/reactivation/thaw, and replacement requires a fresh eligible bundle/ratify/authorize. Altered tenant/target/prior/actor or stale expected revision must still refuse revoke. Mutant: place any readiness test before the revoke branch, or let revoke clear/refresh an authorize rather than append its exact stop.

### S4 replacement: a positive bundle needs an existing exact future expiry

For this first store/reader **positive**, bundle insertion and fresh ratify/authorize require `notices.expiry IS NOT NULL AND expiry > database observation time`. The reader independently rechecks expiry against current database time at every call, even without an epoch change. Add closed refusal codes `EXPIRY_REQUIRED` for NULL and `EXPIRED` for elapsed expiry. No lifetime/default duration is chosen by ACT1.

Read-only source inspection may describe NULL expiry as an ineligible source fact, but no positive persisted bundle/acts or permission decision is minted from it. Setting an exact expiry is a source-owned fixture preparation step **before** bundle/acts; it uses the existing notice column and source writer/hook, not a new ACT1 value store. This does not prescribe or weaken F2's incumbent B2 fixture and does not qualify a real expiry producer.

The earlier assertion that normal transitions preserve unchanged authority is replaced by: **state-only approved→dispatching→notice_active transitions preserve it only if every committed source field, including exact expiry, remains unchanged.** Current `run_send` may fill NULL with its COALESCE expression during mint. That is an ordinary source mutation: the expiry hook bumps source epoch, old commitments stale, and each-delivery currentness must refuse until an appropriately new source/bundle/acts exists. Never omit the expiry hook or auto-repin to make that path pass. The provisional seven-day expression is not copied into an authority duration or declared actual human seating.

Pairs: NULL expiry refuses fresh positive persistence; an exact existing future expiry permits the mechanics; an expiry change bumps epoch and stales old bundles; passage of time without a writer still yields EXPIRED; a normal state-only move with the same non-NULL future expiry leaves the commitment current. Source producer and future sending-positive integration remain unqualified. Revoke after expiry still follows S3, not this readiness branch.

### S5 replacement: mixed-writer deadlocks are loud aborted transactions

Withdraw the unsupported claim that global-first avoids every mixed source-writer inversion. The selected reader/registrar order remains fixed, but existing admitted direct source statements do not enforce a whole-transaction global-first protocol. A legitimate mixed source transaction can take tenant/control before subsequently seeking global epoch. This finite slice **accepts PostgreSQL deadlock aborts**; it does not redesign all source writers.

Exact contract: SQLSTATE **40P01** propagates as a loud database error, not `ActivationRefusal`, an empty decision or permission. No statement is caught and continued inside an aborted transaction. Owned service transaction rolls back in full; a caller-owned reader transaction must be rolled back by its caller before reuse. All source changes, source/global epoch increments, bundle/act inserts and authority pointer/digest/revision updates in the victim transaction roll back together. A survivor may proceed under its normal source/currentness rules. Connection cleanup restores the ordinary context contract; an error is never cached as readiness.

**Automatic retry limit: zero** for reader, bundle and effective-act operations. Return the database error and exact request identity to the caller. An explicit subsequent attempt starts a new transaction and re-reads current state. Same request/same committed bytes returns the existing result if one already committed; altered bytes at the same request ID refuse. If an aborted request is absent, identical bytes can be explicitly retried only against still-matching expected revision/current sources; otherwise stale refusal requires a newly requested act with a new request ID and current revision. No effective act is silently replayed or changed to a new expected revision. This is store recovery, not provider resend.

Concrete independent native witnesses:

1. **Actual mixed cycle:** W updates own tenant.synthetic/timezone, holding tenant and hooked control; R locks global epoch SHARE and blocks acquiring tenant SHARE; W then updates a fixed global send-policy row and blocks in its hook on R's global epoch lock. Use two connections plus explicit reached/waiting barriers. PostgreSQL must abort one transaction with 40P01; record the actual victim. If W loses, verify all its earlier tenant/control and later policy/global changes rolled back and R reads the original coherent state. If R loses, verify it produced no decision, fully rolls back, and W can commit its exact source/epoch changes; a fresh R sees stale old bundle. No timeout alone is a deadlock result.
2. **Deterministic writer rollback control:** reproduce W's earlier tenant/control writes, have R waiting, then explicitly roll back W. Verify unchanged source/epoch/authority state and R's original current decision. This proves the W-rollback survivor outcome; it is not falsely called an observed deadlock victim.
3. **Deterministic reader rollback control:** R holds global guard, W holds its tenant/control writes and seeks global; explicitly roll back R. Verify no decision escaped, W can commit, and fresh R refuses the old source pin. This proves the R-rollback survivor outcome; it is not falsely called an observed deadlock victim.
4. **Grant-chain abort:** registrar starts a checked act chain then receives a real transaction error before commit; verify no act/revision/digest advanced and explicit retry obeys request identity. Remove full rollback/error propagation or introduce an automatic replay to kill the mutant.

The actual-cycle witness records which victim branch it measured; it never claims the other victim was observed. Both deterministic survivor controls are required. If native concurrency acceptance specifically claims both actual deadlock-victim branches, it additionally needs actual records of both; an unobserved branch is disclosed. An implementation must not evade the cycle by dropping tenant/source guards or swallowing hook failures. This plan establishes no native victim, rollback or race result.

### Coherent maker boundary after these replacements

The smallest source set remains the one `01NN` queue-assigned migration and activation store/reader package, now including the three inert lock columns/guards and corrected exact helpers/defaults/branches above. No notification cure, HTTP route, new engine, B2 assertion edit, runtime fake-mode grant or actual credential is added. Preserve all previous source/custody/currentness/real-gate/SEC7b/guard/proof/held-binding limits. Independent acceptance adds the exact S1–S5 controls; no owner-role shortcut can earn runtime-role success.

S1–S5 are corrected engineering contracts, not claimed observed behavior. This append uses the already-read source and the whole independent door, with root's attributed official PostgreSQL documentation checks; no new source acquisition, native execution or web request was performed. The report remains unaccepted until the different checker/root examines these exact bytes.

## 11. Exact interfaces for independent store tests

Static clarification only; S1–S5 and fixture-only scope remain. These explicit interfaces replace ellipses or ambiguous interface wording above.

Python classes are frozen, keyword-only dataclasses; no mapping input. Types: U=UUID; I=non-bool nonnegative int; B=bytes of length 32; T=timezone-aware UTC datetime; O=U|None. IDs are actual U objects, not strings. All fields required except the two nullable predecessor fields defaulting to None.

- CallerContextV1(tenant_id:U, operator_id:U); WitnessedTenantV1(tenant_id:U). Context originates from trusted caller/session plumbing; services reassert current SQL role and tenant, not trust the object as a credential.
- BundleRequestV1(tenant_id:U,bundle_id:U,notice_id:U,approval_id:U,actor_operator_id:U,supersedes_bundle_id:O=None).
- ActRequestV1(tenant_id:U,request_id:U,act_id:U,bundle_id:U,act_kind:Literal['ratify','authorize','revoke'],actor_operator_id:U,expected_revision:I,prior_act_id:O=None).
- BundleReceiptV1(tenant_id:U,bundle_id:U,bundle_digest:B,source_epoch:I,global_source_epoch:I,recorded_at:T).
- ActReceiptV1(tenant_id:U,act_id:U,request_id:U,bundle_id:U,revision:I,act_digest:B,recorded_at:T).

`build_bundle_request(*,context:CallerContextV1,bundle_id:U,notice_id:U,approval_id:U,supersedes_bundle_id:O=None)->BundleRequestV1` copies tenant/operator from context; it performs no SQL or authority grant. Existing record/apply service signatures return the respective receipt. `require_notice_authority` returns the exact FixtureDecisionV1 fields/types from §6 (UUID IDs, I counters, B digest, literal fixture_declared, T observation). Domain refusals raise `ActivationRefusal(code:RefusalCodeV1)` with `.code`; RefusalCodeV1 is precisely §6's closed codes plus EXPIRY_REQUIRED/EXPIRED. Local malformed Python input raises ValueError; infrastructure errors propagate. No dict/boolean success or raw-source error payload.

SQL `source_commitments_v1(tenant_id uuid,notice_id uuid,approval_id uuid,actor_operator_id uuid)` RETURNS TABLE in this order: tenant_digest,actor_digest,notice_digest,approval_digest,policy_digest,case_tokens_digest (each bytea),source_epoch,global_source_epoch (each bigint). Exactly one valid row; domain failure raises the error below. SQL source bytes remain authoritative; no Python source serializer.

SQL `read_notice_authority_v1(tenant_id uuid,notice_id uuid,approval_id uuid)` RETURNS TABLE ordered: ok boolean,reason text,tenant_id uuid,notice_id uuid,approval_id uuid,bundle_id uuid,authorize_act_id uuid,authority_revision bigint,source_epoch bigint,global_source_epoch bigint,bundle_digest bytea,provenance_class text,observed_at timestamptz. Always one row: success has ok=true, reason=NULL and all remaining fields populated; refusal has ok=false, reason=closed code, all payload fields NULL except database observed_at. Python maps that tag to decision or raises ActivationRefusal. Infrastructure failure returns no fabricated row.

Direct bundle INSERT input columns are exactly BundleRequestV1 fields; act INSERT columns exactly ActRequestV1 fields. Nullable predecessors default NULL; closed identifier/member/class fields default their already fixed constants. Epochs, commitments, revision, previous digest and timestamps have no caller input grant: BEFORE triggers derive them; explicit NULL/values in excluded columns receive ACL refusal. No Python server-field override exists.

Canonical headers are literal UTF8 bytes `ACT1/bundle/v1\n`, `ACT1/request/v1\n`, `ACT1/act/v1\n`, where \n is one LF (0x0a), not backslash+n. Header is unprefixed; each following field has LP. Bundle order: tenant_id,bundle_id,encoding_version,capability,purpose,scope_kind,provenance_class,required_members,notice_id,approval_id,actor_operator_id,source_epoch,global_source_epoch,tenant_digest,actor_digest,notice_digest,approval_digest,policy_digest,case_tokens_digest,supersedes_bundle_id. Request order: tenant_id,request_id,act_id,bundle_id,act_kind,actor_operator_id,prior_act_id,expected_revision. Act order: request_digest,revision,previous_digest,recorded_at UTC microseconds. All integers, including encoding_version/member bitset, are unsigned 8-byte BE; act time is signed 8-byte BE. UUID/digest/literal/optional encoding and LP u32 width remain §4's exact rules. Commitments are SHA256(header+LP fields).

All new activation domain/guard exceptions use SQLSTATE P0001, MESSAGE 'ACT1 refusal', DETAIL exactly the closed reason code. Native ACL/constraint/error states retain 42501,23502,23503,23505,23514 and 40P01; do not relabel infrastructure or a duplicate INSERT as successful authority. Service idempotent lookup remains the already specified exact-request behavior. Different checker/root reviews these added interface bytes before acceptance.

Interface closure: RefusalCodeV1 is Literal['MISSING_BINDING','UNAUTHORIZED','STALE_SOURCE','SCOPE_MISMATCH','REVOKED','FROZEN','CONTEXT_INVALID','MALFORMED_SOURCE','REPLAY_MISMATCH','STALE_REVISION','EXPIRY_REQUIRED','EXPIRED']. FixtureDecisionV1 is frozen keyword-only with tenant_id:U,notice_id:U,approval_id:U,bundle_id:U,authorize_act_id:U,authority_revision:I,source_epoch:I,global_source_epoch:I,bundle_digest:B,provenance_class:Literal['fixture_declared'],observed_at:T. Registrar context is CallerContextV1; request tenant_id/actor_operator_id must equal context tenant_id/operator_id or raise ActivationRefusal(CONTEXT_INVALID), before SQL. Revoke keeps that mapping without requiring actor active. Constructors and public operations validate primitive types, unknown fields, enum and predecessor shape: malformed input raises ValueError; prior is None only for ratify and U for authorize/revoke. Constructor/form compliance proves no human custody.

SQL formal input names are p_tenant_id,p_notice_id,p_approval_id (and p_actor_operator_id for source commitments), avoiding collisions with RETURNS TABLE column names; type signatures and positional order are unchanged. Each reader invocation assigns v_observed_at := pg_catalog.clock_timestamp() once, compares expiry to that fresh value and returns it as observed_at. Repeated calls in one transaction therefore observe advancing time; never use now()/transaction_timestamp() for this check. Database timestamps are normalized to UTC at the typed Python boundary.

A server-field INSERT can fail with native42501 before a trigger. If a broader permitted caller reaches a trigger with commitments, it still recomputes every commitment, rejects mismatch and derives server values; supplied bytes never replace verification. Native ACL/FK/CHECK/NOT NULL/unique/40P01 and setup errors propagate in their original classes; only the closed P0001 domain DETAIL maps to ActivationRefusal. No automatic error conversion or retry is added.

Constructor clarification (I1, root disposition 2026-10-04): generated frozen keyword-only dataclasses raise TypeError for missing or unexpected keyword fields and invalid positional-call signatures. Supplied values failing primitive type, enum or predecessor-domain validation raise ValueError. This replaces §11's blanket ValueError wording for unknown fields; no custom initializer is added solely to rewrap signature errors. Context mismatch remains ActivationRefusal(CONTEXT_INVALID). All other interfaces, error distinctions, laws, scope and acceptance limits remain unchanged. The independent door's final 3,421-byte interface review was read before this correction.
