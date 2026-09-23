# Q5 evidence candidate interface

2026-09-23. T0/off-cliff source preparation only. Maker: `/root/whole_regression_review`. Unselected, unexecuted and not independently reviewed. No production grant, numbered migration, pipeline/worker edit or activation. A different hand must review this maker's design and code.

Proposed alias `inference_attention_evidence` selects `candidate01/evidence.py`; additive `candidate01/schema.sql` follows the current whole-pass source-v6 recipe. Inputs remain that recipe's retained passes, stage/terminal/observation records, tenant fence and exact fold receipt. No second metering ledger or proof registry is introduced.

The caller owns one short READ COMMITTED tenant transaction. Helpers acquire the existing source admission before card/pass/attempt locks and neither commit nor open a connection. No provider, live qualification or mutable health query is permitted for historical queue facts. All entry points are explicitly fictional; the generic production entry points refuse.

## Queue basis

- `read_fictional_pass_queue_basis(conn, *, pass_handle, scope_id) -> QueueBasis`: current immutable stage/attempt evidence, independent of current pass head, card base or current model qualification. Explicit scope is necessary even when a pass has no attempts.
- `retain_fictional_pass_queue_basis(conn, *, pass_handle, scope_id, conclusion_id) -> RetainedQueueBasis`: exact original conclusion plus queue basis, to be called in the same transaction as `finish_pass`. A deferred constraint requires the association for each newly inserted conclusion. Existing historical conclusions are not rewritten/backfilled.
- `read_retained_queue_basis(conn, *, pass_handle, scope_id, conclusion_id) -> RetainedQueueBasis | None`: exact stored snapshot, not recomputed from later facts.

`QueueBasis` is closed/versioned: sorted unique cause tuple; sorted unique degraded logical steps; tri-state evidenced U1 gate; sorted unresolved attempt IDs; exact run/attempt/settlement identity population. Gate true/false requires actual U1 evidence; absent U1 is unknown, not an observed gate or a healthy false. The retained association separately preserves the original conclusion's recorded boolean gate, and checks any known derived gate against it. Actual local failure/unknown projection remains unresolved and is not relabeled transport or qualification failure. Structural U5 is excluded only with its exact existing no-input marker.

Causes combine stored `ai_runs` abstention and trusted immutable terminal facts. Terminal refusal signals count even when the stage's positive/nonpositive projection failed. An actual recorded breaker admission can distinguish breaker-open from ordinary not-dispatched; `health_sample=false` establishes no cause. Stored current-binding/identity-unavailable nonpositive projection may supply qualification loss; there is no live qualification reevaluation in this reader. Withdrawal after a valid terminal with failed projection requires a separately evidenced immutable runner disposition at the acceptance boundary, not inference from missing result. That producer/interface remains coordinated with root; until present this case stays unresolved, never a healthy empty success. Distinct logical steps are counted once. Exact evidence provenance is bounded by the existing eight-step pass.

`spine.inference_pass_queue_basis` retains the snapshot beside the original conclusion, without a raw-staging FK. It checks the new original event's cause/steps/gate against the derived basis. Root's integration must derive these fields before freezing `_seal_pipeline`'s intention, call retention alongside `finish_pass`, preserve missing/unresolved evidence and update the single shared queue view. This candidate does not edit the worker or queue.

## Observation publication

- `publish_fictional_observation(conn, *, tenant_id, observation_id) -> ObservationPublication`: publish only an existing validated observation, using `staging_id = observation_id`; exact retry reads the retained association and never republishes an erased raw row.
- `read_fictional_publication(conn, *, tenant_id, observation_id) -> ObservationPublication | None` and `observation_receipt(...)`: exact identity and existing `FoldBinding` receipt, including pending/sealed/quarantined/unavailable. Receipt unavailability never means no operation occurred.
- `list_unpublished_fictional_observations(conn, *, tenant_id, scope_id, limit=32)`: bounded durable anti-join, no permanent UUID high-water mark. Root must use fair repeated scans and visible failures, not let one poison row silently starve the rest.

`spine.inference_observation_publications` associates the same original observation/attempt/settlement/run/pass/card with its staged event and sequence. `understand.attempt_observed` carries a versioned closed, content-free payload of those references, original outcome, actual observation version/time, changed closed facts and the actual usage cursor. Comparison uses the original ordered prefix when present, otherwise the original terminal's overlapping known facts. Refusal changes contain only additional members. Counters are explicitly observations, not a second bill or accepted positive. No caller-supplied payload or invented observation identity is admitted.

The observation UUID and chosen staging UUID are equal; the sealed chain's eventual `event_id` is a different identity allocated by the existing fold. No helper treats these as interchangeable. Only the existing `event_staging_outcomes`/`FoldBinding` relation identifies the resulting sealed or quarantined artifact.

Publication and an immediately preceding `record_fictional_observation` must share the caller's transaction; an independent anti-join recovers pre-existing unassociated observations. Source mutation/reuse guards preserve publication identity while allowing existing raw cleanup. The existing fold receipt is the only outcome association; this table is the operation/source association, not a duplicate event receipt.

Closed literal/schema and actor/fold rules require the reserved enactment/review lane. This candidate's SQL declares the literal/schema act prospectively; actual fold qualification and production admission remain owed. Human duty ownership, protected console delivery, acknowledgment, retry escalation and R3 authority are root's separate integration work, not established by a publication row.

## Proposed runner use-disposition interface; not a schema dependency

Root owns this producer and its final record shape. Proposed immutable identity is `(tenant_id, attempt_id, pass_id, attempted_use_id)`, where the use ID is reserved before the actual acceptance/next-round/effect check. Record the exact boundary, original acceptance/run/conclusion IDs that were being used, actual observation time, typed refusal class and available qualification/configuration generation evidence. Exact retry uses that same ID and body; changed content under the same ID is refused. An event-loop retry is not another outcome identity by default.

Keep qualification unavailability, stale source/dependency basis, human-owned exclusion and unknown database outcome distinct. Qualification reason/evidence is included only where the actual checked exception and its source establish it; no later live lookup manufactures the old result. An unknown transport/COMMIT outcome cannot be recorded as a confirmed refusal. Preserve original terminal/accepted history, recorded refusal/transport facts, and original waiting clocks. This unit deliberately creates no guessed producer table or foreign key to one. Until the producer is aligned and integrated, a valid terminal without an accepted projection stays unresolved in this candidate.

## Verification to prepare

Draft tests must use actual existing fictional fixtures with a separately reviewed selection. Required discriminators: stage projection failure with retained refusal; exact structural U5 exclusion; distinct-step union; qualification loss below/above the existing guard; interrupted pass preserving source facts; conclusion/raw cleanup and exact replay; final observation with unchanged usage and new refusal; same-ID conflicting source; collision/reuse after raw deletion; original actor/card/pass binding; rolled-back/unknown publication; withdrawn/superseded/human state historical access; wrong tenant/scope/role and production entry refusal. This interface and candidate source are not execution authorization or completed Q5 acceptance.
