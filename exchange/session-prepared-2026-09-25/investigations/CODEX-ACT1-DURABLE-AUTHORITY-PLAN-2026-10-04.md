# ACT-1 — durable campus evidence and activation authority

**Status: proposed implementation plan; independently unaccepted.** 2026-10-04. Investigator: Codex ACT-1 subagent. T2 planning for an authority/refusal mechanism, off actual activation, native execution, credential seating and irreversible person effects. One ordinary report is the entire work manifest. No product, test, instrument, ledger, metadata or canon edit is included.

## 1. Decision and limits

Choose **lane S**, with an unallocated `01NN` migration assigned by the single integration queue. Durable authority cannot honestly be supplied by a lane-M helper that reads filled configuration fields. Reuse existing source-owned values, seats, words, approvals, switches and custody mechanisms; add the missing authority history and a narrow reader. Do not create another general configuration system.

This is the separate unit scheduled by Settlement V.2. It neither changes the stopped ACT0 metadata step nor becomes a prerequisite for ACT0 A2. ACT0's original broad real-evidence helper proposal was superseded: its surviving runtime capability is exactly `ride_back.terminal`, with purposes `terminal_select` and `terminal_commit`, on a trusted stored `synthetic is True` tenant. ACT1 earns none of ACT0's unfinished native consumer acceptance. ACT0's inventory, pure policy declarations and offline admissions do not confer real-campus authority. ACT1 must not silently enlarge that purpose set.

**PR195 is an activation promise, not evidence that its conjunction exists.** Its PG1, VC1, PO1, KY1, LG1, AV1, EX2, SEC7, ACT0, ACT1, PRES1 and JC1 line names separately owed controls. A fake-wire pass proves bounded software behavior. It cannot prove a human's consent, a campus's numbers, key custody, an external witness, actual recipient reachability or an effective capability grant. A complete campus bundle must reference each required owner's accepted contract; a missing contract or held consumer binding is INCOMPLETE, never inferred from a passing neighbor.

The strongest justified road is a versioned campus authority record with separately controlled mutations and a shared final-entry reader. Its source and native integration can be made finite. The end-to-end real-use claim remains open until the held bindings, actual credentials, actual human acts and other gate owners' evidence stand. This plan does not claim that they stand.

## 2. Observed foundation and missing work

Product/canon basis is **only** `origin/main` at `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`, confirmed before reading. The continuation checkout's working product files are stale and were not used as current evidence.

| Current source mechanism | What it establishes | What ACT1 must not assume |
|---|---|---|
| `0001`: tenant UUID context, `synthetic`, nullable `activated_at` | Campus identity and a timestamp field | A timestamp has no ratification predicate, gate completeness, scoped grant or provenance |
| `0005`: immutable global releases with `ratified_by` | Attributed versioned vocabulary | Attribution text is not a credential or a new campus grant |
| `0006`/`0064`: immutable card approvals, scoped token kinds and one live token per authorization | Existing notice/artifact authority and revoked history | A case/addition token cannot be repurposed as campus activation authority |
| `0067`/`0068`/`0076`: global policy, typed freeze, versions and ratified machine values | Existing policy and emergency stop | Global policy defaults do not supply newly required campus choices; a thaw is not activation |
| `0075`: campus timezone, delivery immutability | A durable clock field and finite delivery state changes | PostgreSQL recognizes more timezone syntax than strict campus-chosen IANA evidence; non-NULL is insufficient |
| `0092`/`0099`, `api/session.py` | Existing operator IDs, active directory entry, tenant-bound signed cookie, existing OIDC subject binding | Active/login/session validity is not an approver scope, person consent, published name or first capability grant |
| `0103`/`0106` | Released notice words, approval-bound exact content and immutable signed columns | A caller's authority label/citation alone cannot seat new outward words or consent |
| `0116` | A non-owner, non-BYPASSRLS `spine_app` role exists | Its broad current and future table/function grants do not prevent same-campus authority forgery; production credential seating is separately owed |
| `dispatch.py` and `send.py` | Notice epoch fence, committed stale-release behavior, hold checks, per-delivery freeze, CAS and sealed delivery moves | No durable campus grant is re-derived at each delivery's `seam.send` entry |
| `0002`, `0035` | Sealed event machinery; graph-specific RI hardening | New authority references are not automatically covered by graph-only hardening or by an unread export/fold/verifier |

Current session authentication re-reads the existing active operator and derives tenant context. ACT1 will use that identity rather than mint another permanent person identifier. It will require a separate effective authority predicate. Existing own-tenant SQL predicates remain necessary even when RLS exists. The `current_tenant` GUC is a context belt, not an independent human credential.

The committed duties are distinct:

- **Record facts:** store an attributed, versioned claim and the exact source object it concerns. Recording is not review, ratification, technical readiness or permission to use real people.
- **Review and ratify:** bind the accountable human's actual act to precise evidence, source versions, scope and words. E16.1 forbids self-assigned authority. E16.2 requires the actual convergence record hash or truthful explicit null where its solo-phase rule applies. A software parser cannot prove actual human custody.
- **Authorize use:** a separate exact campus/capability/purpose act, after the required gates and reserved human acts stand. No automatic grant follows review or a filled field.
- **Revoke or supersede:** invalidate future entry immediately at a serialized local boundary, keep history, and require a new act for replacement. Revocation does not rewrite completed sends or recall remote bytes.
- **Preserve human duties:** refusal of automation leaves manual safety/after-hours escalation and existing operator duties intact. It does not close a card or fabricate an emergency exception.

R209 seats campus numbers with staff and founder ratification, preserving already Registry-ratified authority within its real scope. R215 requires an actual approving person's chosen public name: role-only and internal handles refuse. R201 binds words to actual state and bytes; R205/R214 bind reviewed and seated language variants, including native-language plus English requirements, to exact artifacts. R203 relay/reveal remains a separate named witnessed act after actual SMS activation. Emergency standing approvals retain exact destination/template/class scope, revocability and the existing human fallback. Shadow authority cannot inherit permission for a real send. No new retention duration, approver-role termination rule, authority envelope, judgment grant or outward sentence is proposed.

## 3. Two credible roads

**Road 1, selected: small durable authority ledger plus references to existing homes.** New tables hold evidence metadata, immutable bundles and scoped acts. A monotonic tenant revision fences decisions. An ordinary application can submit a candidate and inspect safe refusals; a separately seated registrar can make effective acts only under the actual founder/campus ceremony. Every side-effecting owner calls the shared reader at its real final entry. People benefit because reviewed words, staff choices and authorizations cannot quietly drift into a different effect.

**Road 2: immutable founder-controlled external activation artifacts, consumed through a narrow database projection.** A real custody-controlled artifact could bind all exact source objects and human acts; the application receives only verified projections and revocations. This avoids broad application mutation rights but still needs durable projection, authenticated importer, monotonic revisions, local revocation serialization and consumer integration. No presently read source establishes such a seated importer, signing custody or revocation feed. Choosing it now would introduce more unearned infrastructure and availability assumptions. Retain it as a future custody design if its owner supplies accepted mechanics; do not equate an agent-written JSON document and hash with that artifact.

Neither road can use a bare `activated_at`, boolean gate list, self-reported signature, provider credential or ordinary logged-in operator as the trust root. Existing card approvals and global release tables have the wrong authority domain for a first campus grant.

## 4. Concrete schema and predicates

### 4.1 New durable structures

The `01NN` migration adds three tenant-scoped append-only tables and one protected revision column. Names below are proposed, not observed:

1. **`tenants.activation_revision bigint NOT NULL DEFAULT 0 CHECK (>= 0)`**. All changes that can affect activation readiness increment it under a tenant-row exclusive lock. It is a fence, not an authority flag. Protect direct writes to this column and `activated_at`; preserve `activated_at` only as the first successful activation's historical projection. Deactivation does not clear history, and reading this field alone never authorizes an effect.
2. **`campus_activation_evidence`**: composite primary key `(tenant_id, evidence_id)`; `gate_code`, finite `evidence_kind`, `schema_version`, `source_kind`, `source_key`, `source_version`, `source_digest`, `producer_contract_digest`, `consumer_contract_digest`, `recorded_by_operator_id`, database `recorded_at`, optional `supersedes_evidence_id`. Same-campus composite FKs for operators and predecessor. Digests are exactly 32 bytes; version is positive; a predecessor cannot be self or foreign-campus. No UPDATE/DELETE. This stores references and provenance, not contact values or a free-form authority blob.
3. **`campus_activation_bundles`**: primary key `(tenant_id, bundle_id)`; positive `bundle_version`; canonical manifest digest and closed-schema version; database `created_at`; `created_by_operator_id`; optional predecessor. Immutable membership is represented by **`campus_activation_bundle_members`**, primary key `(tenant_id, bundle_id, gate_code, evidence_id)`, with same-campus FKs. The canonical manifest includes the sorted exact members, required gate contract versions, capability/purpose, scope, all source object versions/digests and dependency edges. Reject duplicate slots, missing required slots, unknown slots, cyclic dependencies and conflicting evidence. A digest is recomputed from these typed records, never accepted as a caller's proof of contents.
4. **`campus_activation_acts`**: primary key `(tenant_id, act_id)`; closed `act_kind` = `review`, `ratify`, `authorize`, `revoke`, `supersede`; bundle FK; exact finite capability/purpose; typed scope; `actor_operator_id`; database `recorded_at`; expected/resulting tenant revisions; actual ceremony-record reference/digest; appropriate prior-act FK; convergence-record digest or typed explicit-null statement where applicable. An `authorize` references a live matching ratification; a revoke references the exact authorization; replacement references the old act and a new bundle/ratification. No UPDATE/DELETE. A unique predecessor transition and unique `(tenant_id, resulting_revision)` prevent duplicate effective transitions. Transaction checks, not a CHECK with subqueries, validate referenced live states and scope under the tenant lock.

There are four new physical tables because bundle membership is relational. Do not add a mutable `approved=true` column. Claim rows may be corrected only by new predecessor-linked rows; ratification and authorization never inherit automatically across a correction. A single UUID is not evidence of identity; existing operator and source identities remain authoritative.

The gate code set starts with the exact PR195 identifiers above, not an arbitrary caller-supplied key. Each owner supplies a finite typed contract to the ACT0 inventory; ACT1 stores that accepted contract's digest. Required gates are a campus core plus the specifically declared capability's owner requirements. One missing required owner makes that capability INCOMPLETE. No wildcard `all adapters`, text-to-SQL resolver, arbitrary file path, caller-selected verification callback or dynamically imported gate implementation is permitted.

### 4.2 Evidence kinds and source-owned values

A finite resolver in the ACT1 service accepts only these discriminated forms:

| Evidence kind | Exact binding and validation |
|---|---|
| `owned_source_check` | Accepted producer/consumer contract digests, specific source object version and digest, independent verdict reference; code validates the exact owner contract's fields and admitted verification state |
| `owned_value_ref` | Closed source kind + typed source key; re-read the actual source-owned value, type/unit/range and ratification scope. Already ratified global values retain their own authority; no silent campus override |
| `operator_scope_ref` | Existing active operator, exact campus/scope and approving role source, actual staff/person/founder seating reference; consent reference and exact published display-name digest. Role-only names, handles and mismatched names refuse |
| `word_artifact_ref` | Exact existing released/signed word objects and every required variant, hashes, review and seating references; changed destination/template/content/variant requires replacement evidence and acts |
| `reserved_act_ref` | Exact accepted gate-owner record for actual custody, provider seating, retention, external witness or other reserved act; source type admitted by its owner, not a URL/string whose existence is treated as permission |

Evidence rows record claims; they do not certify themselves. A source resolver reads the source object and its trusted authorizing act, verifies the exact binding, then derives status. Caller metadata, an agent signature or a successful provider ping is not substituted for a reserved act.

Contacts, endpoint addresses, provider credentials, KEKs, raw identity claims, confidential resource bodies and retention schedules remain in their existing lawful custody. New tables do not copy them. Internal evidence carries opaque exact owner references; safe API results carry only gate identifiers, status and revisions. The resolver's type dispatch must never dereference an arbitrary local path or reveal a secret in an error.

For campus numbers or approving scopes without a presently qualified durable source, return **INCOMPLETE** with the exact missing owner binding. Do not create a generic campus JSON settings table to make readiness appear complete. A particular owner may later need its own typed durable value table: that is a finite owner change with the actual key/type/unit/range and R209 seating, not an ACT1 default or a new founder question manufactured by this plan. Timezone already has a source home; validate the staff-chosen strict IANA value through accepted owner evidence rather than claim PostgreSQL's syntactic acceptance proves that choice.

### 4.3 Derived state and lifecycle

No state is trusted from a stored label. The reader derives:

`RECORDED → REVIEWED → RATIFIED → TECHNICALLY_READY → USE_AUTHORIZED`.

These are distinguishable views of evidence and acts. `REVOKED`, `SUPERSEDED`, `STALE`, `UNKNOWN` and `INCOMPLETE` are refusal states, not alternative authority. A reviewed bundle can still be incomplete. A technically ready bundle can still lack an actual grant. All required live facts must be true at entry, not merely true when the row was recorded.

`USE_AUTHORIZED(tenant, capability, purpose, scope)` requires: authenticated trusted tenant; finite declaration; admitted source bindings; complete exact bundle; each source still current; matching immutable words/values/consent/scopes; live ratification by the actual accountable authority; separate live exact authorization; actor seats still active where the owned domain requires them; all prerequisite reserved gates effective; no applicable revoke, supersede, expiry, freeze or grant-bound violation; and matching current tenant revision. Unknown/malformed values refuse loudly rather than becoming an empty success. No age-based expiry or default lifetime is invented: use only the owning domain's ratified clock; absent required lifetime/cadence evidence is incomplete.

Any source change relevant to those facts must participate in the tenant revision protocol. The finite owner inventory must name its writer and consumer. If a source cannot signal its relevant changes or be re-read reliably at final entry, its binding is unqualified; an ACT1 cache cannot hide that gap. New approver consent, word variants or numeric choices always produce new evidence and a new bundle. Old authority cannot revive after a revoke, source rollback, database restore or seat reactivation; replacement requires a distinct recorded act and current references.

## 5. Actor custody, SQL authority and API

### 5.1 Effective mutation boundary

Use the existing session authentication for ordinary operator proposals. It derives `tenant_id` and `operator_id` server-side and checks the current operator; request bodies cannot supply either, an effective role, a founder signature or a grant decision. Same-campus authorization must still be checked separately.

**Effective acts are unavailable to `spine_app`.** The selected road uses a separately seated founder-controlled registrar connection for a narrowly scoped transaction. No public HTTP ratify/activate endpoint, general administrative shortcut, reusable delegation envelope or `SECURITY DEFINER` authority-minting function is added. The registrar accepts only the exact ceremony record and bundle/scope named by the actual authorized act. Its credential must be actually installed and held through the already required founder/campus ceremony; a role name or a body field naming the founder cannot do that. Fixture credentials prove a permission boundary only.

The migration must explicitly:

- Revoke INSERT/UPDATE/DELETE and unnecessary SELECT on the authority tables from `PUBLIC` and `spine_app`, overriding `0116`'s existing grants and its future object defaults. Grant ordinary application only the finite projection/read rights and candidate-recording path it needs; candidate insertion is a separate unprivileged claim table/path or an invoker service whose grant cannot reach effective acts. Prefer an **untrusted candidate table** added only if ordinary proposal persistence is required; its records never participate directly in the authority predicate. This is an optional fifth table, not an authority store.
- Protect the tenant columns: PostgreSQL table-level UPDATE overrides a column revoke, so revoke broad tenant UPDATE from `spine_app`, then explicitly regrant only lawful existing writable columns. Inventory those exact incumbent callers in the finite migration door; do not assume a column REVOKE defeats a table grant. Effective activation/revision columns remain unavailable.
- Revoke default EXECUTE for newly created functions from `PUBLIC` and application roles. Any narrow helper is `SECURITY INVOKER`, has fixed schema-qualified SQL/search path, and has explicit EXECUTE grants. Avoid adding callable mutation helpers when service SQL suffices.
- Set and verify defaults for the **actual creating/migrating role**, not a nominal role that creates no objects. Reconcile `ALTER DEFAULT PRIVILEGES` for tables/sequences/functions with `0116`; future objects must not regain effective DML/EXECUTE. Test both present objects and an object made later by that role.
- Use composite tenant FKs, explicit own-tenant SQL and FORCE RLS on all tenant authority/candidate tables. The application is non-owner/no BYPASSRLS; the registrar also operates with narrow non-owner grants and a checked tenant context. A migration owner/superuser is outside runtime authority and cannot be represented as proof of RLS safety.

The SQL boundary constrains an application caller. It does not prove that a founder-controlled credential is in the founder's custody or that a recorded ceremony actually happened. Genuine ceremony provenance remains an acceptance item of its gate owner. No implementation agent seats that credential under this plan.

### 5.2 Finite service and transport contracts

Proposed `packages/spine/activation/authority.py` contains typed inputs, finite resolvers, canonicalization and the following service functions; ordinary domain services never assemble their own activation conjunction:

- `record_candidate(cur, *, witnessed_operator, candidate)` records a typed claim/proposal only. Unknown gate/source kind/type/version refuses; no effective act follows.
- `inspect_bundle(cur, *, witnessed_operator, bundle_id, capability, purpose, scope)` returns a safe typed readiness report. It does not authorize wire entry or publish evidence contents.
- `apply_scoped_act(conn, *, registrar_context, expected_revision, act)` owns one explicit READ COMMITTED transaction, re-derives all referenced facts, appends the act and seal, bumps the revision and commits. The registrar context comes from actual connection custody and accepted ceremony provenance, never request fields. A failed check commits no authority transition.
- `require_current_authority(cur, *, tenant_id, capability, purpose, scope, expected_revision=None)` returns a typed immutable `ActivationDecision` or a typed refusal. It asserts authenticated tenant/context and current source/grant facts. No cached `True` or timestamp can satisfy it.

`ActivationDecision v1` contains only tenant UUID, finite capability/purpose/scope, bundle ID/digest, authorizing act ID, revision and database observation time. `ActivationRefusal v1` has closed reason codes `UNKNOWN_DECLARATION`, `MISSING_BINDING`, `MALFORMED_EVIDENCE`, `INCOMPLETE`, `STALE_SOURCE`, `STALE_REVISION`, `UNRATIFIED`, `UNAUTHORIZED`, `REVOKED`, `SCOPE_MISMATCH`, `TENANT_MISMATCH`, `CONTEXT_INVALID`, `FROZEN`. Safe detail is a gate code, never a contact or raw provenance body. Database/infrastructure failure is an error, not synthetic success or a hidden refusal swallowed as empty data.

Proposed `packages/spine/api/activation.py` offers only witnessed, tenant-derived inspect and candidate operations. Any route mounting in held `api/app.py` remains unqualified; a separately tested router does not earn actual product-route acceptance. Service authentication may reuse `api/session.py`, but its OIDC dependency/import closure must be explicitly qualified before native tests. No unauthenticated preview API or body-selected tenant is introduced.

**ACT0 interface:** supply this finite typed reader to the separately owned real-capability binding only after its owner authorizes and qualifies that expansion. Keep ACT0 terminal synthetic admission untouched. The declaration/inventory can list the ACT1 capability contract and exact reader ownership without granting it. ACT0 policy schemas, red/sabotage/admission receipts and actual person authority remain separate objects. A pure admission receipt proves committed references under its own rules; it is not a campus ratification.

## 6. Locks, final entry and recovery

### 6.1 Ordering and durable transitions

For ACT1 mutations: own transaction → checked tenant context → `tenants FOR UPDATE` → referenced authority/source rows in stable primary-key order → append act and event → increment revision → commit. Simultaneous activation at the same `expected_revision` has one winner; retry must re-read and name a distinct requested act. Idempotence uses an exact scoped request/act identity and digest: same request/same bytes returns the existing result, same request/different bytes refuses.

For admitted card work: `tenants FOR SHARE` → card `FOR NO KEY UPDATE` → authority references → outbox/delivery rows in stable order. This carries ACT0 erratum 2's corrected card lock. A path must not acquire a card lock then seek the tenant lock. Readers never upgrade SHARE to UPDATE during the same operation. All relevant authority-changing writers must take the tenant exclusive lock; otherwise the revision protocol is incomplete.

A permission-bearing domain artifact pins the bundle, act and activation revision in explicit typed columns/reference records. Do not quietly change the existing four quoted outbox epoch components (`approval`, `freeze_state`, `policy_cap`, `graph_release`) to a new unreviewed JSON definition. Activation provenance is an additional typed binding with its own witnesses. Existing notice token, expiry, freeze, cap, signed-audience, release and exact-content checks survive unchanged in meaning.

### 6.2 The actual send seam and a finite integration conflict

Observed `run_send` claims and fences the outbox before minting deliveries. `_drive_queued` verifies signed content and consent, makes a sealed `queued → sending` move, then calls `seam.send(endpoint, body, client_ref=delivery_id)`. `_move` rechecks freeze at each sending move. `resume_send` and deferred work re-enter the driving path; `verify_hold_epoch` also checks expiry, case-token revocation, cap and freezes. It intentionally treats frozen post-mint recipients differently from pre-mint graph-release comparison. Preserve that distinction.

Add the shared authority check at the **per-delivery entry in `_drive_queued`**, including re-entry after a hold, not only at `proceed_to_wire`. The check binds the current exact route/capability/scope and pinned artifact. On revision drift, re-derive every relevant source; if the approved artifact/authority changed, refuse until newly approved/reseated. Do not update an old pin merely because a new bundle is ready. A mid-loop revoke prevents the next entry while earlier completed/ambiguous attempts keep their honest state.

There is an actual source/canon integration debt: ARCHITECTURE §7.2 requires explicit transactions/SET LOCAL/pool hygiene, while dispatch `_assert_connection_contract` requires autocommit, IDLE and READ COMMITTED so stale release and executed writes cannot be rolled back by a caller. **Do not wrap incumbent `proceed_to_wire` in a caller transaction.** Proposed finite reconciliation: dispatch owns short explicit READ COMMITTED transactions from an IDLE connection, sets tenant locally, and commits its release/executed decisions before returning. The ordinary caller cannot erase those effects. This is a proposed owned-transaction solution, not current evidence; it needs the dispatch owner's existing rollback/isolation witnesses and SEC-7b integration qualification. It is not a repository-wide tenancy redesign. Until qualified, source acceptance must state this exact debt and cannot claim native end-to-end final-entry fencing.

### 6.3 Revoke versus a remote effect

The local contract is ordered: if revoke commits before final entry, entry refuses; if a valid entry wins serialization first, that admitted attempt is recorded at its exact revision. The remote provider cannot be made transactional with PostgreSQL. An entry record is not a receipt, and revoke cannot physically recall an already admitted attempt.

The bounded proposed final-entry protocol takes tenant SHARE, checks current authority and the existing domain fence, and commits a delivery `sending` entry with pinned activation provenance before invoking the adapter. An independently held guard lock must cover the narrow local admission-to-adapter-entry interval if the contract claims revoke cannot win between those points; it must not rely on a caller rollbackable transaction to preserve sending. Adapter entry and lock release need an explicit bounded handshake owned by the send service. A lost guard/worker before that handshake must cancel local entry where possible and leave the durable attempt conservatively `sending`/ambiguous, never requeue it as an unsent fact. This exact adapter/guard handshake is **unearned native binding debt**, not a promise of atomic remote revoke. A real provider with no fencing cannot prove physical start ordering after a connection/process loss.

After provider acceptance, record the actual channel-specific rung and existing seal; after timeout/uncertain acceptance, keep `outcome_ambiguous`; on worker loss, the existing ambiguity reconciliation must retain the pinned entry and stable `delivery_id` reference. Resume may drive only never-entered queued rows under current authority. No metadata correction, restore, cache refresh or revoke triggers a resend. DLR/receipt recording and manual safety work remain lawful during a freeze; do not treat receipt writes as new sends.

Durable restore qualification checks authority tables, revisions and entry pins together. A restored old authorization cannot overwrite a known later revoke or be declared live without the owning custody/anchor reconciliation. This plan adds no new retention duration, global recall or destruction policy.

## 7. Independent witnesses and finite maker work

A different witness maker authors the assertions and controls before product cure. The product maker does not edit the witness oracle to pass. Root judges the ordinary report; instrument/product owners own all operative policy, parsed JSON, schema, declarations and admission inputs. Attributed ACT0 fixture claims remain attributed: its pure A1 ran 26 methods with 25 successes and three phase assertions, its cure is static-ready and unrun, and its native consumer baseline/product remain incomplete. No run here changes that state.

### 7.1 Meaningful incumbent red first

Two baseline witnesses target actual current behavior rather than a missing API:

- **B1, naked activation:** in a fresh fictional campus fixture with the actual non-owner `spine_app` role, attempt an own-campus `UPDATE tenants SET activated_at=...` without an authority act. Assert SQL refusal and unchanged field. Incumbent broad table UPDATE permits the write; capture that behavioral red. A zero-row foreign-campus UPDATE is not this baseline. After cure, the authorized registrar control must make the lawful projection while the application remains refused.
- **B2, actual fake seam:** create an otherwise valid signed notice/audience/consent/timezone and a stored non-synthetic fictional campus with naked `activated_at`, but no durable campus authorization. Drive the existing `run_send`/`_drive_queued` path with an in-memory fake adapter that records invocations and can reach no socket. Assert zero fake calls and unchanged queued/claimable work at the declared refusal boundary. Incumbent notice fencing lacks the campus authority conjunct, so a valid fixture should reach the fake. First prove the incumbent positive control reaches the callback; if fixture/setup prevents it, report setup debt, never call import failure or missing ACT1 API behavioral red.

Baseline B2 requires the exact current compose/notice/snapshot/consent fixture closure and a lawful valid signed artifact. The witness maker reads only specifically admitted public definitions and builds its own minimal fixture; it must not import a held reader or inherit an incumbent TestCase/setup class. Choosing a synthetic tenant would test ACT0 fiction policy instead of the real-capability absence. All records remain fictional `example.edu`/`555-01xx`; a fake seam and test-only registrar cannot qualify real use.

### 7.2 Complete witness pairs

`B` rows above are incumbent red-first. The following rows are new-contract functional/native acceptance; absence of the new schema is not their claimed behavioral red.

| ID and scenario | Assertion | Negative/positive control | Specific mutant to kill |
|---|---|---|---|
| F1 typed source/value | Unknown key, bool-as-int, bad version/digest, wrong unit and arbitrary resolver path refuse; safe error exposes no raw value | Exact accepted closed-kind source succeeds to RECORDED only | Replace resolver/type checks with truthiness or arbitrary lookup |
| F2 distinct authority states | Recorded/reviewed/ready without actual authorization refuses entry | Exact ratification plus separate scoped authorization admits the fixture capability | Treat `reviewed`, `activated_at` or an evidence label as a grant |
| F3 exact artifact/currentness | Changed word variant, public-name digest, destination, consent, number or source version stales old bundle | Unchanged exact objects admit; replacement needs new bundle and act | Drop digest/version/variant comparison or auto-repin pending work |
| F4 revocation/history | Revoke refuses old act; seat/source rollback and reactivation cannot revive it; UPDATE/DELETE history denied | New separately ratified replacement can admit; old rows remain queryable internally | Live-wins query ignoring the referenced revoke or mutable status overwrite |
| N1 application mutation | B1 after cure plus direct INSERT act, tenant-column update, helper EXECUTE and sequence use all denied to same-campus application | Narrow registrar fixture can make one exact lawful act; candidate path remains untrusted | Regrant broad table UPDATE/DML, PUBLIC EXECUTE or add definer helper |
| N2 future grants | An authority-shaped future object made by actual migration role receives no effective application/PUBLIC rights | Explicit harmless read/candidate object works under finite grant | Set defaults for wrong creator or restore `0116` wildcard defaults |
| N3 tenant/coherence | Campus B cannot read/mutate A's evidence or reuse A's source/act/member IDs, under actual app RLS and explicit predicates | Own-campus evidence reads; exact same-campus FK insertion works | Remove tenant predicate/RLS or use a single-column cross-campus FK |
| N4 simultaneous acts | Two independent connections at same revision yield one committed transition, one stale refusal; no duplicate grant/seal | Sequential next-revision replacement works | Remove tenant lock, expected-revision compare or unique transition |
| N5 revoke/entry ordering | Barrier-controlled revoke-first yields zero fake calls; entry-first yields one pinned admitted attempt and revoke blocks row two | No revoke delivers both otherwise valid fake rows | Cache authorization, omit row-level recheck or ignore revision |
| N6 held/resume/change | Pending/quiet-hour/resume work refuses changed/revoked authority without rewriting old pin or ending card | Unchanged authorized resume drives only queued rows | Check only initial outbox fence or repin old approval on resume |
| N7 rollback/isolation/context | Caller rollback cannot erase committed stale release/entry; wrong tenant, pooled stale context and snapshot isolation refuse | Own IDLE READ COMMITTED path persists exact state/seal | Caller transaction wrapper, REPEATABLE READ or missing SET LOCAL/context cleanup |
| N8 partial/lost effect | Timeout or worker loss retains sending/ambiguity and stable delivery reference; resume never repeats entered attempt | Determinate fake acceptance records exact channel rung; queued next row may later admit | Requeue on uncertainty, infer accept from entry or resend on restore |
| N9 restore/append seal | Backup/restore retains exact acts/revisions/pins; failed act rolls back all changes; mutation and seal commit together | Read restored history and an unchanged fictional bundle with qualified reconciliation | Separate commits, drop predecessor/revoke on restore or treat restore as authorization |

B2's negative control is the missing campus grant while all incumbent notice prerequisites are valid; its positive control is the same incumbent valid fixture with a callback reachable. After cure, separately seated fictional authority is the positive control. Mutants must be per-hunk and finite: do not weaken unrelated checks to force a red. Each witness owns explicit barrier timing, assertions and fake-call counts; a log line or elapsed timeout alone is not a concurrency result.

### 7.3 Planned files, dependencies and unit ceremony

Maker files:

- `db/migrations/01NN_campus_activation_authority.sql`: schema, RLS/coherence, immutable triggers, current/default privileges and protected tenant projection. Exact number assigned at integration, never reserved here.
- `packages/spine/activation/__init__.py`, `authority.py`: finite types/resolvers, mutation and current-authority reader. No runtime import of an inventory generator or admission-file parser.
- `packages/spine/api/activation.py`: candidate/inspect router only. Held application mount remains an exact separate binding.
- `packages/spine/notify/dispatch.py`, `packages/spine/notify/send.py`: the bounded additional provenance/final-entry seam and owned-transaction reconciliation, under their owner and SEC-7b. Existing freezes, epoch semantics, stale-release persistence and hold checks stay witnessed.
- `packages/spine/tests/test_campus_activation.py`, `test_campus_activation_authority.py`, `test_campus_activation_concurrency.py`: independently authored functional/native witnesses. No gate/CI/§22 instrument changes proposed.

A native witness is a direct `unittest.TestCase` owning a fresh `start_db` lifecycle, migration application, narrow actual roles, two or more separate DB connections and explicit cleanup. It does not inherit TestCase fixture helpers or assert that ACT0's unrun support cure already works. Exact `db_util` import/setup closure and the currently attributed support debt must be qualified before any native run. Neither missing psycopg/FastAPI, an absent new API, an invalid migration bootstrap nor forbidden source admission is a red result.

Next witness maker must obtain, within its own bounded assignment, exact migration filenames/creator identity and bootstrap behavior, notification fixture constructors/import closure, tenancy/session/OIDC dependency closure and the existing rollback/hold regression witnesses. It must state any held transitive import rather than run it. No public source permission is inferred for worker-held verifier or external-landing sequences. Small pure type/canonicalization assertions can avoid those imports; they do not earn native durability or product binding.

Sealing: choose a finite machine-only `access.campus_authority_changed` event (proposed) for tenant-level act changes, compatible with `0002`'s cardless `access` family. Its literal/schema cell follows R151's door/digest/founder-strike rule; no new outward sentence. Payload carries safe IDs/revisions/digests/action, not names, contacts or ceremony bodies. Add explicit source-owner contract for stage-to-proof continuity. `proof/verify.py`, export verifier and architecture mapping are held: new event inclusion, independent fold/export verification and inventory mapping remain unqualified. Do not call an inserted staging row end-to-end sealed proof.

Unit order is Settlement's ceremony: investigator plan → different plan door/root decision → independent meaningful incumbent witnesses → separate product maker → ordinary per-hunk sabotage and controls → applicable bypass/bound-file instruments → DRAFT design review for any new operator screen → two landing checkers who built none of it → full gate/CI/real-clock/clone evidence when authorized. The next ready step is the different plan door, followed by the finite B1/B2 witness assignment. This is not a request to rerun stopped ACT0 work, add a new preparation chain or execute a native run now.

## 8. Acceptance and retained obligations

| Acceptance layer | Evidence that can earn it | Still outside that claim |
|---|---|---|
| Fictional functional | Typed malformed/unknown/stale/refusal/state/canonicalization witnesses and per-hunk mutants | SQL privileges, real custody, live route reachability, physical delivery |
| Native durability/concurrency/tenant | Actual least-privilege roles, present/future grants, own DB transactions and barrier races, rollback and restore witnesses | Production credential custody, actual founder/person/campus consent |
| Actual domain binding | B2 cured at actual send entry and all resume/deferred callers; dispatch durability preserved; ACT0 finite interface owned; exact sources/held routes/proof/export/worker bindings qualified | Other gates' real acts, carrier outcomes or real-use authorization |
| Reserved real seating and activation | Actual founder/staff/person decisions and names, numbers, variant seating, providers/credentials/keys, retention/custody, emergency artifacts, external witness and exact grant under their existing ceremonies | No agent-written report, fixture token or software pass substitutes for these acts |

Open bindings are exact: (1) owner contracts and durable homes for any required campus value/role/consent/retention fact not yet qualified; (2) current-change writer hooks for each referenced source; (3) finite SEC-7b/dispatch owned-transaction and pool-context integration; (4) native guard-to-adapter-entry handshake and conservative loss handling; (5) held `api/app.py` mount, `understand/router.py` consumer, `proof/verify.py`, `verifier/verify_libration_export.py`, `tools/archmap.py`, and relevant held worker/verifier/external-landing callers; (6) independent actual human provenance/custody and gate-owner real-use evidence. These are source/native/real-act acceptance limits, not newly invented founder policy questions. There is no demonstrated new reserved policy fork requiring a question now.

ACT0 Q39–Q44 holds persist; Q45 metadata retry remains unanswered. ACT0 native baseline/product remain incomplete. Audit PR271 remains closed. Cost R232 remains parked. R233 removed those spending ceilings but did not authorize paid execution, source access or hold release; all explicit paid approvals still bind. Neither ordinary report permission nor this plan authorizes implementation, tests, DB, Docker, sockets, imports, providers, Git mutation, gates, CI, PR/merge/deploy or real-person contact.

## 9. Evidence ledger and read limits

### 9.1 Ordinary records

Direct ordinary records were used for bounded task clauses; full-file hashes below identify bytes, not a claim of full semantic reading. ACT0 corrections outrank their original interface. All hashes were measured read-only in this task.

| Record under continuation checkout | Bytes / SHA-256 | Semantic span used |
|---|---|---|
| `exchange/session-prepared-2026-09-25/briefs/CODEX-ACT1-DURABLE-AUTHORITY-PLAN-2026-10-04.md` | 9536 / `40f17d237b370fd3984e2c9d00ed1c34435b006a5603617a2de6beb6db11899e` | Complete bounded assignment |
| `.../doors/CODEX-DL1-HELD-READER-METADATA-ANNEX-2026-10-03.md` | 10509 / `d904f4d8de5dd549ff3c582fec8f03970db438d76df57b9ec8b3c4871792ce27` | Complete metadata annex, read first; no excluded contents followed |
| `.../investigations/CODEX-ACT0-PLAN-2026-10-01.md` | 45025 / `42822f993c883989caa05170df1df5fade633c7f5a7577d58c766a1bed1cf586` | Original duties/interfaces/ownership, §§1–4 and concluding implementation/acceptance; corrected below |
| `.../investigations/CODEX-ACT0-PLAN-ERRATUM-1-2026-10-01.md` | 34689 / `b7746c3041adb0b988db761e5684b6dadc08d46df61f1e0bd271d54bf2cd8ec3` | Lines 1–227 and 469–576: finite terminal purposes, fiction, corrected ACT1 duties and ceremony |
| `.../investigations/CODEX-ACT0-PLAN-ERRATUM-2-2026-10-01.md` | 45534 / `5472325ed0d12803a82ccb93b4ff0fc82acaa12bd3bfedecc12b21baee30ea4e` | Lines 1–260, 537–733, 792–912: ownership/admission, fixture closure, corrected locks/timezone/authority |
| `.../investigations/CODEX-ACT0-PLAN-ERRATUM-3-2026-10-03.md` | 51994 / `3b0977db1863cf20ecb7f4e6209c95026f2b36882606536ddeb27807ec9e932c` | Policy/admission separation and task-relevant grammar/literal corrections; truncated middle recovered at 109–169 |
| `exchange/SETTLEMENT-2026-10-01.md` | 35207 / `ad682ef82e4c0f3d21e317887605ef679f86b9aacb404f6627593b854507eecc` | Parts III PR195/ACT0/ACT1 row, V.1/V.2 and VII acts; row recovered at 60–78 after long output |
| `exchange/RULINGS_2026-09-30.md` | 190091 / `b708095c4fe0670c4556560246f85c9536dfed9644454461205bb5d1d3d79524` | 226–232 R151; 450–518 R198–217/R219; 972–1003 R233, complete task clauses |
| `exchange/PRESUMED_RULINGS.md` | 956804 / `dbf42a49df799fd2e9e60c2bd2c3861e45517b6bcf37fe7024c6b60cec1b8a54` | Task-specific PR195 index/PR216–219 and PR225 C19 SEC-7b within 1950–2070; no claim of reading the full ledger |

### 9.2 Current public source

All hashes identify the complete `git show origin/main:<path>` blob. Semantic reading was limited to relevant complete DDL/functions/clauses, with source boundaries retained. These are reproducible at the pinned commit; no fetch occurred.

| Main blob | SHA-256 | Task-relevant reading |
|---|---|---|
| `3_Engineering.md` | `e305f312586468e3c459ac0142d92be40b5b572e233cb4dd5fe34ce9b2d7a82e` | Card 31–68; relevant §§1–6, §§9–11 and their Check/Why; §16 549–583 complete; Registry named humans, keeper triggers and campaign/authority-envelope clauses within 2106–2255. Long Registry middle truncated; unrelated seal-history prose not treated as fully read |
| `1_Vision.md` | `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21` | Pin check only in this task; no new full semantic reading claimed |
| `ARCHITECTURE.md` | `d98e75456dc76f826bd062edeae056b62b0e46d9d655c27d09479fd72073b2de` | Complete task clauses 739–791, 1230–1281, 1353–1457, 1863–1947: after-hours, custody/checkpoint, emergency/shadow and identity/tenant law |
| `db/migrations/0001_tenants_and_rls.sql` | `f98064ad0abb25928bc2f1005c67626bc7cae642564ba82d15f3b4da4c1471df` | Tenant/context DDL |
| `db/migrations/0002_sealed_store.sql` | `784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476` | Event/outbox/proof DDL and card-scope constraints |
| `db/migrations/0005_releases.sql` | `af116937959cdf5b7e2ecb6c93602f959b33caedcb6eead288047d40292f3a80` | Release/schema/triggers; no authority inferred from attribution |
| `db/migrations/0006_approvals_and_projections.sql` | `cd65ffbe716555752233d11970f69cfe13b6693a7e26cb0db136cea2f3ab32bd` | Approval/token/snapshot DDL |
| `db/migrations/0035_the_constraint_cannot_be_disarmed.sql` | `ed6db61ec5572fa2a04772b79223787069b664a7e19a0e334ac8e5b9b3c52fe5` | Graph RI hardening and event-trigger authority |
| `db/migrations/0064_one_live_token_per_authorization.sql` | `97a11fc62ad84691489841bbda91df76defc36caef8b99f7191a78f66c619030` | Live-token index/kinds |
| `db/migrations/0067_the_kill_switch_and_the_cap_are_stored.sql` | `35e702c03caf47ab03729411749ed3eda07453f2f21204330c69a9c3c56a9da3` | Policy/freeze DDL |
| `db/migrations/0068_the_switch_cannot_be_mistyped_and_the_fence_reads_it.sql` | `8fd3138760f271744aac87f47674191406cde1b67cf19928af6ecef527a0d142` | Typed checks and version trigger |
| `db/migrations/0075_a_notice_learns_its_urgency_and_a_campus_gets_a_clock.sql` | `a21b2485bc4e3350290d2d155e282ef817a1ab1e95c72e218b1e2c91470d230a` | Timezone and delivery edges |
| `db/migrations/0076_the_rulings_have_a_row.sql` | `8a39780569379a003bf6926f994c491ece484bcca5b4e9fba827be3f1d2bf40b` | Ratified policy values |
| `db/migrations/0092_the_seat_gets_a_witnessed_name.sql` | `e5e1a2bb6675fcedf634bd5f62c132589b84d0b2cf7d55e99a07c8f3fafa604d` | Operator IDs/names/active/password |
| `db/migrations/0099_the_seat_learns_the_name_its_campus_idp_uses.sql` | `13ed20ff56a1e44ed4183b9d7ef2446e4d0147eee0ddfde1ab7afb3492b85736` | Existing OIDC identity and seating boundary |
| `db/migrations/0103_the_words_a_person_reads_have_a_release.sql` | `8a12db0ea898d8059aa13bab4df34a3153b18ddad151460e59d2424b80d14dbe` | Versioned word release/authority checks |
| `db/migrations/0106_the_signed_words_cannot_move.sql` | `725aeec037d580cf013f85d85db1f4b094dbdf165fd402c268d34cc729978379` | Signed artifact/content immutability |
| `db/migrations/0116_the_role_that_rls_binds.sql` | `fb19c3d250818312d4330a78f65c504916b5513a204bd88b5cf92d701e9aebf4` | Complete role/grants/default privileges |
| `packages/spine/api/session.py` | `ab8445136da275c9b52d4a88192ecf3e5498cc37b89a1481b3138802ce532192` | Connection/token/WitnessedOperator/resolution/require_operator, 1–590 |
| `packages/spine/tenancy.py` | `8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24` | Complete tenant-context assertions |
| `packages/spine/notify/dispatch.py` | `429e8becb42f290dd733fad7e35c7796e843eea0604d2d38f35bc725af96e39c` | Complete current_epoch, connection contract, hold check, claim/fence/release within 137–1060 |
| `packages/spine/notify/send.py` | `02b3b637afced7202cd0695abfa5a2b95429893c85129cdb56e9324e658a73ec` | Complete _move 164–253, declared wires/run_send 491–777, drive/activate/resume 803–1118; deferred callers remain attributed, not newly fully read |

Pin tool output was:

```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  -
f05c1bc6be77437b03643cf3e9b7aac83a8eb36b
```

Main `START_HERE.md` and `session/harness/codex.md` were read for orientation; `exchange/THE_HANDOFF.md` was bounded to 1–235. No session verify/state tool or whole-tree checker was run. A guessed 0068 path returned ordinary Git “path does not exist”; a names-only migration listing identified the actual path above. That was not a guard refusal and did not lead to a source bypass.

The metadata annex's 44 held input paths were excluded from fresh reading, searching and hashing; the five held consumers named in §8 were also excluded. No worker-held verifier/external-landing sequences, private/vault, secret/.env, client/session/transcript/raw37/raw47, RET-R5, rejected checkpoint or token/database-maintenance content was accessed. No runtime/import/native/provider/paid action or Git mutation occurred. Report writing uses the ordinary escalated filesystem permission mechanism for this one authorized ordinary output; a refusal would stop that exact write without an alternate route.

## 10. Compact manifest and handback

- **Created:** this ordinary ACT1 plan only, under the assigned `P/investigations` path.
- **Observed:** pinned public source/ordinary records and the specific gaps above; no live/native acceptance asserted.
- **Proposed:** lane S authority ledger, protected effective mutations, finite reader, bounded send integration and independent witness contracts.
- **Unaccepted:** plan door, B1/B2 red evidence, all implementation/native/consumer/real-act acceptance.
- **Next ready action:** different plan door/root judgment, then independent finite incumbent witness assignment. ACT0 stopped metadata and all existing holds retain their current state.

The handback freezes this file's length and SHA-256 externally, avoiding a self-referential digest. The investigator does not sign its own plan acceptance.

## 11. Append-only correction after independent door — 2026-10-04

This append corrects §§6.2, 7.1–7.2 and 9.2 above. It preserves the original 51,160 bytes unchanged. Independent door `doors/CODEX-ACT1-DURABLE-AUTHORITY-INDEPENDENT-DOOR-2026-10-04.md` was read whole: 14,352 bytes / SHA-256 `c80a16b4510215e62bff7a133833adad3934dd65c350a8013451b57656ed0408`. Root authorizes this finite ordinary correction and the direction for separately bounded independent incumbent witness preparation. No witness, product, native or real-use acceptance follows from this append.

### D1 resolved: B1 is a selected new-contract privilege witness

The own-campus `activated_at` write is **B1, a new ACT1 application privilege/projection contract witness**. The original claim that every such write without a proposed authority act establishes an incumbent behavioral red is withdrawn. The proposed act tables do not exist on the incumbent; a historical-field write alone does not demonstrate an unlocked real capability or violation of a specifically proved existing activation constraint. Current source predicts broad application DML, but no native observation has been made here.

Retain the same-campus actual non-owner application-role test after cure: direct application update of the protected projection, effective act DML and effective helper execution must refuse; the independently scoped fictional registrar control may perform its lawful projection. This verifies the newly chosen SQL boundary. N1/N2 remain new-contract controls. If a later witness claims incumbent activation-law harm, it must name an existing source constraint, demonstrate that constraint absent and prove the dependent consequence separately; this plan currently supplies no such additional baseline. **B2 is the plausible incumbent dependent-effect baseline**, subject to a reachable valid fake callback control.

### D2 resolved: B2 has both startup and final-entry boundaries

For the full `run_send` B2 slice, add an initial `require_current_authority` preflight **before `claim_for_send`, before any `proceed_to_wire` executed/release decision, and before notice transition or delivery minting**. An initial absence of campus authorization must raise a typed authority refusal and make zero fake callbacks. A final-entry-only guard cannot earn the initial no-mutation claim.

The independently frozen fixture must capture the exact existing operation/outbox row and approved notice row before invocation, using their actual fixture-returned keys, plus the notice's delivery rows. Its initial no-authority assertion is: the operation/outbox row is byte/value-equivalent to the captured pending unclaimed row; the notice row remains equivalent to its captured approved row; no delivery row has been minted for that notice; no `queued → sending` move or associated delivery-state seal occurred; fake invocation count is zero. Freeze those actual columns, row keys and canonical comparison in the bounded fixture assignment before execution. The assertion concerns these workflow records, not a claim that no separate safe refusal log can exist. No arbitrary timestamps, inferred row identity or global database equality is substituted for those records.

For the post-cure startup slice with otherwise complete declared fictional facts but no live matching authorization, expect `ActivationRefusal` with `UNAUTHORIZED`. A fixture with an unqualified required source binding instead expects its specific `MISSING_BINDING`/`INCOMPLETE` refusal and does not substitute for the exact absent-grant case. The incumbent does not have this new API; the meaningful baseline is the actual callback/state assertion against its existing reachable path. Missing API/import/setup failure is not its red.

Startup preflight is insufficient for later entry. Retain a mandatory current-authority check at **every per-delivery entry before the sealed `queued → sending` move and adapter invocation**, and mandatory resume/deferred-entry checks before those paths can drive rows. The shared per-delivery check still executes on every row even after a resume/deferred head check. It re-derives current exact scope, sources, live grant and pinned revision alongside the existing notice/freeze/expiry/content obligations; it does not silently repin an old artifact. The lock/guard-to-adapter protocol and SEC-7b/dispatch reconciliation remain unearned as already stated.

Distinguish three assertions:

1. Authorization absent before initial `run_send`: the preflight refuses before claim/executed/mint; the captured initial workflow rows remain unchanged and there are zero callbacks.
2. Revocation after earlier lawful admission: already committed claims, notice transitions, delivery entries and actual/ambiguous outcomes retain their history. The next entry refuses, its queued row remains unsent, and no new callback is made for it. This race does **not** promise to restore the initial pending outbox or approved notice.
3. A separately declared pre-minted `_drive_queued` slice: compare that slice's queued delivery before/after refusal and zero callbacks. It earns only that entry boundary, not full `run_send` no-mutation coverage.

The **incumbent reachable-fake control** proves that an otherwise valid current-source notice fixture reaches the fake seam. It is a source-targeted baseline control, not an expected send retained after cure. Once the cure exists, the same no-authority fixture must refuse. The **post-cure authorized positive** uses a separately ratified and authorized fictional bundle at its exact declared scope; only that positive may reach the fake. Keep their source versions, assertions and control roles distinct. Never expect a no-authority send after cure.

### D3 retained: maker contract remains incomplete

The direction is not a maker-ready authority contract. Before **product maker dispatch**, freeze one useful fictional capability/purpose from its owner, exact discriminated source kinds/keys/versions/scope, canonical byte encoding, required gate members and current-change writers. Decide candidate persistence for that slice. Define the registrar's exact direct grants and all mutation paths: state which transition, live-ratification, scope, membership, revision and seal invariants are enforced on every permitted SQL path, and which are explicit trusted-custody obligations. Add a direct-DML bypass control for enforceable invariants; service-only checks cannot be advertised as SQL invariants if direct registrar INSERT can bypass them. Real human provenance/credential custody remains separately owed.

This compact first-slice contract is required before product implementation. It is **not** a prerequisite to the separately bounded incumbent B2 fixture/source preparation, and it does not require settling every real-campus gate owner now. No authority/schema decision or source access is acquired by this correction. Native fixture closure, actual creator/role, admitted imports and exact callback reachability remain obligations of that bounded witness assignment before execution.

### D4 resolved: corrected source locators

The hashes in §9.2 were correct; these two filenames were not. Use only these actual pinned public paths:

- `db/migrations/0035_the_ri_hardening_becomes_a_law.sql`: 5,623 bytes / SHA-256 `ed6db61ec5572fa2a04772b79223787069b664a7e19a0e334ac8e5b9b3c52fe5`, replacing the erroneous `0035_the_constraint_cannot_be_disarmed.sql` locator.
- `db/migrations/0076_the_rulings_become_rows.sql`: 5,860 bytes / SHA-256 `8a39780569379a003bf6926f994c491ece484bcca5b4e9fba827be3f1d2bf40b`, replacing the erroneous `0076_the_rulings_have_a_row.sql` locator.

These corrected path/length/hash identities were independently verified by checker and root at the same pinned main commit. No new product investigation was performed for this append. D1, D2 and D4 are corrected as above; D3 remains an explicit pre-product obligation. All existing holds, acceptance limits and the original report-only work boundary remain in force. Root/different checker owns acceptance, never this author.
