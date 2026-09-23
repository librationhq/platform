# Consumer seam and next R3 unit

This is the internal shared-store candidate interface. It neither enacts the reserved production changes nor declares correction/R3 complete.

## Exact current interface

`fold_staging(conn, tenant_id=...)` keeps its existing result: `{'sealed': n, 'quarantined': n}`. Each actual outcome insertion additionally stores its returned ID. Producer code must retain its actual `event_staging` INSERT RETURNING `staging_id` in the same transaction as the originating operation; it must not discover the ID by ordering or payload equality. A legacy boolean producer return may remain the default, with a narrow opt-in receipt hook supplied by that producer's separately reviewed change.

The internal caller constructs `FoldBinding(staging_id, card_id, literal, actor)`. `card_id=None` means the actual source was pre-card/system-scoped, never a fabricated card. `actor` is the original producer declaration, including `None` for an omitted declaration. The resolver uses the existing fold default only for a sealed missing/falsy actor; it never upgrades a producer to a human. The binding must come from a scoped server operation record. An arbitrary caller-supplied ID or actor is not authorization.

Call `resolve_fold_receipt(conn, tenant_id=..., binding=...)` on a connection with the same tenant GUC. Immediately before private results or any later action, the consumer remains responsible for current operator/session and subject permissions after its own waits. This module does not lock sessions or admit an action.

| Result | Established fact | Consumer obligation |
| --- | --- | --- |
| `{'status':'pending'}` | The exactly matched current source is unfolded and has no outcome association. | Reconcile this operation; do not silently mint another staging identity. |
| `{'status':'sealed','event_id':…}` | This exact event insertion is the retained outcome, with matching tenant/subject/literal/actor. | Read and validate that actual event through existing permission boundaries; a fold is not contact, acceptance or a new authorization. |
| `{'status':'quarantined','quarantine_id':…}` | The actual original quarantine binding is still readable and matches. | Use the existing scoped quarantine route; reconciliation is not automatically a reissue. |
| `{'status':'unavailable'}` | No exact, currently readable match can be established. | Preserve uncertainty. It is neither no-effects evidence nor permission to blindly resubmit. |

The receipt identifies the actual source observed at folding. Pending staging is not made immutable by this candidate. A consumer requiring the initially prepared full payload must additionally verify the actual event payload against its retained authorized operation context; matching actor/literal/card alone does not prove an unchanged prepared payload. Raw staging changes after a committed fold do not rewrite the retained event or receipt.

The resolver is deliberately absent from HTTP. Its current RLS/card-existence checks do not implement the broader protected graph-role reader. No consumer may treat this helper as a way around that remaining access work. Scope loss, erased quarantine evidence and legacy missing linkage remain unavailable. Internal association/origin metadata is not part of canonical event hashes and therefore is not a standalone portable/exported proof.

## Correction integration next

The correction producer can add an opt-in actual staging receipt while preserving its legacy boolean result. The exact operation record carries tenant, actual nullable subject, literal, actor and staging identity. Reconciliation uses the new resolver, then validates the exact event content. Primary correction issuance review must remain independent of later confession/C1c eligibility. C1c's audience/source extraction remains a separate, side-effect-free preparation. No newest-event, equal-payload or `folded=true` fallback is permitted. Migration0128 is reserved by this packet; no competing migration with that number is needed.

## R3 receipt/engagement unit next

Keep this store receipt separate from a report/ground/engagement receipt. The next cohesive unit should add the following to actual web/SMS and overflow admission transactions, with one caller-owned lock order and explicit current identity:

1. A receipt for the real inbound/source reference and its first received time, reusing existing raw-content storage. Retries deduplicate on the real producer/source identity; no synthetic card or duplicate sensitive payload store.
2. Independent grounds with immutable revisions tied to that receipt and the exact interpreted source/version. Retraction, changed interpretation and newer evidence must remain distinguishable. A new danger signal creates or advances a duty even after card terminality; it never disappears because a card was closed or merged.
3. A current engagement per governed duty subject, bound to its independent grounds and oldest still-owed time. Retries, admission delays, overflow drain and merge transfer the clock; a genuinely new duty begins at its own trigger time. Worker attempts cannot restart it.
4. Actual consumers for initial web/SMS, delayed source qualification and later U1/U4/emergency signals, including pre-card and overflow paths. No model-negative result alone may retire an existing obligation. Source/purpose/vendor qualification must order with the actual dispatch boundary; this packet does not authorize that dispatch.
5. Protected routing and explicit engaged/prepared/attempt-observed/escalated lifecycle. Shadow records typed suppression and performs zero sends. Real contact observations require actual attempt/receipt evidence; uncertain attempts remain reconcileable and cannot claim contact or acceptance. Named independent confirmation, escalation, revocation and late outcomes preserve the real duty/actor/attempt context.
6. Bind the selected narrow legacy reclassification to its required current named-human decision and continuing protected support; keep other completion/proof/support boundaries intact. No automatic emergency phone call or unselected authority follows from this store change.

The full ground vocabulary, payload/access semantics, producer dedup keys, lifecycle transitions and activation boundaries still require their exact source-bound candidate and tests. First executable acceptance should exercise real fictional producer transactions through overflow/admission/late-signal consumption, independent grounds and clocks, protected shadow, uncertainty, merge/post-terminal and rollback. A simulation-only scenario table or a receipt-only successful handoff label cannot substitute for those paths.
