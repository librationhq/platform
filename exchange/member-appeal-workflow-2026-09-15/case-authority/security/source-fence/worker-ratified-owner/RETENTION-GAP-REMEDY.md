# Preserve ratification discoverability through content erasure

2026-09-19 · Codex sub-agent `/root/import_authority_audit` · T0/off-cliff source investigation of a future T2 schema/ownership cure. Exchange-only recommendation; no imports, SQL, Git, fold/R3 execution, product changes or runtime-packet changes. No parked package or private source read.

**Recommendation:** capture the four-field identity of each ratification staging row atomically when it is created, retain that identity independently of raw staging/quarantine content, and use it with the existing immutable exact-origin outcomes/events. Do not keep raw content to make the worker's predicate work. Do not interpret raw deletion, reconciliation metadata or a later ratification as withdrawal of an unresolved earlier act. Keep newest folded `seq` as the claim-selection rule.

## Why an existing table alone cannot close this gap

Candidate02's guard discovers acts through current `event_staging` rows. The supplied `visibility-sql/contracts-v2.sql` contains explicit reproductions: deleting a quarantined stage exposes the old claim (183–198); moving a completed stage's card makes its original card ready (241–294). These are encoded counterexamples already reported by the parent, not newly executed here. Quarantine removal alone is harmless to this predicate while staging remains; staging removal loses the association.

0128's `event_staging_outcomes` survives raw erasure and is immutable, but has only tenant/staging/event/quarantine identities. It appears at publication/quarantine, not at initial staging. Adding card/literal there closes neither deletion of a still-pending stage nor movement before outcome creation. Weakening its exactly-one-terminal-outcome rule to manufacture a pending outcome would complicate a presently clear contract.

The existing `case_security_source_versions` tombstones retain source kind/id/revision/live for six other kinds, with no staging-to-card/literal association. Its trigger-only metadata writer is a useful implementation pattern, not an already-sufficient data source. `assertion_ratifications` concerns per-assertion approvals, not these human triage acts. Reusing either name would obscure distinct semantics.

## Smallest complete prospective change

1. Add a private operational identity relation, provisionally `ratification_staging_sources`, containing only `tenant_id`, `staging_id`, `card_id`, and `literal`. Require a card, restrict the literal to the existing two ratification literals, use `(tenant_id, staging_id)` as its key, and index `(tenant_id, card_id)`. No payload, actor, reason, content digest, timestamp or copied claim. No FK/cascade requiring raw staging or quarantine to survive. This records that a staging identity existed for a card; it neither ratifies a claim nor creates a second source of claim values.

2. An ALWAYS trigger captures that identity in the same transaction as a ratification staging INSERT. Failed insertion/transaction rollback must leave no witness. Use a narrowly owned trigger-only writer, fixed search path, actual relation/operation checks, tenant coherence, FORCE RLS, no PUBLIC/application mutation grants, and column-minimal worker SELECT. Make identity UPDATE/DELETE/TRUNCATE unavailable during its operational retention. Test role privileges; a SECURITY DEFINER label by itself proves nothing.

3. Preserve the original association. Once witnessed, reject changes to its raw row's tenant, staging ID, card or literal; reject re-inserting its consumed tenant/staging identity, even under a different literal. Reject UPDATE conversions from a non-ratification into a ratification: a new act gets a new staging identity through the normal INSERT path. Permit lawful raw payload erasure and raw row deletion. This prevents metadata reassociation from acting as an undocumented human cancellation or transfer. It does not by itself qualify who may mutate remaining payload content.

4. Replace the worker's discovery source, in both its advisory queue and its owned read, with the witness relation. A witnessed act is unresolved unless an immutable outcome joins its exact event on tenant/staging/event and the event matches the witnessed card/literal. Quarantine never joins a published event. A retained raw row with `folded=false` still blocks, conservatively preserving candidate02's completion requirement; raw absence does not block an otherwise exact published event. No raw payload or quarantine snapshot is needed. In pseudocode, the blocking predicate is:

   ```sql
   EXISTS (
     SELECT 1 FROM ratification_staging_sources w
     LEFT JOIN event_staging s
       ON s.tenant_id=w.tenant_id AND s.staging_id=w.staging_id
     WHERE w.tenant_id=card.tenant_id AND w.card_id=card.card_id
       AND (s.folded=false OR NOT EXISTS (
         SELECT 1 FROM event_staging_outcomes o JOIN events e
           ON e.tenant_id=o.tenant_id AND e.event_id=o.event_id
          AND e.fold_staging_id=o.staging_id
         WHERE o.tenant_id=w.tenant_id AND o.staging_id=w.staging_id
           AND e.card_id=w.card_id AND e.literal=w.literal
       ))
   )
   ```

   This is a query design, not executable migration SQL. At ordinary outcome creation 0128 already requires the real stage, exact association and commit-time completion. Do not add a raw-row-presence requirement after lawful erasure. Keep a single statement snapshot for this predicate and the selected newest folded event; preserve queue filtering before LIMIT and existing disjoint counters. Recheck current card eligibility under the owner, and make no route/draft writes on defer. No waits for folding under source X.

5. Close insertion bypasses for the regime being claimed. After an explicit technical cutover, a new ratification event must have a nonnull exact staging origin and matching witness; 0128 continues to perform its actual source/outcome validation. Historical NULL-origin events need not be rewritten. New NULL-origin ratification insertion cannot remain an unqualified alternate writer while claiming current-source protection. This is a narrow producer/publication contract to qualify, not authority to execute or resume the stopped fold/R3 lane now.

The witness is durable **across content erasure**, not a declaration of infinite retention. Register its internal control/proof-reference purpose, store and applicable audit clock explicitly under the existing retention framework. References can remain identifying metadata. While a card is eligible for automatic routing, expiring its only unresolved witness must not restore eligibility; retire/mark the coverage unavailable before any authorized witness purge. Do not invent an independent forever-store or a new retention duration. Fictional qualification needs no new real-data purpose or P0 storage implementation; actual retention activation still follows the existing governed schedule and holds. If that existing schedule cannot cover these minimal references, that precise retention conflict needs disposition before real use.

## Concurrency that must be earned

The selected `ratify` enters source X before reading/locking the card; its action and staging INSERT share the owner transaction. `commit_action` also enters source-write mode before its mutation. Thus a cooperating pending ratifier and the worker already serialize. The witness must share that same commit; a background sweep is too late.

The database insertion guard must take a **real** source S lock for a new ratification before creating its witness, even if the context marker claims admission. The existing fence deliberately treats its GUC as context, not proof of a held lock. Entry adapters must still acquire S/X before prior card/staging/source locks. A trigger acquiring S late can close the visibility race but introduce a card→source/source→card deadlock; it cannot certify correct caller ordering. Audit the finite insertion paths and exercise that schedule. Do not silently widen the eight-table fence to all staging/fold activity and call it qualified.

This narrower design need not acquire a new source lock merely to erase raw content: erasure no longer changes the discoverable identity. Publication of an already-unresolved witnessed act can race a worker conservatively: a snapshot sees unresolved and defers, or sees its atomically committed exact publication. A new act cannot commit its witness behind a worker holding X. The nonnull-origin rule is essential here: an uncoordinated fresh NULL-origin event would otherwise bypass that argument. Raw identity changes refuse rather than move the blocker. Ordinary outcome/event immutability remains essential; privileged DDL/bypass is outside this claim.

Exact publication is not necessarily the most recent human act by wall time. 0123 expressly records transaction-start/fold-order inversion. Continue selecting greatest folded `seq`; do not substitute staging ID, witness insertion order, event UUID, recorded time or null-supersession guesses.

## Honest cutover and recovery limits

Install capture and guards with a transactional, writer-coordinated cutover. Seed retained staging identities and exact-origin published identities from their existing metadata only where associations agree. Conflicts are qualification failures, not an invitation to select the convenient version. A currently reclassified raw row is not proof of its original association. An outcome for a deleted pending/quarantined stage cannot reveal its missing card/literal; the missing information is not recoverable by joining harder. This review proposes no read of old quarantine payloads to reconstruct it.

For a new empty fictional tenant/card population created entirely after capture, continuous coverage can be demonstrated directly. For existing cards, record an explicit coverage boundary backed by evidence; do not certify pre-cutover absence from today's empty staging table. If coverage is unknown, automatic routing remains unqualified for those cards. A shared tenant cutover stamp alone does not repair old holes. No guessed historical backfill and no reset of real data is authorized here.

Preserving a deleted pending or quarantined act can leave the card deferred indefinitely. That is an exposed recovery obligation, not a completed user journey. The architecture says poison is paged and **human-reconciled, never silently dropped**; no inspected field defines cancellation, reclassification, or fallback permission. Neither a fresh ratification, `reconciled_at`, a timeout nor content erasure automatically releases the old obligation. If existing human reconciliation cannot publish/resolve an erased act lawfully, a separate governed recovery decision is needed. This report does not invent that disposition to make the queue green.

## Tests needed before claiming the cure

Run with fictional fixtures and non-owner tenant roles; these are recommendations, not test results.

- Pending ratification plus older folded claim: delete the raw stage, erase its payload, and remove any unrelated quarantine. The original card remains deferred; no route, assessment or notice writes occur.
- Completed quarantine: remove raw stage and quarantine in either order; reconcile metadata alone; insert a later valid ratification. The unresolved original witness remains a blocker in every case.
- Exact publication: delete raw staging/quarantine afterward; the witness/outcome/event still establishes publication and the newest folded seq is selected. Retained raw `folded=false`, missing outcome, wrong origin/card/literal and legacy NULL-origin matches remain refused/deferred.
- Reassociation/reuse: attempt witnessed tenant/staging/card/literal changes, deletion followed by ID reuse with another literal, and nonclaim→claim UPDATE. Refuse without changing the original witness or card readiness. Fresh legitimate INSERT remains possible.
- Atomicity: roll back capture plus staging, fail the capture trigger, fail exact publication before completion, and commit capture plus raw erasure in one transaction. The first two leave neither act nor witness; failed publication leaves the committed act unresolved; erasure is never cancellation.
- Paired schedules: ratifier holds X before worker; worker holds X before ratifier; worker reads during pending→publication; deletion races the worker; publication transaction rolls back. Assert actual blocking/release and zero forbidden writes, not elapsed-time guesses. Separately exercise a caller that already holds a card lock before triggering S and demonstrate the supported entry protocol avoids inversion.
- Publication bypass: after cutover, direct NULL-origin ratification INSERT and exact-origin publication lacking its witness refuse. Historical legacy events remain unchanged and cannot manufacture evidence for a missing stage.
- Authorization/RLS: two real fixture tenants, no privileged owner shortcut, no raw payload/quarantine SELECT grant, no witness UPDATE/DELETE/TRUNCATE, no callable writer-function bypass or forged-context shortcut. Test trigger rollback and schema search-path hardening.
- Queue regressions: more than ten deferred cards before ready cards; first-ever pending cards remain unclaimed; advisory selection followed by a new committed witness defers at the owned read. Preserve separate queue/attempt counts.
- History/order/retention: contradictory and missing backfill sources refuse qualification; wholly post-cutover fixtures qualify; greatest seq wins despite contrary timestamps. Simulated witness expiry cannot silently restore an old card's eligibility. No retained payload appears in the witness or its logs.

## Authority and next step

This is an ordinary integrity cure for the already-approved claims source and fail-closed ownership direction. The finite sources do **not** establish a founder prohibition on designing a nonsealed schema, trigger or product regression test. No new literal, human authority, routing order, withdrawal rule, recipient, send permission, source prompt or acceptance threshold is needed for the prospective guard above. The current assignment is nevertheless exchange-only; no product landing is granted by this report. Source-fence, exact-origin fold integration and their actual ownership remain dependencies requiring their own qualification.

Changing the sealed/gate machinery, declaring missing history repaired, choosing a new substantive withdrawal policy, or introducing a new real-data retention purpose/clock would cross different retained boundaries. Do not describe ordinary missing implementation evidence as requiring a founder policy decision. The cheapest sound next step is a bounded exchange candidate for the identity table/capture/immutability guards and metadata query, reviewed statically first, then a selected SQL fixture proving raw-erasure and identity-rebinding cases. Keep stopped fold execution stopped; disclose that the broader runtime guarantee is incomplete until its publication boundary and paired schedules are qualified.

## Evidence binding

`F` below is `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/`. SHA-256 values were obtained with `shasum -a 256`; these are source bindings, not execution evidence. Reads were the named schemas, target worker/producer functions, and architecture §§5.7/6.7. The SQL reproduction file was read in full; no SQL ran in this investigation.

| Source | SHA-256 |
|---|---|
| `F/worker-ratified-owner/CLAIM-VISIBILITY.md` | `7ae27e16cdfba67e29eb77a11b7c8b5c4b7d704d6de7b024373908a736790611` |
| `F/worker-ratified-owner/candidate02/worker.py` | `b53d4f3d2a52a3fd9e09238850b24da7a3ecb5b896425ef131e593be6dd825e8` |
| `F/worker-ratified-owner/visibility-sql/contracts-v2.sql` | `1553b50c4d717eefcea011cf969a3d03380e957db3ba8bdf2f3eb8a1e3fcc456` |
| `F/../case-access/schema/case_access.prospective.sql` | `743cf5acadb72ec47eb96933bd4ac4c267adf5b8d757bfc247bdeccb72ecd3de` |
| `F/schema/source_fence.prospective.sql` | `8b565bed2207f95f6d17b6e2c9e2e141a367eccbbf6d40a30d623dfe323835e5` |
| `F/candidate01/files/packages/spine/triage/ratify.py` | `638f1ff9e69bd8bdfbec043a5ee528f50fc22b5f00ffc916901b2f139727cecd` |
| `F/candidate01/files/packages/spine/route/apply.py` | `4a5ee858a1daaf83679b59131da5c37d6e9a2645981cb8e1ecd1c06bffca061f` |
| `exchange/r3-receipt-engagement-2026-09-15/v2/files/db/migrations/0128_fold_outcomes_keep_their_actual_source.sql` | `87f6fbd6dd29d14d6669a1462428f657d09cc8f549d4e27385ec4c517fe8c517` |
| `db/migrations/0002_sealed_store.sql` | `784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476` |
| `db/migrations/0123_the_second_ratification_names_the_first.sql` | `77784553047889640c76c321754432958084be886f53de81dc4241c418958160` |
| `ARCHITECTURE.md` | `8131b94d38f838b19c30531cc3f1caf72107cad33f5b13b4201af6c97984215f` |
