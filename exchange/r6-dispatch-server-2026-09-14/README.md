# R6 dispatch server candidate — five acts

Report-only T0 / off-cliff preparation. Applying these authorization and recorded-act
changes remains cliff-adjacent/reserved. No product file, canon, index, ref,
remote, provider, account, key seating, schema or outward act was changed.
Maker assigned: GPT-6 Astra / xhigh. This packet is maker evidence, not an
independent classification, acceptance verdict, full oracle or landing door.

## What changes

Each of the five Dispatch acts receives a read-only review endpoint and requires
that review's commitment on its existing final HTTP endpoint. The review binds
the exact target, approval-significant current state, proposed values, acting
identity and eligibility. Final verification holds those inputs through the
existing store's CAS and atomic event staging. Internal store signatures and
callers remain unchanged.

The predecessor last-inch candidate is preserved, not generalized. Its patch is
`exchange/r6-last-inch-binding-2026-09-14/candidate.patch`, SHA-256
`a63a7805fd770ec15f220c1f61188d22bc96afb7411fbb7cf2d8e36a6ad27493`.
`candidate.patch` is the complete cumulative ten-file patch over the named current
worktree sources; `dispatch-only.patch` is this maker's four-file delta against
that predecessor. `source-manifest.json` records every original, predecessor and
candidate hash plus both patch hashes. The other six predecessor files are
copied unchanged through a finite manifest list. The console predecessor is
unchanged outside the dispatch span and its one new helper import.

## Exact HTTP contract

Every path below is under `/api/console`. Append `-review` to an existing final
path to prepare its review; preparation records no page, assignment or event.

| Act value | Final path | Review proposal body |
|---|---|---|
| `page_ack` | `/pages/{page_id}/acknowledge` | `{}` |
| `assignment_ack` | `/assignments/{assignment_id}/acknowledge` | `{}` |
| `on_behalf` | `/assignments/{assignment_id}/acknowledge-on-behalf` | `{reason}` |
| `reassign` | `/assignments/{assignment_id}/reassign` | `{assignee_ref, ack_minutes, reason}` |
| `assign` | `/cards/{card_id}/assign` | `{assignee_ref, ack_minutes}` |

Every final body is that same proposal plus required `review_commitment`, a
lowercase 64-character HMAC. Extra fields, including asserted identity, refuse.
Reasons retain their exact original characters; no stripping or normalization
is introduced. The existing visible-character and plain-line checks remain.
No reason is added to page acknowledgment, self acknowledgment or assignment.
`ack_minutes` is now a strict JSON integer in the existing range 1 through
525600 inclusive; booleans, strings and floating-point values refuse. It means
**minutes after the actual assignment instant**, calculated after input-lock
waits. The review does not freeze an absolute deadline or extend a lifetime.

Every review returns exactly:

```text
{
  act,
  target: {page, card, assignment, assignee, resolve_after},
  actor: {operator_id, handle, display_name, tenant_id, seat},
  proposal,
  commitment
}
```

- `page`: existing DispatchPage's nine fields, plus `acked_at` and `acked_by`
  (both null on an eligible review). The nine are `page_id`, `subject_kind`,
  `subject_id`, `card_id`, `contact_ref`, `channel`, `sent_at`, `ack_deadline`,
  `stale_sealed_at`. Page acknowledgment returns all other target fields null,
  even when `page.card_id` is present. It performs no additional card read.
- `card`: null on page acknowledgment; otherwise `{card_id, base, resolve,
  protect, overlay, prior_terminal, stale_pending}`. These are existing public
  machine-state fields, never report text.
- `assignment`: exact named assignment, or the unassigned placeholder/null for
  new assignment. Public fields are only the existing DispatchAssignment five
  (`assignment_id`, `card_id`, `assignee_ref`, `assigned_at`, `ack_deadline`) plus
  `state`. The latter is `unassigned`, `assigned`, `assignee_acknowledged` or
  `reassigned`; eligible named reviews require `assigned`. An unassigned
  placeholder's assignee and clocks are null. Other assignment columns stay
  private HMAC inputs, not new public staff context.
- `assignee`: `{handle, active: true}` for assign/reassign's proposed existing
  staff seat; null otherwise. The actual operator UUID is bound internally so
  replacing a directory row under the same handle cannot preserve a review.
- `resolve_after`: null for page acknowledgment; existing current resolve state
  for assign/reassign/on-behalf, or the exact result of existing self-acknowledgment
  catch-up. It is a machine-state prediction of the recorded transition, not
  proof of physical work.

Success bodies preserve the existing shapes except self acknowledgment adds its
already-recorded `acknowledged_by` for direct signer verification:

```text
page:       {page_id, acknowledged_by}
self ack:   {assignment_id, state: "assignee_acknowledged", acknowledged_by}
on behalf:  {assignment_id, state: "assignee_acknowledged", acknowledged_by, on_behalf_of}
assign:     {assignment_id: new_id, assigned_by}
reassign:   {assignment_id: new_id, reassigned_by}
```

The on-behalf result and event continue to identify the actual operator as the
closer and the old assignee as the person for whom acknowledgment was closed.
They do not become the absent assignee's own statement. An acknowledgment
remains an acknowledgment; page acknowledgment does not resolve the underlying
breach. Staging is not proof of a folded event.

## Binding, identity and locking

The dispatch-domain HMAC uses the existing session signing key. It binds the
entire returned review and additional non-public inputs: all active assignment
records on the card (exact fields and identity, not a count or sample), proposed
assignee operator UUID, and the work-order facts described below. There is no
new token, key, session epoch, review TTL, stored approval row or migration.
As in the frozen last-inch candidate, a newly valid session for the same
unchanged principal may use a still-current commitment; a new principal or
changed authority may not. Existing cookie expiry is enforced again after
all input-lock waits.

Assignment lock order is card FOR UPDATE first, assignment rows ordered by UUID
FOR UPDATE, relevant work orders and latest closure staging FOR SHARE where
self-acknowledgment needs them, operator rows ordered by UUID FOR SHARE, then
campus FOR SHARE. Page acknowledgment locks the page FOR UPDATE, then follows
the same operator/campus sequence. The exact request cookie is reauthenticated
after these waits; the locked five-field actor must equal both the entry and
fresh actor. Proposed seat validation runs under its held directory lock.

Every existing `assign/store.py` act starts with a card lock; taking its
strongest required lock first avoids the previous share-to-update upgrade
problem. Card locking serializes a named assignment against an internal
reassignment, so the store's card-keyed operation cannot silently act on a
replacement row. The active-assignment check also refuses an unassigned
placeholder beside a live/acknowledged row at this HTTP boundary; no internal
placeholder API or policy was rewritten.

`assign/store.py::acknowledge` conditionally advances an `active` card at
`owner_assigned` through `resolve_ack`, and may catch up `resolve_start` and
`resolve_work_done`. Existing decision inputs are the latest work order's ID,
state and creation time and, for a closed row, its latest `workorder.closed`
staged event actor. A `status_synced` row produces `in_progress`; a closure by
`workorder.record_poll` produces `work_done`; the own-store `workorder.close`
closure does not. The helper binds these inputs and shows the resulting resolve
state. The relevant sources are `assign/store.py::acknowledge`,
`workorder/store.py::record_poll`, `_move`, `close_work_order`, and
`route/apply.py::commit_action`.

`record_poll` locks the card first. Own work-order moves lock their work-order
row and finish without acquiring the card; their state/event staging is atomic,
and `event_staging` has no card FK. Sharing the work-order rows therefore does
not introduce that reverse-order cycle. New work-order insertion waits behind
the card's UPDATE lock through its existing card FK. Existing closed-stage rows
are share-locked against changes, while legitimate closure writers must move
the locked work-order row. A tie for newest `created_at` refuses review: the
existing store has no deterministic tie-breaker, so this candidate cannot
honestly promise one of those rows' resulting states. This refusal adds no
assignment policy; it names an ambiguous precondition instead of choosing one.

## Refusal copy and outcome limits

The new routine factual refusal, proposed under the founder's D10 delegation
and still requiring two independent classifications, is HTTP 409 with:

> This dispatch review cannot be used for this action. This attempt did not
> record the action. Review it again before confirming.

Existing 401 session, 403 own-assignee, flat 404 target, 409 state/seat/history,
and 422 reason/shape refusals remain. HTTP exceptions from these paths happen
before a write or roll back the transaction. Unexpected server failures,
malformed success bodies and transport failures require conservative outcome
handling. This wording is not attributed to the founder. The exceptional
missing-server-key sentence is internal failure copy, not a new seated UI claim.

**There is no durable same-intent reconciliation receipt here.** Reusing the
same successful review cannot create another assignment: changed live state
or old target history and the existing CAS refuse it. But an uncertain response
cannot be converted into a verified receipt from this packet alone. The client
must retain the pending/uncertain act and must not invite a fresh consequential
attempt on that intent. Browser reload, separate clients and full durable
recovery are not solved by an in-memory attempt record. This remains an R6
acceptance limitation for integration; the packet does not claim all of R6 is
complete. No sealed schema or new business-event literal was invented to hide
that shortfall.

## Actual evidence

`baseline-tests-red.txt`: the unchanged authenticated page endpoint accepted
unreviewed `{}` with HTTP 200; the new maintained regression expected 422 and
failed. One test, 17.270 seconds, Python 3.14.3 and real local PostgreSQL. The
preceding sandbox-only attempt failed before reaching Docker and is retained
as `baseline-tests.txt`; it is not the regression evidence.

`candidate-tests-integration.txt`: 65 passing tests in 52.892 seconds, split by
executed test IDs into 16 new DispatchReview tests, 21 existing Dispatch tests
and 28 existing AssignmentSchema tests. Existing dispatch assertions remain;
a named test helper obtains review then submits the required commitment. If
preparation refuses, it still sends a well-shaped dummy commitment to the final
route so an old final-route assertion cannot silently become a review-route
assertion. This run preceded the narrowed six-field public assignment shape.

`candidate-tests-final.txt`: all 16 current review tests pass in 19.604 seconds
after that narrowing and additional actor-disabled-during-lock-wait and closure
staging-lock checks. This run verifies the final product candidate. The prior
existing-suite run remains relevant to unchanged behavior, but is not claimed
as a new 65-test run on the final bytes. `candidate-tests-first.txt` is the
intermediate twelve-test result, not the final claim.

The current witnesses cover all five required review bodies and read-only
preparation; exact target and proposed values; identity/cookie/directory/key
changes; proposed seat disable/replacement; strict minutes; reason preservation
and refusal; named versus replacement assignment; raw card-state changes;
self-acknowledgment's exact catch-up effects and changed input facts; all input
locks through the business write; real blocked-request expiry and a valid
control; a seat disabled while blocked; a real PostgreSQL trigger rejecting
staging with complete assignment rollback; and two actual concurrent reassign
submissions yielding one success, one refusal, one new live assignment and the
existing three staged assignment events (initial plus redirect plus new).
Existing dispatch tests also cover tenant flatness, unsigned refusal,
terminal-card refusal, attribution and clean folding into the chain.

The finite in-memory runner uses only the ten named Python candidates and
existing public dependencies/migrations from this worktree. It checks source
and candidate hashes before running. PostgreSQL workers 4271 and 4272 were
checked absent before use, bound to loopback only, memory/CPU/PID limited,
`--pull=never`, labeled, and removed with owned volumes only after checking that
label. No other worker/container was stopped. `git apply --check` passed for
the cumulative patch. All ten original sources and candidate hashes matched
the manifest after testing; new actual product paths remain absent.

The real database role is the existing elevated local test role. This does not
qualify future least-privilege grants, production contention, managed PostgreSQL,
CI Python 3.12, real identity providers, provider transport or deployment.
No full oracle or protected-file scanner ran; Q13 remains pending. Independent
review/classification, client/browser integration, reserved enactment and the
actual landing remain outside this maker packet. Stop recorded: await root
integration/review instructions; do not apply or land this candidate.

### Review correction — assignment success identity

The earlier success sketch's `new_id` is too narrow for `assign`: when review
names an existing unassigned placeholder, the store fills that same row and
returns its existing assignment ID. With no placeholder, it creates a new ID.
`reassign` creates a replacement ID. The frontend must check the corresponding
case, rather than requiring every assignment success to invent a new ID.
Independent reviewer two identified this documentation defect; root accepted
and appended this correction. No candidate code or patch hash changed.

## Clarification — assignment identity on an existing placeholder

The success sketch above labels assignment's returned ID `new_id`; that label
was too narrow. `assign_card` has two existing paths: updating an `unassigned`
placeholder preserves that row's UUID, while inserting an absent assignment
creates a UUID. The actual assignment success contract is
`{assignment_id: resulting_assignment_id, assigned_by}`. The returned ID may
equal the reviewed unassigned placeholder's ID. Only reassignment necessarily
creates an ID different from its reviewed old assignment. This is a report
correction, not a product-code change. The frontend maker confirms that its
frozen validator already preserves the placeholder-ID case.
