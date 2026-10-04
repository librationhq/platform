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

## Independent recheck of §10 correction — 2026-10-04

### Verdict and exact basis

**S1–S5 are cured as engineering contract findings. No material defect remains in the reviewed correction. The composed contract is ready for its bounded independent store/reader witness and product ceremony, subject to root disposition.** This is plan readiness; no implementation, source, native, consumer, sealed-proof, custody or real-use acceptance is earned.

Reviewed target55691/`5677c29d6d622ff5e694bd2f17281299f8e21527d6ff16e7e5aaec2884454038`; original37955-byte prefix remains `98edd9384fb188234abcf8f6cabafc6caaea43795326e212e1b3e0d075356b4d`. The whole17736-byte §10 append was read in one bounded cut and independently measured as `2260a40dfce5c8771d0282aefdc8078b1f45e1f2514f4475b9b82950d976b724`. Exact touched prior clauses70–159 and the final §9 rules were re-read; the other original clauses remain my disclosed whole-contract reading. No additional product source, external documentation or runtime was acquired for this recheck.

The original door14832/`433e006ae6b177644b51362b29619e49a1e66ed6030744b6f228e7e41101f842` was verified before this sole append and remains its exact prefix. Prior findings are retained as history; disposition changes below are this checker's own judgment.

### Finite dispositions

| Finding | Independent disposition and implementation obligation |
|---|---|
| S1: locking ACL/helper closure | **CURED, static contract.** The specified inert UPDATE column on global epoch/control/tenant supplies the row-lock privilege. Unconditional statement triggers refuse actual guard UPDATE even with zero affected rows or self-assignment; row-locking SELECT does not fire those UPDATE triggers. Registrar's legitimate control-pointer grants remain constrained by checked act/chain guards. Exact spine/activation USAGE, current_tenant EXECUTE and finite source/read/byte/trigger helper grants now cover the described invoker/invalidator paths. Runtime callers gain no invalidator membership or direct definer entry. Native controls must prove locking succeeds under each actual role while every forbidden write fails; owner success is insufficient. Any additional nested helper needs its named checked grant before source acceptance. |
| S2: future PUBLIC EXECUTE | **CURED, static contract.** Explicit existing-function revocation is separate from the frozen actual creator's global default function EXECUTE revocation without IN SCHEMA. Activation inherits no new wildcard function grant. A genuinely later function with no explicit revoke, intended finite reader control and schema-only-revoke mutant are required. Another creator is outside the proven recipe until independently qualified. No installed default/ACL result is claimed. |
| S3: revoke branch | **CURED, static contract.** Revoke uses immutable exact fixture target/actor/provenance, trusted tenant/registrar, current revision/request and coherent append, while skipping synthetic/currentness/active/freeze/expiry/notice readiness. Its specific tenant UPDATE→control UPDATE order controls the general introductory wording; no control-before-tenant lock is inferred. Fresh ratify/authorize retain global→tenant→control and readiness. Direct revoke after flip/disable/expiry/source invalidation, old-authority nonrevival and fresh replacement controls make the exception falsifiable. |
| S4: expiry/mint | **CURED, static contract.** Positive persistence/fresh acts require an already existing exact future non-NULL expiry; the reader rechecks current database time on every call. NULL is an ineligible inspected fact, not a persisted positive. State-only normal moves preserve authority only with unchanged committed fields. COALESCE filling NULL remains a source mutation and stales old pins; no omitted hook, invented lifetime or auto-repin can make it pass. A per-call time observation must remain fresh, including calls within a transaction; a cached transaction-start time cannot satisfy the stated elapsed-expiry rule. Actual expiry producer and send-positive integration remain owed. |
| S5: mixed transactions | **CURED, static contract.** Deadlock freedom is withdrawn. SQLSTATE40P01 is a loud transaction error, with full rollback/context cleanup and zero automatic retries. The actual cycle records its observed victim; deterministic writer/reader rollback controls separately earn those survivor assertions. An unobserved actual victim branch stays unobserved. Explicit subsequent attempts retain request identity/currentness/revision rules and never silently replay an effective act. Native timing, victim and rollback outcomes remain unmeasured. |

The mechanism is finite and testable: SQL triggers protect every permitted direct mutation path, while separate actual-role controls challenge ACLs, RLS/coherence, source hooks, encodings, request/revision/revoke and local chain. The single audited definer remains epoch-only, with qualified schema/table/caller/context checks and no grant/source/provider operation. Source inspection, local commitment and fixture provenance continue to make narrower claims than signing, actual human authority or sealed proof.

### Smallest ready scope and retained obligations

Ready scope is the queue-assigned `01NN_notification_activation_store.sql` plus `packages/spine/activation/{__init__.py,authority.py}`, including the three inert lock columns/guards, finite SQL helper signatures/grants, global default recipe and corrected branch/expiry/error behavior. A different witness maker owns the store/reader test module and actual setup/creator/role/import qualification. Witness definitions precede the separate product maker; required direct-DML controls, per-hunk mutants, migration/bound-file/bypass and landing ceremony still apply. No native execution or product writing is authorized by this recheck itself.

This remains a stored-synthetic TRUE, fixture-declared mechanics slice. Its decision is not a real provider permit and does not cure B2's non-synthetic incumbent authority gap. F2's UNRUN baseline and oracle remain independently owned. No wire label substitutes for isolated fake runtime; no B2 positive/negative scope substitution is accepted.

Still owed: actual startup refusal before claim/executed/mint; per-delivery/resume/deferred currentness and typed pins; SEC7b/dispatcher owned transactions and local guard-to-adapter handshake; conservative uncertainty/restart/no-replay behavior; actual proof-event/fold/export and held consumer/worker/verifier bindings; all real gate contracts, credentials, human/campus acts, values/names/consent/words/provider/external witness and real-use authority. Store/reader plan readiness closes none of those obligations.

### Manifest and stop

Only this section is appended to the named door, preserving its original bytes. No product/source/test/instrument/canon/sealed/metadata/Git edit, import/SQL/native/DB/Docker/socket/provider/paid/person/gate/CI/PR/merge/deploy action; no held/private/raw/rejected content was accessed. All earlier exclusions and Q39–Q45 holds survive. Normal ordinary require_escalated writing was used; any refusal would stop the step without a proxy. No broad replan or new founder policy question is needed.

**STOP:** return the full and appended door identities externally. Root disposes this static contract judgment before the next separately bounded assignment.

## Independent §11 interface review — 2026-10-04

Whole added6818-byte interface appendix read and verified as `27492e602ace485f7549706520a5b2b449804f30b000b773c2aeeecd202e4081`; composed target62509/`ea419b4a3f8d1dbec442f29cd808ee9669813b29ba25c954790db0d6cf3168eb`. The previously reviewed55691-byte prefix remains `5677c29d6d622ff5e694bd2f17281299f8e21527d6ff16e7e5aaec2884454038`. Door22253/`f321e1fa2509bc2569536045d6d2b32dcac0eefa00e093e4cfd3cf6c86afdc0c` verified before this sole append; all prior bytes preserved.

**Disposition:** the added request/receipt/context shapes, literal SQL result rows, explicit LP field/header/time encoding, excluded INSERT server fields, P0001 DETAIL mapping and native-error propagation agree with the corrected store/reader contract. One finite P2 diagnostic mismatch remains; no new domain or authority defect was found. S1–S5 stay statically cured. Bounded witness/product interface readiness follows root's explicit disposition of the mismatch below; no runtime/source/real-use acceptance follows.

**I1 — P2, ordinary constructor errors:** §11 chooses generated frozen keyword-only dataclasses, then promises ValueError for unknown fields. A generated initializer naturally raises TypeError for an unexpected keyword, missing required argument or positional invocation of keyword-only arguments. Invalid supplied field values can be validated in the ordinary post-initialization/public-operation path and raise ValueError. A witness frozen to the blanket ValueError promise would reject conventional correct constructors or force unnecessary custom initialization.

**Finite correction recommended:** preserve the generated constructors. State TypeError for Python call-signature errors, including unknown/missing fields and illegal positional arguments; ValueError for malformed supplied primitive/enum/predecessor values. Do not add custom init merely to relabel signature diagnostics. Root can dispose this ordinary interface choice and have its exact contract/test expectation recorded before witness freeze; no founder policy question or broader plan is needed.

Reader refusal priority for simultaneous independent failures is not specified and is not invented by this review. Independent assertions should accept a finite applicable refusal for a genuinely multi-cause fixture, while using isolated predicates for exact-code controls. Exact target revoke/history/nonrevival and absence of a positive decision remain mandatory. Native ACL/FK/CHECK/unique/deadlock/setup errors retain their own classes; only the closed P0001 domain DETAIL becomes ActivationRefusal.

The explicit per-call clock_timestamp observation resolves fresh elapsed-expiry checks within a single transaction without adding a lifetime. Canonical SQL source digests remain distinct from the incumbent artifact hash. Context dataclasses remain typed inputs, never credentials. FixtureDecision remains synthetic/fixture-only and does not earn B2's non-synthetic cure, runtime fake isolation, actual send/guard/SEC7b/proof/custody or any real gate.

No new product source, external document, import, runtime/native/SQL/DB/provider or held/private content was acquired. Only this concise section is appended through the assigned ordinary escalation. Earlier holds and report-only boundaries survive. **STOP:** return this report's full and append identities externally for root disposition.
