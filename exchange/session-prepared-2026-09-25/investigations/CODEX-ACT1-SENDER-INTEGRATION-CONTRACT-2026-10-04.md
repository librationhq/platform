# ACT1 sender integration contract — 2026-10-04

## 1. Status, scope and selected mechanism

T2 source-design work, off actual runtime, real authority, provider and person-effect cliffs. This is a proposed next implementation contract under the ordinary PR195 / PR-219 dispatch, not implementation, acceptance or real authorization. Root and a checker who did not author it judge these exact bytes. It preserves the qualified first-store interface and the independently observed incumbent B2 callback/state red. The ongoing store runtime is not evidence that this sender contract works.

Select one actual sender engine with mandatory store checks, service-owned short data transactions, immutable origin metadata, a separately held guard, and one product-owned inert SMS transport. The transport is an adapter under the existing run_send / _drive_queued / resume_send / release_deferred engine. It owns no queue, claims, deliveries, authority acts, retry policy or state machine. A fixture grant enables only this bounded local transport. Ordinary injected adapters are refused before claim. Real transport remains unavailable.

The prior caller-owned fixture composition is superseded as the selected recommendation. A caller cannot nominate a send object, string, private constructor or test flag as proof of transport eligibility. Here the supported positive dispatcher invokes a fixed product-owned method body; that body records only an in-memory fictional call and returns a fictional receipt. Source/runtime custody qualifies that body. Types check shape; they do not prove absence of sockets.

All proposed behavior below differs from current main. No current product/test/runtime file was changed by this assignment.

## 2. Exact proposed public interfaces and compatibility

Preserve existing positional/keyword meanings and return dictionaries; append these keywords:

```python
run_send(conn, *, tenant_id: str, outbox_id: str, claimant: str,
         adapter, email_adapter=None, guard_conn=None,
         witnessed_tenant: WitnessedTenantV1 | None = None) -> dict
resume_send(conn, *, tenant_id: str, notice_id: str, adapter,
            email_adapter=None, guard_conn=None,
            witnessed_tenant: WitnessedTenantV1 | None = None) -> dict
release_deferred(conn, *, tenant_id: str, adapter,
                 email_adapter=None, guard_conn=None,
                 witnessed_tenant: WitnessedTenantV1 | None = None) -> list[dict]
```

The trusted composition owner supplies both actual connections and WitnessedTenantV1. A tenant string is a scope request, not a credential. Missing trusted context yields ActivationRefusal(CONTEXT_INVALID) before mutation. A valid context must match the canonical tenant UUID and the permitted SQL session. Do not derive trusted context from a request-body tenant or from adapter attributes.

For a valid context, initial authority preflight precedes transport admission. Thus an otherwise complete synthetic notice with no grant earns UNAUTHORIZED; a real/non-synthetic notice earns the frozen reader's MISSING_BINDING. Those cases are not disguised as unsupported-adapter errors. After positive preflight, missing guard_conn or an unsupported transport refuses before claim.

Existing callers need not gain authority merely because their old arguments still parse. Their missing context/guard/transport binding now produces an explicit finite refusal. Existing send-only FakeSMS and arbitrary SmsAdapter implementations are incompatible with positive entry. B2's unchanged no-authority negative remains meaningful with separately qualified trusted context; the new authorized positive uses the product-owned adapter below. Held callers are not silently updated.

Dispatch public signatures retain current arguments, adding witnessed_tenant=None to claim_for_send and proceed_to_wire. They obtain authority through the same reader and origin rules; raw dispatch is not an alternate adapter route. current_epoch and verify_hold_epoch retain signatures and return/error semantics. Their shared cursor helpers are private:

```python
_current_epoch(cur, *, tenant_id: str, notice_id: str) -> dict
_verify_hold_epoch(cur, *, tenant_id: str, notice_id: str) -> None
```

Use the frozen require_notice_authority(cur, witnessed_tenant, notice_id: UUID, approval_id: UUID) -> FixtureDecisionV1 unchanged. No inspect_real_readiness API, real decision type, registrar shortcut or fixed twelve-gate return is invented.

## 3. Transport admission and local acknowledgement

New notify/entry.py supplies LocalSmsReceiptV1 with a zero-argument constructor. It allocates its own built-in list. No injected transport, provider client, outcome mode, callback factory or mutable eligibility registry is accepted. Its calls property returns a tuple of frozen LocalSmsCallV1 records: endpoint, body, client_ref, and exact fixture scope/bundle/act/origin/observation metadata. Values are exact built-in strings/UUIDs/bytes/counters as applicable. It has the existing wire attribution literal 'fake'; that literal grants nothing.

Its single entry interface is:

```python
LocalSmsReceiptV1.send(self, *, endpoint: str, body: str,
                      client_ref: str, entry: NoticeEntryV1) -> str
```

NoticeEntryV1 is sender-owned, single-use, bound to one already committed sending delivery and the current guarded FixtureDecisionV1. It exposes acknowledge_entry() -> None. It is not a caller-issued permission token. The sender constructs it only after authoritative rechecks and the durable preparation described below. Constructor privacy and isinstance are integrity checks within admitted code, not a security claim against arbitrary process code.

Transport admission is a closed source dispatcher: only the exact LocalSmsReceiptV1 object is supported for SMS in this unit; email_adapter must be None. Call LocalSmsReceiptV1.send(adapter, ...) through the fixed owned method body, rather than dispatching an arbitrary object's send implementation. Reject every other object before reading wire/send properties or invoking any adapter method. This prevents supported ordinary provider injection from doing an eligibility probe with provider side effects. The sender does not call unsupported provider objects at all.

The owned method calls entry.acknowledge_entry() exactly once before appending its call record, then returns 'fixture:' plus the stable delivery client_ref. It contains no networking, filesystem, provider SDK, delegation or user callback. The acknowledgement is the defined local adapter-entry point. It is not carrier acceptance, physical delivery or proof that any person received words. The subsequent call record/receipt are fictional observations. Existing SMS gateway_accepted semantics can be exercised only with immutable fixture provenance and 'fake' attribution; no export or reader may promote these facts to real delivery. Held proof/export integration remains owed.

The acknowledgement callback belongs to sender and is not supplied by the caller. It checks the guard connection is still usable, calls the reader again for fresh expiry/currentness, compares the exact immutable origin, and releases the guard transaction successfully before returning. It records its single-use local acknowledgement in sender memory. A repeated acknowledgement, missing acknowledgement, or unusable entry object refuses; it never triggers a second call. Clock advancement can refuse even while source locks remain held. No implicit reconnection follows a failure.

There is no supported production provider implementation in the admitted sms.py/provider.py: sms.py defines a generic Protocol, provider.py defines exceptions. Ordinary provider injection is presently refused pre-claim. Any later supported provider entry must use an authority-aware entry interface and explicitly reject FixtureDecisionV1 before provider-object lookup/action; adding such an adapter requires its own accepted real authority and transport binding. This contract does not add a real-authority stub, fallback to send(), or provider allow-list populated by caller strings.

Enforcement boundary: unchanged admitted sender code selects a fixed inert method and refuses ordinary injected adapters. Independent source/runtime qualification proves what code was loaded and its bounded effects. Replacing/monkeypatching that method, substituting malicious connection objects, or invoking another sender outside the admitted API violates source/caller custody and defeats this guarantee. Python cannot universally forbid sockets in a hostile process. Arbitrary process loss or PostgreSQL guard loss cannot establish atomic remote recall; no such property is claimed.

Credible alternative: extend an injected qualified FakeSMS with an authority-aware entry callback and qualify its exact source in the native composition. That preserves its existing call recorder and saves one tiny adapter, but the product would rely on the caller's binding of a protocol object to qualified inert code. The stronger requirement rejects arbitrary caller nomination. A new fixed adapter earns its small complexity by closing that injection surface without another state engine or authority system. If root instead requires unchanged injected FakeSMS positive compatibility, that requirement conflicts with the selected closed-dispatch enforcement; it needs an explicitly accepted trusted source binding, not a fake label.

## 4. Immutable origin and current observation

The unallocated additive migration adds the following nullable origin columns to spine.outbox and spine.delivery_projections. Every group is all NULL or fully populated; legacy history is not backfilled:

| Column | Type | Meaning |
|---|---|---|
| origin_notice_id | uuid | Exact notice, matching payload_ref.notice_id on outbox and notice_id on delivery |
| origin_approval_id | uuid | Exact approval for that notice; its complete artifact/rendering hash is bound by the immutable bundle's approval commitment |
| origin_bundle_id | uuid | Exact immutable fixture bundle |
| origin_authorize_act_id | uuid | Exact immutable authorize act for that bundle/scope |
| origin_authority_revision | bigint >= 0 | Campus revision observed at the first successful claim, not necessarily the authorize act's own revision |
| origin_source_epoch | bigint >= 0 | Source epoch at original claim |
| origin_global_source_epoch | bigint >= 0 | Global source epoch at original claim |
| origin_bundle_digest | bytea, exactly 32 bytes | Bundle commitment at original claim |
| origin_provenance_class | text, fixture_declared only | Explicit historical fixture classification |

Delivery additionally has nullable origin_outbox_id uuid. Its NULL shape follows the entire origin group. tenant_id already exists and participates in every FK. Add named UNIQUE(tenant_id,outbox_id) on outbox and UNIQUE(tenant_id,delivery_id) on delivery as needed for these new composite references, with no guessed migration slot. Add same-tenant FKs to notices, approvals, notice_bundles and notice_acts; delivery origin_outbox_id references the exact same-tenant outbox. Act-kind/bundle/scope/digest/epoch coherence is checked by invoker triggers, not inferred from independent single-column FKs.

Approval identity plus the bundle's complete approval commitment binds the artifact and rendering_hash. Do not add an invented mutable approval version or redundant caller-supplied artifact serializer. The sender still independently recomputes compose.artifact_hash and matches the notice's frozen content fields.

A BEFORE trigger on a notice-dispatch pending -> claimed update derives origin from the authoritative SQL reader, not from Python-supplied server fields. For the first fill, explicit non-NULL origin input refuses. SQL selects the notice/approval from exact same-tenant source and compares the canonical payload notice UUID. The existing side_effect_type must remain its actual notice-dispatch type as consumed by the current path; do not invent a new type. Non-notice outbox domains are unchanged and are never eligible for this sender through _notice_of.

Once populated, the origin group, tenant, notice scope, referenced approval and relevant payload identity cannot change. Release retains all origin columns. A later claim rederives current authority and compares scope, bundle, act, source/global epochs, digest and classification; it preserves origin_authority_revision even if unrelated campus acts advanced the current revision. A changed grant/source requires new authorized work, never updating an old origin. Current revision below the original revision refuses; restore reconciliation is not an implicit downgrade allowance.

At delivery mint, an invoker trigger copies the complete origin from the same-tenant executed outbox and validates the notice/approval/current authority. Service INSERT supplies origin_outbox_id; it cannot override derived fields. All delivery origin columns are immutable after INSERT. A legacy all-NULL insert remains unbound history and cannot be driven by the new entry path. This avoids rewriting old terminal harness rows or changing unrelated delivery routes, and supplies no legacy entry bypass. Endpoint/body/source mismatches still refuse.

Add activation.notice_delivery_admissions, an append-only preparation record with tenant_id uuid, delivery_id uuid, outbox_id uuid, observed_authority_revision bigint >= 0, observed_at timestamptz, provenance_class text CHECK fixture_declared. Primary key (tenant_id,delivery_id); same-tenant delivery/outbox FKs. Application INSERT grants only tenant_id,delivery_id; a fixed invoker trigger derives every other field from the immutable delivery origin and a fresh authority read. It requires that exact delivery already be sending in the same owned transaction. SELECT is tenant RLS protected; UPDATE/DELETE/TRUNCATE always refuse. No registrar/invalidator DML or PUBLIC rights are added. No sequence, definer function or new authority role is required.

This record commits with queued -> sending and its existing delivery.state_changed seal. It records a durable admission/preparation, not proof that the adapter acknowledged or returned. Local acknowledgement is memory-only until an actual outcome is durably recorded. A lost worker cannot turn preparation into an asserted receipt. Origin revision remains immutable; the new record captures the distinct current observation. Each delivery has at most one admission, so no automatic second attempt is authorized. Returned fixture receipts and existing outcome seals retain the delivery's origin through its immutable row and safe pin fields in the existing machine payload. Add no event literal, outward prose, read claim or provider promise.

SQL controls apply to direct application writes, not only services: wrong tenant/scope/act/bundle/digest/class, origin rewrites, reclaims against another grant, manufactured observations and duplicate admissions refuse. Existing broad spine application DML is not advertised as column isolation: new triggers/constraints enforce these origin invariants under that actual path. The registrar can still create only the already frozen bundles/acts; it receives no outbox/delivery/admission mutation grant. Reader/direct-DML controls must use the real non-owner roles. Transport entry itself is a supported-code property, not something SQL can universally enforce against arbitrary socket-using clients.

Explicitly revoke each new function from PUBLIC and unrelated runtime roles, then grant only required fixed trigger/read signatures. Preserve the actual-creator restrictive defaults from the first slice. Do not change old delivery state edges or widen old mutable-column sets: origin is populated at INSERT, and observation lives in the append-only relation. Source hooks remain unchanged; missing hook-body/mutant discrimination is separate debt.

## 5. Connections, context and lock order

Both connections are supplied and remain caller-owned resources. Sender owns their transaction phases, not lifecycle or credentials. It never creates, changes authenticated roles, closes, pools, reconnects or adopts another connection. Reject a connection already in a transaction, autocommit false, non-READ-COMMITTED isolation, wrong permitted authenticated/effective principal, owner/superuser/BYPASSRLS authority, or stale mismatching tenant context before mutation. Local input shape errors remain ValueError; context mismatch is CONTEXT_INVALID.

Validate actual database/backend identity, not Python object inequality alone. Query current_database, session_user, current_user, pg_backend_pid, server address/port and the authenticated role properties on each supplied connection. Confirm the guard backend is visible in the data connection's own pg_stat_activity view for the same database/user, using an owned random application_name challenge set LOCAL in a short guard validation transaction. Observe that exact backend/challenge before allowing the pair, then roll back the validation transaction. This is a finite same-cluster check under the qualified caller/cluster; it grants no privileged inspection or connection creation. Failure to observe it refuses. Native runtime must retain actual owned cluster/connection identities; host strings alone are insufficient. No query of other callers' rows is needed.

At every owned transaction begin, SET LOCAL the existing tenant GUC to the trusted witnessed tenant and reassert it using a cursor helper that preserves native errors. Validate the prior session context before setting LOCAL so stale foreign pool context is refused rather than masked. LOCAL settings disappear on commit/rollback; do not silently rewrite session-global context.

Exact positive lock order is global_source_epoch SHARE -> tenants SHARE -> campus_control SHARE through require_notice_authority, then card parent -> notice -> outbox/delivery as applicable on the data connection. Reuse lock_notice_parent's parent-first identity discipline on data, not on guard. The guard connection holds only the three authority/source guards; it does not hold card/notice/outbox/delivery locks while waiting for data to update those rows.

For a row, guard first acquires global/tenant/control SHARE. Data then opens its own transaction and acquires its same authority SHARE guards before parent/notice/delivery locks, rechecks authority/domain facts, performs the CAS and admission INSERT, and seals. SHARE locks from the two readers are compatible. No positive data phase updates guarded tenant/control/global rows or committed source fields. State-only notice transitions and origin/admission metadata do not bump source epochs. A NULL expiry refuses upstream; do not fill it while guard is held. Thus the prescribed pair does not deliberately wait on its own incompatible domain/source lock.

Existing direct source writers can invert locks and cause a genuine 40P01. This contract does not claim global-first prevents every mixed cycle. Abort and roll back the victim's owned phase, release the other connection's guard, preserve already committed history, and propagate the original native error with zero automatic retry. An unexpected hook on a positive metadata/state-only phase is a concrete implementation conflict, not justification to omit a hook or continue after a database error.

## 6. Transaction phases and refusal persistence

Public entry requires IDLE/autocommit/READ COMMITTED; explicit service-owned transactions start from that state. Do not put current public proceed_to_wire inside a caller transaction. Extract shared cursor algorithms behind the current public contract so a service's own transaction is not rejected for being INTRANS.

| Phase | Data transaction and result | Guard |
|---|---|---|
| Startup | Read exact outbox/notice/approval, initial authority, signed artifact/content, expiry, timezone/plan prerequisites; no workflow writes | No retained row guard yet |
| Transport/pair admission | Reject unsupported adapter/email or invalid/missing connection pair before claim; inspect no arbitrary adapter methods | Short identity validation, rolled back |
| Claim | Fresh authority + incumbent pre-mint epoch under ordered locks; CAS pending -> claimed; trigger-derived origin; commit | None retained |
| Fence | Fresh current authority/exact origin + incumbent in-statement epoch fence; commit executed on success | None retained |
| Mint | Fresh authority/origin and domain checks; state-only approved -> dispatching, exact existing expiry, delivery origin copies and notice.dispatched seal in one commit | None retained |
| Each due row | Guarded current authority/origin/domain/content/consent; CAS queued -> sending, admission preparation and state seal in one commit | Retain actual SHARE guards across data commit |
| Local entry | Fixed adapter body acknowledges current guarded entry, then local call/receipt | Release only through acknowledgement, or failure cleanup |
| Outcome | Existing sending -> accepted-class/failed/ambiguous move plus existing seal commits in its own phase | Already released |
| Activation | Existing dispatching -> notice_active semantics in an owned transaction; no new authority projection | None retained |

Startup authority refusal preserves captured pending/unclaimed outbox, approved notice, zero delivery rows, no send-state seals, zero local calls. If a valid initial read becomes stale before claim, the fresh claim read refuses with those same workflow records untouched. A race after a committed claim belongs to later-history preservation, not the initial no-mutation assertion.

A stale fence release is a separate owned transaction: CAS only that claimant's still-claimed row back to pending, clear lease/claimed_epoch as currently required, increment attempt_count as current behavior, retain origin, commit; raise EpochStale or ActivationRefusal only after the successful context exits. Never raise inside the release transaction and roll it back. Never release executed work. A native fence failure rolls back that phase and propagates; it does not get converted into a fabricated domain refusal or an automatic release/retry.

Committed claim, release, executed and sending/admission decisions survive any later caller rollback. Failure after executed can leave approved notice/no delivery; preserve that current recovery limit. No retry through this unit repins that artifact or changes a historical origin. Native COMMIT uncertainty is reported as uncertainty with stable IDs and no implicit repeat.

Post-mint checks preserve verify_hold_epoch's distinction: frozen signed recipients do not undergo a new graph-release comparison merely because a newer graph exists. Recheck the current case-token revocation rule, freeze, cap, notice state/expiry, exact signed artifact/hash/frozen columns, signed audience/withdrawal and current per-row consent. Move the existing cached consent/content reads into the guarded per-row phase as needed; a loop-level cache cannot authorize row two after a change. Shared source helpers and incumbent carve-outs stay unchanged in meaning. No new provider/channel policy or duration is chosen.

## 7. Resume, deferred work and loss

resume_send requires its existing dispatching state, exact immutable origin and current authority at the head, then rechecks every due queued row through the same loop/guard. release_deferred scans only existing eligible held rows/states, checks each notice's head and then every row. Match each delivery to its exact origin_outbox_id rather than guessing the newest outbox for a notice. Missing/legacy/conflicting origins refuse entry. Ordinary queued rows without a supported channel remain unentered; unsupported supplied adapters refuse the operation pre-mutation.

Deferred work catches only explicit ActivationRefusal/EpochStale for its safe per-notice refusal record and continuation, retaining queued rows and exact existing delivery.release_refused staging semantics. Missing transport/pair configuration is an operation-level refusal before any deferred work mutates. Native errors are not folded into epoch_refused or success. Return exact bounded refusal codes without raw sources. Previously lawful entries/outcomes remain; no later refusal promises to reset pending/approved state.

Guard cleanup runs on every path. Before durable sending, a refusal rolls back the current phase and guard; the row stays queued. After durable sending, missing acknowledgement, callback failure, guard loss, worker loss or unknown commit/outcome leaves sending or a lawfully recorded outcome_ambiguous with stable delivery_id/client_ref. No path restores queued or repeats the attempt. If guard rollback itself fails, preserve/report that native failure and do not append a fake call or fabricate acknowledgement. Caller retains any unusable connection and must retire it under its own custody; sender does not reconnect.

After successful local acknowledgement the admitted attempt may complete even if a revoke follows. A mid-loop revoke/freeze blocks the next row. Receipt/DLR writes during freeze remain lawful and are not fresh entry. Existing ambiguity sweep and external reconciliation are held/unmodified: this unit's resume/deferred queries only queued rows, and independent witnesses prove it never re-enters sending/ambiguous/accepted rows. Durable preparation is not delivery; local receipt is not real provider evidence.

## 8. Bounded error vocabulary

Frozen ActivationRefusal codes remain exactly MISSING_BINDING, UNAUTHORIZED, STALE_SOURCE, SCOPE_MISMATCH, REVOKED, FROZEN, CONTEXT_INVALID, MALFORMED_SOURCE, REPLAY_MISMATCH, STALE_REVISION, EXPIRY_REQUIRED, EXPIRED. Origin/currentness mismatches map to the applicable existing code; do not add a real authority success type. Only the existing closed ACT1 P0001 envelope maps to that exception.

New notify.entry.EntryRefusal(code) has .code and the closed local codes TRANSPORT_UNBOUND, GUARD_REQUIRED, ENTRY_UNACKNOWLEDGED, ENTRY_REUSED. It describes entry/configuration protocol refusal, not authorization, clean provider refusal or delivery. Repeated/missing acknowledgement occurs after durable preparation and preserves uncertainty. Malformed Python primitives/signatures retain ValueError/TypeError; existing EpochStale, SendRefused and SendAmbiguous classes retain identity. Native ACL/FK/CHECK/unique/40P01/connection/COMMIT errors propagate unchanged. No catch-all success, authority cache, raw-value error or automatic retry is permitted.

## 9. Exact finite prospective patch

A separately dispatched maker may implement only:

1. db/migrations/01NN_notification_activation_send_binding.sql — origin columns/composite keys, deriving/immutable guards, append-only admission relation, RLS and finite ACLs. Number unallocated. No old migration edit or state-edge widening.
2. packages/spine/notify/send.py — preflight, guarded common row loop, copied origins, acknowledgement, owned phases/resume/deferred integration, existing outcomes/seals.
3. packages/spine/notify/dispatch.py — shared cursor epoch/hold algorithms, service-owned claim/fence/release, current authority/origin; public IDLE contract retained.
4. packages/spine/notify/entry.py — minimal fixed local adapter, entry object, closed dispatcher, pair/guard lifecycle and EntryRefusal. No new queue/controller/runtime launcher.
5. packages/spine/tenancy.py — a shared native-preserving cursor assertion for these owned phases; preserve existing public behavior elsewhere. Extract common query/value checks rather than writing another tenancy policy.
6. packages/spine/notify/locking.py — use that native-preserving assertion for parent-first locking, keeping actual lock/identity algorithm.

The store SQL/authority.py, freeze.py, sms.py and provider.py are dependencies, not patch targets. No API/worker/proof/verifier/archmap/test/runtime/fixture-support edit belongs to this product maker. Prospective source would be under its separately named ordinary exchange destination, never current product paths. Independent witness files and qualified native setup require their own brief; this contract does not dispatch them.

## 10. Independent finite witness matrix

Use a valid actual compose/approval/issue_token fixture with a 32-byte token digest and an existing exact future expiry. Do not reuse EpochHold._held_notice's directly inserted short q33-witness-digest unchanged. Independent fixture owner qualifies import closure and native custody; no held TestCase inheritance.

| ID | Actual assertion / control | Discrimination |
|---|---|---|
| S1 initial absence | Exact synthetic scope/no grant -> UNAUTHORIZED; captured pending outbox/approved notice equal, no deliveries/seals/calls. Real fictional non-synthetic -> MISSING_BINDING | Separately ratified/authorized local transport reaches one call; remove initial check to kill mutant |
| S2 claim race | Change source/revoke between preflight and owned claim; no claim/origin/mint; exact typed refusal | No change succeeds; remove inside-claim recheck |
| S3 origin SQL | Actual app direct claim/copy works; forged cross-tenant/scope/class/server pin, rewrite, replacement act/reclaim and duplicate admission refuse | Own scope works; mutate each FK/derivation/immutability hunk separately |
| S4 drift | Unrelated campus act advances observation but preserves original revision/grant; changed source/new grant refuses old work, no repin | Unchanged grant succeeds; remove exact binding/source comparison |
| S5 durable phases | Separate observer sees claim/executed/stale release/sending+admission+seal after caller rollback | Failed owned phase rolls back coherently; raise-inside-release/nested-savepoint mutants |
| S6 ordered interruption | Barrier revoke-first -> zero local entry; entry-first -> one immutable prepared/acknowledged fictional attempt, revoke blocks row two | Both valid rows otherwise enter; omit per-row reader/cache prior decision |
| S7 freeze/time | Actual attributed set_freeze, not illegal version-only/non-act write, interrupts row two; fresh expiry clock refuses elapsed row | Thaw does not revive revoked origin; omit fresh time/freeze checks |
| S8 resume/deferred | Head plus every-row checks; revoked/stale row retained queued, clean other notice continues; held clock never pushed back | Authorized due row enters once; remove head/row independently |
| S9 transport | Ordinary send-only fake, provider-shaped object and malicious wire/send properties are untouched and pre-claim refused even with valid fixture grant | Exact fixed local body succeeds; restore generic send fallback |
| S10 loss | Fail before/at acknowledgement; durable preparation is sending/uncertain, no false receipt; resume/deferred never repeat its stable ID | Actual acknowledgement/outcome succeeds; requeue/resend/entry-as-receipt mutants |
| S11 native pair/context | Actual non-owner clean distinct same-cluster pair; wrong/stale tenant, same backend, wrong DB/role and snapshot isolation refuse | Local context restored after success/domain/native failure; drop identity/SET LOCAL assertion |
| S12 locks/errors | Barrier-prove guard retained through data commit, released at local ack and revoke ordering; real 40P01 remains native with aborted phase/no retry | Deterministic rollback controls distinguish victim/survivor; dropping source guards is not a cure |

Reuse attributed public assertions: AuthorizationEpoch.test_THE_COMPARE_IS_INSIDE_THE_CLAIM_NOT_BEFORE_IT and test_THE_CONTRACT_REFUSES_AN_OPEN_TRANSACTION_NOT_JUST_A_MODE; CascadeWire null-clock refusal; EpochHold revocation/resume/continuation assertions; Deferral clock retention and held-row ambiguity exclusion; DeliveryReceiptMatrix channel evidence distinctions. Adapt constructors and exact exception assertions independently; the old freeze negative that catches every exception is unsuitable unchanged. These references are reuse evidence, not executed acceptance.

Store-hook-body/independent mutants, restore/custody/anchor qualification, full SEC-7b pool integration, all held callers/proof/export and all twelve real gate owners remain separately owed. Do not call this finite local adapter positive a complete B2 real path cure, real delivery, native full-platform acceptance or gate readiness. No real-use admission or new policy question is created.

## 11. Exact read manifest

C = /Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923. Product reads were git -C C show origin/main:<literal path>, main f05c1bc6be77437b03643cf3e9b7aac83a8eb36b. No working-tree product read, import or execution. Hashes identify whole objects; spans describe semantic reads, including reused earlier reconnaissance.

| Public source | Bytes / SHA256 | Semantic spans |
|---|---|---|
| packages/spine/notify/send.py | 100466 / 02b3b637afced7202cd0695abfa5a2b95429893c85129cdb56e9324e658a73ec | Prior 164–254,522–778,803–1248; this turn 1–254,522–550,650–778,803–930,970–1050,1070–1128 |
| packages/spine/notify/dispatch.py | 62901 / 429e8becb42f290dd733fad7e35c7796e843eea0604d2d38f35bc725af96e39c | Prior 154–637,704–805,995–1085; this turn 110–154,218–244,650–673,704–738; fence SQL805–995 not newly read |
| packages/spine/tenancy.py | 8226 / 8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24 | Full prior reconnaissance |
| packages/spine/notify/locking.py | 1901 / 47a1788d72d95f03f6d11b0c8384c834009e17f76dfe0aaf3c9dd1698aa42133 | Full this turn |
| packages/spine/notify/freeze.py | 9932 / 68c743f6f80749aa9f5b330442f932a2856c7c39acefb81940f460a3d5ee5b8e | Full this turn |
| packages/spine/notify/sms.py | 2506 / 37c185aed3cbaa4fe966ee39693fcee9352749f4aeddfb319a388bab99059659 | Full this turn |
| packages/spine/notify/provider.py | 1411 / 0aaeadccf933ae794e6c60abb362d40ca602f18da0356982d9458ec92a56f67e | Full this turn |
| db/migrations/0002_sealed_store.sql | 12625 / 784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476 | Prior outbox182–214; this turn178–218 |
| db/migrations/0070_one_delivery_truth_with_its_guards.sql | 6655 / 7565760c2f81cb15f76c4edaa58623531ccaaa80c4e06ceece51b67138029ace | Full earlier admitted first-slice/reconnaissance read; not reread this turn |

Ordinary inputs: complete sender brief7201/45aed7dfc1f27c33c485326c1a2ec2688d681d059d51c4ba200b2e1ab3affcb1; durable plan59279/7b00486e06b0d6b8d2eeea3916b36e530a0df078d637f8aa3809b48397214b89 §§6–8,11 (130–241,293–342); first-slice63185/84573b35949845284d94262165865ad79e0c47cff106d4c91413463391cdb391 §§9–11 (199–end), plus earlier full source-author read. Aggregated tool display truncation was recovered for the relevant correction/interface and current-record spans.

PRESUMED_RULINGS snapshot1030265/5999357b341ef3ab8e6ae9ad0873dfb7b59e351197a37c88bfa7c5f703029c5b: ordinary PR195/PR-219 spans3760–3850 including reuse3803–3805, sender3860–3881 and latestdispatch3907–3918. Locator-only matching for sender/transport/R4 terms returned some older ordinary record lines; no linked private or held source was followed. The ledger may append after this snapshot; no full-ledger semantic-read claim.

Current authored store SQL56023/02b461c281872ed1615b1910cd2935dadbcc781afa4eee9242f1d49ab3ce1fcb: full earlier maker knowledge, this turn1–145. Authority.py16942/150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2: earlier full maker knowledge; prior follow-up179–202,388–441 and declaration-name scan. No product-source copy was authored here.

Public test source hashes/spans are reused from completed reconnaissance and its saved3803–3805 record, with no new test source read: notify_dispatch20d5eb281d6210d5e822cff7dd3a012cdebbe11004f0a03acfded158d7e0fd19 (26–271,324–458); cascade_wire42004844944582ce80a2691ac1d8bba03f37153400254aebd96786f88cb5c7d3 (30–177,431–462); send_deferral2a62540af35484b1229b72e4de3661c4f08c57f8710318caad4d867d092fba00 (40–250,298–347); epoch_hold88472e99b44e0cdedf8c2af625ecb9ca117d63e1f2e3068380af445c6f8d0ee8 (70–119,138–290,408–493,540–690); delivery_receipt_matrixc464b9f85688558b8ea3b81043d57286d46fdbc62f7c2a6fa3217c2e38439afc (30–175,245–276). All paths are packages/spine/tests/test_<name>.py at the same pinned main.

Only this named ordinary investigation report was written. No product/test/runtime/support/fixture/DB/Git/held-source/provider/paid/person act occurred. Q39–Q45, held44/raw47/Reading52, worker/verifier/external lanes, the five held consumers, private/vault/secrets/client/transcript/RET/ACT0 stopped sources, canon/sealed/main/CI/landing restrictions remain. Next firing is root's independent contract door; no maker or runtime is armed by this report.

## 12. Finite scope clarification before handback

C1 corrects §4's reference to an actual notice-dispatch side_effect_type as though the current sender establishes that literal. The focused admitted dispatch._notice_of source validates payload_ref.notice_id; it does not supply a notice side_effect_type constant. The selected SQL claim scope uses that same canonical UUID payload predicate and exact same-tenant notice/approval lookup. Preserve the existing side_effect_type field and freeze it once origin is bound; add no guessed tag value or new dispatch type. A payload without a valid notice UUID is outside this sender scope and cannot enter through _notice_of. Binding a valid notice scope still requires its actual authority; a side-effect label alone never grants it. Different owners of other outbox domains remain outside this unit. No new source access is needed to invent or seat a discriminator.

C2: the cursor algorithms and every public service phase use the new shared native-preserving tenant assertion. Its underlying query/value validation is shared with the existing assertion, while existing callers retain their old public error policy. This prevents a real native failure in a cursor assertion from being folded into context/epoch refusal. No blanket change to old callers is selected.

At handback, store acceptance is incomplete. Root's attributed R4 update reports twenty passes, case21 guard self-assignment expecting P0001 but receiving registrar tenant-guard SELECT42501, and thirty-two subsequent cases unrun; the narrow source/test disposition is pending. The author read no runtime packet and changed no store, test or support source. The frozen dependency pins above remain the basis; any subsequently accepted source correction needs explicit repinning and independent composition review before a sender run. This accuracy note is not runtime qualification.

### C3. Exact helper/type closure for the bounded maker

The new shared tenancy interface is assert_session_tenant_native(cur, tenant_id: str) -> None. It shares existing canonical-UUID/query/value checks; native database failures propagate. send.py, dispatch.py and locking.py use it for the selected phases. Existing assert_session_tenant retains its public error policy.

New migration helper signatures are exactly activation.notice_outbox_origin_v1() RETURNS trigger, activation.notice_delivery_origin_v1() RETURNS trigger, activation.notice_delivery_admission_v1() RETURNS trigger, activation.notice_delivery_admission_immutable_v1() RETURNS trigger, and activation.notice_origin_truncate_v1() RETURNS trigger. All are SECURITY INVOKER, fixed search_path with qualified relations, no dynamic resolver. The first two own derived first fill and later origin/identity UPDATE guards; DELETE of a bound row refuses. Admission INSERT derives its columns; its immutable guard refuses every UPDATE/DELETE. The truncate helper is attached as BEFORE TRUNCATE statement guard: admission always refuses; shared outbox/delivery refuses when any bound origin exists, preserving unbound-domain behavior otherwise. Its TG_RELID allow-list is those literal relations only. Application gets EXECUTE on these five fixed trigger signatures and required existing reader dependencies, SELECT on the new tenant-RLS admission table, INSERT only its tenant_id,delivery_id. No application UPDATE/DELETE/TRUNCATE grant on that table, PUBLIC function access, registrar/invalidator DML or callable definer wrapper follows. Direct trigger invocation cannot perform an ordinary mutation. Every native grant/future-default fact needs actual-role evidence.

NoticeOriginV1 is a frozen keyword-only dataclass with tenant_id,notice_id,approval_id,bundle_id,authorize_act_id (UUID); authority_revision,source_epoch,global_source_epoch (non-bool nonnegative int); bundle_digest (exact32-byte bytes); provenance_class (literal fixture_declared). It is loaded from a complete immutable database origin group, never accepted as caller authority. LocalSmsCallV1 is frozen keyword-only: endpoint,body,client_ref (exact str), tenant_id,notice_id,approval_id,delivery_id,outbox_id,bundle_id,authorize_act_id (UUID), origin_authority_revision,observed_authority_revision,source_epoch,global_source_epoch (non-bool nonnegative int), bundle_digest (exact32-byte bytes), provenance_class (literal fixture_declared), entered_at (aware UTC datetime). Entered_at is the fresh acknowledgement reader observation, not a carrier timestamp.

NoticeEntryV1 has no public grant constructor. Its sender-internal initializer receives data_conn,guard_conn,witnessed_tenant,origin:NoticeOriginV1,delivery_id:UUID,outbox_id:UUID,decision:FixtureDecisionV1. The initializer validates exact committed sending/admission identity on data before creation; acknowledgement reasserts that identity and current guard decision. Its one public operation is acknowledge_entry() -> None; its private state distinguishes prepared/acknowledged/failed, with no setter/caller success flag. The owned adapter calls the exact NoticeEntryV1 acknowledgement implementation, after exact primitive/entry-shape checks, rather than an arbitrary caller callback. Private construction/type tests alone do not prove authority: supported code performs actual database checks. Replacing that code or supplying malicious connection implementations remains a custody violation, not a universal sandbox property. No persisted acknowledgement row is fabricated from this in-memory state.

C4 corrects C3's conditional shared-table TRUNCATE guard: always refuse TRUNCATE on all three attached relations. A tenant-RLS application query cannot prove that no foreign bound rows exist, and TRUNCATE has no per-tenant grain. Do not allow it after an own-tenant emptiness check. This is an explicit shared-table restriction required to preserve cross-tenant immutable origin history. Ordinary non-notice row INSERT/UPDATE/DELETE behavior remains outside the binding except bound-row deletion as stated; table-wide erasure cannot preserve that history. The helper needs no privileged cross-tenant query. Actual owner maintenance is separately held and is not authorized here.

## 13. D1 correction: serialize actual consent writers through local entry

T2 source-only append, 2026-10-04. Root accepted D1 from the whole independent door15349/1da7c6c1fa1925bf5d09c11741657b65cef56d73082f11fc807de48f86b97789. This correction supersedes §§3,5–7/C3 wherever authority-only acknowledgement or preparation-time consent could permit a later committed STOP/withdrawal. The full42,974-byte prefix remains. No preparation-only cutoff is selected. All other engine, transport, origin, persistence, role, loss, hold and real-readiness boundaries remain. Different door/root must requalify these exact bytes; this append arms no implementation/runtime.

### D1.1 Selected serialization and actual domain coverage

Reuse the already retained tenant SHARE lock. Relevant consent/withdrawal writers acquire tenant FOR NO KEY UPDATE and retain it to transaction end. That mode conflicts with the sender's tenant SHARE, while remaining compatible with ordinary tenant FK KEY SHARE. Every relevant direct source DML participates through ENABLE ALWAYS triggers in the new sender migration. No contact/suppression/declaration data is added to frozen authority commitments; no source epoch is incremented or authority reseated by this protocol. A source grant can remain current while current consent separately withholds a row.

The source projections are exactly those the current readers use:

| Relation | INSERT / DELETE coverage | UPDATE effect projection | Immutable identity checked before/after |
|---|---|---|---|
| spine.member_contacts | Every actual row, including a first live contact | tenant_id,member_ref,channel,endpoint,opted_out,superseded_at | contact_id,tenant_id,member_ref,channel,endpoint |
| spine.channel_suppressions | Every actual row, including an absent-endpoint first STOP | tenant_id,channel,endpoint,suppressed,superseded_at | suppression_id,tenant_id,channel,endpoint |
| spine.declared_dependencies | Every actual row | tenant_id,dep_id,member_ref,revoked_at | dep_id,tenant_id,member_ref |
| spine.memberships | Every actual row | tenant_id,membership_id,member_ref | membership_id,tenant_id,member_ref |

A legal institutional membership superseded_at-only change does not change _signed_audience's mapping and need not take this additional consent lock. The signed audience deliberately resolves superseded institutional rows. A new roster row does not revoke that frozen audience; its INSERT conservatively participates in the campus lock because inserts must cover identity/absence too. No new validity-window/current-roster filter is added to the post-mint reader. Existing membership immutability still protects entity/relation/window/source columns; this new helper neither projects nor joins person-location content.

Declaration revocation differs: _signed_audience's live declaration half filters revoked_at IS NULL, and a declaration-only member's withdrawal takes priority over channel/class in _consent_why. A person still represented by an institutional membership remains in the live union exactly as the current function defines it. Do not turn one declaration revoke into withdrawal from every institutional reason, or revive an old sealed declaration by placing a different new dep_id.

Contacts remain supersession-only and the delivery's endpoint remains the endpoint actually chosen at mint. At drive, _consent_why uses that fixed endpoint, plus the current live contact opted_out belief and the endpoint's own live channel suppression. A changed live contact does not silently retarget a delivery. Routine/elevated honor opt-out; ordinary safety_adjacent/urgent/critical retain the existing emergency override; harm_correction vetoes that override; declaration withdrawal is checked before those classes. Neither the transport nor the writer lock changes these decisions.

### D1.2 Exact SQL helper/trigger closure

Add these four SECURITY INVOKER, fixed-search-path, fully qualified helpers to the already proposed unallocated sender migration:

- activation.lock_notice_consent_tenant_v1(p_tenant_id uuid) RETURNS void.
- activation.notice_consent_source_before_v1() RETURNS trigger.
- activation.notice_consent_source_after_v1() RETURNS trigger.
- activation.notice_consent_source_no_truncate_v1() RETURNS trigger.

The lock helper performs only authenticated/effective-principal/context checks and SELECT of the exact own tenant row FOR NO KEY UPDATE. It does not UPDATE any guard column or business field, set context, return person content, grant entry, mutate authority or retry. Require effective current_user spine_app, an authenticated session principal that is non-superuser/NOBYPASSRLS and not owner of spine/activation, READ COMMITTED, and existing spine.current_tenant() equal to the requested UUID. The authenticated spine_app connection is the native positive; an admitted non-owner login assuming spine_app can qualify only with actual role/context evidence. An owner SET ROLE shortcut is not that positive. No new runtime principal or source DML grant is added. Post-migration source preparation uses the actual permitted application path; owner maintenance is separately held.

Missing/foreign/malformed tenant context or unsupported isolation yields the existing closed ACT1 P0001 envelope with CONTEXT_INVALID; a visible own tenant row must exist. Wrong effective/authenticated principal yields native42501. Catch only invalid_text_representation from the tenant-GUC parser to classify malformed context; preserve every other native error, including40P01/40001/connection errors. Explicit UUID-call malformed input can fail natively before the helper. Error output includes no raw tenant/member/endpoint/location value.

Grant spine_app EXECUTE on these four exact signatures, required existing spine.current_tenant(), and the needed tenant SELECT plus row-lock privilege already supplied by existing tenant UPDATE (or the inert activation_lock_guard column privilege where specifically needed). SELECT FOR NO KEY UPDATE is not an UPDATE statement and does not fire the guard's unconditional UPDATE refusal. Do not add source UPDATE/DELETE/TRUNCATE rights, grant-all functions, role membership or a definer wrapper. Revoke new functions from PUBLIC/registrar/invalidator and preserve the actual-creator restrictive defaults. Application already has SELECT/INSERT/UPDATE on spine tables under0116; it has no spine DELETE/TRUNCATE grant. Existing source guards remain enabled.

On each of the four literal relations attach:

1. aa_notice_consent_before: BEFORE INSERT OR UPDATE OR DELETE, FOR EACH ROW, executing notice_consent_source_before_v1.
2. zz_notice_consent_after: immediate AFTER INSERT OR UPDATE OR DELETE, FOR EACH ROW, executing notice_consent_source_after_v1. Not a deferred constraint trigger.
3. aa_notice_consent_no_truncate: BEFORE TRUNCATE, FOR EACH STATEMENT, executing notice_consent_source_no_truncate_v1.

ENABLE ALWAYS every attachment. Both row functions check TG_LEVEL/TG_WHEN/TG_OP and a literal four-relation TG_RELID allow-list. They authenticate/context-check the actual row tenant before any tenant lookup; UPDATE must keep tenant and the table's identity tuple unchanged or refuse SCOPE_MISMATCH/CONTEXT_INVALID. Never lock a caller-supplied foreign tenant and then rely on a later RLS refusal. INSERT/DELETE always take the tenant lock. UPDATE takes it when its specified projection differs under IS DISTINCT FROM. No UPDATE OF attachment shortcut: a different BEFORE trigger can change a relevant value even when that column was absent from the original SET list.

The BEFORE function locks before this row's effect; AFTER checks the final NEW identity/projection and reacquires the same tenant lock when relevant, closing any alteration by another BEFORE trigger. Reacquisition in the same writer transaction is compatible. No trigger rewrites NEW or OLD. DELETE returns OLD in BEFORE; other BEFORE paths return NEW; AFTER returns NULL. A preceding incumbent refusal or BEFORE trigger that cancels the row leaves no committed source effect; its existing native error is not relabeled. Trigger ordering names put the new early lock ahead of the named incumbent source guards, but correctness also uses final-row AFTER binding, not that naming assumption alone.

The statement no-truncate helper always refuses on all four relations; it queries no tenant subset. TRUNCATE cannot preserve tenant/grain/history and does not fire row triggers. Existing suppression/contact/declaration no-delete/no-truncate and supersession/revocation/closed-history laws are retained, not disabled or widened. Identity changes are rejected rather than acquiring two tenant locks. Existing FK/index/CHECK/RLS and original errors still apply. No projection relation, view, person-key ledger, location lookup, source-row composite return or raw-value log is created, preserving anti-locating guard compatibility. Application joins remain the existing typed reader functions in send.py.

### D1.3 Actual shared STOP helper and transaction ownership

record_endpoint_suppression retains its public cursor signature and exact supersede-then-select-then-insert semantics. It gains an initial native-preserving context assertion and SELECT activation.lock_notice_consent_tenant_v1(tenant UUID) before the first UPDATE. It requires the actual cursor connection to be INTRANS in a caller-owned explicit READ COMMITTED transaction; otherwise ValueError before mutation. An autocommit connection inside an explicit transaction is valid. The helper does not begin/commit the writer transaction or change its tenant context.

This entry lock also covers the zero-row UPDATE/absence SELECT case. Row triggers alone protect any eventual INSERT, but would not make a preceding helper SELECT fresh after a wait or preserve supersede-plus-replace atomicity if a caller used autocommit statements separately. The helper now takes the lock before its reads and performs all three statements within the caller's transaction. After waiting it issues fresh READ COMMITTED reads; duplicate simultaneous STOP helpers serialize without manufacturing churn. Native unique/deadlock/commit failures remain native, with no hidden retry. Direct single-statement INSERT/UPDATE still participates through the triggers even if no API/helper was used. Multi-statement direct supersede-plus-replace requires its caller's explicit transaction to constitute one coherent replacement; independently committed statements are distinct actual source states, not an invented atomic act.

Existing cursor callers that lack an explicit transaction now receive an honest finite refusal; held API/worker callers must separately qualify that transaction binding. Reading send.py's attribution does not establish the held route uses it correctly. Native witnesses use the actual helper and actual authenticated app connection in an explicit transaction. No privileged source rewrite or disabled incumbent guard can serve as a writer control.

### D1.4 Entry phases, committed state and local release point

Startup/head checks are useful but cannot cache consent for a later row. Each row's guard transaction acquires the existing global SHARE -> tenant SHARE -> campus-control SHARE before any current source-domain decision. Only then use fresh READ COMMITTED statements on the guard/data connections to load that exact approval's immutable artifact/snapshot/traces, run _signed_audience, and run _consent_why for the one fixed recipient/channel/endpoint. Validate current notice class and applicable incumbent hold/freeze/cap/expiry/content rules. Reads made before the lock or before a waiting writer committed are discarded; repeating a last SELECT without the writer triggers is expressly insufficient.

For writer-first: writer takes tenant NO KEY UPDATE, changes the source and commits/rolls back. A sender seeking tenant SHARE waits. After obtaining it, its separate domain statements see the writer's actual committed result, or the unchanged old result after rollback. A writer's method invocation/start time alone is not serialization order. If the writer has an uncommitted changed row and has not yet won the conflicting lock, an entry that wins tenant SHARE may still read the committed old state; that writer cannot commit its change until entry releases. Do not call that invisible uncommitted value a newly committed STOP.

For entry-first: the guard's SHARE prevents every relevant writer from committing through its conflicting tenant lock. The data transaction uses compatible authority SHARE guards then parent/notice/delivery locks, checks current domain facts, commits sending/admission/seal, and leaves the guard held. Sender data phases never call the consent writer helper or mutate these four source relations. Withholding a delivery changes only delivery state/detail/seal. A source write attempted on the sender data connection while its guard is held would self-wait and is forbidden by the phase contract, not solved by dropping the guard.

acknowledge_entry now refreshes the exact signed-audience/current consent/domain decision under the same retained guard, in addition to authority/origin and committed sending/admission identity. All source reads finish while tenant SHARE remains held. The final authority read supplies fresh expiry/currentness and observation time. A positive acknowledgement defines local entry while those guards are still held, then successfully releases its read guard transaction and returns to the fixed adapter body. Only that successful handshake permits the inert call record/receipt. Writers can proceed after release; that change orders after this local entry and must bite on the next affected row. Guard release is not a preparation-only consent cutoff and is not atomic provider recall.

If current domain facts withhold before preparation, use the existing queued -> endpoint_suppressed and existing finite why/seal, preserving class semantics. If acknowledgement finds withholding after a committed preparation, add one explicit local EntryRefusal code CONSENT_WITHHELD to the earlier closed entry vocabulary; zero call/receipt, preserve stable sending/admission uncertainty and never requeue/repeat. Normal complete locking should prevent an intervening relevant committed write; this defensive refusal also covers incomplete binding/loss/adverse controls without granting entry. release_deferred may catch only that specific EntryRefusal as a safe per-notice refusal alongside the earlier typed domain exceptions; other entry configuration errors remain operation-level. Existing release_refused recording must not rewrite the prepared row as queued or suppress it through a nonexistent sending edge.

Every rollback/native failure/cancellation path releases the guard in finally and leaves previously committed preparation/history intact. Original error and cleanup failure are retained distinctly; neither is permission. A writer holds its lock until actual transaction end, and rollback makes its source changes disappear. Real40P01 is a loud aborted phase; no implicit retry. Existing mixed source transactions can acquire their source row before a trigger reaches tenant, or combine this tenant lock with global/control hooks; this protocol does not promise universal deadlock avoidance. Do not swallow aborted-transaction errors. Worker/guard loss before acknowledgement retains uncertainty; no receipt and no repeat. After local entry, a later STOP cannot recall that fictional admitted attempt.

### D1.5 Cost and scoped alternative

Campus serialization means an unrelated same-campus STOP/contact/declaration/new membership INSERT can wait behind one recipient's brief local entry. It is a real person-facing cost: a STOP writer must finish before being reported committed; caller cancellation/operation deadlines and prompt guard cleanup matter. No numerical maximum latency or policy duration is invented. The local adapter has no provider/user callback delay; the guard nevertheless spans database work/commit and can encounter native contention/loss. Actual blocking and release, not a timing estimate, require native witnesses. Another tenant's consent writes use another tenant row and do not conflict with this guard; global authority-source changes retain their existing wider behavior.

A genuinely scoped alternative needs durable or advisory lock identities for both member/channel live-contact selection and endpoint/channel suppression, plus all sealed reason membership/declaration IDs, including absent rows. It must handle contact replacement changing endpoints, shared endpoints, tenant privacy, canonical ordering, direct INSERT/UPDATE/DELETE, final-row identity and negative-key coverage. Locking only contacts/suppressions found in an earlier SELECT fails the first-row STOP case. A helper-only advisory lock lets raw app DML escape. A new person-key relation risks the anti-locating/projection boundary and earns complexity only with a complete separately qualified closure. This unit selects the existing tenant row and fixed trigger closure instead; it adds no new consent value store or source-to-authority invalidation policy.

### D1.6 Independent barrier pairs added to S1–S12

Each pair uses authenticated non-owner app connections, the exact original authorized callback positive, valid source rows and incumbent guards. Barriers establish reached statements/actual pg_locks blocking and observed commit order; elapsed timeout, unrelated ACL failure or missing setup is not the result.

| Pair | Writer-first and entry-first assertion | Specific missing-lock/absence mutant |
|---|---|---|
| D1-A absent suppression | Initially no row: actual record_endpoint_suppression STOP and separate direct INSERT each commit before guard -> routine/elevated zero entry; guard-first writer waits through sending commit/final consent read, then entry acknowledges once, STOP commits, row two is withheld | Remove INSERT participation; first-row phantom must escape despite no existing row lock |
| D1-B live replacement | Unsuppressed live suppression superseded + STOP inserted in one transaction; STOP-first withholds, entry-first blocks replacement commit then only first affected entry wins | Remove suppression UPDATE or INSERT lock; inspect each component and stable origin separately |
| D1-C contact opt-out | Actual supersession + new opted_out contact; current old delivery endpoint remains fixed. Opt-out-first withholds; guard-first writer waits, second row sees new belief | Remove contact supersession/INSERT lock; locking old contact alone misses new live row |
| D1-D declaration-only | Exact sealed dep_id, no institutional membership reason: revocation-first yields declaration_revoked even for urgent/safety/harm classes; entry-first admits one then withdrawal blocks next affected row | Remove declaration revoked_at UPDATE lock or use a cached withdrawn set |
| D1-E institutional semantics | Superseded membership still resolves and sends under all other lawful prerequisites; institutional reason plus a revoked declaration stays in the current live union as defined. New roster facts do not repin/revoke authority | Add an incorrect live-membership filter or treat every roster change as withdrawal |
| D1-F class control | Same STOP suppresses routine/elevated and harm_correction; ordinary urgent/critical/safety override retains original permitted local entry; declaration withdrawal always wins | Blanket STOP override or removal of harm-correction veto |
| D1-G raw DML/context | Actual own-tenant direct INSERT/UPDATE participates; wrong tenant/key movement remains refused; DELETE/TRUNCATE native permission refusals and retained/new source guards are distinguished | Helper-only lock, disabled attachment, UPDATE OF omission, wrong row/context or table-wide tenant-subset truncate allowance |
| D1-H contention scope | Hold entry guard: same-tenant unrelated writer reaches a real wait and proceeds after ack/rollback; other-tenant writer commits while that guard is retained | Lock global singleton instead of tenant, or release tenant before local entry |
| D1-I rollback/loss | Writer rollback -> original coherent state and valid entry; sender cancellation/native40P01/ack loss -> guard cleanup, source writer can finish, stable prepared sending/uncertainty, no repeat | Catch-and-continue error, leaked guard, requeue or repeated entered delivery |

Force the entry-first writer to attempt its relevant change after the sender's final domain read but before acknowledgement/release; prove it cannot commit in that interval. This prevents a repeated final read from masking a missing writer-lock mutant. Writer-first commits only after its actual tenant lock is held; sender then performs fresh post-wait statements. Removing BEFORE versus AFTER attachments needs an honest independent control: the fixed current schema's other BEFORE functions primarily validate rather than rewrite the relevant projections. Do not add a privileged fake rewrite/disable an incumbent guard merely to claim a natural AFTER counterexample. Source/attachment review verifies final-row closure; any separately authorized controlled trigger-order test must disclose that apparatus and cannot masquerade as current writer behavior.

App has no DELETE/TRUNCATE source privilege under0116, so those actual native42501 negatives prove the current ACL boundary, not execution of the new row/statement guards. Retained guard-body/attachment discrimination is separate from those ACL results; no DML grant expansion or owner success substitutes for ordinary writer success. Complete per-hunk controls and actual native errors/results remain unrun. No reader/triggers of held API/worker/proof lanes were acquired.

### D1.7 Read/pin closure and handback limits

Complete ordinary reads: D1 brief5185/b940dbdfdb9213a63abb7866c9b97769a1aa65d135e6311146abd99c6cf48bb2; independent door15349/1da7c6c1fa1925bf5d09c11741657b65cef56d73082f11fc807de48f86b97789; original sender contract42974/968d21486bb49439793f2592fdc238bea3453c0c09bfb790a82af398a5012355 (truncated aggregate middle recovered119–151). Root final D1 disposition read at PRESUMED_RULINGS3955–3964, locator-only matching for that entry. No runtime packet read.

Admitted send.py remains100466/02b3b637afced7202cd0695abfa5a2b95429893c85129cdb56e9324e658a73ec: new semantic254–483,475–484,1248–1290; the tiny continuation recovered the complete live-audience query. Staged store SQL remains56023/02b461c281872ed1615b1910cd2935dadbcc781afa4eee9242f1d49ab3ce1fcb; new semantic500–638 confirms its six-relation hook closure excludes these four domain sources. No store source/API/commitment changed.

Root admitted the following twelve literal public DDL bodies solely for D1. Each whole file was read by git -C C show origin/main:<path>, main f05c1bc6be77437b03643cf3e9b7aac83a8eb36b. Counts/hashes matched the actual MANIFEST metadata in frozen source/act1-store-native-2026-10-04/operate.py52915/f538d3c5c75a540135aec3632545ce30f8b7f9d6c33e417a7d7c9eb82de3e693. That controller was AST-read only to extract named manifest entries; no other controller semantics/import/runtime were followed.

| db/migrations literal file | Bytes / SHA256 |
|---|---|
| 0006_approvals_and_projections.sql | 10667 / cd65ffbe716555752233d11970f69cfe13b6693a7e26cb0db136cea2f3ab32bd |
| 0050_the_memberships_mirror.sql | 8782 / 63956b3a676d04ed626661e506f597773389c764b91c918f390b801d2225529b |
| 0051_the_map_assembled_across_relations.sql | 9075 / e13ea9d91fd86a01a631e008b27f9ee92556d5f6f01a5b931f95edca29888287 |
| 0054_a_declaration_is_the_members_own.sql | 5546 / c4cc579ded444d2b7cbbdbba2ef38544e401f3653e7e4a0ef98f43ceab224431 |
| 0055_a_revocation_can_be_made_but_not_moved.sql | 5097 / 40bf93faf65127abb7f508d99fb2925e2f8d1a4b369e8810581fc8d308a3676b |
| 0056_one_live_declaration_per_thing.sql | 2020 / 3e97c0536da8d59e5fd98b7f0918b60668a7c0377096e6f15158ac9e98d1c53b |
| 0069_the_machine_can_finally_reach_a_person.sql | 4012 / 412c36d31251ce736210d897c2495126106df5491869bf8f33704365971c04e4 |
| 0071_the_whole_tuple_and_the_members_withdrawal.sql | 4297 / f2eb72859366dd8d6e89266abf692c887de8917b409b88eb1c10a8ae4c12f9e7 |
| 0072_the_whole_tuple_means_the_whole_tuple.sql | 4537 / 7e78463570e6b0448168ed5014e879626a25c9d62bebfbca79ab52532476ec27 |
| 0081_an_endpoint_can_say_stop_before_we_know_whose_it_is.sql | 7046 / 25d77f6377742a0495fa97f851f1ee091e3a68aa0189b2687c26c93369cab8bf |
| 0090_one_store_for_one_law_the_other_is_dead.sql | 3177 / a2a5b30282091f3fc95825855be3aa7980fb15dd98cc7979ef875a55062b8db7 |
| 0116_the_role_that_rls_binds.sql | 4177 / fb19c3d250818312d4330a78f65c504916b5513a204bd88b5cf92d701e9aebf4 |

Previously admitted0070_one_delivery_truth_with_its_guards.sql6655/7565760c2f81cb15f76c4edaa58623531ccaaa80c4e06ceece51b67138029ace was reread whole for actual contact trigger attachments/index/no-truncate. Durable plan245–282 was used only for prior admitted filename/pin metadata while requesting bounded source admission. The twelve bodies above were read only after root's explicit admission; indispensable0006/0051/0072 were named from MANIFEST metadata before their admission. No broad source content search/import closure or held writer read occurred.

The product patch remains the same six paths. D1 adds only this finite trigger/helper closure to the new sender migration, the shared actual STOP helper transaction/lock check in send.py, and guarded domain refresh in entry/send. Fixed store/API, authority commitments and existing source guards remain frozen. Complete implementation/native acceptance, hook/body mutants, held caller transaction bindings, all twelve real gate owners, SEC-7b/proof/export/worker/restore/real transport remain owed. Campus contention, authenticated actual-role setup and native pair/loss behavior must earn evidence; no remote recall or universal socket prohibition follows. This one coherent append is the sole write; no product/test/support/runtime/Git change. Next firing is the same independent door/root requalification, not a maker or run.
