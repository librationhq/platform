# ACT1 first-slice contract — independent door

2026-10-04. B2, independent of contract/product author. Requested GPT-6.1 Sol High; served telemetry unavailable. T2 static report-only work, off runtime/activation/person-effect cliffs. Root owns disposition.

## Verdict and frozen target

**Finite direction is useful, but the current contract is not ready for product dispatch.** The concrete scope, four-table design, fixture-only provenance, direct-SQL transition checks and explicit deferred domain obligations substantially address D3. Five finite corrections remain. They do not require a broader authority framework or closing real/held gates before useful store/reader work.

Whole reviewed contract: `investigations/CODEX-ACT1-FIRST-SLICE-CONTRACT-2026-10-04.md`, **37955 bytes / SHA256 `98edd9384fb188234abcf8f6cabafc6caaea43795326e212e1b3e0d075356b4d`**. Both briefs independently verified/read: independent door2832/`53c5b29c5f27b732937eb9069bae3089462840b16c184ef0896fba188ffa1c0e`; author assignment6036/`3695a7e9a08e6945a8edc84d221aacd5019814c0554d920b5392522b959af21c`. Corrected parent59279/`7b00486e06b0d6b8d2eeea3916b36e530a0df078d637f8aa3809b48397214b89`; its8119-byte correction was read completely. Earlier parent prefix51160 and my14352-byte door remain the previously disclosed reading basis.

## Material findings

### S1 — P1: row-lock and helper privileges contradict the ACL contract

**Evidence:** §5 line142 requires invoker reader locks on global epoch, tenant and control; registrar mutation requires global epoch SHARE, tenant UPDATE and control UPDATE. Final clarification line204 gives application only SELECT on the new tables. Registrar line108 gives no global-epoch UPDATE and no source DML. Row-locking SELECT requires UPDATE privilege on at least one column of each locked table, including SHARE. Thus application cannot acquire its global/control locks; registrar cannot acquire its global/tenant locks. The current app's incumbent tenant UPDATE grant does not supply privileges on new activation tables or to the distinct registrar role.

Additionally, registrar and invalidator grants name activation schema USAGE but omit the spine schema USAGE needed for their qualified source/helper calls. The invalidator explicitly calls `spine.current_tenant()`. Existing0116 grants spine USAGE/EXECUTE to spine_app, not these new roles. Finite canonical/source helper EXECUTE rights must also be allocated to every invoker that calls them; revoking PUBLIC cannot leave a required nested helper unavailable.

**Consequence:** correctly restricted roles fail with permission errors before the promised store/reader or invalidation behavior. A privileged owner control would conceal the defect.

**Finite correction:** specify an executable lock/privilege design for each exact runtime principal and table, while retaining direct-DML guards. If using a narrow UPDATE privilege solely to permit row locks, name its column and enforce refusal of every unauthorized actual UPDATE through non-bypassable guards; test direct writes separately from successful locking. Do not simply grant unchecked source/counter DML. Supply exact schema USAGE and required helper EXECUTE closure to registrar/invalidator. Freeze actual-role success controls, direct-DML refusal controls and missing-privilege mutants before maker dispatch.

Root separately checked the row-lock requirement against the official [PostgreSQL18 SELECT documentation](https://www.postgresql.org/docs/18/sql-select.html). This is documentation support, not an observed native ACL result; I made no web or PostgreSQL request here.

### S2 — P1: schema-specific defaults cannot earn the future-function refusal

**Evidence:** §5 line112 selects `ALTER DEFAULT PRIVILEGES ... IN SCHEMA activation` to remove future PUBLIC function EXECUTE. PostgreSQL's per-schema defaults add to global defaults; per-schema REVOKE cannot subtract a globally granted privilege, including the default PUBLIC EXECUTE on functions. Dedicated schema placement avoids0116's spine-specific application defaults, but does not remove that global PUBLIC default.

**Consequence:** explicit current-function REVOKEs can work while a later function made by the actual creator remains executable by PUBLIC. The advertised present/future pair would disagree with the declared SQL recipe.

**Finite correction:** distinguish existing-object explicit REVOKEs from the actual creator's global default function EXECUTE revocation. Reconcile intended existing schema-specific grants without inventing a broad grant. Test a genuinely later-created activation function under the frozen actual creator with PUBLIC/application denied, plus explicit harmless-reader success. A schema-only REVOKE mutant must fail that future-object witness.

Root separately verified this distinction against the official [PostgreSQL18 ALTER DEFAULT PRIVILEGES documentation](https://www.postgresql.org/docs/18/sql-alterdefaultprivileges.html). No native privilege state has been observed here.

### S3 — P1: revoke must branch before all readiness checks

**Evidence:** §4 line87 universally requires stored fiction, current sources/epochs and an active actor during act insertion. The next rule says revoke can always stop an existing authorization despite a stale bundle or disabled actor. Tenant `synthetic` is an admitted mutable source, and its change stales the bundle. As written, a true→false flip can reach the universal fiction check before the revoke exception. An expired/ended notice, changed freeze or disabled actor presents the same branch-order issue for general readiness predicates.

**Consequence:** an old fixture authorization can remain unrevoked precisely when its sources cease to qualify. Final clarification line205 then bars a new authorization in that scope while any old one is unrevoked. SQL can either refuse a necessary stop or implement the exception inconsistently across direct INSERT and service paths.

**Finite correction:** define the revoke branch explicitly before stored-fiction/currentness/active/readiness checks. It still requires the narrow registrar, trusted matching tenant, exact immutable fixture authorization/bundle/actor target, expected current revision, no prior revoke and coherent append/chain; it does not mint or refresh permission. Fresh ratify/authorize retain every readiness condition. Test direct revoke after synthetic flip, actor disable and source/notice invalidation, then prove old authority never revives after rollback/reactivation and replacement still needs new bundle/acts. The target's immutable fixture class is distinct from the tenant's current synthetic value.

### S4 — P1 for domain/normal-transition claim: NULL expiry changes on ordinary mint

**Evidence:** §2 line23 commits notice.expiry; §5 line133 invalidates on expiry changes while saying normal approved→dispatching→notice_active preserves unchanged authority. Complete current `send.run_send`522–762, specifically the dispatch transaction around650, supplies `expiry=COALESCE(expiry,now()+interval '7 days')`. An approved notice may have NULL expiry before that move;0004's approval-before-flight constraint does not require expiry on approved state. The plan's accepted reader states include approved.

**Consequence:** a NULL-expiry bundle can be valid at startup, then ordinary dispatch mint changes its source commitment/epoch. The required each-delivery check properly refuses that now-stale bundle. Ignoring the expiry hook or auto-repinning would weaken the intended cure; claiming all normal transitions preserve it is false.

**Finite correction:** for this first store/reader positive, state the exact expiry prerequisite and NULL semantics. If NULL is accepted for storage inspection, explicitly show that the later mint stales it and cannot authorize entry. For a future sending positive, bind a pre-existing exact expiry before bundle/acts and qualify its source-owned producer; do not invent a new lifetime or silently copy the provisional seven days into authority policy. Normal state-only transitions preserve a bundle only when committed fields, including expiry, remain unchanged. This finite prerequisite does not close the still-owed send producer/SEC7b integration.

### S5 — P2: mixed permitted source writes can reverse the claimed lock order

**Evidence:** §5 line142 says global-first avoids mixed counter/tenant inversion, but tenant hooks acquire only own control and global hooks acquire only global epoch. No whole-transaction ordering is enforced for permitted direct source SQL.

Concrete two-connection trace:

1. Writer W changes tenant.synthetic/timezone, holding the tenant row lock and its hook's control lock, without a global lock.
2. Reader R takes global epoch SHARE, then waits for W's tenant lock while requesting tenant SHARE.
3. W, in the same still-open source transaction, changes an admitted global send-policy row. Its hook requests global epoch UPDATE/exclusive and waits for R.

W waits for R and R waits for W. Plain MVCC source reads do not remove this cycle because R has not reached them. A similar control/global cycle can follow a notice/seat change. PostgreSQL deadlock detection must abort one transaction; this is not a measured successful ordering.

**Consequence:** legitimate mixed source transactions/readers can fail. No false grant follows from a correctly propagated aborted transaction, and a writer rollback must roll back all associated epoch increments. The unsupported deadlock-avoidance claim cannot stand as a native contract.

**Finite correction:** either freeze/enforce a compatible whole source-transaction lock protocol for this bounded binding, or explicitly accept these deadlock aborts as loud transactional errors with exact rollback/retry limits. Do not report an aborted read as an empty success or retry an effective act invisibly. Include this precise barrier-controlled mixed-write cycle, both survivor outcomes and epoch rollback in independent native qualification. Do not require a repository-wide writer redesign merely to acknowledge and test this finite consequence.

## What is ready after those corrections

The smallest useful implementation remains the selected **fixture-only notification store and reader**, confined to `db/migrations/01NN_notification_activation_store.sql` and `packages/spine/activation/{__init__.py,authority.py}`. The queue assigns the actual migration number. A different witness maker owns its direct TestCase, actual migration/role/bootstrap closure, encoding vectors, direct INSERT/update bypasses, replay/revoke, source-change/epoch, tenant-coherence and corrected lock/ACL controls. No notification source cure, HTTP route, alternate receipt engine or candidate persistence is included.

The closed capability/purpose/scope, six commitments, immutable source references, exact input shapes, server-derived bundle/act digests, source/global epochs, unique request/revision, live-scope uniqueness and deferred local chain provide an independently testable direction. Fixture-only declarations honestly permit mechanics before real custody. Definition of required predicates is now finite; their SQL implementation, actual trigger attachment/enforcement and direct-path resistance remain unobserved. No source or native acceptance follows from this plan door.

**The store does not cure incumbent B2 yet.** Its positive requires stored synthetic TRUE and returns FixtureDecision; B2's incumbent negative uses a stored non-synthetic fictional campus to expose missing real-capability authority. A synthetic positive versus non-synthetic refusal can demonstrate enclosure mechanics without proving authority distinguishes otherwise equivalent eligible cases. Keep these scope claims separate. The post-cure missing-grant `UNAUTHORIZED` control applies within an otherwise admitted exact authority domain; this first slice returns `MISSING_BINDING` for real evidence and cannot substitute that refusal for a completed non-synthetic authority binding.

Every real provider must reject fixture provenance; a caller's fake wire label is no trust root. This first slice establishes no runtime isolation, callback reachability, actual custody or real grant. Startup preflight, every delivery/resume/deferred recheck, durable typed domain pins, guard-to-adapter loss/entry handshake, existing dispatcher durable release/executed semantics, SEC7b transaction-local tenancy, uncertain-effect/no-replay behavior, stage-to-proof/fold/export continuity, held route/worker/verifier bindings and every real gate/seat/value/consent/word/key/provider/external witness remain owed. No external gate must be declared complete to prepare the independently useful fictional store tests.

## Reading receipt and work manifest

- Whole37955-byte supplement and both whole briefs read in contiguous cuts of19000 and18955 bytes, with no tool truncation. Whole8119-byte parent correction read; parent hash independently measured. Prior parent/source readings remain my previously recorded readings, not the previous reviewer's claims.
- Newly necessary public source through `git -C C show origin/main:<path>` only: complete0004 DDL11447/`ec8c1c7458462fab436eb3a1b73d036b95aa91ee40b8ed84de14257f9f573d04`; complete0070 DDL6655/`7565760c2f81cb15f76c4edaa58623531ccaaa80c4e06ceece51b67138029ace`; compose293–365 containing complete artifact_hash and preceding artifact fields, full-blob identity53354/`ddec23b8b4692840b36ee30fa03a5110fed5a8d409702ea34176da5e47dc9452`. All three hashes independently measured; no full compose/import reading claim. Current base remainsf05c1bc6be77437b03643cf3e9b7aac83a8eb36b. Current run_send/dispatch/session/tenancy and required DDL/constitution/ordinary authority clauses were independently read in the preceding ACT1 task and used as disclosed there, without repeating the broad investigation.
- Parent supplied the two precise official PostgreSQL documentation checks; they are attributed above. This reviewer did not browse, connect to PostgreSQL, execute SQL or measure ACL/lock outcomes.
- Sole created output is this named ordinary door. No product/test/instrument/canon/sealed/metadata/Git mutation; no import/test/runtime/DB/Docker/socket/provider/paid/person/gate/CI/PR/merge/deploy action. No F2 witness edits or UNRUN result promotion. No held44/five consumer/worker-verifier/private/vault/secret/client/transcript/raw37/raw47/Reading52/RET-R5/rejected checkpoint reads or hashes. Q39–Q45 and all named holds survive.

**STOP:** five finite findings returned to root. One author correction and different byte review can resolve this contract; no broad new planning programme or founder policy question is requested. Final report identity is returned externally, not self-referenced here.
