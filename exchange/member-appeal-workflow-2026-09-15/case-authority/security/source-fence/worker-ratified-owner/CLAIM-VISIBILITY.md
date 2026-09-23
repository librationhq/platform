# Current ratification visibility — finite source investigation

T0/off-cliff, exchange-only. Source investigation, not implementation approval or runtime evidence. No target imports, SQL execution, fold/R3 Python, provider activity or schema/code changes. The proposed guard below is not implemented here.

**Concrete gap.** Candidate worker `_ratified_claims` (846–888) reads only the newest folded claim payload. Its owned routing unit takes source X first (908), but a newer ratification can already have committed into staging while the older claim remains newest in `events`. The worker then routes the older claim. The selected producer and worker serialize their transactions; that does not make staged work folded.

**Actual producer boundary.** Canonical `ratify` validates the human act and records the existing claim fields. The captured successor adds source X at entry, before the card read/lock; its exact patch changes only that import and the ratification/disposition entry calls. It requires an existing owned transaction. The card `FOR UPDATE`, folded max(seq)/pending-stage count, literal/pointer choice and `commit_action` staging occur within the same transaction (captured ratify 274–340; captured apply 195, 266–272). Nested transaction blocks are savepoints under the owner: successful release retains locks and writes until outer completion. There is no intermediate committed ratification between the card change and staging insert.

Thus an uncommitted cooperating ratifier blocks the worker at source X; rollback leaves no new act. A committed pending ratification releases X and creates the concrete gap. A ratifier arriving behind the worker waits before reading the card and may later fail the existing legal-base predicate; a waiting request is not committed intent. The first-ever pending claim without a folded claim is not selected by the existing folded-claim queue. Canonical ratify alone lacks the new entry; actual caller ownership/selected-module integration still needs qualification.

**Smallest existing-facts guard.** Inside the worker's owner and source X, use one statement snapshot for (a) `EXISTS` over same-tenant/card staging rows with `folded=false` and either existing ratification literal, and (b) the newest folded claim, retaining its `event_id`, `seq` and literal alongside the already-used payload. Detecting pending work requires no staging payload/reason read. Any pending row should produce an explicit deferred result with no route/assessment/notice writes; leave the owned unit rather than waiting for fold under X. This adds neither a new claim source nor an ordering rule, literal, schema, retry schedule or withdrawal decision.

For exact-origin publication, a single snapshot sees either pending staging or the committed outcome/completion; separate queries can mix those states. The guard earns only “no visibly pending ratification in this snapshot, using the newest folded claim.” It does not establish latest human intent or authorize routing from staged payload. Exact event identity also makes the selected local input observable; `event_id` is a transport identifier, whereas 0123 identifies chain `seq` as proof-bound. This investigation does not verify a proof.

**Publication and retention limits.** Selected 0128 locks the actual pending staging row and compares card/literal/actor/payload when recording a nonnull-origin event or quarantine. Its immutable outcome binds the staging ID to exactly one event or quarantine; the event foreign key binds tenant/staging/event together. Automatic association plus deferred completion requires that outcome and `folded=true` commit together. Events have unique tenant/seq and existing immutable mutation guards. However, source-fence's eight-table set excludes events, staging and outcomes. SQL constraints do not establish participating publication ownership: NULL-origin legacy insertion remains allowed, and `keep_fold_source` does not require every folded staging row to have an outcome.

A quarantine outcome can complete a ratification without publishing a claim event. Pending-only detection then clears, although no inspected rule authorizes treating that superseding act as withdrawn and falling back to the older claim. Retained staging metadata plus outcome/quarantine can expose that condition without returning protected content. But raw staging/quarantine removal is expressly allowed; retained outcomes contain no card/literal, and a changed quarantine snapshot loses its binding. These sources cannot certify historical absence after that evidence disappears. `reconciled_at` or a quarantine ID is not a void/fallback permission. Refusal/defer preserves this uncertainty; automatic fallback would require an actual governed disposition not supplied by the finite sources.

**Existing rule stays intact.** 0096/0123 explicitly distinguish chain order from serialized human acts: transaction-start `created_at` can put a later lock-holder's act at a lower folded seq. Taking X does not change an already-started transaction's timestamp. Do not replace newest-folded ordering with staging IDs/timestamps, null supersession rescue or unsealed input. The worker also already documents the future `reopen_verdict_error`/fresh-ratification obligation; this investigation establishes no performer or new policy. Current-claim completeness and paired PostgreSQL schedules remain unqualified.

## Exact evidence bindings

Paths below are repository-relative; `F/` means `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/`. All 13 SHA-256 values matched at report creation. The canonical/captured ratify delta was mechanically compared with its exact patch. Reads were confined to the named producer, helper/schema, worker functions and SQL definitions; no fold implementation was read.

- `packages/spine/triage/ratify.py` — `a68fb599905f7b345a7bf48ef7837e85d50a1032ab4596fcbecdc1e6157cd33b`
- `F/candidate01/files/packages/spine/triage/ratify.py` — `638f1ff9e69bd8bdfbec043a5ee528f50fc22b5f00ffc916901b2f139727cecd`
- `F/candidate01/packages__spine__triage__ratify.py.patch` — `53e5a47b5a32572a95269e3db0949fb676fad007821d65b99b8cb7c45535eaa0`
- `F/candidate01/files/packages/spine/route/apply.py` — `4a5ee858a1daaf83679b59131da5c37d6e9a2645981cb8e1ecd1c06bffca061f`
- `F/candidate01/security_fence.py` — `b5da4162d3b919b36179aa8c47f6d72a5fba875977faaf79425e6b14f62a96a9`
- `F/schema/source_fence.prospective.sql` — `8b565bed2207f95f6d17b6e2c9e2e141a367eccbbf6d40a30d623dfe323835e5`
- `F/worker-ratified-owner/candidate01/worker.py` — `d69192f05100c4cbf11367cc67190e3a8b8d81217f1c217eff38abf5c8e286a6`
- `F/worker-ratified-owner/candidate01/README.md` — `e2411921c55425e57a0c068e849caa140c82ff3e06edf931ee286cbfb1b10750`
- `F/worker-ratified-owner/candidate01/worker.patch` — `02224e7627ea7ff4c25b4ae1c43a9ae94e1bbd2b306c57a53adf121b109080e9`
- `db/migrations/0002_sealed_store.sql` — `784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476`
- `db/migrations/0096_the_staged_seals_learn_their_order.sql` — `071184ae403391a3618c7ecb7b1970b83fa2e213c4d8b38b240fcc1c47fca157`
- `db/migrations/0123_the_second_ratification_names_the_first.sql` — `77784553047889640c76c321754432958084be886f53de81dc4241c418958160`
- `exchange/r3-receipt-engagement-2026-09-15/v2/files/db/migrations/0128_fold_outcomes_keep_their_actual_source.sql` — `87f6fbd6dd29d14d6669a1462428f657d09cc8f549d4e27385ec4c517fe8c517`


## Follow-up: retained nonpublication and queue visibility

Append-only supplement to report SHA-256 `cf1e595508b9ad1b8d7a20d74771c8a9179796d2a87d76ba08a51d9e67d5dffe`. Source text only; no execution, implementation or policy change. Evidence is the same bound 0002/0128 definitions and candidate worker queue at 953–1037; no new source dependency.

One metadata predicate can conservatively defer any **retained** ratification staging row that is pending **or** has no exact bound published event. The following proposed queue query spells it out. Parameters are tenant UUID, the existing two ratification literals as text[], and the existing limit 10. This query reads no payload, quarantine snapshot or reason. `blocked` is a local query alias, not a proposed schema field/function.

```sql
WITH status AS MATERIALIZED (
    SELECT c.card_id, c.created_at,
           EXISTS (
               SELECT 1 FROM spine.events e
               WHERE e.tenant_id = c.tenant_id AND e.card_id = c.card_id
                 AND e.literal = ANY($2::text[])
           ) AS has_claim,
           EXISTS (
               SELECT 1 FROM spine.event_staging s
               WHERE s.tenant_id = c.tenant_id AND s.card_id = c.card_id
                 AND s.literal = ANY($2::text[])
                 AND (
                     NOT s.folded OR NOT EXISTS (
                         SELECT 1
                         FROM spine.event_staging_outcomes o
                         JOIN spine.events e
                           ON e.tenant_id = o.tenant_id
                          AND e.event_id = o.event_id
                          AND e.fold_staging_id = o.staging_id
                         WHERE o.tenant_id = s.tenant_id
                           AND o.staging_id = s.staging_id
                           AND e.card_id = s.card_id
                           AND e.literal = s.literal
                     )
                 )
           ) AS blocked
    FROM spine.cards c
    WHERE c.tenant_id = $1::uuid AND c.base = 'triaged'
)
SELECT ARRAY(
           SELECT card_id FROM status
           WHERE has_claim AND NOT blocked
           ORDER BY created_at LIMIT $3::integer
       ) AS cards,
       count(*) FILTER (WHERE has_claim AND blocked) AS deferred_backlog,
       count(*) FILTER (WHERE NOT has_claim) AS unclaimed
FROM status;
```

This excludes deferred cards **before** the ten-slot limit and counts all otherwise-eligible deferred cards, not just the selected window. Existing unclaimed accounting remains intact: first-ever pending claims with no folded event stay in that bucket. These counters are disjoint queue-snapshot observations. A later owned recheck that defers a selected card should have its own per-attempt count; do not add it to the earlier backlog and present that sum as a current distinct-card count. Removing this specific starvation cause does not guarantee progress for perpetual nonpublication, ordinary routing failures or unfair lock scheduling. Query cost/index suitability remain unmeasured.

The queue is advisory. Under the actual owner and source X, repeat this identical predicate for the selected tenant/card and read the newest folded event (`ORDER BY seq DESC LIMIT 1`, retaining event_id/seq/literal and the existing claim payload) **in that same statement snapshot**, also rechecking `base='triaged'`. On blocked/absent/no-claim, make no route/draft writes and leave the unit. No staged payload is read or promoted, no old grant/claim is cached, and no wait for folding occurs under X.

For retained rows, the event join deliberately refuses completed quarantine, absent outcome, arbitrary folded=true without publication, and a legacy NULL-origin event that cannot be bound to this staging ID. It also refuses a retained stage whose card/literal no longer matches its bound event. Outcome/event immutability plus 0128's exact-origin FK/creation validation are the basis; matching IDs alone is not fresh payload validation.

Quarantine deletion, changed quarantine snapshot, or nonnull `reconciled_at` does **not** unblock a retained stage: its immutable outcome still cannot join an event. Ordinary outcome UPDATE/DELETE/TRUNCATE is already forbidden by ALWAYS triggers; privileged schema bypass is outside this claim. If the staging row is removed or its card/literal changed away, the predicate loses that discoverability. The retained outcome lacks card/literal, so recovering the association would require unavailable evidence or reading a retained raw quarantine snapshot; neither is silently assumed. NULL-origin legacy publication and uncoordinated staging/event writers remain outside the current-source guarantee. No inspected field supplies a withdrawal/void rule. A retained quarantined ratification can therefore remain deferred indefinitely; automatic fallback to an older folded claim is not authorized by this proposal. The existing newest-folded ordering and its documented chronological limits remain unchanged.
